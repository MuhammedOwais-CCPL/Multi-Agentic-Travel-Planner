"""User profile / travel-preference schemas."""

from pydantic import BaseModel, Field


class PreferencesUpdate(BaseModel):
    """Editable travel preferences. Only provided fields are updated (PATCH-like)."""

    preferred_budget_range: str | None = Field(default=None, max_length=50)
    preferred_accommodation: str | None = Field(default=None, max_length=50)
    travel_style: str | None = Field(default=None, max_length=50)
    favorite_destinations: list[str] | None = None
    preferred_airlines: list[str] | None = None


class PreferencesView(BaseModel):
    """Current travel preferences for a user (empty fields when unset)."""

    preferred_budget_range: str | None = None
    preferred_accommodation: str | None = None
    travel_style: str | None = None
    favorite_destinations: list[str] = []
    preferred_airlines: list[str] = []
