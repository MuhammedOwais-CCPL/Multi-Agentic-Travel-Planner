"use client";

/**
 * Flight-route world visual.
 *
 * A stylised wireframe globe with latitude/longitude lines, scattered city dots,
 * and a great-circle arc between origin and destination. A tiny plane flies the
 * arc on a loop (native SVG animateMotion) and the arc draws itself in. Used as
 * the cinematic backdrop of the planning theatre. Purely decorative + aria-hidden
 * for the SVG; the origin/destination labels carry the meaning.
 */

import { MapPin, Plane } from "lucide-react";

function code(label?: string): string {
  if (!label) return "•••";
  const letters = label.replace(/[^a-zA-Z]/g, "");
  return (letters.slice(0, 3) || "•••").toUpperCase();
}

export function RouteGlobe({
  from,
  to,
  active = false,
}: {
  from?: string;
  to?: string;
  active?: boolean;
}) {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-[#0a1424]">
      {/* Aurora wash */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 opacity-60"
        style={{
          background:
            "radial-gradient(120% 100% at 50% 0%, color-mix(in oklch, var(--color-cyan) 18%, transparent), transparent 60%)",
        }}
      />

      <svg viewBox="0 0 800 260" className="relative h-44 w-full sm:h-52" aria-hidden>
        <defs>
          <linearGradient id="arc-grad" x1="0" x2="1">
            <stop offset="0%" stopColor="var(--color-cyan)" />
            <stop offset="50%" stopColor="var(--color-gold)" />
            <stop offset="100%" stopColor="var(--color-emerald)" />
          </linearGradient>
          <radialGradient id="globe-grad" cx="50%" cy="40%">
            <stop offset="0%" stopColor="rgba(255,255,255,0.06)" />
            <stop offset="100%" stopColor="rgba(255,255,255,0)" />
          </radialGradient>
        </defs>

        {/* Wireframe globe */}
        <g
          stroke="rgba(255,255,255,0.12)"
          strokeWidth="1"
          fill="none"
          transform="translate(400,150)"
        >
          <circle r="130" fill="url(#globe-grad)" />
          <circle r="130" />
          <ellipse rx="130" ry="44" />
          <ellipse rx="130" ry="86" />
          <ellipse rx="44" ry="130" />
          <ellipse rx="86" ry="130" />
          <line x1="-130" y1="0" x2="130" y2="0" />
        </g>

        {/* Scattered city dots */}
        <g fill="rgba(255,255,255,0.35)">
          {[
            [180, 120],
            [300, 90],
            [520, 110],
            [610, 160],
            [360, 200],
            [470, 70],
            [250, 175],
          ].map(([cx, cy], i) => (
            <circle key={i} cx={cx} cy={cy} r="2" />
          ))}
        </g>

        {/* Great-circle arc */}
        <path
          id="route-arc"
          d="M150,190 Q400,10 650,150"
          fill="none"
          stroke="url(#arc-grad)"
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeDasharray="6 8"
          className={active ? "[animation:dash_2.2s_linear_infinite]" : ""}
        />

        {/* Endpoints */}
        <circle cx="150" cy="190" r="5" fill="var(--color-cyan)" />
        <circle cx="650" cy="150" r="5" fill="var(--color-emerald)" />

        {/* Plane flying the arc */}
        <g fill="var(--color-gold)">
          <path d="M9,0 L-7,-6 L-2,0 L-7,6 Z" />
          {active && (
            <animateMotion
              dur="5s"
              repeatCount="indefinite"
              rotate="auto"
              keyPoints="0;1"
              keyTimes="0;1"
            >
              <mpath href="#route-arc" />
            </animateMotion>
          )}
        </g>
      </svg>

      {/* Origin → destination chips (carry the real meaning) */}
      <div className="absolute inset-x-0 bottom-0 flex items-center justify-between gap-2 p-3">
        <span className="glass inline-flex items-center gap-2 rounded-xl px-3 py-2">
          <MapPin className="text-cyan size-3.5" />
          <span className="leading-tight">
            <span className="tabular block text-sm font-semibold text-white">{code(from)}</span>
            <span className="block text-[1.025rem] text-zinc-400">{from ?? "Departure"}</span>
          </span>
        </span>
        <Plane className="text-gold size-4 shrink-0" />
        <span className="glass inline-flex items-center gap-2 rounded-xl px-3 py-2 text-right">
          <span className="leading-tight">
            <span className="tabular block text-sm font-semibold text-white">{code(to)}</span>
            <span className="block text-[1.025rem] text-zinc-400">{to ?? "Destination"}</span>
          </span>
          <MapPin className="text-emerald size-3.5" />
        </span>
      </div>
    </div>
  );
}
