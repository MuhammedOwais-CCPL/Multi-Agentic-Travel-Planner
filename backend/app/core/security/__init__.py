"""Security primitives: password hashing and JWT tokens.

Framework-agnostic building blocks used by the authentication service and the
authorization dependencies. No FastAPI imports here so they stay unit-testable.
"""

from app.core.security.password import hash_password, needs_rehash, verify_password
from app.core.security.tokens import (
    TokenData,
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
)

__all__ = [
    "TokenData",
    "TokenType",
    "create_access_token",
    "create_refresh_token",
    "decode_token",
    "hash_password",
    "needs_rehash",
    "verify_password",
]
