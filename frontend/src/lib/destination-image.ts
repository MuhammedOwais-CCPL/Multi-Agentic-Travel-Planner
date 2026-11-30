"use client";

/**
 * Resolves a real photo for a destination city lazily via Wikipedia's REST
 * summary endpoint — free, keyless, CORS-enabled. Results are cached in-process
 * so each city is fetched at most once. Falls back to the local scene mapper
 * until (or unless) a photo resolves, so cards always show something immersive.
 */

import { useEffect, useState } from "react";

import { sceneFor } from "@/lib/scene";

const cache = new Map<string, string>();

async function fetchWikiImage(title: string): Promise<string | null> {
  try {
    const res = await fetch(
      `https://en.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title)}?redirect=true`,
    );
    if (!res.ok) return null;
    const json = (await res.json()) as {
      originalimage?: { source?: string };
      thumbnail?: { source?: string };
    };
    return json.originalimage?.source ?? json.thumbnail?.source ?? null;
  } catch {
    return null;
  }
}

async function resolve(city: string, country: string): Promise<string | null> {
  for (const title of [city, `${city} (city)`, country]) {
    const url = await fetchWikiImage(title);
    if (url) return url;
  }
  return null;
}

/**
 * Returns the best available background image for a destination: a cached/real
 * Wikipedia photo when resolved, otherwise the scene-mapper fallback.
 */
export function useDestinationImage(city: string, country: string): string {
  const key = `${city}|${country}`;
  const [src, setSrc] = useState<string>(() => cache.get(key) ?? sceneFor(`${city} ${country}`));

  useEffect(() => {
    if (cache.has(key)) return;
    let cancelled = false;
    void resolve(city, country).then((url) => {
      if (!url) return;
      cache.set(key, url);
      if (!cancelled) setSrc(url);
    });
    return () => {
      cancelled = true;
    };
  }, [key, city, country]);

  return src;
}

/**
 * Same as {@link useDestinationImage} but takes a single free-text label such as
 * "Dubai" or "Makkah, Saudi Arabia" (a trip's `destination`). Splits it into
 * city + country so trip cards and itineraries show the *real* place — not one
 * of a handful of generic scenery photos.
 */
export function useDestinationImageFromLabel(label: string): string {
  const parts = (label ?? "").split(",");
  const city = (parts[0] ?? "").trim() || (label ?? "").trim();
  const country = (parts[1] ?? "").trim();
  return useDestinationImage(city, country);
}
