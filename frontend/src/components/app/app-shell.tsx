"use client";

/**
 * Authenticated application shell: protected guard + sidebar + top bar + content.
 *
 * Also bootstraps the current user: if a token survived a reload but the user
 * object isn't in memory yet, it fetches `/auth/me` to repopulate the store.
 */

import { type ReactNode, useEffect } from "react";

import { AppSidebar, MobileSidebar } from "@/components/app/app-sidebar";
import { AppTopbar } from "@/components/app/app-topbar";
import { AuthGuard } from "@/components/auth/auth-guard";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/store/use-auth-store";
import { useSavedStore } from "@/store/use-saved-store";

export function AppShell({
  children,
  utilityPanel,
}: {
  children: ReactNode;
  /** Optional right-hand context panel (future-ready slot, e.g. trip details). */
  utilityPanel?: ReactNode;
}) {
  const accessToken = useAuthStore((s) => s.accessToken);
  const user = useAuthStore((s) => s.user);
  const setUser = useAuthStore((s) => s.setUser);
  const syncSaved = useSavedStore((s) => s.sync);

  useEffect(() => {
    if (accessToken && !user) {
      authApi
        .me()
        .then(setUser)
        .catch(() => {
          /* refresh/guard handles invalid sessions */
        });
    }
  }, [accessToken, user, setUser]);

  // Pull the user's saved places from the backend once signed in (best-effort;
  // localStorage keeps them available offline / before this resolves).
  useEffect(() => {
    if (accessToken) void syncSaved();
  }, [accessToken, syncSaved]);

  return (
    <AuthGuard mode="protected">
      <div className="bg-background text-foreground flex min-h-dvh">
        <AppSidebar />
        <MobileSidebar />
        <div className="flex min-w-0 flex-1 flex-col">
          <AppTopbar />
          {/* -mt-16 slides content up so it sits behind the transparent sticky
            top bar; main's pt-24 keeps normal page content clear of it. The
            dashboard cancels that padding to go full-bleed to the very top. */}
          <div className="relative -mt-16 flex min-h-0 flex-1">
            {/* Wide cap (not max-w-7xl) so cinematic pages fill the area right of
              the sidebar on large screens instead of leaving dead gutters. */}
            <main className="mx-auto w-full max-w-[1800px] flex-1 px-4 pt-24 pb-8 sm:px-6 lg:px-8">
              {children}
            </main>
            {utilityPanel && (
              <aside className="hidden w-80 shrink-0 border-l px-4 py-8 xl:block">
                {utilityPanel}
              </aside>
            )}
          </div>
        </div>
      </div>
    </AuthGuard>
  );
}
