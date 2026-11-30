"""Database foundation tests: model creation, relationships, and repository.

These verify the persistence layer end-to-end against a real (in-memory) async
database: tables are created from the models, rows persist, and relationships
load back correctly after the objects are evicted from the session.
"""

from decimal import Decimal

from app.models import Budget, Conversation, PlanningStatus, Trip, User, UserPreference
from app.repositories import BaseRepository
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


def _make_user() -> User:
    """Build a fully-related User graph (preference, trip+budget, conversation)."""
    user = User(
        email="alice@example.com",
        username="alice",
        hashed_password="not-a-real-hash",
        full_name="Alice Traveler",
    )
    user.preference = UserPreference(
        travel_style="adventure",
        favorite_destinations=["Kyoto", "Lisbon"],
    )
    trip = Trip(destination="Kyoto", planning_status=PlanningStatus.DRAFT)
    trip.budget = Budget(estimated_cost=Decimal("1500.00"), currency="USD")
    user.trips.append(trip)
    user.conversations.append(Conversation(title="Plan my Japan trip"))
    return user


async def test_tables_created_and_user_persists(session: AsyncSession) -> None:
    user = _make_user()
    session.add(user)
    await session.commit()

    assert user.id is not None
    assert user.created_at is not None  # server default applied


async def test_relationships_load_after_eviction(session: AsyncSession) -> None:
    user = _make_user()
    session.add(user)
    await session.commit()
    user_id = user.id

    # Drop everything from the identity map so the next query truly hits the DB.
    session.expunge_all()

    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(
            selectinload(User.preference),
            selectinload(User.conversations),
            selectinload(User.trips).selectinload(Trip.budget),
        )
    )
    fetched = (await session.execute(stmt)).scalar_one()

    assert fetched.preference is not None
    assert fetched.preference.favorite_destinations == ["Kyoto", "Lisbon"]
    assert len(fetched.trips) == 1
    assert fetched.trips[0].destination == "Kyoto"
    assert fetched.trips[0].planning_status is PlanningStatus.DRAFT
    assert fetched.trips[0].budget is not None
    assert fetched.trips[0].budget.estimated_cost == Decimal("1500.00")
    assert len(fetched.conversations) == 1


async def test_base_repository_crud(session: AsyncSession) -> None:
    repo: BaseRepository[User] = BaseRepository(session, User)

    user = User(email="rob@example.com", username="rob", hashed_password="x")
    await repo.add(user)
    await session.commit()

    fetched = await repo.get(user.id)
    assert fetched is not None
    assert fetched.email == "rob@example.com"

    everyone = await repo.list()
    assert len(everyone) == 1
