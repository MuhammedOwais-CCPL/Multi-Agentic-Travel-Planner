"""Datetime helpers."""

from datetime import UTC, datetime


def utcnow() -> datetime:
    """Return the current time as a timezone-aware UTC datetime.

    Centralizing this avoids accidental naive datetimes across the codebase.
    """
    return datetime.now(UTC)
