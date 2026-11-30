"""Saved place request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class SavedPlaceCreate(BaseModel):
    """Payload to save a destination/spot for later."""

    city: str = Field(min_length=1, max_length=160)
    country: str | None = Field(default=None, max_length=120)
    tagline: str | None = None
    image_url: str | None = None


class SavedPlaceView(BaseModel):
    """Public view of a saved place."""

    id: str
    slug: str
    city: str
    country: str | None
    tagline: str | None
    image_url: str | None
    created_at: datetime
