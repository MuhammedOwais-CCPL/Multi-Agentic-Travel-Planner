"use client";

/**
 * Hero search — the conversion-critical "describe your trip" box.
 *
 * A frosted glass field wrapped in an animated gold→emerald→cyan glow that
 * intensifies on focus. Submitting routes to the AI Planner with the prompt
 * pre-filled (`/ai-planner?q=…`), so this is a real entry point, not decoration.
 */

import { type FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Sparkles } from "lucide-react";

const EXAMPLES = [
  "10 days in Japan in October, $2500 — food, history & photography",
  "A week in the Swiss Alps, mid-budget, hiking & lakes",
  "Long weekend in Lisbon for two — beaches & wine",
] as const;

export function HeroSearch() {
  const router = useRouter();
  const [value, setValue] = useState("");

  function submit(e: FormEvent) {
    e.preventDefault();
    const text = value.trim();
    router.push(text ? `/ai-planner?q=${encodeURIComponent(text)}` : "/ai-planner");
  }

  return (
    <div className="mx-auto w-full max-w-2xl">
      <form onSubmit={submit} className="group relative">
        {/* Animated glowing border — softly breathing, brighter on focus. */}
        <div
          aria-hidden
          className="from-gold via-emerald to-cyan animate-glow absolute -inset-px rounded-[1.5rem] bg-gradient-to-r opacity-40 blur-md transition-opacity duration-500 group-focus-within:opacity-90"
        />
        <div className="glass-panel relative flex items-center gap-2 rounded-[1.5rem] p-2 pl-4">
          <Sparkles className="text-gold size-5 shrink-0" />
          <input
            type="text"
            value={value}
            onChange={(e) => setValue(e.target.value)}
            placeholder="10 days in Japan in October with a budget of $2500. Love food, history and photography."
            aria-label="Describe your dream trip"
            className="h-11 min-w-0 flex-1 bg-transparent text-[1.325rem] text-white placeholder:text-zinc-400/80 focus:outline-none"
          />
          <button
            type="submit"
            className="from-gold to-emerald inline-flex h-11 shrink-0 items-center gap-1.5 rounded-2xl bg-gradient-to-br px-4 text-sm font-semibold text-[#060b16] shadow-lg transition-transform hover:scale-[1.03] active:scale-95"
          >
            <span className="hidden sm:inline">Plan my trip</span>
            <ArrowRight className="size-4" />
          </button>
        </div>
      </form>

      {/* Tappable example prompts. */}
      <div className="mt-4 flex flex-wrap items-center justify-center gap-2">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            type="button"
            onClick={() => router.push(`/ai-planner?q=${encodeURIComponent(ex)}`)}
            className="rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs text-zinc-300 transition-colors hover:border-white/25 hover:text-white"
          >
            {ex}
          </button>
        ))}
      </div>
    </div>
  );
}
