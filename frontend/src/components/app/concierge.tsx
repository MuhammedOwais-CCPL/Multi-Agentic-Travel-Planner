"use client";

/**
 * AI Concierge — a floating glass panel (bottom-right), not a chatbot bubble.
 * Greets the traveller and offers elegant suggested-action chips that route to
 * real destinations in the app. Collapsible; remembers nothing sensitive.
 */

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ChevronDown, Compass, MapPin, Sparkles, Wallet } from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";

const CHIPS = [
  { label: "Plan a new trip", icon: Sparkles, href: "/ai-planner" },
  { label: "View my itinerary", icon: MapPin, href: "/itineraries" },
  { label: "Check my budget", icon: Wallet, href: "/budget" },
  { label: "Explore destinations", icon: Compass, href: "/explore" },
];

export function Concierge({ name }: { name: string }) {
  const router = useRouter();
  const [open, setOpen] = useState(true);

  return (
    <div className="fixed right-4 bottom-4 z-40 sm:right-6 sm:bottom-6">
      <AnimatePresence mode="wait">
        {open ? (
          <motion.div
            key="panel"
            initial={{ opacity: 0, y: 16, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 16, scale: 0.96 }}
            transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
            className="glass-panel w-72 rounded-3xl p-4"
          >
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="from-gold to-emerald grid size-8 place-items-center rounded-full bg-gradient-to-br text-[#060b16]">
                  <Sparkles className="size-4" />
                </span>
                <div className="leading-tight">
                  <p className="text-sm font-semibold text-white">AI Concierge</p>
                  <p className="text-[1.075rem] text-zinc-400">Always at your service</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label="Minimize concierge"
                className="grid size-7 place-items-center rounded-full text-zinc-400 hover:bg-white/10 hover:text-white"
              >
                <ChevronDown className="size-4" />
              </button>
            </div>

            <p className="mt-3 text-sm text-zinc-200">
              👋 Welcome back, {name}. Where shall we wander next?
            </p>

            <div className="mt-3 flex flex-wrap gap-2">
              {CHIPS.map((c) => (
                <button
                  key={c.label}
                  type="button"
                  onClick={() => router.push(c.href)}
                  className="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/5 px-3 py-1.5 text-xs text-zinc-200 transition-colors hover:border-white/30 hover:text-white"
                >
                  <c.icon className="text-gold size-3.5" />
                  {c.label}
                </button>
              ))}
            </div>
          </motion.div>
        ) : (
          <motion.button
            key="fab"
            type="button"
            onClick={() => setOpen(true)}
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            aria-label="Open concierge"
            className="from-gold to-emerald grid size-12 place-items-center rounded-full bg-gradient-to-br text-[#060b16] shadow-lg shadow-black/40"
          >
            <Sparkles className="size-5" />
          </motion.button>
        )}
      </AnimatePresence>
    </div>
  );
}
