"""Repository for saved places (PostgreSQL), always scoped to a user."""

import uuid

from sqlalchemy import delete as sql_delete
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.saved_place import SavedPlace
from app.repositories.base import BaseRepository


class SavedPlaceRepository(BaseRepository[SavedPlace]):
    """Data access for :class:`SavedPlace`, scoped to the owning user."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SavedPlace)

    async def list_for_user(self, user_id: uuid.UUID, *, limit: int = 200) -> list[SavedPlace]:
        stmt = (
            select(SavedPlace)
            .where(SavedPlace.user_id == user_id)
            .order_by(SavedPlace.created_at.desc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_by_slug(self, user_id: uuid.UUID, slug: str) -> SavedPlace | None:
        stmt = select(SavedPlace).where(
            SavedPlace.user_id == user_id, SavedPlace.slug == slug
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def delete_by_slug(self, user_id: uuid.UUID, slug: str) -> None:
        await self.session.execute(
            sql_delete(SavedPlace).where(
                SavedPlace.user_id == user_id, SavedPlace.slug == slug
            )
        )
