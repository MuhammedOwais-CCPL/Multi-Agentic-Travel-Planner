/** "How it works" — three steps from prompt to trip, with a connecting line. */

import { MessagesSquare, Route, Wand2 } from "lucide-react";

import { Container } from "@/components/landing/container";
import { Reveal } from "@/components/landing/reveal";

const STEPS = [
  {
    icon: MessagesSquare,
    title: "Share your vibe",
    description:
      "Dates, budget, who's coming, and what you love. Plain language — no endless forms.",
  },
  {
    icon: Wand2,
    title: "Agents collaborate",
    description:
      "Specialist agents research, debate, and resolve trade-offs into one coherent plan.",
  },
  {
    icon: Route,
    title: "Refine & go",
    description:
      "Tweak anything in seconds, see the reasoning, then take a living itinerary on the road.",
  },
];

export function HowItWorks() {
  return (
    <section id="how" className="scroll-mt-24 py-24 sm:py-32">
      <Container>
        <Reveal className="mx-auto max-w-2xl text-center">
          <p className="text-teal text-xs font-medium tracking-[0.2em] uppercase">How it works</p>
          <h2 className="mt-3 text-4xl font-semibold tracking-tight text-balance text-white sm:text-5xl">
            From idea to itinerary in{" "}
            <span className="font-serif font-normal text-zinc-300 italic">three steps.</span>
          </h2>
        </Reveal>

        <div className="relative mt-16">
          {/* Connecting line (desktop) */}
          <div
            aria-hidden
            className="absolute top-7 right-0 left-0 hidden h-px md:block"
            style={{
              background:
                "linear-gradient(to right, transparent, color-mix(in oklch, var(--color-brand) 50%, transparent), transparent)",
            }}
          />
          <ol className="grid gap-10 md:grid-cols-3 md:gap-8">
            {STEPS.map((step, i) => (
              <Reveal key={step.title} delay={0.08 * i}>
                <li className="relative text-center md:text-left">
                  <div className="flex items-center justify-center gap-4 md:justify-start">
                    <span className="relative grid size-14 shrink-0 place-items-center rounded-2xl border border-white/10 bg-[#0c0c0e] text-white">
                      <step.icon className="text-teal size-6" />
                      <span className="from-teal to-violet absolute -top-2 -right-2 grid size-6 place-items-center rounded-full bg-gradient-to-br text-xs font-semibold text-white">
                        {i + 1}
                      </span>
                    </span>
                  </div>
                  <h3 className="mt-5 text-xl font-semibold text-white">{step.title}</h3>
                  <p className="mt-2 leading-relaxed text-pretty text-zinc-400">
                    {step.description}
                  </p>
                </li>
              </Reveal>
            ))}
          </ol>
        </div>
      </Container>
    </section>
  );
}
