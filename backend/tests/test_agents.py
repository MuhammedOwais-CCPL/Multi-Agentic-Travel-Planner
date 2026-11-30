"""Tests for the multi-agent foundation: contract, supervisor, and graph.

All tests use an Echo-backed LLMService — no network/model calls. With Echo,
structured generation uses each agent's deterministic fallback.
"""

from datetime import timedelta

import app.agents.bootstrap  # noqa: F401 - register all agents
from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.graph import run_planner
from app.agents.registry import available, create_agent
from app.agents.schemas import (
    AgentPlan,
    AgentStatus,
    ExecutionEventType,
    PlanningRequest,
)
from app.agents.supervisor import Supervisor
from app.integrations.llm import LLMService
from app.integrations.llm.echo import EchoProvider
from app.utils.datetime import utcnow


def _llm() -> LLMService:
    return LLMService(EchoProvider())


def _ctx() -> ExecutionContext:
    return ExecutionContext(execution_id="test-exec", request_id="test-req", llm=_llm())


def test_all_specialist_agents_registered() -> None:
    expected = {
        "planner",
        "destination",
        "budget",
        "flight",
        "hotel",
        "restaurant",
        "weather",
        "memory",
        "concierge",
    }
    assert expected <= set(available())


def test_echo_service_not_enabled() -> None:
    assert _llm().enabled is False


def test_supervisor_routes_core_team_and_conditionals() -> None:
    decision = Supervisor().route(
        PlanningRequest(message="Plan a food trip", destination="Kyoto", interests=["food"])
    )
    for core in ("planner", "destination", "budget", "memory", "concierge"):
        assert core in decision.agents
    assert "flight" in decision.agents
    assert "hotel" in decision.agents
    assert "restaurant" in decision.agents
    assert "weather" in decision.agents
    assert decision.details


async def test_agent_contract_run_completes() -> None:
    agent = create_agent("destination", _llm())
    result = await agent.run(PlanningRequest(message="Kyoto", destination="Kyoto"), _ctx())
    assert result.status is AgentStatus.COMPLETED
    assert result.summary
    assert result.duration_ms is not None


async def test_failing_agent_is_isolated() -> None:
    class BoomAgent(BaseAgent):
        name = "boom"

        async def plan(self, request, context) -> AgentPlan:
            return AgentPlan(rationale="x")

        async def execute(self, plan, request, context) -> dict:
            raise RuntimeError("kaboom")

        async def summarize(self, data, context) -> str:
            return "never"

    result = await BoomAgent(_llm()).run(PlanningRequest(message="hi"), _ctx())
    assert result.status is AgentStatus.FAILED
    assert result.errors


async def test_graph_runs_end_to_end_with_events() -> None:
    ctx = _ctx()
    # A future start date + explicit currency so validation passes cleanly.
    # allow_assumptions=True so the (always-on) budget-currency confirmation is
    # skipped and we exercise the full plan+events path here.
    future = (utcnow().date() + timedelta(days=60)).isoformat()
    final = await run_planner(
        PlanningRequest(
            message="5 days in Kyoto with a budget of $1500, love food",
            destination="Kyoto",
            origin="Osaka",
            budget=1500,
            currency="USD",
            duration_days=5,
            start_date=future,
            interests=["food"],
            allow_assumptions=True,
        ),
        ctx,
    )

    assert final["headline"]
    assert "destination" in final["completed"]
    assert "concierge" in final["completed"]

    types = [e.type for e in ctx.events]
    assert ExecutionEventType.RUN_STARTED in types
    assert ExecutionEventType.SUPERVISOR_ROUTED in types
    assert ExecutionEventType.AGENT_COMPLETED in types
    assert ExecutionEventType.RUN_COMPLETED in types


async def test_vague_request_asks_for_clarification() -> None:
    """A request missing critical info should ask, not silently invent a trip."""
    ctx = _ctx()
    final = await run_planner(PlanningRequest(message="I want to travel somewhere"), ctx)

    assert final["status"] == "needs_clarification"
    assert final["questions"]
    assert final["completed"] == []
    assert ExecutionEventType.CLARIFICATION_NEEDED in [e.type for e in ctx.events]


async def test_allow_assumptions_bypasses_clarification() -> None:
    """With allow_assumptions the team plans despite missing details."""
    ctx = _ctx()
    final = await run_planner(
        PlanningRequest(
            message="Surprise me in Lisbon", destination="Lisbon", allow_assumptions=True
        ),
        ctx,
    )

    assert final["status"] == "complete"
    assert "concierge" in final["completed"]
