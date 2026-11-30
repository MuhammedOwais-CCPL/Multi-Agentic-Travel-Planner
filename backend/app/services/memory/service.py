"""Memory service — orchestrates PostgreSQL metadata + vector storage.

The DB-backed entry point used by the API and the planner: it stores both the
authoritative ``MemoryRecord`` (Postgres) and the embedding (vector store) under
a shared id, recalls semantically (vector), lists recent (Postgres), and deletes
from both. Always scoped to a user.
"""

import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.memory import MemoryRecord, MemoryType
from app.repositories.memory import MemoryRepository
from app.services.memory.manager import MemoryManager
from app.services.memory.schemas import MemoryHit, MemoryItem
from app.utils.datetime import utcnow

logger = logging.getLogger("app.memory")


def _as_uuid(value: str | uuid.UUID) -> uuid.UUID:
    return value if isinstance(value, uuid.UUID) else uuid.UUID(value)


class MemoryService:
    """DB + vector orchestration for a user's memories."""

    def __init__(self, session: AsyncSession, *, manager: MemoryManager | None = None) -> None:
        self.session = session
        self.repo = MemoryRepository(session)
        self.manager = manager or MemoryManager()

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
        # Don't remember the same fact twice: if an identical memory of this type
        # already exists for the user, return it instead of storing a duplicate
        # (and skip the redundant embedding write).
        existing = await self.repo.find_duplicate(_as_uuid(user_id), memory_type, content)
        if existing is not None:
            logger.debug("skipping duplicate memory for user %s (%s)", user_id, memory_type)
            return MemoryItem(
                id=existing.vector_id,
                user_id=user_id,
                memory_type=memory_type,
                content=existing.content,
                conversation_id=(
                    str(existing.conversation_id) if existing.conversation_id else None
                ),
                source=existing.source,
                created_at=existing.created_at.isoformat() if existing.created_at else utcnow().isoformat(),
            )

        item = await self.manager.remember(
            user_id=user_id,
            memory_type=memory_type,
            content=content,
            conversation_id=conversation_id,
            source=source,
            metadata=metadata,
        )
        record = MemoryRecord(
            user_id=_as_uuid(user_id),
            conversation_id=_as_uuid(conversation_id) if conversation_id else None,
            memory_type=memory_type,
            content=content,
            source=source,
            vector_id=item.id,
        )
        await self.repo.add(record)
        await self.session.commit()
        return item

    async def recall(
        self,
        *,
        user_id: str,
        query: str,
        memory_type: MemoryType | None = None,
        top_k: int = 5,
    ) -> list[MemoryHit]:
        return await self.manager.recall(
            user_id=user_id, query=query, memory_type=memory_type, top_k=top_k
        )

    async def list_recent(
        self, *, user_id: str, limit: int = 50, memory_type: MemoryType | None = None
    ) -> list[MemoryRecord]:
        return await self.repo.list_for_user(
            _as_uuid(user_id), limit=limit, memory_type=memory_type
        )

    async def delete(self, *, user_id: str, record_id: str) -> bool:
        record = await self.repo.get_for_user(_as_uuid(user_id), _as_uuid(record_id))
        if record is None:
            return False
        await self.manager.forget(user_id=user_id, ids=[record.vector_id])
        await self.repo.delete_for_user(_as_uuid(user_id), _as_uuid(record_id))
        await self.session.commit()
        return True

    async def clear(self, *, user_id: str, scope: str = "all") -> int:
        """Forget the user's memories in a scope — both vectors and DB rows.

        ``scope``: "all" (everything), "preferences" (just remembered
        preferences), or "memories" (trips/history but keep preferences). The two
        are cleared independently so one button never wipes the other. Vector
        purge is best-effort: a vector-store hiccup must not leave DB rows behind.
        """
        only_pref = {"all": None, "preferences": True, "memories": False}.get(scope)
        uid = _as_uuid(user_id)
        try:
            if only_pref is None:
                await self.manager.forget_all(user_id=user_id)
            else:
                ids = await self.repo.vector_ids_for_scope(uid, only_preferences=only_pref)
                if ids:
                    await self.manager.forget(user_id=user_id, ids=ids)
        except Exception as exc:  # noqa: BLE001 — DB is the source of truth
            logger.warning("vector purge failed during clear: %s", exc)
        count = await self.repo.delete_all_for_user(uid, only_preferences=only_pref)
        await self.session.commit()
        return count
