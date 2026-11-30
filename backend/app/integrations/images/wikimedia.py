"""Wikimedia/Wikipedia image provider — free, no key, no card.

Uses the MediaWiki API (``prop=pageimages``) to fetch a representative thumbnail
for each place name in a single batched request, following title normalization
and redirects so e.g. "eiffel tower" → the "Eiffel Tower" page image. Famous
attractions/landmarks resolve well; obscure POIs simply return no image. Per the
Wikimedia API etiquette we send a descriptive User-Agent and cache results.
"""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.images.base import ImageProvider
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.images")

_MAX_TITLES = 40  # MediaWiki allows up to 50 titles per query.


class WikimediaImageProvider(ImageProvider):
    """Fetch place thumbnails from Wikipedia via the MediaWiki API."""

    name = "wikimedia"
    is_live = True

    def __init__(
        self,
        *,
        api_url: str,
        cache: ProviderCache,
        cache_ttl: int,
        user_agent: str,
        thumb_size: int = 600,
        timeout: float = 12.0,
        max_retries: int = 2,
    ) -> None:
        self._api_url = api_url
        self._cache = cache
        self._cache_ttl = cache_ttl
        self._thumb_size = thumb_size
        self._http = HttpClient(
            provider=self.name,
            timeout=timeout,
            max_retries=max_retries,
            default_headers={"User-Agent": user_agent},
        )

    async def images_for(self, names: list[str], *, context: str | None = None) -> dict[str, str]:
        names = [n for n in names if n][:_MAX_TITLES]
        if not names:
            return {}

        key = make_key("images.wiki", {"names": sorted(n.lower() for n in names)})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return cached

        payload = await self._http.request_json(
            "GET",
            self._api_url,
            params={
                "action": "query",
                "format": "json",
                "prop": "pageimages",
                "piprop": "thumbnail",
                "pithumbsize": self._thumb_size,
                "titles": "|".join(names),
                "redirects": 1,
            },
        )
        result = self._map_names_to_thumbs(names, payload)
        await self._cache.set_json(key, result, self._cache_ttl)
        return result

    @staticmethod
    def _map_names_to_thumbs(names: list[str], payload: dict[str, Any]) -> dict[str, str]:
        """Resolve each requested name through normalize/redirect chains to a thumb."""
        query = payload.get("query", {}) or {}
        # title (lowercased) -> thumbnail url
        title_to_thumb: dict[str, str] = {}
        for page in (query.get("pages", {}) or {}).values():
            title = page.get("title")
            thumb = (page.get("thumbnail") or {}).get("source")
            if title and thumb:
                title_to_thumb[title.lower()] = thumb

        normalized = {n["from"].lower(): n["to"] for n in query.get("normalized", []) or []}
        redirects = {r["from"].lower(): r["to"] for r in query.get("redirects", []) or []}

        out: dict[str, str] = {}
        for name in names:
            step1 = normalized.get(name.lower(), name)
            step2 = redirects.get(step1.lower(), step1)
            thumb = title_to_thumb.get(step2.lower())
            if thumb:
                out[name] = thumb
        return out
