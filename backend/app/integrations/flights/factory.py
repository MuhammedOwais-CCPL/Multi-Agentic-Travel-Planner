"""Flight provider factory — Amadeus when configured, else offline."""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.flights.amadeus import AmadeusFlightProvider
from app.integrations.flights.base import FlightProvider
from app.integrations.flights.offline import OfflineFlightProvider
from app.integrations.shared.amadeus import create_amadeus_client
from app.integrations.shared.cache import get_provider_cache


def create_flight_provider(settings: Settings | None = None) -> FlightProvider:
    """Create the primary flight provider (live if Amadeus creds are set)."""
    settings = settings or get_settings()
    client = create_amadeus_client(settings)
    if client is not None:
        return AmadeusFlightProvider(
            client=client,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
        )
    return OfflineFlightProvider()
