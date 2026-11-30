"""ProfileService tests (travel preferences persistence via SQLite)."""

import uuid

from app.schemas.profile import PreferencesUpdate
from app.services.profile import ProfileService
from sqlalchemy.ext.asyncio import AsyncSession


async def test_get_defaults_empty(session: AsyncSession) -> None:
    svc = ProfileService(session)
    prefs = await svc.get(user_id=str(uuid.uuid4()))
    assert prefs.favorite_destinations == []
    assert prefs.travel_style is None


async def test_update_creates_then_partial_updates(session: AsyncSession) -> None:
    svc = ProfileService(session)
    uid = str(uuid.uuid4())

    saved = await svc.update(
        user_id=uid,
        payload=PreferencesUpdate(travel_style="relaxed", favorite_destinations=["Kyoto"]),
    )
    assert saved.travel_style == "relaxed"
    assert saved.favorite_destinations == ["Kyoto"]

    # Partial update leaves untouched fields intact.
    updated = await svc.update(
        user_id=uid, payload=PreferencesUpdate(preferred_accommodation="hotel")
    )
    assert updated.preferred_accommodation == "hotel"
    assert updated.travel_style == "relaxed"  # preserved
    assert updated.favorite_destinations == ["Kyoto"]  # preserved


async def test_preferences_are_user_scoped(session: AsyncSession) -> None:
    svc = ProfileService(session)
    a, b = str(uuid.uuid4()), str(uuid.uuid4())
    await svc.update(user_id=a, payload=PreferencesUpdate(travel_style="luxury"))
    b_prefs = await svc.get(user_id=b)
    assert b_prefs.travel_style is None
