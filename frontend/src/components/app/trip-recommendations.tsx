"use client";

/**
 * Renders the full agent recommendations saved with a trip — the same
 * flights / stays / food / attractions / transport shown on the AI Planner, so a
 * saved itinerary is complete, not just the day-by-day plan. Pure presentation of
 * real, persisted data (no fabrication); returns null when there's nothing saved.
 */

import {
  Camera,
  ExternalLink,
  Hotel,
  type LucideIcon,
  Plane,
  Sparkles,
  Star,
  TrainFront,
  UtensilsCrossed,
} from "lucide-react";

import type { TripRecommendations } from "@/lib/api";

function SourceBadge({ isLive }: { isLive?: boolean }) {
  return (
    <span
      className={`rounded-full px-1.5 py-0.5 text-[10px] font-medium ${
        isLive ? "bg-emerald/15 text-emerald" : "bg-white/10 text-zinc-400"
      }`}
    >
      {isLive ? "Live" : "Estimated"}
    </span>
  );
}

function BookLink({ href, label }: { href?: string | null; label: string }) {
  if (!href) return null;
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="text-cyan inline-flex items-center gap-0.5 text-xs font-medium hover:underline"
    >
      {label}
      <ExternalLink className="size-3" />
    </a>
  );
}

function Reason({ reason }: { reason?: string | null }) {
  if (!reason) return null;
  return (
    <div className="border-gold/25 bg-gold/5 mb-3 rounded-xl border p-3">
      <div className="mb-1 flex items-center gap-1.5">
        <Sparkles className="text-gold size-3.5" />
        <span className="text-gold text-[0.7rem] font-semibold tracking-wide uppercase">
          Why I picked this
        </span>
      </div>
      <p className="text-xs leading-relaxed text-zinc-200">{reason}</p>
    </div>
  );
}

function Section({
  icon: Icon,
  tint,
  title,
  isLive,
  note,
  children,
}: {
  icon: LucideIcon;
  tint: string;
  title: string;
  isLive?: boolean;
  note?: string | null;
  children: React.ReactNode;
}) {
  return (
    <section className="glass-panel rounded-2xl p-4">
      <div className="mb-2 flex items-center gap-2">
        <Icon className={`size-4 ${tint}`} />
        <span className="text-sm font-medium text-white">{title}</span>
        <SourceBadge isLive={isLive} />
      </div>
      {children}
      {note && <p className="mt-2 text-[11px] text-zinc-500">{note}</p>}
    </section>
  );
}

function PhotoCard({
  name,
  image,
  rating,
  meta,
  href,
}: {
  name: string;
  image?: string | null;
  rating?: number | null;
  meta?: string | null;
  href?: string | null;
}) {
  return (
    <div className="group relative overflow-hidden rounded-2xl border border-white/10 bg-white/5">
      <div className="relative h-36 w-full overflow-hidden">
        {image ? (
          <div
            className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
            style={{ backgroundImage: `url(${image})` }}
          />
        ) : (
          <div className="from-cyan/20 to-emerald/20 absolute inset-0 bg-gradient-to-br" />
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/20 to-transparent" />
        {rating != null && (
          <span className="glass absolute top-2 right-2 inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium text-white">
            <Star className="size-3 fill-current text-amber-300" /> {rating}
          </span>
        )}
        <div className="absolute inset-x-0 bottom-0 p-3">
          <p className="truncate text-sm font-semibold text-white">{name}</p>
          {meta && <p className="truncate text-xs text-zinc-300">{meta}</p>}
        </div>
      </div>
      {href && (
        <div className="p-2.5">
          <BookLink href={href} label="View on map" />
        </div>
      )}
    </div>
  );
}

export function TripRecommendationsView({
  recommendations,
}: {
  recommendations?: TripRecommendations;
}) {
  if (!recommendations) return null;
  const { flights, flight_pick, hotels, hotel_pick, restaurants, attractions, transport } =
    recommendations;

  const hasAny =
    (flights?.options?.length ?? 0) > 0 ||
    (hotels?.options?.length ?? 0) > 0 ||
    (restaurants?.options?.length ?? 0) > 0 ||
    (attractions?.options?.length ?? 0) > 0 ||
    !!transport?.summary;
  if (!hasAny) return null;

  return (
    <div className="mt-6 space-y-5">
      <h3 className="flex items-center gap-2 text-lg font-semibold text-white">
        <Sparkles className="text-gold size-5" />
        From your plan
      </h3>

      {attractions && attractions.options.length > 0 && (
        <Section
          icon={Camera}
          tint="text-cyan"
          title="Attractions to explore"
          isLive={attractions.is_live}
          note={attractions.note}
        >
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {attractions.options.slice(0, 6).map((a, i) => (
              <PhotoCard
                key={i}
                name={a.name}
                image={a.image_url}
                rating={a.rating}
                meta={a.category || a.address}
                href={a.maps_url}
              />
            ))}
          </div>
        </Section>
      )}

      {restaurants && restaurants.options.length > 0 && (
        <Section
          icon={UtensilsCrossed}
          tint="text-emerald"
          title="Where to eat"
          isLive={restaurants.is_live}
          note={restaurants.note}
        >
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {restaurants.options.slice(0, 6).map((r, i) => (
              <PhotoCard
                key={i}
                name={r.name}
                image={r.image_url}
                rating={r.rating}
                meta={[r.cuisine, r.price_level].filter(Boolean).join(" · ") || null}
                href={r.maps_url}
              />
            ))}
          </div>
        </Section>
      )}

      <div className="grid gap-5 lg:grid-cols-2">
        {flights && flights.options.length > 0 && (
          <Section
            icon={Plane}
            tint="text-cyan"
            title="Flights"
            isLive={flights.is_live}
            note={flights.note}
          >
            <Reason reason={flight_pick?.reason} />
            <ul className="space-y-2">
              {flights.options.slice(0, 3).map((f, i) => (
                <li key={i} className="space-y-0.5 text-sm text-zinc-200">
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
            </ul>
          </Section>
        )}

        {hotels && hotels.options.length > 0 && (
          <Section
            icon={Hotel}
            tint="text-gold"
            title="Stays"
            isLive={hotels.is_live}
            note={hotels.note}
          >
            <Reason reason={hotel_pick?.reason} />
            <ul className="space-y-2">
              {hotels.options.slice(0, 3).map((h, i) => (
                <li key={i} className="flex items-center gap-3 text-sm text-zinc-200">
                  {h.image_url && (
                    <span
                      aria-hidden
                      className="size-12 shrink-0 rounded-lg border border-white/10 bg-cover bg-center"
                      style={{ backgroundImage: `url(${h.image_url})` }}
                    />
                  )}
                  <div className="min-w-0 flex-1">
                    <p className="truncate font-medium text-white">{h.name}</p>
                    <p className="truncate text-xs text-zinc-400">
                      {[h.area, h.rating ? `${h.rating}★` : null].filter(Boolean).join(" · ")}
                    </p>
                    <BookLink href={h.booking_url} label="Book" />
                  </div>
                  {h.price_per_night != null && (
                    <span className="shrink-0 text-sm font-medium text-white">
                      {h.currency} {h.price_per_night.toFixed(0)}
                    </span>
                  )}
                </li>
              ))}
            </ul>
          </Section>
        )}
      </div>

      {transport?.summary && (
        <Section icon={TrainFront} tint="text-emerald" title="Getting around" isLive={false}>
          <p className="text-sm text-zinc-200">{transport.summary}</p>
          {transport.tips && transport.tips.length > 0 && (
            <ul className="mt-2 space-y-1">
              {transport.tips.slice(0, 4).map((t, i) => (
                <li key={i} className="flex gap-2 text-xs text-zinc-300">
                  <span className="text-emerald">•</span>
                  {t}
                </li>
              ))}
            </ul>
          )}
        </Section>
      )}
    </div>
  );
}
