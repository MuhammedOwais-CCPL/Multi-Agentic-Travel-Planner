"""Destinations endpoint (API v1).

Serves the explorable Explore catalogue: the capital city of every country,
fetched dynamically from an open dataset (keyless, free) and cached. Supports
optional search + region/category filtering. Read-only; requires auth like the
rest of the app shell.
"""

from fastapi import APIRouter

from app.core.dependencies.auth import ActiveUser
from app.schemas.destination import DestinationView
from app.schemas.response import APIResponse
from app.services.destination import DestinationService

router = APIRouter(prefix="/destinations", tags=["destinations"])


@router.get("", response_model=APIResponse[list[DestinationView]], summary="Explore destinations")
async def list_destinations(
    _: ActiveUser,
    q: str | None = None,
    region: str | None = None,
    category: str | None = None,
    limit: int = 500,
) -> APIResponse[list[DestinationView]]:
    service = DestinationService()
    destinations = await service.list_destinations(
        query=q, region=region, category=category, limit=limit
    )
    return APIResponse(message="Explore destinations.", data=destinations)
