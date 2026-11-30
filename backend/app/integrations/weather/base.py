"""Weather provider interface + normalized report."""

from __future__ import annotations

from abc import abstractmethod

from pydantic import BaseModel, Field

from app.integrations.shared.base import Provider


class DailyForecast(BaseModel):
    """One day of forecast (normalized across providers)."""

    date: str
    temp_min_c: float
    temp_max_c: float
    condition: str


class WeatherReport(BaseModel):
    """Normalized weather snapshot + short forecast + travel advice."""

    location: str
    country: str | None = None
    timezone_offset_seconds: int | None = None
    temp_c: float | None = None
    feels_like_c: float | None = None
    condition: str = ""
    humidity: int | None = None
    wind_kph: float | None = None
    forecast: list[DailyForecast] = Field(default_factory=list)
    packing: list[str] = Field(default_factory=list)
    advice: str = ""
    source: str = "offline"
    is_live: bool = False


class WeatherProvider(Provider):
    """Returns current weather + forecast for a destination."""

    @abstractmethod
    async def report(self, destination: str, *, date: str | None = None) -> WeatherReport:
        """Return a normalized weather report for ``destination``."""
