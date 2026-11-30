"""Vector store integration package (provider-agnostic).

Memory Service → VectorStore → (Pinecone | in-memory). All ops are
namespace-scoped for per-user isolation.
"""

from app.integrations.vectorstore.base import VectorStore
from app.integrations.vectorstore.exceptions import VectorStoreError
from app.integrations.vectorstore.factory import create_vector_store
from app.integrations.vectorstore.schemas import VectorMatch, VectorRecord

__all__ = [
    "VectorMatch",
    "VectorRecord",
    "VectorStore",
    "VectorStoreError",
    "create_vector_store",
]
