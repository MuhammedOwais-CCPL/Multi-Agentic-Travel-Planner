"""Live places provider backed by OpenStreetMap — free, no key, no card.

Two public OSM services, both keyless:
- **Nominatim** geocodes the destination name → coordinates.
- **Overpass** returns points of interest (restaurants, attractions, museums,
  parks, shopping) around those coordinates.

OSM has no commercial gate (no API key, no billing account), which makes it the
default live places provider when Google Places is unconfigured — the app shows
*real* POIs with zero billing risk. OSM has no ratings/price levels, so those
fields are left empty (the UI handles missing data gracefully). Per OSM usage
policy we send a descriptive ``User-Agent`` and cache results to be a good
citizen of the free shared servers.
"""

from __future__ import annotations

import logging
from typing import Any, cast

from app.integrations.places.base import PlaceProvider, PlaceResult, PlaceSearch
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.places")

# category -> Overpass element filter (nwr = nodes/ways/relations).
_OVERPASS_FILTERS = {
    "restaurant": '"amenity"="restaurant"',
    "attraction": '"tourism"~"attraction|museum|artwork|viewpoint|gallery|theme_park"',
    "museum": '"tourism"="museum"',
    "park": '"leisure"="park"',
    "shopping": '"shop"~"mall|department_store|supermarket"',
}
_SEARCH_RADIUS_M = 5000


class OSMPlacesProvider(PlaceProvider):
    """OpenStreetMap (Overpass + Nominatim) places provider — keyless & free."""

    name = "openstreetmap"
    is_live = True

    def __init__(
        self,
        *,
        overpass_url: str,
        nominatim_url: str,
        cache: ProviderCache,
        cache_ttl: int,
        user_agent: str,
        timeout: float = 12.0,
        max_retries: int = 2,
    ) -> None:
        self._overpass_url = overpass_url
        self._nominatim_url = nominatim_url.rstrip("/")
        self._cache = cache
        self._cache_ttl = cache_ttl
        # Nominatim's usage policy requires an identifying User-Agent.
        headers = {"User-Agent": user_agent}
        self._http = HttpClient(
            provider=self.name,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=headers,
        )

    async def search(
        self,
        *,
        destination: str,
        category: str = "attraction",
        cuisine: str | None = None,
        limit: int = 8,
    ) -> PlaceSearch:
        key = make_key("places.osm", {"dest": destination.lower(), "cat": category, "limit": limit})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return PlaceSearch.model_validate(cached)

        coords = await self._geocode(destination)
        if coords is None:
            return PlaceSearch(
                options=[],
                source=self.name,
                is_live=True,
                note=f"Could not locate '{destination}' on OpenStreetMap.",
            )

        lat, lon = coords
        elements = await self._overpass(lat, lon, category, limit)
        # Rank by notability so we surface the *top* tourist spots first, not a
        # random sample: Wikipedia/Wikidata-linked, heritage, and explicitly
        # tagged attractions score highest (OSM has no popularity counts).
        elements.sort(key=lambda el: self._notability(el.get("tags", {}), category), reverse=True)
        options: list[PlaceResult] = []
        for el in elements:
            place = self._normalize(el, category, cuisine)
            if place is not None:
                options.append(place)
            if len(options) >= limit:
                break

        result = PlaceSearch(options=options, source=self.name, is_live=True)
        await self._cache.set_json(key, result.model_dump(), self._cache_ttl)
        return result

    async def _geocode(self, destination: str) -> tuple[float, float] | None:
        """Resolve a destination name to (lat, lon) via Nominatim."""
        raw = await self._http.request_json(
            "GET",
            f"{self._nominatim_url}/search",
            params={"q": destination, "format": "jsonv2", "limit": 1},
        )
        # Nominatim returns a JSON array; HttpClient is typed for objects.
        results = cast("list[dict[str, Any]]", raw)
        if not results:
            return None
        first = results[0]
        lat, lon = _as_float(first.get("lat")), _as_float(first.get("lon"))
        if lat is None or lon is None:
            return None
        return lat, lon

    async def _overpass(
        self, lat: float, lon: float, category: str, limit: int
    ) -> list[dict[str, Any]]:
        """Query Overpass for POIs of ``category`` around the coordinates."""
        flt = _OVERPASS_FILTERS.get(category, _OVERPASS_FILTERS["attraction"])
        # Fetch a few extra so unnamed results can be skipped without going short.
        count = min(60, max(1, limit) * 3)
        query = (
            f"[out:json][timeout:25];"
            f"(nwr[{flt}](around:{_SEARCH_RADIUS_M},{lat},{lon}););"
            f"out center tags {count};"
        )
        payload = await self._http.request_json("POST", self._overpass_url, data={"data": query})
        return cast("list[dict[str, Any]]", payload.get("elements", []))

    @staticmethod
    def _notability(tags: dict[str, Any], category: str) -> float:
        """Heuristic popularity score for ranking (higher = more notable).

        OSM exposes no visit counts, but notable, must-see places almost always
        carry a Wikidata/Wikipedia link and heritage/attraction tagging — strong,
        free signals for "top tourist attractions".
        """
        score = 0.0
        if tags.get("wikidata"):
            score += 3.0
        if tags.get("wikipedia"):
            score += 2.0
        if tags.get("name:en"):
            score += 0.5
        if category == "attraction":
            tourism = tags.get("tourism")
            if tourism == "attraction":
                score += 2.0
            elif tourism in {"museum", "gallery", "viewpoint", "artwork", "theme_park"}:
                score += 1.0
            if tags.get("heritage") or tags.get("historic"):
                score += 1.0
        return score

    @staticmethod
    def _normalize(
        element: dict[str, Any], category: str, cuisine: str | None
    ) -> PlaceResult | None:
        tags = element.get("tags", {})
        name = tags.get("name")
        if not name:  # POIs without a name aren't useful to show
            return None
        # Nodes carry lat/lon directly; ways/relations carry a computed center.
        center = element.get("center", {})
        lat = _as_float(element.get("lat") if "lat" in element else center.get("lat"))
        lon = _as_float(element.get("lon") if "lon" in element else center.get("lon"))
        osm_cuisine = tags.get("cuisine")
        if osm_cuisine:
            osm_cuisine = osm_cuisine.replace("_", " ").replace(";", ", ")
        return PlaceResult(
            name=name,
            category=category,
            address=_compose_address(tags),
            rating=None,  # OSM has no ratings
            user_ratings=None,
            price_level=None,
            latitude=lat,
            longitude=lon,
            open_now=None,
            cuisine=(osm_cuisine or cuisine) if category == "restaurant" else None,
        )


def _compose_address(tags: dict[str, Any]) -> str | None:
    """Build a human address from OSM ``addr:*`` tags, if present."""
    parts = [
        " ".join(p for p in (tags.get("addr:housenumber"), tags.get("addr:street")) if p),
        tags.get("addr:city") or tags.get("addr:suburb"),
    ]
    address = ", ".join(p for p in parts if p)
    return address or None


def _as_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
