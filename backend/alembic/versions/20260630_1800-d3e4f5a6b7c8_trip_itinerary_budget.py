"""add trips.itinerary + trips.budget_breakdown

Revision ID: d3e4f5a6b7c8
Revises: c2d3e4f5a6b7
Create Date: 2026-06-30 18:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d3e4f5a6b7c8"
down_revision: str | None = "c2d3e4f5a6b7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("trips", sa.Column("itinerary", sa.JSON(), nullable=True))
    op.add_column("trips", sa.Column("budget_breakdown", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("trips", "budget_breakdown")
    op.drop_column("trips", "itinerary")
