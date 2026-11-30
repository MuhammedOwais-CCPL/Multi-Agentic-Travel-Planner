"""Profile / preferences endpoints (API v1).

Read and update the authenticated user's long-term travel preferences (budget
range, accommodation, travel style, favourite destinations, airlines). These feed
personalization alongside the AI travel memory.
"""

from fastapi import APIRouter

from app.core.dependencies import DBSessionDep
from app.core.dependencies.auth import ActiveUser
from app.schemas.profile import PreferencesUpdate, PreferencesView
from app.schemas.response import APIResponse
from app.services.profile import ProfileService

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get(
    "/preferences",
    response_model=APIResponse[PreferencesView],
    summary="Get my travel preferences",
)
async def get_preferences(user: ActiveUser, session: DBSessionDep) -> APIResponse[PreferencesView]:
    service = ProfileService(session)
    prefs = await service.get(user_id=str(user.id))
    return APIResponse(message="Your preferences.", data=prefs)


@router.put(
    "/preferences",
    response_model=APIResponse[PreferencesView],
    summary="Update my travel preferences",
)
async def update_preferences(
    payload: PreferencesUpdate, user: ActiveUser, session: DBSessionDep
) -> APIResponse[PreferencesView]:
    service = ProfileService(session)
    prefs = await service.update(user_id=str(user.id), payload=payload)
    return APIResponse(message="Preferences saved.", data=prefs)
