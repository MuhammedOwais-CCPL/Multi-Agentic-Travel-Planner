/** Shared display formatters (single source of truth for date/number strings). */

/**
 * Short, locale-aware date like "Sep 12" — used for trip date ranges across the
 * Trips and Itineraries pages. Returns null for a missing/empty date so callers
 * can render a fallback ("Dates TBD").
 */
export function fmtShortDate(d: string | null | undefined): string | null {
  return d ? new Date(d).toLocaleDateString(undefined, { month: "short", day: "numeric" }) : null;
}
