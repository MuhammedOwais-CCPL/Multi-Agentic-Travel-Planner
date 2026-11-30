"""Trip service — persistence for saved trips (+ their budget).

Turns a planner result (or a manual create payload) into durable, user-owned
``Trip`` (+ optional ``Budget``) rows, and reads/deletes them. All access is
scoped to the owning user; money is stored as ``Decimal`` to avoid float drift.
"""

import uuid
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.budget import Budget
from app.models.trip import Trip
from app.repositories.trip import TripRepository
from app.schemas.trip import TripCreate, TripView


def _to_view(trip: Trip) -> TripView:
    return TripView(
        id=str(trip.id),
        destination=trip.destination,
        origin=trip.origin,
        departure_date=trip.departure_date,
        return_date=trip.return_date,
        total_budget=float(trip.total_budget) if trip.total_budget is not None else None,
        estimated_cost=(
            float(trip.budget.estimated_cost)
            if trip.budget and trip.budget.estimated_cost is not None
            else None
        ),
        currency=trip.budget.currency if trip.budget else "USD",
        planning_status=trip.planning_status,
        summary=trip.notes,
        itinerary=trip.itinerary or [],
        detailed_itinerary=trip.detailed_itinerary or [],
        budget_breakdown=trip.budget_breakdown or {},
        recommendations=trip.recommendations or {},
        revisions=trip.revisions or [],
        created_at=trip.created_at,
    )


class TripService:
    """Create, list, read, and delete a user's saved trips."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = TripRepository(session)

    async def create_for_user(self, *, user_id: str, payload: TripCreate) -> TripView:
        uid = uuid.UUID(user_id)
        trip = Trip(
            user_id=uid,
            destination=payload.destination,
            origin=payload.origin,
            departure_date=payload.departure_date,
            return_date=payload.return_date,
            total_budget=(
                Decimal(str(payload.total_budget)) if payload.total_budget is not None else None
            ),
            planning_status=payload.planning_status,
            notes=payload.summary,
            itinerary=payload.itinerary or None,
            detailed_itinerary=payload.detailed_itinerary or None,
            budget_breakdown=payload.budget_breakdown or None,
            recommendations=payload.recommendations or None,
        )
        # Attach a budget row when any financials are provided.
        if payload.estimated_cost is not None or payload.total_budget is not None:
            trip.budget = Budget(
                estimated_cost=(
                    Decimal(str(payload.estimated_cost))
                    if payload.estimated_cost is not None
                    else None
                ),
                currency=payload.currency,
            )
        await self.repo.add(trip)
        await self.session.commit()
        await self.session.refresh(trip)
        # Re-read with the budget relationship eagerly loaded for the view.
        saved = await self.repo.get_for_user(uid, trip.id)
        return _to_view(saved or trip)

    async def upsert_for_user(self, *, user_id: str, payload: TripCreate) -> TripView:
        """Create the trip, or update the existing one for the same destination +
        departure date. Keeps auto-saved plans idempotent so re-running or
        expanding a plan refreshes one trip card instead of piling up duplicates.
        """
        uid = uuid.UUID(user_id)
        existing = await self.repo.find_match(uid, payload.destination, payload.departure_date)
        if existing is None:
            return await self.create_for_user(user_id=user_id, payload=payload)

        existing.origin = payload.origin
        existing.return_date = payload.return_date
        existing.total_budget = (
            Decimal(str(payload.total_budget)) if payload.total_budget is not None else None
        )
        existing.planning_status = payload.planning_status
        existing.notes = payload.summary
        existing.itinerary = payload.itinerary or None
        existing.detailed_itinerary = payload.detailed_itinerary or None
        existing.budget_breakdown = payload.budget_breakdown or None
        existing.recommendations = payload.recommendations or None
        if payload.estimated_cost is not None or payload.total_budget is not None:
            if existing.budget is None:
                existing.budget = Budget(currency=payload.currency)
            existing.budget.currency = payload.currency
            existing.budget.estimated_cost = (
                Decimal(str(payload.estimated_cost))
                if payload.estimated_cost is not None
                else None
            )
        await self.session.commit()
        refreshed = await self.repo.get_for_user(uid, existing.id)
        return _to_view(refreshed or existing)

    async def list_for_user(self, *, user_id: str, limit: int = 100) -> list[TripView]:
        trips = await self.repo.list_for_user(uuid.UUID(user_id), limit=limit)
        return [_to_view(t) for t in trips]

    async def get_for_user(self, *, user_id: str, trip_id: str) -> TripView | None:
        trip = await self.repo.get_for_user(uuid.UUID(user_id), uuid.UUID(trip_id))
        return _to_view(trip) if trip else None

    async def delete_for_user(self, *, user_id: str, trip_id: str) -> bool:
        trip = await self.repo.get_for_user(uuid.UUID(user_id), uuid.UUID(trip_id))
        if trip is None:
            return False
        await self.repo.delete_for_user(uuid.UUID(user_id), uuid.UUID(trip_id))
        await self.session.commit()
        return True
