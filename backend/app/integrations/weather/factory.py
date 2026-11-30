"""Weather provider factory — OpenWeather when a key is set, else offline."""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.shared.cache import get_provider_cache
from app.integrations.weather.base import WeatherProvider
from app.integrations.weather.offline import OfflineWeatherProvider
from app.integrations.weather.openweather import OpenWeatherProvider


def create_weather_provider(settings: Settings | None = None) -> WeatherProvider:
    """Create the primary weather provider (live if ``OPENWEATHER_API_KEY`` set)."""
    settings = settings or get_settings()
    if settings.openweather_api_key:
        return OpenWeatherProvider(
            api_key=settings.openweather_api_key,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    return OfflineWeatherProvider()
