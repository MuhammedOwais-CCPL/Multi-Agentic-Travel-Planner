"""Trip intake — turn a traveler's free-text message into structured fields.

The frontend sends a single natural-language ``message`` (e.g. "5 days in Paris
for art and food, mid-range budget"). The specialist agents and the supervisor,
however, route and search on structured fields (``destination``, ``origin``,
dates, ``budget``...). This module bridges the two: it extracts those fields
*before* routing, so the supervisor can select flight/hotel/weather and each
agent searches the right place.

Extraction is LLM-first (real understanding) with a deterministic regex fallback
so a missing/slow model never blocks a run. Nothing is fabricated — fields we
cannot infer stay empty.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from app.agents.context import ExecutionContext
from app.agents.schemas import PlanningRequest

_INTAKE_SYSTEM = (
    "You extract structured trip parameters from a traveler's message. "
    "Return ONLY what is clearly stated or strongly implied; use null when unknown. "
    "destination = the place they want to visit (city or country). "
    "origin = where they depart from. "
    "duration_days = number of days for the trip. "
    "budget = the total budget as a number, in the stated or implied currency. "
    "travelers = number of people. "
    "interests = short lowercase tags (e.g. food, art, history, beach, nature, nightlife). "
    "destination_is_real = whether the destination is a REAL, geographic place you could "
    "actually travel to. Set true for ANY genuine city, town, village, region, country, or "
    "landmark — including small or obscure ones. Set false ONLY when the destination is "
    "clearly fictional/imaginary (e.g. Narnia) or is gibberish / not a real place "
    "(e.g. 'asdfgh', 'blargville'). Use null when no destination is mentioned."
)

# Words that frequently follow "in"/"to" but are not destinations.
_STOPWORDS = {
    "the",
    "a",
    "an",
    "october",
    "november",
    "december",
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "spring",
    "summer",
    "autumn",
    "fall",
    "winter",
    "days",
    "day",
    "weeks",
    "week",
}

_INTEREST_VOCAB = (
    "food",
    "art",
    "history",
    "beach",
    "nature",
    "nightlife",
    "photography",
    "shopping",
    "hiking",
    "culture",
    "museums",
    "adventure",
    "wine",
    "music",
)


_BUDGET_TIER_WORDS = {
    "budget": "budget",
    "cheap": "budget",
    "affordable": "budget",
    "backpack": "budget",
    "shoestring": "budget",
    "mid-range": "mid-range",
    "midrange": "mid-range",
    "moderate": "mid-range",
    "comfortable": "mid-range",
    "luxury": "luxury",
    "luxurious": "luxury",
    "premium": "luxury",
    "splurge": "luxury",
    "five star": "luxury",
    "5 star": "luxury",
}


# Assumed total-budget range (USD) per traveler per day for each tier, used to
# state a transparent assumption when the user gives only a vague tier.
BUDGET_TIER_PER_DAY = {
    "budget": (60, 120),
    "mid-range": (150, 300),
    "luxury": (400, 900),
}


def assumed_budget_range(tier: str, days: int, travelers: int) -> tuple[int, int] | None:
    """Return an assumed (low, high) total USD budget for a qualitative tier."""
    per_day = BUDGET_TIER_PER_DAY.get(tier.lower())
    if not per_day:
        return None
    days = max(1, days)
    travelers = max(1, travelers)
    low, high = per_day
    return low * days * travelers, high * days * travelers


class TripParams(BaseModel):
    """Structured trip parameters extracted from a free-text message."""

    destination: str | None = None
    origin: str | None = None
    duration_days: int | None = None
    budget: float | None = None
    budget_tier: str | None = None
    currency: str | None = None
    travelers: int | None = None
    interests: list[str] = Field(default_factory=list)
    # Whether the destination is a real, plannable place. None when unknown (no
    # destination given, or the deterministic fallback which can't judge realness).
    destination_is_real: bool | None = None


class ClarifyingQuestion(BaseModel):
    """A single question to ask the traveler when the request is too vague."""

    field: str
    question: str
    options: list[str] = Field(default_factory=list)


def needed_clarifications(request: PlanningRequest) -> list[ClarifyingQuestion]:
    """Return clarifying questions for missing critical info (empty == ready).

    We refuse to silently invent a trip: without a destination we cannot plan at
    all, and origin/budget/dates materially change flights, costs, and the
    itinerary. The user can still bypass this with ``allow_assumptions``.
    """
    if request.allow_assumptions:
        return []

    questions: list[ClarifyingQuestion] = []
    if not request.destination:
        questions.append(
            ClarifyingQuestion(
                field="destination",
                question="Where are you dreaming of going? (a city or country)",
            )
        )
    if not request.origin:
        questions.append(
            ClarifyingQuestion(
                field="origin",
                question="Which city will you fly out from? I need this to find flights.",
            )
        )
    # Ask for real dates even when a duration is known — the month/season shapes
    # the weather and the whole itinerary.
    if not request.start_date:
        hint = " (e.g. 12–17 October, or 'first week of June')"
        length = f" You mentioned {request.duration_days} days —" if request.duration_days else ""
        questions.append(
            ClarifyingQuestion(
                field="dates",
                question=f"When are you travelling?{length} which dates{hint}?",
            )
        )
    # Ask for an exact amount whenever we don't have a number — even if a vague
    # tier ("mid-range") was mentioned, so we can plan precisely (and if the user
    # stays vague, the budget agent states its assumption transparently).
    if request.budget is None:
        tier_note = (
            f" You said {request.budget_tier} — roughly how much in total (USD)?"
            if request.budget_tier
            else " Roughly how much in total, or pick a tier?"
        )
        questions.append(
            ClarifyingQuestion(
                field="budget",
                question=f"What's your budget?{tier_note}",
                options=["Budget", "Mid-range", "Luxury"],
            )
        )
    return questions


def _heuristic(message: str) -> TripParams:
    """Best-effort regex extraction used when the LLM is unavailable/fails."""
    text = message.strip()
    lower = text.lower()

    # Budget: "$2500", "budget of 2500", "2500 usd".
    budget: float | None = None
    currency: str | None = None
    money = re.search(r"(?:\$|usd\s*|budget(?:\s*of)?\s*\$?)\s*([\d][\d,]{2,})", lower)
    if money:
        budget = float(money.group(1).replace(",", ""))
        currency = "USD"

    # Qualitative budget tier ("mid-range", "luxury", "budget"...).
    budget_tier: str | None = None
    for word, tier in _BUDGET_TIER_WORDS.items():
        if word in lower:
            budget_tier = tier
            break

    # Duration: "5 days", "a week", "10-day".
    days: int | None = None
    dmatch = re.search(r"(\d+)\s*[- ]?\s*(?:day|days|night|nights)", lower)
    if dmatch:
        days = int(dmatch.group(1))
    elif "week" in lower:
        wmatch = re.search(r"(\d+)\s*weeks?", lower)
        days = int(wmatch.group(1)) * 7 if wmatch else 7

    # Travelers: "2 people", "for 3 travelers", "couple".
    travelers: int | None = None
    tmatch = re.search(r"(\d+)\s*(?:people|persons?|travel?ers|adults|guests)", lower)
    if tmatch:
        travelers = int(tmatch.group(1))
    elif "couple" in lower or "two of us" in lower:
        travelers = 2

    # Destination: first capitalized phrase after "in"/"to"/"visit".
    destination: str | None = None
    dest = re.search(
        r"\b(?:in|to|visit|visiting|explore|exploring)\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)?)",
        text,
    )
    if dest:
        candidate = dest.group(1).strip()
        first = candidate.split()[0]
        if first.lower() not in _STOPWORDS:
            destination = candidate

    interests = [w for w in _INTEREST_VOCAB if w in lower]

    return TripParams(
        destination=destination,
        budget=budget,
        budget_tier=budget_tier,
        currency=currency,
        duration_days=days,
        travelers=travelers,
        interests=interests,
    )


async def extract_params(request: PlanningRequest, context: ExecutionContext) -> TripParams:
    """Extract structured trip params from the request message (LLM + fallback)."""
    if not context.llm.enabled:
        return _heuristic(request.message)
    try:
        result = await context.llm.complete_structured(
            prompt=f"Traveler message:\n{request.message}",
            schema=TripParams,
            system=_INTAKE_SYSTEM,
            fallback=lambda: _heuristic(request.message),
            # Intake is simple field extraction — the fast model handles it well
            # and it sits on the sequential critical path before the fan-out.
            fast=True,
        )
        params = result if isinstance(result, TripParams) else _heuristic(request.message)
    except Exception:  # noqa: BLE001 - extraction must never break a run
        params = _heuristic(request.message)
    # Backfill anything the model left blank using the deterministic parser.
    fallback = _heuristic(request.message)
    return TripParams(
        destination=params.destination or fallback.destination,
        origin=params.origin or fallback.origin,
        duration_days=params.duration_days or fallback.duration_days,
        budget=params.budget or fallback.budget,
        budget_tier=params.budget_tier or fallback.budget_tier,
        currency=params.currency or fallback.currency,
        travelers=params.travelers or fallback.travelers,
        interests=params.interests or fallback.interests,
        # Realness is a model-only judgement (the regex fallback leaves it None).
        destination_is_real=params.destination_is_real,
    )


def merge_into_request(request: PlanningRequest, params: TripParams) -> PlanningRequest:
    """Return a copy of the request with extracted params filling empty fields."""
    update: dict[str, object] = {}
    if not request.destination and params.destination:
        update["destination"] = params.destination
    if not request.origin and params.origin:
        update["origin"] = params.origin
    if not request.budget and params.budget:
        update["budget"] = params.budget
    if not request.budget_tier and params.budget_tier:
        update["budget_tier"] = params.budget_tier
    if not request.duration_days and params.duration_days:
        update["duration_days"] = params.duration_days
    if request.currency == "USD" and params.currency:
        update["currency"] = params.currency
    if request.travelers <= 1 and params.travelers and params.travelers > 1:
        update["travelers"] = params.travelers
    if params.interests:
        merged = list(dict.fromkeys([*request.interests, *params.interests]))
        update["interests"] = merged
    return request.model_copy(update=update) if update else request
