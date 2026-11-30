"use client";

/**
 * Ambient atmosphere for the dashboard: softly drifting light particles and a
 * tiny plane that occasionally flies across leaving a faint glow. Purely
 * decorative (aria-hidden), pointer-events-none, and disabled under reduce-motion.
 */

import { Plane } from "lucide-react";
import { useReducedMotion } from "framer-motion";

// Fixed positions/delays keep render deterministic (no hydration mismatch).
const PARTICLES = [
  { left: "8%", top: "30%", delay: "0s", dur: "9s", size: 3 },
  { left: "22%", top: "60%", delay: "1.5s", dur: "11s", size: 2 },
  { left: "40%", top: "20%", delay: "3s", dur: "10s", size: 4 },
  { left: "57%", top: "70%", delay: "0.8s", dur: "12s", size: 2 },
  { left: "70%", top: "35%", delay: "2.2s", dur: "9.5s", size: 3 },
  { left: "85%", top: "55%", delay: "4s", dur: "13s", size: 2 },
  { left: "92%", top: "25%", delay: "1s", dur: "10.5s", size: 3 },
];

export function AmbientFX() {
  const prefersReducedMotion = useReducedMotion();
  if (prefersReducedMotion) return null;

  return (
    <div aria-hidden className="pointer-events-none absolute inset-0 overflow-hidden">
      {PARTICLES.map((p, i) => (
        <span
          key={i}
          className="absolute rounded-full bg-white/50 blur-[1px]"
          style={{
            left: p.left,
            top: p.top,
            width: p.size,
            height: p.size,
            animation: `drift-up ${p.dur} ease-in-out ${p.delay} infinite`,
          }}
        />
      ))}
      {/* Occasional plane crossing the sky, leaving a glow trail. */}
      <span className="animate-fly-across absolute top-0 left-0">
        <span className="relative">
          <span className="bg-gold/40 absolute top-1/2 right-3 h-px w-24 -translate-y-1/2 blur-[2px]" />
          <Plane className="text-gold size-4 drop-shadow-[0_0_8px_rgba(212,175,86,0.6)]" />
        </span>
      </span>
    </div>
  );
}
