"""Memory record model (PostgreSQL = authoritative metadata).

PostgreSQL stores the durable metadata row for each memory; the vector store
(Pinecone / in-memory) stores the embedding under the same ``vector_id``. This
split keeps relational queries (list/delete a user's memories) on Postgres and
semantic search on the vector DB.
"""

import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDMixin


class MemoryType(str, enum.Enum):
    CONVERSATION = "conversation"
    USER_PREFERENCE = "user_preference"
    TRIP = "trip"
    DESTINATION = "destination"
    BOOKING = "booking"
    AGENT_WORKING = "agent_working"


class MemoryRecord(UUIDMixin, TimestampMixin, Base):
    """Authoritative metadata for a stored memory."""

    __tablename__ = "memory_records"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    conversation_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("conversations.id", ondelete="SET NULL"), index=True, nullable=True
    )
    memory_type: Mapped[MemoryType] = mapped_column(
        SAEnum(MemoryType, name="memory_type"), index=True, nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(50), default="system", nullable=False)
    # Id of the vector in the vector store (same value used as the record id).
    vector_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    # Arbitrary memory attributes (tags, scores, etc.) — schema-flexible.
    meta: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    # Optional expiry for transient memories (e.g. agent-working notes).
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
