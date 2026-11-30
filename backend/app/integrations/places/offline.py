"""Deterministic offline places provider (no network, no key)."""

from __future__ import annotations

from app.integrations.places.base import PlaceProvider, PlaceResult, PlaceSearch

_REST_NAMES = ["Olive & Vine", "The Copper Pot", "Lantern House", "Saffron", "Riverside Grill"]
_ATTRACTIONS = [
    "Old Town Square",
    "City Museum",
    "Botanical Gardens",
    "Harbor Walk",
    "Hilltop Viewpoint",
]
_PRICE = ["$", "$$", "$$$"]


class OfflinePlaceProvider(PlaceProvider):
    """Static, destination-derived POIs used when Google Places is unconfigured."""

    name = "offline"
    is_live = False

    async def search(
        self,
        *,
        destination: str,
        category: str = "attraction",
        cuisine: str | None = None,
        limit: int = 8,
    ) -> PlaceSearch:
        seed = sum(ord(c) for c in destination)
        is_food = category == "restaurant"
        pool = _REST_NAMES if is_food else _ATTRACTIONS
        options: list[PlaceResult] = []
        for i in range(min(limit, 5)):
            options.append(
                PlaceResult(
                    name=f"{pool[(seed + i) % len(pool)]}",
                    category=category,
                    address=f"{destination}",
                    rating=round(4.0 + ((seed + i) % 10) / 10, 1),
                    user_ratings=120 + (seed + i * 37) % 900,
                    price_level=_PRICE[(seed + i) % len(_PRICE)] if is_food else None,
                    cuisine=cuisine if is_food else None,
                )
            )
        return PlaceSearch(
            options=options,
            source=self.name,
            is_live=False,
            note="Estimated places — connect Google Places for live results.",
        )
