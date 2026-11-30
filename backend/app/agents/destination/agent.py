"""Destination agent — recommends/confirms where to go + live attractions.

Combines reasoning (the LLM picks/justifies a destination via the prompt
registry) with real data (top attractions via the places tool). The model is
reached only through the injected LLMService; external data only through tools.
"""

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.domain import DestinationSuggestion
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest
from app.agents.tools.schemas import PlaceSearchInput


@register
class DestinationAgent(BaseAgent):
    name = "destination"
    description = "Recommends destinations and surfaces top attractions."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(
            rationale="Match the request to a destination and find highlights.",
            steps=["interpret preferences", "select best fit", "fetch attractions"],
        )

    def _fallback(self, request: PlanningRequest) -> DestinationSuggestion:
        if request.destination:
            return DestinationSuggestion(
                name=request.destination,
                rationale="You named this destination; the team will plan around it.",
            )
        interest = request.interests[0] if request.interests else "culture"
        return DestinationSuggestion(
            name="To be selected",
            rationale=f"No destination set yet; will shortlist around '{interest}'.",
        )

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        suggestion = await self._generate(
            request, schema=DestinationSuggestion, fallback=lambda: self._fallback(request)
        )
        data: dict[str, object] = {"suggestion": suggestion.model_dump()}

        # Surface real attractions for the chosen destination (offline if no key).
        target = request.destination or getattr(suggestion, "name", "") or ""
        if target and target != "To be selected":
            attractions = await context.tools.place.run(
                PlaceSearchInput(destination=target, category="attraction", limit=6)
            )
            data["attractions"] = attractions.model_dump()
        return data

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        suggestion = data["suggestion"]
        attractions = data.get("attractions")
        extra = ""
        if attractions and attractions["options"]:  # type: ignore[index]
            extra = f" — {len(attractions['options'])} attractions found"  # type: ignore[index]
        return f"Destination: {suggestion['name']}{extra}."  # type: ignore[index]
