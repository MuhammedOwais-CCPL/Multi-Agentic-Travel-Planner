/**
 * Cinematic hero — the immersive first screen.
 *
 * Sits over the global background slideshow. Editorial headline, a value
 * proposition about collaborating AI agents, the glowing search entry point, and
 * a floating constellation of agent cards. A scroll hint anchors the fold.
 */

import { ChevronDown, Sparkles } from "lucide-react";

import { Container } from "@/components/landing/container";
import { HeroAgents } from "@/components/landing/hero-agents";
import { HeroSearch } from "@/components/landing/hero-search";
import { Reveal } from "@/components/landing/reveal";

export function Hero() {
  return (
    <section className="relative flex min-h-dvh flex-col items-center justify-center overflow-hidden pt-32 pb-24">
      {/* Soft local accent glows layered over the photography. */}
      <div aria-hidden className="pointer-events-none absolute inset-0 -z-[1]">
        <div
          className="absolute -top-24 left-1/2 size-[40rem] -translate-x-1/2 rounded-full opacity-30 blur-[120px]"
          style={{
            background:
              "radial-gradient(circle, color-mix(in oklch, var(--color-gold) 45%, transparent), transparent 65%)",
          }}
        />
        <div
          className="absolute right-0 -bottom-32 size-[32rem] rounded-full opacity-25 blur-[120px]"
          style={{
            background:
              "radial-gradient(circle, color-mix(in oklch, var(--color-emerald) 50%, transparent), transparent 65%)",
          }}
        />
      </div>

      <Container className="flex flex-col items-center text-center">
        <Reveal>
          <span className="glass inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-xs font-medium tracking-wide text-zinc-200 uppercase">
            <Sparkles className="text-gold size-3.5" />
            Multi-agent travel intelligence
          </span>
        </Reveal>

        <Reveal delay={0.06}>
          <h1 className="mt-7 max-w-4xl text-5xl leading-[1.04] font-semibold tracking-tight text-balance text-white sm:text-6xl lg:text-7xl">
            Where Should Your Next{" "}
            <span className="text-aurora font-serif font-normal italic">Story Begin?</span>
          </h1>
        </Reveal>

        <Reveal delay={0.12}>
          <p className="mt-6 max-w-2xl text-lg leading-relaxed text-pretty text-zinc-300">
            A team of specialist AI agents — flights, hotels, food, weather, budget and more —
            collaborate in real time to craft one seamless, personal journey. Just describe the trip
            you dream of.
          </p>
        </Reveal>

        <Reveal delay={0.18} className="mt-10 w-full">
          <HeroSearch />
        </Reveal>

        <Reveal delay={0.24} className="w-full">
          <HeroAgents />
        </Reveal>
      </Container>

      <div
        aria-hidden
        className="animate-floaty absolute bottom-6 left-1/2 -translate-x-1/2 text-zinc-400"
      >
        <ChevronDown className="size-6" />
      </div>
    </section>
  );
}
