"""Restaurant agent — live dining options via the place tool (category=restaurant)."""

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest
from app.agents.tools.schemas import PlaceSearchInput


@register
class RestaurantAgent(BaseAgent):
    name = "restaurant"
    description = "Finds normalized dining recommendations via the places provider."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(rationale="Search dining options.", steps=["query place tool"])

    def _cuisine(self, request: PlanningRequest) -> str | None:
        for interest in request.interests:
            if "food" in interest.lower() or "cuisine" in interest.lower():
                return interest
        return None

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        result = await context.tools.place.run(
            PlaceSearchInput(
                destination=request.destination or "",
                category="restaurant",
                cuisine=self._cuisine(request),
            )
        )
        return {"restaurants": result.model_dump()}

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        restaurants = data["restaurants"]
        options = restaurants["options"]  # type: ignore[index]
        if not options:
            return "No dining recommendations found."
        tag = "live" if restaurants["is_live"] else "estimated"  # type: ignore[index]
        return f"{len(options)} dining picks ({tag}); top: {options[0]['name']}."
