"""UserPreference model.

Stores a user's long-term travel preferences to power personalization. This is a
one-to-one extension of ``User`` (kept separate so the hot ``users`` table stays
lean and preferences can grow independently). List-like fields use JSON for
flexibility while the preference schema is still evolving.
"""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.user import User


class UserPreference(UUIDMixin, TimestampMixin, Base):
    """Long-term travel preferences for a single user."""

    __tablename__ = "user_preferences"

    # Unique FK enforces the one-to-one relationship at the database level.
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    preferred_budget_range: Mapped[str | None] = mapped_column(String(50), nullable=True)
    preferred_accommodation: Mapped[str | None] = mapped_column(String(50), nullable=True)
    travel_style: Mapped[str | None] = mapped_column(String(50), nullable=True)
    favorite_destinations: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    preferred_airlines: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)

    user: Mapped["User"] = relationship(back_populates="preference")
