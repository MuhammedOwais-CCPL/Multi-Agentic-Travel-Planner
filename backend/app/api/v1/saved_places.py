"""Saved places endpoints (API v1).

Persist and manage the destinations a user saves for later (from Explore or the
dashboard). All operations are strictly scoped to the authenticated user. The
delete key is the place ``slug`` (lowercased city), matching the frontend id.
"""

from fastapi import APIRouter

from app.core.dependencies import DBSessionDep
from app.core.dependencies.auth import ActiveUser
from app.exceptions import NotFoundError
from app.schemas.response import APIResponse
from app.schemas.saved_place import SavedPlaceCreate, SavedPlaceView
from app.services.saved_place import SavedPlaceService

router = APIRouter(prefix="/saved-places", tags=["saved-places"])


@router.post("", response_model=APIResponse[SavedPlaceView], summary="Save a place")
async def save_place(
    payload: SavedPlaceCreate, user: ActiveUser, session: DBSessionDep
) -> APIResponse[SavedPlaceView]:
    service = SavedPlaceService(session)
    place = await service.save_for_user(user_id=str(user.id), payload=payload)
    return APIResponse(message="Place saved.", data=place)


@router.get("", response_model=APIResponse[list[SavedPlaceView]], summary="List saved places")
async def list_places(
    user: ActiveUser, session: DBSessionDep, limit: int = 200
) -> APIResponse[list[SavedPlaceView]]:
    service = SavedPlaceService(session)
    places = await service.list_for_user(user_id=str(user.id), limit=limit)
    return APIResponse(message="Your saved places.", data=places)


@router.delete("/{slug}", response_model=APIResponse[None], summary="Remove a saved place")
async def delete_place(
    slug: str, user: ActiveUser, session: DBSessionDep
) -> APIResponse[None]:
    service = SavedPlaceService(session)
    deleted = await service.delete_for_user(user_id=str(user.id), slug=slug)
    if not deleted:
        raise NotFoundError("Saved place not found.")
    return APIResponse(message="Removed.", data=None)
