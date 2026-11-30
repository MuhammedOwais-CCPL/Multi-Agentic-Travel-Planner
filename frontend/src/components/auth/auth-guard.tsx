"use client";

/**
 * Client-side route guard.
 *
 * - mode="protected": redirects unauthenticated users to /login.
 * - mode="guest": redirects already-authenticated users to /dashboard.
 *
 * Waits for the persisted auth store to hydrate before deciding, so a logged-in
 * user isn't briefly bounced to /login on a hard refresh.
 */

import { type ReactNode, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Loader2 } from "lucide-react";

import { useAuthStore } from "@/store/use-auth-store";

function FullScreenLoader() {
  return (
    <div className="flex min-h-dvh items-center justify-center" role="status" aria-label="Loading">
      <Loader2 className="size-6 animate-spin text-zinc-400" />
    </div>
  );
}

export function AuthGuard({
  children,
  mode,
}: {
  children: ReactNode;
  mode: "protected" | "guest";
}) {
  const router = useRouter();
  const hasHydrated = useAuthStore((s) => s.hasHydrated);
  const isAuthed = useAuthStore((s) => Boolean(s.accessToken));

  useEffect(() => {
    if (!hasHydrated) return;
    if (mode === "protected" && !isAuthed) router.replace("/login");
    if (mode === "guest" && isAuthed) router.replace("/dashboard");
  }, [hasHydrated, isAuthed, mode, router]);

  // Block rendering until we know the auth state (and during redirects).
  if (!hasHydrated) return <FullScreenLoader />;
  if (mode === "protected" && !isAuthed) return <FullScreenLoader />;
  if (mode === "guest" && isAuthed) return <FullScreenLoader />;

  return <>{children}</>;
}
