"""Repository layer package.

Data-access abstractions that wrap the database and isolate persistence concerns
from business logic.
"""

from app.repositories.base import BaseRepository
from app.repositories.user import UserRepository

__all__ = ["BaseRepository", "UserRepository"]
