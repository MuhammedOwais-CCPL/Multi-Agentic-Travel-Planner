"""Echo provider — deterministic placeholder used when no API key is set.

Lets the whole app run and be tested offline. It cannot synthesize arbitrary
structured output, so ``complete_structured`` raises ``LLMUnavailableError`` and
the ``LLMService`` falls back to the agent's deterministic builder.
"""

from collections.abc import AsyncIterator

from pydantic import BaseModel

from app.integrations.llm.base import LLMProvider
from app.integrations.llm.exceptions import LLMUnavailableError
from app.integrations.llm.schemas import LLMResponse, StructuredResult, TokenUsage


class EchoProvider(LLMProvider):
    name = "echo"
    model = "echo"
    fast_model = "echo"

    async def complete(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
        max_output_tokens: int | None = None,
    ) -> LLMResponse:
        return LLMResponse(
            text=f"[echo] {prompt.strip()[:200]}",
            usage=TokenUsage(),
            model=self.model,
            latency_ms=0.0,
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
        raise LLMUnavailableError("Echo provider cannot produce structured output.")

    async def stream(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        for chunk in ("[echo] ", prompt.strip()[:120]):
            yield chunk
