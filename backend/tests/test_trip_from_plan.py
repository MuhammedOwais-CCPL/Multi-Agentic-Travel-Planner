"""Tests for deriving a persistable trip from a completed plan + upsert dedup."""

import uuid

from app.agents.schemas import PlanningRequest
from app.schemas.trip import TripCreate
from app.services.trip import TripService
from app.services.trip_from_plan import build_trip_create_from_plan
from sqlalchemy.ext.asyncio import AsyncSession


def _final(**over: object) -> dict[str, object]:
    base = {
        "status": "complete",
        "headline": "5 days in Paris",
        "message": "A dreamy trip.",
        "agents": {
            "flight": {
                "data": {"flights": {"options": [{"origin": "Lahore", "destination": "Paris"}]}}
            },
            "budget": {
                "data": {
                    # Estimate is the cost in USD; `display` is that cost in the
                    # traveller's currency; `budget` is their stated budget (same
                    # currency as display).
                    "estimate": {
                        "currency": "USD",
                        "total": 1500.0,
                        "breakdown": {"flights": 525, "stay": 450, "food": 300},
                    },
                    "converted": {
                        "converted": 1400.0,
                        "to_currency": "EUR",
                        "rate": 0.9333,
                        "is_live": True,
                    },
                    "display": {
                        "currency": "EUR",
                        "total": 1400.0,
                        "breakdown": {"flights": 490.0, "stay": 420.0, "food": 280.0},
                        "is_live": True,
                    },
                    "budget": 2000.0,
                    "over_budget": False,
                }
            },
            "planner": {
                "data": {
                    "outline": {
                        "days": ["Day 1", "Day 2"],
                        "detailed": [
                            {"date": "2026-05-01", "title": "Arrival", "morning": "Cafe"},
                            {"date": "2026-05-02", "title": "Louvre", "morning": "Museum"},
                        ],
                    }
                }
            },
        },
    }
    base.update(over)
    return base


def test_build_trip_maps_all_fields() -> None:
    tc = build_trip_create_from_plan(PlanningRequest(message="paris"), _final())
    assert tc is not None
    assert tc.destination == "Paris"
    assert tc.origin == "Lahore"
    assert str(tc.departure_date) == "2026-05-01"
    assert str(tc.return_date) == "2026-05-02"
    assert tc.total_budget == 2000.0  # the traveller's stated budget
    assert tc.estimated_cost == 1400.0  # cost converted into their currency
    assert tc.currency == "EUR"  # everything shown in the traveller's currency
    assert tc.itinerary == ["Day 1", "Day 2"]
    assert len(tc.detailed_itinerary) == 2
    assert tc.budget_breakdown == {"flights": 490.0, "stay": 420.0, "food": 280.0}
    # The full recommendations are captured for the saved itinerary.
    assert "flights" in tc.recommendations
    assert tc.recommendations["flights"]["options"][0]["destination"] == "Paris"


def test_build_trip_none_for_clarification_or_no_destination() -> None:
    assert (
        build_trip_create_from_plan(PlanningRequest(message="x"), {"status": "needs_clarification"})
        is None
    )
    assert (
        build_trip_create_from_plan(
            PlanningRequest(message="x"), {"status": "complete", "agents": {}}
        )
        is None
    )


def test_build_trip_falls_back_to_request_fields() -> None:
    req = PlanningRequest(
        message="trip",
        destination="Rome",
        origin="NYC",
        start_date="2026-06-01",
        end_date="2026-06-05",
    )
    tc = build_trip_create_from_plan(req, {"status": "complete", "headline": "Rome", "agents": {}})
    assert tc is not None and tc.destination == "Rome" and tc.origin == "NYC"
    assert str(tc.departure_date) == "2026-06-01"


async def test_upsert_updates_instead_of_duplicating(session: AsyncSession) -> None:
    svc = TripService(session)
    uid = str(uuid.uuid4())
    payload = TripCreate(
        destination="Paris",
        departure_date="2026-05-01",  # type: ignore[arg-type]
        total_budget=2000.0,
        summary="v1",
    )
    a = await svc.upsert_for_user(user_id=uid, payload=payload)
    # Same destination + departure -> updates the same trip.
    b = await svc.upsert_for_user(
        user_id=uid,
        payload=TripCreate(
            destination="Paris",
            departure_date="2026-05-01",  # type: ignore[arg-type]
            total_budget=3000.0,
            summary="v2",
        ),
    )
    assert a.id == b.id
    trips = await svc.list_for_user(user_id=uid)
    assert len(trips) == 1
    assert trips[0].summary == "v2" and trips[0].total_budget == 3000.0


async def test_upsert_creates_new_for_different_dates(session: AsyncSession) -> None:
    svc = TripService(session)
    uid = str(uuid.uuid4())
    await svc.upsert_for_user(
        user_id=uid,
        payload=TripCreate(destination="Paris", departure_date="2026-05-01"),  # type: ignore[arg-type]
    )
    await svc.upsert_for_user(
        user_id=uid,
        payload=TripCreate(destination="Paris", departure_date="2026-09-01"),  # type: ignore[arg-type]
    )
    assert len(await svc.list_for_user(user_id=uid)) == 2
