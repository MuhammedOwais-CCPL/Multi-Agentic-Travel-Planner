"""Places provider factory.

Selection order (most → least preferred), all behind the same interface:
1. **Google Places** — when ``GOOGLE_MAPS_API_KEY`` is set (richest data; billed).
2. **OpenStreetMap** — free, no key, no card (Overpass + Nominatim). The default
   live provider so the app shows *real* POIs with zero billing risk.
3. **Offline** — deterministic fallback when OSM is disabled.

The tool layer additionally wraps whichever provider this returns with an offline
fallback, so a live provider error still degrades gracefully.
"""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.places.base import PlaceProvider
from app.integrations.places.google import GooglePlacesProvider
from app.integrations.places.offline import OfflinePlaceProvider
from app.integrations.places.osm import OSMPlacesProvider
from app.integrations.shared.cache import get_provider_cache


def create_place_provider(settings: Settings | None = None) -> PlaceProvider:
    """Create the primary places provider (Google → OpenStreetMap → offline)."""
    settings = settings or get_settings()
    if settings.google_maps_api_key:
        return GooglePlacesProvider(
            api_key=settings.google_maps_api_key,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    if settings.osm_places_enabled:
        return OSMPlacesProvider(
            overpass_url=settings.osm_overpass_url,
            nominatim_url=settings.osm_nominatim_url,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
            user_agent=f"{settings.app_name}/{settings.app_version} ({settings.contact_email})",
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    return OfflinePlaceProvider()
