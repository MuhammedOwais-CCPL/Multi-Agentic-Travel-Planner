"use client";

/**
 * Travel Memory — what the AI remembers about the traveler.
 *
 * Full-bleed cinematic page: an ethereal aurora backdrop with the header and
 * glass panels for remembered preferences (chips) and recent memories (cards).
 * Data is real (per-user, from the memory service) and deletable; no technical
 * details (embeddings/vectors) are exposed.
 */

import { useEffect, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Brain, Loader2, Sparkles, Trash2 } from "lucide-react";
import { toast } from "sonner";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { EmptyState } from "@/components/ui/empty-state";
import { type MemoryView, memoryApi } from "@/lib/api";

const TYPE_LABEL: Record<string, string> = {
  user_preference: "Preference",
  trip: "Trip",
  conversation: "Conversation",
  destination: "Destination",
  booking: "Booking",
  agent_working: "Working",
};

export default function TravelMemoryPage() {
  const queryClient = useQueryClient();
  const [deleting, setDeleting] = useState<string | null>(null);
  // Which scope the confirm dialog is for (null = closed). Preferences and
  // trip memories are cleared independently — one button never wipes the other.
  const [clearScope, setClearScope] = useState<"preferences" | "memories" | null>(null);
  // A single memory queued for deletion — opens the confirm dialog. Null = closed.
  const [pendingMemory, setPendingMemory] = useState<MemoryView | null>(null);

  const {
    data: memories = [],
    isLoading: loading,
    isError,
  } = useQuery({
    queryKey: ["memories"],
    queryFn: () => memoryApi.list(),
  });

  const removeMutation = useMutation({
    mutationFn: (id: string) => memoryApi.remove(id),
    onMutate: (id: string) => setDeleting(id),
    onSuccess: (_data, id) => {
      queryClient.setQueryData<MemoryView[]>(["memories"], (prev) =>
        (prev ?? []).filter((m) => m.id !== id),
      );
      toast.success("Memory forgotten.");
    },
    onError: () => toast.error("Could not delete that memory."),
    onSettled: () => setDeleting(null),
  });

  const clearMutation = useMutation({
    mutationFn: (scope: "preferences" | "memories") => memoryApi.clear(scope),
    onSuccess: (count, scope) => {
      // Drop only the cleared scope from the cache; keep the other category.
      queryClient.setQueryData<MemoryView[]>(["memories"], (prev) =>
        (prev ?? []).filter((m) =>
          scope === "preferences"
            ? m.memory_type !== "user_preference"
            : m.memory_type === "user_preference",
        ),
      );
      setClearScope(null);
      const label = scope === "preferences" ? "preference(s)" : "memory item(s)";
      toast.success(count > 0 ? `Cleared ${count} ${label}.` : `No ${label} to clear.`);
    },
    onError: () => toast.error("Could not clear that. Please try again."),
  });

  useEffect(() => {
    if (isError) toast.error("Could not load your travel memory.");
  }, [isError]);

  function confirmDeleteMemory() {
    if (!pendingMemory) return;
    removeMutation.mutate(pendingMemory.id);
    setPendingMemory(null);
  }

  // Collapse any repeats (same type + same text) so an item never shows twice,
  // even if older duplicates were stored before dedup landed on the backend.
  const deduped = useMemo(() => {
    const seen = new Set<string>();
    return memories.filter((m) => {
      const key = `${m.memory_type}|${m.content.trim().toLowerCase()}`;
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
  }, [memories]);

  const preferences = deduped.filter((m) => m.memory_type === "user_preference");
  const others = deduped.filter((m) => m.memory_type !== "user_preference");

  return (
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/aurora.jpg)" }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/55 via-[#060b16]/78 to-[#060b16]/96"
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-r from-[#060b16]/50 via-transparent to-transparent"
      />

      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        {/* Header */}
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
              Travel Memory
            </h1>
            <p className="mt-2 max-w-2xl text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
              What your AI travel team remembers to personalize future trips. Delete anything
              you&apos;d like it to forget.
            </p>
          </div>
        </div>

        <div className="mt-8">
          {loading ? (
            <div className="flex justify-center py-16">
              <Loader2 className="size-6 animate-spin text-white/70" />
            </div>
          ) : memories.length === 0 ? (
            <div className="glass-panel rounded-3xl p-2">
              <EmptyState
                icon={Brain}
                title="Your travel memory is empty"
                description="As you plan trips, the AI captures your preferences and trip history here to personalize future recommendations."
                className="border-white/15 bg-transparent"
              />
            </div>
          ) : (
            <div className="space-y-6">
              {preferences.length > 0 && (
                <section className="glass-panel rounded-3xl p-6">
                  <div className="mb-4 flex items-center justify-between gap-3">
                    <h2 className="flex items-center gap-2 text-lg font-semibold text-white">
                      <Sparkles className="text-gold size-5" />
                      Remembered preferences
                    </h2>
                    <button
                      type="button"
                      onClick={() => setClearScope("preferences")}
                      className="focus-ring inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-rose-200 transition-colors hover:bg-rose-500/15 hover:text-rose-100"
                    >
                      <Trash2 className="size-3.5" />
                      Clear preferences
                    </button>
                  </div>
                  <div className="flex flex-wrap gap-2.5">
                    {preferences.map((m) => (
                      <span
                        key={m.id}
                        className="glass group inline-flex items-center gap-2 rounded-full py-1.5 pr-1.5 pl-4 text-sm text-zinc-100"
                      >
                        {m.content}
                        <button
                          type="button"
                          onClick={() => setPendingMemory(m)}
                          disabled={deleting === m.id}
                          aria-label="Forget this preference"
                          className="focus-ring grid size-6 place-items-center rounded-full text-zinc-400 hover:bg-white/10 hover:text-white"
                        >
                          {deleting === m.id ? (
                            <Loader2 className="size-3.5 animate-spin" />
                          ) : (
                            <Trash2 className="size-3.5" />
                          )}
                        </button>
                      </span>
                    ))}
                  </div>
                </section>
              )}

              {others.length > 0 && (
                <section className="glass-panel rounded-3xl p-6">
                  <div className="mb-4 flex items-center justify-between gap-3">
                    <h2 className="flex items-center gap-2 text-lg font-semibold text-white">
                      <Brain className="text-cyan size-5" />
                      Recent memories
                    </h2>
                    <button
                      type="button"
                      onClick={() => setClearScope("memories")}
                      className="focus-ring inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-rose-200 transition-colors hover:bg-rose-500/15 hover:text-rose-100"
                    >
                      <Trash2 className="size-3.5" />
                      Clear history
                    </button>
                  </div>
                  <ul className="grid gap-3 sm:grid-cols-2">
                    {others.map((m) => (
                      <li
                        key={m.id}
                        className="flex items-start gap-3 rounded-2xl border border-white/10 bg-white/5 p-4"
                      >
                        <Badge
                          variant="secondary"
                          className="shrink-0 bg-white/12 px-2.5 py-1 text-xs font-semibold text-zinc-100 ring-1 ring-white/15"
                        >
                          {TYPE_LABEL[m.memory_type] ?? m.memory_type}
                        </Badge>
                        <div className="min-w-0 flex-1">
                          <p className="text-sm text-zinc-100">{m.content}</p>
                          <p className="mt-1 text-xs text-zinc-400">
                            {new Date(m.created_at).toLocaleDateString()}
                          </p>
                        </div>
                        <button
                          type="button"
                          onClick={() => setPendingMemory(m)}
                          disabled={deleting === m.id}
                          aria-label="Delete memory"
                          className="focus-ring grid size-8 shrink-0 place-items-center rounded-lg text-zinc-400 hover:bg-white/10 hover:text-white"
                        >
                          {deleting === m.id ? (
                            <Loader2 className="size-4 animate-spin" />
                          ) : (
                            <Trash2 className="size-4" />
                          )}
                        </button>
                      </li>
                    ))}
                  </ul>
                </section>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Confirm before clearing — scoped, and irreversible. Preferences and
        trip history are cleared separately so one never wipes the other. */}
      <Dialog open={clearScope !== null} onOpenChange={(open) => !open && setClearScope(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {clearScope === "preferences"
                ? "Clear remembered preferences?"
                : "Clear travel memory?"}
            </DialogTitle>
            <DialogDescription>
              {clearScope === "preferences" ? (
                <>
                  This permanently forgets your {preferences.length} remembered preference
                  {preferences.length === 1 ? "" : "s"} (likes, dislikes, styles). Your trip
                  history is kept. This can&apos;t be undone.
                </>
              ) : (
                <>
                  This permanently forgets your {others.length} trip/history memor
                  {others.length === 1 ? "y" : "ies"}. Your remembered preferences are kept. This
                  can&apos;t be undone.
                </>
              )}
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <DialogClose render={<Button variant="outline" />} className="h-11 px-5 text-base">
              Cancel
            </DialogClose>
            <Button
              onClick={() => clearScope && clearMutation.mutate(clearScope)}
              disabled={clearMutation.isPending}
              className="h-11 bg-rose-500 px-5 text-base text-white hover:bg-rose-600"
            >
              {clearMutation.isPending ? (
                <>
                  <Loader2 className="size-5 animate-spin" /> Clearing…
                </>
              ) : (
                <>
                  <Trash2 className="size-5" />
                  {clearScope === "preferences" ? "Clear preferences" : "Clear history"}
                </>
              )}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Confirm before forgetting a single memory — guards accidental taps. */}
      <ConfirmDialog
        open={pendingMemory !== null}
        onOpenChange={(open) => !open && setPendingMemory(null)}
        title="Forget this memory?"
        description={
          <>
            The AI will forget:{" "}
            <span className="font-medium text-white">“{pendingMemory?.content}”</span>. This can’t be
            undone.
          </>
        }
        confirmLabel="Forget"
        loading={deleting === pendingMemory?.id}
        onConfirm={confirmDeleteMemory}
      />
    </div>
  );
}
