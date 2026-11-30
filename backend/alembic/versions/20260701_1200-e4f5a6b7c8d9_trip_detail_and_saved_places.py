"""add trips.origin + trips.detailed_itinerary and saved_places table

Revision ID: e4f5a6b7c8d9
Revises: d3e4f5a6b7c8
Create Date: 2026-07-01 12:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e4f5a6b7c8d9"
down_revision: str | None = "d3e4f5a6b7c8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Trips: origin + full detailed itinerary so a saved trip keeps its rich plan.
    op.add_column("trips", sa.Column("origin", sa.String(length=120), nullable=True))
    op.add_column("trips", sa.Column("detailed_itinerary", sa.JSON(), nullable=True))

    # Saved places: a user's saved destinations, persisted server-side.
    op.create_table(
        "saved_places",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=160), nullable=False),
        sa.Column("city", sa.String(length=160), nullable=False),
        sa.Column("country", sa.String(length=120), nullable=True),
        sa.Column("tagline", sa.Text(), nullable=True),
        sa.Column("image_url", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_saved_places_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_saved_places")),
        sa.UniqueConstraint("user_id", "slug", name="uq_saved_places_user_slug"),
    )
    op.create_index(op.f("ix_saved_places_user_id"), "saved_places", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_saved_places_user_id"), table_name="saved_places")
    op.drop_table("saved_places")
    op.drop_column("trips", "detailed_itinerary")
    op.drop_column("trips", "origin")
