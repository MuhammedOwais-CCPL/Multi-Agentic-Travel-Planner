"use client";

/**
 * Cinematic background slideshow.
 *
 * Full-bleed travel photography that slowly cross-fades while each frame gently
 * Ken Burns–zooms, layered under a deep-navy overlay + blur + vignette so any
 * foreground content stays legible. Fixed-position and pointer-events-none so it
 * sits behind the whole page. Honours "reduce motion": shows a single still
 * frame with no transitions.
 */

import { useEffect, useState } from "react";
import { useReducedMotion } from "framer-motion";

/** Ordered set of scenes — temple, alps, islands, skylines, aurora, desert… */
export const TRAVEL_SCENES = [
  "/scenery/torii.jpg",
  "/scenery/alps.jpg",
  "/scenery/santorini.jpg",
  "/scenery/tokyo-night.jpg",
  "/scenery/aurora.jpg",
  "/scenery/tropical.jpg",
  "/scenery/dubai-night.jpg",
  "/scenery/desert.jpg",
  "/scenery/paris.jpg",
  "/scenery/coast.jpg",
] as const;

interface BackgroundSlideshowProps {
  images?: readonly string[];
  /** Milliseconds each frame is held before cross-fading. */
  interval?: number;
  /** Fixed to the viewport (default) or absolute within a relative parent. */
  fixed?: boolean;
}

export function BackgroundSlideshow({
  images = TRAVEL_SCENES,
  interval = 7000,
  fixed = true,
}: BackgroundSlideshowProps) {
  const [index, setIndex] = useState(0);
  const prefersReducedMotion = useReducedMotion();

  useEffect(() => {
    if (prefersReducedMotion) return;
    const id = setInterval(() => setIndex((i) => (i + 1) % images.length), interval);
    return () => clearInterval(id);
  }, [images.length, interval, prefersReducedMotion]);

  return (
    <div
      aria-hidden
      className={`pointer-events-none overflow-hidden bg-[#060b16] ${
        fixed ? "fixed inset-0 -z-10" : "absolute inset-0 z-0"
      }`}
    >
      {images.map((src, i) => (
        <div
          key={src}
          className="absolute inset-0 transition-opacity duration-[2200ms] ease-in-out"
          style={{ opacity: i === index || prefersReducedMotion ? 1 : 0 }}
        >
          <div
            className={`absolute inset-0 bg-cover bg-center ${
              prefersReducedMotion ? "" : "animate-kenburns"
            }`}
            style={{ backgroundImage: `url(${src})` }}
          />
        </div>
      ))}

      {/* Deep-navy wash + blur keeps photography elegant, not distracting. */}
      <div className="absolute inset-0 bg-[#060b16]/70 backdrop-blur-[3px]" />
      {/* Top-to-bottom gradient anchors the nav and grounds the footer. */}
      <div className="absolute inset-0 bg-gradient-to-b from-[#060b16]/90 via-[#060b16]/45 to-[#060b16]" />
      {/* Cinematic vignette. */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 80% 80% at 50% 30%, transparent 40%, rgba(6,11,22,0.7) 100%)",
        }}
      />
    </div>
  );
}
