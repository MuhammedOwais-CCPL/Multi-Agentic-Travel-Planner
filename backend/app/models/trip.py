"""Trip model.

Represents a single planned trip owned by a user. Budget calculation and
itinerary building are out of scope for this sprint — this is the persistence
shell those features will populate.
"""

import enum
import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.db.base import Base
from app.db.mixins import AuditMixin, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.budget import Budget
    from app.models.conversation import Conversation
    from app.models.user import User


class PlanningStatus(str, enum.Enum):
    """Lifecycle of a trip's planning process."""

    DRAFT = "draft"
    PLANNING = "planning"
    PLANNED = "planned"
    BOOKED = "booked"
    CANCELLED = "cancelled"


class Trip(UUIDMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    """A planned trip."""

    __tablename__ = "trips"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    destination: Mapped[str] = mapped_column(String(120), nullable=False)
    origin: Mapped[str | None] = mapped_column(String(120), nullable=True)
    departure_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    return_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Numeric (not float) to avoid rounding errors on money.
    total_budget: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    planning_status: Mapped[PlanningStatus] = mapped_column(
        SAEnum(PlanningStatus, name="planning_status"),
        default=PlanningStatus.DRAFT,
        nullable=False,
    )
    # Human-readable summary of the plan (headline + message) for display.
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Day-by-day overview (list of day descriptions) from the planner.
    itinerary: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    # Full weather-aware detailed day plans (list of DayPlan dicts) so the saved
    # trip renders the same rich itinerary the planner produced.
    detailed_itinerary: Mapped[list[dict[str, Any]] | None] = mapped_column(JSON, nullable=True)
    # Estimated budget breakdown by category, e.g. {"flights": 800, ...}.
    budget_breakdown: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    # The full agent recommendations shown on the planner (flights, hotels,
    # restaurants, attractions, transport + the "why I picked this" reasons), so
    # the saved itinerary can show everything the plan produced — not just days.
    recommendations: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    # Conversational edit history for this trip: a list of {role, text} turns from
    # revising the itinerary by chat ("drop the Eiffel Tower"). Gives the reviser
    # context and lets the UI show the thread.
    revisions: Mapped[list[dict[str, Any]] | None] = mapped_column(JSON, nullable=True)

    # --- Relationships -------------------------------------------------------
    user: Mapped["User"] = relationship(back_populates="trips")
    # One-to-one budget for the trip.
    budget: Mapped["Budget | None"] = relationship(
        back_populates="trip", uselist=False, cascade="all, delete-orphan"
    )
    # Conversations optionally associated with this trip.
    conversations: Mapped[list["Conversation"]] = relationship(back_populates="trip")
