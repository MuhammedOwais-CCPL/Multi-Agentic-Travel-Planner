"""Live places provider backed by the Google Places API (New) Text Search.

Uses ``POST /v1/places:searchText`` with an API key + field mask, then normalizes
into :class:`PlaceResult`. Photos are intentionally NOT surfaced as URLs: the
Places photo endpoint requires the API key in the URL, and exposing that to the
browser would leak a billable secret. Serving photos needs a backend image proxy
(tracked as tech debt), so we return rich metadata without the key.
"""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.places.base import PlaceProvider, PlaceResult, PlaceSearch
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.places")

_BASE = "https://places.googleapis.com"
_FIELD_MASK = ",".join(
    [
        "places.displayName",
        "places.formattedAddress",
        "places.rating",
        "places.userRatingCount",
        "places.priceLevel",
        "places.location",
        "places.currentOpeningHours.openNow",
        "places.primaryType",
    ]
)
_PRICE_MAP = {
    "PRICE_LEVEL_FREE": "Free",
    "PRICE_LEVEL_INEXPENSIVE": "$",
    "PRICE_LEVEL_MODERATE": "$$",
    "PRICE_LEVEL_EXPENSIVE": "$$$",
    "PRICE_LEVEL_VERY_EXPENSIVE": "$$$$",
}
_QUERY_TEMPLATES = {
    "restaurant": "{cuisine} restaurants in {dest}",
    "attraction": "top tourist attractions in {dest}",
    "museum": "museums in {dest}",
    "park": "parks in {dest}",
    "shopping": "shopping in {dest}",
}


class GooglePlacesProvider(PlaceProvider):
    """Google Places (New) text-search provider."""

    name = "google_places"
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

    async def search(
        self,
        *,
        destination: str,
        category: str = "attraction",
        cuisine: str | None = None,
        limit: int = 8,
    ) -> PlaceSearch:
        template = _QUERY_TEMPLATES.get(category, _QUERY_TEMPLATES["attraction"])
        query = template.format(dest=destination, cuisine=(cuisine or "")).strip()

        key = make_key("places.search", {"q": query.lower(), "cat": category, "limit": limit})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return PlaceSearch.model_validate(cached)

        payload = await self._http.request_json(
            "POST",
            "/v1/places:searchText",
            json={"textQuery": query, "maxResultCount": min(20, max(1, limit))},
            headers={
                "X-Goog-Api-Key": self._api_key,
                "X-Goog-FieldMask": _FIELD_MASK,
                "Content-Type": "application/json",
            },
        )
        options = [self._normalize(p, category, cuisine) for p in payload.get("places", [])[:limit]]
        result = PlaceSearch(options=options, source=self.name, is_live=True)
        await self._cache.set_json(key, result.model_dump(), self._cache_ttl)
        return result

    @staticmethod
    def _normalize(place: dict[str, Any], category: str, cuisine: str | None) -> PlaceResult:
        location = place.get("location", {})
        opening = place.get("currentOpeningHours", {})
        return PlaceResult(
            name=place.get("displayName", {}).get("text", "Unknown"),
            category=category,
            address=place.get("formattedAddress"),
            rating=_as_float(place.get("rating")),
            user_ratings=_as_int(place.get("userRatingCount")),
            price_level=_PRICE_MAP.get(place.get("priceLevel", "")),
            latitude=_as_float(location.get("latitude")),
            longitude=_as_float(location.get("longitude")),
            open_now=opening.get("openNow"),
            cuisine=cuisine if category == "restaurant" else None,
        )


def _as_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
