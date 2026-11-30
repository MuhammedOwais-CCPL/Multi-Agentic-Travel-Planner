"""Map a completed planner result into a persistable ``TripCreate``.

The planner produces a rich ``final`` payload (agents → data). To keep "My Trips"
always consistent with what the planner actually produced — and with the trip
*memory* stored in the same server-side step — we derive the trip record here,
mirroring the fields the frontend surfaces (destination, dates, budget, day-by-day
itinerary). Returns ``None`` when there isn't enough to make a meaningful trip.
"""

from __future__ import annotations

from typing import Any

from app.agents.schemas import PlanningRequest
from app.models.trip import PlanningStatus
from app.schemas.trip import TripCreate


def _num(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def build_trip_create_from_plan(
    request: PlanningRequest, final: dict[str, Any]
) -> TripCreate | None:
    """Derive a ``TripCreate`` from a completed plan, or ``None`` if not plannable."""
    if final.get("status") == "needs_clarification":
        return None

    agents: dict[str, Any] = final.get("agents", {}) or {}

    def data(agent: str) -> dict[str, Any]:
        return (agents.get(agent, {}) or {}).get("data", {}) or {}

    flight_data = data("flight")
    flights = flight_data.get("flights", {}) or {}
    options = flights.get("options", []) or []
    first = options[0] if options else {}

    destination = (
        first.get("destination")
        or request.destination
        or str(final.get("headline") or "").strip()
        or None
    )
    if not destination:
        return None
    origin = first.get("origin") or request.origin

    budget_data = data("budget")
    estimate = budget_data.get("estimate", {}) or {}
    # `display` carries the cost + breakdown already in the traveler's currency.
    display = budget_data.get("display", {}) or {}

    outline = data("planner").get("outline", {}) or {}
    detailed = outline.get("detailed", []) or []
    days = outline.get("days", []) or []

    departure = (detailed[0].get("date") if detailed else None) or request.start_date
    arrival = (detailed[-1].get("date") if detailed else None) or request.end_date

    # Estimated *cost* in the traveler's currency; their stated budget is the
    # target. When no budget was given, treat the estimate as the budget so the
    # UI still has a baseline (the assumption note explains this).
    estimated_cost = _num(display.get("total"))
    if estimated_cost is None:
        estimated_cost = _num(estimate.get("total"))
    user_budget = _num(budget_data.get("budget"))
    total_budget = user_budget if user_budget is not None else estimated_cost
    currency = display.get("currency") or estimate.get("currency") or "USD"

    headline = str(final.get("headline") or "").strip()
    message = str(final.get("message") or "").strip()
    summary = f"{headline}. {message}".strip(". ") or None

    # Category breakdown in the traveler's currency (fall back to the USD one).
    breakdown_src = display.get("breakdown") or estimate.get("breakdown", {}) or {}
    breakdown = {str(k): v for k, v in breakdown_src.items() if _num(v) is not None}

    # The full agent output shown on the planner, so the saved itinerary can
    # render flights/hotels/food/attractions/transport — not just the day plan.
    recommendations: dict[str, Any] = {}
    for key, source in (
        ("flights", flights),
        ("flight_pick", flight_data.get("recommendation")),
        ("hotels", data("hotel").get("hotels")),
        ("hotel_pick", data("hotel").get("recommendation")),
        ("restaurants", data("restaurant").get("restaurants")),
        (
            "attractions",
            data("planner").get("attractions") or data("destination").get("attractions"),
        ),
        ("transport", data("transport").get("transport")),
        ("weather", data("weather").get("weather")),
    ):
        if source:
            recommendations[key] = source

    return TripCreate(
        destination=str(destination)[:120],
        origin=str(origin)[:120] if origin else None,
        departure_date=departure,
        return_date=arrival,
        total_budget=total_budget,
        estimated_cost=estimated_cost,
        currency=str(currency)[:3].upper() if currency else "USD",
        planning_status=PlanningStatus.PLANNED,
        summary=summary,
        itinerary=[str(d) for d in days],
        detailed_itinerary=list(detailed),
        budget_breakdown={k: float(v) for k, v in breakdown.items()},
        recommendations=recommendations,
    )
