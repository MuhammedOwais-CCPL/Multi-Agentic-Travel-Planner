/**
 * Marketing landing page.
 *
 * A cinematic, photography-led homepage for the AI Travel Planner. The hero
 * floats over a slow travel-photo slideshow (fixed, behind everything); the
 * remaining sections sit on solid deep-navy so they stay crisp on scroll.
 * Section components live in `src/components/landing/`.
 */

import { CallToAction } from "@/components/landing/cta";
import { Features } from "@/components/landing/features";
import { HowItWorks } from "@/components/landing/how-it-works";
import { LandingHero } from "@/components/landing/landing-hero";
import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";
import { Testimonials } from "@/components/landing/testimonials";

export default function Home() {
  return (
    // The marketing site is intentionally dark-brand regardless of the app theme.
    <div className="relative text-zinc-100">
      <SiteHeader />
      <main id="main">
        {/* Cinematic single-screen hero that matches the product mock. */}
        <LandingHero />
        {/* Below the fold: supporting marketing sections on solid navy. */}
        <div className="relative bg-[#060b16]">
          <Features />
          <HowItWorks />
          <Testimonials />
          <CallToAction />
          <SiteFooter />
        </div>
      </main>
    </div>
  );
}
