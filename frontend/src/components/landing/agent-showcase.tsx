/** "Meet your travel team" — the specialist agents presented as a real team. */

import {
  BedDouble,
  Compass,
  type LucideIcon,
  Plane,
  Radar,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";

import { Container } from "@/components/landing/container";
import { Reveal } from "@/components/landing/reveal";

interface AgentCard {
  icon: LucideIcon;
  name: string;
  role: string;
  accent: string;
}

const AGENTS: AgentCard[] = [
  {
    icon: Compass,
    name: "Destination",
    role: "Finds places that fit your taste",
    accent: "text-teal",
  },
  {
    icon: Plane,
    name: "Flights",
    role: "Balances price, time, and comfort",
    accent: "text-violet",
  },
  {
    icon: BedDouble,
    name: "Stay",
    role: "Matches neighborhoods to your vibe",
    accent: "text-teal",
  },
  {
    icon: UtensilsCrossed,
    name: "Food",
    role: "Books the meals you'll remember",
    accent: "text-gold",
  },
  { icon: Wallet, name: "Budget", role: "Keeps every choice in your range", accent: "text-violet" },
  { icon: Radar, name: "Monitor", role: "Watches the trip in real time", accent: "text-teal" },
];

export function AgentShowcase() {
  return (
    <section id="agents" className="scroll-mt-24 py-24 sm:py-32">
      <Container>
        <div className="grid gap-12 lg:grid-cols-[0.8fr_1.2fr] lg:items-center lg:gap-16">
          <Reveal>
            <div className="max-w-md">
              <p className="text-teal text-xs font-medium tracking-[0.2em] uppercase">
                Meet your team
              </p>
              <h2 className="mt-3 text-4xl font-semibold tracking-tight text-balance text-white sm:text-5xl">
                Specialists for every part of the trip.
              </h2>
              <p className="mt-4 text-lg leading-relaxed text-pretty text-zinc-400">
                Instead of one generic chatbot, you get a coordinated team — each agent an expert in
                its domain, all working from the same understanding of you.
              </p>
              <p className="mt-4 leading-relaxed text-pretty text-zinc-500">
                A coordinating planner keeps them in sync, resolves disagreements, and makes sure
                the final itinerary is greater than the sum of its parts.
              </p>
            </div>
          </Reveal>

          <div className="grid gap-4 sm:grid-cols-2">
            {AGENTS.map((agent, i) => (
              <Reveal key={agent.name} delay={0.05 * i}>
                <div className="flex items-start gap-4 rounded-2xl border border-white/10 bg-white/[0.03] p-5 transition-colors hover:border-white/20">
                  <span className="grid size-11 shrink-0 place-items-center rounded-xl border border-white/10 bg-white/5">
                    <agent.icon className={`size-5 ${agent.accent}`} />
                  </span>
                  <div>
                    <h3 className="font-semibold text-white">{agent.name}</h3>
                    <p className="mt-1 text-sm text-zinc-400">{agent.role}</p>
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </Container>
    </section>
  );
}
