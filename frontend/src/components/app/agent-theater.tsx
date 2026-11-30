"use client";

/**
 * Mission Control — the AI Planner's live agent visualization.
 *
 * A grid of specialist-agent cards (icon, status line, progress) + a status bar
 * (agents done, Live/Ready, Trip Health, elapsed) + a glowing globe panel.
 * Driven entirely by the REAL execution stream: the full roster renders always
 * (Ready when idle), and each card flips to Working → Done/Failed as the backend
 * emits events. No fabricated metrics. Honours reduce-motion.
 */

import { useEffect, useState } from "react";
import {
  AlertTriangle,
  Brain,
  Check,
  CloudSun,
  Compass,
  Hotel,
  Plane,
  ShieldCheck,
  Sparkles,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { motion, useReducedMotion } from "framer-motion";

import { OrbitGlobe } from "@/components/app/orbit-globe";

type Status = "running" | "completed" | "failed";

interface AgentView {
  agent: string;
  status: Status;
  summary: string;
}

interface RosterEntry {
  key: string;
  label: string;
  icon: LucideIcon;
  tint: string;
  ring: string;
  working: string;
}

// The eight specialists shown in Mission Control (real backend agents).
const ROSTER: RosterEntry[] = [
  {
    key: "flight",
    label: "Flight Agent",
    icon: Plane,
    tint: "text-cyan",
    ring: "bg-cyan",
    working: "Searching best flights…",
  },
  {
    key: "hotel",
    label: "Hotel Agent",
    icon: Hotel,
    tint: "text-gold",
    ring: "bg-gold",
    working: "Finding perfect stays…",
  },
  {
    key: "restaurant",
    label: "Food Agent",
    icon: UtensilsCrossed,
    tint: "text-emerald",
    ring: "bg-emerald",
    working: "Discovering local cuisine…",
  },
  {
    key: "destination",
    label: "Local Guide",
    icon: Compass,
    tint: "text-cyan",
    ring: "bg-cyan",
    working: "Curating experiences…",
  },
  {
    key: "weather",
    label: "Weather Agent",
    icon: CloudSun,
    tint: "text-gold",
    ring: "bg-gold",
    working: "Analyzing weather…",
  },
  {
    key: "budget",
    label: "Budget Agent",
    icon: Wallet,
    tint: "text-emerald",
    ring: "bg-emerald",
    working: "Optimizing budget…",
  },
  {
    key: "memory",
    label: "Memory Agent",
    icon: Brain,
    tint: "text-cyan",
    ring: "bg-cyan",
    working: "Recalling your tastes…",
  },
  {
    key: "concierge",
    label: "Concierge",
    icon: Sparkles,
    tint: "text-gold",
    ring: "bg-gold",
    working: "Composing your plan…",
  },
];

function AgentCard({
  entry,
  status,
  summary,
  index,
}: {
  entry: RosterEntry;
  status: Status | "idle";
  summary: string;
  index: number;
}) {
  const prefersReducedMotion = useReducedMotion();
  const done = status === "completed";
  const failed = status === "failed";
  const working = status === "running";

  return (
    <motion.div
      layout
      initial={prefersReducedMotion ? false : { opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.04 * index, ease: [0.22, 1, 0.36, 1] }}
      className="glass-panel relative overflow-hidden rounded-2xl p-4"
    >
      <div className="flex items-start justify-between">
        <span className={`grid size-10 place-items-center rounded-xl bg-white/8 ${entry.tint}`}>
          <entry.icon className="size-5" />
        </span>
        {done ? (
          <Check className="text-emerald size-4" />
        ) : failed ? (
          <AlertTriangle className="size-4 text-red-400" />
        ) : working ? (
          <span className="flex gap-1">
            {[0, 1, 2].map((i) => (
              <span
                key={i}
                className={`size-1 [animation:glowpulse_1.3s_ease-in-out_infinite] rounded-full bg-current opacity-70 ${entry.tint}`}
                style={{ animationDelay: `${i * 0.16}s` }}
              />
            ))}
          </span>
        ) : (
          <span className="text-[0.975rem] tracking-wide text-zinc-500 uppercase">Ready</span>
        )}
      </div>

      <p className="mt-3 text-sm font-semibold text-white">{entry.label}</p>
      <p className="mt-0.5 truncate text-xs text-zinc-400">
        {done
          ? summary || "Done"
          : failed
            ? "Couldn’t complete"
            : working
              ? entry.working
              : "Standing by"}
      </p>

      {/* Progress: shimmer while working, full when done. */}
      <span className="mt-3 block h-1.5 overflow-hidden rounded-full bg-white/10">
        <span
          className={`block h-full rounded-full ${
            failed ? "bg-red-400" : "from-cyan to-emerald bg-gradient-to-r"
          } ${working && !prefersReducedMotion ? "animate-pulse" : ""}`}
          style={{ width: done || failed ? "100%" : working ? "75%" : "0%" }}
        />
      </span>
    </motion.div>
  );
}

export function AgentTheater({
  agents,
  running,
  from,
  to,
  health,
}: {
  agents: AgentView[];
  running: boolean;
  from?: string;
  to?: string;
  health?: number;
}) {
  const byKey = new Map(agents.map((a) => [a.agent, a]));
  const done = ROSTER.filter((r) => byKey.get(r.key)?.status === "completed").length;

  // Elapsed timer (ticks only while running; setState lives in the interval cb).
  const [elapsed, setElapsed] = useState(0);
  useEffect(() => {
    if (!running) return;
    const started = Date.now();
    const id = setInterval(() => setElapsed(Math.round((Date.now() - started) / 1000)), 1000);
    return () => clearInterval(id);
  }, [running]);

  return (
    <div className="grid gap-5 lg:grid-cols-[1fr_330px]">
      <div className="space-y-4">
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {ROSTER.map((entry, i) => {
            const live = byKey.get(entry.key);
            const status = live?.status ?? (running ? "running" : "idle");
            return (
              <AgentCard
                key={entry.key}
                entry={entry}
                status={status}
                summary={live?.summary ?? ""}
                index={i}
              />
            );
          })}
        </div>

        {/* Status bar */}
        <div className="glass-panel flex flex-wrap items-center gap-x-8 gap-y-3 rounded-2xl p-4">
          <div className="flex items-center gap-3">
            <span className="from-gold to-emerald grid size-10 place-items-center rounded-xl bg-gradient-to-br text-[#060b16]">
              <ShieldCheck className="size-5" />
            </span>
            <div>
              <p className="text-sm font-semibold text-white">AI Agents Active</p>
              <p className="tabular text-xs text-zinc-400">
                {done}/{ROSTER.length}
              </p>
            </div>
          </div>
          <Metric
            label="Status"
            value={running ? "Live" : done ? "Done" : "Ready"}
            tint={running ? "text-emerald" : "text-zinc-200"}
          />
          <Metric
            label="Trip health"
            value={health != null ? String(health) : "—"}
            tint="text-gold"
          />
          <Metric
            label="Elapsed"
            value={running || elapsed ? `${elapsed}s` : "—"}
            tint="text-cyan"
          />
        </div>
      </div>

      {/* Globe panel */}
      <div className="glass-panel flex flex-col rounded-3xl p-5">
        <p className="text-lg font-semibold text-white">Building your dream trip…</p>
        <div className="my-4 flex-1">
          <OrbitGlobe destinations={to ? [to] : from ? [from] : []} />
        </div>
        <p className="text-sm font-medium text-white">All agents are working together</p>
        <p className="text-xs text-zinc-400">
          {running
            ? "This may take a few moments"
            : done
              ? "Your plan is ready below"
              : "Launch an expedition to begin"}
        </p>
      </div>
    </div>
  );
}

function Metric({ label, value, tint }: { label: string; value: string; tint: string }) {
  return (
    <div>
      <p className={`text-sm font-semibold ${tint}`}>{value}</p>
      <p className="text-[1.025rem] tracking-wide text-zinc-400 uppercase">{label}</p>
    </div>
  );
}
