"""Budget agent — estimates the trip's *cost* and compares it to the traveler's budget.

The estimate is a deterministic, size/tier-aware figure in **USD** (never
hallucinated), then converted into the traveler's own currency via the currency
tool (live FX with an offline fallback). The traveler's stated budget is the
*target* it's measured against — so "is my budget enough?" gets a real answer,
and everything the traveler sees is in their currency. Crucially the estimate is
independent of the stated budget, so budget and cost are never conflated (which
previously caused a stated PKR budget to be mislabelled USD and inflated by the
FX rate).
"""

from app.agents.base import BaseAgent
from app.agents.context import ExecutionContext
from app.agents.domain import BudgetEstimate
from app.agents.intake import assumed_budget_range
from app.agents.registry import register
from app.agents.schemas import AgentPlan, PlanningRequest
from app.agents.tools.schemas import CurrencyInput


def _trip_days(request: PlanningRequest) -> int:
    if request.duration_days and request.duration_days > 0:
        return request.duration_days
    if request.start_date and request.end_date:
        try:
            from datetime import date

            span = (
                date.fromisoformat(request.end_date[:10])
                - date.fromisoformat(request.start_date[:10])
            ).days + 1
            if span > 0:
                return span
        except ValueError:
            pass
    return 3


@register
class BudgetAgent(BaseAgent):
    name = "budget"
    description = "Estimates costs by category and normalizes currency."

    async def plan(self, request: PlanningRequest, context: ExecutionContext) -> AgentPlan:
        return AgentPlan(
            rationale="Estimate a category budget.", steps=["allocate", "total", "convert"]
        )

    # Mid-range per-person, per-day USD when no explicit tier is given.
    _DEFAULT_PER_DAY_USD = 225.0

    def _cost_usd(self, request: PlanningRequest) -> tuple[float, str | None]:
        """Deterministic estimated *cost* in USD (never the stated budget).

        Uses the qualitative tier's per-day band when given, else a mid-range
        default — scaled by trip length and travellers. Returns the cost plus an
        optional note stating any assumption made.
        """
        days = _trip_days(request)
        travelers = max(1, request.travelers)
        if request.budget_tier:
            rng = assumed_budget_range(request.budget_tier, days, travelers)
            if rng:
                low, high = rng
                note = (
                    f"Estimated from a {request.budget_tier} tier (~USD {low:,}–{high:,} "
                    f"for {days} days"
                    + (f", {travelers} travellers" if travelers > 1 else "")
                    + ")."
                )
                return (low + high) / 2, note
        low = 150 * days * travelers
        high = 300 * days * travelers
        note = (
            f"Estimated for a mid-range trip (~USD {low:,}–{high:,} for {days} days"
            + (f", {travelers} travellers" if travelers > 1 else "")
            + ")."
        )
        return (low + high) / 2, note

    def _estimate(self, total: float) -> BudgetEstimate:
        breakdown = {
            "flights": round(total * 0.35, 2),
            "stay": round(total * 0.30, 2),
            "food": round(total * 0.20, 2),
            "activities": round(total * 0.15, 2),
        }
        return BudgetEstimate(
            currency="USD", total=round(sum(breakdown.values()), 2), breakdown=breakdown
        )

    async def execute(
        self, plan: AgentPlan, request: PlanningRequest, context: ExecutionContext
    ) -> dict[str, object]:
        cost_usd, assumption = self._cost_usd(request)
        estimate = self._estimate(cost_usd)  # always USD

        # Convert the USD cost into the traveler's currency (live FX, offline
        # fallback). One rate drives both the total and the category breakdown so
        # they stay internally consistent.
        target = (request.currency or "USD").upper()
        converted: dict[str, object] | None = None
        rate = 1.0
        is_live = True  # a same-currency "conversion" is trivially exact
        if target and target != "USD":
            conversion = await context.tools.currency.run(
                CurrencyInput(amount=estimate.total, from_currency="USD", to_currency=target)
            )
            converted = conversion.model_dump()
            rate = conversion.rate or 1.0
            is_live = conversion.is_live

        display_total = round(estimate.total * rate, 2)
        display_breakdown = {k: round(v * rate, 2) for k, v in estimate.breakdown.items()}

        # The stated budget is the target we measure the cost against. It is in
        # the traveler's currency, so compare it to the converted cost.
        user_budget = request.budget
        over = user_budget is not None and display_total > user_budget

        return {
            "estimate": estimate.model_dump(),  # USD cost (for FX transparency)
            "converted": converted,  # conversion result, or None when already USD
            # Everything the UI should render, already in the traveler's currency:
            "display": {
                "currency": target,
                "total": display_total,
                "breakdown": display_breakdown,
                "is_live": is_live,
            },
            "budget": user_budget,  # the traveler's budget (same currency), or None
            "over_budget": over,
            "assumption": assumption,
        }

    async def summarize(self, data: dict[str, object], context: ExecutionContext) -> str:
        display = data["display"]  # type: ignore[assignment]
        cur = display["currency"]  # type: ignore[index]
        total = display["total"]  # type: ignore[index]
        budget = data.get("budget")
        assumption = data.get("assumption")
        tail = f" {assumption}" if assumption else ""

        fx = ""
        if cur != "USD":
            tag = "live FX" if display["is_live"] else "estimated FX"  # type: ignore[index]
            fx = f" (converted from USD at {tag})"

        if budget is not None:
            verdict = "over" if data["over_budget"] else "within"
            return (
                f"Estimated trip cost ≈ {cur} {total:,.0f}{fx} — {verdict} your "
                f"{cur} {float(budget):,.0f} budget.{tail}"
            )
        return f"Estimated trip cost ≈ {cur} {total:,.0f}{fx}.{tail}"
