"""TripService tests (PostgreSQL persistence via SQLite)."""

import uuid
from datetime import date

from app.schemas.trip import TripCreate
from app.services.trip import TripService
from sqlalchemy.ext.asyncio import AsyncSession


def _payload(**over: object) -> TripCreate:
    base: dict[str, object] = {
        "destination": "Kyoto",
        "departure_date": date(2026, 10, 1),
        "return_date": date(2026, 10, 10),
        "total_budget": 2500.0,
        "estimated_cost": 2300.0,
        "currency": "USD",
        "summary": "10 days of food, history and photography.",
    }
    base.update(over)
    return TripCreate(**base)  # type: ignore[arg-type]


async def test_create_persists_trip_with_budget_and_lists(session: AsyncSession) -> None:
    svc = TripService(session)
    uid = str(uuid.uuid4())

    saved = await svc.create_for_user(user_id=uid, payload=_payload())
    assert saved.destination == "Kyoto"
    assert saved.total_budget == 2500.0
    assert saved.estimated_cost == 2300.0
    assert saved.currency == "USD"
    assert saved.summary and "photography" in saved.summary

    trips = await svc.list_for_user(user_id=uid)
    assert len(trips) == 1
    assert trips[0].id == saved.id


async def test_trips_are_user_scoped(session: AsyncSession) -> None:
    svc = TripService(session)
    a, b = str(uuid.uuid4()), str(uuid.uuid4())
    await svc.create_for_user(user_id=a, payload=_payload(destination="Lisbon"))
    await svc.create_for_user(user_id=b, payload=_payload(destination="Oslo"))

    a_trips = await svc.list_for_user(user_id=a)
    assert [t.destination for t in a_trips] == ["Lisbon"]
    # b cannot see a's trip
    assert await svc.get_for_user(user_id=b, trip_id=a_trips[0].id) is None


async def test_delete_removes_trip(session: AsyncSession) -> None:
    svc = TripService(session)
    uid = str(uuid.uuid4())
    saved = await svc.create_for_user(user_id=uid, payload=_payload(destination="Rome"))

    assert await svc.delete_for_user(user_id=uid, trip_id=saved.id) is True
    assert await svc.list_for_user(user_id=uid) == []
    # deleting again is a no-op (already gone)
    assert await svc.delete_for_user(user_id=uid, trip_id=saved.id) is False
