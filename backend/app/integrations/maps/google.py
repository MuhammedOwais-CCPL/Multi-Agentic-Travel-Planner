"""Live maps provider backed by the Google Geocoding API.

``GET /maps/api/geocode/json?address=&key=`` returns ``results[].geometry.location``
with ``lat``/``lng``. Distance estimation is inherited from the base class
(straight-line haversine) — turn-by-turn routing is future work.
"""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.maps.base import GeoPoint, MapsProvider
from app.integrations.shared.base import ProviderResponseError
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.maps")

_BASE = "https://maps.googleapis.com"


class GoogleMapsProvider(MapsProvider):
    """Google Geocoding provider (distance via base-class haversine)."""

    name = "google_maps"
    is_live = True

    def __init__(
        self,
        *,
        api_key: str,
        cache: ProviderCache,
        cache_ttl: int,
        timeout: float = 12.0,
        max_retries: int = 2,
    ) -> None:
        self._api_key = api_key
        self._cache = cache
        self._cache_ttl = cache_ttl
        self._http = HttpClient(
            provider=self.name, base_url=_BASE, timeout=timeout, max_retries=max_retries
        )

    async def geocode(self, place: str) -> GeoPoint:
        key = make_key("maps.geocode", {"q": place.lower()})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return GeoPoint.model_validate(cached)

        payload = await self._http.request_json(
            "GET", "/maps/api/geocode/json", params={"address": place, "key": self._api_key}
        )
        results = payload.get("results") or []
        if not results:
            raise ProviderResponseError(f"google could not geocode {place!r}", provider=self.name)
        loc = results[0].get("geometry", {}).get("location", {})
        point = GeoPoint(
            label=results[0].get("formatted_address", place),
            latitude=_as_float(loc.get("lat")),
            longitude=_as_float(loc.get("lng")),
            source=self.name,
            is_live=True,
        )
        await self._cache.set_json(key, point.model_dump(), self._cache_ttl)
        return point


def _as_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0
