"""Tests for the synthesize-step reconciliation + Trip Health Score."""

from typing import Any

from app.agents.graph import trip_health
from app.agents.schemas import PlanningRequest


def _by_agent(*, live: bool = True, total: float = 2000.0) -> dict[str, Any]:
    return {
        "flight": {"data": {"flights": {"is_live": live, "options": [{"price": 500}]}}},
        "hotel": {"data": {"hotels": {"is_live": live, "options": [{"name": "H"}]}}},
        "restaurant": {"data": {"restaurants": {"is_live": True, "options": [{"name": "R"}]}}},
        "destination": {"data": {"attractions": {"is_live": True, "options": [{"name": "A"}]}}},
        "weather": {
            "data": {"weather": {"is_live": live, "advice": "Mild", "packing": ["jacket"]}}
        },
        "budget": {"data": {"estimate": {"currency": "USD", "total": total}}},
    }


def test_trip_health_within_budget_scores_full() -> None:
    req = PlanningRequest(message="x", budget=2500, currency="USD", interests=["food"])
    h = trip_health(req, _by_agent(total=2000), [])
    assert 0 <= h["score"] <= 100
    assert h["dimensions"]["budget"] == 100
    assert any("within your" in n for n in h["notes"])


def test_trip_health_over_budget_penalizes_and_explains() -> None:
    req = PlanningRequest(message="x", budget=1000, currency="USD")
    h = trip_health(req, _by_agent(total=2000), [])
    assert h["dimensions"]["budget"] < 100
    assert any("over your" in n for n in h["notes"])


def test_trip_health_flags_failures_and_liveness() -> None:
    req = PlanningRequest(message="x")
    h = trip_health(req, _by_agent(live=False), ["hotel"])
    assert h["dimensions"]["liveness"] < 100
    assert any("couldn't complete" in n for n in h["notes"])
