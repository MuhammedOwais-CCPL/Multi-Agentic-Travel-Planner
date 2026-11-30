"""Saved place service — persistence for a user's saved destinations.

Idempotent on (user, slug): saving the same city twice returns the existing row
rather than erroring, so the UI's optimistic toggle stays consistent.
"""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.saved_place import SavedPlace
from app.repositories.saved_place import SavedPlaceRepository
from app.schemas.saved_place import SavedPlaceCreate, SavedPlaceView


def _slug(city: str) -> str:
    return city.strip().lower()


def _to_view(place: SavedPlace) -> SavedPlaceView:
    return SavedPlaceView(
        id=str(place.id),
        slug=place.slug,
        city=place.city,
        country=place.country,
        tagline=place.tagline,
        image_url=place.image_url,
        created_at=place.created_at,
    )


class SavedPlaceService:
    """Create, list, and delete a user's saved places."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = SavedPlaceRepository(session)

    async def save_for_user(self, *, user_id: str, payload: SavedPlaceCreate) -> SavedPlaceView:
        uid = uuid.UUID(user_id)
        slug = _slug(payload.city)
        existing = await self.repo.get_by_slug(uid, slug)
        if existing is not None:
            return _to_view(existing)
        place = SavedPlace(
            user_id=uid,
            slug=slug,
            city=payload.city.strip(),
            country=payload.country,
            tagline=payload.tagline,
            image_url=payload.image_url,
        )
        await self.repo.add(place)
        await self.session.commit()
        await self.session.refresh(place)
        return _to_view(place)

    async def list_for_user(self, *, user_id: str, limit: int = 200) -> list[SavedPlaceView]:
        places = await self.repo.list_for_user(uuid.UUID(user_id), limit=limit)
        return [_to_view(p) for p in places]

    async def delete_for_user(self, *, user_id: str, slug: str) -> bool:
        uid = uuid.UUID(user_id)
        existing = await self.repo.get_by_slug(uid, _slug(slug))
        if existing is None:
            return False
        await self.repo.delete_by_slug(uid, _slug(slug))
        await self.session.commit()
        return True
