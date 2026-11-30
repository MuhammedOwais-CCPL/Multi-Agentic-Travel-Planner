"""Planner service.

Orchestration entry point used by the API: builds the per-run
:class:`ExecutionContext`, optionally **retrieves memory before** the run (for
personalization) and **stores memory after** it, runs the LangGraph planner, and
returns the final response + real execution-event stream + token usage. Business
logic stays in the agents/graph/memory services.
"""

import asyncio
import contextlib
import logging
import uuid
from collections.abc import AsyncIterator
from typing import Any

from app.agents.context import ExecutionContext
from app.agents.graph import run_planner
from app.agents.schemas import ExecutionEvent, ExecutionEventType, PlanningRequest
from app.core.config import get_settings
from app.integrations.llm import LLMService, create_llm_service
from app.integrations.llm.pricing import estimate_cost_usd
from app.logging.context import request_id_ctx
from app.services.base import BaseService
from app.services.memory import MemoryService, MemoryType
from app.services.memory.summarizer import ConversationSummarizer
from app.services.trip import TripService
from app.services.trip_from_plan import build_trip_create_from_plan

logger = logging.getLogger("app.planner")


class PlannerService(BaseService):
    """Runs a planning request through the multi-agent graph (+ memory)."""

    def __init__(self, llm: LLMService | None = None) -> None:
        settings = get_settings()
        self.llm = llm or create_llm_service(
            timeout=settings.llm_timeout_seconds, max_retries=settings.llm_max_retries
        )
        self._top_k = settings.memory_top_k

    # --- memory hooks --------------------------------------------------------
    async def _retrieve(
        self,
        request: PlanningRequest,
        *,
        user_id: str | None,
        memory: MemoryService | None,
        context: ExecutionContext,
    ) -> None:
        if not (memory and user_id):
            return
        # "Fresh start": the traveller asked us not to apply what we remember.
        if not request.use_preferences:
            request.memory_context = []
            request.known_preferences = []
            return
        try:
            hits = await memory.recall(user_id=user_id, query=request.message, top_k=self._top_k)
            snippets = [h.item.content for h in hits if h.item.content]
            if snippets:
                request.memory_context = snippets
                context.emit(
                    ExecutionEventType.MEMORY_RETRIEVED,
                    f"Recalled {len(snippets)} relevant memories",
                    agent="memory",
                )
            # Remembered preferences (surfaced so the team can confirm them, e.g.
            # "you mentioned croissants — cafés with croissants for lunch?").
            prefs = await memory.list_recent(
                user_id=user_id, limit=8, memory_type=MemoryType.USER_PREFERENCE
            )
            request.known_preferences = [p.content for p in prefs if p.content]
        except Exception as exc:  # noqa: BLE001 - memory must never break a run
            logger.warning("memory retrieve failed: %s", exc)

    async def _store(
        self,
        request: PlanningRequest,
        final: dict[str, Any],
        *,
        user_id: str | None,
        memory: MemoryService | None,
        context: ExecutionContext,
    ) -> None:
        if not (memory and user_id):
            return
        # A clarification round produced no trip yet — nothing to remember.
        if final.get("status") == "needs_clarification":
            return
        try:
            headline = str(final.get("headline", "")).strip()
            message = str(final.get("message", "")).strip()
            if headline or message:
                content = f"{headline}. {message}".strip(". ")
                # Condense long plans into a short, embeddable note for memory.
                if len(content) > 280:
                    content = await ConversationSummarizer(self.llm).summarize(content)
                await memory.remember(
                    user_id=user_id,
                    memory_type=MemoryType.TRIP,
                    content=content,
                    source="planner",
                )
            agents = final.get("agents", {})
            note = (agents.get("memory", {}).get("data", {}) or {}).get("note", {})
            for pref in (note.get("preferences") or [])[:5]:
                await memory.remember(
                    user_id=user_id,
                    memory_type=MemoryType.USER_PREFERENCE,
                    content=str(pref),
                    source="memory",
                )
            context.emit(
                ExecutionEventType.MEMORY_STORED,
                "Saved trip + preferences to your travel memory",
                agent="memory",
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning("memory store failed: %s", exc)

        # Persist the trip itself (My Trips / Itineraries) in the SAME server-side
        # step that writes memory, so the two are always consistent — no reliance
        # on a separate, silently-failing frontend save. Idempotent (upsert).
        await self._persist_trip(request, final, user_id=user_id, memory=memory)

    async def _persist_trip(
        self,
        request: PlanningRequest,
        final: dict[str, Any],
        *,
        user_id: str | None,
        memory: MemoryService | None,
    ) -> None:
        if not (memory and user_id):
            return
        try:
            payload = build_trip_create_from_plan(request, final)
            if payload is None:
                return
            await TripService(memory.session).upsert_for_user(user_id=user_id, payload=payload)
        except Exception as exc:  # noqa: BLE001 — persistence must never break a run
            logger.warning("trip persist failed: %s", exc)

    # --- envelope ------------------------------------------------------------
    def _envelope(
        self, execution_id: str, final: dict[str, object], events: list[ExecutionEvent]
    ) -> dict[str, object]:
        usage = self.llm.usage
        return {
            "execution_id": execution_id,
            "model": self.llm.model,
            "llm_enabled": self.llm.enabled,
            "result": final,
            "events": [e.model_dump(mode="json") for e in events],
            "usage": {
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens,
                "estimated_cost_usd": estimate_cost_usd(
                    self.llm.model, usage.prompt_tokens, usage.completion_tokens
                ),
            },
        }

    # --- run (blocking) ------------------------------------------------------
    async def plan(
        self,
        request: PlanningRequest,
        *,
        user_id: str | None = None,
        memory: MemoryService | None = None,
    ) -> dict[str, object]:
        execution_id = uuid.uuid4().hex
        context = ExecutionContext(
            execution_id=execution_id,
            request_id=request_id_ctx.get(),
            llm=self.llm,
            user_id=user_id,
        )
        await self._retrieve(request, user_id=user_id, memory=memory, context=context)
        final = await run_planner(request, context)
        await self._store(request, final, user_id=user_id, memory=memory, context=context)
        return self._envelope(execution_id, final, context.events)

    # --- run (streamed) ------------------------------------------------------
    async def stream(
        self,
        request: PlanningRequest,
        *,
        user_id: str | None = None,
        memory: MemoryService | None = None,
    ) -> AsyncIterator[dict[str, Any]]:
        execution_id = uuid.uuid4().hex
        queue: asyncio.Queue[ExecutionEvent] = asyncio.Queue()
        context = ExecutionContext(
            execution_id=execution_id,
            request_id=request_id_ctx.get(),
            llm=self.llm,
            user_id=user_id,
            sink=queue.put_nowait,
        )

        await self._retrieve(request, user_id=user_id, memory=memory, context=context)
        task: asyncio.Task[dict[str, object]] = asyncio.create_task(run_planner(request, context))

        async def emit_queued() -> AsyncIterator[dict[str, Any]]:
            while not queue.empty():
                yield {"type": "event", "event": queue.get_nowait().model_dump(mode="json")}

        # Stream events as they happen.
        while not (task.done() and queue.empty()):
            try:
                event = await asyncio.wait_for(queue.get(), timeout=0.2)
                yield {"type": "event", "event": event.model_dump(mode="json")}
            except TimeoutError:
                continue

        try:
            final = await task
            await self._store(request, final, user_id=user_id, memory=memory, context=context)
            async for queued in emit_queued():
                yield queued
            yield {"type": "final", **self._envelope(execution_id, final, [])}
        except Exception:  # noqa: BLE001
            # Log full detail server-side; return a safe, generic message so no
            # provider/DB/internal text reaches the client over the SSE stream.
            logger.exception("planning stream failed")
            yield {
                "type": "error",
                "message": "Planning encountered an error. Please try again.",
            }
        finally:
            if not task.done():
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task
