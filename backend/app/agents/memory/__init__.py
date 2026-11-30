"""Memory agent — preference extraction (via LLMService + registry).

Extracts preferences from the request for storage. Long-term vector recall is
handled outside the agent by ``MemoryService`` (retrieve-before / store-after in
``PlannerService``), which injects recalled context into ``request.memory_context``
before this run — so the agent stays focused on extraction.
"""

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.domain import MemoryNote
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest


@register
class MemoryAgent(BaseAgent):
    name = "memory"
    description = "Extracts preferences and prepares long-term retrieval (vector DB later)."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(rationale="Extract preferences.", steps=["scan request", "note prefs"])

    def _fallback(self, request: PlanningRequest) -> MemoryNote:
        return MemoryNote(
            preferences=list(request.interests),
            summary="Preferences captured for this session; vector recall pending.",
        )

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        model = await self._generate(
            request, schema=MemoryNote, fallback=lambda: self._fallback(request)
        )
        return {"note": model.model_dump()}

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        note = data["note"]
        return f"Captured {len(note['preferences'])} preference(s)."  # type: ignore[index]
