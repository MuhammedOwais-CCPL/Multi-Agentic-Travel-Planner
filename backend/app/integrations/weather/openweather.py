"""Live weather provider backed by OpenWeather (free tier).

Flow: geocode the destination → current weather → 5-day/3-hour forecast, then
normalize into :class:`WeatherReport`. Results are cached to protect the free
quota. Endpoints used (all free tier):

- Geocoding:  ``/geo/1.0/direct``
- Current:    ``/data/2.5/weather``
- Forecast:   ``/data/2.5/forecast``  (3-hourly; we reduce to daily min/max)
"""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

from app.integrations.shared.base import ProviderResponseError
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient
from app.integrations.weather.advice import advice_for, packing_for
from app.integrations.weather.base import DailyForecast, WeatherProvider, WeatherReport

logger = logging.getLogger("app.providers.weather")

_BASE = "https://api.openweathermap.org"


class OpenWeatherProvider(WeatherProvider):
    """OpenWeather current + forecast provider."""

    name = "openweather"
    is_live = True

    def __init__(
        self,
        *,
        api_key: str,
        cache: ProviderCache,
        cache_ttl: int,
        timeout: float = 12.0,
        max_retries: int = 2,
    ) -> None:
        self._api_key = api_key
        self._cache = cache
        self._cache_ttl = cache_ttl
        self._http = HttpClient(
            provider=self.name, base_url=_BASE, timeout=timeout, max_retries=max_retries
        )

    async def report(self, destination: str, *, date: str | None = None) -> WeatherReport:
        key = make_key("weather.report", {"q": destination.lower()})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return WeatherReport.model_validate(cached)

        lat, lon, name, country = await self._geocode(destination)
        current = await self._http.request_json(
            "GET",
            "/data/2.5/weather",
            params={"lat": lat, "lon": lon, "units": "metric", "appid": self._api_key},
        )
        forecast = await self._forecast(lat, lon)

        weather_list = current.get("weather") or [{}]
        condition = str(weather_list[0].get("description", "")).capitalize()
        main = current.get("main", {})
        wind = current.get("wind", {})
        temp = _as_float(main.get("temp"))

        report = WeatherReport(
            location=name or destination,
            country=country,
            timezone_offset_seconds=_as_int(current.get("timezone")),
            temp_c=temp,
            feels_like_c=_as_float(main.get("feels_like")),
            condition=condition,
            humidity=_as_int(main.get("humidity")),
            wind_kph=round(_as_float(wind.get("speed"), 0.0) * 3.6, 1),
            forecast=forecast,
            packing=packing_for(temp, condition),
            advice=advice_for(temp, condition),
            source=self.name,
            is_live=True,
        )
        await self._cache.set_json(key, report.model_dump(), self._cache_ttl)
        return report

    async def _geocode(self, destination: str) -> tuple[float, float, str, str | None]:
        rows = await self._http.request_json(
            "GET",
            "/geo/1.0/direct",
            params={"q": destination, "limit": 1, "appid": self._api_key},
        )
        # The geocoding endpoint returns a JSON array; httpx decodes it as a list.
        if not isinstance(rows, list) or not rows:
            raise ProviderResponseError(
                f"openweather could not geocode {destination!r}", provider=self.name
            )
        row = rows[0]
        return (
            _as_float(row.get("lat")),
            _as_float(row.get("lon")),
            str(row.get("name", destination)),
            row.get("country"),
        )

    async def _forecast(self, lat: float, lon: float) -> list[DailyForecast]:
        payload = await self._http.request_json(
            "GET",
            "/data/2.5/forecast",
            params={"lat": lat, "lon": lon, "units": "metric", "appid": self._api_key},
        )
        buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for entry in payload.get("list", []):
            day = str(entry.get("dt_txt", ""))[:10]
            if day:
                buckets[day].append(entry)

        days: list[DailyForecast] = []
        for day in sorted(buckets)[:4]:
            entries = buckets[day]
            temps = [_as_float(e.get("main", {}).get("temp")) for e in entries]
            cond_entry = entries[len(entries) // 2]
            condition = str(
                (cond_entry.get("weather") or [{}])[0].get("description", "")
            ).capitalize()
            days.append(
                DailyForecast(
                    date=day,
                    temp_min_c=round(min(temps), 1),
                    temp_max_c=round(max(temps), 1),
                    condition=condition,
                )
            )
        return days


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
