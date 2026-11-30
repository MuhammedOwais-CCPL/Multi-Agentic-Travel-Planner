"use client";

/**
 * Cinematic split-screen auth layout shared by sign-in and sign-up. It reuses the
 * same rich composition as the marketing home hero — a misty blue mountain-valley
 * backdrop with cherry-blossom glows and drifting balloons, the editorial
 * headline, the real agent line-up shown as progress cards, and floating accent
 * cards — wrapped around the glass auth form on the right. Agent %s and the
 * weather accent are illustrative marketing figures, by design.
 */

import { type ReactNode } from "react";
import Link from "next/link";
import { motion, useReducedMotion } from "framer-motion";
import {
  Camera,
  CloudSun,
  Compass,
  Hotel,
  MapPin,
  Plane,
  Sparkles,
  Star,
  TrainFront,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

import { Logo } from "@/components/landing/logo";

const AGENTS: { icon: LucideIcon; label: string; pct: number; tint: string }[] = [
  { icon: Plane, label: "Flight", pct: 76, tint: "text-cyan" },
  { icon: Hotel, label: "Hotel", pct: 64, tint: "text-gold" },
  { icon: UtensilsCrossed, label: "Food", pct: 58, tint: "text-emerald" },
  { icon: Compass, label: "Local Guide", pct: 72, tint: "text-cyan" },
  { icon: CloudSun, label: "Weather", pct: 90, tint: "text-sky-300" },
  { icon: Wallet, label: "Budget", pct: 68, tint: "text-emerald" },
  { icon: TrainFront, label: "Transport", pct: 60, tint: "text-gold" },
  { icon: Camera, label: "Attractions", pct: 55, tint: "text-cyan" },
];

const HIGHLIGHTS = [
  "Specialist AI agents plan together in real time",
  "Personalized to your style, budget and interests",
  "Live flights, stays, dining, weather and transport",
];

export function AuthHero({
  heading,
  subheading,
  children,
  footer,
}: {
  heading: string;
  subheading: string;
  children: ReactNode;
  footer: ReactNode;
}) {
  const reduce = useReducedMotion();
  const rise = (delay: number) =>
    reduce
      ? {}
      : {
          initial: { opacity: 0, y: 16 },
          animate: { opacity: 1, y: 0 },
          transition: { duration: 0.55, delay, ease: [0.22, 1, 0.36, 1] as const },
        };

  return (
    <main className="relative min-h-dvh overflow-hidden bg-[#060b16] text-zinc-100">
      {/* Misty blue mountain-valley backdrop (same as the home hero). */}
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/mountain-valley.jpg)" }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#0a1730]/55 via-[#0a1428]/45 to-[#060b16]"
      />
      <div aria-hidden className="absolute inset-0 bg-[#0b1a33]/25" />
      {/* Cherry-blossom hint glows. */}
      <div
        aria-hidden
        className="pointer-events-none absolute -top-10 -left-16 size-[26rem] rounded-full opacity-40 blur-[90px]"
        style={{ background: "radial-gradient(circle, rgba(244,164,197,0.5), transparent 68%)" }}
      />
      <div
        aria-hidden
        className="pointer-events-none absolute top-1/2 -left-24 size-[22rem] rounded-full opacity-25 blur-[90px]"
        style={{ background: "radial-gradient(circle, rgba(236,140,180,0.45), transparent 68%)" }}
      />
      {/* Drifting balloons. */}
      <Balloon className="animate-floaty absolute top-[12%] left-[20%] hidden w-10 opacity-90 lg:block [animation-duration:9s]" />
      <Balloon className="animate-floaty absolute top-[22%] left-[42%] hidden w-8 opacity-70 lg:block [animation-duration:11s]" />

      <div className="relative z-10 grid min-h-dvh lg:grid-cols-[1.15fr_1fr]">
        {/* Left: brand + rich composition */}
        <div className="hidden flex-col justify-between p-10 lg:flex xl:p-14">
          <motion.div {...rise(0)}>
            <Link href="/" aria-label="AI Travel Planner home" className="inline-flex rounded-lg">
              <Logo />
            </Link>
          </motion.div>

          <div className="max-w-xl">
            <motion.span
              {...rise(0.05)}
              className="glass inline-flex items-center gap-2 rounded-full px-4 py-1.5 text-[0.7rem] font-semibold tracking-[0.2em] text-zinc-100 uppercase"
            >
              <Sparkles className="text-gold size-4" />
              Multi-agent travel intelligence
            </motion.span>

            <motion.h1
              {...rise(0.1)}
              className="mt-6 text-5xl leading-[1.02] font-bold tracking-tight text-white drop-shadow-[0_3px_20px_rgba(0,0,0,0.6)] xl:text-6xl"
            >
              Where should your next{" "}
              <span className="text-aurora font-serif font-normal italic">story begin?</span>
            </motion.h1>

            <motion.p
              {...rise(0.16)}
              className="mt-5 max-w-lg text-lg text-zinc-200/90 drop-shadow-[0_1px_10px_rgba(0,0,0,0.55)]"
            >
              A team of specialist AI agents collaborates in real time to craft one seamless,
              personal journey — just for you.
            </motion.p>

            <motion.ul {...rise(0.22)} className="mt-6 space-y-2.5">
              {HIGHLIGHTS.map((h) => (
                <li key={h} className="flex items-center gap-3 text-base text-zinc-200">
                  <span className="bg-emerald/15 text-emerald ring-emerald/30 grid size-6 shrink-0 place-items-center rounded-full ring-1">
                    <Star className="size-3.5 fill-current" />
                  </span>
                  {h}
                </li>
              ))}
            </motion.ul>

            {/* Agent line-up as progress cards (matches the home hero / mockup). */}
            <motion.div {...rise(0.28)} className="mt-7">
              <p className="mb-3 flex items-center gap-2 text-sm font-medium text-zinc-200">
                <Sparkles className="text-gold size-4" />
                Your AI agents are ready
              </p>
              <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
                {AGENTS.map((a) => (
                  <div key={a.label} className="glass-panel rounded-xl p-2.5">
                    <div className="flex items-center justify-between gap-1">
                      <span className={`glass grid size-7 place-items-center rounded-lg ${a.tint}`}>
                        <a.icon className="size-3.5" />
                      </span>
                      <span className="tabular text-xs font-semibold text-white">{a.pct}%</span>
                    </div>
                    <p className="mt-1.5 truncate text-xs font-medium text-white">{a.label}</p>
                    <span className="mt-1 block h-1 overflow-hidden rounded-full bg-white/10">
                      <span
                        className="block h-full rounded-full bg-gradient-to-r from-cyan-400 to-emerald-400"
                        style={{ width: `${a.pct}%` }}
                      />
                    </span>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>

          <motion.p {...rise(0.34)} className="text-sm text-zinc-400">
            Plan smarter. Travel better.
          </motion.p>
        </div>

        {/* Right: the auth card, with a floating weather accent above it (xl). */}
        <div className="relative flex items-center justify-center p-6 sm:p-10">
          <motion.div
            {...rise(0.2)}
            className="glass-panel pointer-events-none absolute top-8 right-8 hidden w-52 rounded-2xl p-4 xl:block"
          >
            <p className="flex items-center gap-1.5 text-sm text-zinc-300">
              <MapPin className="text-gold size-4" /> Tokyo, Japan
            </p>
            <div className="mt-1 flex items-center justify-between">
              <span className="text-3xl font-bold text-white">21°</span>
              <CloudSun className="size-9 text-sky-300 drop-shadow-[0_0_12px_rgba(125,211,252,0.5)]" />
            </div>
            <p className="mt-1 text-xs text-zinc-400">Perfect weather for exploring</p>
          </motion.div>

          <div className="w-full max-w-md">
            <motion.div className="mb-8 flex justify-center lg:hidden" {...rise(0)}>
              <Link href="/" aria-label="AI Travel Planner home" className="rounded-lg">
                <Logo />
              </Link>
            </motion.div>

            <motion.div
              className="glass-panel rounded-3xl p-8 shadow-2xl shadow-black/40"
              {...rise(0.08)}
            >
              <h1 className="text-2xl font-semibold tracking-tight text-white">{heading}</h1>
              <p className="mt-2 text-base text-zinc-400">{subheading}</p>
              <div className="mt-6">{children}</div>
              <p className="mt-6 text-center text-sm text-zinc-400">{footer}</p>
            </motion.div>
          </div>
        </div>
      </div>
    </main>
  );
}

/** Decorative hot-air balloon. */
function Balloon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 40 56" className={className} aria-hidden fill="none">
      <path
        d="M20 2C10 2 3 9 3 19c0 8 6 13 11 17h12c5-4 11-9 11-17C37 9 30 2 20 2Z"
        fill="url(#authballoon)"
      />
      <rect x="17.5" y="44" width="5" height="4" rx="1" fill="#3b2a1a" />
      <path d="M16 40l1.5 4M24 40l-1.5 4" stroke="#e8d5b0" strokeWidth="0.6" />
      <defs>
        <linearGradient id="authballoon" x1="3" y1="2" x2="37" y2="36" gradientUnits="userSpaceOnUse">
          <stop stopColor="#f59e9e" />
          <stop offset="0.5" stopColor="#f0b46a" />
          <stop offset="1" stopColor="#67c8a3" />
        </linearGradient>
      </defs>
    </svg>
  );
}
