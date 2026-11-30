"use client";

/**
 * Itineraries — day-by-day plans for a saved trip (real data).
 *
 * Full-bleed cinematic page (matching the reference): the selected trip's own
 * destination photo fills the screen, with the header, a compact trip identity
 * row, day tabs, and a two-column day view — a left activity timeline and a right
 * "day route" visual whose pins are the day's *actual* stops (an honest abstract
 * map, not fabricated streets). Share copies a link; Export downloads the plan.
 *
 * Everything is driven by the user's own saved trips. A live street map and stay
 * cards are backend-provided data (a later sprint); we don't invent them here.
 */

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowLeft,
  BedDouble,
  CalendarRange,
  Camera,
  ChevronRight,
  Download,
  ExternalLink,
  Loader2,
  MapPin,
  Plane,
  Plus,
  Share2,
  Sparkles,
  TrainFront,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { toast } from "sonner";

import { DayTypeBadge } from "@/components/app/day-type-badge";
import { ItineraryEditor } from "@/components/app/itinerary-editor";
import { TripRecommendationsView } from "@/components/app/trip-recommendations";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";
import { type TripView, tripsApi } from "@/lib/api";
import { fmtShortDate } from "@/lib/format";
import { type Activity, type ActivityKind, dayKind, parseDayActivities } from "@/lib/itinerary";
import { useDestinationImageFromLabel } from "@/lib/destination-image";

/** Icon + accent per activity kind, for the timeline chips and route pins. */
const KIND_STYLE: Record<ActivityKind, { icon: LucideIcon; tint: string }> = {
  flight: { icon: Plane, tint: "text-cyan" },
  stay: { icon: BedDouble, tint: "text-gold" },
  food: { icon: UtensilsCrossed, tint: "text-emerald" },
  sight: { icon: Camera, tint: "text-cyan" },
  transport: { icon: TrainFront, tint: "text-emerald" },
  spot: { icon: MapPin, tint: "text-gold" },
};

function queryTripId(): string | null {
  if (typeof window === "undefined") return null;
  return new URLSearchParams(window.location.search).get("trip");
}

function dayRangeLabel(trip: TripView): string {
  const s = fmtShortDate(trip.departure_date);
  const e = fmtShortDate(trip.return_date);
  return s ? `${s}${e ? ` – ${e}` : ""}` : "Dates TBD";
}

/** Best available text for a given day: the rich plan, else the overview line. */
function dayText(trip: TripView, day: number): string {
  const dp = trip.detailed_itinerary[day];
  if (dp) return [dp.morning, dp.afternoon, dp.evening].filter(Boolean).join(" ");
  return trip.itinerary[day] ?? "";
}

/** Plain-text export of the whole itinerary (real data, no fabrication). */
function buildItineraryText(trip: TripView): string {
  const total = Math.max(trip.itinerary.length, trip.detailed_itinerary.length);
  const lines: string[] = [`${trip.destination} — Itinerary`, dayRangeLabel(trip), ""];
  for (let i = 0; i < total; i++) {
    const dp = trip.detailed_itinerary[i];
    lines.push(`Day ${i + 1}${dp?.title ? `: ${dp.title}` : ""}`);
    if (dp) {
      if (dp.morning) lines.push(`  Morning:   ${dp.morning}`);
      if (dp.afternoon) lines.push(`  Afternoon: ${dp.afternoon}`);
      if (dp.evening) lines.push(`  Evening:   ${dp.evening}`);
    } else if (trip.itinerary[i]) {
      lines.push(`  ${trip.itinerary[i]}`);
    }
    lines.push("");
  }
  return lines.join("\n");
}

/**
 * Abstract "day route" — an honest visualization of the day's real stops as
 * numbered, glowing pins along a path over a blurred destination scene. It does
 * NOT claim to be a real street map (that's backend geo data, a later sprint).
 */
function DayRoute({ trip, day, activities }: { trip: TripView; day: number; activities: Activity[] }) {
  const pins = activities.slice(0, 6);
  const n = Math.max(pins.length, 1);
  const nodes = pins.map((a, i) => {
    const t = n === 1 ? 0.5 : i / (n - 1);
    return { a, x: 12 + t * 76, y: 50 + Math.sin(i * 1.15 + 0.6) * 24 };
  });
  const path = nodes.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ");
  const mapsUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(trip.destination)}`;
  const scene = useDestinationImageFromLabel(trip.destination);

  return (
    <div className="glass-panel relative min-h-[24rem] overflow-hidden rounded-3xl">
      <div
        aria-hidden
        className="absolute inset-0 scale-110 bg-cover bg-center blur-[2px]"
        style={{ backgroundImage: `url(${scene})` }}
      />
      <div aria-hidden className="absolute inset-0 bg-[#060b16]/82" />
      <div
        aria-hidden
        className="bg-grid absolute inset-0 opacity-40 [mask-image:radial-gradient(ellipse_at_center,black,transparent_78%)]"
      />

      {nodes.length > 1 && (
        <svg
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          aria-hidden
          className="absolute inset-0 h-full w-full"
        >
          <defs>
            <linearGradient id="dayroute" x1="0" x2="1">
              <stop offset="0%" stopColor="var(--color-cyan)" />
              <stop offset="100%" stopColor="var(--color-emerald)" />
            </linearGradient>
          </defs>
          <path
            d={path}
            fill="none"
            stroke="url(#dayroute)"
            strokeWidth={1.5}
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray="5 5"
            vectorEffect="non-scaling-stroke"
            className="[animation:dash_1.4s_linear_infinite]"
          />
        </svg>
      )}

      {nodes.map((p, i) => {
        const { icon: Icon, tint } = KIND_STYLE[p.a.kind];
        return (
          <div
            key={i}
            className="absolute -translate-x-1/2 -translate-y-1/2"
            style={{ left: `${p.x}%`, top: `${p.y}%` }}
          >
            <span
              className={`grid size-9 place-items-center rounded-full bg-[#060b16]/85 shadow-[0_0_20px_-2px_rgba(56,189,248,0.7)] ring-2 ring-white/25 ${tint}`}
            >
              <Icon className="size-4" />
            </span>
            <span className="tabular absolute -top-1 -right-1 grid size-4 place-items-center rounded-full bg-white text-[0.925rem] font-bold text-[#060b16]">
              {i + 1}
            </span>
          </div>
        );
      })}

      <a
        href={mapsUrl}
        target="_blank"
        rel="noopener noreferrer"
        aria-label={`Open ${trip.destination} in Google Maps`}
        className="focus-ring glass absolute top-3 right-3 grid size-9 place-items-center rounded-xl text-white/85 transition-colors hover:text-white"
      >
        <ExternalLink className="size-4" />
      </a>
      <span className="glass absolute bottom-3 left-3 inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs text-white">
        <MapPin className="text-cyan size-3" />
        {trip.destination} · Day {day + 1}
      </span>
    </div>
  );
}

function ItineraryView({ trip }: { trip: TripView }) {
  const [day, setDay] = useState(0);
  const overview = trip.itinerary;
  const detailed = trip.detailed_itinerary ?? [];
  const totalDays = Math.max(overview.length, detailed.length);
  const dp = detailed[day];
  const activities = parseDayActivities(dayText(trip, day));
  const dayType =
    dp?.day_type ??
    (day === 0
      ? "arrival"
      : day === totalDays - 1
        ? "departure"
        : (dayKind(overview[day] ?? "") ?? "explore"));
  const heroImg = useDestinationImageFromLabel(trip.destination);

  return (
    <div className="mt-6 space-y-5">
      {/* Trip identity row */}
      <div className="flex items-center gap-3">
        <div
          aria-hidden
          className="size-14 shrink-0 rounded-xl border border-white/15 bg-cover bg-center shadow-lg"
          style={{ backgroundImage: `url(${heroImg})` }}
        />
        <div>
          <h2 className="text-xl font-semibold text-white">{trip.destination}</h2>
          <p className="flex items-center gap-1.5 text-sm text-zinc-300">
            <CalendarRange className="text-cyan size-4" />
            {dayRangeLabel(trip)} · {totalDays} days
          </p>
        </div>
      </div>

      {/* Day tabs */}
      <div className="flex gap-2.5 overflow-x-auto pb-1">
        {Array.from({ length: totalDays }).map((_, i) => (
          <button
            key={i}
            type="button"
            onClick={() => setDay(i)}
            aria-pressed={i === day}
            className={`focus-ring shrink-0 rounded-full px-5 py-2.5 text-[1.325rem] font-semibold transition-colors ${
              i === day ? "bg-white/90 text-[#060b16]" : "glass text-zinc-200 hover:text-white"
            }`}
          >
            Day {i + 1}
          </button>
        ))}
      </div>

      {/* Two-column day view: timeline (left) + route visual (right) */}
      <div className="grid items-stretch gap-5 xl:grid-cols-[1.5fr_1fr]">
        {/* Timeline */}
        <div className="glass-panel rounded-3xl p-6">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex-1">
              <p className="text-[1.075rem] tracking-widest text-zinc-400 uppercase">
                Day {day + 1}
                {dp?.date ? ` · ${fmtShortDate(dp.date)}` : ""}
              </p>
              <h3 className="text-lg font-semibold text-white">{dp?.title ?? "Plan for the day"}</h3>
            </div>
            {dp?.weather && (
              <span className="glass inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-[17px] text-sky-300">
                {dp.weather}
              </span>
            )}
            <DayTypeBadge kind={dayType} />
          </div>

          {dp?.travel_note && (
            <p className="mt-3 inline-flex items-center gap-1.5 text-xs text-zinc-300">
              <TrainFront className="text-emerald size-3.5" /> {dp.travel_note}
            </p>
          )}

          {activities.length > 0 ? (
            <ol className="relative mt-5 space-y-4">
              {activities.map((a, i) => {
                const { icon: Icon, tint } = KIND_STYLE[a.kind];
                const last = i === activities.length - 1;
                return (
                  <li key={i} className="relative flex gap-4">
                    {!last && (
                      <span
                        aria-hidden
                        className="absolute top-12 bottom-[-1rem] left-[22px] w-px bg-white/12"
                      />
                    )}
                    <span
                      className={`glass relative z-10 grid size-11 shrink-0 place-items-center rounded-xl text-white/85 ${tint}`}
                    >
                      <Icon className="size-5" />
                    </span>
                    <div className="min-w-0 flex-1 pb-1">
                      <p className="text-base font-semibold text-white">{a.text}</p>
                      <p className="mt-0.5 text-xs tracking-wide text-zinc-400 uppercase">
                        {a.label}
                      </p>
                    </div>
                  </li>
                );
              })}
            </ol>
          ) : (
            <p className="mt-5 text-sm text-zinc-400">No detail recorded for this day yet.</p>
          )}

          <p className="mt-6 inline-flex items-center gap-1.5 text-xs text-zinc-400">
            <Sparkles className="text-gold size-3.5" />
            From your AI plan
          </p>
        </div>

        {/* Day route visual */}
        <DayRoute trip={trip} day={day} activities={activities} />
      </div>

      {/* Everything else the plan produced: flights, stays, food, sights, transport. */}
      <TripRecommendationsView recommendations={trip.recommendations} />

      {/* Older trips were saved before flights/stays/dining were persisted — be
          honest about why those sections are missing and how to fill them in. */}
      {!hasRecommendations(trip.recommendations) && (
        <div className="glass-panel mt-6 flex flex-wrap items-center gap-3 rounded-2xl p-4">
          <Sparkles className="text-gold size-5 shrink-0" />
          <p className="min-w-0 flex-1 text-sm text-zinc-300">
            This trip was saved before flights, stays, dining and transport were kept with
            itineraries. Re-plan it in the AI Planner and tap “Save trip” to add them here.
          </p>
          <Button render={<Link href="/ai-planner" />} size="sm" variant="outline">
            <Plus className="size-4" />
            Re-plan
          </Button>
        </div>
      )}

      {/* Conversational edit — change this plan by chatting with the AI. */}
      <div className="mt-6">
        <ItineraryEditor trip={trip} />
      </div>
    </div>
  );
}

/** True when a trip carries any persisted agent recommendations to show. */
function hasRecommendations(rec?: TripView["recommendations"]): boolean {
  if (!rec) return false;
  return (
    (rec.flights?.options?.length ?? 0) > 0 ||
    (rec.hotels?.options?.length ?? 0) > 0 ||
    (rec.restaurants?.options?.length ?? 0) > 0 ||
    (rec.attractions?.options?.length ?? 0) > 0 ||
    !!rec.transport?.summary
  );
}

/**
 * Picker — a browsable gallery of every saved itinerary. This is the default
 * landing view (no ?trip=): pick any trip to open its full day-by-day plan,
 * instead of being dropped straight into the most recent one.
 */
function PickerCard({ trip, onOpen }: { trip: TripView; onOpen: (id: string) => void }) {
  const days = Math.max(trip.itinerary.length, trip.detailed_itinerary.length);
  const img = useDestinationImageFromLabel(trip.destination);
  return (
    <button
      type="button"
      onClick={() => onOpen(trip.id)}
      aria-label={`View ${trip.destination} itinerary`}
      className="group focus-ring relative h-64 overflow-hidden rounded-3xl border border-white/12 text-left shadow-xl transition-shadow duration-300 hover:border-white/25 hover:shadow-[0_28px_70px_-24px_rgba(0,0,0,0.85)]"
    >
      <div
        aria-hidden
        className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
        style={{ backgroundImage: `url(${img})` }}
      />
      <div className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/35 to-transparent" />

      <div className="absolute inset-x-0 bottom-0 p-5">
        <h3 className="text-xl font-semibold text-white drop-shadow-sm">{trip.destination}</h3>
        <p className="mt-1 flex items-center gap-1.5 text-sm text-zinc-300">
          <CalendarRange className="text-cyan size-4" />
          {dayRangeLabel(trip)} · {days} {days === 1 ? "day" : "days"}
        </p>
        <div className="mt-3 flex items-center justify-between">
          <span className="text-gold inline-flex items-center gap-1.5 text-sm font-medium">
            View itinerary
            <ChevronRight className="size-4 transition-transform group-hover:translate-x-0.5" />
          </span>
          {trip.total_budget != null && (
            <span className="inline-flex items-center gap-1 text-sm text-zinc-300">
              <Wallet className="text-emerald size-4" />
              {trip.currency} {trip.total_budget.toFixed(0)}
            </span>
          )}
        </div>
      </div>
    </button>
  );
}

function TripPicker({
  trips,
  onOpen,
}: {
  trips: TripView[];
  onOpen: (id: string) => void;
}) {
  return (
    <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
      {trips.map((t) => (
        <PickerCard key={t.id} trip={t} onOpen={onOpen} />
      ))}
    </div>
  );
}

export default function ItinerariesPage() {
  // Which trip is shown. Seeded from ?trip=<id>; null shows the picker gallery of
  // ALL itineraries so you choose, rather than defaulting to the most recent.
  const [selectedId, setSelectedId] = useState(queryTripId);
  const { data: trips = [], isLoading } = useQuery({
    queryKey: ["trips"],
    queryFn: () => tripsApi.list(),
    refetchOnMount: "always",
  });

  const withItinerary = trips.filter(
    (t) => t.itinerary.length > 0 || t.detailed_itinerary.length > 0,
  );
  // Show ONLY the exact trip that's selected (or arrived at via ?trip=<id>).
  // When nothing is selected we render the picker gallery instead of silently
  // dropping into the most recent trip.
  const selected = selectedId ? (trips.find((t) => t.id === selectedId) ?? null) : null;

  function selectTrip(id: string) {
    setSelectedId(id);
    // Keep the URL in sync so a refresh / share lands on the same itinerary.
    if (typeof window !== "undefined") {
      window.history.replaceState(null, "", `/itineraries?trip=${id}`);
    }
  }
  function backToList() {
    setSelectedId(null);
    if (typeof window !== "undefined") {
      window.history.replaceState(null, "", "/itineraries");
    }
  }
  const hasDetail =
    !!selected && (selected.itinerary.length > 0 || selected.detailed_itinerary.length > 0);
  // Real photo of the selected destination; the gallery default stays the Fuji
  // cherry-blossom scene (aesthetic, not flat).
  const selectedImg = useDestinationImageFromLabel(selected?.destination ?? "");
  const backdrop = selected ? selectedImg : "/scenery/japan-blossom.jpg";

  async function handleShare() {
    if (!selected) return;
    const url = `${window.location.origin}/itineraries?trip=${selected.id}`;
    try {
      if (typeof navigator !== "undefined" && navigator.share) {
        await navigator.share({ title: `${selected.destination} itinerary`, url });
      } else {
        await navigator.clipboard.writeText(url);
        toast.success("Link copied to clipboard.");
      }
    } catch {
      /* user dismissed the share sheet — nothing to do */
    }
  }

  function handleExport() {
    if (!selected) return;
    const text = buildItineraryText(selected);
    const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${selected.destination.replace(/\s+/g, "-").toLowerCase()}-itinerary.txt`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success("Itinerary downloaded.");
  }

  return (
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: `url(${backdrop})` }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/25 via-[#060b16]/55 to-[#060b16]/95"
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-r from-[#060b16]/55 via-transparent to-transparent"
      />

      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        {/* Header */}
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            {selected && (
              <button
                type="button"
                onClick={backToList}
                className="focus-ring mb-3 inline-flex items-center gap-2 rounded-full text-sm font-medium text-zinc-200 transition-colors hover:text-white"
              >
                <ArrowLeft className="size-4" />
                All itineraries
              </button>
            )}
            <h1 className="text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
              {selected ? selected.destination : "Itineraries"}
            </h1>
            <p className="mt-2 text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
              {selected ? "Your detailed day-by-day plan" : "Pick a trip to view its full plan"}
            </p>
          </div>
          {selected && hasDetail && (
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={handleShare}
                className="focus-ring inline-flex items-center gap-2.5 rounded-2xl bg-[#060b16]/55 px-6 py-3 text-[1.325rem] font-semibold text-white ring-1 ring-white/15 backdrop-blur-2xl transition-colors hover:bg-[#060b16]/70"
              >
                <Share2 className="size-[18px]" />
                Share
              </button>
              <button
                type="button"
                onClick={handleExport}
                className="focus-ring inline-flex items-center gap-2.5 rounded-2xl bg-[#060b16]/55 px-6 py-3 text-[1.325rem] font-semibold text-white ring-1 ring-white/15 backdrop-blur-2xl transition-colors hover:bg-[#060b16]/70"
              >
                <Download className="size-[18px]" />
                Export
              </button>
            </div>
          )}
        </div>

        {isLoading ? (
          <div className="flex justify-center py-16">
            <Loader2 className="size-6 animate-spin text-white/70" />
          </div>
        ) : selected && hasDetail ? (
          <ItineraryView trip={selected} />
        ) : selected ? (
          // The clicked trip exists but has no saved day-by-day plan — say so for
          // THIS trip instead of showing a different one.
          <div className="glass-panel mt-8 flex flex-col items-center gap-3 rounded-3xl px-6 py-14 text-center">
            <div
              aria-hidden
              className="size-16 rounded-2xl border border-white/15 bg-cover bg-center shadow-lg"
              style={{ backgroundImage: `url(${selectedImg})` }}
            />
            <h2 className="text-xl font-semibold text-white">{selected.destination}</h2>
            <p className="max-w-sm text-sm text-zinc-300">
              This trip doesn’t have a detailed day-by-day itinerary saved yet. Plan it in the AI
              Planner and tap “Save trip” to fill this in.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-2">
              <Button variant="outline" size="sm" onClick={backToList}>
                <ArrowLeft className="size-4" />
                All itineraries
              </Button>
              <Button render={<Link href="/ai-planner" />} size="sm">
                <Plus className="size-4" />
                Plan this trip
              </Button>
            </div>
          </div>
        ) : withItinerary.length > 0 ? (
          // Default landing: the browsable gallery of every saved itinerary.
          <TripPicker trips={withItinerary} onOpen={selectTrip} />
        ) : (
          <div className="glass-panel mt-8 rounded-3xl p-2">
            <EmptyState
              icon={CalendarRange}
              title="No itineraries yet"
              description="Plan a trip and tap “Save trip” — its day-by-day outline will appear here."
              className="border-white/15 bg-transparent"
              action={
                <Button render={<Link href="/ai-planner" />} size="sm">
                  <Plus className="size-4" />
                  Plan a trip
                </Button>
              }
            />
          </div>
        )}
      </div>
    </div>
  );
}
