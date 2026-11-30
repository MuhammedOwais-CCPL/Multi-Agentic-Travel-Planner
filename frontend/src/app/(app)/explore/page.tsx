"use client";

/**
 * Explore — destination discovery across the capital city of every country.
 *
 * The catalogue is fetched dynamically from the backend (an open countries
 * dataset, cached) — not a hardcoded list — so it stays current and broad
 * (~200 destinations). Category filters + live text search run client-side over
 * the fetched set. Each card shows a real city photo (resolved via Wikipedia)
 * and hands off to the AI planner pre-filled. No fabricated ratings or numbers.
 */

import { type FormEvent, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { Heart, Loader2, Search, Sparkles } from "lucide-react";

import { type DestinationView, destinationsApi } from "@/lib/api";
import { useDestinationImage } from "@/lib/destination-image";
import { placeId, type SavedPlace, useSavedStore } from "@/store/use-saved-store";

const CATEGORIES = ["All", "Beach", "Mountain", "City", "Cultural", "Adventure"] as const;
type Category = (typeof CATEGORIES)[number];

function DestinationCard({
  d,
  saved,
  onPlan,
  onToggleSaved,
}: {
  d: DestinationView;
  saved: boolean;
  onPlan: (city: string, country: string) => void;
  onToggleSaved: (place: SavedPlace) => void;
}) {
  const img = useDestinationImage(d.city, d.country);

  return (
    <div className="group relative h-56 overflow-hidden rounded-2xl border border-white/10">
      <div
        aria-hidden
        className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
        style={{ backgroundImage: `url(${img})` }}
      />
      <div className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/30 to-transparent" />

      {/* Full-card click → plan this destination. */}
      <button
        type="button"
        aria-label={`Plan a trip to ${d.city}`}
        onClick={() => onPlan(d.city, d.country)}
        className="focus-ring absolute inset-0 z-0"
      />

      <span className="pointer-events-none absolute top-3 left-3 inline-flex items-center gap-2 rounded-full bg-[#060b16]/75 px-3.5 py-1.5 text-sm font-semibold text-white ring-1 ring-white/20 backdrop-blur-sm">
        {d.flag_url && (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={d.flag_url} alt="" className="h-3.5 w-[22px] rounded-[2px] object-cover" />
        )}
        {d.category}
      </span>

      {/* Save / unsave. */}
      <button
        type="button"
        aria-label={saved ? `Remove ${d.city} from saved` : `Save ${d.city}`}
        aria-pressed={saved}
        onClick={() =>
          onToggleSaved({
            id: placeId(d.city),
            city: d.city,
            country: d.country,
            tagline: d.tagline,
            img,
          })
        }
        className="focus-ring glass absolute top-3 right-3 z-10 grid size-9 place-items-center rounded-full text-white/90 hover:text-white"
      >
        <Heart className={`size-[18px] ${saved ? "fill-rose-500 text-rose-500" : ""}`} />
      </button>

      <div className="pointer-events-none absolute inset-x-0 bottom-0 p-4">
        <div className="flex items-baseline justify-between gap-2">
          <h3 className="truncate text-lg font-semibold text-white">{d.city}</h3>
          <span className="shrink-0 text-xs text-zinc-300">{d.country}</span>
        </div>
        <p className="mt-0.5 line-clamp-1 text-sm text-zinc-300">{d.tagline}</p>
        <span className="text-gold mt-2 inline-flex items-center gap-1 text-xs font-medium opacity-0 transition-opacity group-hover:opacity-100">
          <Sparkles className="size-3.5" /> Plan a trip here
        </span>
      </div>
    </div>
  );
}

export default function ExplorePage() {
  const router = useRouter();
  const [category, setCategory] = useState<Category>("All");
  const [query, setQuery] = useState("");

  const savedPlaces = useSavedStore((s) => s.places);
  const hasHydrated = useSavedStore((s) => s.hasHydrated);
  const toggleSaved = useSavedStore((s) => s.toggle);
  const savedIds = new Set(savedPlaces.map((p) => p.id));

  const { data: destinations = [], isLoading } = useQuery({
    queryKey: ["destinations"],
    queryFn: () => destinationsApi.list({ limit: 500 }),
    staleTime: 1000 * 60 * 60, // country data is stable; cache for the session
  });

  const q = query.trim().toLowerCase();
  const shown = useMemo(
    () =>
      destinations.filter(
        (d) =>
          (category === "All" || d.category === category) &&
          (!q || d.city.toLowerCase().includes(q) || d.country.toLowerCase().includes(q)),
      ),
    [destinations, category, q],
  );

  function plan(city: string, country?: string) {
    // A richer generic prompt so the destination genuinely drives a full sample
    // itinerary (not a bare "plan a trip"). `assume=1` lets the planner fill in
    // sensible defaults and produce a real plan immediately — the traveller can
    // then refine dates/budget from there instead of landing on a question form.
    // `dest` passes the city as a *structured* field so the plan is guaranteed to
    // specialize to it (not left to free-text parsing).
    const place = country ? `${city}, ${country}` : city;
    const prompt =
      `Plan a 5-day trip to ${place}. Recommend the best time to visit, the ` +
      `top attractions and neighbourhoods, standout local food, and a ` +
      `day-by-day itinerary.`;
    const qs = new URLSearchParams({ q: prompt, assume: "1", dest: city });
    router.push(`/ai-planner?${qs.toString()}`);
  }

  function onSearch(e: FormEvent) {
    e.preventDefault();
    if (shown[0]) plan(shown[0].city, shown[0].country);
  }

  return (
    <div className="space-y-6">
      {/* Hero search */}
      <section className="relative overflow-hidden rounded-3xl border border-white/10">
        <div
          aria-hidden
          className="absolute inset-0 bg-cover bg-center"
          style={{ backgroundImage: "url(/scenery/tropical.jpg)" }}
        />
        <div
          aria-hidden
          className="absolute inset-0 bg-gradient-to-tr from-[#060b16] via-[#060b16]/80 to-[#060b16]/40"
        />
        <div className="relative p-8 sm:p-10">
          <p className="text-[1.075rem] tracking-[0.25em] text-zinc-300 uppercase">
            Find your next trip
          </p>
          <h2 className="mt-2 text-3xl font-semibold text-white sm:text-4xl">
            Explore destinations
          </h2>
          <form onSubmit={onSearch} className="mt-5 max-w-xl">
            <div className="glass-panel focus-within:ring-cyan/40 flex items-center gap-2 rounded-2xl px-4 py-2 transition-shadow focus-within:ring-2">
              <Search className="size-4 shrink-0 text-zinc-400" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search any capital city or country…"
                aria-label="Search destinations"
                className="h-9 min-w-0 flex-1 bg-transparent text-sm text-white placeholder:text-zinc-400 focus:outline-none"
              />
            </div>
          </form>
          <div className="mt-4 flex flex-wrap gap-2">
            {CATEGORIES.map((c) => (
              <button
                key={c}
                type="button"
                onClick={() => setCategory(c)}
                className={`focus-ring rounded-full px-4 py-2 text-[1.325rem] font-medium transition-colors ${
                  category === c
                    ? "bg-white font-semibold text-[#060b16]"
                    : "glass text-zinc-200 hover:text-white"
                }`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Destination grid */}
      {isLoading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="text-muted-foreground size-6 animate-spin" />
        </div>
      ) : shown.length === 0 ? (
        <p className="text-muted-foreground py-12 text-center text-sm">
          No destinations match “{query}”. Try another search or category.
        </p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {shown.map((d) => (
            <DestinationCard
              key={d.slug + d.country_code}
              d={d}
              saved={hasHydrated && savedIds.has(placeId(d.city))}
              onPlan={plan}
              onToggleSaved={toggleSaved}
            />
          ))}
        </div>
      )}

      {/* Honest catalogue stats (real counts, no fabricated numbers) */}
      <div className="bg-card grid grid-cols-2 gap-4 rounded-2xl border p-6 text-center sm:grid-cols-3">
        <div>
          <p className="tabular text-2xl font-bold">{destinations.length}</p>
          <p className="text-muted-foreground text-xs">Destinations</p>
        </div>
        <div>
          <p className="tabular text-2xl font-bold">{CATEGORIES.length - 1}</p>
          <p className="text-muted-foreground text-xs">Categories</p>
        </div>
        <div className="col-span-2 sm:col-span-1">
          <p className="tabular text-2xl font-bold">9</p>
          <p className="text-muted-foreground text-xs">AI agents per plan</p>
        </div>
      </div>
    </div>
  );
}
