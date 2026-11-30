/**
 * Authentication state (Zustand + persistence).
 *
 * Holds the current user and JWT pair, persisted to localStorage so a refresh
 * keeps the user signed in. `hasHydrated` lets route guards wait until the
 * persisted state has loaded before deciding to redirect (avoids SSR/first-paint
 * flicker and false redirects).
 *
 * Security note: storing tokens in localStorage is pragmatic for this stage; a
 * later sprint can move to httpOnly cookies (the backend is already
 * cookie-ready). Documented in ADRs.
 */

import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

export interface AuthUser {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  profile_image_url: string | null;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

interface AuthState {
  user: AuthUser | null;
  accessToken: string | null;
  refreshToken: string | null;
  hasHydrated: boolean;

  setTokens: (accessToken: string, refreshToken: string) => void;
  setUser: (user: AuthUser | null) => void;
  clear: () => void;
  setHasHydrated: (value: boolean) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      hasHydrated: false,

      setTokens: (accessToken, refreshToken) => set({ accessToken, refreshToken }),
      setUser: (user) => set({ user }),
      clear: () => set({ user: null, accessToken: null, refreshToken: null }),
      setHasHydrated: (value) => set({ hasHydrated: value }),
    }),
    {
      name: "atp-auth",
      storage: createJSONStorage(() => localStorage),
      // Only persist what we need.
      partialize: (state) => ({
        user: state.user,
        accessToken: state.accessToken,
        refreshToken: state.refreshToken,
      }),
      onRehydrateStorage: () => (state) => state?.setHasHydrated(true),
    },
  ),
);
