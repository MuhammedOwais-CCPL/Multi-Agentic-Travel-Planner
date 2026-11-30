"""Tests for planning input constraints (currency + travel dates)."""

from datetime import date

from app.agents.constraints import detect_currency, validate_request
from app.agents.schemas import PlanningRequest

TODAY = date(2026, 7, 1)


def test_detect_currency_symbols_words_and_codes() -> None:
    assert detect_currency("budget of $2500") == ("USD", None)
    assert detect_currency("around 2000 euros") == ("EUR", None)
    assert detect_currency("5000 PKR please") == ("PKR", None)
    assert detect_currency("I have 300000 yen") == ("JPY", None)


def test_detect_currency_extended_symbols_words_and_codes() -> None:
    # A broader set of currencies is now understood from free text.
    assert detect_currency("about 3000 baht") == ("THB", None)
    assert detect_currency("budget ₩500000") == ("KRW", None)
    assert detect_currency("roughly 2000 dirhams") == ("AED", None)
    assert detect_currency("15000 rand") == ("ZAR", None)
    assert detect_currency("around 4000 rmb") == ("CNY", None)
    assert detect_currency("some 800 SGD") == ("SGD", None)
    assert detect_currency("maybe 1000 bucks") == ("USD", None)


def test_ambiguous_english_words_are_not_currencies() -> None:
    # "try"/"real"/"peso" as plain English must not be misread as a currency.
    assert detect_currency("I want to try local food") == (None, None)
    assert detect_currency("a real adventure") == (None, None)


def test_detect_currency_flags_nonexistent_code() -> None:
    code, invalid = detect_currency("budget is 5000 XYZ")
    assert code is None and invalid == "XYZ"


def test_detect_currency_none_when_bare_number() -> None:
    assert detect_currency("budget of 2500") == (None, None)


def _req(**over: object) -> PlanningRequest:
    base: dict[str, object] = {"message": "Plan a trip", "destination": "Paris"}
    base.update(over)
    return PlanningRequest(**base)  # type: ignore[arg-type]


def test_nonexistent_currency_is_flagged() -> None:
    # Currency issues are clarifications (skippable on the follow-up), not hard
    # date-style errors, but they still block/notify on the first plan.
    errors, asks, _ = validate_request(_req(message="Paris trip, budget 5000 XYZ"), TODAY)
    assert not any(q.field == "currency" for q in errors)
    assert any(q.field == "currency" for q in asks)


def test_invalid_currency_code_field_is_flagged() -> None:
    _errors, asks, _ = validate_request(
        _req(message="Paris trip", budget=1000, currency="XXX"), TODAY
    )
    assert any(q.field == "currency" for q in asks)


def test_budget_without_currency_is_a_soft_ask() -> None:
    errors, asks, _ = validate_request(
        _req(message="Paris trip, budget of 2500", budget=2500.0), TODAY
    )
    assert not errors
    assert any(q.field == "currency" for q in asks)


def test_explicit_currency_is_still_confirmed() -> None:
    # We ALWAYS confirm the budget currency (never silently assume). When one is
    # detected ($ -> USD) it's a one-tap confirm: USD is offered first.
    errors, asks, _ = validate_request(
        _req(message="Paris trip, budget of $2500", budget=2500.0), TODAY
    )
    assert not errors
    currency_asks = [q for q in asks if q.field == "currency"]
    assert len(currency_asks) == 1
    assert currency_asks[0].options[0] == "USD"


def test_budget_currency_always_asked_even_when_stated_field() -> None:
    errors, asks, _ = validate_request(
        _req(message="Paris trip", budget=1000.0, currency="EUR"), TODAY
    )
    assert not errors
    currency_asks = [q for q in asks if q.field == "currency"]
    assert len(currency_asks) == 1 and currency_asks[0].options[0] == "EUR"


def test_fictional_destination_is_blocked() -> None:
    errors, _asks, _ = validate_request(
        _req(message="Plan me a trip to Neverland", destination="Neverland"), TODAY
    )
    assert any(q.field == "destination" and "fictional" in q.question.lower() for q in errors)


def test_fictional_destination_from_message_phrase() -> None:
    errors, _asks, _ = validate_request(
        _req(message="I want to go to Wonderland next month", destination=None), TODAY
    )
    assert any(q.field == "destination" for q in errors)


def test_private_residence_is_blocked_with_guidance() -> None:
    errors, _asks, _ = validate_request(
        _req(message="plan a trip to my friend's house", destination="my friend's house"),
        TODAY,
    )
    dest_errs = [q for q in errors if q.field == "destination"]
    assert dest_errs and "city or country" in dest_errs[0].question.lower()


def test_real_destination_passes_guard() -> None:
    errors, _asks, _ = validate_request(
        _req(message="Plan a trip to Paris", destination="Paris"), TODAY
    )
    assert not any(q.field == "destination" for q in errors)


def test_gibberish_destination_is_blocked() -> None:
    # The intake model flags an unreal/gibberish destination -> hard block.
    errors, _asks, _ = validate_request(
        _req(message="plan a trip to Asdfgh", destination="Asdfgh"),
        TODAY,
        destination_is_real=False,
    )
    dest_errs = [q for q in errors if q.field == "destination"]
    assert dest_errs and "real" in dest_errs[0].question.lower()


def test_real_destination_flag_true_passes_guard() -> None:
    errors, _asks, _ = validate_request(
        _req(message="plan a trip to Tbilisi", destination="Tbilisi"),
        TODAY,
        destination_is_real=True,
    )
    assert not any(q.field == "destination" for q in errors)


def test_missing_destination_is_a_hard_block() -> None:
    # Complete gibberish extracts no destination — we must not invent one, even
    # under assumptions. It's an error (blocks), not just a skippable ask.
    errors, _asks, _ = validate_request(
        _req(message="asdkfj laskdjf qwerty", destination=None, allow_assumptions=True),
        TODAY,
    )
    assert any(q.field == "destination" for q in errors)


def test_vague_month_nudges_for_exact_dates() -> None:
    _errors, asks, resolved = validate_request(_req(message="Plan a Paris trip in October"), TODAY)
    assert resolved == date(2026, 10, 1)
    assert any(q.field == "dates" for q in asks)


def test_explicit_day_range_does_not_nudge() -> None:
    # "3-8 October" is specific enough — no date nudge.
    _errors, asks, _ = validate_request(_req(message="Plan a Paris trip 3-8 October"), TODAY)
    assert not any(q.field == "dates" for q in asks)


def test_no_date_signal_asks_for_specific_dates() -> None:
    _errors, asks, _ = validate_request(_req(message="Plan a trip to Paris"), TODAY)
    assert any(q.field == "dates" and "specific dates" in q.question.lower() for q in asks)


def test_past_month_is_rejected() -> None:
    errors, _asks, resolved = validate_request(
        _req(message="Plan a Paris trip in January 2026"), TODAY
    )
    assert any(q.field == "dates" for q in errors)
    assert resolved is None


def test_past_iso_start_date_is_rejected() -> None:
    errors, _asks, _ = validate_request(_req(start_date="2026-01-10"), TODAY)
    assert any(q.field == "dates" for q in errors)


def test_return_before_departure_is_rejected() -> None:
    errors, _asks, _ = validate_request(_req(start_date="2026-09-10", end_date="2026-09-01"), TODAY)
    assert any(q.field == "dates" for q in errors)


def test_future_month_resolves_start_date() -> None:
    errors, _asks, resolved = validate_request(_req(message="Plan a Paris trip in October"), TODAY)
    assert not errors
    assert resolved == date(2026, 10, 1)


def test_bare_month_before_today_rolls_to_next_year() -> None:
    # "March" with today in July → next March (future), not the past.
    _errors, _asks, resolved = validate_request(_req(message="a trip in March"), TODAY)
    assert resolved == date(2027, 3, 1)
