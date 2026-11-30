"""Vector store interface.

The Memory Service depends on this abstraction, not on Pinecone, so the backing
store (Pinecone, in-memory, future Qdrant) is swappable. All operations are
namespace-scoped to guarantee per-user isolation.
"""

from abc import ABC, abstractmethod
from typing import Any

from app.integrations.vectorstore.schemas import VectorMatch, VectorRecord


class VectorStore(ABC):
    """Namespace-scoped vector storage and similarity search."""

    name: str = "base"

    @abstractmethod
    async def upsert(self, *, namespace: str, records: list[VectorRecord]) -> None:
        """Insert or update vectors in a namespace."""

    @abstractmethod
    async def query(
        self,
        *,
        namespace: str,
        vector: list[float],
        top_k: int = 5,
        metadata_filter: dict[str, Any] | None = None,
    ) -> list[VectorMatch]:
        """Return the most similar vectors in a namespace."""

    @abstractmethod
    async def delete(self, *, namespace: str, ids: list[str]) -> None:
        """Delete vectors by id within a namespace."""

    @abstractmethod
    async def delete_namespace(self, *, namespace: str) -> None:
        """Delete an entire namespace (e.g. all of a user's memory)."""

    @abstractmethod
    async def health(self) -> bool:
        """Return True if the store is reachable."""
