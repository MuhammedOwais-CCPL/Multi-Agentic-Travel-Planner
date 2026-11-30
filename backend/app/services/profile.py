"""Profile service — read/update a user's long-term travel preferences.

Backs the Settings page. Preferences are a one-to-one extension of the user;
this service get-or-creates the row and applies partial updates (only fields
present in the payload), so the UI can save one section at a time.
"""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user_preference import UserPreference
from app.repositories.user_preference import UserPreferenceRepository
from app.schemas.profile import PreferencesUpdate, PreferencesView


def _view(pref: UserPreference | None) -> PreferencesView:
    if pref is None:
        return PreferencesView()
    return PreferencesView(
        preferred_budget_range=pref.preferred_budget_range,
        preferred_accommodation=pref.preferred_accommodation,
        travel_style=pref.travel_style,
        favorite_destinations=pref.favorite_destinations or [],
        preferred_airlines=pref.preferred_airlines or [],
    )


class ProfileService:
    """Read and update a user's travel preferences."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserPreferenceRepository(session)

    async def get(self, *, user_id: str) -> PreferencesView:
        pref = await self.repo.get_for_user(uuid.UUID(user_id))
        return _view(pref)

    async def update(self, *, user_id: str, payload: PreferencesUpdate) -> PreferencesView:
        uid = uuid.UUID(user_id)
        pref = await self.repo.get_for_user(uid)
        if pref is None:
            pref = UserPreference(user_id=uid)
            self.session.add(pref)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(pref, key, value)
        await self.session.commit()
        await self.session.refresh(pref)
        return _view(pref)
