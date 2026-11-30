"""SQLAlchemy declarative base.

Provides the single declarative base every ORM model inherits from. A consistent
**naming convention** is configured on the metadata so that constraints and
indexes get deterministic names — this is essential for Alembic to produce clean,
reversible migrations (auto-generated names differ across databases and break
migration diffs otherwise).
"""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Deterministic names for indexes, constraints, and keys.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base shared by every ORM model in the application."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
