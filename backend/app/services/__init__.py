"""Service layer package.

Business logic and orchestration, independent of the web framework and database
details. Exposes the :class:`BaseService` foundation.
"""

from app.services.base import BaseService

__all__ = ["BaseService"]
