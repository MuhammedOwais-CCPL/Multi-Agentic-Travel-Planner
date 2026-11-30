"""Conversation model.

Represents an AI planning conversation thread owned by a user, optionally tied to
a specific trip. Vector embeddings are NOT stored here — semantic memory lives in
the vector database (see ADR / TECH_DEBT); this table holds only relational
metadata about the conversation.
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.trip import Trip
    from app.models.user import User


class Conversation(UUIDMixin, TimestampMixin, SoftDeleteMixin, Base):
    """An AI planning conversation thread."""

    __tablename__ = "conversations"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    # Optional link to a trip; a conversation may exist before a trip is created.
    trip_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("trips.id", ondelete="SET NULL"), index=True, nullable=True
    )

    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_message_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="conversations")
    trip: Mapped["Trip | None"] = relationship(back_populates="conversations")
