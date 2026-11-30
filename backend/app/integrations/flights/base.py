"""Flight provider interface + normalized result models."""

from __future__ import annotations

from abc import abstractmethod

from pydantic import BaseModel, Field

from app.integrations.shared.base import Provider


class FlightResult(BaseModel):
    """A single normalized flight option (provider-agnostic)."""

    airline: str
    flight_number: str | None = None
    origin: str
    destination: str
    departure_time: str | None = None
    arrival_time: str | None = None
    duration: str = ""
    stops: int = 0
    price: float = 0.0
    currency: str = "USD"
    # Deep link to a real booking site (Google Flights), pre-filled with the
    # route/dates. Populated by the tool layer; the external site handles payment.
    booking_url: str | None = None


class FlightSearch(BaseModel):
    """Normalized flight-search response with provenance."""

    options: list[FlightResult] = Field(default_factory=list)
    source: str = "offline"
    is_live: bool = False
    note: str | None = None


class FlightProvider(Provider):
    """Searches flight offers for a route + dates."""

    @abstractmethod
    async def search(
        self,
        *,
        origin: str | None,
        destination: str,
        depart_date: str | None = None,
        return_date: str | None = None,
        adults: int = 1,
    ) -> FlightSearch:
        """Return normalized flight options for the route."""
