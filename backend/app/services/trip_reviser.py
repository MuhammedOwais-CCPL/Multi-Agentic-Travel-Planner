"""Conversational itinerary editing.

Lets a traveller change a *saved* trip by chatting ("I don't want the Eiffel
Tower", "no more croissant cafés"). The reviser asks the LLM to apply just that
change to the current itinerary, keeps everything else, persists the result, and
remembers what to avoid — both on the trip (so the next edit has context) and in
the user's memory (so *future* trips honour it too).
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.domain import DayPlan
from app.core.config import get_settings
from app.integrations.llm import LLMService, create_llm_service
from app.prompts import load_prompt
from app.repositories.trip import TripRepository
from app.schemas.trip import TripView
from app.services.memory import MemoryService, MemoryType
from app.services.trip import _to_view

logger = logging.getLogger("app.trip_reviser")

# Keep the assistant reply on the trip transcript short.
_MAX_TURNS = 40


class TripRevision(BaseModel):
    """LLM output: the revised plan + a friendly reply + what to remember."""

    reply: str
    detailed: list[DayPlan] = Field(default_factory=list)
    remove_terms: list[str] = Field(default_factory=list)


def _current_itinerary_text(detailed: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for d in detailed:
        day = d.get("day")
        lines.append(f"Day {day} — {d.get('title', '')}".rstrip(" —"))
        for label in ("morning", "afternoon", "evening"):
            if d.get(label):
                lines.append(f"  {label.title()}: {d[label]}")
    return "\n".join(lines) or "(no detailed days yet)"


def _matches(text: str | None, terms: list[str]) -> bool:
    low = (text or "").lower()
    return any(t.lower() in low for t in terms if t.strip())


class TripReviser:
    """Applies a conversational edit to a saved trip's itinerary."""

    def __init__(self, session: AsyncSession, llm: LLMService | None = None) -> None:
        self.session = session
        settings = get_settings()
        self.llm = llm or create_llm_service(
            timeout=settings.llm_timeout_seconds, max_retries=settings.llm_max_retries
        )
        self.repo = TripRepository(session)
        self.memory = MemoryService(session)

    def _task(self, trip: Any, message: str) -> str:
        detailed = trip.detailed_itinerary or []
        lines = [f"Destination: {trip.destination}"]
        if trip.departure_date:
            span = f"{trip.departure_date}"
            if trip.return_date:
                span += f" to {trip.return_date}"
            lines.append(f"Dates: {span}")
        lines.append(f"Days detailed: {len(detailed)}")
        lines.append("\nCurrent itinerary (edit this, keep untouched days as-is):")
        lines.append(_current_itinerary_text(detailed))
        prior = trip.revisions or []
        if prior:
            recent = "; ".join(
                f"{t.get('role')}: {t.get('text')}" for t in prior[-6:] if t.get("text")
            )
            lines.append(f"\nEarlier edits in this conversation: {recent}")
        lines.append(f"\nThe traveller now says: {message}")
        return "\n".join(lines)

    async def revise(self, *, user_id: str, trip_id: str, message: str) -> dict[str, Any] | None:
        try:
            uid, tid = uuid.UUID(user_id), uuid.UUID(trip_id)
        except ValueError:
            return None
        trip = await self.repo.get_for_user(uid, tid)
        if trip is None:
            return None

        current = list(trip.detailed_itinerary or [])

        def fallback() -> TripRevision:
            return TripRevision(
                reply="Sorry, I couldn't apply that change just now — please try rephrasing.",
                detailed=[DayPlan(**d) for d in current if "day" in d and "title" in d],
            )

        result = await self.llm.complete_structured(
            prompt=self._task(trip, message),
            schema=TripRevision,
            fallback=fallback,
            system=load_prompt("reviser").system,
            temperature=0.4,
        )
        revision = result if isinstance(result, TripRevision) else fallback()

        # Apply the revised days, preserving numbering/dates by position; if the
        # model returned nothing usable, keep the current plan (only add the reply).
        revised = revision.detailed or [DayPlan(**d) for d in current if "day" in d]
        new_detailed: list[dict[str, Any]] = []
        for i, dp in enumerate(revised):
            dp.day = i + 1
            if not dp.date and i < len(current):
                dp.date = current[i].get("date")
            new_detailed.append(dp.model_dump())
        if new_detailed:
            trip.detailed_itinerary = new_detailed

        # Prune removed places from the saved recommendations so they disappear
        # from the itinerary's flights/hotels/food/attractions too.
        if revision.remove_terms and trip.recommendations:
            trip.recommendations = _prune_recommendations(
                dict(trip.recommendations), revision.remove_terms
            )

        # Append the chat turns for context + the UI thread.
        turns = list(trip.revisions or [])
        turns.append({"role": "user", "text": message})
        turns.append({"role": "assistant", "text": revision.reply})
        trip.revisions = turns[-_MAX_TURNS:]

        await self.session.commit()

        # Remember what to avoid for FUTURE trips too (best-effort).
        for term in revision.remove_terms[:5]:
            term = term.strip()
            if not term:
                continue
            try:
                await self.memory.remember(
                    user_id=user_id,
                    memory_type=MemoryType.USER_PREFERENCE,
                    content=f"Avoid: {term}",
                    source="edit",
                )
            except Exception as exc:  # noqa: BLE001 — memory must never break an edit
                logger.warning("could not remember avoid term: %s", exc)

        refreshed = await self.repo.get_for_user(uid, tid)
        view: TripView = _to_view(refreshed or trip)
        return {"reply": revision.reply, "trip": view, "removed": revision.remove_terms}


def _prune_recommendations(rec: dict[str, Any], terms: list[str]) -> dict[str, Any]:
    """Drop attractions/restaurants matching any removed term (by name)."""
    for key in ("attractions", "restaurants"):
        env = rec.get(key)
        if isinstance(env, dict) and isinstance(env.get("options"), list):
            env["options"] = [
                o for o in env["options"] if not _matches(o.get("name"), terms)
            ]
    return rec
