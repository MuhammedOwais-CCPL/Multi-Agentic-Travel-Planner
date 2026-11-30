"""Live destinations provider backed by an open countries dataset — no key, no card.

Fetches the canonical open **mledoze/countries** dataset (the same ODbL data that
powers REST Countries) straight from GitHub raw. It needs no API key, no account
and no credit card, and it's fetched at runtime (not hardcoded) so the catalogue
stays dynamic — every country's capital, region, coordinates and flag.

The derived catalogue (one entry per capital city) is cached so the ~1.4 MB
download and mapping happen at most once per TTL window; on any fetch error the
factory falls back to a small curated offline set so Explore never breaks.
"""

from __future__ import annotations

import logging
import re
from typing import Any, cast

from app.integrations.destinations.base import (
    DestinationProvider,
    DestinationRecord,
    DestinationSearch,
)
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.destinations")

# Subregions that are overwhelmingly island/beach destinations.
_BEACH_SUBREGIONS = {
    "caribbean",
    "polynesia",
    "melanesia",
    "micronesia",
}
# A few capitals better described by a non-default category than their region.
_CATEGORY_OVERRIDES = {
    "kathmandu": "Mountain",
    "thimphu": "Mountain",
    "la paz": "Mountain",
    "bern": "Mountain",
    "quito": "Mountain",
    "sanaa": "Mountain",
    "male": "Beach",
    "victoria": "Beach",
    "nassau": "Beach",
    "honiara": "Beach",
    "reykjavik": "Adventure",
    "ulaanbaatar": "Adventure",
    "windhoek": "Adventure",
}


def _slugify(value: str) -> str:
    """URL/id-safe slug (lowercased, ascii-ish) matching the frontend key."""
    text = value.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-") or "destination"


def _category(city: str, region: str, subregion: str | None) -> str:
    """Best-effort travel category from geography (Explore filter chips)."""
    override = _CATEGORY_OVERRIDES.get(city.lower())
    if override:
        return override
    sub = (subregion or "").lower()
    if any(k in sub for k in _BEACH_SUBREGIONS):
        return "Beach"
    reg = region.lower()
    if reg == "europe":
        return "Cultural" if "southern" in sub else "City"
    if reg == "asia":
        return "Cultural"
    if reg == "africa":
        return "Adventure"
    if reg == "oceania":
        return "Beach"
    # Americas + anything else.
    return "City"


def _record(country: dict[str, Any]) -> DestinationRecord | None:
    """Map one dataset country to a capital-city destination record."""
    capitals = country.get("capital") or []
    if not capitals:
        return None
    city = str(capitals[0]).strip()
    if not city:
        return None
    name = country.get("name") or {}
    country_name = str(name.get("common") or "").strip()
    cca2 = str(country.get("cca2") or "").strip().upper()
    region = str(country.get("region") or "").strip() or "World"
    subregion = country.get("subregion") or None
    latlng = country.get("latlng") or []
    lat = float(latlng[0]) if len(latlng) >= 2 else None
    lon = float(latlng[1]) if len(latlng) >= 2 else None
    category = _category(city, region, subregion)
    tagline = f"Capital of {country_name} · {subregion or region}" if country_name else region
    flag_url = f"https://flagcdn.com/w320/{cca2.lower()}.png" if cca2 else None
    return DestinationRecord(
        slug=_slugify(city),
        city=city,
        country=country_name or region,
        country_code=cca2,
        region=region,
        subregion=subregion,
        category=category,
        tagline=tagline,
        latitude=lat,
        longitude=lon,
        flag_url=flag_url,
        image_url=None,
    )


class CountriesDestinationProvider(DestinationProvider):
    """Capital-city catalogue from the open countries dataset — keyless & free."""

    name = "mledoze-countries"
    is_live = True

    def __init__(
        self,
        *,
        dataset_url: str,
        cache: ProviderCache,
        cache_ttl: int,
        user_agent: str,
        timeout: float = 20.0,
        max_retries: int = 2,
    ) -> None:
        self._dataset_url = dataset_url
        self._cache = cache
        self._cache_ttl = cache_ttl
        self._http = HttpClient(
            provider=self.name,
            timeout=timeout,
            max_retries=max_retries,
            default_headers={"User-Agent": user_agent},
        )

    async def list_destinations(self) -> DestinationSearch:
        key = make_key("destinations.capitals", {"url": self._dataset_url})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return DestinationSearch.model_validate(cached)

        raw = await self._http.request_json("GET", self._dataset_url)
        # The dataset is a JSON array; HttpClient is typed for objects.
        countries = cast("list[dict[str, Any]]", raw)
        records = [rec for c in countries if (rec := _record(c)) is not None]
        # Stable, friendly order: by country name then city.
        records.sort(key=lambda r: (r.country.lower(), r.city.lower()))
        result = DestinationSearch(options=records, source=self.name, is_live=True)
        await self._cache.set_json(key, result.model_dump(), self._cache_ttl)
        return result
