"""AI planner endpoints (API v1).

Runs the multi-agent LangGraph workflow and returns the synthesized result plus
the real execution-event stream (for the frontend timeline). Authenticated; no
provider/LLM is wired this sprint, so results are structured placeholders.
"""

import json
from collections.abc import AsyncIterator
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app.agents.registry import available
from app.agents.schemas import PlanningRequest
from app.agents.tools import available_tools
from app.core.dependencies import DBSessionDep
from app.core.dependencies.auth import ActiveUser
from app.core.rate_limit import limiter
from app.schemas.response import APIResponse
from app.services.memory import MemoryService
from app.services.metrics import record_run_metrics
from app.services.planner import PlannerService

router = APIRouter(prefix="/planner", tags=["planner"])


@router.get("/agents", response_model=APIResponse[dict[str, Any]], summary="List agents")
async def list_agents(_: ActiveUser) -> APIResponse[dict[str, Any]]:
    """Return the registered specialist agents and available tools."""
    return APIResponse(
        message="Available agents and tools.",
        data={"agents": available(), "tools": available_tools()},
    )


@router.post("/stream", summary="Run the planner (streamed via SSE)")
@limiter.limit("20/minute")
async def stream(
    request: Request,
    payload: PlanningRequest,
    user: ActiveUser,
    session: DBSessionDep,
) -> StreamingResponse:
    """Stream live execution events (SSE) as the multi-agent graph runs.

    SSE chosen over WebSockets: the flow is one-way server→client, works over
    plain HTTP/proxies, and needs no bidirectional channel. Each message is
    ``event: <type>`` + ``data: <json>``.
    """
    service = PlannerService()
    memory = MemoryService(session)
    user_id = str(user.id)

    async def event_stream() -> AsyncIterator[str]:
        final_chunk: dict[str, Any] | None = None
        async for chunk in service.stream(payload, user_id=user_id, memory=memory):
            if chunk.get("type") == "final":
                final_chunk = chunk
            yield f"event: {chunk['type']}\ndata: {json.dumps(chunk)}\n\n"
        if final_chunk is not None:
            await record_run_metrics(session, envelope=final_chunk, user_id=user_id)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # disable nginx proxy buffering
            # Prevent GZip from buffering/compressing the live event stream.
            "Content-Encoding": "identity",
        },
    )


@router.post("/run", response_model=APIResponse[dict[str, Any]], summary="Run the planner")
@limiter.limit("20/minute")
async def run(
    request: Request,
    payload: PlanningRequest,
    user: ActiveUser,
    session: DBSessionDep,
) -> APIResponse[dict[str, Any]]:
    """Execute the multi-agent planner (with memory) and return result + events."""
    service = PlannerService()
    memory = MemoryService(session)
    outcome = await service.plan(payload, user_id=str(user.id), memory=memory)
    await record_run_metrics(session, envelope=outcome, user_id=str(user.id))
    return APIResponse(message="Planning complete.", data=outcome)
