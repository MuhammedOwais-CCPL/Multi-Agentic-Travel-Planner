"""LLMService — the single tier agents depend on.

Sits between agents and the provider (Agent → LLMService → Provider). Adds the
cross-cutting concerns that should not live in every agent or provider:
timeouts, retries with backoff, token accounting, structured-output fallback,
and structured logging. Swapping providers never touches agents.
"""

import asyncio
import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import TypeVar

from pydantic import BaseModel

from app.integrations.llm.base import LLMProvider
from app.integrations.llm.exceptions import LLMError, LLMTimeoutError, LLMUnavailableError
from app.integrations.llm.schemas import LLMResponse, TokenUsage

logger = logging.getLogger("app.llm")

T = TypeVar("T")


class LLMService:
    """Provider-agnostic LLM access with retries, timeouts, and accounting."""

    def __init__(
        self, provider: LLMProvider, *, timeout: float = 45.0, max_retries: int = 2
    ) -> None:
        self.provider = provider
        self.timeout = timeout
        self.max_retries = max_retries
        self.usage = TokenUsage()  # accumulated across this service instance

    @property
    def enabled(self) -> bool:
        """True when a real model backs this service (not the Echo placeholder)."""
        return self.provider.name != "echo"

    @property
    def model(self) -> str:
        return self.provider.model

    async def _run(self, factory: Callable[[], Awaitable[T]]) -> T:
        """Run an LLM call with a timeout and bounded retries (backoff)."""
        last: LLMError | None = None
        for attempt in range(self.max_retries + 1):
            try:
                return await asyncio.wait_for(factory(), timeout=self.timeout)
            except TimeoutError:
                last = LLMTimeoutError(f"LLM call timed out after {self.timeout}s")
            except LLMUnavailableError:
                raise
            except LLMError as exc:
                last = exc
            if attempt < self.max_retries:
                await asyncio.sleep(0.5 * (attempt + 1))
        assert last is not None  # noqa: S101 - loop guarantees a captured error
        raise last

    def _account(self, usage: TokenUsage) -> None:
        self.usage = self.usage + usage
        logger.info(
            "llm_usage",
            extra={
                "model": self.model,
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens,
            },
        )

    async def complete(
        self, *, prompt: str, system: str | None = None, **kwargs: object
    ) -> LLMResponse:
        response = await self._run(
            lambda: self.provider.complete(prompt=prompt, system=system, **kwargs)  # type: ignore[arg-type]
        )
        self._account(response.usage)
        return response

    async def complete_structured(
        self,
        *,
        prompt: str,
        schema: type[BaseModel],
        fallback: Callable[[], BaseModel],
        system: str | None = None,
        fast: bool = False,
        **kwargs: object,
    ) -> BaseModel:
        """Return a validated structured result, or the agent's fallback.

        Falls back (deterministic agent-supplied builder) when no real provider
        is configured or the call fails — so the graph always completes.

        ``fast=True`` routes the call to the provider's faster/cheaper model
        (when configured) for easy, non-detail-critical tasks.
        """
        if not self.enabled:
            return fallback()
        model = self.provider.fast_model if fast and self.provider.fast_model else None
        try:
            result = await self._run(
                lambda: self.provider.complete_structured(
                    prompt=prompt,
                    schema=schema,
                    system=system,
                    model=model,
                    **kwargs,  # type: ignore[arg-type]
                )
            )
        except LLMError as exc:
            logger.warning("structured LLM call failed; using fallback: %s", exc)
            return fallback()
        self._account(result.usage)
        return result.data

    async def stream(self, *, prompt: str, system: str | None = None) -> AsyncIterator[str]:
        """Yield text chunks from the provider (best-effort; no retry mid-stream)."""
        try:
            async for chunk in self.provider.stream(prompt=prompt, system=system):
                yield chunk
        except LLMError as exc:
            logger.warning("stream failed: %s", exc)
            yield "\n[stream interrupted]"
