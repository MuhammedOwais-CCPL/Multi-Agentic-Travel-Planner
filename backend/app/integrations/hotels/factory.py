"""Hotel provider factory — Amadeus when configured, else offline."""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.hotels.amadeus import AmadeusHotelProvider
from app.integrations.hotels.base import HotelProvider
from app.integrations.hotels.offline import OfflineHotelProvider
from app.integrations.shared.amadeus import create_amadeus_client
from app.integrations.shared.cache import get_provider_cache


def create_hotel_provider(settings: Settings | None = None) -> HotelProvider:
    """Create the primary hotel provider (live if Amadeus creds are set)."""
    settings = settings or get_settings()
    client = create_amadeus_client(settings)
    if client is not None:
        return AmadeusHotelProvider(
            client=client,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
        )
    return OfflineHotelProvider()
