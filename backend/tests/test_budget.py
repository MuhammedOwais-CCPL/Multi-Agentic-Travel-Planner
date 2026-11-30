"""Budget agent — cost estimate + currency conversion (regression for the
stated-budget-mislabelled-as-USD-then-inflated bug)."""

import app.agents.bootstrap  # noqa: F401 - register all agents
from app.agents.context import ExecutionContext
from app.agents.registry import create_agent
from app.agents.schemas import PlanningRequest
from app.integrations.llm import LLMService
from app.integrations.llm.echo import EchoProvider


async def _run_budget(request: PlanningRequest) -> dict[str, object]:
    llm = LLMService(EchoProvider())
    agent = create_agent("budget", llm)
    # Offline currency provider (hermetic) via the default toolbox.
    ctx = ExecutionContext(execution_id="e", request_id="r", llm=llm)
    plan = await agent.plan(request, ctx)
    return await agent.execute(plan, request, ctx)


async def test_foreign_budget_is_not_treated_as_usd() -> None:
    # The exact shape of the reported bug: a large PKR budget must NOT be read as
    # USD and then converted (which inflated it ~278x).
    req = PlanningRequest(
        message="Plan a 3-day trip to Rome for 2, budget 220480 PKR",
        destination="Rome",
        budget=220480,
        currency="PKR",
        duration_days=3,
        travelers=2,
    )
    data = await _run_budget(req)

    estimate = data["estimate"]
    display = data["display"]

    # The estimate is a real USD *cost*, independent of the stated budget.
    assert estimate["currency"] == "USD"
    assert estimate["total"] < 220480  # a few thousand USD, never the PKR figure
    # Everything shown to the traveller is in their currency.
    assert display["currency"] == "PKR"
    # The displayed cost is the USD estimate scaled by the FX rate — NOT the
    # budget scaled by it. So it stays proportional to a real trip cost.
    converted = data["converted"]
    assert converted is not None
    assert display["total"] == round(estimate["total"] * converted["rate"], 2)
    # The traveller's budget is preserved verbatim for comparison.
    assert data["budget"] == 220480
    # over_budget is a coherent comparison in one currency.
    assert data["over_budget"] == (display["total"] > 220480)


async def test_usd_budget_needs_no_conversion() -> None:
    req = PlanningRequest(
        message="Plan a trip to Rome, budget 2000 USD",
        destination="Rome",
        budget=2000,
        currency="USD",
        duration_days=3,
        travelers=1,
    )
    data = await _run_budget(req)
    assert data["converted"] is None
    assert data["display"]["currency"] == "USD"
    assert data["display"]["total"] == data["estimate"]["total"]
    # Category breakdown sums to the total (internally consistent).
    assert round(sum(data["display"]["breakdown"].values()), 2) == data["display"]["total"]
