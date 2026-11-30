"""Destinations integration — the explorable capital-city catalogue."""

from app.integrations.destinations.base import (
    DestinationProvider,
    DestinationRecord,
    DestinationSearch,
)
from app.integrations.destinations.factory import (
    create_destination_provider,
    reset_destination_provider,
)

__all__ = [
    "DestinationProvider",
    "DestinationRecord",
    "DestinationSearch",
    "create_destination_provider",
    "reset_destination_provider",
]
