"use client";

import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { BadgeCheck, CircleSlash, LogOut } from "lucide-react";
import { toast } from "sonner";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/store/use-auth-store";
import { usePlannerStore } from "@/store/use-planner-store";
import { useSavedStore } from "@/store/use-saved-store";

function initials(name: string): string {
  return name
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

export default function ProfilePage() {
  const user = useAuthStore((s) => s.user);
  const displayName = user?.full_name ?? user?.username ?? "Traveler";

  const queryClient = useQueryClient();
  const clearAuth = useAuthStore((s) => s.clear);
  const clearSaved = useSavedStore((s) => s.clear);
  const resetPlanner = usePlannerStore((s) => s.reset);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [signingOut, setSigningOut] = useState(false);

  async function handleSignOut() {
    if (signingOut) return;
    setSigningOut(true);
    // Best-effort server logout; we sign out locally no matter what.
    try {
      await authApi.logout();
    } catch {
      /* stateless logout — clearing local tokens is what matters */
    }
    // Wipe every scrap of the previous account so the next sign-in starts clean:
    // tokens, saved places + planner draft, and all cached server data. A hard
    // navigation then resets any remaining in-memory state.
    clearAuth();
    clearSaved();
    resetPlanner();
    queryClient.clear();
    toast.success("Signed out.");
    // Land on the public home page so the next visit starts from the top of the
    // funnel (explore the product, then sign in / create an account).
    window.location.assign("/");
  }

  const rows = [
    { label: "Username", value: user?.username ?? "—" },
    { label: "Email", value: user?.email ?? "—" },
    {
      label: "Member since",
      value: user?.created_at ? new Date(user.created_at).toLocaleDateString() : "—",
    },
  ];

  return (
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/dubai-night.jpg)" }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/60 via-[#060b16]/82 to-[#060b16]/97"
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-r from-[#060b16]/55 via-transparent to-transparent"
      />

      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        {/* Header */}
        <div>
          <p className="text-[1.075rem] font-medium tracking-[0.25em] text-zinc-300 uppercase drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)]">
            Account
          </p>
          <h1 className="mt-1 text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
            Profile
          </h1>
          <p className="mt-2 text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
            Your account details.
          </p>
        </div>

        <div className="mt-8 max-w-3xl space-y-4">
          <div className="glass-panel overflow-hidden rounded-3xl">
            <div className="flex items-center gap-4 border-b border-white/10 p-6">
              <Avatar className="size-16 ring-2 ring-white/15">
                <AvatarFallback className="from-teal to-violet bg-gradient-to-br text-xl font-semibold text-white">
                  {initials(displayName)}
                </AvatarFallback>
              </Avatar>
              <div>
                <h2 className="text-2xl font-semibold text-white">{displayName}</h2>
                <div className="mt-1.5">
                  {user?.is_verified ? (
                    <Badge className="border-emerald/30 bg-emerald/15 text-emerald gap-1.5 ring-1 ring-inset ring-emerald/25">
                      <BadgeCheck className="size-4" />
                      Verified
                    </Badge>
                  ) : (
                    <Badge className="gap-1.5 bg-white/10 text-zinc-300 ring-1 ring-inset ring-white/15">
                      <CircleSlash className="size-4" />
                      Not verified
                    </Badge>
                  )}
                </div>
              </div>
            </div>
            <dl className="divide-y divide-white/10">
              {rows.map((r) => (
                <div key={r.label} className="flex items-center justify-between px-6 py-4">
                  <dt className="text-base text-zinc-400">{r.label}</dt>
                  <dd className="text-base font-medium text-white">{r.value}</dd>
                </div>
              ))}
            </dl>

            {/* Account actions */}
            <div className="flex items-center justify-between gap-4 border-t border-white/10 p-6">
              <div>
                <p className="text-base font-medium text-white">Sign out</p>
                <p className="text-sm text-zinc-400">End your session on this device.</p>
              </div>
              <Button
                variant="outline"
                onClick={() => setConfirmOpen(true)}
                className="h-11 gap-2 border-rose-400/30 px-5 text-base text-rose-200 hover:bg-rose-500/15 hover:text-rose-100"
              >
                <LogOut className="size-5" />
                Sign out
              </Button>
            </div>
          </div>
          <p className="text-sm text-zinc-400">Profile editing arrives in a later sprint.</p>
        </div>
      </div>

      <ConfirmDialog
        open={confirmOpen}
        onOpenChange={setConfirmOpen}
        title="Sign out?"
        description="You'll need to sign in again to plan trips and view your saved data on this device."
        confirmLabel="Sign out"
        loading={signingOut}
        destructive={false}
        onConfirm={handleSignOut}
      />
    </div>
  );
}
