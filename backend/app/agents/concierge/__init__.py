"""Concierge agent — warm framing for the traveler (via LLMService + registry)."""

from typing import Any, cast

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.domain import ConciergeReply
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest


@register
class ConciergeAgent(BaseAgent):
    name = "concierge"
    description = "Frames the plan for the traveler in a warm, clear voice."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(rationale="Frame the response.", steps=["greet", "set expectations"])

    def _fallback(self, request: PlanningRequest) -> ConciergeReply:
        where = request.destination or "your next trip"
        return ConciergeReply(
            headline=f"Let's plan {where}",
            message=(
                "Your travel team is assembling a plan tailored to your preferences. "
                "Explore the details and refine anything you like."
            ),
        )

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        model = await self._generate(
            request, schema=ConciergeReply, fallback=lambda: self._fallback(request)
        )
        return {"reply": model.model_dump()}

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        reply = cast(dict[str, Any], data["reply"])
        return str(reply["headline"])
