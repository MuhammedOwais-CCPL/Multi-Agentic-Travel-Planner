"""Deterministic offline hotel provider (no network, no key)."""

from __future__ import annotations

from app.integrations.hotels.base import HotelProvider, HotelResult, HotelSearch

_AREAS = ["City Center", "Old Town", "Riverside", "Business District"]
_AMENITIES = ["Free WiFi", "Breakfast", "Pool", "Gym", "Airport shuttle", "Spa"]
_NAMES = ["Grand", "Park", "Plaza", "Boutique", "Harbor", "Garden"]


class OfflineHotelProvider(HotelProvider):
    """Static, destination-derived hotel options used without Amadeus creds."""

    name = "offline"
    is_live = False

    async def search(
        self,
        *,
        destination: str,
        check_in: str | None = None,
        check_out: str | None = None,
        adults: int = 1,
        max_price_per_night: float | None = None,
    ) -> HotelSearch:
        seed = sum(ord(c) for c in destination)
        options: list[HotelResult] = []
        for i in range(4):
            price = float(90 + ((seed + i * 47) % 260))
            if max_price_per_night is not None and price > max_price_per_night:
                price = max_price_per_night
            options.append(
                HotelResult(
                    name=f"{_NAMES[(seed + i) % len(_NAMES)]} {destination} Hotel",
                    area=_AREAS[(seed + i) % len(_AREAS)],
                    rating=round(3.6 + ((seed + i) % 14) / 10, 1),
                    price_per_night=price,
                    currency="USD",
                    amenities=[_AMENITIES[(seed + i + j) % len(_AMENITIES)] for j in range(3)],
                )
            )
        return HotelSearch(
            options=options,
            source=self.name,
            is_live=False,
            note="Estimated options — connect Amadeus for live availability.",
        )
