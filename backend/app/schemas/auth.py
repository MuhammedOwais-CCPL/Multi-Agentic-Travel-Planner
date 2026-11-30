"""Authentication request/response schemas.

Pydantic enforces input validation at the edge (email format, username and
password rules) before any business logic runs, so invalid input is rejected
consistently via the standardized error envelope.
"""

from pydantic import BaseModel, EmailStr, Field, field_validator

# Punctuation allowed inside a human name (besides letters and spaces).
_NAME_PUNCT = frozenset(" '.-")


class RegisterRequest(BaseModel):
    """Payload to create a new account."""

    email: EmailStr
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=120)

    @field_validator("password")
    @classmethod
    def _password_strength(cls, value: str) -> str:
        """Require a mix of letters and digits (basic complexity)."""
        if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
            raise ValueError("Password must contain both letters and numbers.")
        return value

    @field_validator("full_name")
    @classmethod
    def _valid_name(cls, value: str | None) -> str | None:
        """A real name — letters (any script), spaces, hyphens, apostrophes.

        Rejects numbers ("a name can't be a number") and stray symbols, while
        allowing accented/non-Latin letters (José, O'Brien, Anne-Marie, 田中).
        """
        if value is None:
            return None
        name = value.strip()
        if not name:
            return None
        if any(ch.isdigit() for ch in name):
            raise ValueError("A name can't contain numbers.")
        if not any(ch.isalpha() for ch in name):
            raise ValueError("Please enter your name.")
        if any(not (ch.isalpha() or ch in _NAME_PUNCT) for ch in name):
            raise ValueError("A name can only contain letters, spaces, hyphens and apostrophes.")
        return name


class LoginRequest(BaseModel):
    """Login by email + password."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    """Exchange a refresh token for a new token pair."""

    refresh_token: str


class TokenPair(BaseModel):
    """A freshly issued access + refresh token pair."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
