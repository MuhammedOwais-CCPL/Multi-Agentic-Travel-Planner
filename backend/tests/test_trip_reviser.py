"""Conversational itinerary editing (TripReviser) — with a stub LLM."""

import uuid
from typing import Any, cast

from app.agents.domain import DayPlan
from app.integrations.llm import LLMService
from app.schemas.trip import TripCreate
from app.services.trip import TripService
from app.services.trip_reviser import TripReviser, TripRevision
from sqlalchemy.ext.asyncio import AsyncSession


class _StubLLM:
    """Returns a fixed revision that drops the Eiffel Tower."""

    def __init__(self, revision: TripRevision) -> None:
        self._revision = revision

    async def complete_structured(self, **_kwargs: Any) -> TripRevision:
        return self._revision


async def _seed_trip(session: AsyncSession, uid: str) -> str:
    svc = TripService(session)
    payload = TripCreate(
        destination="Paris",
        departure_date="2026-09-10",  # type: ignore[arg-type]
        return_date="2026-09-12",  # type: ignore[arg-type]
        detailed_itinerary=[
            {
                "day": 1,
                "title": "Icons",
                "morning": "Visit the Eiffel Tower",
                "afternoon": "Louvre",
            },
            {"day": 2, "title": "Art", "morning": "Musée d'Orsay"},
        ],
        recommendations={
            "attractions": {
                "options": [
                    {"name": "Eiffel Tower", "category": "attraction"},
                    {"name": "Louvre Museum", "category": "attraction"},
                ],
                "source": "test",
                "is_live": False,
            }
        },
    )
    view = await svc.create_for_user(user_id=uid, payload=payload)
    return view.id


async def test_revise_removes_place_records_and_remembers(session: AsyncSession) -> None:
    uid = str(uuid.uuid4())
    trip_id = await _seed_trip(session, uid)

    revision = TripRevision(
        reply="Done — swapped the Eiffel Tower for the Montparnasse Tower deck.",
        detailed=[
            DayPlan(day=1, title="Icons", morning="Montparnasse Tower deck", afternoon="Louvre"),
            DayPlan(day=2, title="Art", morning="Musée d'Orsay"),
        ],
        remove_terms=["Eiffel Tower"],
    )
    reviser = TripReviser(session, llm=cast(LLMService, _StubLLM(revision)))
    result = await reviser.revise(
        user_id=uid, trip_id=trip_id, message="I don't want the Eiffel Tower"
    )
    assert result is not None
    trip = result["trip"]

    # Itinerary updated (no Eiffel Tower anywhere).
    joined = " ".join(
        f"{d.get('morning', '')} {d.get('afternoon', '')}" for d in trip.detailed_itinerary
    )
    assert "Eiffel" not in joined
    assert "Montparnasse" in joined
    # Recommendations pruned of the removed place.
    names = [o["name"] for o in trip.recommendations["attractions"]["options"]]
    assert "Eiffel Tower" not in names and "Louvre Museum" in names
    # Conversation thread recorded (user + assistant).
    assert [t["role"] for t in trip.revisions] == ["user", "assistant"]
    # Remembered as an avoid-preference for future trips.
    from app.services.memory import MemoryService

    prefs = await MemoryService(session).list_recent(user_id=uid, limit=10)
    assert any("avoid" in p.content.lower() and "eiffel" in p.content.lower() for p in prefs)


async def test_revise_unknown_trip_returns_none(session: AsyncSession) -> None:
    reviser = TripReviser(
        session, llm=cast(LLMService, _StubLLM(TripRevision(reply="x", detailed=[])))
    )
    assert (
        await reviser.revise(user_id=str(uuid.uuid4()), trip_id=str(uuid.uuid4()), message="hi")
        is None
    )
