"""Pinecone vector store provider.

Wraps the (synchronous) Pinecone SDK behind our async ``VectorStore`` interface
via ``asyncio.to_thread``. The serverless index is created lazily on first use if
it doesn't exist. Activated by the factory only when ``PINECONE_API_KEY`` is set;
otherwise the in-memory store is used.
"""

import asyncio
import logging
from typing import Any

from pinecone import Pinecone, ServerlessSpec  # type: ignore[import-untyped]

from app.integrations.vectorstore.base import VectorStore
from app.integrations.vectorstore.exceptions import VectorStoreError
from app.integrations.vectorstore.schemas import VectorMatch, VectorRecord

logger = logging.getLogger("app.vectorstore")


class PineconeVectorStore(VectorStore):
    name = "pinecone"

    def __init__(
        self,
        *,
        api_key: str,
        index_name: str,
        dimension: int,
        cloud: str = "aws",
        region: str = "us-east-1",
    ) -> None:
        self._index_name = index_name
        self._dimension = dimension
        self._cloud = cloud
        self._region = region
        self._client = Pinecone(api_key=api_key)
        self._index: Any | None = None

    def _ensure_index_sync(self) -> Any:
        if self._index is not None:
            return self._index
        names = self._client.list_indexes().names()
        if self._index_name not in names:
            logger.info("creating pinecone index %s", self._index_name)
            self._client.create_index(
                name=self._index_name,
                dimension=self._dimension,
                metric="cosine",
                spec=ServerlessSpec(cloud=self._cloud, region=self._region),
            )
        self._index = self._client.Index(self._index_name)
        return self._index

    async def _index_handle(self) -> Any:
        try:
            return await asyncio.to_thread(self._ensure_index_sync)
        except Exception as exc:  # noqa: BLE001
            raise VectorStoreError(f"Pinecone index unavailable: {exc}") from exc

    async def upsert(self, *, namespace: str, records: list[VectorRecord]) -> None:
        if not records:
            return
        index = await self._index_handle()
        vectors = [{"id": r.id, "values": r.values, "metadata": r.metadata} for r in records]
        try:
            await asyncio.to_thread(index.upsert, vectors=vectors, namespace=namespace)
        except Exception as exc:  # noqa: BLE001
            raise VectorStoreError(f"Pinecone upsert failed: {exc}") from exc

    async def query(
        self,
        *,
        namespace: str,
        vector: list[float],
        top_k: int = 5,
        metadata_filter: dict[str, Any] | None = None,
    ) -> list[VectorMatch]:
        index = await self._index_handle()
        try:
            response = await asyncio.to_thread(
                index.query,
                vector=vector,
                top_k=top_k,
                namespace=namespace,
                include_metadata=True,
                filter=metadata_filter,
            )
        except Exception as exc:  # noqa: BLE001
            raise VectorStoreError(f"Pinecone query failed: {exc}") from exc
        matches = response.get("matches", []) if isinstance(response, dict) else response.matches
        return [
            VectorMatch(id=m["id"], score=m["score"], metadata=m.get("metadata") or {})
            for m in matches
        ]

    async def delete(self, *, namespace: str, ids: list[str]) -> None:
        index = await self._index_handle()
        await asyncio.to_thread(index.delete, ids=ids, namespace=namespace)

    async def delete_namespace(self, *, namespace: str) -> None:
        index = await self._index_handle()
        await asyncio.to_thread(index.delete, delete_all=True, namespace=namespace)

    async def health(self) -> bool:
        try:
            await self._index_handle()
            return True
        except VectorStoreError:
            return False
