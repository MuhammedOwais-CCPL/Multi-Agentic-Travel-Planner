/**
 * Hero product showpiece.
 *
 * A faux "app window" that shows the core promise of the product: a traveler's
 * request, specialist AI agents collaborating on it, the resulting itinerary,
 * and a proprietary Trip Health Score. Pure markup + CSS (no JS), so it is
 * cheap to render and works as a server component. Decorative only — hidden
 * from assistive tech via aria-hidden.
 */

import { BedDouble, Plane, Sparkles, UtensilsCrossed, Wallet } from "lucide-react";

const AGENTS = [
  { label: "Destination", icon: Sparkles },
  { label: "Flights", icon: Plane },
  { label: "Stay", icon: BedDouble },
  { label: "Food", icon: UtensilsCrossed },
  { label: "Budget", icon: Wallet },
] as const;

const ITINERARY = [
  { time: "09:30", title: "Fushimi Inari, before the crowds", tag: "Culture" },
  { time: "13:00", title: "Omakase lunch in Gion", tag: "Food" },
  { time: "16:30", title: "Tea ceremony + Kamo riverside", tag: "Slow" },
] as const;

const HEALTH = [
  { label: "Budget fit", value: 96 },
  { label: "Your interests", value: 94 },
  { label: "Pace balance", value: 88 },
] as const;

export function ProductPreview() {
  // Trip Health Score ring geometry.
  const score = 94;
  const radius = 30;
  const circumference = 2 * Math.PI * radius;
  const dash = (score / 100) * circumference;

  return (
    <div aria-hidden className="relative w-full">
      {/* Soft reflected glow under the panel. */}
      <div
        className="absolute -inset-x-6 -top-6 -bottom-10 -z-10 rounded-[2rem] opacity-60 blur-2xl"
        style={{
          background:
            "radial-gradient(60% 60% at 50% 30%, color-mix(in oklch, var(--color-brand) 40%, transparent), transparent 70%)",
        }}
      />

      <div className="glass overflow-hidden rounded-2xl shadow-2xl shadow-black/40">
        {/* Window chrome */}
        <div className="flex items-center gap-2 border-b border-white/10 px-4 py-3">
          <span className="size-2.5 rounded-full bg-red-400/70" />
          <span className="size-2.5 rounded-full bg-amber-400/70" />
          <span className="size-2.5 rounded-full bg-emerald-400/70" />
          <span className="ml-2 text-xs font-medium text-zinc-400">Trip Studio</span>
          <span className="ml-auto inline-flex items-center gap-1.5 rounded-full bg-emerald-400/10 px-2 py-0.5 text-[1.075rem] font-medium text-emerald-300">
            <span className="relative flex size-1.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400/70" />
              <span className="relative inline-flex size-1.5 rounded-full bg-emerald-400" />
            </span>
            Planning live
          </span>
        </div>

        <div className="space-y-4 p-4 sm:p-5">
          {/* User request */}
          <div className="ml-auto w-fit max-w-[85%] rounded-2xl rounded-tr-sm bg-white/10 px-3.5 py-2.5 text-sm text-zinc-100">
            5 days in Kyoto, mid-range budget. I love food &amp; art — and no early mornings. ✨
          </div>

          {/* Agents collaborating */}
          <div>
            <p className="mb-2 text-[1.075rem] font-medium tracking-wider text-zinc-500 uppercase">
              5 agents collaborating
            </p>
            <div className="flex flex-wrap gap-1.5">
              {AGENTS.map((agent) => (
                <span
                  key={agent.label}
                  className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-1 text-xs text-zinc-300"
                >
                  <agent.icon className="text-teal size-3.5" />
                  {agent.label}
                </span>
              ))}
            </div>
          </div>

          {/* Itinerary + health score */}
          <div className="grid gap-3 sm:grid-cols-5">
            {/* Itinerary card */}
            <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3 sm:col-span-3">
              <div className="mb-2 flex items-center justify-between">
                <span className="text-sm font-semibold text-white">Day 2 · Kyoto</span>
                <span className="text-[1.075rem] text-zinc-500">Auto-balanced</span>
              </div>
              <ul className="space-y-2.5">
                {ITINERARY.map((item) => (
                  <li key={item.time} className="flex items-start gap-3">
                    <span className="mt-0.5 font-mono text-[1.075rem] text-zinc-500">
                      {item.time}
                    </span>
                    <span className="flex-1 text-sm text-zinc-200">{item.title}</span>
                    <span className="bg-brand/15 text-brand-foreground/80 rounded-md px-1.5 py-0.5 text-[1.025rem] font-medium">
                      {item.tag}
                    </span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Trip Health Score */}
            <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3 sm:col-span-2">
              <div className="flex items-center gap-3">
                <div className="relative grid size-[76px] shrink-0 place-items-center">
                  <svg viewBox="0 0 80 80" className="size-[76px] -rotate-90">
                    <circle
                      cx="40"
                      cy="40"
                      r={radius}
                      fill="none"
                      stroke="white"
                      strokeOpacity="0.1"
                      strokeWidth="7"
                    />
                    <circle
                      cx="40"
                      cy="40"
                      r={radius}
                      fill="none"
                      stroke="url(#healthGradient)"
                      strokeWidth="7"
                      strokeLinecap="round"
                      strokeDasharray={`${dash} ${circumference}`}
                    />
                    <defs>
                      <linearGradient id="healthGradient" x1="0" y1="0" x2="1" y2="1">
                        <stop offset="0%" stopColor="oklch(0.78 0.13 192)" />
                        <stop offset="100%" stopColor="oklch(0.7 0.18 305)" />
                      </linearGradient>
                    </defs>
                  </svg>
                  <div className="absolute text-center">
                    <div className="text-lg leading-none font-semibold text-white">{score}</div>
                    <div className="text-[0.975rem] text-zinc-500">score</div>
                  </div>
                </div>
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-white">Trip Health</p>
                  <p className="text-[1.075rem] leading-snug text-zinc-500">
                    Optimized across 6 dimensions
                  </p>
                </div>
              </div>

              <div className="mt-3 space-y-2">
                {HEALTH.map((metric) => (
                  <div key={metric.label}>
                    <div className="mb-1 flex justify-between text-[1.025rem] text-zinc-400">
                      <span>{metric.label}</span>
                      <span className="text-zinc-300">{metric.value}</span>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-white/10">
                      <div
                        className="from-teal to-violet h-full rounded-full bg-gradient-to-r"
                        style={{ width: `${metric.value}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Explainability footer */}
          <div className="flex items-start gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5">
            <Sparkles className="text-gold mt-0.5 size-3.5 shrink-0" />
            <p className="text-[1.095rem] leading-snug text-zinc-400">
              <span className="text-zinc-200">Why this plan:</span> Gion lunch keeps you under
              budget while matching your love of food — and every morning starts after 9am, just as
              you asked.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
