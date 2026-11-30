"""Maps provider interface + normalized models (foundation).

Scope this sprint is intentionally a *foundation*: geocoding (name -> coordinate)
and a straight-line distance estimate. Turn-by-turn routing via the Directions
API can slot in behind the same interface later without touching callers.
"""

from __future__ import annotations

import math
from abc import abstractmethod

from pydantic import BaseModel

from app.integrations.shared.base import Provider


class GeoPoint(BaseModel):
    """A normalized geocoded coordinate."""

    label: str
    latitude: float
    longitude: float
    source: str = "offline"
    is_live: bool = False


class RouteEstimate(BaseModel):
    """A straight-line distance estimate between two points (foundation)."""

    origin: GeoPoint
    destination: GeoPoint
    distance_km: float
    note: str = "Straight-line estimate (turn-by-turn routing not enabled)."


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two lat/lon points, in kilometers."""
    radius = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    )
    return round(radius * 2 * math.asin(math.sqrt(a)), 1)


class MapsProvider(Provider):
    """Geocodes place names and estimates distances."""

    @abstractmethod
    async def geocode(self, place: str) -> GeoPoint:
        """Resolve a place name to coordinates."""

    async def route(self, origin: str, destination: str) -> RouteEstimate:
        """Estimate the straight-line route between two places."""
        a = await self.geocode(origin)
        b = await self.geocode(destination)
        return RouteEstimate(
            origin=a,
            destination=b,
            distance_km=haversine_km(a.latitude, a.longitude, b.latitude, b.longitude),
        )
