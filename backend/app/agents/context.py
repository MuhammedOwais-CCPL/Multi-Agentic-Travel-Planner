"""Execution context for an agent run.

Carries identifiers (execution + request), the shared **LLMService** (the single
tier agents use to reach a model), and an event sink. Agents emit real
:class:`ExecutionEvent`s through this context; the graph collects them for
observability and the frontend timeline.
"""

import logging
from collections.abc import Callable

from app.agents.schemas import ExecutionEvent, ExecutionEventType
from app.agents.tools import ToolBox, create_toolbox
from app.integrations.llm import LLMService

logger = logging.getLogger("app.agents")


class ExecutionContext:
    """Per-run context shared by the supervisor and all agents."""

    def __init__(
        self,
        *,
        execution_id: str,
        request_id: str | None,
        llm: LLMService,
        user_id: str | None = None,
        sink: Callable[[ExecutionEvent], None] | None = None,
        tools: ToolBox | None = None,
    ) -> None:
        self.execution_id = execution_id
        self.request_id = request_id
        self.llm = llm
        self.user_id = user_id
        # Provider-backed tools agents use to reach the outside world. Built from
        # env when not supplied (tests inject a ToolBox with fake providers).
        self.tools: ToolBox = tools or create_toolbox()
        self.events: list[ExecutionEvent] = []
        self._sink = sink

    def emit(
        self,
        event_type: ExecutionEventType,
        message: str,
        *,
        agent: str | None = None,
        duration_ms: float | None = None,
        data: dict | None = None,
    ) -> ExecutionEvent:
        """Record a real execution event (stored, logged, and forwarded)."""
        event = ExecutionEvent(
            execution_id=self.execution_id,
            type=event_type,
            agent=agent,
            message=message,
            duration_ms=duration_ms,
            data=data,
        )
        self.events.append(event)
        logger.info(
            "agent_event",
            extra={
                "execution_id": self.execution_id,
                "event_type": event_type.value,
                "agent": agent,
                "duration_ms": duration_ms,
            },
        )
        if self._sink is not None:
            self._sink(event)
        return event
