"""Password hashing utilities.

Uses **Argon2id** (via argon2-cffi) — the current OWASP-recommended password
hashing algorithm and winner of the Password Hashing Competition. It is
memory-hard, which makes large-scale GPU/ASIC cracking far more expensive than
bcrypt/PBKDF2. We never store or log plaintext passwords; only the salted Argon2
hash is persisted.

The hasher's parameters (time/memory cost) come from argon2-cffi's sensible
defaults; ``needs_rehash`` lets us transparently upgrade hashes if we raise the
cost factors later.
"""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

# A single, reusable hasher instance (thread-safe).
_hasher = PasswordHasher()


def hash_password(plain_password: str) -> str:
    """Return an Argon2id hash for the given plaintext password."""
    return _hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True if the plaintext matches the stored hash, else False.

    Never raises on a wrong password — returns False so callers get a simple
    boolean and timing stays uniform via Argon2's constant-time verify.
    """
    try:
        return _hasher.verify(hashed_password, plain_password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def needs_rehash(hashed_password: str) -> bool:
    """Return True if the hash should be regenerated with current parameters."""
    try:
        return _hasher.check_needs_rehash(hashed_password)
    except InvalidHashError:
        return True
