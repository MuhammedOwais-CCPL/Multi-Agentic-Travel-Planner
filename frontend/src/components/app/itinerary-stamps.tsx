"use client";

/**
 * Passport-stamp itinerary.
 *
 * Renders the planner agent's real day-by-day outline as boarding-pass / passport
 * pages: a destination-photo banner, then one ticket-stub card per day with an
 * animated ink "stamp" that presses into view. Day text comes straight from the
 * backend (no fabricated days). Motion is disabled under "reduce motion".
 */

import { Plane } from "lucide-react";
import { motion, useReducedMotion } from "framer-motion";

import { destinationCode } from "@/lib/scene";

function PassportStamp({ code, animate }: { code: string; animate: boolean }) {
  const prefersReducedMotion = useReducedMotion();
  return (
    <motion.div
      aria-hidden
      initial={prefersReducedMotion || !animate ? false : { opacity: 0, scale: 1.5, rotate: -24 }}
      animate={{ opacity: 1, scale: 1, rotate: -8 }}
      transition={{ type: "spring", stiffness: 220, damping: 14, delay: 0.15 }}
      className="text-gold/90 relative grid size-20 shrink-0 place-items-center rounded-full border-2 border-dashed border-current"
    >
      <span className="absolute inset-1.5 rounded-full border border-current/60" />
      <span className="text-center leading-none">
        <Plane className="mx-auto size-3" />
        <span className="tabular mt-1 block text-base font-bold tracking-wider">{code}</span>
        <span className="mt-0.5 block text-[0.825rem] tracking-[0.22em]">ADMITTED</span>
      </span>
    </motion.div>
  );
}

export function ItineraryStamps({
  days,
  destination,
  scene,
}: {
  days: string[];
  destination?: string;
  scene: string;
}) {
  const prefersReducedMotion = useReducedMotion();
  const code = destinationCode(destination);
  if (days.length === 0) return null;

  return (
    <div className="space-y-3">
      {/* Destination banner — the results background changes per destination. */}
      <div className="relative h-28 overflow-hidden rounded-2xl border border-white/10">
        <div
          className="absolute inset-0 bg-cover bg-center"
          style={{ backgroundImage: `url(${scene})` }}
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#060b16] via-[#060b16]/60 to-transparent" />
        <div className="relative flex h-full items-center justify-between px-4">
          <div>
            <p className="text-[1.075rem] tracking-[0.25em] text-zinc-300 uppercase">
              Your itinerary
            </p>
            <p className="mt-1 text-lg font-semibold text-white">
              {destination ? `Journey to ${destination}` : "Your journey"}
            </p>
          </div>
          <span className="glass text-cyan tabular hidden rounded-xl px-3 py-2 text-sm font-semibold sm:block">
            {days.length} days
          </span>
        </div>
      </div>

      {/* One passport page per day. */}
      <ol className="space-y-3">
        {days.map((day, i) => (
          <motion.li
            key={i}
            initial={prefersReducedMotion ? false : { opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45, delay: 0.08 * i, ease: [0.22, 1, 0.36, 1] }}
            className="glass-panel relative flex overflow-hidden rounded-2xl"
          >
            {/* Ticket-stub perforation */}
            <div className="relative flex flex-col items-center justify-center border-r border-dashed border-white/15 bg-white/5 px-4 py-5">
              <span className="text-[0.975rem] tracking-widest text-zinc-400">DAY</span>
              <span className="tabular text-3xl font-bold text-white">
                {String(i + 1).padStart(2, "0")}
              </span>
              {/* notches */}
              <span className="absolute -top-2 -right-2 size-4 rounded-full bg-[#060b16]" />
              <span className="absolute -right-2 -bottom-2 size-4 rounded-full bg-[#060b16]" />
            </div>

            <div className="flex flex-1 items-center gap-3 p-4">
              <div className="min-w-0 flex-1">
                <p className="text-sm leading-relaxed text-zinc-100">{day}</p>
              </div>
              <PassportStamp code={code} animate={i < 4} />
            </div>
          </motion.li>
        ))}
      </ol>
    </div>
  );
}
