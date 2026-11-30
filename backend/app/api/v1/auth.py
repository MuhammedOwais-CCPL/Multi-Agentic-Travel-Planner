"""Authentication & profile endpoints (API v1).

Thin HTTP layer over :class:`AuthService`. Every response uses the standardized
``APIResponse`` envelope. Login and registration are rate-limited.
"""

from fastapi import APIRouter, Request, status

from app.core.dependencies.auth import ActiveUser, AuthServiceDep
from app.core.rate_limit import limiter
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenPair
from app.schemas.response import APIResponse
from app.schemas.user import UserRead, UserUpdate

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=APIResponse[UserRead],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new account",
)
@limiter.limit("10/minute")
async def register(
    request: Request, data: RegisterRequest, service: AuthServiceDep
) -> APIResponse[UserRead]:
    user = await service.register(data)
    return APIResponse(message="Account created successfully.", data=UserRead.model_validate(user))


@router.post("/login", response_model=APIResponse[TokenPair], summary="Log in")
@limiter.limit("5/minute")
async def login(
    request: Request, data: LoginRequest, service: AuthServiceDep
) -> APIResponse[TokenPair]:
    tokens = await service.login(data.email, data.password)
    return APIResponse(message="Logged in successfully.", data=tokens)


@router.post("/refresh", response_model=APIResponse[TokenPair], summary="Refresh tokens")
@limiter.limit("10/minute")
async def refresh(
    request: Request, data: RefreshRequest, service: AuthServiceDep
) -> APIResponse[TokenPair]:
    # Rate-limited like the other auth endpoints so a stolen/guessed refresh
    # token can't be exercised in a tight loop.
    tokens = await service.refresh(data.refresh_token)
    return APIResponse(message="Tokens refreshed.", data=tokens)


@router.post("/logout", response_model=APIResponse[None], summary="Log out")
async def logout(_: ActiveUser) -> APIResponse[None]:
    # Stateless logout: the client discards its tokens. The jti claim leaves the
    # door open to server-side revocation (blacklist) in a later sprint.
    return APIResponse(message="Logged out successfully.", data=None)


@router.get("/me", response_model=APIResponse[UserRead], summary="Current user")
async def read_me(user: ActiveUser) -> APIResponse[UserRead]:
    return APIResponse(message="Current user.", data=UserRead.model_validate(user))


@router.patch("/me", response_model=APIResponse[UserRead], summary="Update profile")
async def update_me(
    data: UserUpdate, user: ActiveUser, service: AuthServiceDep
) -> APIResponse[UserRead]:
    updated = await service.update_profile(user, data)
    return APIResponse(message="Profile updated.", data=UserRead.model_validate(updated))
