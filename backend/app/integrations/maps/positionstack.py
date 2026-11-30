"""Live maps provider backed by positionstack geocoding — free tier, no card.

``GET {base}/forward?access_key=&query=&limit=1`` returns
``{"data": [{"latitude": .., "longitude": .., "label": ".."}]}``. Distance
estimation is inherited from the base class (straight-line haversine) —
turn-by-turn routing is future work. The free positionstack plan is HTTP-only,
so the base URL is configurable (use https:// on a paid plan).
"""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.maps.base import GeoPoint, MapsProvider
from app.integrations.shared.base import ProviderResponseError
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.maps")


class PositionstackMapsProvider(MapsProvider):
    """positionstack geocoding provider (distance via base-class haversine)."""

    name = "positionstack"
    is_live = True

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        cache: ProviderCache,
        cache_ttl: int,
        timeout: float = 12.0,
        max_retries: int = 2,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._cache = cache
        self._cache_ttl = cache_ttl
        self._http = HttpClient(provider=self.name, timeout=timeout, max_retries=max_retries)

    async def geocode(self, place: str) -> GeoPoint:
        key = make_key("maps.geocode.ps", {"q": place.lower()})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return GeoPoint.model_validate(cached)

        payload = await self._http.request_json(
            "GET",
            f"{self._base_url}/forward",
            params={"access_key": self._api_key, "query": place, "limit": 1},
        )
        # positionstack returns 200 with an "error" object on failures (bad key,
        # quota); treat a missing/empty "data" array as a response error.
        data = payload.get("data") or []
        if not data:
            raise ProviderResponseError(
                f"positionstack could not geocode {place!r}", provider=self.name
            )
        first = data[0]
        lat, lon = _as_float(first.get("latitude")), _as_float(first.get("longitude"))
        if lat is None or lon is None:
            raise ProviderResponseError(
                f"positionstack returned no coordinates for {place!r}", provider=self.name
            )
        point = GeoPoint(
            label=first.get("label") or place,
            latitude=lat,
            longitude=lon,
            source=self.name,
            is_live=True,
        )
        await self._cache.set_json(key, point.model_dump(), self._cache_ttl)
        return point


def _as_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
