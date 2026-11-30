"""Places provider interface + normalized result models."""

from __future__ import annotations

from abc import abstractmethod

from pydantic import BaseModel, Field

from app.integrations.shared.base import Provider

# Supported place categories (kept stable so tools/agents/UI agree).
PlaceCategory = str  # one of: restaurant, attraction, museum, park, shopping


class PlaceResult(BaseModel):
    """A single normalized point of interest (provider-agnostic)."""

    name: str
    category: str = "attraction"
    address: str | None = None
    rating: float | None = None
    user_ratings: int | None = None
    price_level: str | None = None  # e.g. "$", "$$", "$$$"
    latitude: float | None = None
    longitude: float | None = None
    open_now: bool | None = None
    cuisine: str | None = None
    # Link to view the place on Google Maps (by coordinates when known, else name).
    # Populated by the tool layer.
    maps_url: str | None = None
    # Representative photo (Wikimedia thumbnail when available). Tool-populated.
    image_url: str | None = None


class PlaceSearch(BaseModel):
    """Normalized places-search response with provenance."""

    options: list[PlaceResult] = Field(default_factory=list)
    source: str = "offline"
    is_live: bool = False
    note: str | None = None


class PlaceProvider(Provider):
    """Searches points of interest for a destination + category."""

    @abstractmethod
    async def search(
        self,
        *,
        destination: str,
        category: str = "attraction",
        cuisine: str | None = None,
        limit: int = 8,
    ) -> PlaceSearch:
        """Return normalized places for the destination/category."""
