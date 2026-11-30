/**
 * A small pill that marks a day's character on the itinerary — Arrival, Rest day,
 * Day trip, Departure. Normal "explore" days get no badge (keeps the timeline
 * calm; only the special days stand out). Shared by the AI Planner results and
 * the saved Itineraries timeline.
 */

import { Coffee, Plane, TrainFront } from "lucide-react";
import type { LucideIcon } from "lucide-react";

import { cn } from "@/lib/utils";

const META: Record<string, { label: string; icon: LucideIcon; tint: string }> = {
  arrival: { label: "Arrival", icon: Plane, tint: "text-cyan bg-cyan/10 ring-cyan/25" },
  rest: { label: "Rest day", icon: Coffee, tint: "text-gold bg-gold/10 ring-gold/25" },
  day_trip: {
    label: "Day trip",
    icon: TrainFront,
    tint: "text-emerald bg-emerald/10 ring-emerald/25",
  },
  departure: { label: "Departure", icon: Plane, tint: "text-cyan bg-cyan/10 ring-cyan/25" },
};

function normalize(kind?: string | null): string {
  return (kind ?? "").trim().toLowerCase().replace(/[-\s]+/g, "_");
}

export function DayTypeBadge({ kind, className }: { kind?: string | null; className?: string }) {
  const meta = META[normalize(kind)];
  if (!meta) return null;
  const { label, icon: Icon, tint } = meta;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[17px] font-medium ring-1",
        tint,
        className,
      )}
    >
      <Icon className="size-3" />
      {label}
    </span>
  );
}
