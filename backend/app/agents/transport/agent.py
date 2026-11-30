"""Transport agent — how to get around at the destination.

There is no free, no-card ground-transport API, so this agent reasons over the
destination with the LLM to recommend realistic ways to get around (metro,
walking, rideshare, passes) with practical tips. Output is clearly model-derived
guidance (not a live booking feed) and degrades to sensible defaults offline.
"""

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.domain import TransportGuidance
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest


@register
class TransportAgent(BaseAgent):
    name = "transport"
    description = "Recommends how to get around the destination."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(
            rationale="Advise on getting around the destination.",
            steps=["assess destination", "recommend transit modes", "add practical tips"],
        )

    def _fallback(self, request: PlanningRequest) -> TransportGuidance:
        place = request.destination or "your destination"
        return TransportGuidance(
            summary=f"Getting around {place}: mix walking with public transit for value.",
            modes=["Walking", "Public transit", "Rideshare / taxi"],
            tips=[
                "Buy a multi-day transit pass if you'll ride often.",
                "Keep a rideshare app installed for late nights.",
            ],
        )

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        guidance = await self._generate(
            request, schema=TransportGuidance, fallback=lambda: self._fallback(request)
        )
        return {"transport": guidance.model_dump()}

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        guidance = data["transport"]
        modes = guidance["modes"]  # type: ignore[index]
        if modes:
            return f"Getting around: {', '.join(modes[:3])}."
        return str(guidance["summary"])  # type: ignore[index]
