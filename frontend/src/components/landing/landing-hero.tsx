"use client";

/**
 * Landing hero — the cinematic single-screen composition for the marketing home.
 *
 * A misty blue mountain-valley backdrop (with cherry-blossom corner glows and a
 * couple of drifting hot-air balloons) frames the editorial headline and a
 * prompt-style search at the centre, flanked by floating glass cards (next
 * adventure, popular picks, live weather, a passport stamp), the real agent
 * line-up with progress, a capability strip, and an inspiration rail. The
 * ratings / plan counts here are illustrative marketing figures, by design.
 */

import { type FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { motion, useReducedMotion } from "framer-motion";
import {
  ArrowRight,
  Camera,
  Clock,
  CloudSun,
  Compass,
  Globe2,
  Hotel,
  MapPin,
  Pause,
  PiggyBank,
  Plane,
  Play,
  Sparkles,
  Star,
  TrainFront,
  TrendingUp,
  UsersRound,
  UtensilsCrossed,
  Wallet,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

const AGENTS: { icon: LucideIcon; label: string; status: string; pct: number; tint: string }[] = [
  { icon: Plane, label: "Flight Agent", status: "Scanning flights…", pct: 76, tint: "text-cyan" },
  { icon: Hotel, label: "Hotel Agent", status: "Finding best stays…", pct: 64, tint: "text-gold" },
  { icon: UtensilsCrossed, label: "Food Agent", status: "Discovering cuisine…", pct: 58, tint: "text-emerald" }, // prettier-ignore
  { icon: Compass, label: "Local Guide", status: "Curating experiences…", pct: 72, tint: "text-cyan" },
  { icon: CloudSun, label: "Weather Agent", status: "Analyzing weather…", pct: 90, tint: "text-sky-300" },
  { icon: Wallet, label: "Budget Agent", status: "Optimizing budget…", pct: 68, tint: "text-emerald" },
  { icon: TrainFront, label: "Transport Agent", status: "Planning transport…", pct: 60, tint: "text-gold" }, // prettier-ignore
  { icon: Camera, label: "Attraction Agent", status: "Finding must-see…", pct: 55, tint: "text-cyan" },
];

const CAPABILITIES: { icon: LucideIcon; title: string; sub: string; tint: string }[] = [
  { icon: UsersRound, title: "8 AI Agents", sub: "Working together", tint: "text-cyan" },
  { icon: Clock, title: "Real-time", sub: "Intelligent planning", tint: "text-emerald" },
  { icon: TrendingUp, title: "Personalized", sub: "Just for you", tint: "text-gold" },
  { icon: PiggyBank, title: "Save time & money", sub: "Smart optimizations", tint: "text-sky-300" },
];

const POPULAR = [
  { name: "Swiss Alps", img: "/scenery/alps.jpg", rating: "4.9", plans: "2.1K" },
  { name: "Bali Escape", img: "/scenery/tropical.jpg", rating: "4.8", plans: "1.8K" },
];

const INSPIRATION = [
  { name: "Japan", tags: "Culture · Food · Adventure", rating: "4.9", reviews: "2.3K", img: "/scenery/japan-blossom.jpg" }, // prettier-ignore
  { name: "Maldives", tags: "Relax · Beaches · Luxury", rating: "4.8", reviews: "1.9K", img: "/scenery/tropical.jpg" }, // prettier-ignore
  { name: "Iceland", tags: "Nature · Adventure · Unique", rating: "4.9", reviews: "1.6K", img: "/scenery/aurora.jpg" }, // prettier-ignore
  { name: "Italy", tags: "History · Food · Romance", rating: "4.8", reviews: "2.7K", img: "/scenery/coast.jpg" },
  { name: "Switzerland", tags: "Mountains · Lakes · Peace", rating: "4.9", reviews: "1.4K", img: "/scenery/mountains.jpg" }, // prettier-ignore
  { name: "Dubai", tags: "Luxury · Modern · Shopping", rating: "4.7", reviews: "1.3K", img: "/scenery/dubai-night.jpg" }, // prettier-ignore
];

export function LandingHero() {
  const router = useRouter();
  const reduce = useReducedMotion();
  const [query, setQuery] = useState("");
  const [playing, setPlaying] = useState(false);

  const rise = (delay: number) =>
    reduce
      ? {}
      : {
          initial: { opacity: 0, y: 18 },
          animate: { opacity: 1, y: 0 },
          transition: { duration: 0.6, delay, ease: [0.22, 1, 0.36, 1] as const },
        };

  function planTrip(e: FormEvent) {
    e.preventDefault();
    const q = query.trim();
    router.push(q ? `/register?intent=${encodeURIComponent(q)}` : "/register");
  }

  return (
    <section className="relative min-h-dvh overflow-hidden pt-24 pb-14">
      {/* ── Backdrop: misty blue mountain valley ─────────────────────────── */}
      <div
        aria-hidden
        className="animate-kenburns absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url(/scenery/mountain-valley.jpg)" }}
      />
      {/* Cool blue wash + navy grounding to match the reference tone. */}
      <div
        aria-hidden
        className="absolute inset-0 bg-gradient-to-b from-[#0a1730]/55 via-[#0a1428]/45 to-[#060b16]"
      />
      <div aria-hidden className="absolute inset-0 bg-[#0b1a33]/25" />
      {/* Cherry-blossom hint — soft pink glows framing the top-left / left. */}
      <div
        aria-hidden
        className="pointer-events-none absolute -top-10 -left-16 size-[26rem] rounded-full opacity-40 blur-[90px]"
        style={{ background: "radial-gradient(circle, rgba(244,164,197,0.5), transparent 68%)" }}
      />
      <div
        aria-hidden
        className="pointer-events-none absolute top-1/3 -left-24 size-[22rem] rounded-full opacity-30 blur-[90px]"
        style={{ background: "radial-gradient(circle, rgba(236,140,180,0.45), transparent 68%)" }}
      />
      {/* Drifting hot-air balloons. */}
      <Balloon className="animate-floaty absolute top-[16%] left-[26%] w-10 opacity-90 [animation-duration:9s]" />
      <Balloon className="animate-floaty absolute top-[10%] right-[30%] w-14 opacity-95 [animation-duration:11s]" />
      <Balloon className="animate-floaty absolute top-[26%] right-[16%] w-8 opacity-70 [animation-duration:8s]" />

      <div className="relative z-10 mx-auto w-full max-w-[1600px] px-4 sm:px-6 lg:px-10">
        {/* ── Centre stage + floating side cards ─────────────────────────── */}
        <div className="relative">
          {/* Left floating cards (xl+) */}
          <div className="pointer-events-none absolute top-0 left-0 hidden w-64 flex-col gap-4 xl:flex">
            <motion.div {...rise(0.15)} className="pointer-events-auto">
              <NextAdventureCard />
            </motion.div>
            <motion.div {...rise(0.25)} className="pointer-events-auto">
              <PopularCard />
            </motion.div>
          </div>

          {/* Right floating cards (xl+) */}
          <div className="pointer-events-none absolute top-0 right-0 hidden w-60 flex-col items-end gap-4 xl:flex">
            <motion.div {...rise(0.15)} className="pointer-events-auto w-full">
              <WeatherCard />
            </motion.div>
            <motion.div {...rise(0.3)} className="pointer-events-auto">
              <PassportStamp />
            </motion.div>
          </div>

          {/* Hero copy + prompt */}
          <div className="mx-auto max-w-3xl pt-4 text-center">
            <motion.span
              {...rise(0)}
              className="glass inline-flex items-center gap-2 rounded-full px-4 py-1.5 text-[0.7rem] font-semibold tracking-[0.22em] text-zinc-100 uppercase"
            >
              <Sparkles className="text-gold size-3.5" />
              Multi-agent travel intelligence
            </motion.span>

            <motion.h1
              {...rise(0.06)}
              className="mt-6 text-6xl leading-[0.98] font-bold tracking-tight text-white drop-shadow-[0_4px_30px_rgba(0,0,0,0.7)] sm:text-7xl lg:text-8xl"
            >
              Where Should Your <br />
              Next <span className="text-aurora font-serif font-normal italic">Story Begin?</span>
            </motion.h1>

            <motion.p
              {...rise(0.12)}
              className="mx-auto mt-6 max-w-xl text-lg text-zinc-200/90 drop-shadow-[0_1px_10px_rgba(0,0,0,0.6)]"
            >
              A team of specialist AI agents collaborate in real time to craft one seamless, personal
              journey — just for you.
            </motion.p>

            {/* Prompt bar with a gold glow (matches the reference). */}
            <motion.form
              {...rise(0.18)}
              onSubmit={planTrip}
              className="relative mx-auto mt-9 flex max-w-2xl items-center gap-3 rounded-2xl border border-gold/40 bg-[#0a1220]/70 p-2.5 pl-5 shadow-[0_0_50px_-12px_rgba(240,190,90,0.55)] backdrop-blur-xl focus-within:border-gold/70"
            >
              <Sparkles className="text-gold size-5 shrink-0" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="10 days in Japan in October with a budget of $2500. Love food, history and photography."
                aria-label="Describe your dream trip"
                className="min-w-0 flex-1 bg-transparent text-base text-white placeholder:text-zinc-400 focus:outline-none"
              />
              <button
                type="submit"
                className="from-emerald to-cyan focus-ring inline-flex shrink-0 items-center gap-2 rounded-xl bg-gradient-to-r px-5 py-3 text-base font-semibold text-[#04140f] shadow-[0_0_26px_-6px_rgba(52,211,153,0.75)] transition-transform hover:scale-[1.03]"
              >
                Plan my trip
                <ArrowRight className="size-4" />
              </button>
            </motion.form>
          </div>

          {/* Agent line-up */}
          <motion.div {...rise(0.24)} className="mt-10">
            <p className="mb-3 flex items-center gap-2 text-sm font-medium text-zinc-200">
              <Sparkles className="text-gold size-4" />
              Your AI Agents are ready
            </p>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 xl:grid-cols-8">
              {AGENTS.map((a) => (
                <AgentCard key={a.label} {...a} />
              ))}
            </div>
          </motion.div>
        </div>

        {/* Capability strip */}
        <motion.div
          {...rise(0.3)}
          className="glass-panel mt-6 grid grid-cols-2 gap-x-6 gap-y-4 rounded-2xl p-5 sm:grid-cols-4 sm:divide-x sm:divide-white/10"
        >
          {CAPABILITIES.map((c) => (
            <div key={c.title} className="flex items-center gap-3 sm:justify-center">
              <span className="glass grid size-11 shrink-0 place-items-center rounded-xl">
                <c.icon className={`size-5 ${c.tint}`} />
              </span>
              <div>
                <p className="text-base font-semibold text-white">{c.title}</p>
                <p className="text-sm text-zinc-400">{c.sub}</p>
              </div>
            </div>
          ))}
        </motion.div>

        {/* Inspiration rail */}
        <motion.div {...rise(0.36)} className="mt-8">
          <div className="mb-3 flex items-center justify-between">
            <p className="flex items-center gap-2 text-sm font-medium text-zinc-200">
              <Sparkles className="text-gold size-4" />
              Inspiration for your next journey
            </p>
            <Link
              href="/explore"
              aria-label="Explore more destinations"
              className="focus-ring glass grid size-9 place-items-center rounded-full text-white transition-transform hover:scale-105"
            >
              <ArrowRight className="size-4" />
            </Link>
          </div>
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
            {INSPIRATION.map((d) => (
              <InspirationCard key={d.name} {...d} />
            ))}
          </div>
        </motion.div>
      </div>

      {/* Floating music widget (decorative) */}
      <div className="glass-panel absolute bottom-5 left-5 z-20 hidden items-center gap-3 rounded-2xl p-2.5 pr-4 lg:flex">
        <span className="from-cyan to-emerald grid size-10 place-items-center rounded-xl bg-gradient-to-br">
          <Equalizer active={playing} />
        </span>
        <div className="leading-tight">
          <p className="text-sm font-semibold text-white">Travel Vibes</p>
          <p className="text-xs text-zinc-400">Ambient playlist</p>
        </div>
        <button
          type="button"
          onClick={() => setPlaying((p) => !p)}
          aria-label={playing ? "Pause ambience" : "Play ambience"}
          aria-pressed={playing}
          className="focus-ring grid size-9 place-items-center rounded-full bg-white text-[#060b16] transition-transform hover:scale-105"
        >
          {playing ? <Pause className="size-4 fill-current" /> : <Play className="size-4 fill-current" />}
        </button>
      </div>
    </section>
  );
}

/* ── Sub-components ──────────────────────────────────────────────────────── */

function AgentCard({ icon: Icon, label, status, pct, tint }: (typeof AGENTS)[number]) {
  return (
    <div className="glass-panel group relative overflow-hidden rounded-2xl p-3.5 transition-transform duration-300 hover:-translate-y-1">
      <div className="flex items-start justify-between gap-2">
        <span className={`glass grid size-9 place-items-center rounded-lg ${tint}`}>
          <Icon className="size-4" />
        </span>
        <span className="tabular text-sm font-semibold text-white">{pct}%</span>
      </div>
      <p className="mt-2.5 truncate text-sm font-semibold text-white">{label}</p>
      <p className="truncate text-xs text-zinc-400">{status}</p>
      <span className="mt-2.5 block h-1.5 overflow-hidden rounded-full bg-white/10">
        <span
          className="block h-full rounded-full bg-gradient-to-r from-cyan-400 to-emerald-400"
          style={{ width: `${pct}%` }}
        />
      </span>
    </div>
  );
}

function NextAdventureCard() {
  return (
    <Link
      href="/register"
      className="glass-panel focus-ring block rounded-2xl p-4 transition-colors hover:bg-white/[0.09]"
    >
      <div className="flex items-center gap-2 text-sm text-zinc-300">
        <Globe2 className="text-cyan size-4" />
        Your next adventure
      </div>
      <p className="mt-1 flex items-center gap-2 text-2xl font-semibold text-white">
        Anywhere <ArrowRight className="text-gold size-5" />
      </p>
      <div className="mt-3 flex items-center gap-2">
        <div className="flex -space-x-2">
          {["from-cyan to-emerald", "from-gold to-amber-500", "from-violet-500 to-fuchsia-500"].map(
            (g, i) => (
              <span
                key={i}
                className={`bg-gradient-to-br ${g} size-6 rounded-full ring-2 ring-[#0b1220]`}
              />
            ),
          )}
        </div>
        <span className="text-xs text-zinc-400">12K+ travelers planning now</span>
      </div>
    </Link>
  );
}

function PopularCard() {
  return (
    <div className="glass-panel rounded-2xl p-4">
      <p className="text-[0.7rem] font-semibold tracking-wide text-zinc-400 uppercase">
        Popular this week
      </p>
      <div className="mt-3 space-y-3">
        {POPULAR.map((p) => (
          <Link
            key={p.name}
            href="/register"
            className="focus-ring flex items-center gap-3 rounded-xl transition-colors hover:bg-white/5"
          >
            <span
              aria-hidden
              className="size-11 shrink-0 rounded-lg bg-cover bg-center ring-1 ring-white/10"
              style={{ backgroundImage: `url(${p.img})` }}
            />
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold text-white">{p.name}</p>
              <p className="flex items-center gap-1 text-xs text-zinc-400">
                <Star className="size-3 fill-amber-300 text-amber-300" />
                {p.rating} · {p.plans} plans
              </p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

function WeatherCard() {
  return (
    <Link
      href="/register"
      className="glass-panel focus-ring block w-full rounded-2xl p-4 transition-colors hover:bg-white/[0.09]"
    >
      <p className="flex items-center gap-1.5 text-sm text-zinc-300">
        <MapPin className="text-gold size-4" /> Tokyo, Japan
      </p>
      <div className="mt-1 flex items-center justify-between">
        <span className="text-4xl font-bold text-white">21°</span>
        <CloudSun className="size-10 text-sky-300 drop-shadow-[0_0_12px_rgba(125,211,252,0.5)]" />
      </div>
      <div className="mt-1 flex items-end justify-between">
        <div>
          <p className="text-sm font-medium text-white">Perfect weather</p>
          <p className="text-xs text-zinc-400">for exploring</p>
        </div>
        <span className="glass grid size-8 place-items-center rounded-full text-white">
          <ArrowRight className="size-4" />
        </span>
      </div>
    </Link>
  );
}

function PassportStamp() {
  return (
    <div className="glass-panel rounded-2xl p-4">
      <p className="mb-2 text-right text-xs text-zinc-400">Adventure Awaits</p>
      <div className="text-emerald/90 relative grid size-24 place-items-center rounded-full border-2 border-dashed border-current">
        <span className="absolute inset-2 rounded-full border border-current/50" />
        <span className="text-center leading-none">
          <span className="block text-[0.5rem] tracking-[0.2em]">JOURNEY</span>
          <Plane className="mx-auto mt-1 size-6" />
          <span className="mt-1 block text-[0.5rem] tracking-[0.2em]">STARTS HERE</span>
        </span>
      </div>
    </div>
  );
}

function InspirationCard({ name, tags, rating, reviews, img }: (typeof INSPIRATION)[number]) {
  return (
    <Link
      href="/register"
      className="group focus-ring relative block h-40 overflow-hidden rounded-2xl border border-white/10 shadow-lg transition-shadow hover:shadow-[0_24px_60px_-24px_rgba(0,0,0,0.85)]"
    >
      <div
        aria-hidden
        className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-110"
        style={{ backgroundImage: `url(${img})` }}
      />
      <div className="absolute inset-0 bg-gradient-to-t from-[#060b16] via-[#060b16]/25 to-transparent" />
      <div className="absolute inset-x-0 bottom-0 p-3">
        <h3 className="text-base font-semibold text-white drop-shadow-sm">{name}</h3>
        <p className="truncate text-[0.7rem] text-zinc-300">{tags}</p>
        <p className="mt-1 flex items-center gap-1 text-xs font-medium text-white">
          <Star className="size-3 fill-amber-300 text-amber-300" />
          {rating} <span className="text-zinc-400">({reviews})</span>
        </p>
      </div>
    </Link>
  );
}

/** Decorative hot-air balloon. */
function Balloon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 40 56" className={className} aria-hidden fill="none">
      <path
        d="M20 2C10 2 3 9 3 19c0 8 6 13 11 17h12c5-4 11-9 11-17C37 9 30 2 20 2Z"
        fill="url(#balloon)"
      />
      <path d="M14 36c1.5 3 3.5 5 6 6 2.5-1 4.5-3 6-6" stroke="#0b1220" strokeOpacity="0.35" />
      <rect x="17.5" y="44" width="5" height="4" rx="1" fill="#3b2a1a" />
      <path d="M16 40l1.5 4M24 40l-1.5 4" stroke="#e8d5b0" strokeWidth="0.6" />
      <defs>
        <linearGradient id="balloon" x1="3" y1="2" x2="37" y2="36" gradientUnits="userSpaceOnUse">
          <stop stopColor="#f59e9e" />
          <stop offset="0.5" stopColor="#f0b46a" />
          <stop offset="1" stopColor="#67c8a3" />
        </linearGradient>
      </defs>
    </svg>
  );
}

/** Tiny animated equalizer for the ambience widget (pure decoration). */
function Equalizer({ active }: { active: boolean }) {
  return (
    <span className="flex items-end gap-0.5" aria-hidden>
      {[0, 1, 2, 3].map((i) => (
        <span
          key={i}
          className={`w-0.5 rounded-full bg-[#060b16] ${active ? "animate-floaty" : ""}`}
          style={{ height: `${[10, 16, 8, 13][i]}px`, animationDelay: `${i * 0.12}s` }}
        />
      ))}
    </span>
  );
}
