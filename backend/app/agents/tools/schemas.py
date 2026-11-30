"""Tool input schemas (normalized, provider-agnostic).

Outputs are the normalized provider models (``FlightSearch``, ``HotelSearch``,
``PlaceSearch``, ``WeatherReport``, ``ConversionResult``) so the same shape flows
provider → tool → agent → frontend without re-mapping.
"""

from __future__ import annotations

from pydantic import BaseModel


class FlightSearchInput(BaseModel):
    origin: str | None = None
    destination: str
    depart_date: str | None = None
    return_date: str | None = None
    adults: int = 1


class HotelSearchInput(BaseModel):
    destination: str
    check_in: str | None = None
    check_out: str | None = None
    adults: int = 1
    max_price_per_night: float | None = None


class PlaceSearchInput(BaseModel):
    destination: str
    category: str = "attraction"
    cuisine: str | None = None
    limit: int = 8


class WeatherInput(BaseModel):
    destination: str
    date: str | None = None


class CurrencyInput(BaseModel):
    amount: float
    from_currency: str
    to_currency: str
