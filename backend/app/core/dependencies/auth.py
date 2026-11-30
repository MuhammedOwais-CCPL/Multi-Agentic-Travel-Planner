"""Authentication & authorization dependencies.

These let any route declare its access requirements simply by depending on the
right alias (e.g. ``user: ActiveUser``). The token is read from the
``Authorization: Bearer <token>`` header, validated, and resolved to a ``User``.
"""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import TokenType, decode_token
from app.db.session import get_session
from app.exceptions import ForbiddenError, UnauthorizedError
from app.models.user import User
from app.services.auth import AuthService

# auto_error=False so we can raise our own standardized 401 instead of FastAPI's.
_bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(session: Annotated[AsyncSession, Depends(get_session)]) -> AuthService:
    """Provide an AuthService bound to the request-scoped session."""
    return AuthService(session)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_current_user(
    service: AuthServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
) -> User:
    """Resolve the authenticated user from a valid access token."""
    if credentials is None:
        raise UnauthorizedError("Not authenticated.")
    token_data = decode_token(credentials.credentials, expected_type=TokenType.ACCESS)
    user = await service.get_by_id(token_data.subject)
    if user is None:
        raise UnauthorizedError("User no longer exists.")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_current_active_user(user: CurrentUser) -> User:
    """Require the authenticated user to be active."""
    if not user.is_active:
        raise ForbiddenError("This account is inactive.")
    return user


ActiveUser = Annotated[User, Depends(get_current_active_user)]


async def get_current_verified_user(user: ActiveUser) -> User:
    """Require the authenticated user to have a verified email."""
    if not user.is_verified:
        raise ForbiddenError("Email verification is required for this action.")
    return user


VerifiedUser = Annotated[User, Depends(get_current_verified_user)]


async def require_admin(user: ActiveUser) -> User:
    """Require the authenticated user to be an administrator (future role)."""
    if not user.is_superuser:
        raise ForbiddenError("Administrator privileges are required.")
    return user


AdminUser = Annotated[User, Depends(require_admin)]
