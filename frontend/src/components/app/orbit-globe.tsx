"use client";

/**
 * Realistic rotating Earth with destination pins.
 *
 * Uses NASA's public-domain "Blue Marble" photograph as the planet, slowly
 * rotated for life, wrapped in an atmospheric glow. Destination pins float over
 * the disc; hovering reveals the label, clicking plans a trip there.
 */

import { useRouter } from "next/navigation";
import { useReducedMotion } from "framer-motion";

// Pin anchor points (as % of the disc) so labels sit over land/ocean nicely.
const PIN_SPOTS = [
  { x: "38%", y: "30%" },
  { x: "64%", y: "44%" },
  { x: "30%", y: "60%" },
  { x: "58%", y: "70%" },
  { x: "22%", y: "42%" },
  { x: "72%", y: "26%" },
];

export function OrbitGlobe({ destinations = [] }: { destinations?: string[] }) {
  const router = useRouter();
  const prefersReducedMotion = useReducedMotion();
  const pins = (destinations.length ? destinations : ["Tokyo", "Paris", "Santorini"]).slice(0, 6);

  return (
    <div className="relative grid aspect-square w-full max-w-[300px] place-items-center">
      {/* Atmospheric glow behind the planet. */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 rounded-full opacity-70 blur-2xl"
        style={{
          background:
            "radial-gradient(circle at 50% 50%, color-mix(in oklch, var(--color-cyan) 55%, transparent), transparent 62%)",
        }}
      />

      {/* The Earth itself: a real photo, slowly rotating. */}
      <div className="relative aspect-square w-[88%] overflow-hidden rounded-full shadow-[0_0_60px_-10px_rgba(56,189,248,0.55)] ring-1 ring-white/10">
        <div
          aria-hidden
          className={`absolute inset-0 rounded-full bg-cover bg-center ${
            prefersReducedMotion ? "" : "animate-spin-slow"
          }`}
          style={{ backgroundImage: "url(/scenery/earth.jpg)" }}
        />
        {/* Soft terminator/shadow for spherical depth. */}
        <div
          aria-hidden
          className="absolute inset-0 rounded-full"
          style={{
            background:
              "radial-gradient(circle at 36% 32%, rgba(255,255,255,0.22), transparent 42%), radial-gradient(circle at 70% 75%, rgba(2,6,20,0.65), transparent 60%)",
          }}
        />
      </div>

      {/* Destination pins floating over the disc. */}
      {pins.map((name, i) => {
        const spot = PIN_SPOTS[i % PIN_SPOTS.length];
        return (
          <button
            key={`${name}-${i}`}
            type="button"
            onClick={() =>
              router.push(`/ai-planner?q=${encodeURIComponent(`Plan a trip to ${name}`)}`)
            }
            style={{ left: spot.x, top: spot.y }}
            className="group absolute -translate-x-1/2 -translate-y-1/2"
            aria-label={`Plan a trip to ${name}`}
          >
            <span className="bg-gold/30 absolute inset-0 -m-2 animate-ping rounded-full" />
            <span className="bg-gold ring-gold/40 relative block size-2.5 rounded-full ring-4" />
            <span className="glass absolute bottom-4 left-1/2 -translate-x-1/2 rounded-full px-2 py-0.5 text-[16px] whitespace-nowrap text-white opacity-0 transition-opacity group-hover:opacity-100">
              {name}
            </span>
          </button>
        );
      })}
    </div>
  );
}
