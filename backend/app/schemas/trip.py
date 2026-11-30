"""Trip request/response schemas."""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models.trip import PlanningStatus


class TripCreate(BaseModel):
    """Payload to save a planned trip (typically built from a planner run)."""

    destination: str = Field(min_length=1, max_length=120)
    origin: str | None = Field(default=None, max_length=120)
    departure_date: date | None = None
    return_date: date | None = None
    total_budget: float | None = Field(default=None, ge=0)
    estimated_cost: float | None = Field(default=None, ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    planning_status: PlanningStatus = PlanningStatus.PLANNED
    # Optional human summary of the plan (headline/message) for display.
    summary: str | None = Field(default=None, max_length=2000)
    # Day-by-day overview + full detailed day plans + budget breakdown.
    itinerary: list[str] = Field(default_factory=list)
    detailed_itinerary: list[dict[str, Any]] = Field(default_factory=list)
    budget_breakdown: dict[str, float] = Field(default_factory=dict)
    # Full agent recommendations (flights/hotels/food/attractions/transport).
    recommendations: dict[str, Any] = Field(default_factory=dict)


class TripView(BaseModel):
    """Public view of a saved trip."""

    id: str
    destination: str
    origin: str | None
    departure_date: date | None
    return_date: date | None
    total_budget: float | None
    estimated_cost: float | None
    currency: str
    planning_status: PlanningStatus
    summary: str | None
    itinerary: list[str]
    detailed_itinerary: list[dict[str, Any]]
    budget_breakdown: dict[str, float]
    recommendations: dict[str, Any] = Field(default_factory=dict)
    # Conversational edit thread ({role, text} turns).
    revisions: list[dict[str, Any]] = Field(default_factory=list)
    created_at: datetime


class TripReviseRequest(BaseModel):
    """A conversational edit to a saved trip's itinerary."""

    message: str = Field(min_length=1, max_length=1000)


class TripReviseResult(BaseModel):
    """Result of a conversational edit: the assistant reply + updated trip."""

    reply: str
    trip: TripView
    removed: list[str] = Field(default_factory=list)
