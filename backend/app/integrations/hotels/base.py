"""Hotel provider interface + normalized result models."""

from __future__ import annotations

from abc import abstractmethod

from pydantic import BaseModel, Field

from app.integrations.shared.base import Provider


class HotelResult(BaseModel):
    """A single normalized accommodation option (provider-agnostic)."""

    name: str
    area: str | None = None
    rating: float | None = None
    price_per_night: float | None = None
    currency: str = "USD"
    amenities: list[str] = Field(default_factory=list)
    image_url: str | None = None
    # Deep link to a real booking site (Booking.com), pre-filled with the
    # hotel/destination and stay dates. Populated by the tool layer.
    booking_url: str | None = None


class HotelSearch(BaseModel):
    """Normalized hotel-search response with provenance."""

    options: list[HotelResult] = Field(default_factory=list)
    source: str = "offline"
    is_live: bool = False
    note: str | None = None


class HotelProvider(Provider):
    """Searches accommodation for a destination + stay dates."""

    @abstractmethod
    async def search(
        self,
        *,
        destination: str,
        check_in: str | None = None,
        check_out: str | None = None,
        adults: int = 1,
        max_price_per_night: float | None = None,
    ) -> HotelSearch:
        """Return normalized hotel options for the destination."""
