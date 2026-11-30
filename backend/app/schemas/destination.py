"""Destination API schemas (Explore catalogue)."""

from pydantic import BaseModel


class DestinationView(BaseModel):
    """A single explorable destination (a country's capital city)."""

    slug: str
    city: str
    country: str
    country_code: str
    region: str
    subregion: str | None = None
    category: str
    tagline: str
    latitude: float | None = None
    longitude: float | None = None
    flag_url: str | None = None
    image_url: str | None = None
