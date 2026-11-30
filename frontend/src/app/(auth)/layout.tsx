import { type ReactNode } from "react";

import { AuthGuard } from "@/components/auth/auth-guard";

/**
 * Layout for the auth route group. Already-authenticated visitors are bounced to
 * the dashboard (mode="guest") so they don't see the login/register screens.
 */
export default function AuthLayout({ children }: { children: ReactNode }) {
  return <AuthGuard mode="guest">{children}</AuthGuard>;
}
