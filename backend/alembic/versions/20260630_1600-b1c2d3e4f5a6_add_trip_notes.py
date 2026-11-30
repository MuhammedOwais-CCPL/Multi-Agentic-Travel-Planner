"""add trips.notes

Revision ID: b1c2d3e4f5a6
Revises: 92be25de6e09
Create Date: 2026-06-30 16:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b1c2d3e4f5a6"
down_revision: str | None = "92be25de6e09"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("trips", sa.Column("notes", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("trips", "notes")
