"""User model.

The account/identity record. Only fields needed for future authentication and
profile display are included here; auth *logic* (hashing, login) arrives in a
later sprint. ``hashed_password`` is just a column for now.
"""

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import AuditMixin, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.conversation import Conversation
    from app.models.trip import Trip
    from app.models.user_preference import UserPreference


class User(UUIDMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    """A registered user of the platform."""

    __tablename__ = "users"

    # Unique + indexed: these are the natural lookup keys for login later.
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    full_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    profile_image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(default=False, nullable=False)
    # Privilege flag for the (future) admin role; authorization dependency exists now.
    is_superuser: Mapped[bool] = mapped_column(default=False, nullable=False)

    # --- Relationships -------------------------------------------------------
    # One-to-one profile of long-term preferences.
    preference: Mapped["UserPreference | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    # A user owns many trips and conversations.
    trips: Mapped[list["Trip"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    conversations: Mapped[list["Conversation"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
