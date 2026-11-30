/**
 * AI Planner run session (Zustand, in-memory).
 *
 * Holds everything about the current/last planning run — the prompt, the live
 * execution events, the finished result, and clarification answers — OUTSIDE the
 * page component. Because the store lives at module scope (and the streaming
 * action runs here, not in the component), a run keeps going and its progress is
 * preserved when the user navigates to another page and back. No hard refresh,
 * no lost progress.
 *
 * Deliberately not localStorage-persisted: a half-finished SSE stream can't be
 * resumed across a full browser reload, and the result is large. It survives
 * client-side navigation, which is what "don't lose my progress" needs.
 */

import { create } from "zustand";
import { toast } from "sonner";

import {
  ApiError,
  type ExecutionEvent,
  type PlanRequestPayload,
  type PlanRun,
  streamPlan,
} from "@/lib/api";

const INTEREST_KEYWORDS = ["food", "art", "beach", "nature", "history", "nightlife"] as const;

interface PlannerState {
  message: string;
  running: boolean;
  events: ExecutionEvent[];
  run: PlanRun | null;
  saving: boolean;
  saved: boolean;
  /** Clarification answers keyed by question field. */
  answers: Record<string, string>;
  /** Structured overrides accumulated across clarification rounds / expansions. */
  extras: Partial<PlanRequestPayload>;
  /** The ?q value already auto-launched, so returning to the page won't re-run. */
  startedQuery: string | null;
  /** Guards the one-time post-completion side effects (invalidate/toast). */
  autoSaved: boolean;

  setMessage: (v: string) => void;
  setAnswers: (updater: (prev: Record<string, string>) => Record<string, string>) => void;
  clearAnswers: () => void;
  setSaving: (v: boolean) => void;
  setSaved: (v: boolean) => void;
  setAutoSaved: (v: boolean) => void;
  setStartedQuery: (v: string) => void;
  runPlan: (text: string, overrides?: Partial<PlanRequestPayload>) => Promise<void>;
  reset: () => void;
}

export const usePlannerStore = create<PlannerState>((set, get) => ({
  message: "",
  running: false,
  events: [],
  run: null,
  saving: false,
  saved: false,
  answers: {},
  extras: {},
  startedQuery: null,
  autoSaved: false,

  setMessage: (v) => set({ message: v }),
  setAnswers: (updater) => set((s) => ({ answers: updater(s.answers) })),
  clearAnswers: () => set({ answers: {} }),
  setSaving: (v) => set({ saving: v }),
  setSaved: (v) => set({ saved: v }),
  setAutoSaved: (v) => set({ autoSaved: v }),
  setStartedQuery: (v) => set({ startedQuery: v }),

  runPlan: async (text, overrides = {}) => {
    if (!text || get().running) return;
    const extras = { ...get().extras, ...overrides };
    set({
      message: text,
      running: true,
      events: [],
      run: null,
      saved: false,
      autoSaved: false,
      extras,
    });
    try {
      const interests = INTEREST_KEYWORDS.filter((k) => text.toLowerCase().includes(k));
      const final = await streamPlan({ message: text, interests, ...extras }, (ev) =>
        set((s) => ({ events: [...s.events, ev] })),
      );
      set({ run: final });
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : "Planning failed. Please try again.");
    } finally {
      set({ running: false });
    }
  },

  reset: () =>
    set({
      message: "",
      running: false,
      events: [],
      run: null,
      saving: false,
      saved: false,
      answers: {},
      extras: {},
      startedQuery: null,
      autoSaved: false,
    }),
}));
