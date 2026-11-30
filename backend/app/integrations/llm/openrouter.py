"""OpenRouter provider (OpenAI-compatible Chat Completions over httpx).

Lets the app run on any model OpenRouter serves (e.g. ``google/gemini-3.8-flash``)
behind the same ``LLMProvider`` interface as the native Gemini provider.
Structured output uses ``response_format: json_schema`` with the same sanitized
schema the Gemini provider builds, then validates into the Pydantic model.
"""

from __future__ import annotations

import json
import re
from collections.abc import AsyncIterator
from time import perf_counter
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from app.integrations.llm.base import LLMProvider
from app.integrations.llm.exceptions import (
    LLMError,
    LLMInvalidResponseError,
    LLMRateLimitError,
)
from app.integrations.llm.gemini import _gemini_schema
from app.integrations.llm.schemas import LLMResponse, StructuredResult, TokenUsage


def _usage(payload: dict[str, Any]) -> TokenUsage:
    usage = payload.get("usage") or {}
    return TokenUsage(
        prompt_tokens=int(usage.get("prompt_tokens") or 0),
        completion_tokens=int(usage.get("completion_tokens") or 0),
        total_tokens=int(usage.get("total_tokens") or 0),
    )


def _messages(prompt: str, system: str | None) -> list[dict[str, str]]:
    msgs: list[dict[str, str]] = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": prompt})
    return msgs


def _strip_fences(text: str) -> str:
    """Remove a ```json … ``` wrapper some models add around JSON output."""
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else ""
        if t.rstrip().endswith("```"):
            t = t.rstrip()[:-3]
    return t.strip()


_GEMINI_VERSION = re.compile(r"^google/gemini-(\d+)")


def _prefers_default_temperature(model: str) -> bool:
    """True for Gemini 3+ models, which should run at their default temperature."""
    m = _GEMINI_VERSION.match(model)
    return bool(m and int(m.group(1)) >= 3)


def _degenerate_text(value: Any, *, min_words: int = 60, max_ratio: float = 0.25) -> str | None:
    """Return the first string in ``value`` that looks like a generation loop.

    A long field whose distinct-word ratio is tiny ("safely calmly comfortably
    smoothly…" repeated hundreds of times) is a loop, not prose.
    """
    if isinstance(value, str):
        words = value.lower().split()
        if len(words) >= min_words and len(set(words)) / len(words) < max_ratio:
            return value
        return None
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            hit = _degenerate_text(item, min_words=min_words, max_ratio=max_ratio)
            if hit is not None:
                return hit
    return None


class OpenRouterProvider(LLMProvider):
    name = "openrouter"

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        fast_model: str = "",
        base_url: str = "https://openrouter.ai/api/v1",
        reasoning_effort: str | None = "low",
        timeout: float = 120.0,
        max_output_tokens: int | None = 8192,
    ) -> None:
        self.model = model
        # Hard ceiling on generated tokens per call. Structured (JSON) output can
        # occasionally loop; without a cap one runaway call can emit 20k+ tokens.
        self._max_output_tokens = max_output_tokens or None
        self.fast_model = fast_model
        self._reasoning_effort = reasoning_effort or None
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "X-Title": "AI Travel Planner",
            },
        )

    def _body(self, model: str, messages: list[dict[str, str]], **extra: Any) -> dict[str, Any]:
        body: dict[str, Any] = {"model": model, "messages": messages, **extra}
        if _prefers_default_temperature(model):
            # Google advises keeping Gemini 3+ at temperature 1.0; lower values
            # (the app uses 0.2–0.6) can make it loop, repeating words endlessly.
            body.pop("temperature", None)
        if self._max_output_tokens and "max_tokens" not in body:
            body["max_tokens"] = self._max_output_tokens
        if self._reasoning_effort:
            # Thinking tokens bill at the output rate; keep them small.
            body["reasoning"] = {"effort": self._reasoning_effort, "exclude": True}
        return body

    async def _post(self, body: dict[str, Any]) -> dict[str, Any]:
        try:
            resp = await self._client.post("/chat/completions", json=body)
        except httpx.HTTPError as exc:
            raise LLMError(f"OpenRouter request failed: {exc}") from exc
        if resp.status_code == 429:
            raise LLMRateLimitError(f"OpenRouter rate limited: {resp.text[:300]}")
        if resp.status_code == 402:
            raise LLMError(f"OpenRouter: insufficient credits: {resp.text[:300]}")
        if resp.status_code >= 400:
            raise LLMError(f"OpenRouter HTTP {resp.status_code}: {resp.text[:300]}")
        payload: dict[str, Any] = resp.json()
        if "error" in payload:
            raise LLMError(f"OpenRouter error: {payload['error']}")
        return payload

    @staticmethod
    def _text(payload: dict[str, Any]) -> str:
        choices = payload.get("choices") or []
        if not choices:
            return ""
        return (choices[0].get("message") or {}).get("content") or ""

    async def complete(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
        max_output_tokens: int | None = None,
    ) -> LLMResponse:
        start = perf_counter()
        extra: dict[str, Any] = {"temperature": temperature}
        if max_output_tokens:
            extra["max_tokens"] = max_output_tokens
        payload = await self._post(self._body(self.model, _messages(prompt, system), **extra))
        return LLMResponse(
            text=self._text(payload),
            usage=_usage(payload),
            model=self.model,
            latency_ms=(perf_counter() - start) * 1000,
        )

    async def complete_structured(
        self,
        *,
        prompt: str,
        schema: type[BaseModel],
        system: str | None = None,
        temperature: float = 0.2,
        model: str | None = None,
    ) -> StructuredResult:
        start = perf_counter()
        use_model = model or self.model
        body = self._body(
            use_model,
            _messages(prompt, system),
            temperature=temperature,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": schema.__name__,
                    "strict": False,
                    "schema": _gemini_schema(schema),
                },
            },
        )
        payload = await self._post(body)
        choice = (payload.get("choices") or [{}])[0]
        if choice.get("finish_reason") == "length":
            tail = (self._text(payload) or "")[-160:]
            raise LLMInvalidResponseError(
                f"OpenRouter structured output hit the {self._max_output_tokens}-token cap "
                f"(likely a generation loop); tail: {tail!r}"
            )
        text = _strip_fences(self._text(payload))
        if not text:
            raise LLMInvalidResponseError("OpenRouter returned an empty structured response.")
        try:
            raw = json.loads(text)
            data = schema.model_validate(raw)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise LLMInvalidResponseError(f"OpenRouter structured output invalid: {exc}") from exc
        looped = _degenerate_text(raw)
        if looped is not None:
            # Reject rather than show the traveller a wall of repeated words; the
            # service retries once, then uses the agent's deterministic fallback.
            raise LLMInvalidResponseError(
                f"OpenRouter structured output contains a repetition loop: {looped[:120]!r}"
            )
        return StructuredResult(
            data=data,
            usage=_usage(payload),
            model=use_model,
            latency_ms=(perf_counter() - start) * 1000,
        )

    async def stream(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        body = self._body(
            self.model, _messages(prompt, system), temperature=temperature, stream=True
        )
        try:
            async with self._client.stream("POST", "/chat/completions", json=body) as resp:
                if resp.status_code >= 400:
                    detail = (await resp.aread()).decode(errors="replace")[:300]
                    raise LLMError(f"OpenRouter HTTP {resp.status_code}: {detail}")
                async for line in resp.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    delta = ((chunk.get("choices") or [{}])[0].get("delta") or {}).get("content")
                    if delta:
                        yield delta
        except httpx.HTTPError as exc:
            raise LLMError(f"OpenRouter stream failed: {exc}") from exc
