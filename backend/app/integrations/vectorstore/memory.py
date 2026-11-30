"""In-memory vector store (offline fallback / tests).

Process-local cosine-similarity search with namespace isolation and simple
metadata equality filtering. Not persistent — data is lost on restart — but lets
the entire memory layer run and be tested without Pinecone.
"""

import math
from typing import Any

from app.integrations.vectorstore.base import VectorStore
from app.integrations.vectorstore.schemas import VectorMatch, VectorRecord


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


class InMemoryVectorStore(VectorStore):
    name = "in-memory"

    def __init__(self) -> None:
        # namespace -> id -> (values, metadata)
        self._data: dict[str, dict[str, tuple[list[float], dict[str, Any]]]] = {}

    async def upsert(self, *, namespace: str, records: list[VectorRecord]) -> None:
        ns = self._data.setdefault(namespace, {})
        for record in records:
            ns[record.id] = (record.values, record.metadata)

    async def query(
        self,
        *,
        namespace: str,
        vector: list[float],
        top_k: int = 5,
        metadata_filter: dict[str, Any] | None = None,
    ) -> list[VectorMatch]:
        ns = self._data.get(namespace, {})
        matches: list[VectorMatch] = []
        for vid, (values, metadata) in ns.items():
            if metadata_filter and any(metadata.get(k) != v for k, v in metadata_filter.items()):
                continue
            matches.append(VectorMatch(id=vid, score=_cosine(vector, values), metadata=metadata))
        matches.sort(key=lambda m: m.score, reverse=True)
        return matches[:top_k]

    async def delete(self, *, namespace: str, ids: list[str]) -> None:
        ns = self._data.get(namespace, {})
        for vid in ids:
            ns.pop(vid, None)

    async def delete_namespace(self, *, namespace: str) -> None:
        self._data.pop(namespace, None)

    async def health(self) -> bool:
        return True
