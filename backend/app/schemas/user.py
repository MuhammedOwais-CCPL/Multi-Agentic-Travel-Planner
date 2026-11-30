"""User-facing schemas (safe projections of the ORM model).

``UserRead`` is the public representation — it deliberately omits
``hashed_password`` so secrets can never be serialized to a client.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserRead(BaseModel):
    """Public user representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    username: str
    full_name: str | None
    profile_image_url: str | None
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserUpdate(BaseModel):
    """Editable profile fields. Email is intentionally excluded (needs
    verification, which is out of scope for this sprint)."""

    full_name: str | None = Field(default=None, max_length=120)
    profile_image_url: str | None = Field(default=None, max_length=512)
