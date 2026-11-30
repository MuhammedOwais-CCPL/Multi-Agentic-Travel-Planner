"use client";

/**
 * AI Planner — Mission Control, matching the reference exactly: a full-bleed
 * mountain backdrop, the "AI Planner" header + subtitle, the agent cards grid
 * (3 + 4, plus a full-width Itinerary Planner card) with icon / status / progress, the status bar (AI Agents Active · Live ·
 * Accuracy · Estimated Time), and the "Building your dream trip…" globe panel.
 *
 * Planning is launched from the Dashboard search (arrives here as ?q=… and runs
 * live); the agent cards reflect the real stream when a run is in progress, and
 * the finished itinerary + trip data reveal below.
 */

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  Bookmark,
  CalendarDays,
  Check,
  ClipboardList,
  CloudSun,
  Compass,
  ExternalLink,
  Hotel,
  Image as ImageIcon,
  Loader2,
  Plane,
  ShieldCheck,
  Sparkles,
  Star,
  TrainFront,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { motion } from "framer-motion";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { AmbientFX } from "@/components/app/ambient-fx";
import { DayTypeBadge } from "@/components/app/day-type-badge";
import { ItineraryStamps } from "@/components/app/itinerary-stamps";
import { OrbitGlobe } from "@/components/app/orbit-globe";
import { Button } from "@/components/ui/button";
import {
  ApiError,
  type ConversionResult,
  type FlightOption,
  type HotelOption,
  type ItineraryOutlineView,
  type PlaceOption,
  type PlanRequestPayload,
  type SearchEnvelope,
  type WeatherReport,
  tripsApi,
} from "@/lib/api";
import { sceneFor } from "@/lib/scene";
import { usePlannerStore } from "@/store/use-planner-store";

type Status = "running" | "completed" | "failed";

interface AgentDef {
  key: string;
  label: string;
  desc: string;
  pct: number;
  icon: LucideIcon;
  tint: string;
}

// Exactly the cards from the reference (order + copy + accent colors).
const ROW_TOP: AgentDef[] = [
  {
    key: "flight",
    label: "Flight Agent",
    desc: "Searching best flights...",
    pct: 76,
    icon: Plane,
    tint: "text-violet-400",
  },
  {
    key: "hotel",
    label: "Hotel Agent",
    desc: "Finding perfect stays...",
    pct: 64,
    icon: ClipboardList,
    tint: "text-zinc-200",
  },
  {
    key: "restaurant",
    label: "Food Agent",
    desc: "Discovering local cuisine...",
    pct: 82,
    icon: UtensilsCrossed,
    tint: "text-orange-400",
  },
];
// The itinerary planner runs alongside the specialists but finishes last — it
// writes the day-by-day plan from their findings. Its own card keeps the screen
// honest while it works, instead of sitting at "7/7 · 100%" looking frozen.
const ITINERARY_AGENT: AgentDef = {
  key: "planner",
  label: "Itinerary Planner",
  desc: "Writing your day-by-day plan... (can take up to a minute)",
  pct: 0,
  icon: CalendarDays,
  tint: "text-fuchsia-400",
};
const ROW_BOTTOM: AgentDef[] = [
  {
    key: "destination",
    label: "Local Guide",
    desc: "Curating experiences...",
    pct: 58,
    icon: Compass,
    tint: "text-emerald-400",
  },
  {
    key: "weather",
    label: "Weather Agent",
    desc: "Analyzing weather...",
    pct: 90,
    icon: CloudSun,
    tint: "text-sky-400",
  },
  {
    key: "budget",
    label: "Budget Agent",
    desc: "Optimizing budget...",
    pct: 71,
    icon: Wallet,
    tint: "text-amber-400",
  },
  {
    key: "transport",
    label: "Transport Agent",
    desc: "Planning transport...",
    pct: 63,
    icon: TrainFront,
    tint: "text-cyan-400",
  },
];

// One-tap example prompts to fill the planner box.
const QUICK_IDEAS = [
  "5 days in Paris for art and food, mid-range budget",
  "A week in Bali on a budget, beaches and nature",
  "10 days in Japan in October, history and photography",
  "Long weekend in Rome, food and ancient sites",
];

/** Pull a trip length (in days) out of the free-text prompt, if the user gave one. */
function parseDurationDays(msg: string): number | null {
  const m = msg.toLowerCase();
  const days = m.match(/(\d+)\s*(?:day|night)s?/);
  if (days) return Math.max(1, parseInt(days[1], 10));
  const weeks = m.match(/(\d+)\s*weeks?/);
  if (weeks) return parseInt(weeks[1], 10) * 7;
  if (/\bfortnight\b/.test(m)) return 14;
  if (/\bweekend\b/.test(m)) return 3;
  if (/\bweek\b/.test(m)) return 7;
  return null;
}

/** A concrete example date range that spans the parsed trip length (~a month out). */
function exampleDateRange(days: number | null): string {
  const start = new Date();
  start.setDate(start.getDate() + 30);
  const fmt = (d: Date) => d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
  if (!days || days <= 1) return `e.g. ${fmt(start)}`;
  const end = new Date(start);
  end.setDate(end.getDate() + days - 1);
  return `e.g. ${fmt(start)} – ${fmt(end)} (${days} days)`;
}

/** True for a clarifying question that's really asking about travel dates. */
function isDateQuestion(field: string, question: string): boolean {
  return /date|travel|when|depart|start|arriv/i.test(`${field} ${question}`);
}

/** mm:ss for a duration in ms (or a dash when unknown). */
function fmtElapsed(ms: number | null): string {
  if (ms == null) return "—";
  const s = Math.floor(ms / 1000);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

function SourceBadge({ isLive }: { isLive: boolean }) {
  return (
    <span
      className={`rounded-full px-1.5 py-0.5 text-[18px] font-medium ${
        isLive ? "bg-emerald/15 text-emerald" : "bg-white/10 text-zinc-400"
      }`}
    >
      {isLive ? "Live" : "Estimated"}
    </span>
  );
}

function RecommendationNote({ reason }: { reason?: string | null }) {
  if (!reason) return null;
  return (
    <div className="mb-3 rounded-xl border border-gold/25 bg-gold/5 p-3">
      <div className="mb-1 flex items-center gap-1.5">
        <Sparkles className="text-gold size-3.5" />
        <span className="text-gold text-[1.2rem] font-semibold tracking-wide uppercase">
          Why I picked this
        </span>
      </div>
      <p className="text-sm leading-relaxed text-zinc-200">{reason}</p>
    </div>
  );
}

function TripSection({
  icon,
  title,
  isLive,
  note,
  empty,
  lead,
  children,
}: {
  icon: React.ReactNode;
  title: string;
  isLive: boolean;
  note?: string | null;
  empty: boolean;
  lead?: React.ReactNode;
  children: React.ReactNode;
}) {
  return (
    <section className="glass-panel rounded-2xl p-4">
      <div className="mb-2 flex items-center gap-2">
        {icon}
        <span className="text-base font-medium text-white">{title}</span>
        <SourceBadge isLive={isLive} />
      </div>
      {lead}
      {empty ? (
        <p className="text-sm text-zinc-400">No options found.</p>
      ) : (
        <ul className="space-y-2">{children}</ul>
      )}
      {note && <p className="mt-2 text-[19px] text-zinc-500">{note}</p>}
    </section>
  );
}

function BookLink({ href, label }: { href?: string | null; label: string }) {
  if (!href) return null;
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="text-cyan inline-flex items-center gap-0.5 text-sm font-medium hover:underline"
    >
      {label}
      <ExternalLink className="size-3" />
    </a>
  );
}

/** A prominent photo card for a recommended place (attraction or restaurant). */
function PlacePhotoCard({
  name,
  image,
  rating,
  meta,
  href,
  hrefLabel,
}: {
  name: string;
  image?: string | null;
  rating?: number | null;
  meta?: string | null;
  href?: string | null;
  hrefLabel: string;
}) {
  return (
    <div className="group relative overflow-hidden rounded-2xl border border-white/10 bg-white/5">
      <div className="relative h-40 w-full overflow-hidden">
        {image ? (
          <div
            className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
            style={{ backgroundImage: `url(${image})` }}
          />
        ) : (
          <div className="from-cyan/20 to-emerald/20 absolute inset-0 grid place-items-center bg-gradient-to-br">
            <ImageIcon className="size-7 text-white/40" />
          </div>
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/20 to-transparent" />
        {rating != null && (
          <span className="glass absolute top-2 right-2 inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-sm font-medium text-white">
            <Star className="size-3 fill-current text-amber-300" /> {rating}
          </span>
        )}
        <div className="absolute inset-x-0 bottom-0 p-3">
          <p className="truncate text-base font-semibold text-white">{name}</p>
          {meta && <p className="truncate text-sm text-zinc-300">{meta}</p>}
        </div>
      </div>
      {href && (
        <div className="p-2.5">
          <BookLink href={href} label={hrefLabel} />
        </div>
      )}
    </div>
  );
}

function AgentCard({ def, status }: { def: AgentDef; status: Status | "idle" }) {
  const done = status === "completed";
  const failed = status === "failed";
  const working = status === "running";

  // Honest progress — no fake numbers. The backend runs each agent atomically
  // (it doesn't stream sub-steps), so an agent is genuinely either waiting (0%),
  // actively working (indeterminate), or finished (100%). The live signal is the
  // real status from the event stream, not a timer.
  const pct = done || failed ? 100 : 0;
  const statusLabel = done
    ? "Completed"
    : failed
      ? "Couldn’t complete"
      : working
        ? def.desc
        : "Waiting to start";

  return (
    <div className="glass-panel group relative overflow-hidden rounded-2xl p-4 transition-transform duration-300 hover:-translate-y-1">
      {/* Soft colored aura that intensifies while the agent works. */}
      <span
        aria-hidden
        className={`pointer-events-none absolute -top-10 -right-10 size-28 rounded-full blur-2xl ${def.tint} bg-current transition-opacity duration-500 ${
          working ? "animate-glow opacity-25" : "opacity-[0.06] group-hover:opacity-15"
        }`}
      />
      <div className="relative flex items-start justify-between">
        <span
          className={`relative grid size-11 place-items-center rounded-xl bg-gradient-to-br from-white/15 to-white/5 ring-1 ring-white/15 ${def.tint} ${
            working || done ? "" : "opacity-70"
          }`}
        >
          {/* Glow halo behind the icon — only lights up when active/done. */}
          <span
            aria-hidden
            className={`absolute inset-0 rounded-xl bg-current blur-md transition-opacity ${
              working ? "animate-glow opacity-25" : done ? "opacity-20" : "opacity-0"
            }`}
          />
          <def.icon
            className={`relative size-5 ${working || done ? "drop-shadow-[0_0_10px_currentColor]" : ""}`}
          />
        </span>
        {done ? (
          <Check className="text-emerald size-4" />
        ) : failed ? (
          <AlertTriangle className="size-4 text-rose-400" />
        ) : working ? (
          <span className="flex gap-1">
            {[0, 1, 2].map((i) => (
              <span
                key={i}
                className={`size-1 [animation:glowpulse_1.3s_ease-in-out_infinite] rounded-full bg-current opacity-60 ${def.tint}`}
                style={{ animationDelay: `${i * 0.16}s` }}
              />
            ))}
          </span>
        ) : (
          <span className="text-[1.1rem] font-medium tracking-wide text-zinc-500 uppercase">
            Ready
          </span>
        )}
      </div>
      <p className="relative mt-3 text-[1.45rem] font-semibold text-white">{def.label}</p>
      <p className="relative mt-0.5 truncate text-sm text-zinc-400">{statusLabel}</p>
      <div className="relative mt-3 flex items-center gap-2">
        <span className="block h-1.5 flex-1 overflow-hidden rounded-full bg-white/10">
          {working ? (
            // Indeterminate: a segment slides while the agent actually works —
            // honest that it's in progress without inventing a percentage.
            <span
              aria-hidden
              className="block h-full w-1/3 rounded-full bg-gradient-to-r from-cyan-400 to-violet-500 shadow-[0_0_12px_rgba(56,189,248,0.6)] [animation:progressslide_1.2s_ease-in-out_infinite]"
            />
          ) : (
            <span
              className={`block h-full rounded-full transition-[width] duration-700 ${
                failed
                  ? "bg-rose-500"
                  : "bg-gradient-to-r from-cyan-400 to-violet-500 shadow-[0_0_12px_rgba(56,189,248,0.6)]"
              }`}
              style={{ width: `${pct}%` }}
            />
          )}
        </span>
        <span className="tabular text-sm font-medium text-zinc-300">
          {working ? "Working…" : failed ? "—" : `${pct}%`}
        </span>
      </div>
    </div>
  );
}

export default function AiPlannerPage() {
  // The run session lives in a module-level store, so planning progress (and the
  // finished plan) survive navigating to another page and back — no lost work.
  const message = usePlannerStore((s) => s.message);
  const running = usePlannerStore((s) => s.running);
  const events = usePlannerStore((s) => s.events);
  const run = usePlannerStore((s) => s.run);
  const saving = usePlannerStore((s) => s.saving);
  const saved = usePlannerStore((s) => s.saved);
  const answers = usePlannerStore((s) => s.answers);
  const startedQuery = usePlannerStore((s) => s.startedQuery);
  const autoSaved = usePlannerStore((s) => s.autoSaved);
  const setMessage = usePlannerStore((s) => s.setMessage);
  const setAnswers = usePlannerStore((s) => s.setAnswers);
  const clearAnswers = usePlannerStore((s) => s.clearAnswers);
  const setSaving = usePlannerStore((s) => s.setSaving);
  const setSaved = usePlannerStore((s) => s.setSaved);
  const setAutoSaved = usePlannerStore((s) => s.setAutoSaved);
  const setStartedQuery = usePlannerStore((s) => s.setStartedQuery);
  const runPlan = usePlannerStore((s) => s.runPlan);
  const queryClient = useQueryClient();

  // Auto-launch a plan when arriving from the dashboard search (?q=…), but only
  // once per query — returning to this page keeps the existing run intact.
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const q = params.get("q");
    if (!q || q === startedQuery) return;
    // `assume=1` (e.g. from Explore's "Plan a trip") produces a full sample plan
    // right away with sensible defaults, instead of stopping to ask questions.
    // `dest` carries the chosen city as a structured field so the plan is
    // guaranteed to specialize to it rather than relying on free-text parsing.
    const assume = params.get("assume") === "1";
    const dest = params.get("dest") ?? undefined;
    const overrides: Partial<PlanRequestPayload> = {};
    if (assume) overrides.allow_assumptions = true;
    if (dest) overrides.destination = dest;
    setStartedQuery(q);
    const t = setTimeout(
      () => void runPlan(q, Object.keys(overrides).length ? overrides : undefined),
      0,
    );
    return () => clearTimeout(t);
  }, [runPlan, startedQuery, setStartedQuery]);

  const statusByAgent = useMemo(() => {
    const map = new Map<string, Status>();
    if (run) {
      for (const a of Object.values(run.result.agents)) {
        map.set(a.agent, a.status === "failed" ? "failed" : "completed");
      }
      return map;
    }
    for (const ev of events) {
      if (!ev.agent || ev.agent === "supervisor") continue;
      if (ev.type === "agent_started") map.set(ev.agent, "running");
      if (ev.type === "agent_completed") map.set(ev.agent, "completed");
      if (ev.type === "agent_failed") map.set(ev.agent, "failed");
    }
    return map;
  }, [events, run]);

  function statusFor(key: string): Status | "idle" {
    return statusByAgent.get(key) ?? (running ? "running" : "idle");
  }

  const budget = run?.result.agents.budget?.data?.estimate as
    { currency: string; total: number; breakdown: Record<string, number> } | undefined;
  const budgetAssumption = run?.result.agents.budget?.data?.assumption as string | null | undefined;
  const converted = run?.result.agents.budget?.data?.converted as ConversionResult | undefined;
  // Cost + breakdown already in the traveler's currency, and their stated budget.
  const budgetDisplay = run?.result.agents.budget?.data?.display as
    | { currency: string; total: number; breakdown: Record<string, number>; is_live: boolean }
    | undefined;
  const userBudget = run?.result.agents.budget?.data?.budget as number | null | undefined;
  const flights = run?.result.agents.flight?.data?.flights as
    SearchEnvelope<FlightOption> | undefined;
  const flightPick = run?.result.agents.flight?.data?.recommendation as
    { reason: string } | null | undefined;
  const hotels = run?.result.agents.hotel?.data?.hotels as SearchEnvelope<HotelOption> | undefined;
  const hotelPick = run?.result.agents.hotel?.data?.recommendation as
    { reason: string } | null | undefined;
  const restaurants = run?.result.agents.restaurant?.data?.restaurants as
    SearchEnvelope<PlaceOption> | undefined;
  const attractions = run?.result.agents.destination?.data?.attractions as
    SearchEnvelope<PlaceOption> | undefined;
  const weather = run?.result.agents.weather?.data?.weather as WeatherReport | undefined;
  const transport = run?.result.agents.transport?.data?.transport as
    { summary: string; modes: string[]; tips: string[] } | undefined;
  const outline = run?.result.agents.planner?.data?.outline as ItineraryOutlineView | undefined;
  const health = run?.result.health as { score: number } | undefined;
  const destination = flights?.options?.[0]?.destination ?? undefined;
  const scene = run ? sceneFor(destination ?? message) : undefined;
  const needsClarification = run?.result.status === "needs_clarification";
  const questions = run?.result.questions ?? [];

  const specialistKeys = [...ROW_TOP, ...ROW_BOTTOM].map((a) => a.key);
  const allKeys = [...specialistKeys, ITINERARY_AGENT.key];
  const doneCount = allKeys.filter((k) => statusByAgent.get(k) === "completed").length;
  // Real, live overall progress: the share of agents that have actually finished.
  const overallPct = allKeys.length ? Math.round((doneCount / allKeys.length) * 100) : 0;
  // The specialists finish in seconds; the itinerary planner keeps writing the
  // day-by-day plan afterwards. Reflect that phase in the globe panel too.
  const writingItinerary =
    running &&
    specialistKeys.every((k) => statusByAgent.get(k) === "completed") &&
    statusByAgent.get(ITINERARY_AGENT.key) !== "completed";

  // Live "elapsed" clock — ticks while a run is in flight, freezes at the real
  // total once it finishes (both derived from the event stream's timestamps).
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    if (!running) return;
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, [running]);
  const startTs = events[0]?.timestamp ? new Date(events[0].timestamp).getTime() : null;
  const lastTs = events.length
    ? new Date(events[events.length - 1].timestamp).getTime()
    : null;
  const endTs = running ? now : lastTs;
  const elapsedMs = startTs != null && endTs != null ? Math.max(0, endTs - startTs) : null;

  // Example travel-date range that reflects the length the traveller asked for.
  const durationDays = useMemo(() => parseDurationDays(message), [message]);

  const saveTrip = useCallback(
    async (auto: boolean) => {
      if (!run || run.result.status !== "complete" || saving || saved) return;
      setSaving(true);
      try {
        const detailed = outline?.detailed ?? [];
        const departure = detailed[0]?.date ?? null;
        const arrival = detailed.length ? (detailed[detailed.length - 1]?.date ?? null) : null;
        await tripsApi.create({
          destination: destination || run.result.headline || "My trip",
          origin: flights?.options?.[0]?.origin ?? null,
          departure_date: departure,
          return_date: arrival,
          // Budget vs cost, both in the traveler's currency (see budget agent).
          total_budget: userBudget ?? budgetDisplay?.total ?? budget?.total ?? null,
          estimated_cost: budgetDisplay?.total ?? converted?.converted ?? budget?.total ?? null,
          currency: budgetDisplay?.currency ?? budget?.currency ?? "USD",
          planning_status: "planned",
          summary: `${run.result.headline}. ${run.result.message}`.trim(),
          itinerary: outline?.days ?? [],
          detailed_itinerary: detailed,
          budget_breakdown: budgetDisplay?.breakdown ?? budget?.breakdown ?? {},
          recommendations: {
            ...(flights ? { flights } : {}),
            ...(flightPick ? { flight_pick: flightPick } : {}),
            ...(hotels ? { hotels } : {}),
            ...(hotelPick ? { hotel_pick: hotelPick } : {}),
            ...(restaurants ? { restaurants } : {}),
            ...(attractions ? { attractions } : {}),
            ...(transport ? { transport } : {}),
            ...(weather ? { weather } : {}),
          },
        });
        setSaved(true);
        toast.success(
          auto ? "Trip saved to My Trips & Itineraries." : "Trip saved to My Trips.",
        );
      } catch (err) {
        if (!auto) {
          toast.error(err instanceof ApiError ? err.message : "Could not save trip.");
        }
      } finally {
        // Always refetch: the trip is also persisted server-side when the plan
        // completes, so My Trips / Itineraries should refresh even if this
        // (idempotent) client save didn't run or failed.
        void queryClient.invalidateQueries({ queryKey: ["trips"] });
        setSaving(false);
      }
    },
    [
      run,
      saving,
      saved,
      outline,
      destination,
      flights,
      flightPick,
      hotels,
      hotelPick,
      restaurants,
      attractions,
      transport,
      weather,
      budget,
      converted,
      budgetDisplay,
      userBudget,
      queryClient,
      setSaving,
      setSaved,
    ],
  );

  // Auto-save a completed plan so it persists on My Trips / Itineraries and
  // survives a refresh — no manual click needed. Runs once per plan (the guard
  // lives in the store, so it won't re-fire when navigating back to this page).
  useEffect(() => {
    if (run?.result.status === "complete" && !autoSaved) {
      setAutoSaved(true);
      void saveTrip(true);
    }
  }, [run, autoSaved, setAutoSaved, saveTrip]);

  // Answer the clarifying questions, then re-run with the details filled in.
  function submitClarification() {
    const overrides: Partial<PlanRequestPayload> = { allow_assumptions: true };
    if (answers.destination) overrides.destination = answers.destination;
    if (answers.origin) overrides.origin = answers.origin;
    if (answers.budget) {
      const b = answers.budget.toLowerCase();
      if (["budget", "mid-range", "luxury"].includes(b)) overrides.budget_tier = b;
      else {
        const n = parseFloat(answers.budget.replace(/[^0-9.]/g, ""));
        if (n) overrides.budget = n;
      }
    }
    if (answers.dates) {
      const n = parseInt(answers.dates, 10);
      if (n) overrides.duration_days = n;
    }
    // Currency: accept a 3-letter code (chip or typed) as a structured override.
    if (answers.currency) {
      const cur = answers.currency.trim().toUpperCase();
      if (/^[A-Z]{3}$/.test(cur)) overrides.currency = cur;
    }
    // Preferences confirmation: "No" → plan fresh (don't apply remembered prefs).
    if (answers.preferences) {
      overrides.use_preferences = !answers.preferences.toLowerCase().startsWith("no");
    }
    // Structured answers become overrides — NOT echoed back into the prompt,
    // which would re-introduce e.g. an invalid currency token and loop.
    const structured = new Set([
      "destination",
      "origin",
      "budget",
      "dates",
      "currency",
      "preferences",
    ]);
    const extra = Object.entries(answers)
      .filter(([k, v]) => v.trim() && !structured.has(k))
      .map(([k, v]) => `${k}: ${v}`)
      .join("; ");
    const combined = extra ? `${message}. ${extra}` : message;
    clearAnswers();
    void runPlan(combined, overrides);
  }

  // Progressive disclosure: reveal detailed days for the next block.
  function expandItinerary() {
    if (!outline) return;
    void runPlan(message, {
      detail_days: Math.min(outline.total_days, outline.detailed_through + 10),
      allow_assumptions: true,
    });
  }

  return (
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      {/* Cinematic mountain backdrop (the default before a destination is known). */}
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/mountains.jpg)" }}
      />
      {/* Once the plan resolves a destination, its own photo (Eiffel Tower for
        Paris, temple blossoms for Japan, …) crossfades in to fill the screen. */}
      {scene && (
        <motion.div
          key={scene}
          aria-hidden
          initial={{ opacity: 0, scale: 1.06 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1.4, ease: [0.22, 1, 0.36, 1] }}
          className="animate-kenburns absolute inset-0 bg-cover bg-center"
          style={{ backgroundImage: `url(${scene})` }}
        />
      )}
      {/* Tuned so the backdrop stays clearly visible up top but content lower
        down keeps strong contrast (was over-darkened before). */}
      <div aria-hidden className="absolute inset-0 bg-[#060b16]/35" />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/20 via-[#060b16]/55 to-[#060b16]"
      />
      {/* Drifting particles + an occasional plane crossing the sky. */}
      <AmbientFX />

      <div className="relative z-10 px-4 pt-24 pb-12 sm:px-8 lg:px-10">
        {/* Header */}
        <h1 className="text-4xl font-semibold tracking-tight text-white sm:text-5xl">AI Planner</h1>
        <p className="mt-1 text-zinc-300">Our AI agents are crafting your perfect journey</p>

        {/* Plan input — describe the trip and launch the agents */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void runPlan(message.trim());
          }}
          className="glass-panel mt-6 rounded-3xl p-4"
        >
          <label htmlFor="trip-prompt" className="text-base font-medium text-white">
            Describe your dream trip
          </label>
          <textarea
            id="trip-prompt"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            disabled={running}
            rows={3}
            placeholder="e.g. 10 days in Japan in October with a budget of $2500. Love food, history and photography."
            className="mt-2 w-full resize-none rounded-2xl border border-white/10 bg-[#060b16]/40 p-4 text-base text-white placeholder:text-zinc-500 focus:border-cyan-400/50 focus:outline-none disabled:opacity-60"
            onKeyDown={(e) => {
              if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
                e.preventDefault();
                void runPlan(message.trim());
              }
            }}
          />
          <div className="mt-3 flex flex-wrap gap-2">
            {QUICK_IDEAS.map((idea) => (
              <button
                key={idea}
                type="button"
                disabled={running}
                onClick={() => setMessage(idea)}
                className="focus-ring glass rounded-full px-3 py-1 text-sm text-zinc-200 transition-colors hover:text-white disabled:opacity-50"
              >
                {idea}
              </button>
            ))}
          </div>
          <div className="mt-4 flex items-center justify-between gap-3">
            <p className="text-sm text-zinc-500">Tip: press ⌘/Ctrl + Enter to launch.</p>
            <Button
              type="submit"
              disabled={running || !message.trim()}
              className="from-cyan to-emerald h-12 gap-2 bg-gradient-to-br px-6 text-lg font-semibold text-[#060b16]"
            >
              {running ? (
                <>
                  <Loader2 className="size-5 animate-spin" /> Planning…
                </>
              ) : (
                <>
                  <Sparkles className="size-5" /> Plan my trip
                </>
              )}
            </Button>
          </div>
        </form>

        {/* Human-in-the-loop: ask for missing details before planning */}
        {needsClarification && !running && (
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-6 rounded-3xl border border-gold/25 bg-[#0a1220]/90 p-5 shadow-2xl shadow-black/50 backdrop-blur-2xl"
          >
            <div className="flex items-center gap-2">
              <span className="from-gold to-emerald grid size-8 place-items-center rounded-lg bg-gradient-to-br text-[#060b16]">
                <Sparkles className="size-4" />
              </span>
              <h3 className="text-xl font-semibold text-white">{run?.result.headline}</h3>
            </div>
            <p className="mt-1 text-base text-zinc-300">{run?.result.message}</p>
            <div className="mt-4 space-y-4">
              {questions.map((q) => (
                <div key={q.field}>
                  <label className="text-base font-medium text-white">{q.question}</label>
                  {q.options.length > 0 ? (
                    <div className="mt-2 space-y-2">
                      <div className="flex flex-wrap gap-2">
                        {q.options.map((opt) => {
                          const active = answers[q.field] === opt;
                          return (
                            <button
                              key={opt}
                              type="button"
                              onClick={() => setAnswers((a) => ({ ...a, [q.field]: opt }))}
                              className={`focus-ring rounded-full px-3 py-1.5 text-base transition-colors ${
                                active
                                  ? "from-cyan to-emerald bg-gradient-to-br font-medium text-[#060b16]"
                                  : "glass text-zinc-200 hover:text-white"
                              }`}
                            >
                              {opt}
                            </button>
                          );
                        })}
                      </div>
                      {/* Let the traveller give an exact figure instead of a tier. */}
                      {q.field === "budget" && (
                        <input
                          inputMode="numeric"
                          value={
                            q.options.includes(answers[q.field] ?? "")
                              ? ""
                              : (answers[q.field] ?? "")
                          }
                          onChange={(e) => setAnswers((a) => ({ ...a, [q.field]: e.target.value }))}
                          placeholder="…or type an exact amount, e.g. 2500 (USD)"
                          className="w-full rounded-xl border border-white/10 bg-[#060b16]/60 px-4 py-2.5 text-base text-white placeholder:text-zinc-500 focus:border-cyan-400/50 focus:outline-none"
                        />
                      )}
                    </div>
                  ) : (
                    <input
                      value={answers[q.field] ?? ""}
                      onChange={(e) => setAnswers((a) => ({ ...a, [q.field]: e.target.value }))}
                      placeholder={
                        isDateQuestion(q.field, q.question)
                          ? exampleDateRange(durationDays)
                          : "Type your answer…"
                      }
                      className="mt-2 w-full rounded-xl border border-white/10 bg-[#060b16]/60 px-4 py-2.5 text-base text-white placeholder:text-zinc-500 focus:border-cyan-400/50 focus:outline-none"
                    />
                  )}
                </div>
              ))}
            </div>
            <div className="mt-5 flex flex-wrap items-center gap-3">
              <Button
                onClick={submitClarification}
                className="from-cyan to-emerald bg-gradient-to-br text-[#060b16]"
              >
                <Sparkles className="size-4" /> Continue planning
              </Button>
              <button
                type="button"
                onClick={() => void runPlan(message, { allow_assumptions: true })}
                className="focus-ring rounded-md text-base text-zinc-300 hover:text-white"
              >
                Skip — just use sensible defaults
              </button>
            </div>
          </motion.div>
        )}

        {/* Mission control: cards + status bar (left) · globe panel (right) */}
        <div className="mt-8 grid gap-6 lg:grid-cols-[1fr_360px]">
          <div className="space-y-5">
            <div className="grid gap-5 sm:grid-cols-3">
              {ROW_TOP.map((def) => (
                <AgentCard key={def.key} def={def} status={statusFor(def.key)} />
              ))}
            </div>
            <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
              {ROW_BOTTOM.map((def) => (
                <AgentCard key={def.key} def={def} status={statusFor(def.key)} />
              ))}
            </div>
            <AgentCard def={ITINERARY_AGENT} status={statusFor(ITINERARY_AGENT.key)} />

            {/* Status bar */}
            <div className="glass-panel flex flex-wrap items-center gap-x-10 gap-y-4 rounded-2xl p-5">
              <div className="flex items-center gap-3">
                <span className="relative grid size-12 place-items-center rounded-xl bg-gradient-to-br from-violet-500 to-fuchsia-500 text-white shadow-[0_0_24px_rgba(168,85,247,0.55)]">
                  <span
                    aria-hidden
                    className="animate-glow absolute inset-0 rounded-xl bg-fuchsia-500/40 blur-md"
                  />
                  <ShieldCheck className="relative size-6" />
                </span>
                <div>
                  <p className="text-lg font-semibold text-white">AI Agents Active</p>
                  <p className="tabular text-base text-zinc-400">
                    {doneCount}/{allKeys.length}
                  </p>
                </div>
              </div>
              <div>
                <p className="text-[1.2rem] tracking-wide text-zinc-500 uppercase">Status</p>
                <p
                  className={`text-base font-semibold ${running ? "text-rose-400" : run ? "text-emerald-400" : "text-zinc-400"}`}
                >
                  {running ? "Live" : run ? "Done" : "Idle"}
                </p>
              </div>
              <div>
                <p className="text-[1.2rem] tracking-wide text-zinc-500 uppercase">Accuracy</p>
                <p className="text-base font-semibold text-emerald-400">
                  {health ? `${health.score}%` : "—"}
                </p>
              </div>
              <div>
                <p className="text-[1.2rem] tracking-wide text-zinc-500 uppercase">
                  {running ? "Elapsed" : run ? "Completed in" : "Elapsed"}
                </p>
                <p className="text-base font-semibold text-fuchsia-300 tabular">
                  {fmtElapsed(elapsedMs)}
                </p>
              </div>

              {/* Real overall progress — grows as each agent actually completes. */}
              <div className="basis-full">
                <div className="mb-1.5 flex items-center justify-between">
                  <p className="text-[1.2rem] tracking-wide text-zinc-500 uppercase">
                    Overall progress
                  </p>
                  <p className="tabular text-base font-semibold text-white">{overallPct}%</p>
                </div>
                <span className="block h-2 overflow-hidden rounded-full bg-white/10">
                  <span
                    className="block h-full rounded-full bg-gradient-to-r from-cyan-400 via-violet-500 to-fuchsia-500 shadow-[0_0_12px_rgba(56,189,248,0.55)] transition-[width] duration-700"
                    style={{ width: `${overallPct}%` }}
                  />
                </span>
              </div>
            </div>
          </div>

          {/* Globe panel */}
          <div className="glass-panel relative flex min-h-[420px] flex-col overflow-hidden rounded-3xl p-6">
            {/* Ambient glow pools behind the globe for depth. */}
            <span
              aria-hidden
              className="bg-cyan/20 animate-glow pointer-events-none absolute -top-16 -right-10 size-48 rounded-full blur-3xl"
            />
            <span
              aria-hidden
              className="bg-emerald/20 animate-glow pointer-events-none absolute -bottom-16 -left-10 size-48 rounded-full blur-3xl"
            />
            <p className="relative text-xl font-semibold text-white">
              {writingItinerary
                ? "Writing your itinerary..."
                : running
                  ? "Building your dream trip..."
                : run
                  ? "Your trip is ready"
                  : "Ready when you are"}
            </p>
            <div className="relative my-6 flex flex-1 items-center justify-center">
              <OrbitGlobe destinations={destination ? [destination] : []} />
            </div>
            <p className="relative font-medium text-white">
              {writingItinerary
                ? "Research done, now planning each day"
                : running
                  ? "All agents are working together"
                : run
                  ? "Explore your plan below"
                  : "Describe your trip to launch the agents"}
            </p>
            <p className="relative text-base text-zinc-400">
              {writingItinerary
                ? "This step can take up to a minute"
                : running
                  ? "This may take a few moments"
                : run
                  ? `${doneCount} of ${allKeys.length} agents contributed`
                  : "Your AI travel team is standing by"}
            </p>
          </div>
        </div>

        {/* Finished plan reveals below */}
        {run && !needsClarification && (
          <motion.div
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
            className="mt-8 space-y-6"
          >
            <div className="glass-panel flex items-start justify-between gap-3 rounded-3xl p-5">
              <div>
                <h3 className="text-xl font-semibold text-white">{run.result.headline}</h3>
                <p className="mt-1 text-base text-zinc-300">{run.result.message}</p>
              </div>
              <Button
                size="sm"
                onClick={() => void saveTrip(false)}
                disabled={saving || saved}
                className="from-gold to-emerald shrink-0 bg-gradient-to-br text-[#060b16]"
              >
                {saving ? (
                  <Loader2 className="size-4 animate-spin" />
                ) : saved ? (
                  <Check className="size-4" />
                ) : (
                  <Bookmark className="size-4" />
                )}
                {saved ? "Saved" : "Save trip"}
              </Button>
            </div>

            {outline && scene && (
              <ItineraryStamps days={outline.days} destination={destination} scene={scene} />
            )}

            {/* Detailed, weather-aware day-by-day itinerary (progressive) */}
            {outline && outline.detailed.length > 0 && (
              <section className="glass-panel rounded-3xl p-5">
                <div className="mb-4 flex items-center gap-2">
                  <CalendarDays className="text-gold size-4" />
                  <span className="text-base font-medium text-white">
                    Day-by-day itinerary
                    <span className="ml-2 text-sm font-normal text-zinc-400">
                      detailed for days 1–{outline.detailed_through} of {outline.total_days}
                    </span>
                  </span>
                </div>
                <div className="space-y-3">
                  {outline.detailed.map((d) => (
                    <div key={d.day} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="from-cyan to-violet-500 grid size-7 place-items-center rounded-lg bg-gradient-to-br text-sm font-bold text-[#060b16]">
                          {d.day}
                        </span>
                        <span className="text-base font-semibold text-white">{d.title}</span>
                        <DayTypeBadge kind={d.day_type} />
                        {d.date && <span className="text-sm text-zinc-500">{d.date}</span>}
                        {d.weather && (
                          <span className="glass ml-auto inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[19px] text-sky-300">
                            <CloudSun className="size-3" /> {d.weather}
                          </span>
                        )}
                      </div>
                      {d.travel_note && (
                        <p className="text-emerald mt-2 inline-flex items-center gap-1.5 text-sm">
                          <TrainFront className="size-3.5" /> {d.travel_note}
                        </p>
                      )}
                      <div className="mt-3 grid gap-2 sm:grid-cols-3">
                        {(
                          [
                            ["Morning", d.morning],
                            ["Afternoon", d.afternoon],
                            ["Evening", d.evening],
                          ] as const
                        ).map(([label, text]) =>
                          text ? (
                            <div key={label} className="rounded-xl bg-[#060b16]/40 p-3">
                              <p className="text-[1.2rem] tracking-wide text-cyan-300/80 uppercase">
                                {label}
                              </p>
                              <p className="mt-1 text-sm text-zinc-300">{text}</p>
                            </div>
                          ) : null,
                        )}
                      </div>
                    </div>
                  ))}
                </div>

                {/* Overview for the days not yet detailed */}
                {outline.days.length > outline.detailed_through && (
                  <div className="mt-4">
                    <p className="mb-2 text-sm font-medium tracking-wide text-zinc-400 uppercase">
                      Overview · days {outline.detailed_through + 1}–{outline.total_days}
                    </p>
                    <ul className="grid gap-1.5 sm:grid-cols-2">
                      {outline.days.slice(outline.detailed_through).map((line, i) => (
                        <li key={i} className="flex gap-2 text-sm text-zinc-300">
                          <span className="text-zinc-500">
                            {outline.detailed_through + i + 1}.
                          </span>
                          {line}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {outline.has_more && (
                  <div className="mt-4 flex items-center gap-3">
                    <Button
                      size="sm"
                      onClick={expandItinerary}
                      disabled={running}
                      className="from-cyan to-emerald bg-gradient-to-br text-[#060b16]"
                    >
                      {running ? (
                        <Loader2 className="size-4 animate-spin" />
                      ) : (
                        <CalendarDays className="size-4" />
                      )}
                      Detail the next {Math.min(10, outline.total_days - outline.detailed_through)}{" "}
                      days
                    </Button>
                    <span className="text-sm text-zinc-500">
                      {outline.total_days - outline.detailed_through} days remaining
                    </span>
                  </div>
                )}
              </section>
            )}

            {/* Attractions — prominent photo gallery (e.g. Eiffel Tower, Louvre) */}
            {attractions && attractions.options.length > 0 && (
              <section className="glass-panel rounded-3xl p-5">
                <div className="mb-3 flex items-center gap-2">
                  <Compass className="text-cyan size-4" />
                  <span className="text-base font-medium text-white">Attractions to explore</span>
                  <SourceBadge isLive={attractions.is_live} />
                </div>
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {attractions.options.slice(0, 6).map((a, i) => (
                    <PlacePhotoCard
                      key={i}
                      name={a.name}
                      image={a.image_url}
                      rating={a.rating}
                      meta={a.category || a.address}
                      href={a.maps_url}
                      hrefLabel="View on map"
                    />
                  ))}
                </div>
                {attractions.note && (
                  <p className="mt-3 text-[19px] text-zinc-500">{attractions.note}</p>
                )}
              </section>
            )}

            {/* Dining — photo gallery */}
            {restaurants && restaurants.options.length > 0 && (
              <section className="glass-panel rounded-3xl p-5">
                <div className="mb-3 flex items-center gap-2">
                  <UtensilsCrossed className="text-emerald size-4" />
                  <span className="text-base font-medium text-white">Where to eat</span>
                  <SourceBadge isLive={restaurants.is_live} />
                </div>
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {restaurants.options.slice(0, 6).map((r, i) => (
                    <PlacePhotoCard
                      key={i}
                      name={r.name}
                      image={r.image_url}
                      rating={r.rating}
                      meta={[r.cuisine, r.price_level].filter(Boolean).join(" · ") || null}
                      href={r.maps_url}
                      hrefLabel="View on map"
                    />
                  ))}
                </div>
                {restaurants.note && (
                  <p className="mt-3 text-[19px] text-zinc-500">{restaurants.note}</p>
                )}
              </section>
            )}

            <div className="grid gap-4 lg:grid-cols-2">
              {flights && (
                <TripSection
                  icon={<Plane className="text-cyan size-4" />}
                  title="Flights"
                  isLive={flights.is_live}
                  note={flights.note}
                  empty={flights.options.length === 0}
                  lead={<RecommendationNote reason={flightPick?.reason} />}
                >
                  {flights.options.slice(0, 3).map((f, i) => (
                    <li key={i} className="space-y-0.5 text-base text-zinc-200">
                      <div className="flex items-center justify-between gap-2">
                        <span className="truncate">
                          {f.airline}
                          <span className="text-zinc-400">
                            {" "}
                            · {f.stops === 0 ? "nonstop" : `${f.stops} stop`} · {f.duration}
                          </span>
                        </span>
                        <span className="shrink-0 font-medium text-white">
                          {f.currency} {f.price.toFixed(0)}
                        </span>
                      </div>
                      <BookLink href={f.booking_url} label="Book" />
                    </li>
                  ))}
                </TripSection>
              )}
              {hotels && (
                <TripSection
                  icon={<Hotel className="text-gold size-4" />}
                  title="Stays"
                  isLive={hotels.is_live}
                  note={hotels.note}
                  empty={hotels.options.length === 0}
                  lead={<RecommendationNote reason={hotelPick?.reason} />}
                >
                  {hotels.options.slice(0, 3).map((h, i) => (
                    <li key={i} className="flex items-center gap-3 text-base text-zinc-200">
                      {h.image_url ? (
                        <span
                          aria-hidden
                          className="size-14 shrink-0 rounded-lg border border-white/10 bg-cover bg-center"
                          style={{ backgroundImage: `url(${h.image_url})` }}
                        />
                      ) : (
                        <span className="bg-white/8 grid size-14 shrink-0 place-items-center rounded-lg">
                          <Hotel className="size-5 text-zinc-500" />
                        </span>
                      )}
                      <div className="min-w-0 flex-1 space-y-0.5">
                        <div className="flex items-center justify-between gap-2">
                          <span className="truncate">
                            {h.name}
                            {h.rating != null && (
                              <span className="text-zinc-400"> · ★ {h.rating}</span>
                            )}
                          </span>
                          {h.price_per_night != null && (
                            <span className="shrink-0 font-medium text-white">
                              {h.currency} {h.price_per_night.toFixed(0)}
                            </span>
                          )}
                        </div>
                        <BookLink href={h.booking_url} label="Book" />
                      </div>
                    </li>
                  ))}
                </TripSection>
              )}
              {weather && (
                <section className="glass-panel rounded-2xl p-4">
                  <div className="mb-1.5 flex items-center gap-2">
                    <CloudSun className="text-gold size-4" />
                    <span className="text-base font-medium text-white">Weather</span>
                    <SourceBadge isLive={weather.is_live} />
                  </div>
                  <p className="text-base text-zinc-200">
                    {weather.condition}
                    {weather.temp_c != null && ` · ${weather.temp_c.toFixed(0)}°C`}
                  </p>
                  {weather.advice && <p className="mt-1 text-sm text-zinc-400">{weather.advice}</p>}
                </section>
              )}
              {budget && (
                <section className="glass-panel rounded-2xl p-4">
                  <div className="mb-1.5 flex items-center gap-2">
                    <Wallet className="text-emerald size-4" />
                    <span className="text-base font-medium text-white">Budget</span>
                  </div>
                  <p className="text-base text-zinc-200">
                    Estimated {budget.currency} {budget.total.toFixed(0)}
                    {converted && ` · ${converted.to_currency} ${converted.converted.toFixed(0)}`}
                  </p>
                  {budgetAssumption && (
                    <p className="mt-1.5 text-sm text-gold/90">{budgetAssumption}</p>
                  )}
                </section>
              )}
              {transport && (
                <section className="glass-panel rounded-2xl p-4">
                  <div className="mb-1.5 flex items-center gap-2">
                    <TrainFront className="text-cyan size-4" />
                    <span className="text-base font-medium text-white">Getting around</span>
                  </div>
                  <p className="text-base text-zinc-200">{transport.summary}</p>
                  {transport.modes.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {transport.modes.map((m) => (
                        <span
                          key={m}
                          className="glass rounded-full px-2 py-0.5 text-[19px] text-zinc-200"
                        >
                          {m}
                        </span>
                      ))}
                    </div>
                  )}
                  {transport.tips.length > 0 && (
                    <ul className="mt-2 space-y-0.5 text-sm text-zinc-400">
                      {transport.tips.slice(0, 3).map((t) => (
                        <li key={t}>• {t}</li>
                      ))}
                    </ul>
                  )}
                </section>
              )}
            </div>
          </motion.div>
        )}
      </div>
    </div>
  );
}
