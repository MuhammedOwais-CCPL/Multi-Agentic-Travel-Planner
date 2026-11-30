"""Travel Memory endpoints (API v1).

Lets a user view and delete their stored memories. All operations are scoped to
the authenticated user (strict isolation). Vectors live in the vector store;
these endpoints read/delete the authoritative PostgreSQL metadata (and the paired
vector on delete).
"""

from datetime import datetime
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.dependencies import DBSessionDep
from app.core.dependencies.auth import ActiveUser
from app.exceptions import NotFoundError
from app.models.memory import MemoryRecord, MemoryType
from app.schemas.response import APIResponse
from app.services.memory import MemoryService

router = APIRouter(prefix="/memory", tags=["memory"])


class MemoryView(BaseModel):
    """Public view of a stored memory."""

    id: str
    memory_type: MemoryType
    content: str
    source: str
    created_at: datetime


def _view(record: MemoryRecord) -> MemoryView:
    return MemoryView(
        id=str(record.id),
        memory_type=record.memory_type,
        content=record.content,
        source=record.source,
        created_at=record.created_at,
    )


@router.get("", response_model=APIResponse[list[MemoryView]], summary="List my memories")
async def list_memories(
    user: ActiveUser, session: DBSessionDep, limit: int = 50
) -> APIResponse[list[MemoryView]]:
    service = MemoryService(session)
    records = await service.list_recent(user_id=str(user.id), limit=limit)
    return APIResponse(message="Your memories.", data=[_view(r) for r in records])


@router.get(
    "/preferences",
    response_model=APIResponse[list[MemoryView]],
    summary="My remembered preferences",
)
async def list_preferences(
    user: ActiveUser, session: DBSessionDep
) -> APIResponse[list[MemoryView]]:
    service = MemoryService(session)
    records = await service.list_recent(
        user_id=str(user.id), limit=50, memory_type=MemoryType.USER_PREFERENCE
    )
    return APIResponse(message="Your preferences.", data=[_view(r) for r in records])


@router.delete("", response_model=APIResponse[int], summary="Clear my memories")
async def clear_memories(
    user: ActiveUser,
    session: DBSessionDep,
    scope: Literal["all", "preferences", "memories"] = "all",
) -> APIResponse[int]:
    """Forget the user's memories in a scope (vectors + metadata).

    ``scope=preferences`` clears only remembered preferences; ``scope=memories``
    clears trip history but keeps preferences; ``scope=all`` clears everything.
    Preferences and memories are independent so one never wipes the other.
    """
    service = MemoryService(session)
    count = await service.clear(user_id=str(user.id), scope=scope)
    label = {"preferences": "preferences", "memories": "memories"}.get(scope, "memories")
    return APIResponse(message=f"Cleared {count} {label}.", data=count)


@router.delete("/{record_id}", response_model=APIResponse[None], summary="Delete a memory")
async def delete_memory(
    record_id: str, user: ActiveUser, session: DBSessionDep
) -> APIResponse[None]:
    service = MemoryService(session)
    deleted = await service.delete(user_id=str(user.id), record_id=record_id)
    if not deleted:
        raise NotFoundError("Memory not found.")
    return APIResponse(message="Memory deleted.", data=None)
