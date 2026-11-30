import { type ReactNode } from "react";

import { AppShell } from "@/components/app/app-shell";

/** All authenticated app routes render inside the premium application shell. */
export default function AppGroupLayout({ children }: { children: ReactNode }) {
  return <AppShell>{children}</AppShell>;
}
