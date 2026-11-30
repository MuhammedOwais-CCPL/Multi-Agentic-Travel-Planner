/** Testimonials — three quote cards with subtle hierarchy. */

import { Star } from "lucide-react";

import { Container } from "@/components/landing/container";
import { Reveal } from "@/components/landing/reveal";

const TESTIMONIALS = [
  {
    quote:
      "It planned a 10-day Japan trip better than the agent I paid last year — and explained every single choice. I actually trusted it.",
    name: "Mara Adeyemi",
    role: "Product designer, Lisbon",
    initials: "MA",
    accent: "from-teal to-brand",
  },
  {
    quote:
      "We're four friends who never agree. It gathered everyone's preferences and gave us an itinerary nobody wanted to change. Magic.",
    name: "Jonas Lindqvist",
    role: "Founder, Stockholm",
    initials: "JL",
    accent: "from-brand to-violet",
  },
  {
    quote:
      "Rain wrecked day three. By the time we'd finished coffee, it had rebooked the whole afternoon indoors — and told us why.",
    name: "Sofia Kapoor",
    role: "Photographer, Mumbai",
    initials: "SK",
    accent: "from-violet to-gold",
  },
];

export function Testimonials() {
  return (
    <section id="reviews" className="scroll-mt-24 py-24 sm:py-32">
      <Container>
        <Reveal className="mx-auto max-w-2xl text-center">
          <p className="text-teal text-xs font-medium tracking-[0.2em] uppercase">
            Loved worldwide
          </p>
          <h2 className="mt-3 text-4xl font-semibold tracking-tight text-balance text-white sm:text-5xl">
            Trips travelers actually{" "}
            <span className="font-serif font-normal text-zinc-300 italic">rave about.</span>
          </h2>
        </Reveal>

        <div className="mt-14 grid gap-5 md:grid-cols-3">
          {TESTIMONIALS.map((t, i) => (
            <Reveal key={t.name} delay={0.06 * i}>
              <figure className="flex h-full flex-col rounded-2xl border border-white/10 bg-white/[0.03] p-6">
                <div className="text-gold flex items-center gap-0.5">
                  {Array.from({ length: 5 }).map((_, s) => (
                    <Star key={s} className="size-4 fill-current" />
                  ))}
                </div>
                <blockquote className="mt-4 flex-1 leading-relaxed text-pretty text-zinc-200">
                  “{t.quote}”
                </blockquote>
                <figcaption className="mt-6 flex items-center gap-3">
                  <span
                    className={`grid size-10 place-items-center rounded-full bg-gradient-to-br ${t.accent} text-sm font-semibold text-white`}
                  >
                    {t.initials}
                  </span>
                  <div>
                    <div className="text-sm font-semibold text-white">{t.name}</div>
                    <div className="text-sm text-zinc-500">{t.role}</div>
                  </div>
                </figcaption>
              </figure>
            </Reveal>
          ))}
        </div>
      </Container>
    </section>
  );
}
