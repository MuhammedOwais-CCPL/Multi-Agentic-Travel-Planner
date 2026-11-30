"""Vector store factory — Pinecone when configured, else in-memory."""

import logging

from app.core.config import Settings, get_settings
from app.integrations.vectorstore.base import VectorStore
from app.integrations.vectorstore.memory import InMemoryVectorStore

logger = logging.getLogger("app.vectorstore")

# Process-wide singleton so the in-memory store (and the Pinecone client) persist
# across requests. Tests inject their own store and are unaffected.
_store: VectorStore | None = None


def create_vector_store(settings: Settings | None = None) -> VectorStore:
    """Return the shared configured vector store (Pinecone if a key is set).

    Imports Pinecone lazily so the in-memory path has no hard dependency on the
    SDK being importable at call time.
    """
    global _store
    if _store is not None:
        return _store

    settings = settings or get_settings()
    if settings.pinecone_api_key:
        from app.integrations.vectorstore.pinecone_store import PineconeVectorStore

        logger.info("using Pinecone vector store (index=%s)", settings.pinecone_index)
        _store = PineconeVectorStore(
            api_key=settings.pinecone_api_key,
            index_name=settings.pinecone_index,
            dimension=settings.embedding_dimension,
            cloud=settings.pinecone_cloud,
            region=settings.pinecone_region,
        )
    else:
        logger.info("using in-memory vector store (no PINECONE_API_KEY configured)")
        _store = InMemoryVectorStore()
    return _store
