"""Gemini provider (google-genai SDK).

Wraps Google's Generative AI SDK behind the ``LLMProvider`` interface. Handles
the async API, structured output (via ``response_schema``), streaming, token
accounting, and maps SDK errors onto our exception hierarchy. The API key comes
from settings/env — never hardcoded.
"""

import json
from collections.abc import AsyncIterator
from time import perf_counter
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from app.integrations.llm.base import LLMProvider
from app.integrations.llm.exceptions import (
    LLMError,
    LLMInvalidResponseError,
    LLMRateLimitError,
)
from app.integrations.llm.schemas import LLMResponse, StructuredResult, TokenUsage

# JSON-Schema keys the Gemini *Developer* API rejects (they are only valid in the
# Enterprise Agent Platform). We strip these when translating a Pydantic model
# into a response schema so structured output works on the free Developer API.
_UNSUPPORTED_KEYS = frozenset(
    {"additionalProperties", "title", "default", "$schema", "$defs", "discriminator", "examples"}
)


def _resolve_schema(node: Any, defs: dict[str, Any]) -> Any:
    """Translate a Pydantic JSON schema into a Gemini-compatible schema.

    Resolves ``$ref``/``$defs``, drops unsupported keys, collapses ``anyOf`` with
    a ``null`` branch into ``nullable``, and removes free-form ``dict`` fields
    (which would emit ``additionalProperties``) — those fall back to the model's
    defaults after validation.
    """
    if isinstance(node, list):
        return [_resolve_schema(n, defs) for n in node]
    if not isinstance(node, dict):
        return node

    # Resolve a reference into its definition (carrying any sibling overrides).
    if "$ref" in node:
        ref = node["$ref"].split("/")[-1]
        target = defs.get(ref, {})
        merged = {k: v for k, v in node.items() if k != "$ref"}
        return _resolve_schema({**target, **merged}, defs)

    out: dict[str, Any] = {}

    # Optional[T] → {"anyOf": [T, {"type": "null"}]} → T with nullable=True.
    if "anyOf" in node:
        variants = node["anyOf"]
        non_null = [v for v in variants if not (isinstance(v, dict) and v.get("type") == "null")]
        has_null = len(non_null) != len(variants)
        siblings = {
            k: _resolve_schema(v, defs)
            for k, v in node.items()
            if k != "anyOf" and k not in _UNSUPPORTED_KEYS
        }
        if len(non_null) == 1:
            collapsed = _resolve_schema(non_null[0], defs)
            if isinstance(collapsed, dict):
                if has_null:
                    collapsed["nullable"] = True
                for k, v in siblings.items():
                    collapsed.setdefault(k, v)
                return collapsed
        out["anyOf"] = [_resolve_schema(v, defs) for v in non_null]
        if has_null:
            out["nullable"] = True
        out.update(siblings)
        return out

    for key, value in node.items():
        if key in _UNSUPPORTED_KEYS:
            continue
        # Inside a `properties` map the keys are field NAMES, not schema keywords
        # — never strip them, or a field literally named "title"/"default" would
        # vanish from the schema (Gemini then omits it and validation fails).
        if key == "properties" and isinstance(value, dict):
            out[key] = {name: _resolve_schema(prop, defs) for name, prop in value.items()}
            continue
        out[key] = _resolve_schema(value, defs)

    # Drop free-form object fields (dict/map types) — after stripping
    # additionalProperties they have no properties, which Gemini rejects.
    if out.get("type") == "object" and isinstance(out.get("properties"), dict):
        drop = [
            name
            for name, prop in out["properties"].items()
            if isinstance(prop, dict) and prop.get("type") == "object" and "properties" not in prop
        ]
        for name in drop:
            out["properties"].pop(name, None)

    # General guard: ``required`` must only list properties that actually exist
    # after sanitization. Any field dropped above (or collapsed to nothing) would
    # otherwise leave a dangling ``required`` entry — which Gemini rejects with
    # "required[i]: property is not defined".
    if isinstance(out.get("required"), list):
        props = out.get("properties")
        allowed = set(props) if isinstance(props, dict) else set()
        out["required"] = [r for r in out["required"] if r in allowed]
        if not out["required"]:
            out.pop("required")
    return out


def _gemini_schema(schema: type[BaseModel]) -> dict[str, Any]:
    """Build a Gemini Developer API-compatible response schema for a model."""
    js = schema.model_json_schema()
    return _resolve_schema(js, js.get("$defs", {}))


def _usage(response: object) -> TokenUsage:
    meta = getattr(response, "usage_metadata", None)
    if meta is None:
        return TokenUsage()
    return TokenUsage(
        prompt_tokens=getattr(meta, "prompt_token_count", 0) or 0,
        completion_tokens=getattr(meta, "candidates_token_count", 0) or 0,
        total_tokens=getattr(meta, "total_token_count", 0) or 0,
    )


def _wrap_error(exc: Exception) -> LLMError:
    text = str(exc).lower()
    if "429" in text or "rate" in text or "quota" in text or "resource_exhausted" in text:
        return LLMRateLimitError(str(exc))
    return LLMError(str(exc))


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self, *, api_key: str, model: str, fast_model: str = "") -> None:
        self.model = model
        self.fast_model = fast_model
        self._client = genai.Client(api_key=api_key)

    async def complete(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
        max_output_tokens: int | None = None,
    ) -> LLMResponse:
        start = perf_counter()
        try:
            response = await self._client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                ),
            )
        except Exception as exc:  # noqa: BLE001 - normalize SDK errors
            raise _wrap_error(exc) from exc
        return LLMResponse(
            text=response.text or "",
            usage=_usage(response),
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
        try:
            response = await self._client.aio.models.generate_content(
                model=use_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    temperature=temperature,
                    response_mime_type="application/json",
                    # Pass a sanitized JSON schema (Developer API rejects some keys
                    # the SDK would emit from the Pydantic type directly).
                    response_schema=_gemini_schema(schema),
                ),
            )
        except Exception as exc:  # noqa: BLE001
            raise _wrap_error(exc) from exc

        # We passed a raw dict schema, so the SDK won't auto-parse: validate the
        # JSON text into the Pydantic model ourselves (missing dropped dict fields
        # fall back to their defaults).
        data = self._parse_structured(response, schema)
        return StructuredResult(
            data=data,
            usage=_usage(response),
            model=use_model,
            latency_ms=(perf_counter() - start) * 1000,
        )

    @staticmethod
    def _parse_structured(response: object, schema: type[BaseModel]) -> BaseModel:
        """Validate a model from the response (prefer SDK-parsed, else raw JSON)."""
        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, schema):
            return parsed
        text = getattr(response, "text", None) or ""
        if not text.strip():
            raise LLMInvalidResponseError("Gemini returned an empty structured response.")
        try:
            payload: Any = json.loads(text)
            return schema.model_validate(payload)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise LLMInvalidResponseError(f"Gemini structured output invalid: {exc}") from exc

    async def stream(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        try:
            stream = await self._client.aio.models.generate_content_stream(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system, temperature=temperature
                ),
            )
            async for chunk in stream:
                if chunk.text:
                    yield chunk.text
        except Exception as exc:  # noqa: BLE001
            raise _wrap_error(exc) from exc
