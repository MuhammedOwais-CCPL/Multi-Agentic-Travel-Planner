"""Planner agent — a specific, weather-aware, progressive day-by-day itinerary.

Unlike a vague outline, this builds a real plan around the destination's *actual*
top attractions and restaurants (fetched via the places tool, shared through the
provider cache with the destination/restaurant agents). Each detailed day names
real sights and eateries with clock times, rough durations, photo tips, and
travel hints — and adapts to that day's forecast. A one-line overview covers the
whole trip; full detail is given for the first N days (progressive disclosure).
"""

import asyncio
import logging
from collections.abc import Callable
from datetime import date, timedelta

from pydantic import BaseModel, Field

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.domain import DayPlan, ItineraryOutline
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest
from app.agents.tools.schemas import HotelSearchInput, PlaceSearchInput, WeatherInput
from app.prompts import load_prompt

logger = logging.getLogger("app.agents.planner")

# How many days we detail up front before offering to expand the rest.
_DEFAULT_DETAIL_DAYS = 10
_WET = ("rain", "snow", "storm", "shower", "drizzle", "sleet")
# The day characters the plan (and the UI) understand.
_DAY_TYPES = frozenset({"arrival", "explore", "rest", "day_trip", "departure"})


class _DraftDay(BaseModel):
    """What the LLM writes for one day: ``DayPlan`` minus the fields we own.

    ``weather`` is deliberately absent. We already have the real forecast and
    set it ourselves; asking the model for a free-text weather line (placed
    right before the morning/afternoon/evening prose) made Gemini 3.x models
    ramble into it and loop for thousands of tokens.
    """

    # The prose fields are required (no defaults): Gemini 3 omits optional
    # properties, which left every morning/afternoon/evening blank.
    title: str
    day_type: str
    morning: str
    afternoon: str
    evening: str
    travel_note: str | None = None


class _DraftOutline(BaseModel):
    """The LLM-facing itinerary schema (see ``_DraftDay``)."""

    focus: str
    days: list[str] = Field(default_factory=list)
    detailed: list[_DraftDay] = Field(default_factory=list)

    def to_outline(self) -> ItineraryOutline:
        return ItineraryOutline(
            focus=self.focus,
            days=self.days,
            detailed=[DayPlan(day=i + 1, **d.model_dump()) for i, d in enumerate(self.detailed)],
        )


def _norm_day_type(value: str | None, index: int, total: int) -> str:
    """Coerce an LLM-provided day type into the known set (infer by position)."""
    v = (value or "").strip().lower().replace("-", "_").replace(" ", "_")
    if v in _DAY_TYPES:
        return v
    if index == 0:
        return "arrival"
    if index == total - 1:
        return "departure"
    return "explore"


def _total_days(request: PlanningRequest) -> int:
    """Best-effort trip length from duration or date range (min 1)."""
    if request.duration_days and request.duration_days > 0:
        return request.duration_days
    if request.start_date and request.end_date:
        try:
            start = date.fromisoformat(request.start_date[:10])
            end = date.fromisoformat(request.end_date[:10])
            span = (end - start).days + 1
            if span > 0:
                return span
        except ValueError:
            pass
    return 3


def _date_for(request: PlanningRequest, day_index: int) -> str | None:
    """ISO date for a given 0-based day offset, when a start date is known."""
    if not request.start_date:
        return None
    try:
        start = date.fromisoformat(request.start_date[:10])
    except ValueError:
        return None
    return (start + timedelta(days=day_index)).isoformat()


@register
class PlannerAgent(BaseAgent):
    name = "planner"
    description = "Builds a specific, weather-aware, progressive day-by-day itinerary."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(
            rationale="Plan real days around the destination's top sights and food.",
            steps=["fetch attractions", "fetch restaurants", "fetch forecast", "sequence days"],
        )

    # --- data gathering ------------------------------------------------------
    async def _places(
        self, request: PlanningRequest, context: ExecutionContext, category: str, limit: int
    ) -> list[str]:
        """Real POI names for the destination (best-effort; empty on failure)."""
        if not request.destination:
            return []
        try:
            result = await context.tools.place.run(
                PlaceSearchInput(destination=request.destination, category=category, limit=limit)
            )
        except Exception:  # noqa: BLE001 - itinerary must not fail on a POI lookup
            logger.warning(
                "planner POI lookup failed (destination=%s, category=%s); " "continuing with no %s",
                request.destination,
                category,
                category,
            )
            return []
        return [o.name for o in result.options if o.name]

    async def _forecast(
        self, request: PlanningRequest, context: ExecutionContext
    ) -> dict[int, str]:
        """Map day-offset → condition string using the weather tool (best-effort)."""
        if not request.destination:
            return {}
        try:
            report = await context.tools.weather.run(
                WeatherInput(destination=request.destination, date=request.start_date)
            )
        except Exception:  # noqa: BLE001 - weather is advisory, never block itinerary
            logger.warning(
                "planner weather lookup failed (destination=%s); continuing without forecast",
                request.destination,
            )
            return {}
        by_day: dict[int, str] = {}
        for i, day in enumerate(report.forecast):
            cond = day.condition
            if day.temp_max_c is not None:
                cond = f"{cond}, up to {day.temp_max_c:.0f}°C"
            by_day[i] = cond
        return by_day

    async def _hotels(
        self, request: PlanningRequest, context: ExecutionContext
    ) -> list[dict[str, str]]:
        """Real hotel options (name + area) so the plan can assume a base hotel.

        Uses the same hotel tool the hotel agent does, so the assumed base matches
        one of the recommended hotels. Best-effort; empty on failure.
        """
        if not request.destination:
            return []
        try:
            result = await context.tools.hotel.run(
                HotelSearchInput(
                    destination=request.destination,
                    check_in=request.start_date,
                    adults=max(1, request.travelers),
                )
            )
        except Exception:  # noqa: BLE001 - a base hotel is a nicety, never block
            logger.warning(
                "planner hotel lookup failed (destination=%s); no base hotel assumed",
                request.destination,
            )
            return []
        return [{"name": o.name, "area": o.area} for o in result.options if o.name]

    # --- itinerary construction ---------------------------------------------
    def _overview(
        self,
        index: int,
        total: int,
        a1: str | None,
        a2: str | None,
        lunch: str | None,
        dinner: str | None,
        dest: str,
    ) -> str:
        parts: list[str] = []
        if index == 0:
            parts.append("arrive & settle in")
        if a1:
            parts.append(a1)
        if lunch:
            parts.append(f"lunch at {lunch}")
        if a2:
            parts.append(a2)
        if dinner:
            parts.append(f"dinner at {dinner}")
        if index == total - 1:
            parts.append("then head home")
        body = ", ".join(parts) if parts else f"a free day to explore {dest} at your own pace"
        return f"Day {index + 1}: {body}"

    def _detailed_day(
        self,
        request: PlanningRequest,
        index: int,
        total: int,
        a1: str | None,
        a2: str | None,
        breakfast: str | None,
        lunch: str | None,
        dinner: str | None,
        weather: str | None,
        hotel_name: str | None = None,
        hotel_area: str | None = None,
    ) -> DayPlan:
        dest = request.destination or "the city"
        wet = bool(weather) and any(w in weather.lower() for w in _WET)
        # A distinct, named breakfast each day; anchored near the assumed hotel.
        near = f" near your hotel ({hotel_name})" if hotel_name else " near your base"
        bfast = f"breakfast at {breakfast}{near}" if breakfast else f"breakfast at a café{near}"

        if index == 0:
            title = f"Arrival & first taste of {dest}"
            if hotel_name:
                base = (
                    f"check into {hotel_name}"
                    + (f" in {hotel_area}" if hotel_area else "")
                    + " (I've assumed this as your base — swap it for any of the "
                    "recommended hotels)"
                )
            else:
                base = "drop your bags at your hotel"
            morning = (
                f"9:00 — Arrive, {base}, then grab {bfast} (~45 min). Ease in with a "
                "gentle wander around the neighbourhood to get your bearings."
            )
        else:
            headline = " & ".join([p for p in (a1, a2) if p]) or f"exploring {dest}"
            title = f"Day {index + 1}: {headline}"
            morning = f"9:00 — Start with {bfast} (~45 min). "
            if a1:
                morning += (
                    f"10:00 — A short walk or ride from your hotel, head to {a1}; give it "
                    "around 2 hours. It's one of today's highlights and a favourite photo "
                    "spot, so go early to beat the crowds and catch the best light."
                )
            else:
                morning += "Spend the morning exploring a lively neighbourhood on foot."

        afternoon = f"13:00 — Lunch at {lunch}. " if lunch else "13:00 — Lunch at a local spot. "
        if a2:
            afternoon += (
                f"14:30 — Wander over to {a2} (a ~15–20 min walk or short ride away) and give "
                "it about 1.5 hours, then enjoy the streets, shops and cafés around it."
            )
        else:
            afternoon += "Spend the afternoon wandering the nearby streets, markets and cafés."
        if wet:
            afternoon += (
                " (Rain's likely today, so keep an umbrella handy and lean on the indoor stops.)"
            )

        if index == total - 1:
            evening = (
                "18:30 — Freshen up, then a leisurely final "
                + (f"dinner at {dinner}" if dinner else "dinner at a favourite local spot")
                + " around 19:30. Grab any last souvenirs and pack for the trip home."
            )
        else:
            evening = (
                "18:30 — Freshen up, then "
                + (f"dinner at {dinner}" if dinner else "dinner at a well-reviewed local spot")
                + " around 19:30. Round off the day with a relaxed evening stroll."
            )

        day_type = "arrival" if index == 0 else "departure" if index == total - 1 else "explore"
        return DayPlan(
            day=index + 1,
            date=_date_for(request, index),
            title=title,
            weather=weather,
            day_type=day_type,
            morning=morning,
            afternoon=afternoon,
            evening=evening,
        )

    def _build(
        self,
        request: PlanningRequest,
        total: int,
        detail: int,
        forecast: dict[int, str],
        attractions: list[str],
        restaurants: list[str],
        assumed: dict[str, str] | None = None,
    ) -> ItineraryOutline:
        dest = request.destination or "your destination"
        focus = (
            ", ".join(request.interests)
            if request.interests
            else "a balanced mix of sights, food and downtime"
        )
        hotel_name = assumed.get("name") if assumed else None
        hotel_area = assumed.get("area") if assumed else None
        days: list[str] = []
        detailed: list[DayPlan] = []
        ai = 0
        nr = len(restaurants)

        def _meal(offset: int) -> str | None:
            # Rotate through the eateries so breakfast/lunch/dinner differ and each
            # day's breakfast is a different named spot (never copy-pasted).
            return restaurants[offset % nr] if nr else None

        for i in range(total):
            a1 = attractions[ai] if ai < len(attractions) else None
            ai += 1
            a2 = attractions[ai] if ai < len(attractions) else None
            ai += 1
            breakfast = _meal(i * 3)
            lunch = _meal(i * 3 + 1)
            dinner = _meal(i * 3 + 2)
            days.append(self._overview(i, total, a1, a2, lunch, dinner, dest))
            if i < detail:
                detailed.append(
                    self._detailed_day(
                        request,
                        i,
                        total,
                        a1,
                        a2,
                        breakfast,
                        lunch,
                        dinner,
                        forecast.get(i),
                        hotel_name,
                        hotel_area,
                    )
                )
        return ItineraryOutline(
            focus=focus,
            days=days,
            detailed=detailed,
            total_days=total,
            detailed_through=detail,
            has_more=detail < total,
        )

    # --- LLM-authored itinerary (primary path) ------------------------------
    def _task(
        self,
        request: PlanningRequest,
        total: int,
        detail: int,
        forecast: dict[int, str],
        attractions: list[str],
        restaurants: list[str],
        markets: list[str],
        parks: list[str],
        hotels: list[dict[str, str]],
        assumed: dict[str, str] | None,
    ) -> str:
        """Compact, context-rich task prompt for the planner LLM.

        Feeds the model the trip shape plus the *real* POIs (attractions, food,
        markets, parks), forecast, interests and remembered personalization so it
        can name specific places on every day rather than vague filler.
        """
        lines = [f"Plan a {total}-day trip."]
        if request.destination:
            lines.append(f"Base destination: {request.destination}")
        if request.origin:
            lines.append(f"Travelling from: {request.origin}")
        if request.start_date:
            lines.append(f"Start date: {request.start_date}")
        lines.append(
            f"Detail the first {detail} day(s) fully; give a one-line overview for "
            f"all {total} days."
        )
        if request.interests:
            lines.append(f"Interests: {', '.join(request.interests)}")
        if request.budget_tier:
            lines.append(f"Budget style: {request.budget_tier}")
        elif request.budget:
            lines.append(f"Budget: about {request.budget:.0f} {request.currency}")
        lines.append(f"Travellers: {request.travelers}")
        if request.known_preferences:
            lines.append(
                "Remembered preferences (apply these): " + "; ".join(request.known_preferences)
            )
        if request.memory_context:
            lines.append(
                "Known about this traveller (personalize to this): "
                + "; ".join(request.memory_context)
            )
        # Things the traveller asked to avoid/skip (from a conversational edit).
        if request.avoid:
            lines.append(
                "MUST AVOID — do not include any of these, and do not suggest close "
                "substitutes for them: " + "; ".join(request.avoid)
            )
        if forecast:
            fc = "; ".join(f"day {i + 1}: {c}" for i, c in sorted(forecast.items()))
            lines.append(f"Forecast — {fc}")
        # Real, named places to anchor the plan on — name these rather than
        # writing "a nearby café" or "local markets".
        if attractions:
            lines.append("Real attractions/sights (name these): " + ", ".join(attractions[:20]))
        if restaurants:
            lines.append("Real places to eat (name these): " + ", ".join(restaurants[:20]))
        if markets:
            lines.append("Real markets & shopping (name these): " + ", ".join(markets[:10]))
        if parks:
            lines.append("Real parks & green spaces (name these): " + ", ".join(parks[:8]))
        # A base hotel to anchor the plan around (one of the recommended hotels).
        if assumed:
            lines.append(
                f"Assume they are staying at {assumed['name']}"
                + (f" in {assumed['area']}" if assumed.get("area") else "")
                + " — one of the recommended hotels. State this assumption once on "
                "day 1, and anchor practical suggestions to it (e.g. 'a 5-minute walk "
                "from your hotel is <restaurant> — don't miss their <dish>')."
            )
        if len(hotels) > 1:
            names = ", ".join(
                f"{h['name']}" + (f" ({h['area']})" if h.get("area") else "") for h in hotels[:3]
            )
            lines.append(f"Recommended hotels (the base is one of these): {names}")
        lines.append(
            "Give a DIFFERENT breakfast spot each day (a specific named café/bakery) "
            "— never repeat the same breakfast."
        )
        lines.append(f"Original request: {request.message}")
        return "\n".join(lines)

    def _normalize(
        self,
        request: PlanningRequest,
        outline: ItineraryOutline,
        total: int,
        detail: int,
        forecast: dict[int, str],
        fallback: Callable[[], ItineraryOutline],
    ) -> ItineraryOutline:
        """Enforce structural invariants on an LLM-authored outline.

        The model writes the prose; we own the numbering, dates, day-type set and
        the progressive-disclosure counters. A visibly broken result (no days, or
        no detail when detail was asked) falls back to the deterministic builder.
        """
        if not outline.days or (detail > 0 and not outline.detailed):
            return fallback()
        detailed = outline.detailed[:detail]
        for i, dp in enumerate(detailed):
            dp.day = i + 1
            if not dp.date:
                dp.date = _date_for(request, i)
            if forecast.get(i):
                dp.weather = forecast.get(i)
            dp.day_type = _norm_day_type(dp.day_type, i, total)
            if dp.day_type != "day_trip":
                dp.travel_note = None
        outline.detailed = detailed
        outline.total_days = total
        outline.detailed_through = len(detailed)
        outline.has_more = outline.detailed_through < total
        return outline

    async def _compose(
        self,
        request: PlanningRequest,
        total: int,
        detail: int,
        forecast: dict[int, str],
        attractions: list[str],
        restaurants: list[str],
        markets: list[str],
        parks: list[str],
        hotels: list[dict[str, str]],
        assumed: dict[str, str] | None,
        fallback: Callable[[], ItineraryOutline],
    ) -> ItineraryOutline:
        """Author the itinerary with the LLM; deterministic builder on any miss.

        The service returns ``fallback()`` when no model is configured or the call
        fails, so this never blocks the run and never silently degrades to a mock
        without a real attempt first.
        """
        result = await self.llm.complete_structured(
            prompt=self._task(
                request,
                total,
                detail,
                forecast,
                attractions,
                restaurants,
                markets,
                parks,
                hotels,
                assumed,
            ),
            schema=_DraftOutline,
            fallback=fallback,
            system=load_prompt(self.name).system,
            temperature=0.6,
        )
        if isinstance(result, _DraftOutline):
            outline = result.to_outline()
        elif isinstance(result, ItineraryOutline):
            outline = result  # the deterministic fallback
        else:
            outline = fallback()
        return self._normalize(request, outline, total, detail, forecast, fallback)

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        total = _total_days(request)
        detail = min(request.detail_days or _DEFAULT_DETAIL_DAYS, total)
        # Fetch enough real POIs to give each detailed day fresh sights/eateries,
        # plus real markets and parks so "downtime" is named, not generic.
        need = max(2 * detail, 8)
        # These are independent live lookups (each already degrades to [] / {} on
        # error); fetch them concurrently so a slow provider (e.g. OSM Overpass)
        # costs the *max* latency, not the sum. Same data, same detail — faster.
        attractions, restaurants, markets, parks, forecast, hotels = await asyncio.gather(
            self._places(request, context, "attraction", need),
            self._places(request, context, "restaurant", need),
            self._places(request, context, "shopping", 8),
            self._places(request, context, "park", 6),
            self._forecast(request, context),
            self._hotels(request, context),
        )
        # Assume the top recommended hotel as the base to anchor the plan around.
        assumed = hotels[0] if hotels else None

        def fallback() -> ItineraryOutline:
            return self._build(request, total, detail, forecast, attractions, restaurants, assumed)

        outline = await self._compose(
            request,
            total,
            detail,
            forecast,
            attractions,
            restaurants,
            markets,
            parks,
            hotels,
            assumed,
            fallback,
        )
        return {"outline": outline.model_dump()}

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        outline = data["outline"]
        total = outline["total_days"]  # type: ignore[index]
        detail = outline["detailed_through"]  # type: ignore[index]
        tail = f", detailed for the first {detail}" if outline["has_more"] else ""  # type: ignore[index]
        return f"Planned {total} days{tail}, focused on {outline['focus']}."  # type: ignore[index]
