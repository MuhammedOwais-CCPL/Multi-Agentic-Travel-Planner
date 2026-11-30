"""Weather agent — live conditions + forecast + packing via the weather tool."""

from typing import Any, cast

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest
from app.agents.tools.schemas import WeatherInput


@register
class WeatherAgent(BaseAgent):
    name = "weather"
    description = "Provides current weather, forecast, and packing advice."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(
            rationale="Fetch weather for the destination.", steps=["query weather tool"]
        )

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        report = await context.tools.weather.run(
            WeatherInput(destination=request.destination or "", date=request.start_date)
        )
        return {"weather": report.model_dump()}

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        weather = cast(dict[str, Any], data["weather"])
        tag = "live" if weather["is_live"] else "estimated"
        temp = weather.get("temp_c")
        temp_txt = f", {temp:.0f}°C" if temp is not None else ""
        return f"Weather ({tag}): {weather['condition'] or 'forecast pending'}{temp_txt}."
