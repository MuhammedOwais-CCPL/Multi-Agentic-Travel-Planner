"""Supervisor — orchestration only (never a "god object").

Analyzes the request and decides which specialist agents to invoke, with an
explainable rationale. It does not perform specialists' work; the graph runs the
chosen agents (in parallel) and a synthesis step merges their results.

Routing is deterministic/keyword-based this sprint (no LLM intent yet); swapping
in model-based intent later only changes ``route()``, not the graph or agents.
"""

from dataclasses import dataclass, field

from app.agents.schemas import PlanningRequest


@dataclass
class RoutingDecision:
    """Which agents to run and why."""

    agents: list[str]
    rationale: str
    details: dict[str, str] = field(default_factory=dict)


class Supervisor:
    """Decides the agent team for a request."""

    name = "supervisor"

    def route(self, request: PlanningRequest) -> RoutingDecision:
        text = f"{request.message} {' '.join(request.interests)}".lower()
        has_destination = bool(request.destination)

        # Core team always participates.
        selected: list[str] = ["planner", "destination", "budget", "memory", "concierge"]
        reasons: dict[str, str] = {
            "planner": "Always outlines the trip.",
            "destination": "Always confirms or suggests the destination.",
            "budget": "Always estimates costs.",
            "memory": "Always captures preferences for personalization.",
            "concierge": "Always frames the response for the traveler.",
        }

        if has_destination or any(k in text for k in ("flight", "fly", "airfare")):
            selected.append("flight")
            reasons["flight"] = "Destination set or flights mentioned."
        if has_destination or any(k in text for k in ("hotel", "stay", "accommodation")):
            selected.append("hotel")
            reasons["hotel"] = "Destination set or lodging mentioned."
        if has_destination or any(
            k in text for k in ("food", "restaurant", "eat", "dining", "cuisine")
        ):
            selected.append("restaurant")
            reasons["restaurant"] = "Destination set or food/dining interest detected."
        if has_destination or "weather" in text or "season" in text:
            selected.append("weather")
            reasons["weather"] = "Destination set or weather/season mentioned."
        if has_destination or any(
            k in text for k in ("transport", "transit", "getting around", "metro", "train")
        ):
            selected.append("transport")
            reasons["transport"] = "Destination set or local transport mentioned."

        # Preserve a stable, readable order.
        order = [
            "planner",
            "destination",
            "flight",
            "hotel",
            "restaurant",
            "weather",
            "transport",
            "budget",
            "memory",
            "concierge",
        ]
        ordered = [a for a in order if a in selected]
        rationale = f"Selected {len(ordered)} agents based on the request."
        return RoutingDecision(agents=ordered, rationale=rationale, details=reasons)
