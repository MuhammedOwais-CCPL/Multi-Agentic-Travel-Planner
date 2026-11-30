/**
 * Turns a saved day's plan (a single free-text line, as stored on a trip's
 * `itinerary: string[]`) into an ordered list of activities so the Itineraries
 * page can render a proper vertical timeline instead of one text blob.
 *
 * This is purely presentational: it splits the existing text and classifies each
 * fragment by keyword to pick an icon and a rough time-of-day label. It invents
 * no new information — every activity's text comes straight from the saved plan.
 */

export type ActivityKind = "flight" | "stay" | "food" | "sight" | "transport" | "spot";

export interface Activity {
  kind: ActivityKind;
  /** Rough time-of-day grouping (Morning / Afternoon / Evening) for the rail. */
  label: string;
  text: string;
}

const KIND_RULES: [RegExp, ActivityKind][] = [
  [/\b(flight|airport|arrival|arrive|land|depart|fly|plane|terminal)\b/i, "flight"],
  [/\b(hotel|check[-\s]?in|check[-\s]?out|stay|resort|ryokan|hostel|accommodation|lodge|room)\b/i, "stay"],
  [/\b(breakfast|brunch|lunch|dinner|eat|food|restaurant|cuisine|caf[eé]|meal|dining|street food|izakaya|bar|drinks)\b/i, "food"],
  [/\b(museum|temple|shrine|gallery|tower|castle|palace|park|garden|market|cathedral|monument|landmark|old town|viewpoint|beach|hike|trail|cruise|tour)\b/i, "sight"],
  [/\b(train|metro|subway|bus|taxi|ferry|drive|transfer|rental|bike|tram)\b/i, "transport"],
];

function classify(text: string): ActivityKind {
  for (const [re, kind] of KIND_RULES) {
    if (re.test(text)) return kind;
  }
  return "spot";
}

/**
 * Detect a special day character from a saved overview line (which has no
 * structured `day_type`). Returns "rest" or "day_trip" when the text clearly
 * reads that way, else null. Arrival/departure are inferred from day position by
 * the caller, so they're not detected here.
 */
export function dayKind(line: string): "rest" | "day_trip" | null {
  const t = (line ?? "").toLowerCase();
  if (/\bday[-\s]?trip\b|\bexcursion\b|\bnearby town\b/.test(t)) return "day_trip";
  if (/\brest day\b|\bfree day\b|\brelax\b|\bleisure\b|\bslow morning\b|\brecover\b|\bdowntime\b|\bspa\b/.test(t))
    return "rest";
  return null;
}

/** Distribute activities across the day so the timeline reads Morning→Evening. */
function labelFor(index: number, total: number, text: string): string {
  const explicit = /\bmorning\b/i.test(text)
    ? "Morning"
    : /\bafternoon\b/i.test(text)
      ? "Afternoon"
      : /\b(evening|night|dinner|sunset)\b/i.test(text)
        ? "Evening"
        : null;
  if (explicit) return explicit;
  if (total <= 1) return "All day";
  const third = index / total;
  if (third < 1 / 3) return "Morning";
  if (third < 2 / 3) return "Afternoon";
  return "Evening";
}

/**
 * Split a day line into activity fragments and classify each. Splits on common
 * separators (·, →, ;, newlines, " - ", sentence breaks) while keeping fragments
 * readable.
 */
export function parseDayActivities(line: string): Activity[] {
  const fragments = (line ?? "")
    .replace(/\r?\n+/g, "; ")
    .split(/\s*[·→;]\s*|\s+-\s+|(?<=[.!?])\s+(?=[A-Z0-9])/)
    .map((f) => f.replace(/^[\s.,;:–-]+|[\s.,;:–-]+$/g, "").trim())
    .filter((f) => f.length > 1);

  const items = fragments.length > 0 ? fragments : [line.trim()].filter(Boolean);
  return items.map((text, i) => ({
    kind: classify(text),
    label: labelFor(i, items.length, text),
    text: text.charAt(0).toUpperCase() + text.slice(1),
  }));
}
