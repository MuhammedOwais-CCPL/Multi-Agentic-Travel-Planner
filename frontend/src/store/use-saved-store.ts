/**
 * Saved places (Zustand, localStorage-persisted).
 *
 * Holds destinations the user has explicitly saved (via the heart on Explore or
 * the bookmark on the dashboard) so the Saved Places page can list them. This is
 * the user's own real data — nothing is fabricated. Kept client-side because the
 * backend has no "saved places" endpoint yet (a later sprint can promote this to
 * the API without changing the UI contract).
 */

import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

import { savedPlacesApi, type SavedPlaceView } from "@/lib/api";

export interface SavedPlace {
  /** Stable de-dupe key (the lowercased city name). */
  id: string;
  city: string;
  country?: string;
  tagline?: string;
  img: string;
}

interface SavedState {
  places: SavedPlace[];
  /** Guards against SSR/localStorage hydration flicker (see auth store pattern). */
  hasHydrated: boolean;
  setHydrated: (v: boolean) => void;
  toggle: (place: SavedPlace) => void;
  remove: (id: string) => void;
  /** Pull the authoritative list from the backend (when signed in). */
  sync: () => Promise<void>;
  /** Drop all local saves — used on sign-out so the next account starts clean. */
  clear: () => void;
}

export function placeId(city: string): string {
  return city.trim().toLowerCase();
}

function fromView(v: SavedPlaceView): SavedPlace {
  return {
    id: v.slug,
    city: v.city,
    country: v.country ?? undefined,
    tagline: v.tagline ?? undefined,
    img: v.image_url ?? "",
  };
}

export const useSavedStore = create<SavedState>()(
  persist(
    (set, get) => ({
      places: [],
      hasHydrated: false,
      setHydrated: (v) => set({ hasHydrated: v }),
      toggle: (place) => {
        const has = get().places.some((p) => p.id === place.id);
        // Optimistic local update, then write through to the backend (best-effort;
        // localStorage keeps it working offline / when signed out).
        if (has) {
          set((s) => ({ places: s.places.filter((p) => p.id !== place.id) }));
          void savedPlacesApi.remove(place.id).catch(() => {});
        } else {
          set((s) => ({ places: [place, ...s.places] }));
          void savedPlacesApi
            .save({
              city: place.city,
              country: place.country ?? null,
              tagline: place.tagline ?? null,
              image_url: place.img || null,
            })
            .catch(() => {});
        }
      },
      remove: (id) => {
        set((s) => ({ places: s.places.filter((p) => p.id !== id) }));
        void savedPlacesApi.remove(id).catch(() => {});
      },
      sync: async () => {
        try {
          const server = await savedPlacesApi.list();
          // Server is authoritative; merge any local-only saves (offline) on top.
          const serverPlaces = server.map(fromView);
          const serverIds = new Set(serverPlaces.map((p) => p.id));
          const localOnly = get().places.filter((p) => !serverIds.has(p.id));
          set({ places: [...serverPlaces, ...localOnly] });
        } catch {
          /* not signed in / offline — keep the local list */
        }
      },
      clear: () => set({ places: [] }),
    }),
    {
      name: "atp-saved",
      storage: createJSONStorage(() => localStorage),
      partialize: (s) => ({ places: s.places }),
      onRehydrateStorage: () => (state) => state?.setHydrated(true),
    },
  ),
);
