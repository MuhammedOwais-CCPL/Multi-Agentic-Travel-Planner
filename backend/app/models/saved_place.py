"""Saved place model.

A destination (or spot) a user has saved for later from Explore/Dashboard. Kept
server-side so the collection persists across devices and reloads — not just in
the browser. Strictly user-owned.
"""

import uuid

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDMixin


class SavedPlace(UUIDMixin, TimestampMixin, Base):
    """A destination/spot saved by a user."""

    __tablename__ = "saved_places"
    __table_args__ = (
        # A user saves a given place once (dedupe on the stable slug).
        UniqueConstraint("user_id", "slug", name="uq_saved_places_user_slug"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    # Stable de-dupe key (lowercased city/name), mirrors the frontend's placeId.
    slug: Mapped[str] = mapped_column(String(160), nullable=False)
    city: Mapped[str] = mapped_column(String(160), nullable=False)
    country: Mapped[str | None] = mapped_column(String(120), nullable=True)
    tagline: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
