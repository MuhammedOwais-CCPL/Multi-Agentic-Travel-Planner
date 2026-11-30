/**
 * Typed, centralised access to public environment variables.
 *
 * Purpose:
 *   Provide a single, validated place to read `NEXT_PUBLIC_*` variables so the
 *   rest of the app never touches `process.env` directly. This keeps env usage
 *   discoverable and gives sensible local defaults during development.
 *
 * Note:
 *   Only `NEXT_PUBLIC_`-prefixed variables are available in the browser. Server
 *   secrets must never be exposed here.
 */

export const env = {
  /** Base URL of the backend API. */
  apiUrl: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
} as const;
