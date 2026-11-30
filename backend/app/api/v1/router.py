"""Aggregating router for API version 1.

Feature routers (auth, trips, agents, ...) will be mounted here in later sprints
via ``api_v1_router.include_router(...)``. Versioning the API from day one means
future breaking changes can ship under ``/api/v2`` without disrupting clients.
"""

from fastapi import APIRouter

from app.api.v1 import (
    auth,
    destinations,
    memory,
    planner,
    profile,
    saved_places,
    trips,
)

api_v1_router = APIRouter()

# Feature routers are mounted here. Each router declares its own prefix/tags.
api_v1_router.include_router(auth.router)
api_v1_router.include_router(planner.router)
api_v1_router.include_router(memory.router)
api_v1_router.include_router(trips.router)
api_v1_router.include_router(profile.router)
api_v1_router.include_router(saved_places.router)
api_v1_router.include_router(destinations.router)
