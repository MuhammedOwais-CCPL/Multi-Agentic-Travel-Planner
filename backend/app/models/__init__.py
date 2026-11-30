"""ORM models package.

Importing every model here ensures they are all registered on
``Base.metadata`` whenever ``app.models`` is imported — which is what Alembic's
autogenerate relies on to detect tables.
"""

from app.models.budget import Budget
from app.models.conversation import Conversation
from app.models.execution_metric import ExecutionMetric
from app.models.memory import MemoryRecord, MemoryType
from app.models.saved_place import SavedPlace
from app.models.trip import PlanningStatus, Trip
from app.models.user import User
from app.models.user_preference import UserPreference

__all__ = [
    "Budget",
    "Conversation",
    "ExecutionMetric",
    "MemoryRecord",
    "MemoryType",
    "PlanningStatus",
    "SavedPlace",
    "Trip",
    "User",
    "UserPreference",
]
