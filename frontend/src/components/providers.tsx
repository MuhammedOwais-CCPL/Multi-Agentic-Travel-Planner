"use client";

/**
 * Global client providers.
 *
 * - ThemeProvider (next-themes): the product is a dark, cinematic experience end
 *   to end (the "Midnight Passport" system), so the theme is forced to dark. This
 *   keeps every surface — cinematic and token-based alike — on the same navy
 *   palette and removes a class of half-dark/half-light bugs.
 * - QueryClientProvider (TanStack Query): server-state cache for future API data
 *   (the auth/me bootstrap and, later, trips/conversations). Sensible defaults
 *   avoid noisy refetching.
 * - TooltipProvider: required once near the root for shadcn tooltips.
 */

import { type ReactNode, useState } from "react";
import { ThemeProvider } from "next-themes";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import { TooltipProvider } from "@/components/ui/tooltip";

export function Providers({ children }: { children: ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60_000,
            retry: 1,
            refetchOnWindowFocus: false,
          },
        },
      }),
  );

  return (
    <ThemeProvider attribute="class" forcedTheme="dark" disableTransitionOnChange>
      <QueryClientProvider client={queryClient}>
        <TooltipProvider>{children}</TooltipProvider>
      </QueryClientProvider>
    </ThemeProvider>
  );
}
