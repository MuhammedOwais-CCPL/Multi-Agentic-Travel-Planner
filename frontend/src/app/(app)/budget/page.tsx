"use client";

/**
 * Budget — estimated spend for a saved trip (real data).
 *
 * Full-bleed cinematic page (matching the reference): a multi-colour "spent vs
 * headroom" donut, a category breakdown with icons, and a computed budget tip —
 * all from the trip's real budget data. The Spending Trend and Recent
 * Transactions panels need per-transaction data we don't track yet, so they show
 * honest states (real estimate-vs-budget figures / empty), never fabricated
 * numbers. Uses `?trip=<id>` or the first trip with budget data.
 */

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  BedDouble,
  ChevronRight,
  Loader2,
  Plane,
  Plus,
  Receipt,
  ShoppingBag,
  Ticket,
  TrainFront,
  TrendingUp,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";
import { type TripView, tripsApi } from "@/lib/api";

function queryTripId(): string | null {
  if (typeof window === "undefined") return null;
  return new URLSearchParams(window.location.search).get("trip");
}

/** Icon + accent for a budget category (robust to varied backend key names). */
function catStyle(name: string): { icon: LucideIcon; tint: string; bar: string } {
  const n = name.toLowerCase();
  if (/flight|airfare|\bair\b/.test(n)) return { icon: Plane, tint: "text-cyan", bar: "bg-cyan" };
  if (/hotel|accom|lodg|stay/.test(n)) return { icon: BedDouble, tint: "text-gold", bar: "bg-gold" };
  if (/food|dining|restaur|meal|eat/.test(n))
    return { icon: UtensilsCrossed, tint: "text-emerald", bar: "bg-emerald" };
  if (/activit|attraction|tour|experience|sight/.test(n))
    return { icon: Ticket, tint: "text-violet-400", bar: "bg-violet-400" };
  if (/transport|transit|taxi|train|metro|bus|car/.test(n))
    return { icon: TrainFront, tint: "text-sky-400", bar: "bg-sky-400" };
  if (/shop/.test(n)) return { icon: ShoppingBag, tint: "text-rose-400", bar: "bg-rose-400" };
  return { icon: Wallet, tint: "text-zinc-300", bar: "bg-zinc-400" };
}

/** Donut: green ring = headroom, warm arc = the share already estimated/spent. */
function BudgetDonut({ pct, over }: { pct: number; over: boolean }) {
  const r = 54;
  const circ = 2 * Math.PI * r;
  const clamped = Math.min(100, Math.max(0, pct));
  const offset = circ * (1 - clamped / 100);
  return (
    <svg viewBox="0 0 128 128" className="size-56 -rotate-90">
      <circle cx="64" cy="64" r={r} fill="none" strokeWidth="12" className="stroke-emerald/35" />
      <circle
        cx="64"
        cy="64"
        r={r}
        fill="none"
        stroke="url(#spent)"
        strokeWidth="12"
        strokeLinecap="round"
        strokeDasharray={circ}
        strokeDashoffset={offset}
      />
      <defs>
        <linearGradient id="spent" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor={over ? "#f43f5e" : "#f59e0b"} />
          <stop offset="55%" stopColor="#f59e0b" />
          <stop offset="100%" stopColor="var(--color-gold)" />
        </linearGradient>
      </defs>
    </svg>
  );
}

function Panel({
  title,
  icon: Icon,
  iconTint,
  className,
  children,
}: {
  title: string;
  icon?: LucideIcon;
  iconTint?: string;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <section className={`glass-panel rounded-3xl p-6 ${className ?? ""}`}>
      <h3 className="mb-4 flex items-center gap-2 text-lg font-semibold text-white">
        {Icon && <Icon className={`size-5 ${iconTint ?? "text-cyan"}`} />}
        {title}
      </h3>
      {children}
    </section>
  );
}

function BudgetView({ trip }: { trip: TripView }) {
  const total = trip.total_budget ?? 0;
  const spent = trip.estimated_cost ?? 0;
  const pct = total > 0 ? Math.round((spent / total) * 100) : 0;
  const over = total > 0 && spent > total;
  const breakdown = Object.entries(trip.budget_breakdown);
  const breakdownTotal = breakdown.reduce((s, [, v]) => s + v, 0) || 1;

  const tip = over
    ? `Your estimate is ${trip.currency} ${(spent - total).toFixed(0)} over budget — trimming the largest category would close the gap.`
    : total > 0
      ? `You're doing great — about ${trip.currency} ${(total - spent).toFixed(0)} of headroom remains. Consider allocating more for experiences.`
      : "Add a budget to your trip to track spending against it.";

  const barMax = Math.max(total, spent, 1);

  return (
    <div className="mt-8 space-y-6">
      {/* Row 1: donut + breakdown (left) · spending trend (right) */}
      <div className="grid gap-6 xl:grid-cols-[1.4fr_1fr]">
        <Panel title="">
          <div className="flex flex-col items-center gap-8 sm:flex-row sm:items-center">
            {/* Donut */}
            <div className="relative grid shrink-0 place-items-center">
              <BudgetDonut pct={pct} over={over} />
              <div className="absolute text-center">
                <div className="text-xs tracking-wide text-zinc-400 uppercase">Total Budget</div>
                <div className="tabular text-4xl font-bold text-white">
                  {trip.currency === "USD" ? "$" : ""}
                  {total.toLocaleString()}
                </div>
                <div className="text-xs text-zinc-400">{trip.currency}</div>
                <div className={`mt-1 text-base font-semibold ${over ? "text-rose-400" : "text-gold"}`}>
                  {pct}% {over ? "over" : "est."}
                </div>
              </div>
            </div>

            {/* Breakdown */}
            <div className="min-w-0 flex-1">
              <h3 className="mb-3 text-base font-semibold text-white">Budget Breakdown</h3>
              {breakdown.length === 0 ? (
                <p className="text-sm text-zinc-400">No category breakdown for this trip yet.</p>
              ) : (
                <ul className="space-y-2.5">
                  {breakdown.map(([cat, amt]) => {
                    const share = Math.round((amt / breakdownTotal) * 100);
                    const { icon: Icon, tint, bar } = catStyle(cat);
                    return (
                      <li key={cat}>
                        <div className="flex items-center gap-3">
                          <span
                            className={`grid size-10 shrink-0 place-items-center rounded-xl bg-white/8 ${tint}`}
                          >
                            <Icon className="size-5" />
                          </span>
                          <span className="flex-1 truncate text-base text-zinc-200 capitalize">
                            {cat}
                          </span>
                          <span className="tabular text-base font-semibold text-white">
                            {trip.currency === "USD" ? "$" : `${trip.currency} `}
                            {amt.toLocaleString()}
                          </span>
                          <span className="tabular w-10 text-right text-sm text-zinc-400">
                            {share}%
                          </span>
                        </div>
                        <span className="mt-1.5 ml-13 block h-1.5 overflow-hidden rounded-full bg-white/10">
                          <span
                            className={`block h-full rounded-full ${bar}`}
                            style={{ width: `${share}%` }}
                          />
                        </span>
                      </li>
                    );
                  })}
                </ul>
              )}
            </div>
          </div>
        </Panel>

        {/* Spending Trend — per-day tracking isn't connected yet, so we show the
          real estimate-vs-budget figures honestly instead of a fabricated line. */}
        <Panel title="Spending Trend" icon={TrendingUp} iconTint="text-emerald">
          {total > 0 || spent > 0 ? (
            <div className="space-y-4">
              <p className="text-sm text-zinc-400">
                Day-by-day tracking isn’t connected yet — here’s your estimate against budget.
              </p>
              {(
                [
                  ["Estimated", spent, "bg-gradient-to-r from-amber-500 to-gold"],
                  ["Budget", total, "bg-gradient-to-r from-emerald to-cyan"],
                ] as const
              ).map(([label, value, bar]) => (
                <div key={label}>
                  <div className="mb-1 flex items-center justify-between text-sm">
                    <span className="text-zinc-300">{label}</span>
                    <span className="tabular font-semibold text-white">
                      {trip.currency === "USD" ? "$" : `${trip.currency} `}
                      {value.toLocaleString()}
                    </span>
                  </div>
                  <span className="block h-2 overflow-hidden rounded-full bg-white/10">
                    <span
                      className={`block h-full rounded-full ${bar}`}
                      style={{ width: `${Math.round((value / barMax) * 100)}%` }}
                    />
                  </span>
                </div>
              ))}
              <p className={`text-sm font-medium ${over ? "text-rose-400" : "text-emerald"}`}>
                {over
                  ? `${trip.currency} ${(spent - total).toFixed(0)} over budget`
                  : `${trip.currency} ${(total - spent).toFixed(0)} under budget`}
              </p>
            </div>
          ) : (
            <p className="text-sm text-zinc-400">
              Add a budget to this trip to see how the estimate compares.
            </p>
          )}
        </Panel>
      </div>

      {/* Row 2: recent transactions (left) · budget tips (right) */}
      <div className="grid gap-6 xl:grid-cols-[1fr_1.4fr]">
        <Panel title="Recent Transactions" icon={Receipt} iconTint="text-cyan">
          <div className="flex flex-col items-center gap-2 py-6 text-center">
            <span className="grid size-11 place-items-center rounded-xl bg-white/8 text-zinc-400">
              <Receipt className="size-5" />
            </span>
            <p className="text-sm font-medium text-white">No transactions yet</p>
            <p className="max-w-xs text-xs text-zinc-400">
              These figures are AI estimates. Live spend tracking will list real transactions here
              once connected.
            </p>
          </div>
        </Panel>

        <Panel title="Budget Tips" icon={Wallet} iconTint="text-gold">
          <div className="flex items-center gap-3 rounded-2xl border border-gold/20 bg-gold/5 p-4">
            <p className="flex-1 text-sm leading-relaxed text-zinc-200">{tip}</p>
            <ChevronRight className="size-5 shrink-0 text-zinc-500" />
          </div>
        </Panel>
      </div>
    </div>
  );
}

export default function BudgetPage() {
  const [tripId] = useState(queryTripId);
  const { data: trips = [], isLoading } = useQuery({
    queryKey: ["trips"],
    queryFn: () => tripsApi.list(),
  });

  const withBudget = trips.filter(
    (t) => t.total_budget != null || Object.keys(t.budget_breakdown).length > 0,
  );
  // Honor the EXACT trip the user clicked (?trip=<id>), even if it has no budget
  // data yet — never silently switch to a different trip.
  const byId = tripId ? (trips.find((t) => t.id === tripId) ?? null) : null;
  const selected = byId ?? withBudget[0] ?? null;
  const hasBudget =
    !!selected &&
    (selected.total_budget != null || Object.keys(selected.budget_breakdown).length > 0);

  return (
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      {/* Dark, warm backdrop so the glass panels dominate (as in the reference). */}
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/desert.jpg)" }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/70 via-[#060b16]/82 to-[#060b16]/96"
      />

      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        {/* Header */}
        <div>
          <h1 className="text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
            Budget
          </h1>
          <p className="mt-2 text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
            Track and manage your travel expenses
          </p>
        </div>

        {isLoading ? (
          <div className="flex justify-center py-16">
            <Loader2 className="size-6 animate-spin text-white/70" />
          </div>
        ) : selected && hasBudget ? (
          <BudgetView trip={selected} />
        ) : selected ? (
          // The clicked trip exists but carries no budget data — say so for THIS
          // trip instead of showing a different one.
          <div className="glass-panel mt-8 flex flex-col items-center gap-3 rounded-3xl px-6 py-14 text-center">
            <span className="grid size-12 place-items-center rounded-xl bg-white/8 text-gold">
              <Wallet className="size-6" />
            </span>
            <h2 className="text-xl font-semibold text-white">{selected.destination}</h2>
            <p className="max-w-sm text-sm text-zinc-300">
              This trip has no budget saved yet. Plan it with a budget in the AI Planner and tap
              “Save trip” to see the breakdown here.
            </p>
            <Button render={<Link href="/ai-planner" />} size="sm">
              <Plus className="size-4" />
              Plan this trip
            </Button>
          </div>
        ) : (
          <div className="glass-panel mt-8 rounded-3xl p-2">
            <EmptyState
              icon={Wallet}
              title="No budgets yet"
              description="Plan a trip with a budget and save it — its breakdown will appear here."
              className="border-white/15 bg-transparent"
              action={
                <Button render={<Link href="/ai-planner" />} size="sm">
                  <Plus className="size-4" />
                  Plan a trip
                </Button>
              }
            />
          </div>
        )}
      </div>
    </div>
  );
}
