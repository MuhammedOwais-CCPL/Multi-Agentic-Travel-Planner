"""Reusable FastAPI dependencies.

Centralizing dependencies as ``Annotated`` aliases keeps route signatures clean
and ensures services, repositories, and integrations are always obtained through
dependency injection rather than direct instantiation.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.db.session import get_session

# Inject the validated application settings.
SettingsDep = Annotated[Settings, Depends(get_settings)]

# Inject a request-scoped async database session.
# (Usable once a database is configured; no models exist yet in this sprint.)
DBSessionDep = Annotated[AsyncSession, Depends(get_session)]

__all__ = ["SettingsDep", "DBSessionDep"]
