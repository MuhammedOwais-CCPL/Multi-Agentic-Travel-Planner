"""Embedding service.

Centralizes embedding generation (agents/services never embed directly). Wraps
the configured embedding provider with batching, a small in-process cache to
avoid re-embedding identical text, and bounded retry with backoff on transient
provider errors. After retries are exhausted the error propagates so callers can
decide how to degrade.
"""

import asyncio
import logging

from app.integrations.embeddings import EmbeddingProvider, create_embedding_provider

logger = logging.getLogger("app.memory")

_MAX_RETRIES = 2


class EmbeddingService:
    """Generate embeddings for documents and queries."""

    def __init__(self, provider: EmbeddingProvider | None = None) -> None:
        self.provider = provider or create_embedding_provider()
        self._cache: dict[str, list[float]] = {}

    @property
    def dimension(self) -> int:
        return self.provider.dimension

    async def _embed(self, texts: list[str], *, query: bool) -> list[list[float]]:
        """Call the provider with bounded exponential-backoff retry."""
        last_exc: Exception | None = None
        for attempt in range(_MAX_RETRIES + 1):
            try:
                return await self.provider.embed(texts, query=query)
            except Exception as exc:  # noqa: BLE001 - retry then re-raise
                last_exc = exc
                if attempt < _MAX_RETRIES:
                    await asyncio.sleep(min(2.0, 0.25 * (2**attempt)))
                    logger.warning("embedding retry %d/%d: %s", attempt + 1, _MAX_RETRIES, exc)
        assert last_exc is not None
        raise last_exc

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed stored documents, using the cache where possible."""
        missing = [t for t in texts if t not in self._cache]
        if missing:
            vectors = await self._embed(missing, query=False)
            for text, vector in zip(missing, vectors, strict=False):
                self._cache[text] = vector
        return [self._cache[t] for t in texts]

    async def embed_query(self, text: str) -> list[float]:
        """Embed a search query (not cached as document; uses query task type)."""
        result = await self._embed([text], query=True)
        return result[0] if result else []
