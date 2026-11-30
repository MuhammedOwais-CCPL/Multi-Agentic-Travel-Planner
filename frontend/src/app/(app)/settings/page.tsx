"use client";

/**
 * Settings — travel preferences (real, per-user, persisted).
 *
 * Loads the user's preferences from the backend and saves edits via PUT. These
 * feed personalization alongside the AI travel memory. The form is a child that
 * initialises from loaded data (no setState-in-effect); it mounts only once data
 * is ready. Honest about what's editable; no fabricated controls.
 */

import { type FormEvent, useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Loader2, Sparkles } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { type Preferences, profileApi } from "@/lib/api";

const TRAVEL_STYLES = ["relaxed", "balanced", "packed", "luxury", "budget"];
const BUDGET_RANGES = ["shoestring", "mid-range", "premium", "no limit"];
const ACCOMMODATIONS = ["hostel", "hotel", "boutique", "resort", "apartment"];

/** Shared field styles so selects/inputs match the cinematic glass pages. */
const FIELD =
  "focus-ring h-11 w-full rounded-xl border border-white/12 bg-[#060b16]/50 px-3.5 text-base text-white capitalize transition-colors hover:border-white/20";

function toList(v: string): string[] {
  return v
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

function PreferencesForm({ initial }: { initial: Preferences }) {
  const queryClient = useQueryClient();
  const [form, setForm] = useState<Preferences>(initial);

  const save = useMutation({
    mutationFn: (payload: Partial<Preferences>) => profileApi.update(payload),
    onSuccess: (saved) => {
      queryClient.setQueryData(["preferences"], saved);
      toast.success("Preferences saved.");
    },
    onError: () => toast.error("Could not save preferences."),
  });

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    save.mutate(form);
  }

  return (
    <form onSubmit={onSubmit} className="glass-panel max-w-2xl space-y-6 rounded-3xl p-6 sm:p-8">
      <div className="grid gap-5 sm:grid-cols-2">
        <div className="space-y-2">
          <Label htmlFor="style" className="text-zinc-200">
            Travel style
          </Label>
          <select
            id="style"
            value={form.travel_style ?? ""}
            onChange={(e) => setForm((f) => ({ ...f, travel_style: e.target.value || null }))}
            className={FIELD}
          >
            <option value="" className="bg-[#0b1220]">
              No preference
            </option>
            {TRAVEL_STYLES.map((s) => (
              <option key={s} value={s} className="bg-[#0b1220] capitalize">
                {s}
              </option>
            ))}
          </select>
        </div>

        <div className="space-y-2">
          <Label htmlFor="budget" className="text-zinc-200">
            Budget range
          </Label>
          <select
            id="budget"
            value={form.preferred_budget_range ?? ""}
            onChange={(e) =>
              setForm((f) => ({ ...f, preferred_budget_range: e.target.value || null }))
            }
            className={FIELD}
          >
            <option value="" className="bg-[#0b1220]">
              No preference
            </option>
            {BUDGET_RANGES.map((s) => (
              <option key={s} value={s} className="bg-[#0b1220]">
                {s}
              </option>
            ))}
          </select>
        </div>

        <div className="space-y-2">
          <Label htmlFor="accom" className="text-zinc-200">
            Accommodation
          </Label>
          <select
            id="accom"
            value={form.preferred_accommodation ?? ""}
            onChange={(e) =>
              setForm((f) => ({ ...f, preferred_accommodation: e.target.value || null }))
            }
            className={FIELD}
          >
            <option value="" className="bg-[#0b1220]">
              No preference
            </option>
            {ACCOMMODATIONS.map((s) => (
              <option key={s} value={s} className="bg-[#0b1220]">
                {s}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="space-y-2">
        <Label htmlFor="dests" className="text-zinc-200">
          Favorite destinations
        </Label>
        <Input
          id="dests"
          value={form.favorite_destinations.join(", ")}
          onChange={(e) =>
            setForm((f) => ({ ...f, favorite_destinations: toList(e.target.value) }))
          }
          placeholder="Kyoto, Lisbon, Reykjavík"
          className="h-11 rounded-xl border-white/12 bg-[#060b16]/50 text-base text-white placeholder:text-zinc-500"
        />
        <p className="text-sm text-zinc-400">Comma-separated.</p>
      </div>

      <div className="space-y-2">
        <Label htmlFor="airlines" className="text-zinc-200">
          Preferred airlines
        </Label>
        <Input
          id="airlines"
          value={form.preferred_airlines.join(", ")}
          onChange={(e) => setForm((f) => ({ ...f, preferred_airlines: toList(e.target.value) }))}
          placeholder="ANA, Emirates"
          className="h-11 rounded-xl border-white/12 bg-[#060b16]/50 text-base text-white placeholder:text-zinc-500"
        />
        <p className="text-sm text-zinc-400">Comma-separated.</p>
      </div>

      <div className="flex justify-end">
        <Button
          type="submit"
          disabled={save.isPending}
          className="from-cyan to-emerald h-12 gap-2 bg-gradient-to-br px-6 text-lg font-semibold text-[#060b16]"
        >
          {save.isPending ? <Loader2 className="size-5 animate-spin" /> : <Sparkles className="size-5" />}
          Save preferences
        </Button>
      </div>
    </form>
  );
}

export default function SettingsPage() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["preferences"],
    queryFn: () => profileApi.preferences(),
  });

  useEffect(() => {
    if (isError) toast.error("Could not load your preferences.");
  }, [isError]);

  return (
    <div className="relative -mx-4 -mt-24 min-h-[100dvh] overflow-hidden sm:-mx-6 lg:-mx-8">
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/alps.jpg)" }}
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#060b16]/60 via-[#060b16]/82 to-[#060b16]/97"
      />
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-r from-[#060b16]/55 via-transparent to-transparent"
      />

      <div className="relative z-10 px-4 pt-24 pb-16 sm:px-8 lg:px-12 lg:pt-28">
        {/* Header */}
        <div>
          <p className="text-[1.075rem] font-medium tracking-[0.25em] text-zinc-300 uppercase drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)]">
            Preferences
          </p>
          <h1 className="mt-1 text-4xl font-semibold tracking-tight text-white drop-shadow-[0_2px_16px_rgba(0,0,0,0.55)] sm:text-5xl">
            Settings
          </h1>
          <p className="mt-2 max-w-2xl text-base text-zinc-200 drop-shadow-[0_1px_10px_rgba(0,0,0,0.5)] sm:text-lg">
            Tune your travel preferences — your AI team uses these to personalize every plan.
          </p>
        </div>

        <div className="mt-8">
          {isLoading || !data ? (
            <div className="flex justify-center py-16">
              <Loader2 className="size-6 animate-spin text-white/70" />
            </div>
          ) : (
            <PreferencesForm initial={data} />
          )}
        </div>
      </div>
    </div>
  );
}
