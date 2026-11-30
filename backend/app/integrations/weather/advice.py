"""Shared packing/travel-advice heuristics for weather reports.

Used by both the live and offline providers so the *advice* a traveler sees is
consistent regardless of which backend produced the underlying numbers.
"""

from __future__ import annotations


def packing_for(temp_c: float | None, condition: str) -> list[str]:
    """Suggest packing items from temperature + a free-text condition."""
    items: list[str] = ["Comfortable walking shoes", "Travel adapter"]
    cond = condition.lower()

    if temp_c is not None:
        if temp_c <= 5:
            items += ["Heavy coat", "Thermal layers", "Gloves & hat"]
        elif temp_c <= 15:
            items += ["Warm jacket", "Layers"]
        elif temp_c <= 25:
            items += ["Light layers", "Light jacket for evenings"]
        else:
            items += ["Lightweight clothing", "Sunglasses", "Sunscreen", "Reusable water bottle"]

    if any(w in cond for w in ("rain", "drizzle", "shower", "thunder")):
        items.append("Umbrella / rain jacket")
    if "snow" in cond:
        items.append("Waterproof boots")

    # De-duplicate while preserving order (dict keys keep insertion order).
    return list(dict.fromkeys(items))


def advice_for(temp_c: float | None, condition: str) -> str:
    """Produce a one-line travel-advice string."""
    if temp_c is None:
        return "Check a live forecast closer to your travel dates."
    cond = condition.lower()
    if any(w in cond for w in ("rain", "storm", "thunder")):
        return "Pack rain protection and plan some indoor activities."
    if temp_c <= 5:
        return "Expect cold weather — dress in warm layers."
    if temp_c >= 30:
        return "Hot weather expected — stay hydrated and avoid midday sun."
    return "Mild conditions expected — pack flexible layers."
