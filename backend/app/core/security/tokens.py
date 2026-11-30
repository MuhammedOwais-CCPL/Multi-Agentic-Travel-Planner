"""JWT creation and validation.

Implements a standard two-token scheme:

- **Access token** — short-lived (minutes). Sent on every request to authorize
  it. Short lifetime limits the damage if it leaks.
- **Refresh token** — long-lived (days). Used only to obtain a new access token,
  so the user isn't forced to log in constantly.

Tokens are signed (HS256) with ``JWT_SECRET`` from settings. Claims:
``sub`` (user id), ``type`` (access|refresh), ``iat``, ``exp``, and ``jti`` (a
unique id that makes future token revocation / blacklisting possible).
"""

import enum
import uuid
from datetime import timedelta
from typing import Any

import jwt

from app.core.config import get_settings
from app.exceptions import UnauthorizedError
from app.utils.datetime import utcnow


class TokenType(str, enum.Enum):
    ACCESS = "access"
    REFRESH = "refresh"


class TokenData:
    """Validated claims extracted from a decoded token."""

    def __init__(self, subject: str, token_type: TokenType, jti: str) -> None:
        self.subject = subject
        self.token_type = token_type
        self.jti = jti


def _create_token(subject: str, token_type: TokenType, expires_delta: timedelta) -> str:
    now = utcnow()
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type.value,
        "iat": now,
        "exp": now + expires_delta,
        "jti": uuid.uuid4().hex,
    }
    settings = get_settings()
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_access_token(subject: str) -> str:
    """Create a short-lived access token for the given subject (user id)."""
    settings = get_settings()
    return _create_token(
        subject, TokenType.ACCESS, timedelta(minutes=settings.access_token_expire_minutes)
    )


def create_refresh_token(subject: str) -> str:
    """Create a long-lived refresh token for the given subject (user id)."""
    settings = get_settings()
    return _create_token(
        subject, TokenType.REFRESH, timedelta(days=settings.refresh_token_expire_days)
    )


def decode_token(token: str, *, expected_type: TokenType | None = None) -> TokenData:
    """Decode and validate a JWT, returning its claims.

    Args:
        token: The encoded JWT.
        expected_type: If given, the token's ``type`` claim must match (prevents
            using a refresh token where an access token is required, etc.).

    Raises:
        UnauthorizedError: If the token is expired, malformed, or the wrong type.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError("Token has expired.") from exc
    except jwt.InvalidTokenError as exc:
        raise UnauthorizedError("Invalid authentication token.") from exc

    subject = payload.get("sub")
    raw_type = payload.get("type")
    jti = payload.get("jti")
    if not subject or not raw_type or not jti:
        raise UnauthorizedError("Malformed authentication token.")

    try:
        token_type = TokenType(raw_type)
    except ValueError as exc:
        raise UnauthorizedError("Unknown token type.") from exc

    if expected_type is not None and token_type is not expected_type:
        raise UnauthorizedError(f"Expected a {expected_type.value} token.")

    return TokenData(subject=subject, token_type=token_type, jti=jti)
