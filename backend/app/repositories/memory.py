"""Repository for memory metadata rows (PostgreSQL)."""

import uuid

from sqlalchemy import delete as sql_delete
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.memory import MemoryRecord, MemoryType
from app.repositories.base import BaseRepository


class MemoryRepository(BaseRepository[MemoryRecord]):
    """Data access for :class:`MemoryRecord`, always scoped to a user."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, MemoryRecord)

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        *,
        limit: int = 50,
        memory_type: MemoryType | None = None,
    ) -> list[MemoryRecord]:
        stmt = select(MemoryRecord).where(MemoryRecord.user_id == user_id)
        if memory_type is not None:
            stmt = stmt.where(MemoryRecord.memory_type == memory_type)
        stmt = stmt.order_by(MemoryRecord.created_at.desc()).limit(limit)
        return list((await self.session.execute(stmt)).scalars().all())

    async def find_duplicate(
        self, user_id: uuid.UUID, memory_type: MemoryType, content: str
    ) -> MemoryRecord | None:
        """Return an existing memory with identical (trimmed, case-insensitive)
        content of the same type — so the same fact isn't remembered again and
        again. Returns None when this is genuinely new."""
        normalized = content.strip().lower()
        if not normalized:
            return None
        stmt = (
            select(MemoryRecord)
            .where(
                MemoryRecord.user_id == user_id,
                MemoryRecord.memory_type == memory_type,
                func.lower(func.trim(MemoryRecord.content)) == normalized,
            )
            .limit(1)
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_for_user(self, user_id: uuid.UUID, record_id: uuid.UUID) -> MemoryRecord | None:
        stmt = select(MemoryRecord).where(
            MemoryRecord.id == record_id, MemoryRecord.user_id == user_id
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def delete_for_user(self, user_id: uuid.UUID, record_id: uuid.UUID) -> None:
        await self.session.execute(
            sql_delete(MemoryRecord).where(
                MemoryRecord.id == record_id, MemoryRecord.user_id == user_id
            )
        )

    @staticmethod
    def _scope(user_id: uuid.UUID, only_preferences: bool | None) -> list:
        """Where-clauses for a clear scope.

        ``only_preferences``: True → just preferences; False → everything *but*
        preferences (trips/history); None → all of the user's memories.
        """
        clauses = [MemoryRecord.user_id == user_id]
        if only_preferences is True:
            clauses.append(MemoryRecord.memory_type == MemoryType.USER_PREFERENCE)
        elif only_preferences is False:
            clauses.append(MemoryRecord.memory_type != MemoryType.USER_PREFERENCE)
        return clauses

    async def vector_ids_for_scope(
        self, user_id: uuid.UUID, *, only_preferences: bool | None = None
    ) -> list[str]:
        """Vector ids for the scope, so the paired vectors can be purged too."""
        stmt = select(MemoryRecord.vector_id).where(*self._scope(user_id, only_preferences))
        return [vid for vid in (await self.session.execute(stmt)).scalars().all() if vid]

    async def delete_all_for_user(
        self, user_id: uuid.UUID, *, only_preferences: bool | None = None
    ) -> int:
        """Delete the user's memory rows in the given scope; returns the count."""
        result = await self.session.execute(
            sql_delete(MemoryRecord).where(*self._scope(user_id, only_preferences))
        )
        return result.rowcount or 0
