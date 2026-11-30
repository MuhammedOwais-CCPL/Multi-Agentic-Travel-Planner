"""Authentication service.

Owns all authentication business logic so API routes stay thin. It depends on
the ``UserRepository`` (data) and the security primitives (hashing, JWT) — never
on FastAPI — which keeps it unit-testable and reusable.

Logout is stateless in this foundation: clients discard their tokens. Each token
carries a ``jti`` claim, so a future blacklist (e.g. Redis) can revoke tokens
without changing this interface.
"""

import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.exceptions import ConflictError, UnauthorizedError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import RegisterRequest, TokenPair
from app.schemas.user import UserUpdate
from app.services.base import BaseService

logger = logging.getLogger(__name__)


class AuthService(BaseService):
    """Registration, login, token refresh, and profile management."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def register(self, data: RegisterRequest) -> User:
        """Create a new user after enforcing email/username uniqueness."""
        email = data.email.lower()
        if await self.users.get_by_email(email):
            raise ConflictError("An account with this email already exists.")
        if await self.users.get_by_username(data.username):
            raise ConflictError("This username is already taken.")

        user = User(
            email=email,
            username=data.username,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )
        await self.users.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        # Log the user id (a UUID), never the email/password (PII/secret).
        logger.info("user registered", extra={"user_id": str(user.id)})
        return user

    async def authenticate(self, email: str, password: str) -> User:
        """Verify credentials and return the user.

        Raises a single generic error for both "no such user" and "wrong
        password" to avoid leaking which emails are registered.
        """
        user = await self.users.get_by_email(email.lower())
        if user is None or not verify_password(password, user.hashed_password):
            # No email/PII in the log — just enough to detect brute-force patterns.
            logger.warning("authentication failed: invalid credentials")
            raise UnauthorizedError("Invalid email or password.")
        if not user.is_active:
            logger.warning(
                "authentication blocked: inactive account", extra={"user_id": str(user.id)}
            )
            raise UnauthorizedError("This account is inactive.")
        logger.info("user authenticated", extra={"user_id": str(user.id)})
        return user

    def issue_tokens(self, user: User) -> TokenPair:
        """Mint a new access + refresh token pair for a user."""
        subject = str(user.id)
        return TokenPair(
            access_token=create_access_token(subject),
            refresh_token=create_refresh_token(subject),
        )

    async def login(self, email: str, password: str) -> TokenPair:
        """Authenticate and return a fresh token pair."""
        user = await self.authenticate(email, password)
        return self.issue_tokens(user)

    async def refresh(self, refresh_token: str) -> TokenPair:
        """Validate a refresh token and rotate to a new token pair."""
        token_data = decode_token(refresh_token, expected_type=TokenType.REFRESH)
        user = await self.get_by_id(token_data.subject)
        if user is None or not user.is_active:
            logger.warning("refresh rejected: invalid or inactive user")
            raise UnauthorizedError("Invalid refresh token.")
        logger.info("tokens refreshed", extra={"user_id": str(user.id)})
        return self.issue_tokens(user)

    async def get_by_id(self, user_id: str) -> User | None:
        """Load a user by string UUID (as stored in the token ``sub``)."""
        try:
            uid = uuid.UUID(user_id)
        except ValueError:
            return None
        return await self.users.get(uid)

    async def update_profile(self, user: User, data: UserUpdate) -> User:
        """Apply allowed profile updates and persist them."""
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(user, field, value)
        await self.session.commit()
        await self.session.refresh(user)
        return user
