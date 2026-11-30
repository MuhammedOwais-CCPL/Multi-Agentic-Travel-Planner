"""Sprint 2.5: each tool-using agent produces normalized provider data offline."""

import app.agents.bootstrap  # noqa: F401 - registers all specialist agents
from app.agents.context import ExecutionContext
from app.agents.registry import create_agent
from app.agents.schemas import AgentStatus, PlanningRequest
from app.integrations.llm import LLMService
from app.integrations.llm.echo import EchoProvider


def _ctx() -> ExecutionContext:
    return ExecutionContext(execution_id="e", request_id="r", llm=LLMService(EchoProvider()))


_REQ = PlanningRequest(
    message="5 days in Rome, love food",
    origin="London",
    destination="Rome",
    start_date="2026-09-10",
    end_date="2026-09-15",
    budget=2500,
    currency="EUR",
    interests=["food"],
)


async def test_flight_agent_returns_offline_options() -> None:
    res = await create_agent("flight", _ctx().llm).run(_REQ, _ctx())
    assert res.status is AgentStatus.COMPLETED
    flights = res.data["flights"]
    assert flights["is_live"] is False and len(flights["options"]) >= 1


async def test_hotel_and_restaurant_agents_return_options() -> None:
    hotel = await create_agent("hotel", _ctx().llm).run(_REQ, _ctx())
    rest = await create_agent("restaurant", _ctx().llm).run(_REQ, _ctx())
    assert hotel.data["hotels"]["options"]
    assert rest.data["restaurants"]["options"]


async def test_budget_agent_converts_currency() -> None:
    res = await create_agent("budget", _ctx().llm).run(_REQ, _ctx())
    assert res.status is AgentStatus.COMPLETED
    assert res.data["converted"]["to_currency"] == "EUR"


async def test_weather_agent_returns_report() -> None:
    res = await create_agent("weather", _ctx().llm).run(_REQ, _ctx())
    assert res.status is AgentStatus.COMPLETED
    assert "weather" in res.data
