"""Destination service — the explorable Explore catalogue.

Reads the capital-city catalogue from the destinations provider (live countries
dataset with an offline fallback) and applies optional filtering/search. Falls
back to the curated offline set if the live fetch fails, so Explore never breaks.
"""

from __future__ import annotations

import logging

from app.integrations.destinations import (
    DestinationProvider,
    create_destination_provider,
)
from app.integrations.destinations.offline import OfflineDestinationProvider
from app.schemas.destination import DestinationView

logger = logging.getLogger("app.services.destination")


class DestinationService:
    """List/filter the explorable destination catalogue."""

    def __init__(self, provider: DestinationProvider | None = None) -> None:
        self._provider = provider or create_destination_provider()

    async def list_destinations(
        self,
        *,
        query: str | None = None,
        region: str | None = None,
        category: str | None = None,
        limit: int = 500,
    ) -> list[DestinationView]:
        try:
            search = await self._provider.list_destinations()
            records = search.options
        except Exception as exc:  # noqa: BLE001 — never break Explore on a fetch error
            logger.warning("destinations fetch failed (%s); using offline set", exc)
            records = (await OfflineDestinationProvider().list_destinations()).options

        q = (query or "").strip().lower()
        reg = (region or "").strip().lower()
        cat = (category or "").strip().lower()
        out: list[DestinationView] = []
        for r in records:
            if q and q not in r.city.lower() and q not in r.country.lower():
                continue
            if reg and reg != "all" and r.region.lower() != reg:
                continue
            if cat and cat != "all" and r.category.lower() != cat:
                continue
            out.append(DestinationView(**r.model_dump()))
            if len(out) >= max(1, limit):
                break
        return out
