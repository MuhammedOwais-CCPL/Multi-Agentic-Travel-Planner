"""Hotel agent — live accommodation options via the hotel tool."""

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest
from app.agents.tools.schemas import HotelSearchInput

# Interest → why-this-location phrasing (grounded, no fabricated interior claims).
_INTEREST_STAY = {
    "museums": "handy for the museums and galleries you mentioned",
    "art": "close to the art scene and galleries you love",
    "history": "near the historic quarter and old-town sights",
    "food": "right in the middle of the food scene",
    "nightlife": "a short walk from the nightlife",
    "beach": "close to the water",
    "nature": "a good base for getting out into nature",
    "shopping": "near the best shopping streets",
    "photography": "close to the most photogenic spots",
}


@register
class HotelAgent(BaseAgent):
    name = "hotel"
    description = "Finds normalized accommodation options via the hotel provider."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(rationale="Search hotels for the stay.", steps=["query hotel tool"])

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        result = await context.tools.hotel.run(
            HotelSearchInput(
                destination=request.destination or "",
                check_in=request.start_date,
                check_out=request.end_date,
                adults=max(1, request.travelers),
            )
        )
        return {
            "hotels": result.model_dump(),
            "recommendation": self._recommend(result.options, request),
        }

    @staticmethod
    def _recommend(options: list, request: PlanningRequest) -> dict[str, object] | None:
        """Pick the top stay and explain why, tying it to the traveler's interests."""
        if not options:
            return None
        # Best = highest rating, then cheapest per night.
        best = max(options, key=lambda h: (h.rating or 0.0, -(h.price_per_night or 1e9)))
        bits: list[str] = []
        if best.rating:
            bits.append(f"it's one of the higher-rated stays ({best.rating}★)")
        interest_phrase = next(
            (_INTEREST_STAY[i.lower()] for i in request.interests if i.lower() in _INTEREST_STAY),
            None,
        )
        if interest_phrase:
            bits.append(f"and it's {interest_phrase}")
        elif best.area:
            bits.append(f"and it's well placed in {best.area}")
        amenities = getattr(best, "amenities", None) or []
        if amenities:
            bits.append(f"with {', '.join(amenities[:3]).lower()}")
        why = " ".join(bits) if bits else "it's a solid, well-located choice"
        area = f", {best.area}" if best.area else ""
        price = (
            f" from {best.currency} {best.price_per_night:.0f}/night"
            if best.price_per_night
            else ""
        )
        reason = f"Top stay: {best.name}{area}{price}. I picked it because {why}."
        return {
            "name": best.name,
            "area": best.area,
            "rating": best.rating,
            "price_per_night": best.price_per_night,
            "currency": best.currency,
            "booking_url": getattr(best, "booking_url", None),
            "reason": reason,
        }

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        hotels = data["hotels"]
        options = hotels["options"]  # type: ignore[index]
        if not options:
            return "No hotel options found."
        tag = "live" if hotels["is_live"] else "estimated"  # type: ignore[index]
        top = options[0]
        price = top.get("price_per_night")
        price_txt = f" from {top['currency']} {price:.0f}/night" if price else ""
        return f"{len(options)} stays ({tag}); e.g. {top['name']}{price_txt}."
