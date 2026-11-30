"use client";

/**
 * Closing call-to-action with a working (client-side) waitlist form.
 *
 * Validates the email locally and shows a success state. Wiring to the backend
 * happens in a later sprint — for now it demonstrates the conversion surface
 * with proper labels, validation, and feedback.
 */

import { type FormEvent, useState } from "react";
import { ArrowRight, Check } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Container } from "@/components/landing/container";
import { Reveal } from "@/components/landing/reveal";

export function CallToAction() {
  const [email, setEmail] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    if (!valid) {
      setError("Please enter a valid email address.");
      return;
    }
    setError(null);
    setSubmitted(true);
  }

  return (
    <section className="py-24 sm:py-32">
      <Container>
        <Reveal>
          <div className="relative overflow-hidden rounded-[2rem] border border-white/10 px-6 py-16 text-center sm:px-12 sm:py-20">
            {/* Aurora backdrop */}
            <div
              aria-hidden
              className="pointer-events-none absolute inset-0 -z-10"
              style={{
                background:
                  "radial-gradient(80% 120% at 50% 0%, color-mix(in oklch, var(--color-brand) 35%, transparent), transparent 60%), radial-gradient(60% 120% at 80% 100%, color-mix(in oklch, var(--color-violet) 30%, transparent), transparent 60%)",
              }}
            />
            <div aria-hidden className="absolute inset-0 -z-10 bg-[#0a0a0c]/40" />

            <h2 className="mx-auto max-w-2xl text-4xl font-semibold tracking-tight text-balance text-white sm:text-5xl">
              Your next trip is one prompt away.
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-lg text-pretty text-zinc-300">
              Join the private beta and plan your first trip free. No credit card, no spam — just a
              smarter way to travel.
            </p>

            {submitted ? (
              <div
                role="status"
                className="mx-auto mt-8 inline-flex items-center gap-2 rounded-full border border-emerald-400/30 bg-emerald-400/10 px-5 py-3 text-sm font-medium text-emerald-300"
              >
                <Check className="size-4" />
                You&apos;re on the list — check your inbox.
              </div>
            ) : (
              <form
                onSubmit={handleSubmit}
                noValidate
                className="mx-auto mt-8 flex w-full max-w-md flex-col gap-3 sm:flex-row"
              >
                <div className="flex-1 text-left">
                  <label htmlFor="cta-email" className="sr-only">
                    Email address
                  </label>
                  <input
                    id="cta-email"
                    type="email"
                    autoComplete="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    aria-invalid={Boolean(error)}
                    aria-describedby={error ? "cta-email-error" : undefined}
                    className="h-12 w-full rounded-lg border border-white/15 bg-white/10 px-4 text-base text-white placeholder:text-zinc-500 focus:border-white/30 focus:ring-2 focus:ring-white/30 focus:outline-none"
                  />
                </div>
                <Button
                  type="submit"
                  className="h-12 shrink-0 bg-white px-6 text-base font-medium text-black hover:bg-zinc-200"
                >
                  Get early access
                  <ArrowRight className="size-4" />
                </Button>
              </form>
            )}

            {error && (
              <p id="cta-email-error" className="mt-3 text-sm text-red-400">
                {error}
              </p>
            )}
          </div>
        </Reveal>
      </Container>
    </section>
  );
}
