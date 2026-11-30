"""add trips.recommendations (full agent output for the saved itinerary)

Revision ID: f5a6b7c8d9e0
Revises: e4f5a6b7c8d9
Create Date: 2026-07-01 14:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f5a6b7c8d9e0"
down_revision: str | None = "e4f5a6b7c8d9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Persist the flights/hotels/food/attractions/transport the planner produced,
    # so the saved itinerary can display everything — not just the day plan.
    op.add_column("trips", sa.Column("recommendations", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("trips", "recommendations")
