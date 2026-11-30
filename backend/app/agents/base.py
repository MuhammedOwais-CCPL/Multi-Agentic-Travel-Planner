"""BaseAgent — the common contract every specialist agent implements.

Interface-first design (from day one): instead of each agent calling an LLM
directly, every agent implements the same four-step lifecycle:

    plan()      -> decide what to do for this request
    execute()   -> do the work (via tools / the injected LLM provider)
    validate()  -> check its own output
    summarize() -> produce a concise, explainable result

``run()`` orchestrates the lifecycle uniformly: timing, event emission, and
error handling are handled once here, so every agent behaves consistently and
can be swapped, tested, or added without bespoke wiring.
"""

import logging
from abc import ABC, abstractmethod
from collections.abc import Callable
from time import perf_counter

from pydantic import BaseModel

from app.agents.context import ExecutionContext
from app.agents.schemas import (
    AgentPlan,
    AgentResult,
    AgentStatus,
    ExecutionEventType,
    PlanningRequest,
)
from app.integrations.llm import LLMService
from app.prompts import load_prompt

logger = logging.getLogger("app.agents")


class BaseAgent(ABC):
    """Abstract base every specialist agent extends.

    Subclasses set ``name``/``description`` and implement ``plan``, ``execute``,
    and ``summarize`` (``validate`` is optional — it defaults to "no issues").
    The LLM is injected as ``provider`` so the model is swappable and agents are
    testable without network calls.
    """

    name: str = "base"
    description: str = "Base agent"

    def __init__(self, llm: LLMService) -> None:
        # Agents reach the model only through the service (never a provider/SDK).
        self.llm = llm

    # --- Shared helpers ------------------------------------------------------
    def _task_prompt(self, request: PlanningRequest) -> str:
        """Build a compact task prompt from the structured request."""
        parts = [f"Traveler request: {request.message}"]
        if request.destination:
            parts.append(f"Destination: {request.destination}")
        if request.start_date or request.end_date:
            parts.append(f"Dates: {request.start_date or '?'} to {request.end_date or '?'}")
        if request.budget:
            parts.append(f"Budget: {request.budget}")
        if request.interests:
            parts.append(f"Interests: {', '.join(request.interests)}")
        parts.append(f"Travelers: {request.travelers}")
        if request.memory_context:
            remembered = "; ".join(request.memory_context)
            parts.append(f"Known about this traveler (use to personalize): {remembered}")
        return "\n".join(parts)

    async def _generate(
        self,
        request: PlanningRequest,
        *,
        schema: type[BaseModel],
        fallback: Callable[[], BaseModel],
    ) -> BaseModel:
        """Structured generation via the LLM service using this agent's prompt.

        Uses the versioned prompt from the registry (by agent name) as the system
        instruction. Falls back to ``fallback`` when no model is configured or the
        call fails (handled inside the service).
        """
        return await self.llm.complete_structured(
            prompt=self._task_prompt(request),
            schema=schema,
            system=load_prompt(self.name).system,
            fallback=fallback,
        )

    # --- Contract methods ----------------------------------------------------
    @abstractmethod
    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        """Decide the steps this agent will take for the request."""

    @abstractmethod
    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        """Perform the work and return structured data."""

    async def validate(self, data: dict[str, object], context: ExecutionContext) -> list[str]:
        """Return a list of validation issues (empty == valid). Override as needed."""
        return []

    @abstractmethod
    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        """Produce a concise, human-readable summary of the result."""

    # --- Orchestration (shared) ---------------------------------------------
    async def run(self, request: PlanningRequest, context: ExecutionContext) -> AgentResult:
        """Run the full lifecycle, emitting real events and handling errors."""
        context.emit(ExecutionEventType.AGENT_STARTED, f"{self.name} started", agent=self.name)
        start = perf_counter()
        try:
            plan = await self.plan(request, context)
            data = await self.execute(plan, request, context)
            issues = await self.validate(data, context)
            if issues:
                duration = (perf_counter() - start) * 1000
                context.emit(
                    ExecutionEventType.AGENT_FAILED,
                    f"{self.name} validation failed",
                    agent=self.name,
                    duration_ms=duration,
                )
                return AgentResult(
                    agent=self.name,
                    status=AgentStatus.FAILED,
                    summary=f"{self.name} could not validate its result.",
                    errors=issues,
                    duration_ms=duration,
                )

            summary = await self.summarize(data, context)
            duration = (perf_counter() - start) * 1000
            context.emit(
                ExecutionEventType.AGENT_COMPLETED,
                summary,
                agent=self.name,
                duration_ms=duration,
            )
            return AgentResult(
                agent=self.name,
                status=AgentStatus.COMPLETED,
                summary=summary,
                data=data,
                duration_ms=duration,
            )
        except Exception:  # noqa: BLE001 - one agent failing must not crash the run
            duration = (perf_counter() - start) * 1000
            # Log the full exception server-side (with stack), but never surface
            # the raw message to the client — it can carry provider/DB internals.
            logger.exception("agent failed: %s", self.name)
            message = f"The {self.name} step couldn't complete."
            context.emit(
                ExecutionEventType.AGENT_FAILED,
                message,
                agent=self.name,
                duration_ms=duration,
            )
            return AgentResult(
                agent=self.name,
                status=AgentStatus.FAILED,
                summary=f"{self.name} failed.",
                errors=[message],
                duration_ms=duration,
            )
