"""Repository for user travel preferences (one-to-one with User)."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user_preference import UserPreference
from app.repositories.base import BaseRepository


class UserPreferenceRepository(BaseRepository[UserPreference]):
    """Data access for :class:`UserPreference`, scoped to the owning user."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, UserPreference)

    async def get_for_user(self, user_id: uuid.UUID) -> UserPreference | None:
        stmt = select(UserPreference).where(UserPreference.user_id == user_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()
