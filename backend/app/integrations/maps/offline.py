"""Deterministic offline maps provider (no network, no key).

Derives stable pseudo-coordinates from the place name so distance estimates are
consistent across runs. Clearly non-live; for real coordinates connect Google.
"""

from __future__ import annotations

from app.integrations.maps.base import GeoPoint, MapsProvider


class OfflineMapsProvider(MapsProvider):
    """Pseudo-geocoder used when no Google key is configured."""

    name = "offline"
    is_live = False

    async def geocode(self, place: str) -> GeoPoint:
        seed = sum(ord(c) for c in place)
        # Map the seed into plausible lat/lon ranges deterministically.
        lat = round((seed % 1500) / 10 - 75, 4)  # -75..75
        lon = round((seed % 3600) / 10 - 180, 4)  # -180..180
        return GeoPoint(label=place, latitude=lat, longitude=lon, source=self.name, is_live=False)
