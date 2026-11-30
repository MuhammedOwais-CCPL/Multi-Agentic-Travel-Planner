"""LLM provider interface.

The single contract every provider (Gemini, and future OpenAI/Claude/…)
implements. Agents never import this directly — they go through ``LLMService``,
which goes through a provider. Swapping models = swap the provider.
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from pydantic import BaseModel

from app.integrations.llm.schemas import LLMResponse, StructuredResult


class LLMProvider(ABC):
    """Unified request/response interface for an LLM backend."""

    name: str = "base"
    model: str = ""
    # An optional faster/cheaper model for easy calls; empty means "use `model`".
    fast_model: str = ""

    @abstractmethod
    async def complete(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
        max_output_tokens: int | None = None,
    ) -> LLMResponse:
        """Return a free-text completion."""

    @abstractmethod
    async def complete_structured(
        self,
        *,
        prompt: str,
        schema: type[BaseModel],
        system: str | None = None,
        temperature: float = 0.2,
        model: str | None = None,
    ) -> StructuredResult:
        """Return a structured completion validated against ``schema``.

        ``model`` overrides the provider's default model for this call (e.g. a
        faster tier for easy tasks); ``None`` uses the default.
        """

    @abstractmethod
    def stream(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        """Yield text chunks as they are generated."""
