"""Rate limiting (slowapi).

A single shared limiter keyed by client IP. Used to throttle abuse-prone
endpoints (login, register) against brute-force / credential-stuffing attacks.
Storage defaults to in-memory; pointing ``storage_uri`` at Redis later makes it
work across multiple server instances — no code change at call sites.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
