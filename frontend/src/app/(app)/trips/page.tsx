"use client";

/**
 * My Trips — the user's saved trips (real, per-user data).
 *
 * Full-bleed cinematic page (matching the reference): a coastal backdrop fills
 * the whole area, with the header, filter tabs and a grid of tall glass trip
 * cards layered on top. Each card shows a live countdown to departure (or an
 * "In progress" / status badge), a planning-progress bar, and links to the
 * itinerary and budget. Everything is driven by the user's *own* saved trips —
 * nothing here is hardcoded. Honest empty state when there are none.
 */

import Link from "next/link";
import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion, useReducedMotion } from "framer-motion";
import { Briefcase, CalendarRange, Loader2, MapPin, Plane, Plus, Trash2, Wallet } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { EmptyState } from "@/components/ui/empty-state";
import { type TripView, tripsApi } from "@/lib/api";
import { useDestinationImageFromLabel } from "@/lib/destination-image";
import { fmtShortDate } from "@/lib/format";

const FILTERS = ["All", "Active", "Past"] as const;
type Filter = (typeof FILTERS)[number];
type Bucket = Exclude<Filter, "All">;

// Display labels (the reference reads "All Trips"); the value stays "All".
const FILTER_LABEL: Record<Filter, string> = {
  All: "All Trips",
  Active: "Active",
  Past: "Past",
};

const PLANNED_PCT: Record<string, number> = {
  draft: 10,
  planning: 40,
  planned: 75,
  booked: 100,
  cancelled: 0,
};

/**
 * Shows a live countdown when departure is in the future, an "In progress" badge
 * while the trip is underway (today is between departure and return), else the
 * trip status. The current time lives in ticking state (lazy-initialised) so
 * render stays pure — no Date.now() in the render body.
 */
function DepartureBlock({
  departure,
  returnDate,
  status,
}: {
  departure: string | null;
  returnDate: string | null;
  status: string;
}) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);
  const target = departure ? new Date(departure).getTime() : 0;
  const ret = returnDate ? new Date(returnDate).getTime() : 0;

  if (departure && target > now) {
    const diff = Math.max(0, target - now);
    const cells = [
      { v: Math.floor(diff / 86_400_000), l: "Days" },
      { v: Math.floor(diff / 3_600_000) % 24, l: "Hours" },
      { v: Math.floor(diff / 60_000) % 60, l: "Min" },
      { v: Math.floor(diff / 1000) % 60, l: "Sec" },
    ];
    return (
      <div className="grid grid-cols-4 gap-2">
        {cells.map((c) => (
          <div key={c.l} className="glass rounded-xl py-2 text-center">
            <div className="tabular text-2xl leading-none font-bold text-white">
              {String(c.v).padStart(2, "0")}
            </div>
            <div className="mt-1 text-[0.975rem] tracking-wide text-zinc-300 uppercase">{c.l}</div>
          </div>
        ))}
      </div>
    );
  }

  // Trip is underway right now.
  if (departure && target <= now && (!ret || ret >= now)) {
    return (
      <span className="bg-emerald/15 text-emerald ring-emerald/30 inline-flex w-fit items-center gap-1.5 rounded-full px-3.5 py-1.5 text-sm font-semibold ring-1">
        <Plane className="size-4" />
        In progress
      </span>
    );
  }

  return (
    <span className="glass inline-flex w-fit items-center gap-1.5 rounded-full px-3.5 py-1.5 text-sm font-medium text-zinc-100 capitalize ring-1 ring-white/15">
      <MapPin className="text-gold size-4" />
      {status}
    </span>
  );
}

/**
 * Date-aware bucketing into two states:
 * Past = the trip has returned (or is explicitly completed/cancelled);
 * Active = upcoming or currently underway (departure ahead, travelling now, or
 * not scheduled yet).
 */
function bucket(t: TripView, now: number): Bucket {
  if (t.planning_status === "completed" || t.planning_status === "cancelled") return "Past";
  const ret = t.return_date ? new Date(t.return_date).getTime() : null;
  if (ret != null && ret < now) return "Past";
  return "Active";
}

function TripCard({
  trip,
  index,
  deleting,
  onDelete,
  reduceMotion,
}: {
  trip: TripView;
  index: number;
  deleting: boolean;
  onDelete: () => void;
  reduceMotion: boolean | null;
}) {
  const start = fmtShortDate(trip.departure_date);
  const end = fmtShortDate(trip.return_date);
  const pct = PLANNED_PCT[trip.planning_status] ?? 50;
  const bg = useDestinationImageFromLabel(trip.destination);

  return (
    <motion.div
      initial={reduceMotion ? false : { opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={reduceMotion ? undefined : { y: -6 }}
      transition={{ duration: 0.5, delay: index * 0.06, ease: [0.22, 1, 0.36, 1] }}
      className="glass-panel group relative flex min-h-[26rem] flex-col overflow-hidden rounded-3xl border border-white/12 shadow-xl transition-shadow duration-300 hover:shadow-[0_30px_80px_-30px_rgba(0,0,0,0.85)]"
    >
      <div
        aria-hidden
        className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-105"
        style={{ backgroundImage: `url(${bg})` }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/55 to-[#060b16]/10"
      />

      {/* Top controls: a luggage chip (left) and delete (right). */}
      <div className="relative flex items-start justify-between p-4">
        <span className="glass grid size-12 place-items-center rounded-full text-white/85">
          <Briefcase className="size-6" />
        </span>
        <button
          type="button"
          onClick={onDelete}
          disabled={deleting}
          aria-label={`Delete ${trip.destination} trip`}
          className="focus-ring glass grid size-12 place-items-center rounded-full text-white/85 transition-colors hover:bg-rose-500/20 hover:text-rose-200"
        >
          {deleting ? <Loader2 className="size-6 animate-spin" /> : <Trash2 className="size-6" />}
        </button>
      </div>

      {/* Bottom content sits over the darker lower half of the photo. */}
      <div className="relative mt-auto flex flex-col gap-3 p-5 pt-0">
        <div>
          <h3 className="text-xl font-semibold text-white drop-shadow-sm">{trip.destination}</h3>
          <p className="mt-0.5 flex items-center gap-1.5 text-xs text-zinc-300">
            <CalendarRange className="text-cyan size-3.5" />
            {start ? `${start}${end ? ` – ${end}` : ""}` : "Dates TBD"}
          </p>
        </div>

        <DepartureBlock
          departure={trip.departure_date}
          returnDate={trip.return_date}
          status={trip.planning_status}
        />

        <div>
          <div className="mb-1.5 flex items-center justify-between text-xs text-zinc-200">
            <span>{pct}% Planned</span>
            {trip.total_budget != null && (
              <span className="inline-flex items-center gap-1">
                <Wallet className="text-emerald size-3.5" />
                {trip.currency} {trip.total_budget.toFixed(0)}
              </span>
            )}
          </div>
          <span className="block h-2 overflow-hidden rounded-full bg-white/15">
            <span
              className="block h-full rounded-full bg-gradient-to-r from-cyan-400 via-violet-500 to-fuchsia-500"
              style={{ width: `${pct}%` }}
            />
          </span>
        </div>

        <div className="flex items-center gap-2">
          <Link
            href={`/itineraries?trip=${trip.id}`}
            className="focus-ring glass inline-flex h-11 flex-1 items-center justify-center rounded-xl text-sm font-medium text-white transition-colors hover:bg-white/15"
          >
            View Details
          </Link>
          <Link
            href={`/budget?trip=${trip.id}`}
            aria-label={`View ${trip.destination} budget`}
            className="focus-ring glass grid size-11 shrink-0 place-items-center rounded-xl text-white/85 transition-colors hover:text-white"
          >
            <Wallet className="size-4" />
          </Link>
        </div>
      </div>
    </motion.div>
  );
}

export default function TripsPage() {
  const queryClient = useQueryClient();
  const reduceMotion = useReducedMotion();
  const [deleting, setDeleting] = useState<string | null>(null);
  // The trip queued for deletion — opening the confirm dialog. Null = closed.
  const [pendingDelete, setPendingDelete] = useState<TripView | null>(null);
  const [filter, setFilter] = useState<Filter>("All");
  // Snapshot "now" once for bucketing; render stays pure (the per-card countdown
  // ticks in its own state).
  const [now] = useState(() => Date.now());

  const {
    data: trips = [],
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["trips"],
    queryFn: () => tripsApi.list(),
    // Always refetch when landing here so a just-planned trip (auto-saved
    // server-side) shows up immediately without a hard refresh.
    refetchOnMount: "always",
  });

  const removeMutation = useMutation({
    mutationFn: (id: string) => tripsApi.remove(id),
    onMutate: (id: string) => setDeleting(id),
    onSuccess: (_d, id) => {
      queryClient.setQueryData<TripView[]>(["trips"], (p) => (p ?? []).filter((t) => t.id !== id));
      toast.success("Trip removed.");
    },
    onError: () => toast.error("Could not delete that trip."),
    onSettled: () => setDeleting(null),
  });

  function confirmDelete() {
    if (!pendingDelete) return;
    removeMutation.mutate(pendingDelete.id);
    setPendingDelete(null);
  }

  useEffect(() => {
    if (isError) toast.error("Could not load your trips.");
  }, [isError]);

  const shown = filter === "All" ? trips : trips.filter((t) => bucket(t, now) === filter);

  return (
    // Full-bleed: break out of the shell padding so the coastal photo fills the
    // whole content area, all the way up behind the transparent top bar.
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/beach.jpg)" }}
      />
      {/* Keep the photo bright and visible (reference) with only a gentle grounding
        at the bottom and a soft left scrim for the header text. */}
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/15 via-[#060b16]/35 to-[#060b16]/90"
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-r from-[#060b16]/45 via-transparent to-transparent"
      />

      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        {/* Header */}
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
              My Trips
            </h1>
            <p className="mt-2 text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
              Your adventure collection
            </p>
          </div>
          <Link
            href="/ai-planner"
            className="focus-ring glass inline-flex items-center gap-2.5 rounded-2xl px-6 py-3 text-[1.325rem] font-semibold text-white transition-colors hover:bg-white/12"
          >
            <Plus className="size-[18px]" />
            New Trip
          </Link>
        </div>

        {/* Filter tabs */}
        {trips.length > 0 && (
          <div className="mt-8 flex flex-wrap gap-2.5">
            {FILTERS.map((f) => (
              <button
                key={f}
                type="button"
                onClick={() => setFilter(f)}
                aria-pressed={filter === f}
                className={`focus-ring rounded-full px-5 py-2.5 text-[1.325rem] font-semibold transition-colors ${
                  filter === f
                    ? "bg-white/90 text-[#060b16]"
                    : "glass text-zinc-200 hover:text-white"
                }`}
              >
                {FILTER_LABEL[f]}
              </button>
            ))}
          </div>
        )}

        {/* Trips */}
        <div className="mt-8">
          {isLoading ? (
            <div className="flex justify-center py-16">
              <Loader2 className="size-6 animate-spin text-white/70" />
            </div>
          ) : shown.length === 0 ? (
            <div className="glass-panel rounded-3xl p-2">
              <EmptyState
                icon={Briefcase}
                title={trips.length === 0 ? "No trips yet" : `No ${filter.toLowerCase()} trips`}
                description="Plan a trip with the AI planner and tap “Save trip” — it'll show up here."
                className="border-white/15 bg-transparent"
                action={
                  <Button render={<Link href="/ai-planner" />} size="sm">
                    <Plus className="size-4" />
                    Plan a trip
                  </Button>
                }
              />
            </div>
          ) : (
            <div className="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
              {shown.map((t, i) => (
                <TripCard
                  key={t.id}
                  trip={t}
                  index={i}
                  deleting={deleting === t.id}
                  onDelete={() => setPendingDelete(t)}
                  reduceMotion={reduceMotion}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      <ConfirmDialog
        open={pendingDelete !== null}
        onOpenChange={(open) => !open && setPendingDelete(null)}
        title="Delete this trip?"
        description={
          <>
            This permanently removes your{" "}
            <span className="font-medium text-white">{pendingDelete?.destination}</span> trip —
            its itinerary, budget and saved recommendations. This can’t be undone.
          </>
        }
        confirmLabel="Delete trip"
        onConfirm={confirmDelete}
      />
    </div>
  );
}
