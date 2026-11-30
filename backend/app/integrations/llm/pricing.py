"""LLM cost estimation.

A small per-model price table (USD per 1M tokens) used to estimate the cost of a
run for monitoring/analytics. Prices are approximate and centralized here so they
are easy to update; unknown models fall back to a conservative default.
"""

from __future__ import annotations

# USD per 1,000,000 tokens: (prompt, completion).
_PRICES: dict[str, tuple[float, float]] = {
    "gemini-2.5-pro": (1.25, 10.0),
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-1.5-pro": (1.25, 5.0),
    "gemini-1.5-flash": (0.075, 0.30),
    # OpenRouter model ids (provider/model).
    "google/gemini-3.8-flash": (0.83, 4.12),
    "google/gemini-3.7-flash": (0.75, 3.75),
    "google/gemini-3.5-flash": (1.50, 9.00),
    "google/gemini-3.5-flash-lite": (0.30, 2.50),
    "google/gemini-3.1-flash-lite": (0.25, 1.50),
    "google/gemini-2.5-flash": (0.30, 2.50),
    "google/gemini-2.5-flash-lite": (0.10, 0.40),
}
_DEFAULT = (1.25, 10.0)


def estimate_cost_usd(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """Estimate the USD cost of a call from its token counts."""
    prompt_price, completion_price = _PRICES.get(model, _DEFAULT)
    cost = (prompt_tokens / 1_000_000) * prompt_price + (
        completion_tokens / 1_000_000
    ) * completion_price
    return round(cost, 6)
