"""Memory manager — orchestrates all memory operations.

The single entry point for storing and recalling memories. It embeds content via
the EmbeddingService and persists vectors via the VectorStore, scoping every
operation to the user's namespace (strict per-user isolation). Agents never call
this directly — :class:`MemoryService` composes this with the PostgreSQL
``memory_records`` repository so vectors and authoritative metadata stay in sync.
"""

import logging
import uuid

from app.integrations.vectorstore import VectorRecord, VectorStore, create_vector_store
from app.services.memory.embeddings import EmbeddingService
from app.services.memory.schemas import MemoryHit, MemoryItem, MemoryType
from app.services.memory.utils import user_namespace

logger = logging.getLogger("app.memory")

# Metadata keys the manager owns (everything else is user-supplied metadata).
_RESERVED = {"user_id", "memory_type", "content", "source", "created_at", "conversation_id"}


class MemoryManager:
    """Store and recall user memories with per-user isolation."""

    def __init__(
        self,
        *,
        embeddings: EmbeddingService | None = None,
        store: VectorStore | None = None,
    ) -> None:
        self.embeddings = embeddings or EmbeddingService()
        self.store = store or create_vector_store()

    async def remember(
        self,
        *,
        user_id: str,
        memory_type: MemoryType,
        content: str,
        conversation_id: str | None = None,
        source: str = "system",
        metadata: dict[str, str] | None = None,
    ) -> MemoryItem:
        """Embed and store a single memory; returns the stored item."""
        item = MemoryItem(
            id=uuid.uuid4().hex,
            user_id=user_id,
            memory_type=memory_type,
            content=content,
            conversation_id=conversation_id,
            source=source,
            metadata=metadata or {},
        )
        vector = (await self.embeddings.embed_documents([content]))[0]
        md: dict[str, str] = {
            "user_id": user_id,
            "memory_type": memory_type.value,
            "content": content,
            "source": source,
            "created_at": item.created_at,
        }
        if conversation_id:
            md["conversation_id"] = conversation_id
        md.update(item.metadata)
        await self.store.upsert(
            namespace=user_namespace(user_id),
            records=[VectorRecord(id=item.id, values=vector, metadata=md)],
        )
        logger.info(
            "memory_stored",
            extra={"user_id": user_id, "memory_type": memory_type.value, "memory_id": item.id},
        )
        return item

    async def recall(
        self,
        *,
        user_id: str,
        query: str,
        memory_type: MemoryType | None = None,
        top_k: int = 5,
    ) -> list[MemoryHit]:
        """Semantic search within the user's namespace (optionally by type)."""
        vector = await self.embeddings.embed_query(query)
        metadata_filter = {"memory_type": memory_type.value} if memory_type else None
        matches = await self.store.query(
            namespace=user_namespace(user_id),
            vector=vector,
            top_k=top_k,
            metadata_filter=metadata_filter,
        )
        hits: list[MemoryHit] = []
        for match in matches:
            md = match.metadata
            item = MemoryItem(
                id=match.id,
                user_id=str(md.get("user_id", user_id)),
                memory_type=MemoryType(str(md.get("memory_type", "conversation"))),
                content=str(md.get("content", "")),
                conversation_id=md.get("conversation_id"),
                source=str(md.get("source", "system")),
                created_at=str(md.get("created_at", "")),
                metadata={k: str(v) for k, v in md.items() if k not in _RESERVED},
            )
            hits.append(MemoryHit(item=item, score=match.score))
        return hits

    async def forget(self, *, user_id: str, ids: list[str]) -> None:
        await self.store.delete(namespace=user_namespace(user_id), ids=ids)

    async def forget_all(self, *, user_id: str) -> None:
        await self.store.delete_namespace(namespace=user_namespace(user_id))

    async def health(self) -> bool:
        return await self.store.health()
