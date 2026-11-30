/**
 * Features section.
 *
 * Communicates the product's differentiators: one featured card (agent debate)
 * for hierarchy, followed by a grid of supporting capabilities. Each card has a
 * tasteful hover state (border + glow).
 */

import {
  CloudSun,
  GitCompareArrows,
  Globe2,
  Languages,
  type LucideIcon,
  ShieldCheck,
  Sparkles,
  Ticket,
} from "lucide-react";

import { Container } from "@/components/landing/container";
import { Reveal } from "@/components/landing/reveal";

interface Feature {
  icon: LucideIcon;
  title: string;
  description: string;
}

const FEATURES: Feature[] = [
  {
    icon: ShieldCheck,
    title: "Explainable by design",
    description:
      "Every recommendation comes with the reasoning behind it — trade-offs, costs, and confidence. No black boxes.",
  },
  {
    icon: Sparkles,
    title: "Learns your taste",
    description:
      "The more you plan, the sharper it gets. Your preferences, pace, and dealbreakers shape every future trip.",
  },
  {
    icon: Globe2,
    title: "Real, live travel data",
    description:
      "Actual flights, hotels, and places — each clearly labelled Live or Estimated. We never fabricate options.",
  },
  {
    icon: GitCompareArrows,
    title: "Trip Health Score",
    description:
      "A single, honest 0–100 quality metric across budget fit, your interests, variety, and weather readiness.",
  },
  {
    icon: CloudSun,
    title: "Weather-aware planning",
    description:
      "Live forecasts and packing advice fold into your itinerary so each day suits the conditions.",
  },
  {
    icon: Ticket,
    title: "One tap to book",
    description:
      "Every flight and stay links straight to the booking site, pre-filled — you book where you always have.",
  },
];

function FeatureCard({ feature }: { feature: Feature }) {
  return (
    <div className="group relative overflow-hidden rounded-2xl border border-white/10 bg-white/[0.03] p-6 transition-colors hover:border-white/20">
      <div
        aria-hidden
        className="pointer-events-none absolute -top-12 -right-12 size-32 rounded-full opacity-0 blur-2xl transition-opacity duration-500 group-hover:opacity-100"
        style={{
          background:
            "radial-gradient(circle, color-mix(in oklch, var(--color-brand) 60%, transparent), transparent 70%)",
        }}
      />
      <div className="relative">
        <span className="text-teal inline-grid size-11 place-items-center rounded-xl border border-white/10 bg-white/5">
          <feature.icon className="size-5" />
        </span>
        <h3 className="mt-4 text-lg font-semibold text-white">{feature.title}</h3>
        <p className="mt-2 text-sm leading-relaxed text-zinc-400">{feature.description}</p>
      </div>
    </div>
  );
}

export function Features() {
  return (
    <section id="features" className="scroll-mt-24 py-24 sm:py-32">
      <Container>
        <Reveal className="mx-auto max-w-2xl text-center">
          <p className="text-teal text-xs font-medium tracking-[0.2em] uppercase">
            Why travelers switch
          </p>
          <h2 className="mt-3 text-4xl font-semibold tracking-tight text-balance text-white sm:text-5xl">
            Not another search engine. A team that{" "}
            <span className="font-serif font-normal text-zinc-300 italic">thinks.</span>
          </h2>
          <p className="mt-4 text-lg text-pretty text-zinc-400">
            Most tools hand you ten blue links. We hand you a decision you can trust — reasoned,
            personalized, and ready to book.
          </p>
        </Reveal>

        {/* Featured card */}
        <Reveal delay={0.05} className="mt-14">
          <div className="relative overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-white/[0.06] to-white/[0.02] p-8 sm:p-10">
            <div
              aria-hidden
              className="pointer-events-none absolute -top-20 -right-20 size-72 rounded-full opacity-40 blur-3xl"
              style={{
                background:
                  "radial-gradient(circle, color-mix(in oklch, var(--color-violet) 55%, transparent), transparent 70%)",
              }}
            />
            <div className="relative grid items-center gap-8 lg:grid-cols-2">
              <div>
                <span className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs font-medium text-zinc-300">
                  <Languages className="text-teal size-3.5" />
                  Multi-agent reasoning
                </span>
                <h3 className="mt-4 text-2xl font-semibold text-balance text-white sm:text-3xl">
                  Watch specialists debate — then agree.
                </h3>
                <p className="mt-3 leading-relaxed text-pretty text-zinc-400">
                  Your destination, flight, stay, food, and budget agents each argue their case.
                  When they conflict, a planner weighs the trade-offs and resolves it — and you can
                  see exactly how the call was made.
                </p>
              </div>

              {/* Mini debate visual */}
              <div className="space-y-3">
                <div className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.04] p-3">
                  <span className="bg-teal/15 text-teal grid size-8 shrink-0 place-items-center rounded-lg text-xs font-semibold">
                    BG
                  </span>
                  <p className="text-sm text-zinc-300">
                    “The riverside ryokan is <span className="text-white">¥8k over budget.</span>”
                  </p>
                </div>
                <div className="ml-6 flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.04] p-3">
                  <span className="bg-violet/15 text-violet grid size-8 shrink-0 place-items-center rounded-lg text-xs font-semibold">
                    ST
                  </span>
                  <p className="text-sm text-zinc-300">
                    “But it scores highest on your{" "}
                    <span className="text-white">art &amp; quiet</span> prefs.”
                  </p>
                </div>
                <div className="from-brand/15 to-violet/10 flex items-center gap-3 rounded-xl border border-white/15 bg-gradient-to-r p-3">
                  <span className="grid size-8 shrink-0 place-items-center rounded-lg bg-white/10 text-xs font-semibold text-white">
                    PL
                  </span>
                  <p className="text-sm text-zinc-200">
                    Resolved: a boutique stay 4 min away —{" "}
                    <span className="text-white">on budget, same vibe.</span>
                  </p>
                </div>
              </div>
            </div>
          </div>
        </Reveal>

        {/* Supporting grid */}
        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((feature, i) => (
            <Reveal key={feature.title} delay={0.04 * i}>
              <FeatureCard feature={feature} />
            </Reveal>
          ))}
        </div>
      </Container>
    </section>
  );
}
