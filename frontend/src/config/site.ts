/**
 * Static site-wide metadata.
 *
 * Centralises product name and description so they are defined once and reused
 * across layout metadata, headers, and SEO tags.
 */

export const siteConfig = {
  name: "AI Travel Planner",
  description:
    "Plan personalized trips with a collaborative team of AI travel agents — transparent, explainable, and tailored to you.",
} as const;

export type SiteConfig = typeof siteConfig;
