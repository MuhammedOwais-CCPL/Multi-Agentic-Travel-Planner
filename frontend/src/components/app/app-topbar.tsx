"use client";

/**
 * Application top bar: mobile menu trigger, contextual section title, a search
 * affordance, notifications, theme toggle, and the user menu. Sticky and
 * translucent so content scrolls beneath it.
 */

import { useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { Bell, LifeBuoy, LogOut, Menu, Settings, User as UserIcon } from "lucide-react";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { ALL_NAV } from "@/config/navigation";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/store/use-auth-store";
import { usePlannerStore } from "@/store/use-planner-store";
import { useSavedStore } from "@/store/use-saved-store";
import { useUiStore } from "@/store/use-ui-store";

function useSectionTitle(): string {
  const pathname = usePathname();
  const match = ALL_NAV.find(
    (item) => pathname === item.href || pathname.startsWith(`${item.href}/`),
  );
  return match?.label ?? "Dashboard";
}

function initials(name: string): string {
  return name
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

export function AppTopbar() {
  const router = useRouter();
  const title = useSectionTitle();
  const queryClient = useQueryClient();
  const setMobileOpen = useUiStore((s) => s.setMobileSidebarOpen);
  const user = useAuthStore((s) => s.user);
  const clearAuth = useAuthStore((s) => s.clear);
  const clearSaved = useSavedStore((s) => s.clear);
  const resetPlanner = usePlannerStore((s) => s.reset);
  const [signingOut, setSigningOut] = useState(false);

  async function handleLogout() {
    if (signingOut) return;
    setSigningOut(true);
    // Best-effort server logout; we sign out locally no matter what.
    try {
      await authApi.logout();
    } catch {
      /* stateless logout — clearing local tokens is what matters */
    }
    // Wipe every scrap of the previous account so the next sign-in starts clean:
    // tokens (auth), saved places + planner draft (localStorage/in-memory), and
    // all cached server data (trips, memory, budget…). A hard navigation then
    // resets any remaining in-memory state — no data can bleed between accounts.
    clearAuth();
    clearSaved();
    resetPlanner();
    queryClient.clear();
    toast.success("Signed out.");
    // Land on the public home page (top of the funnel), not straight to sign-in.
    window.location.assign("/");
  }

  const displayName = user?.full_name ?? user?.username ?? "Traveler";

  return (
    // Transparent + a top scrim so the title/controls stay legible over any
    // backdrop (e.g. the dashboard's full-bleed photo) without frosting it.
    <header className="sticky top-0 z-30 flex h-16 items-center gap-3 px-4 sm:px-6">
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-gradient-to-b from-[#060b16]/80 to-transparent"
      />
      <Button
        variant="ghost"
        size="icon"
        className="relative text-white hover:bg-white/10 lg:hidden"
        aria-label="Open navigation"
        onClick={() => setMobileOpen(true)}
      >
        <Menu className="size-5" />
      </Button>

      <h1 className="relative text-xl font-semibold text-white sm:text-2xl">{title}</h1>

      <div className="relative ml-auto flex items-center gap-2">
        <button
          type="button"
          aria-label="Help"
          onClick={() => toast("Need a hand? The AI Planner is a great place to start.")}
          className="focus-ring glass grid size-10 place-items-center rounded-xl text-zinc-200 transition-colors hover:text-white"
        >
          <LifeBuoy className="size-5" />
        </button>
        <button
          type="button"
          aria-label="Notifications"
          onClick={() => toast("No new notifications.")}
          className="focus-ring glass relative grid size-10 place-items-center rounded-xl text-zinc-200 transition-colors hover:text-white"
        >
          <Bell className="size-5" />
          <span className="bg-gold absolute top-2 right-2.5 size-1.5 rounded-full" />
        </button>

        <DropdownMenu>
          <DropdownMenuTrigger
            render={
              <button
                aria-label="User menu"
                className="focus-visible:ring-ring ml-1 rounded-full outline-none focus-visible:ring-2"
              >
                <Avatar className="size-10 ring-2 ring-white/20">
                  <AvatarFallback className="from-gold to-emerald bg-gradient-to-br text-xs font-semibold text-[#060b16]">
                    {initials(displayName)}
                  </AvatarFallback>
                </Avatar>
              </button>
            }
          />
          <DropdownMenuContent align="end" className="w-56">
            <DropdownMenuLabel>
              <div className="flex flex-col">
                <span className="truncate text-sm font-medium">{displayName}</span>
                {user?.email && (
                  <span className="text-muted-foreground truncate text-xs">{user.email}</span>
                )}
              </div>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => router.push("/profile")}>
              <UserIcon className="size-4" />
              Profile
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => router.push("/settings")}>
              <Settings className="size-4" />
              Settings
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={handleLogout} variant="destructive">
              <LogOut className="size-4" />
              Sign out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
