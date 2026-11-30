"""Normalized domain output schemas shared by the specialist agents.

Centralizing the *normalized* shapes (what a flight/hotel/etc. looks like to the
rest of the system) means future providers (flight APIs, hotel APIs, …) only
have to map their responses into these models — the agents, graph, and frontend
never change. No live data this sprint; agents emit deterministic placeholders
derived from the request.
"""

from pydantic import BaseModel, Field


class DestinationSuggestion(BaseModel):
    name: str
    country: str | None = None
    rationale: str


class DayPlan(BaseModel):
    """A single, weather-aware day of the detailed itinerary.

    ``day_type`` gives each day a character so the UI can badge it and the plan
    can vary its pace — one of ``arrival``, ``explore`` (a normal sightseeing
    day), ``rest`` (a lighter day near the hotel: slow mornings, cafés, shopping,
    downtime), ``day_trip`` (an excursion to a nearby town/area), or
    ``departure``. ``travel_note`` carries the excursion's approximate travel time
    for day-trips (e.g. "~2h by train from Tokyo, back by evening").
    """

    day: int
    date: str | None = None
    title: str
    weather: str | None = None
    day_type: str = "explore"
    travel_note: str | None = None
    morning: str = ""
    afternoon: str = ""
    evening: str = ""


class ItineraryOutline(BaseModel):
    focus: str
    # One-line overview for EVERY day of the trip (e.g. 23 lines for a 23-day trip).
    days: list[str] = Field(default_factory=list)
    # Full weather-aware detail for the first N days (progressive disclosure).
    detailed: list[DayPlan] = Field(default_factory=list)
    total_days: int = 0
    detailed_through: int = 0
    has_more: bool = False


class BudgetEstimate(BaseModel):
    currency: str = "USD"
    total: float
    breakdown: dict[str, float] = Field(default_factory=dict)


class FlightOption(BaseModel):
    airline: str
    origin: str
    destination: str
    estimated_price: float
    duration: str


class HotelOption(BaseModel):
    name: str
    area: str
    rating: float
    price_per_night: float


class RestaurantOption(BaseModel):
    name: str
    cuisine: str
    price_level: str


class WeatherSummary(BaseModel):
    season: str
    summary: str
    packing: list[str] = Field(default_factory=list)


class TransportGuidance(BaseModel):
    summary: str
    modes: list[str] = Field(default_factory=list)
    tips: list[str] = Field(default_factory=list)


class MemoryNote(BaseModel):
    preferences: list[str] = Field(default_factory=list)
    summary: str


class ConciergeReply(BaseModel):
    headline: str
    message: str
