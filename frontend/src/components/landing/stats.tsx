/** Compact stats band for credibility, on a subtle gradient panel. */

import { Container } from "@/components/landing/container";
import { Reveal } from "@/components/landing/reveal";

const STATS = [
  { value: "190+", label: "Countries covered" },
  { value: "60s", label: "Average plan time" },
  { value: "12k+", label: "Trips planned" },
  { value: "4.9/5", label: "Traveler rating" },
];

export function Stats() {
  return (
    <section className="py-12">
      <Container>
        <Reveal>
          <div className="relative overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-white/[0.06] to-white/[0.02] px-6 py-10 sm:px-10">
            <div
              aria-hidden
              className="pointer-events-none absolute inset-x-0 -top-24 mx-auto h-48 w-2/3 opacity-30 blur-3xl"
              style={{
                background:
                  "radial-gradient(circle, color-mix(in oklch, var(--color-brand) 60%, transparent), transparent 70%)",
              }}
            />
            <dl className="relative grid grid-cols-2 gap-8 text-center sm:grid-cols-4">
              {STATS.map((stat) => (
                <div key={stat.label}>
                  <dt className="sr-only">{stat.label}</dt>
                  <dd className="text-4xl font-semibold tracking-tight text-white sm:text-5xl">
                    {stat.value}
                  </dd>
                  <p className="mt-2 text-sm text-zinc-400">{stat.label}</p>
                </div>
              ))}
            </dl>
          </div>
        </Reveal>
      </Container>
    </section>
  );
}
