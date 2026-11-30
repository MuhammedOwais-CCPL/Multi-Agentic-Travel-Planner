"""Repository for trips (PostgreSQL), always scoped to a user."""

import uuid
from datetime import date

from sqlalchemy import delete as sql_delete
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.trip import Trip
from app.repositories.base import BaseRepository


class TripRepository(BaseRepository[Trip]):
    """Data access for :class:`Trip`, scoped to the owning user."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Trip)

    async def list_for_user(self, user_id: uuid.UUID, *, limit: int = 100) -> list[Trip]:
        stmt = (
            select(Trip)
            .where(Trip.user_id == user_id, Trip.is_deleted.is_(False))
            .options(selectinload(Trip.budget))
            .order_by(Trip.created_at.desc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def find_match(
        self, user_id: uuid.UUID, destination: str, departure_date: date | None
    ) -> Trip | None:
        """Most recent non-deleted trip with the same destination + departure.

        Used to upsert auto-saved plans so re-running/expanding the same trip
        updates one card instead of spawning duplicates.
        """
        stmt = (
            select(Trip)
            .where(
                Trip.user_id == user_id,
                Trip.is_deleted.is_(False),
                Trip.destination == destination,
                Trip.departure_date.is_(departure_date)
                if departure_date is None
                else Trip.departure_date == departure_date,
            )
            .options(selectinload(Trip.budget))
            .order_by(Trip.created_at.desc())
            .limit(1)
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_for_user(self, user_id: uuid.UUID, trip_id: uuid.UUID) -> Trip | None:
        stmt = (
            select(Trip)
            .where(Trip.id == trip_id, Trip.user_id == user_id, Trip.is_deleted.is_(False))
            .options(selectinload(Trip.budget))
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def delete_for_user(self, user_id: uuid.UUID, trip_id: uuid.UUID) -> None:
        await self.session.execute(
            sql_delete(Trip).where(Trip.id == trip_id, Trip.user_id == user_id)
        )
