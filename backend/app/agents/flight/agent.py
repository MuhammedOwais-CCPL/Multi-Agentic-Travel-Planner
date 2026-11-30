"""Flight agent — live flight options via the flight tool (provider-backed).

The agent never calls a flight API directly: it builds a normalized tool input
and delegates to ``context.tools.flight`` (Agent → Tool → Provider → API). The
tool returns live results when Amadeus is configured and degrades to estimated
options otherwise, so this agent's logic is identical in both modes.
"""

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest
from app.agents.tools.schemas import FlightSearchInput


@register
class FlightAgent(BaseAgent):
    name = "flight"
    description = "Finds normalized flight options via the flight provider."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(rationale="Search flights for the route.", steps=["query flight tool"])

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        result = await context.tools.flight.run(
            FlightSearchInput(
                origin=request.origin,
                destination=request.destination or "",
                depart_date=request.start_date,
                return_date=request.end_date,
                adults=max(1, request.travelers),
            )
        )
        return {
            "flights": result.model_dump(),
            "recommendation": self._recommend(result.options),
        }

    @staticmethod
    def _recommend(options: list) -> dict[str, object] | None:
        """Pick the best-balance flight and explain, briefly, why (buddy-style)."""
        if not options:
            return None
        # Best balance = fewest stops, then lowest price.
        best = min(options, key=lambda o: (o.stops, o.price))
        cheapest = min(options, key=lambda o: o.price)
        stops_txt = (
            "nonstop" if best.stops == 0 else f"{best.stops} stop{'s' if best.stops > 1 else ''}"
        )
        reasons: list[str] = []
        if best.stops == 0:
            reasons.append(
                "it's a direct flight with no layovers — more time at your destination"
            )
        else:
            reasons.append(f"it keeps connections low ({stops_txt})")
        if best.price <= cheapest.price:
            reasons.append("and it's the best fare on the board")
        elif cheapest.stops > best.stops:
            reasons.append(
                f"there's a cheaper fare at {cheapest.currency} {cheapest.price:.0f}, but it "
                f"adds a stop — I'd pay a little more to keep this one direct"
            )
        extra = f" (picked from {len(options)} options)" if len(options) > 1 else ""
        reason = (
            f"My pick: {best.airline} — {stops_txt}, {best.duration}, "
            f"{best.currency} {best.price:.0f}{extra}. I went with it because "
            + " ".join(reasons)
            + "."
        )
        return {
            "airline": best.airline,
            "price": best.price,
            "currency": best.currency,
            "stops": best.stops,
            "duration": best.duration,
            "booking_url": getattr(best, "booking_url", None),
            "reason": reason,
        }

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        flights = data["flights"]
        options = flights["options"]  # type: ignore[index]
        if not options:
            return "No flight options found."
        cheapest = min(options, key=lambda o: o["price"])
        tag = "live" if flights["is_live"] else "estimated"  # type: ignore[index]
        return (
            f"{len(options)} flight options ({tag}); "
            f"from {cheapest['currency']} {cheapest['price']:.0f} via {cheapest['airline']}."
        )
