"""Destinations provider interface + normalized record model.

A *destination* is an explorable place (a country's capital city) surfaced on the
Explore page. Providers return a normalized :class:`DestinationRecord` list so the
service/API layers stay provider-agnostic.
"""

from __future__ import annotations

from abc import abstractmethod

from pydantic import BaseModel, Field

from app.integrations.shared.base import Provider

# Travel category the Explore filter chips understand.
DestinationCategory = str  # one of: Beach, Mountain, City, Cultural, Adventure


class DestinationRecord(BaseModel):
    """A single normalized explorable destination (a capital city)."""

    slug: str
    city: str
    country: str
    country_code: str  # ISO 3166-1 alpha-2 (e.g. "FR")
    region: str  # continent, e.g. "Europe"
    subregion: str | None = None
    category: str = "City"
    tagline: str = ""
    latitude: float | None = None
    longitude: float | None = None
    # Country flag (flagcdn — free, no key). Always available.
    flag_url: str | None = None
    # Representative hero photo. Left None here; the frontend resolves a real
    # city photo lazily via Wikipedia (keyless, CORS) with a scene fallback.
    image_url: str | None = None


class DestinationSearch(BaseModel):
    """Normalized destinations response with provenance."""

    options: list[DestinationRecord] = Field(default_factory=list)
    source: str = "offline"
    is_live: bool = False
    note: str | None = None


class DestinationProvider(Provider):
    """Returns the catalogue of explorable destinations (capital cities)."""

    @abstractmethod
    async def list_destinations(self) -> DestinationSearch:
        """Return the full normalized destination catalogue."""
