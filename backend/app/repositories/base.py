"""Abstract base repository.

The repository layer isolates data access from business logic. This generic base
provides the common async CRUD operations every concrete repository needs, so
future repositories (UserRepository, TripRepository, ...) only declare their
model and add bespoke queries — reducing duplication.

No concrete models exist yet (Sprint 1.2); this is the reusable scaffold they
will build on.
"""

from typing import Generic, TypeVar

from sqlalchemy import delete as sql_delete
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic async repository for a single ORM model.

    Args:
        session: The request-scoped async session (injected, never created here).
        model: The ORM model class this repository manages.
    """

    def __init__(self, session: AsyncSession, model: type[ModelType]) -> None:
        self.session = session
        self.model = model

    async def get(self, id_: object) -> ModelType | None:
        """Return a single row by primary key, or ``None`` if absent."""
        return await self.session.get(self.model, id_)

    async def list(self, *, limit: int = 100, offset: int = 0) -> list[ModelType]:
        """Return a page of rows."""
        result = await self.session.execute(select(self.model).limit(limit).offset(offset))
        return list(result.scalars().all())

    async def add(self, instance: ModelType) -> ModelType:
        """Persist a new instance and flush so it gets its generated fields."""
        self.session.add(instance)
        await self.session.flush()
        return instance

    async def delete(self, id_: object) -> None:
        """Delete a row by primary key."""
        await self.session.execute(sql_delete(self.model).where(self.model.id == id_))  # type: ignore[attr-defined]
