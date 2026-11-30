"""Planning input constraints — currency + travel-date validation.

Turns "garbage in" into a friendly, correcting clarifying question instead of a
silently-wrong (or crashing) plan:

* **Currency** — a budget amount needs a *real* currency. If the traveler names a
  currency we don't recognise ("5000 XYZ") we say so; if they give a number with
  no currency at all we ask which one, rather than guessing.
* **Dates** — you can't travel to the past. A month/year that has already gone by
  (e.g. "January 2026" when it's mid-2026) is rejected with a clear message. A
  bare month with no year is resolved to its *next* occurrence, so it's valid.

Both surface through the existing human-in-the-loop clarification flow, so the UI
shows the message and lets the user fix it — no dead-end 500s.
"""

from __future__ import annotations

import re
from datetime import date

from app.agents.intake import ClarifyingQuestion
from app.agents.schemas import PlanningRequest

# Active ISO 4217 currency codes (the set the app is willing to plan/quote in).
VALID_CURRENCIES: frozenset[str] = frozenset(
    {
        "AED",
        "AFN",
        "ALL",
        "AMD",
        "ANG",
        "AOA",
        "ARS",
        "AUD",
        "AWG",
        "AZN",
        "BAM",
        "BBD",
        "BDT",
        "BGN",
        "BHD",
        "BIF",
        "BMD",
        "BND",
        "BOB",
        "BRL",
        "BSD",
        "BTN",
        "BWP",
        "BYN",
        "BZD",
        "CAD",
        "CDF",
        "CHF",
        "CLP",
        "CNY",
        "COP",
        "CRC",
        "CUP",
        "CVE",
        "CZK",
        "DJF",
        "DKK",
        "DOP",
        "DZD",
        "EGP",
        "ERN",
        "ETB",
        "EUR",
        "FJD",
        "FKP",
        "GBP",
        "GEL",
        "GHS",
        "GIP",
        "GMD",
        "GNF",
        "GTQ",
        "GYD",
        "HKD",
        "HNL",
        "HRK",
        "HTG",
        "HUF",
        "IDR",
        "ILS",
        "INR",
        "IQD",
        "IRR",
        "ISK",
        "JMD",
        "JOD",
        "JPY",
        "KES",
        "KGS",
        "KHR",
        "KMF",
        "KPW",
        "KRW",
        "KWD",
        "KYD",
        "KZT",
        "LAK",
        "LBP",
        "LKR",
        "LRD",
        "LSL",
        "LYD",
        "MAD",
        "MDL",
        "MGA",
        "MKD",
        "MMK",
        "MNT",
        "MOP",
        "MRU",
        "MUR",
        "MVR",
        "MWK",
        "MXN",
        "MYR",
        "MZN",
        "NAD",
        "NGN",
        "NIO",
        "NOK",
        "NPR",
        "NZD",
        "OMR",
        "PAB",
        "PEN",
        "PGK",
        "PHP",
        "PKR",
        "PLN",
        "PYG",
        "QAR",
        "RON",
        "RSD",
        "RUB",
        "RWF",
        "SAR",
        "SBD",
        "SCR",
        "SDG",
        "SEK",
        "SGD",
        "SHP",
        "SLE",
        "SOS",
        "SRD",
        "SSP",
        "STN",
        "SYP",
        "SZL",
        "THB",
        "TJS",
        "TMT",
        "TND",
        "TOP",
        "TRY",
        "TTD",
        "TWD",
        "TZS",
        "UAH",
        "UGX",
        "USD",
        "UYU",
        "UZS",
        "VES",
        "VND",
        "VUV",
        "WST",
        "XAF",
        "XCD",
        "XOF",
        "XPF",
        "YER",
        "ZAR",
        "ZMW",
        "ZWL",
    }
)

# Currency symbols / common words → ISO code.
# NOTE: multi-character symbol tokens (e.g. "us$") are matched by substring, so
# they must appear *before* any single-character symbol they contain ("$"), or
# the shorter one wins first. Bare 3-letter codes next to a number (e.g. "5000
# TRY") are handled separately by ``detect_currency`` against VALID_CURRENCIES,
# so ambiguous English words ("try", "real", "peso") are intentionally omitted.
_CURRENCY_WORDS: dict[str, str] = {
    "us$": "USD",
    "$": "USD",
    "usd": "USD",
    "dollar": "USD",
    "dollars": "USD",
    "buck": "USD",
    "bucks": "USD",
    "€": "EUR",
    "eur": "EUR",
    "euro": "EUR",
    "euros": "EUR",
    "£": "GBP",
    "gbp": "GBP",
    "pound": "GBP",
    "pounds": "GBP",
    "sterling": "GBP",
    "quid": "GBP",
    "¥": "JPY",
    "jpy": "JPY",
    "yen": "JPY",
    "₹": "INR",
    "inr": "INR",
    "rupee": "INR",
    "rupees": "INR",
    "₨": "PKR",
    "pkr": "PKR",
    "aed": "AED",
    "dirham": "AED",
    "dirhams": "AED",
    "aud": "AUD",
    "cad": "CAD",
    "chf": "CHF",
    "cny": "CNY",
    "yuan": "CNY",
    "rmb": "CNY",
    "renminbi": "CNY",
    "元": "CNY",
    "won": "KRW",
    "krw": "KRW",
    "₩": "KRW",
    "฿": "THB",
    "thb": "THB",
    "baht": "THB",
    "₪": "ILS",
    "ils": "ILS",
    "shekel": "ILS",
    "shekels": "ILS",
    "₴": "UAH",
    "uah": "UAH",
    "hryvnia": "UAH",
    "₽": "RUB",
    "rub": "RUB",
    "ruble": "RUB",
    "rubles": "RUB",
    "rouble": "RUB",
    "zł": "PLN",
    "pln": "PLN",
    "zloty": "PLN",
    "sgd": "SGD",
    "nzd": "NZD",
    "hkd": "HKD",
    "zar": "ZAR",
    "rand": "ZAR",
    "mxn": "MXN",
    "brl": "BRL",
    "reais": "BRL",
    "sar": "SAR",
    "qar": "QAR",
    "riyal": "SAR",
    "riyals": "SAR",
    "myr": "MYR",
    "ringgit": "MYR",
    "idr": "IDR",
    "rupiah": "IDR",
    "php": "PHP",
    "sek": "SEK",
    "nok": "NOK",
    "dkk": "DKK",
    "lira": "TRY",
}

_MONTHS: dict[str, int] = {
    "january": 1,
    "jan": 1,
    "february": 2,
    "feb": 2,
    "march": 3,
    "mar": 3,
    "april": 4,
    "apr": 4,
    "may": 5,
    "june": 6,
    "jun": 6,
    "july": 7,
    "jul": 7,
    "august": 8,
    "aug": 8,
    "september": 9,
    "sep": 9,
    "sept": 9,
    "october": 10,
    "oct": 10,
    "november": 11,
    "nov": 11,
    "december": 12,
    "dec": 12,
}


def detect_currency(text: str) -> tuple[str | None, str | None]:
    """Inspect free text for a currency.

    Returns ``(code, invalid_token)``:
    * ``code``          — a recognised ISO currency, if one is clearly present.
    * ``invalid_token`` — a currency-position token that is NOT a real currency
      (e.g. the "XYZ" in "5000 XYZ"), so the caller can correct the user.
    """
    lower = text.lower()

    # Symbols / spelled-out currency words first (unambiguous).
    for token, code in _CURRENCY_WORDS.items():
        if token.isalpha():
            if re.search(rf"\b{re.escape(token)}\b", lower):
                return code, None
        elif token in lower:
            return code, None

    # A 3-letter code sitting right next to a number: "5000 XYZ" / "XYZ 5000".
    for match in re.finditer(r"(?:\b([a-z]{3})\s*\d)|(?:\d[\d,]*\s*([a-z]{3})\b)", lower):
        token = (match.group(1) or match.group(2) or "").upper()
        if token in VALID_CURRENCIES:
            return token, None
        if token.isalpha():
            return None, token
    return None, None


def _resolve_month(text: str, today: date) -> tuple[date | None, bool]:
    """Find a travel month in the text.

    Returns ``(start_date, is_past)``. A month with an explicit past year (or a
    past month in the current year) sets ``is_past=True``. A bare month with no
    year resolves to its next upcoming occurrence (never past).
    """
    lower = text.lower()
    month_alt = "|".join(sorted(_MONTHS, key=len, reverse=True))
    # "<month> <year>" or "<month>" (optionally "<day> <month>").
    m = re.search(rf"\b(?:\d{{1,2}}\s+)?({month_alt})\b(?:\s+(\d{{4}}))?", lower)
    if not m:
        # A standalone explicit year like "in 2025" (avoid matching budgets: must
        # follow a time preposition).
        y = re.search(r"\b(?:in|for|during|by)\s+(20\d{2})\b", lower)
        if y:
            year = int(y.group(1))
            if year < today.year:
                return date(year, 1, 1), True
        return None, None

    month = _MONTHS[m.group(1)]
    if m.group(2):  # explicit year given
        year = int(m.group(2))
        candidate = date(year, month, 1)
        first_of_this_month = date(today.year, today.month, 1)
        return candidate, candidate < first_of_this_month
    # No year: choose this year if the month is still ahead, else next year.
    year = today.year if month >= today.month else today.year + 1
    return date(year, month, 1), False


def _parse_iso(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


# Well-known fictional / mythical places we can't plan a real trip to. Kept to
# unambiguous names (e.g. no "Avalon"/"Zion", which are also real towns/parks).
_FICTIONAL_PLACES: frozenset[str] = frozenset(
    {
        "wonderland",
        "neverland",
        "narnia",
        "hogwarts",
        "gotham",
        "gotham city",
        "el dorado",
        "eldorado",
        "shangri-la",
        "shangri la",
        "middle earth",
        "middle-earth",
        "mordor",
        "the shire",
        "hobbiton",
        "westeros",
        "king's landing",
        "kings landing",
        "asgard",
        "wakanda",
        "emerald city",
        "pandora",
        "hyrule",
        "gallifrey",
        "krypton",
        "rivendell",
        "gondor",
        "lilliput",
        "brigadoon",
        "candyland",
        "far far away",
        "duckburg",
        "atlantis",
        "dreamland",
        "fairyland",
        "toyland",
    }
)

# Residence / private-address words — a trip can't be routed to someone's house.
_RESIDENCE_WORDS = (
    "house",
    "home",
    "apartment",
    "flat",
    "condo",
    "villa",
    "mansion",
    "bungalow",
    "cottage",
    "bedroom",
    "backyard",
    "back yard",
    "garage",
    "basement",
    "place",
)
# A possessive followed by a residence word: "my house", "John's apartment",
# "grandma's place". The possessive requirement keeps false positives low.
_RESIDENCE_RE = re.compile(
    r"\b(?:my|your|his|her|their|our|[a-z]+[’']s)\s+(?:" + "|".join(_RESIDENCE_WORDS) + r")\b",
    re.IGNORECASE,
)


def validate_destination(
    request: PlanningRequest, destination_is_real: bool | None = None
) -> ClarifyingQuestion | None:
    """Guard against un-plannable destinations (fictional places, private homes).

    ``destination_is_real`` is the intake model's judgement of whether the place is
    a genuine, geographic location — ``False`` for fictional or gibberish input
    (e.g. "asdfgh", "blargville"). It's ``None`` when unknown (no model, or no
    destination), in which case only the deterministic lists below apply.

    Returns a friendly clarifying question the human-in-the-loop flow surfaces, or
    ``None`` when the destination looks like a real, plannable place.
    """
    dest = (request.destination or "").strip()
    low = dest.lower()
    msg = request.message.lower()

    # Fictional place — matched on the extracted destination, or as a "to/in X"
    # phrase in the message (so we don't flag the word used incidentally).
    fictional = None
    if low in _FICTIONAL_PLACES:
        fictional = dest
    else:
        for name in _FICTIONAL_PLACES:
            if re.search(rf"\b(?:to|in|visit|visiting|for)\s+{re.escape(name)}\b", msg):
                fictional = name
                break
    if fictional:
        return ClarifyingQuestion(
            field="destination",
            question=(
                f"“{fictional.title()}” is a fictional place, so I can’t plan a real trip "
                "there. Tell me a real city or country and I’ll put the itinerary together."
            ),
        )

    # Private residence / address — can't route a trip to a specific home.
    if (dest and _RESIDENCE_RE.search(dest)) or (not dest and _RESIDENCE_RE.search(msg)):
        return ClarifyingQuestion(
            field="destination",
            question=(
                "I can’t plan a trip to a specific house or private address. If you tell me "
                "the city or country you’re heading to, I can help you plan the whole thing."
            ),
        )

    # Not a real place — the intake model flagged the destination as fictional or
    # gibberish (e.g. "asdfgh"). We only build itineraries for real destinations,
    # so ask for one instead of inventing a plan for a place that doesn't exist.
    if dest and destination_is_real is False:
        return ClarifyingQuestion(
            field="destination",
            question=(
                f"I couldn’t find “{dest}” as a real place to travel to. Could you give me a "
                "real city or country, and I’ll plan the whole trip?"
            ),
        )
    return None


def _has_explicit_day(message: str) -> bool:
    """True when the message pins a specific day (not just a bare month)."""
    m = message.lower()
    month_alt = "|".join(sorted(_MONTHS, key=len, reverse=True))
    return bool(
        re.search(rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?(?:{month_alt})\b", m)  # 5 October
        or re.search(rf"\b(?:{month_alt})\s+\d{{1,2}}(?:st|nd|rd|th)?\b", m)  # October 5
        or re.search(r"\b\d{1,2}\s*(?:[-–]|to)\s*\d{1,2}\b", m)  # 3-8 / 3 to 8
    )


def validate_request(
    request: PlanningRequest, today: date, destination_is_real: bool | None = None
) -> tuple[list[ClarifyingQuestion], list[ClarifyingQuestion], date | None]:
    """Validate currency + dates.

    Returns ``(errors, asks, resolved_start_date)``:
    * ``errors`` — hard problems that must be fixed (invalid currency, a date in
      the past). These block planning *even* with ``allow_assumptions`` — you
      can't assume a real currency for "XYZ" or travel to a past month.
    * ``asks``  — softer clarifications (a budget number with no currency). These
      are skippable when the traveller opts into assumptions.
    * ``resolved_start_date`` — a start date inferred from the message (e.g.
      "October" → next October) when the request had none.
    """
    errors: list[ClarifyingQuestion] = []
    asks: list[ClarifyingQuestion] = []
    # Currencies offered as quick-pick chips in a clarifying question. A concise,
    # globally-representative set — any other ISO code can still be typed.
    common = ["USD", "EUR", "GBP", "PKR", "INR", "AED", "JPY", "AUD", "CAD", "CNY"]

    # --- Destination --------------------------------------------------------
    # A fictional place, private residence or non-existent/gibberish destination
    # can't be planned — block always (even with allow_assumptions) and explain
    # how to proceed. A completely missing destination is also a hard block: we
    # can assume dates or budget, but never invent *where* the trip is to.
    bad_destination = validate_destination(request, destination_is_real)
    if bad_destination is not None:
        errors.append(bad_destination)
    elif not (request.destination or "").strip():
        errors.append(
            ClarifyingQuestion(
                field="destination",
                question=(
                    "I couldn’t tell where you’d like to go. Which real city or country "
                    "should I plan the trip to?"
                ),
            )
        )

    # --- Currency -----------------------------------------------------------
    # Currency problems are clarifications (skippable once the traveller has told
    # us the currency, i.e. on the follow-up run), unlike past dates which can
    # never be planned. All three still block the *first* plan and tell the user.
    code, invalid = detect_currency(request.message)
    if invalid is not None:
        asks.append(
            ClarifyingQuestion(
                field="currency",
                question=(
                    f"“{invalid}” isn’t a currency I recognise. "
                    "Which currency is your budget in?"
                ),
                options=common,
            )
        )
    elif request.currency and request.currency.upper() not in VALID_CURRENCIES:
        asks.append(
            ClarifyingQuestion(
                field="currency",
                question=(
                    f"“{request.currency}” isn’t a valid currency code. "
                    "Which currency should I use?"
                ),
                options=common,
            )
        )
    elif request.budget is not None:
        # A budget is present — ALWAYS confirm the currency, never silently assume
        # one (it drives flights, hotels and the whole cost estimate). If we did
        # detect/receive a currency, pre-select it so this is a one-tap confirm;
        # otherwise ask outright. Skippable via allow_assumptions.
        known = code or (
            request.currency.upper()
            if request.currency and request.currency.upper() in VALID_CURRENCIES
            else None
        )
        if known:
            options = [known] + [c for c in common if c != known]
            question = (
                f"I’ll price your budget of {request.budget:.0f} in {known} — "
                "is that the right currency? (pick another if not)"
            )
        else:
            options = common
            question = (
                f"Which currency is that budget of {request.budget:.0f} in? "
                "(it changes flights, hotels and the whole cost estimate)"
            )
        asks.append(ClarifyingQuestion(field="currency", question=question, options=options))

    # --- Dates --------------------------------------------------------------
    resolved: date | None = None
    start = _parse_iso(request.start_date)
    end = _parse_iso(request.end_date)
    first_of_this_month = date(today.year, today.month, 1)

    if start is not None and start < today:
        errors.append(
            ClarifyingQuestion(
                field="dates",
                question=(
                    f"Those dates start on {start.isoformat()}, which is in the past. "
                    "When would you like to travel? (a future date)"
                ),
            )
        )
    elif end is not None and start is not None and end < start:
        errors.append(
            ClarifyingQuestion(
                field="dates",
                question="Your return date is before departure — what are the correct dates?",
            )
        )
    elif start is None:
        # No explicit ISO date; infer from the message and reject past months.
        month_date, is_past = _resolve_month(request.message, today)
        if is_past:
            errors.append(
                ClarifyingQuestion(
                    field="dates",
                    question=(
                        f"{_fmt_month(month_date)} has already passed — I can’t plan a trip to "
                        "the past. Which future dates work for you?"
                    ),
                )
            )
        elif month_date is not None and month_date >= first_of_this_month:
            resolved = month_date
            # A month was given but no specific day — plan around it, but nudge
            # (skippable) for exact dates so weather/hours/prices are accurate.
            if not _has_explicit_day(request.message):
                asks.append(
                    ClarifyingQuestion(
                        field="dates",
                        question=(
                            f"I’ll plan around early {_fmt_month(resolved)}. For the most "
                            "accurate itinerary (weather, opening hours, prices), could you "
                            "give exact dates — e.g. 3–8 "
                            f"{resolved.strftime('%B')}? Otherwise I’ll assume the start of "
                            f"{resolved.strftime('%B')}."
                        ),
                    )
                )
        elif month_date is None:
            # No date signal at all — ask for specific travel dates up front so the
            # plan can be properly tailored (skippable via allow_assumptions).
            asks.append(
                ClarifyingQuestion(
                    field="dates",
                    question=(
                        "When exactly are you travelling? Specific dates (e.g. 3–8 October) "
                        "let me plan around the real weather, opening hours and prices."
                    ),
                )
            )

    return errors, asks, resolved


def _fmt_month(d: date | None) -> str:
    if d is None:
        return "That date"
    return d.strftime("%B %Y")
