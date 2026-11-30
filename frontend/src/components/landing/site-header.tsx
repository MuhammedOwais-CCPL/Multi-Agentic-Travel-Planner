"use client";

/**
 * Floating glassmorphism navigation.
 *
 * A centered frosted pill that hovers over the cinematic background, gaining a
 * touch more presence once scrolled. Logo on the left, primary nav in the
 * middle, and the traveller controls (notifications, profile) on the right.
 * Collapses to an animated glass sheet on mobile.
 */

import { useEffect, useState } from "react";
import Link from "next/link";
import { Bell, Compass, Menu, Moon, User, X } from "lucide-react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";

import { Logo } from "@/components/landing/logo";
import { cn } from "@/lib/utils";

const NAV_LINKS = [
  { label: "Home", href: "/" },
  { label: "Explore", href: "/explore" },
  { label: "Destinations", href: "/explore#destinations" },
  { label: "AI Planner", href: "/ai-planner" },
  { label: "My Trips", href: "/trips" },
] as const;

export function SiteHeader() {
  const [scrolled, setScrolled] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const prefersReducedMotion = useReducedMotion();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    document.body.style.overflow = menuOpen ? "hidden" : "";
    return () => {
      document.body.style.overflow = "";
    };
  }, [menuOpen]);

  return (
    <header className="fixed inset-x-0 top-0 z-50 px-4">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-50 focus:rounded-lg focus:bg-white focus:px-4 focus:py-2 focus:text-sm focus:font-medium focus:text-black"
      >
        Skip to content
      </a>

      <div
        className={cn(
          "mx-auto mt-3 flex max-w-7xl items-center justify-between gap-3 rounded-full px-3 py-2 transition-all duration-300 sm:px-4",
          scrolled ? "glass-panel" : "glass",
        )}
      >
        <Link href="/" aria-label="AI Travel Planner home" className="rounded-full pl-1">
          <Logo />
        </Link>

        <nav
          aria-label="Primary"
          className="hidden items-center gap-0.5 lg:absolute lg:left-1/2 lg:flex lg:-translate-x-1/2"
        >
          {NAV_LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              aria-current={link.label === "Home" ? "page" : undefined}
              className={cn(
                "rounded-full px-3.5 py-2 text-sm transition-colors focus-visible:ring-2 focus-visible:ring-white/40 focus-visible:outline-none",
                link.label === "Home"
                  ? "bg-white/12 font-medium text-white"
                  : "text-zinc-300 hover:bg-white/10 hover:text-white",
              )}
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-1">
          <button
            type="button"
            aria-label="Toggle theme"
            className="hidden size-9 place-items-center rounded-full text-zinc-200 transition-colors hover:bg-white/10 hover:text-white focus-visible:ring-2 focus-visible:ring-white/40 focus-visible:outline-none sm:grid"
          >
            <Moon className="size-[1.05rem]" />
          </button>
          <button
            type="button"
            aria-label="Notifications"
            className="relative hidden size-9 place-items-center rounded-full text-zinc-200 transition-colors hover:bg-white/10 hover:text-white focus-visible:ring-2 focus-visible:ring-white/40 focus-visible:outline-none sm:grid"
          >
            <Bell className="size-[1.05rem]" />
            <span className="bg-gold absolute top-2 right-2.5 size-1.5 rounded-full ring-2 ring-[#060b16]" />
          </button>
          <Link
            href="/login"
            aria-label="Sign in to your profile"
            className="from-teal to-emerald ml-1 grid size-9 place-items-center rounded-full bg-gradient-to-br text-[#060b16] ring-2 ring-white/25 transition-transform hover:scale-105"
          >
            <User className="size-[1.05rem]" />
          </Link>

          <button
            type="button"
            onClick={() => setMenuOpen((v) => !v)}
            aria-expanded={menuOpen}
            aria-controls="mobile-menu"
            aria-label={menuOpen ? "Close menu" : "Open menu"}
            className="ml-1 inline-flex size-9 items-center justify-center rounded-full text-zinc-200 hover:bg-white/10 focus-visible:ring-2 focus-visible:ring-white/40 focus-visible:outline-none lg:hidden"
          >
            {menuOpen ? <X className="size-5" /> : <Menu className="size-5" />}
          </button>
        </div>
      </div>

      <AnimatePresence>
        {menuOpen && (
          <motion.div
            id="mobile-menu"
            initial={prefersReducedMotion ? false : { opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={prefersReducedMotion ? { opacity: 0 } : { opacity: 0, y: -8 }}
            transition={{ duration: 0.2, ease: "easeOut" }}
            className="glass-panel mx-auto mt-2 max-w-6xl rounded-3xl p-3 lg:hidden"
          >
            <nav aria-label="Mobile" className="flex flex-col">
              {NAV_LINKS.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setMenuOpen(false)}
                  className="flex items-center gap-2 rounded-2xl px-4 py-3 text-base text-zinc-200 hover:bg-white/10 hover:text-white"
                >
                  <Compass className="text-gold size-4" />
                  {link.label}
                </Link>
              ))}
            </nav>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
