"""Deterministic offline weather provider (no network, no key).

Derives a plausible, stable temperature from the destination + month so the app
shows useful packing/advice without a key. Clearly labelled non-live so the UI
can mark it "estimated".
"""

from __future__ import annotations

from app.integrations.weather.advice import advice_for, packing_for
from app.integrations.weather.base import DailyForecast, WeatherProvider, WeatherReport

_CONDITIONS = ["Clear sky", "Partly cloudy", "Overcast", "Light rain"]


def _month_from(date: str | None) -> int:
    """Best-effort month (1-12) from an ISO-ish date; defaults to 6 (June)."""
    if date and len(date) >= 7 and date[4] == "-":
        try:
            return max(1, min(12, int(date[5:7])))
        except ValueError:
            return 6
    return 6


class OfflineWeatherProvider(WeatherProvider):
    """Stable, climate-flavoured estimate used when no live provider is set."""

    name = "offline"
    is_live = False

    async def report(self, destination: str, *, date: str | None = None) -> WeatherReport:
        month = _month_from(date)
        # A simple seasonal curve (northern-hemisphere flavoured), nudged by a
        # deterministic per-destination offset so different cities differ.
        seasonal = 12 + 12 * (1 - abs(month - 7) / 6)  # ~0°C in winter, ~24°C mid-summer
        offset = (sum(ord(c) for c in destination) % 9) - 4
        temp = round(seasonal + offset, 1)
        condition = _CONDITIONS[sum(ord(c) for c in destination) % len(_CONDITIONS)]

        forecast = [
            DailyForecast(
                date=f"day+{i}",
                temp_min_c=round(temp - 4, 1),
                temp_max_c=round(temp + 4, 1),
                condition=condition,
            )
            for i in range(1, 4)
        ]
        return WeatherReport(
            location=destination,
            temp_c=temp,
            feels_like_c=temp,
            condition=condition,
            forecast=forecast,
            packing=packing_for(temp, condition),
            advice=advice_for(temp, condition) + " (estimated — connect OpenWeather for live data)",
            source=self.name,
            is_live=False,
        )
