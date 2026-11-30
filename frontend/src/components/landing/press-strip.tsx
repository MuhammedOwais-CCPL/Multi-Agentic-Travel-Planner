/** Muted "as featured in" press strip for social proof under the hero. */

import { Container } from "@/components/landing/container";

const OUTLETS = ["TechCrunch", "Condé Nast Traveler", "Skift", "WIRED", "The Verge"];

export function PressStrip() {
  return (
    <section className="border-y border-white/5 bg-white/[0.02] py-10">
      <Container>
        <p className="text-center text-xs font-medium tracking-[0.2em] text-zinc-600 uppercase">
          As featured in
        </p>
        <div className="mt-6 flex flex-wrap items-center justify-center gap-x-10 gap-y-4">
          {OUTLETS.map((name) => (
            <span
              key={name}
              className="text-base font-semibold tracking-tight text-zinc-500 transition-colors hover:text-zinc-300 sm:text-lg"
            >
              {name}
            </span>
          ))}
        </div>
      </Container>
    </section>
  );
}
