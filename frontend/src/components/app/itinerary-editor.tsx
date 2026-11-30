"use client";

/**
 * Edit-with-AI panel for a saved itinerary. The traveller chats to change the
 * plan ("I don't want the Eiffel Tower", "make day 3 relaxed"); the reviser
 * applies just that change, remembers what to avoid, and returns the updated
 * trip. Shows the ongoing conversation thread and keeps the trips cache in sync.
 */

import { type FormEvent, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Loader2, Sparkles, Wand2 } from "lucide-react";
import { toast } from "sonner";

import { type TripView, tripsApi } from "@/lib/api";

const SUGGESTIONS = [
  "Make day 2 more relaxed",
  "Add a local cooking class",
  "More budget-friendly food",
];

export function ItineraryEditor({ trip }: { trip: TripView }) {
  const queryClient = useQueryClient();
  const [message, setMessage] = useState("");
  const turns = trip.revisions ?? [];

  const revise = useMutation({
    mutationFn: (text: string) => tripsApi.revise(trip.id, text),
    onSuccess: (result) => {
      // Swap the updated trip into the cache so the itinerary + thread refresh.
      queryClient.setQueryData<TripView[]>(["trips"], (prev) =>
        (prev ?? []).map((t) => (t.id === result.trip.id ? result.trip : t)),
      );
      // Preferences may have changed (remembered "avoid" terms).
      void queryClient.invalidateQueries({ queryKey: ["memories"] });
      setMessage("");
      toast.success("Itinerary updated.");
    },
    onError: () => toast.error("Couldn't apply that change. Please try again."),
  });

  function submit(e: FormEvent) {
    e.preventDefault();
    const text = message.trim();
    if (text && !revise.isPending) revise.mutate(text);
  }

  return (
    <section className="glass-panel rounded-3xl p-5">
      <div className="mb-3 flex items-center gap-2">
        <Wand2 className="text-gold size-4" />
        <span className="text-sm font-medium text-white">Edit with AI</span>
        <span className="text-xs text-zinc-400">
          Tell me what to change — I&apos;ll update your plan and remember it.
        </span>
      </div>

      {turns.length > 0 && (
        <div className="mb-4 space-y-2">
          {turns.map((t, i) => (
            <div
              key={i}
              className={`flex ${t.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <p
                className={`max-w-[85%] rounded-2xl px-3.5 py-2 text-sm ${
                  t.role === "user"
                    ? "from-cyan to-emerald bg-gradient-to-br text-[#060b16]"
                    : "glass text-zinc-100"
                }`}
              >
                {t.text}
              </p>
            </div>
          ))}
          {revise.isPending && (
            <div className="flex justify-start">
              <p className="glass inline-flex items-center gap-2 rounded-2xl px-3.5 py-2 text-sm text-zinc-300">
                <Loader2 className="size-3.5 animate-spin" /> Updating your plan…
              </p>
            </div>
          )}
        </div>
      )}

      {turns.length === 0 && (
        <div className="mb-3 flex flex-wrap gap-2">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              type="button"
              disabled={revise.isPending}
              onClick={() => revise.mutate(s)}
              className="focus-ring glass rounded-full px-3 py-1 text-xs text-zinc-200 transition-colors hover:text-white disabled:opacity-50"
            >
              {s}
            </button>
          ))}
        </div>
      )}

      <form onSubmit={submit} className="flex items-center gap-2">
        <input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          disabled={revise.isPending}
          placeholder="e.g. I don't want to visit the Eiffel Tower"
          aria-label="Describe a change to your itinerary"
          className="focus-ring min-w-0 flex-1 rounded-xl border border-white/10 bg-[#060b16]/50 px-4 py-2.5 text-sm text-white placeholder:text-zinc-500 focus:border-cyan-400/50 focus:outline-none disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={revise.isPending || !message.trim()}
          className="focus-ring from-cyan to-emerald inline-flex shrink-0 items-center gap-1.5 rounded-xl bg-gradient-to-br px-4 py-2.5 text-sm font-medium text-[#060b16] disabled:opacity-50"
        >
          {revise.isPending ? (
            <Loader2 className="size-4 animate-spin" />
          ) : (
            <Sparkles className="size-4" />
          )}
          Update
        </button>
      </form>
    </section>
  );
}
