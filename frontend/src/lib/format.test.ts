import { describe, expect, it } from "vitest";

import { fmtShortDate } from "@/lib/format";

describe("fmtShortDate", () => {
  it("formats an ISO date as a short month/day", () => {
    // Parsed as UTC midnight; assert the parts rather than a locale-exact string.
    const out = fmtShortDate("2026-09-12");
    expect(out).toContain("12");
    expect(out).toMatch(/sep/i);
  });

  it("returns null for missing/empty input", () => {
    expect(fmtShortDate(null)).toBeNull();
    expect(fmtShortDate(undefined)).toBeNull();
    expect(fmtShortDate("")).toBeNull();
  });
});
