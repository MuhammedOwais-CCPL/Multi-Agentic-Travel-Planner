"""Maps provider factory.

Selection order (all behind the same interface):
1. **Google Geocoding** — when ``GOOGLE_MAPS_API_KEY`` is set (billed).
2. **positionstack** — free geocoding, no card; the live geocoder when set.
3. **Offline** — deterministic pseudo-geocoder when neither key is configured.
"""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.maps.base import MapsProvider
from app.integrations.maps.google import GoogleMapsProvider
from app.integrations.maps.offline import OfflineMapsProvider
from app.integrations.maps.positionstack import PositionstackMapsProvider
from app.integrations.shared.cache import get_provider_cache


def create_maps_provider(settings: Settings | None = None) -> MapsProvider:
    """Create the primary maps provider (Google → positionstack → offline)."""
    settings = settings or get_settings()
    if settings.google_maps_api_key:
        return GoogleMapsProvider(
            api_key=settings.google_maps_api_key,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    if settings.positionstack_api_key:
        return PositionstackMapsProvider(
            api_key=settings.positionstack_api_key,
            base_url=settings.positionstack_base_url,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    return OfflineMapsProvider()
