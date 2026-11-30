import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { PageHeader } from "@/components/ui/page-header";

describe("PageHeader", () => {
  it("renders the title, eyebrow, and description", () => {
    render(<PageHeader eyebrow="Your travel" title="My Trips" description="All your trips." />);
    expect(screen.getByRole("heading", { name: "My Trips" })).toBeTruthy();
    expect(screen.queryByText("Your travel")).not.toBeNull();
    expect(screen.queryByText("All your trips.")).not.toBeNull();
  });

  it("renders optional actions", () => {
    render(<PageHeader title="Settings" actions={<button>Save</button>} />);
    expect(screen.getByRole("button", { name: "Save" })).toBeTruthy();
  });
});
