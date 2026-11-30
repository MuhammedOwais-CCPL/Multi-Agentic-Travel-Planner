"use client";

/**
 * Saved Places — destinations the traveller has saved for later.
 *
 * Full-bleed cinematic page: a scenic backdrop with the header and a grid of
 * tall glass destination cards layered on top. Real user data from the
 * saved-places store (the heart on Explore / the bookmark on the dashboard);
 * each card hands off to the AI planner pre-filled. Honest empty state when
 * nothing is saved. Nothing here is fabricated.
 */

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { Heart, Plus, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { EmptyState } from "@/components/ui/empty-state";
import { type SavedPlace, useSavedStore } from "@/store/use-saved-store";

export default function SavedPlacesPage() {
  const router = useRouter();
  const reduceMotion = useReducedMotion();
  const hasHydrated = useSavedStore((s) => s.hasHydrated);
  const places = useSavedStore((s) => s.places);
  const remove = useSavedStore((s) => s.remove);
  // The place queued for removal — opens the confirm dialog. Null = closed.
  const [pendingRemove, setPendingRemove] = useState<SavedPlace | null>(null);

  return (
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/santorini.jpg)" }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/40 via-[#060b16]/70 to-[#060b16]/95"
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-r from-[#060b16]/45 via-transparent to-transparent"
      />

      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        {/* Header */}
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
              Saved Places
            </h1>
            <p className="mt-2 text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
              Destinations you&apos;ve saved for later
            </p>
          </div>
          {hasHydrated && places.length > 0 && (
            <Link
              href="/explore"
              className="focus-ring glass inline-flex items-center gap-2.5 rounded-2xl px-6 py-3 text-[1.325rem] font-semibold text-white transition-colors hover:bg-white/12"
            >
              <Plus className="size-[18px]" />
              Find more
            </Link>
          )}
        </div>

        <div className="mt-8">
          {!hasHydrated ? (
            // Avoid a hydration flash: the persisted list is only known on the client.
            <div className="h-40" />
          ) : places.length === 0 ? (
            <div className="glass-panel rounded-3xl p-2">
              <EmptyState
                icon={Heart}
                title="Nothing saved yet"
                description="Tap the heart on any destination while exploring — it'll be kept here so you can plan it later."
                className="border-white/15 bg-transparent"
                action={
                  <Button render={<Link href="/explore" />} size="sm">
                    <Sparkles className="size-4" />
                    Explore destinations
                  </Button>
                }
              />
            </div>
          ) : (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {places.map((p, i) => (
                <motion.div
                  key={p.id}
                  initial={reduceMotion ? false : { opacity: 0, y: 16 }}
                  animate={{ opacity: 1, y: 0 }}
                  whileHover={reduceMotion ? undefined : { y: -6 }}
                  transition={{ duration: 0.45, delay: i * 0.05, ease: [0.22, 1, 0.36, 1] }}
                  className="group relative h-64 overflow-hidden rounded-3xl border border-white/12 shadow-xl transition-shadow duration-300 hover:border-white/25 hover:shadow-[0_28px_70px_-24px_rgba(0,0,0,0.85)]"
                >
                  <div
                    aria-hidden
                    className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
                    style={{ backgroundImage: `url(${p.img})` }}
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/30 to-transparent" />

                  {/* Full-card click → plan this destination. */}
                  <button
                    type="button"
                    aria-label={`Plan a trip to ${p.city}`}
                    onClick={() =>
                      router.push(`/ai-planner?q=${encodeURIComponent(`Plan a trip to ${p.city}`)}`)
                    }
                    className="focus-ring absolute inset-0 z-0"
                  />

                  {/* Saved indicator + remove. */}
                  <button
                    type="button"
                    aria-label={`Remove ${p.city} from saved`}
                    onClick={() => setPendingRemove(p)}
                    className="focus-ring glass absolute top-3.5 right-3.5 z-10 grid size-9 place-items-center rounded-full text-rose-400 transition-colors hover:text-rose-300"
                  >
                    <Heart className="size-[18px] fill-current" />
                  </button>

                  <div className="pointer-events-none absolute inset-x-0 bottom-0 p-5">
                    <div className="flex items-baseline justify-between gap-2">
                      <h3 className="text-xl font-semibold text-white drop-shadow-sm">{p.city}</h3>
                      {p.country && <span className="shrink-0 text-xs text-zinc-300">{p.country}</span>}
                    </div>
                    {p.tagline && <p className="mt-0.5 line-clamp-1 text-sm text-zinc-300">{p.tagline}</p>}
                    <span className="text-gold mt-2 inline-flex items-center gap-1 text-xs font-medium">
                      <Sparkles className="size-3.5" /> Plan a trip here
                    </span>
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </div>

      <ConfirmDialog
        open={pendingRemove !== null}
        onOpenChange={(open) => !open && setPendingRemove(null)}
        title="Remove this place?"
        description={
          <>
            Remove{" "}
            <span className="font-medium text-white">{pendingRemove?.city}</span> from your saved
            places? You can always save it again later.
          </>
        }
        confirmLabel="Remove"
        onConfirm={() => {
          if (pendingRemove) remove(pendingRemove.id);
          setPendingRemove(null);
        }}
      />
    </div>
  );
}
