"use client";

/**
 * Floating multi-agent preview.
 *
 * A constellation of glass agent cards that gently float and "think" (pulsing
 * dots), teasing the live collaboration that happens on the planner. Entrance is
 * staggered; motion is disabled under "reduce motion".
 */

import {
  Camera,
  CloudSun,
  Compass,
  Hotel,
  Plane,
  TrainFront,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";
import { motion, useReducedMotion } from "framer-motion";

const AGENTS = [
  { name: "Flight", icon: Plane, tint: "text-cyan" },
  { name: "Hotel", icon: Hotel, tint: "text-gold" },
  { name: "Food", icon: UtensilsCrossed, tint: "text-emerald" },
  { name: "Local Guide", icon: Compass, tint: "text-cyan" },
  { name: "Weather", icon: CloudSun, tint: "text-gold" },
  { name: "Budget", icon: Wallet, tint: "text-emerald" },
  { name: "Transport", icon: TrainFront, tint: "text-cyan" },
  { name: "Attraction", icon: Camera, tint: "text-gold" },
] as const;

function ThinkingDots() {
  return (
    <span className="flex items-center gap-1" aria-hidden>
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="size-1 [animation:glowpulse_1.4s_ease-in-out_infinite] rounded-full bg-current opacity-70"
          style={{ animationDelay: `${i * 0.18}s` }}
        />
      ))}
    </span>
  );
}

export function HeroAgents() {
  const prefersReducedMotion = useReducedMotion();

  return (
    <div className="mx-auto mt-12 grid w-full max-w-4xl grid-cols-2 gap-3 sm:grid-cols-4">
      {AGENTS.map((agent, i) => (
        <motion.div
          key={agent.name}
          initial={prefersReducedMotion ? false : { opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.05 * i, ease: [0.22, 1, 0.36, 1] }}
        >
          <div
            className={`glass group flex items-center gap-3 rounded-2xl px-3.5 py-3 ${
              prefersReducedMotion ? "" : "animate-floaty"
            }`}
            style={{ animationDelay: `${i * 0.4}s` }}
          >
            <span
              className={`grid size-9 shrink-0 place-items-center rounded-xl bg-white/8 ${agent.tint}`}
            >
              <agent.icon className="size-[1.1rem]" />
            </span>
            <span className="min-w-0">
              <span className="block truncate text-sm font-medium text-white">{agent.name}</span>
              <span className={`mt-0.5 flex ${agent.tint}`}>
                <ThinkingDots />
              </span>
            </span>
          </div>
        </motion.div>
      ))}
    </div>
  );
}
