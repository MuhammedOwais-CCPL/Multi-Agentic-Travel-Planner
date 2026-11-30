/**
 * Backend API client.
 *
 * A thin fetch wrapper that:
 * - unwraps the backend's standardized `{ success, message, data }` envelope,
 * - attaches the access token to authenticated requests,
 * - transparently refreshes the access token once on a 401 and retries,
 * - throws a typed `ApiError` (message + field errors) on failure.
 */

import { env } from "@/lib/env";
import { type AuthUser, useAuthStore } from "@/store/use-auth-store";

export interface FieldError {
  field: string | null;
  message: string;
}

export class ApiError extends Error {
  status: number;
  errors: FieldError[];

  constructor(message: string, status: number, errors: FieldError[] = []) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.errors = errors;
  }
}

interface Envelope<T> {
  success: boolean;
  message: string;
  data: T;
  errors?: FieldError[];
}

interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

type RequestOptions = {
  method?: string;
  body?: unknown;
  auth?: boolean;
};

async function refreshAccessToken(): Promise<boolean> {
  const { refreshToken, setTokens, clear } = useAuthStore.getState();
  if (!refreshToken) return false;
  try {
    const res = await fetch(`${env.apiUrl}/api/v1/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
    if (!res.ok) {
      clear();
      return false;
    }
    const json = (await res.json()) as Envelope<TokenPair>;
    setTokens(json.data.access_token, json.data.refresh_token);
    return true;
  } catch {
    clear();
    return false;
  }
}

async function apiFetch<T>(path: string, options: RequestOptions = {}, retry = true): Promise<T> {
  const { method = "GET", body, auth = true } = options;
  const headers: Record<string, string> = { "Content-Type": "application/json" };

  if (auth) {
    const token = useAuthStore.getState().accessToken;
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${env.apiUrl}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  // Attempt a single transparent refresh on an expired/invalid access token.
  if (res.status === 401 && auth && retry) {
    const refreshed = await refreshAccessToken();
    if (refreshed) return apiFetch<T>(path, options, false);
  }

  let json: Envelope<T> | null = null;
  try {
    json = (await res.json()) as Envelope<T>;
  } catch {
    json = null;
  }

  if (!res.ok || !json?.success) {
    throw new ApiError(
      json?.message ?? `Request failed (${res.status})`,
      res.status,
      json?.errors ?? [],
    );
  }
  return json.data;
}

// --- Auth endpoints --------------------------------------------------------

export interface RegisterPayload {
  email: string;
  username: string;
  password: string;
  full_name?: string;
}

export const authApi = {
  register: (payload: RegisterPayload) =>
    apiFetch<AuthUser>("/api/v1/auth/register", { method: "POST", body: payload, auth: false }),

  login: (email: string, password: string) =>
    apiFetch<TokenPair>("/api/v1/auth/login", {
      method: "POST",
      body: { email, password },
      auth: false,
    }),

  me: () => apiFetch<AuthUser>("/api/v1/auth/me"),

  updateProfile: (payload: { full_name?: string; profile_image_url?: string }) =>
    apiFetch<AuthUser>("/api/v1/auth/me", { method: "PATCH", body: payload }),

  logout: () => apiFetch<null>("/api/v1/auth/logout", { method: "POST" }),
};

// --- Planner (multi-agent) endpoints ---------------------------------------

export interface PlanRequestPayload {
  message: string;
  origin?: string;
  destination?: string;
  start_date?: string;
  end_date?: string;
  duration_days?: number;
  interests?: string[];
  budget?: number;
  budget_tier?: string;
  currency?: string;
  travelers?: number;
  /** How many days of the itinerary to detail (progressive disclosure). */
  detail_days?: number;
  /** Skip clarifying questions and plan with sensible assumptions. */
  allow_assumptions?: boolean;
  /** When false, plan without applying remembered preferences ("fresh start"). */
  use_preferences?: boolean;
}

export interface ClarifyingQuestion {
  field: string;
  question: string;
  options: string[];
}

export interface DayPlan {
  day: number;
  date?: string | null;
  title: string;
  weather?: string | null;
  /** arrival | explore | rest | day_trip | departure — drives the day badge. */
  day_type?: string;
  /** Approximate travel time for a day-trip day (e.g. "~2h by train"). */
  travel_note?: string | null;
  morning: string;
  afternoon: string;
  evening: string;
}

export interface ItineraryOutlineView {
  focus: string;
  days: string[];
  detailed: DayPlan[];
  total_days: number;
  detailed_through: number;
  has_more: boolean;
}

// --- Normalized provider result shapes (mirror backend integration models) --
// Each carries `source` + `is_live` so the UI can label data live vs estimated.

export interface FlightOption {
  airline: string;
  flight_number?: string | null;
  origin: string;
  destination: string;
  departure_time?: string | null;
  arrival_time?: string | null;
  duration: string;
  stops: number;
  price: number;
  currency: string;
  /** Deep link to a real booking site (Google Flights), pre-filled. */
  booking_url?: string | null;
}

export interface HotelOption {
  name: string;
  area?: string | null;
  rating?: number | null;
  price_per_night?: number | null;
  currency: string;
  amenities: string[];
  image_url?: string | null;
  /** Deep link to a real booking site (Booking.com), pre-filled. */
  booking_url?: string | null;
}

export interface PlaceOption {
  name: string;
  category: string;
  address?: string | null;
  rating?: number | null;
  user_ratings?: number | null;
  price_level?: string | null;
  open_now?: boolean | null;
  cuisine?: string | null;
  /** Link to view the place on Google Maps. */
  maps_url?: string | null;
  /** Representative photo (Wikimedia thumbnail) when available. */
  image_url?: string | null;
}

export interface DailyForecast {
  date: string;
  temp_min_c: number;
  temp_max_c: number;
  condition: string;
}

export interface WeatherReport {
  location: string;
  country?: string | null;
  temp_c?: number | null;
  feels_like_c?: number | null;
  condition: string;
  humidity?: number | null;
  wind_kph?: number | null;
  forecast: DailyForecast[];
  packing: string[];
  advice: string;
  source: string;
  is_live: boolean;
}

export interface ConversionResult {
  amount: number;
  converted: number;
  rate: number;
  from_currency: string;
  to_currency: string;
  source: string;
  is_live: boolean;
}

export interface SearchEnvelope<T> {
  options: T[];
  source: string;
  is_live: boolean;
  note?: string | null;
}

export interface ExecutionEvent {
  execution_id: string;
  type:
    | "run_started"
    | "intake_parsed"
    | "memory_retrieved"
    | "supervisor_routed"
    | "agent_started"
    | "agent_completed"
    | "agent_failed"
    | "memory_stored"
    | "run_completed";
  agent: string | null;
  message: string;
  timestamp: string;
  duration_ms: number | null;
  data?: Record<string, unknown> | null;
}

export interface AgentResultView {
  agent: string;
  status: "pending" | "running" | "completed" | "failed" | "skipped";
  summary: string;
  data: Record<string, unknown>;
  errors: string[];
  duration_ms: number | null;
}

export interface TripHealth {
  score: number;
  dimensions: Record<string, number>;
  notes: string[];
}

export interface PlanResult {
  status?: "complete" | "needs_clarification";
  headline: string;
  message: string;
  completed: string[];
  failed: string[];
  agents: Record<string, AgentResultView>;
  health?: TripHealth;
  /** Present when status is "needs_clarification". */
  questions?: ClarifyingQuestion[];
}

export interface PlanRun {
  execution_id: string;
  provider: string;
  result: PlanResult;
  events: ExecutionEvent[];
}

export const plannerApi = {
  agents: () => apiFetch<{ agents: string[]; tools: unknown[] }>("/api/v1/planner/agents"),
  run: (payload: PlanRequestPayload) =>
    apiFetch<PlanRun>("/api/v1/planner/run", { method: "POST", body: payload }),
};

// --- Memory endpoints ------------------------------------------------------

export interface MemoryView {
  id: string;
  memory_type: string;
  content: string;
  source: string;
  created_at: string;
}

export const memoryApi = {
  list: () => apiFetch<MemoryView[]>("/api/v1/memory"),
  preferences: () => apiFetch<MemoryView[]>("/api/v1/memory/preferences"),
  remove: (id: string) => apiFetch<null>(`/api/v1/memory/${id}`, { method: "DELETE" }),
  /**
   * Forget memories in a scope; resolves to the number cleared.
   * "preferences" clears only remembered preferences, "memories" clears trip
   * history but keeps preferences, "all" clears both.
   */
  clear: (scope: "all" | "preferences" | "memories" = "all") =>
    apiFetch<number>(`/api/v1/memory?scope=${scope}`, { method: "DELETE" }),
};

// --- Trips endpoints -------------------------------------------------------

/** The full agent output shown on the planner, persisted with a saved trip. */
export interface TripRecommendations {
  flights?: SearchEnvelope<FlightOption>;
  flight_pick?: { reason?: string | null } | null;
  hotels?: SearchEnvelope<HotelOption>;
  hotel_pick?: { reason?: string | null } | null;
  restaurants?: SearchEnvelope<PlaceOption>;
  attractions?: SearchEnvelope<PlaceOption>;
  transport?: { summary?: string; modes?: string[]; tips?: string[] } | null;
  weather?: WeatherReport | null;
}

export interface TripView {
  id: string;
  destination: string;
  origin: string | null;
  departure_date: string | null;
  return_date: string | null;
  total_budget: number | null;
  estimated_cost: number | null;
  currency: string;
  planning_status: string;
  summary: string | null;
  itinerary: string[];
  /** Full weather-aware detailed day plans (same shape as the planner output). */
  detailed_itinerary: DayPlan[];
  budget_breakdown: Record<string, number>;
  /** Flights/hotels/food/attractions/transport shown on the planner. */
  recommendations?: TripRecommendations;
  /** Conversational edit thread for this itinerary. */
  revisions?: TripRevisionTurn[];
  created_at: string;
}

export interface TripRevisionTurn {
  role: "user" | "assistant";
  text: string;
}

export interface TripReviseResult {
  reply: string;
  trip: TripView;
  removed: string[];
}

export interface TripCreatePayload {
  destination: string;
  origin?: string | null;
  departure_date?: string | null;
  return_date?: string | null;
  total_budget?: number | null;
  estimated_cost?: number | null;
  currency?: string;
  planning_status?: string;
  summary?: string | null;
  itinerary?: string[];
  detailed_itinerary?: DayPlan[];
  budget_breakdown?: Record<string, number>;
  recommendations?: TripRecommendations;
}

export const tripsApi = {
  list: () => apiFetch<TripView[]>("/api/v1/trips"),
  get: (id: string) => apiFetch<TripView>(`/api/v1/trips/${id}`),
  create: (payload: TripCreatePayload) =>
    apiFetch<TripView>("/api/v1/trips", { method: "POST", body: payload }),
  remove: (id: string) => apiFetch<null>(`/api/v1/trips/${id}`, { method: "DELETE" }),
  /** Edit a saved itinerary conversationally ("drop the Eiffel Tower"). */
  revise: (id: string, message: string) =>
    apiFetch<TripReviseResult>(`/api/v1/trips/${id}/revise`, {
      method: "POST",
      body: { message },
    }),
};

// --- Saved places endpoints ------------------------------------------------

export interface SavedPlaceView {
  id: string;
  slug: string;
  city: string;
  country: string | null;
  tagline: string | null;
  image_url: string | null;
  created_at: string;
}

export interface SavedPlaceCreatePayload {
  city: string;
  country?: string | null;
  tagline?: string | null;
  image_url?: string | null;
}

export const savedPlacesApi = {
  list: () => apiFetch<SavedPlaceView[]>("/api/v1/saved-places"),
  save: (payload: SavedPlaceCreatePayload) =>
    apiFetch<SavedPlaceView>("/api/v1/saved-places", { method: "POST", body: payload }),
  remove: (slug: string) =>
    apiFetch<null>(`/api/v1/saved-places/${encodeURIComponent(slug)}`, { method: "DELETE" }),
};

// --- Destinations (Explore catalogue) --------------------------------------

export interface DestinationView {
  slug: string;
  city: string;
  country: string;
  country_code: string;
  region: string;
  subregion: string | null;
  category: string;
  tagline: string;
  latitude: number | null;
  longitude: number | null;
  flag_url: string | null;
  image_url: string | null;
}

export interface DestinationQuery {
  q?: string;
  region?: string;
  category?: string;
  limit?: number;
}

export const destinationsApi = {
  /** The explorable catalogue: capital city of every country (fetched + cached). */
  list: (params: DestinationQuery = {}) => {
    const qs = new URLSearchParams();
    if (params.q) qs.set("q", params.q);
    if (params.region) qs.set("region", params.region);
    if (params.category) qs.set("category", params.category);
    if (params.limit != null) qs.set("limit", String(params.limit));
    const suffix = qs.toString() ? `?${qs}` : "";
    return apiFetch<DestinationView[]>(`/api/v1/destinations${suffix}`);
  },
};

// --- Profile / preferences endpoints --------------------------------------

export interface Preferences {
  preferred_budget_range: string | null;
  preferred_accommodation: string | null;
  travel_style: string | null;
  favorite_destinations: string[];
  preferred_airlines: string[];
}

export const profileApi = {
  preferences: () => apiFetch<Preferences>("/api/v1/profile/preferences"),
  update: (payload: Partial<Preferences>) =>
    apiFetch<Preferences>("/api/v1/profile/preferences", { method: "PUT", body: payload }),
};

/**
 * Stream a planning run via SSE. Calls `onEvent` for each live execution event
 * and resolves with the final result. Attempts one token refresh on a 401.
 */
export async function streamPlan(
  payload: PlanRequestPayload,
  onEvent: (event: ExecutionEvent) => void,
  retry = true,
): Promise<PlanRun> {
  const token = useAuthStore.getState().accessToken;
  const res = await fetch(`${env.apiUrl}/api/v1/planner/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(payload),
  });

  if (res.status === 401 && retry) {
    const refreshed = await refreshAccessToken();
    if (refreshed) return streamPlan(payload, onEvent, false);
  }
  if (!res.ok || !res.body) {
    throw new ApiError(`Stream failed (${res.status})`, res.status);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let final: PlanRun | null = null;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() ?? "";
    for (const frame of frames) {
      const dataLine = frame.split("\n").find((l) => l.startsWith("data:"));
      if (!dataLine) continue;
      const chunk = JSON.parse(dataLine.slice(5).trim());
      if (chunk.type === "event") {
        onEvent(chunk.event as ExecutionEvent);
      } else if (chunk.type === "final") {
        final = chunk as PlanRun;
      } else if (chunk.type === "error") {
        throw new ApiError(chunk.message ?? "Planning failed.", 500);
      }
    }
  }

  if (!final) throw new ApiError("Stream ended without a result.", 500);
  return final;
}
