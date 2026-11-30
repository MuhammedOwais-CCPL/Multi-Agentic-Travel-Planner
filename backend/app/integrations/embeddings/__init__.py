"""Embedding integration package (provider-agnostic)."""

from app.integrations.embeddings.base import EmbeddingProvider
from app.integrations.embeddings.factory import create_embedding_provider

__all__ = ["EmbeddingProvider", "create_embedding_provider"]
