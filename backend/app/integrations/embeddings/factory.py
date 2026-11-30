"""Embedding provider factory — Gemini when a key is set, else hashing."""

from app.core.config import Settings, get_settings
from app.integrations.embeddings.base import EmbeddingProvider
from app.integrations.embeddings.gemini import GeminiEmbeddingProvider
from app.integrations.embeddings.hashing import HashingEmbeddingProvider


def create_embedding_provider(settings: Settings | None = None) -> EmbeddingProvider:
    """Return the configured embedding provider."""
    settings = settings or get_settings()
    if settings.gemini_api_key:
        return GeminiEmbeddingProvider(
            api_key=settings.gemini_api_key,
            model=settings.embedding_model,
            dimension=settings.embedding_dimension,
        )
    return HashingEmbeddingProvider(dimension=settings.embedding_dimension)
