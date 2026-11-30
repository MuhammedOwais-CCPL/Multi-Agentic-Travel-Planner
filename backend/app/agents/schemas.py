"""Shared agent schemas.

Cross-cutting contracts used by every agent and the orchestration graph:
the inbound planning request, the normalized agent result, the per-agent plan,
and the execution-event stream the frontend renders. Domain-specific output
shapes (flights, hotels, …) live in each agent's own ``schemas.py``.
"""

import enum
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.utils.datetime import utcnow


class AgentStatus(str, enum.Enum):
    """Lifecycle status of a single agent run."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class PlanningRequest(BaseModel):
    """A traveler's planning request handed to the agent team.

    Only ``message`` is required; structured fields are optional hints the
    supervisor/agents use when present. No provider calls are made this sprint —
    agents produce deterministic, structured placeholders.
    """

    message: str
    origin: str | None = None
    destination: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    duration_days: int | None = None
    budget: float | None = None
    budget_tier: str | None = None  # qualitative budget (budget/mid-range/luxury)
    currency: str = "USD"
    travelers: int = 1
    interests: list[str] = Field(default_factory=list)
    # How many days of the itinerary the user wants detailed (progressive detail).
    detail_days: int | None = None
    # Skip clarifying questions and plan with sensible assumptions.
    allow_assumptions: bool = False
    # Personalization: relevant snippets recalled from the user's memory.
    memory_context: list[str] = Field(default_factory=list)
    # Preferences remembered from past trips (e.g. "loves croissants"), surfaced
    # so the team can confirm/apply them. Populated from the user's memory.
    known_preferences: list[str] = Field(default_factory=list)
    # When False, plan without applying remembered preferences ("fresh start").
    use_preferences: bool = True
    # Places/things the traveller asked to avoid (from a conversational edit),
    # e.g. ["Eiffel Tower", "croissant cafés"]. The plan must exclude these.
    avoid: list[str] = Field(default_factory=list)


class AgentPlan(BaseModel):
    """An agent's internal plan (output of ``plan()``)."""

    rationale: str
    steps: list[str] = Field(default_factory=list)


class AgentResult(BaseModel):
    """Normalized result of an agent run (output of ``run()``)."""

    agent: str
    status: AgentStatus
    summary: str = ""
    data: dict[str, Any] = Field(default_factory=dict)
    confidence: float | None = None
    errors: list[str] = Field(default_factory=list)
    duration_ms: float | None = None


class ExecutionEventType(str, enum.Enum):
    """Kinds of events emitted during a graph run (drives the UI timeline)."""

    RUN_STARTED = "run_started"
    INTAKE_PARSED = "intake_parsed"
    CLARIFICATION_NEEDED = "clarification_needed"
    MEMORY_RETRIEVED = "memory_retrieved"
    SUPERVISOR_ROUTED = "supervisor_routed"
    AGENT_STARTED = "agent_started"
    AGENT_COMPLETED = "agent_completed"
    AGENT_FAILED = "agent_failed"
    MEMORY_STORED = "memory_stored"
    RUN_COMPLETED = "run_completed"


class ExecutionEvent(BaseModel):
    """A single, real execution event (never fabricated reasoning)."""

    execution_id: str
    type: ExecutionEventType
    agent: str | None = None
    message: str
    timestamp: datetime = Field(default_factory=utcnow)
    duration_ms: float | None = None
    data: dict[str, Any] | None = None
