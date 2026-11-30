"""Reusable ORM mixins.

These mixins factor out fields that nearly every table needs, so models stay
DRY and consistent. Each is independent — a model composes the ones it needs.

- UUIDMixin: UUID primary keys (see ADR for rationale vs integer IDs).
- TimestampMixin: created_at / updated_at, managed by the database.
- SoftDeleteMixin: fields to support soft deletion later (no delete logic yet).
- AuditMixin: who-created/updated fields for future auditing (nullable for now).
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column


class UUIDMixin:
    """Adds a UUID primary key.

    UUIDs avoid enumerable integer IDs, allow IDs to be generated client- or
    app-side without a round-trip, and prevent collisions when merging data
    across services — useful for a distributed, multi-agent system.
    The generic ``Uuid`` type maps to native ``UUID`` on PostgreSQL and to a
    portable representation elsewhere (e.g. SQLite in tests).
    """

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4, sort_order=-100
    )


class TimestampMixin:
    """Adds database-managed created_at / updated_at timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, sort_order=100
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        sort_order=101,
    )


class SoftDeleteMixin:
    """Adds soft-delete fields. Delete logic is implemented in a later sprint."""

    is_deleted: Mapped[bool] = mapped_column(default=False, nullable=False, sort_order=110)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, sort_order=111
    )


class AuditMixin:
    """Adds optional who-did-it audit fields (populated once auth exists)."""

    created_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True, sort_order=120)
    updated_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True, sort_order=121)
