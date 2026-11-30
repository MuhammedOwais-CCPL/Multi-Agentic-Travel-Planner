import { describe, expect, it } from "vitest";

import { destinationCode, sceneFor } from "@/lib/scene";

describe("sceneFor", () => {
  it("maps known destinations to their scene", () => {
    expect(sceneFor("Kyoto, Japan")).toContain("japan-blossom");
    expect(sceneFor("Reykjavik")).toContain("aurora");
    expect(sceneFor("Santorini, Greece")).toContain("santorini");
    expect(sceneFor("Dubai")).toContain("dubai-night");
  });

  it("falls back to a default scene for unknown input", () => {
    expect(sceneFor("somewhere unmapped")).toContain("tokyo-night");
    expect(sceneFor(undefined)).toContain("tokyo-night");
  });
});

describe("destinationCode", () => {
  it("derives a 3-letter uppercase code", () => {
    expect(destinationCode("Kyoto")).toBe("KYO");
    expect(destinationCode("Lisbon")).toBe("LIS");
  });

  it("handles missing input", () => {
    expect(destinationCode(undefined)).toBe("WLD");
    expect(destinationCode("")).toBe("WLD");
  });
});
