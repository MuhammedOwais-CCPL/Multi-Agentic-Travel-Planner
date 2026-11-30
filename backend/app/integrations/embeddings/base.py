"""Embedding provider interface.

Like the LLM layer, agents/services never call an embedding SDK directly — they
go through this interface (and the EmbeddingService above it). Swap embedding
models/providers without touching memory logic.
"""

from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """Turns text into vectors. Implementations: Gemini, hashing (offline)."""

    name: str = "base"
    model: str = ""
    dimension: int = 0

    @abstractmethod
    async def embed(self, texts: list[str], *, query: bool = False) -> list[list[float]]:
        """Embed a batch of texts.

        Args:
            texts: Strings to embed.
            query: True for search queries (some models use a different task type
                for queries vs stored documents).
        """
