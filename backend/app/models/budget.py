"""Budget model.

Holds the financial summary for a trip (one-to-one with ``Trip``). Budget
*calculation* logic is intentionally out of scope; this stores the figures.
"""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.trip import Trip


class Budget(UUIDMixin, TimestampMixin, Base):
    """Financial summary for a single trip."""

    __tablename__ = "budgets"

    # Unique FK enforces one budget per trip at the database level.
    trip_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    actual_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    # ISO 4217 currency code (e.g. "USD", "EUR").
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)

    trip: Mapped["Trip"] = relationship(back_populates="budget")
