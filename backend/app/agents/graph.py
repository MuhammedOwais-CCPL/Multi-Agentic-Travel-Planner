"""LangGraph orchestration workflow.

Graph shape:

    START → supervisor → (fan-out to selected specialists, in parallel) → synthesize → END

- The **supervisor** node routes (chooses the agent team) and emits a routing event.
- A conditional edge fans out to the selected agents via the **Send** API, so they
  run in parallel; each writes its ``AgentResult`` into the shared ``results``
  channel (reducer = list concat).
- The **synthesize** node merges results into the final response.

The non-serializable :class:`ExecutionContext` (provider + event sink) is passed
through the run ``config`` so the compiled graph stays reusable across runs. One
agent failing yields a failed ``AgentResult`` (handled in ``BaseAgent.run``) and
never crashes the graph.
"""

import operator
from datetime import timedelta
from functools import lru_cache
from typing import Annotated, Any, TypedDict, cast

from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

# Importing the agents package registers all specialist agents.
import app.agents.bootstrap  # noqa: F401  (side-effect: registration)
from app.agents.constraints import validate_request
from app.agents.context import ExecutionContext
from app.agents.intake import (
    ClarifyingQuestion,
    extract_params,
    merge_into_request,
    needed_clarifications,
)
from app.agents.registry import create_agent
from app.agents.schemas import (
    AgentResult,
    AgentStatus,
    ExecutionEventType,
    PlanningRequest,
)
from app.agents.supervisor import Supervisor
from app.utils.datetime import utcnow


class PlannerState(TypedDict):
    request: PlanningRequest
    selected: list[str]
    routing: dict[str, Any]
    clarification: list[dict[str, Any]]
    results: Annotated[list[AgentResult], operator.add]
    final: dict[str, Any]


class AgentTask(TypedDict):
    """Per-agent payload dispatched by the supervisor fan-out (via Send)."""

    agent: str
    request: PlanningRequest


def _ctx(config: RunnableConfig) -> ExecutionContext:
    return cast(ExecutionContext, config["configurable"]["exec_context"])  # type: ignore[typeddict-item]


async def _intake_node(state: PlannerState, config: RunnableConfig) -> dict[str, Any]:
    """Parse the free-text message into structured fields before routing.

    This is what lets the supervisor select flight/hotel/weather and lets each
    specialist search the right destination — without it, those fields are empty.
    """
    ctx = _ctx(config)
    request = state["request"]
    params = await extract_params(request, ctx)
    updated = merge_into_request(request, params)

    bits: list[str] = []
    if updated.destination:
        bits.append(updated.destination)
    if params.duration_days:
        bits.append(f"{params.duration_days} days")
    if updated.budget:
        bits.append(f"{updated.currency} {updated.budget:.0f}")
    summary = "Understood: " + ", ".join(bits) if bits else "Parsed your request"
    ctx.emit(ExecutionEventType.INTAKE_PARSED, summary, agent="intake", data=params.model_dump())

    # Validate hard constraints (real currency, no travel to the past) and infer a
    # start date from the message when one wasn't given.
    today = utcnow().date()
    errors, asks, resolved = validate_request(
        updated, today, destination_is_real=params.destination_is_real
    )
    if resolved is not None and not updated.start_date:
        date_update: dict[str, Any] = {"start_date": resolved.isoformat()}
        if updated.duration_days:
            end = resolved + timedelta(days=max(0, updated.duration_days - 1))
            date_update["end_date"] = end.isoformat()
        updated = updated.model_copy(update=date_update)

    # Human-in-the-loop: hard errors always block; softer asks + missing-info
    # questions are skipped when the traveller opted into assumptions.
    clarifications: list[Any] = list(errors)
    if not updated.allow_assumptions:
        # Confirm remembered preferences from past trips before applying them.
        if updated.known_preferences:
            prefs = ", ".join(updated.known_preferences[:5])
            clarifications.append(
                ClarifyingQuestion(
                    field="preferences",
                    question=(
                        f"From your past trips I remember you like: {prefs}. "
                        "Want me to plan around these again (e.g. cafés with your "
                        "favourites for lunch)?"
                    ),
                    options=["Yes, use my preferences", "No, fresh start"],
                )
            )
        clarifications += asks + needed_clarifications(updated)
    # De-duplicate by field, keeping the first (errors win over softer asks).
    seen: set[str] = set()
    questions = [q for q in clarifications if not (q.field in seen or seen.add(q.field))]
    return {"request": updated, "clarification": [q.model_dump() for q in questions]}


def _after_intake(state: PlannerState) -> str:
    """Route to clarification when required info is missing, else to routing."""
    return "clarify" if state.get("clarification") else "supervisor"


async def _clarify_node(state: PlannerState, config: RunnableConfig) -> dict[str, Any]:
    """Short-circuit the run to ask the traveler for missing critical details."""
    ctx = _ctx(config)
    questions = state["clarification"]
    fields = ", ".join(q["field"] for q in questions)
    ctx.emit(
        ExecutionEventType.CLARIFICATION_NEEDED,
        f"Need a few details before planning: {fields}",
        agent="concierge",
        data={"questions": questions},
    )
    final = {
        "status": "needs_clarification",
        "headline": "A few quick questions",
        "message": (
            "To plan the right trip I need a little more detail — answer below and "
            "I'll get the whole team working."
        ),
        "questions": questions,
        "completed": [],
        "failed": [],
        "agents": {},
    }
    return {"final": final}


async def _supervisor_node(state: PlannerState, config: RunnableConfig) -> dict[str, Any]:
    ctx = _ctx(config)
    decision = Supervisor().route(state["request"])
    ctx.emit(
        ExecutionEventType.SUPERVISOR_ROUTED,
        decision.rationale,
        agent="supervisor",
        data={"agents": decision.agents},
    )
    return {
        "selected": decision.agents,
        "routing": {"rationale": decision.rationale, "details": decision.details},
    }


def _fan_out(state: PlannerState) -> list[Send]:
    """Dispatch each selected agent to a parallel worker invocation."""
    return [
        Send("run_agent", {"agent": name, "request": state["request"]})
        for name in state["selected"]
    ]


async def _run_agent_node(state: AgentTask, config: RunnableConfig) -> dict[str, Any]:
    ctx = _ctx(config)
    agent = create_agent(state["agent"], ctx.llm)
    result = await agent.run(state["request"], ctx)
    return {"results": [result]}


def _clamp(value: float) -> int:
    """Clamp a number into an integer 0–100."""
    return max(0, min(100, int(round(value))))


def trip_health(
    request: PlanningRequest, by_agent: dict[str, Any], failed: list[str]
) -> dict[str, Any]:
    """Compute an explainable Trip Health Score from the agents' real outputs.

    Deterministic and evidence-based (never fabricated): scores budget fit,
    interest coverage, data liveness, variety, and weather readiness, and emits
    plain-language ``notes`` explaining how trade-offs were weighed — the
    reconciliation the planner performs across specialist outputs.
    """

    def data(agent: str) -> dict[str, Any]:
        return by_agent.get(agent, {}).get("data") or {}

    flights = data("flight").get("flights") or {}
    hotels = data("hotel").get("hotels") or {}
    restaurants = data("restaurant").get("restaurants") or {}
    attractions = data("destination").get("attractions") or {}
    weather = data("weather").get("weather") or {}
    # Prefer the cost already expressed in the traveler's currency (`display`) so
    # it is compared like-for-like with their stated budget; fall back to the raw
    # USD estimate for older/absent payloads.
    budget = data("budget").get("display") or data("budget").get("estimate") or {}

    notes: list[str] = []

    # Budget fit (weighed against the traveler's stated budget when present).
    if request.budget and budget.get("total"):
        total = float(budget["total"])
        cap = float(request.budget)
        cur = budget.get("currency", request.currency)
        if total <= cap:
            budget_score = 100
            notes.append(f"Estimated {cur} {total:.0f} fits within your {cur} {cap:.0f} budget.")
        else:
            over = (total - cap) / cap
            budget_score = _clamp(100 - over * 120)
            notes.append(
                f"Estimated {cur} {total:.0f} is {over * 100:.0f}% over your {cur} {cap:.0f} "
                "budget — trimming stays or dining would close the gap."
            )
    else:
        budget_score = 70 if budget.get("total") else 50

    # Interest coverage.
    has_places = bool(restaurants.get("options") or attractions.get("options"))
    interest_score = (90 if request.interests else 80) if has_places else 50

    # Data liveness across the five provider-backed sections.
    sections = (flights, hotels, restaurants, attractions, weather)
    live = sum(1 for s in sections if s.get("is_live"))
    liveness_score = _clamp(live / len(sections) * 100)
    notes.append(
        f"{live} of {len(sections)} sections use live data; the rest are clearly-labelled "
        "best-estimates."
    )

    # Variety (how many result categories returned options).
    present = sum(1 for s in (flights, hotels, restaurants, attractions) if s.get("options"))
    variety_score = _clamp(present / 4 * 100)

    # Weather readiness.
    if weather.get("advice") or weather.get("packing"):
        weather_score = 100
        if weather.get("advice"):
            notes.append(f"Weather considered: {weather['advice']}")
    else:
        weather_score = 50

    if failed:
        notes.append(
            f"{len(failed)} specialist(s) couldn't complete; the score reflects available data."
        )

    dimensions = {
        "budget": budget_score,
        "interests": interest_score,
        "liveness": liveness_score,
        "variety": variety_score,
        "weather": weather_score,
    }
    score = _clamp(
        0.30 * budget_score
        + 0.25 * interest_score
        + 0.15 * liveness_score
        + 0.15 * variety_score
        + 0.15 * weather_score
    )
    return {"score": score, "dimensions": dimensions, "notes": notes}


async def _synthesize_node(state: PlannerState, config: RunnableConfig) -> dict[str, Any]:
    ctx = _ctx(config)
    results: list[AgentResult] = state["results"]
    by_agent = {r.agent: r.model_dump(mode="json") for r in results}
    completed = [r.agent for r in results if r.status == AgentStatus.COMPLETED]
    failed = [r.agent for r in results if r.status == AgentStatus.FAILED]

    concierge = by_agent.get("concierge", {}).get("data", {}).get("reply", {})
    final = {
        "status": "complete",
        "headline": concierge.get("headline", "Your trip plan"),
        "message": concierge.get("message", ""),
        "completed": completed,
        "failed": failed,
        "agents": by_agent,
        # Explainable reconciliation + Trip Health Score over the real outputs.
        "health": trip_health(state["request"], by_agent, failed),
    }

    # Weather-aware planning: fold the weather advice into the final message so the
    # plan reflects conditions, not just reports them separately.
    weather = (by_agent.get("weather", {}).get("data", {}) or {}).get("weather") or {}
    advice = str(weather.get("advice") or "").strip()
    if advice and advice.lower() not in final["message"].lower():
        final["message"] = f"{final['message'].rstrip()} Weather note: {advice}".strip()

    ctx.emit(
        ExecutionEventType.RUN_COMPLETED,
        f"Completed {len(completed)} agent(s)" + (f", {len(failed)} failed" if failed else ""),
        data={"completed": completed, "failed": failed},
    )
    return {"final": final}


@lru_cache(maxsize=1)
def build_graph() -> Any:
    """Build and compile the planner graph once (reused across runs)."""
    builder: StateGraph = StateGraph(PlannerState)
    builder.add_node("intake", _intake_node)
    builder.add_node("clarify", _clarify_node)
    builder.add_node("supervisor", _supervisor_node)
    builder.add_node("run_agent", _run_agent_node)
    builder.add_node("synthesize", _synthesize_node)

    builder.add_edge(START, "intake")
    # Either ask for missing details (clarify → END) or proceed to routing.
    builder.add_conditional_edges("intake", _after_intake, ["clarify", "supervisor"])
    builder.add_edge("clarify", END)
    builder.add_conditional_edges("supervisor", _fan_out, ["run_agent"])
    builder.add_edge("run_agent", "synthesize")
    builder.add_edge("synthesize", END)
    return builder.compile()


async def run_planner(
    request: PlanningRequest,
    context: ExecutionContext,
) -> dict[str, Any]:
    """Execute the planner graph for a request, returning the final response.

    Emits a RUN_STARTED event, runs the graph (which emits routing/agent/run
    events through the context), and returns the synthesized ``final`` payload.
    """
    context.emit(ExecutionEventType.RUN_STARTED, "Planning run started")
    graph = build_graph()
    initial: PlannerState = {
        "request": request,
        "selected": [],
        "routing": {},
        "clarification": [],
        "results": [],
        "final": {},
    }
    final_state = await graph.ainvoke(initial, config={"configurable": {"exec_context": context}})
    return cast(dict[str, Any], final_state["final"])
