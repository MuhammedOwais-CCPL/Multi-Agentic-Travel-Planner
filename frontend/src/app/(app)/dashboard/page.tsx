"use client";

/**
 * Dashboard — matches the reference: a full-bleed cinematic airplane backdrop
 * filling the whole content area (not a boxed hero), with a personal greeting, a
 * prominent "Where to next?" search, and an "Upcoming Adventures" row layered on
 * top. Shows the user's real saved trips when present; otherwise a few suggested
 * adventures so the page reads like the design.
 */

import { type FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { motion, useReducedMotion } from "framer-motion";
import {
  ArrowRight,
  Bookmark,
  CalendarDays,
  Diamond,
  MapPin,
  Sparkles,
} from "lucide-react";

import { tripsApi } from "@/lib/api";
import { sceneFor } from "@/lib/scene";
import { useAuthStore } from "@/store/use-auth-store";
import { placeId, useSavedStore } from "@/store/use-saved-store";

interface Adventure {
  title: string;
  date: string;
  img: string;
  /** Where tapping the card goes: a saved trip's itinerary, else the planner. */
  href: string;
}

const SUGGESTED: Adventure[] = [
  {
    title: "Japan Journey",
    date: "Mar 15 - Mar 25, 2024",
    img: "/scenery/japan-temple.jpg",
    href: "/ai-planner?q=Plan a trip to Japan",
  },
  {
    title: "Swiss Alps",
    date: "Apr 10 - Apr 18, 2024",
    img: "/scenery/alps.jpg",
    href: "/ai-planner?q=Plan a trip to the Swiss Alps",
  },
  {
    title: "Bali Escape",
    date: "May 5 - May 12, 2024",
    img: "/scenery/tropical.jpg",
    href: "/ai-planner?q=Plan a trip to Bali",
  },
];

function greeting(hour: number): string {
  if (hour < 12) return "Good morning";
  if (hour < 18) return "Good afternoon";
  return "Good evening";
}

function fmtRange(start: string | null, end: string | null): string {
  if (!start) return "Dates to be confirmed";
  const opts: Intl.DateTimeFormatOptions = { month: "short", day: "numeric", year: "numeric" };
  const s = new Date(start).toLocaleDateString(undefined, opts);
  return end ? `${s} - ${new Date(end).toLocaleDateString(undefined, opts)}` : s;
}

export default function DashboardPage() {
  const router = useRouter();
  const reduceMotion = useReducedMotion();
  const user = useAuthStore((s) => s.user);
  const name = user?.full_name?.split(" ")[0] ?? user?.username ?? "Explorer";
  const [hour] = useState(() => new Date().getHours());
  const [query, setQuery] = useState("");

  const savedPlaces = useSavedStore((s) => s.places);
  const hasHydrated = useSavedStore((s) => s.hasHydrated);
  const toggleSaved = useSavedStore((s) => s.toggle);
  const savedIds = new Set(savedPlaces.map((p) => p.id));

  const { data: trips = [] } = useQuery({ queryKey: ["trips"], queryFn: () => tripsApi.list() });

  const adventures: Adventure[] =
    trips.length > 0
      ? trips.slice(0, 3).map((t) => ({
          title: t.destination,
          date: fmtRange(t.departure_date, t.return_date),
          img: sceneFor(t.destination),
          // Real trips deep-link to their own itinerary (not a generic list).
          href: `/itineraries?trip=${t.id}`,
        }))
      : SUGGESTED;

  function onSearch(e: FormEvent) {
    e.preventDefault();
    router.push(query.trim() ? `/ai-planner?q=${encodeURIComponent(query.trim())}` : "/ai-planner");
  }

  return (
    // Break out of the app-shell's padding (incl. the pt-24 that clears the top
    // bar) so the photo fills the whole area, all the way up behind the bar.
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      {/* Full-bleed cinematic backdrop */}
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/airplane.jpg)" }}
      />
      {/* Match the reference: keep the photo bright and visible edge-to-edge —
        only a gentle grounding at the very bottom (so the cards read) and a soft
        left scrim for the hero text. No heavy fade-to-navy. */}
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/10 via-transparent to-[#060b16]/80"
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-r from-[#060b16]/45 via-transparent to-transparent"
      />
      {/* Subtle warm sunset wash to push the sky toward the reference's gold. */}
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-tr from-amber-500/10 via-transparent to-orange-400/10 mix-blend-soft-light"
      />

      {/* Content over the photo (pt clears the transparent top bar). */}
      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        <motion.div
          initial={reduceMotion ? false : { opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
        >
          <h1 className="flex items-center gap-3 text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
            {greeting(hour)}, {name}
            <Sparkles className="text-gold size-7 drop-shadow-[0_0_14px_rgba(240,190,90,0.6)] sm:size-8" />
          </h1>
          <p className="mt-3 text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
            Let&apos;s plan your next unforgettable journey
          </p>
        </motion.div>

        <motion.form
          onSubmit={onSearch}
          initial={reduceMotion ? false : { opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.08, ease: [0.22, 1, 0.36, 1] }}
          className="mt-10 max-w-4xl"
        >
          <div className="glass-panel focus-within:ring-cyan/40 flex items-center gap-4 rounded-3xl p-4 pl-7 transition-shadow focus-within:ring-2">
            <Diamond className="size-6 shrink-0 text-zinc-300/70" />
            <div className="min-w-0 flex-1">
              <label htmlFor="dash-search" className="block text-xl font-semibold text-white">
                Where to next?
              </label>
              <input
                id="dash-search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. 10 days in Japan in October with a budget of $2500. Love food, history and photography."
                aria-label="Describe your trip"
                className="mt-1 w-full bg-transparent text-base text-zinc-200 placeholder:text-zinc-400 focus:outline-none"
              />
            </div>
            <button
              type="submit"
              aria-label="Plan trip"
              className="focus-ring grid size-16 shrink-0 place-items-center rounded-full bg-gradient-to-br from-cyan-400 to-blue-500 text-white shadow-[0_0_30px_-4px_rgba(56,189,248,0.75)] transition-transform hover:scale-105"
            >
              <ArrowRight className="size-7" />
            </button>
          </div>
        </motion.form>

        {/* Upcoming Adventures */}
        <div className="mt-16 mb-5 flex items-center justify-between">
          <h2 className="text-xl font-semibold text-white">Upcoming Adventures</h2>
          <Link
            href="/trips"
            className="focus-ring text-cyan hover:text-cyan/80 rounded-md text-sm font-medium"
          >
            View all
          </Link>
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {adventures.map((a, i) => {
            const saved = hasHydrated && savedIds.has(placeId(a.title));
            return (
              <motion.div
                key={a.title}
                initial={reduceMotion ? false : { opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                whileHover={reduceMotion ? undefined : { y: -6 }}
                transition={{ duration: 0.5, delay: i * 0.08, ease: [0.22, 1, 0.36, 1] }}
                className="group relative h-60 overflow-hidden rounded-3xl border border-white/10 shadow-lg transition-shadow duration-300 hover:border-white/25 hover:shadow-[0_28px_70px_-24px_rgba(0,0,0,0.85)]"
              >
                <div
                  aria-hidden
                  className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
                  style={{ backgroundImage: `url(${a.img})` }}
                />
                <div className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/30 to-transparent" />

                {/* Full-card click → itinerary (real trip) or planner (suggestion). */}
                <Link
                  href={a.href}
                  aria-label={a.title}
                  className="focus-ring absolute inset-0 z-0"
                />

                {/* Save this destination for later. */}
                <button
                  type="button"
                  aria-label={saved ? `Remove ${a.title} from saved` : `Save ${a.title}`}
                  aria-pressed={saved}
                  onClick={() =>
                    toggleSaved({ id: placeId(a.title), city: a.title, img: a.img })
                  }
                  className="focus-ring glass absolute top-3.5 right-3.5 z-10 grid size-11 place-items-center rounded-full text-white/90 transition-colors hover:text-white"
                >
                  <Bookmark className={`size-[22px] ${saved ? "fill-gold text-gold" : ""}`} />
                </button>

                <div className="pointer-events-none absolute inset-x-0 bottom-0 flex items-end justify-between p-5">
                  <div>
                    <h3 className="text-xl font-semibold text-white drop-shadow-sm">{a.title}</h3>
                    <p className="mt-0.5 text-sm text-zinc-300">{a.date}</p>
                  </div>
                  <div className="flex gap-2">
                    <span className="glass grid size-10 place-items-center rounded-full text-white/80">
                      <MapPin className="size-5" />
                    </span>
                    <span className="glass grid size-10 place-items-center rounded-full text-white/80">
                      <CalendarDays className="size-5" />
                    </span>
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
