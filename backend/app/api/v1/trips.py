"""Trip endpoints (API v1).

Persist and manage a user's saved trips. A trip is typically created from a
completed planner run (the frontend posts the destination, dates, budget, and a
summary), then listed on the Trips page. All operations are strictly scoped to
the authenticated user.
"""

from fastapi import APIRouter

from app.core.dependencies import DBSessionDep
from app.core.dependencies.auth import ActiveUser
from app.exceptions import NotFoundError
from app.schemas.response import APIResponse
from app.schemas.trip import TripCreate, TripReviseRequest, TripReviseResult, TripView
from app.services.trip import TripService
from app.services.trip_reviser import TripReviser

router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", response_model=APIResponse[TripView], summary="Save a trip")
async def create_trip(
    payload: TripCreate, user: ActiveUser, session: DBSessionDep
) -> APIResponse[TripView]:
    service = TripService(session)
    # Idempotent: a plan is also persisted server-side when it completes, so an
    # upsert (by destination + departure) avoids duplicating that trip here.
    trip = await service.upsert_for_user(user_id=str(user.id), payload=payload)
    return APIResponse(message="Trip saved.", data=trip)


@router.get("", response_model=APIResponse[list[TripView]], summary="List my trips")
async def list_trips(
    user: ActiveUser, session: DBSessionDep, limit: int = 100
) -> APIResponse[list[TripView]]:
    service = TripService(session)
    trips = await service.list_for_user(user_id=str(user.id), limit=limit)
    return APIResponse(message="Your trips.", data=trips)


@router.get("/{trip_id}", response_model=APIResponse[TripView], summary="Get a trip")
async def get_trip(trip_id: str, user: ActiveUser, session: DBSessionDep) -> APIResponse[TripView]:
    service = TripService(session)
    try:
        trip = await service.get_for_user(user_id=str(user.id), trip_id=trip_id)
    except ValueError:
        trip = None
    if trip is None:
        raise NotFoundError("Trip not found.")
    return APIResponse(message="Trip.", data=trip)


@router.post(
    "/{trip_id}/revise",
    response_model=APIResponse[TripReviseResult],
    summary="Edit an itinerary by chat",
)
async def revise_trip(
    trip_id: str, payload: TripReviseRequest, user: ActiveUser, session: DBSessionDep
) -> APIResponse[TripReviseResult]:
    """Apply a conversational edit to a saved trip's itinerary (and remember it)."""
    reviser = TripReviser(session)
    result = await reviser.revise(
        user_id=str(user.id), trip_id=trip_id, message=payload.message
    )
    if result is None:
        raise NotFoundError("Trip not found.")
    return APIResponse(message="Itinerary updated.", data=TripReviseResult(**result))


@router.delete("/{trip_id}", response_model=APIResponse[None], summary="Delete a trip")
async def delete_trip(trip_id: str, user: ActiveUser, session: DBSessionDep) -> APIResponse[None]:
    service = TripService(session)
    try:
        deleted = await service.delete_for_user(user_id=str(user.id), trip_id=trip_id)
    except ValueError:
        deleted = False
    if not deleted:
        raise NotFoundError("Trip not found.")
    return APIResponse(message="Trip deleted.", data=None)
