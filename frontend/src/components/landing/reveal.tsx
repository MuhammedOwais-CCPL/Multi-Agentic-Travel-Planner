"use client";

/**
 * Scroll-reveal wrapper.
 *
 * Fades and lifts its children into view once, when scrolled near. Honours the
 * user's "reduce motion" preference by rendering statically with no animation.
 */

import { type ReactNode } from "react";
import { motion, useReducedMotion } from "framer-motion";

interface RevealProps {
  children: ReactNode;
  className?: string;
  /** Animation delay in seconds (stagger items by passing increasing values). */
  delay?: number;
  /** Vertical travel distance in pixels. */
  y?: number;
}

export function Reveal({ children, className, delay = 0, y = 18 }: RevealProps) {
  const prefersReducedMotion = useReducedMotion();

  if (prefersReducedMotion) {
    return <div className={className}>{children}</div>;
  }

  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-80px" }}
      transition={{ duration: 0.6, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </motion.div>
  );
}
