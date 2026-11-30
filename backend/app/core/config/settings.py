"""Centralized application configuration.

Purpose:
    Provide a single, validated source of truth for all runtime configuration,
    loaded from environment variables. Keeping configuration in one typed object
    (rather than scattered ``os.getenv`` calls) makes the app secure, testable,
    and easy to reason about.

Design:
    - One ``Settings`` class, environment-driven via the ``ENVIRONMENT`` variable
      (development | testing | production).
    - Behaviour that should differ per environment is exposed through computed
      properties (e.g. whether API docs are served) rather than separate classes,
      which keeps a single schema and avoids configuration drift.
    - Secrets are never hardcoded; they come from the environment and are
      documented as placeholders in ``.env.example``.
"""

from enum import Enum
from functools import lru_cache

from pydantic import Field, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Supported runtime environments."""

    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Strongly-typed application settings sourced from the environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application metadata -------------------------------------------------
    app_name: str = Field(default="AI Travel Planner API")
    app_version: str = Field(default="0.1.0")
    app_description: str = Field(
        default=(
            "Backend API for the AI Travel Planner — a multi-agent platform that "
            "generates personalized, explainable travel itineraries."
        )
    )
    environment: Environment = Field(default=Environment.DEVELOPMENT)
    debug: bool = Field(default=True)

    # --- API -----------------------------------------------------------------
    api_v1_prefix: str = Field(default="/api/v1")

    # --- Networking / security -----------------------------------------------
    # Comma-separated env values are parsed into lists by the validators below.
    backend_cors_origins: str = Field(default="http://localhost:3000")
    allowed_hosts: str = Field(default="*")

    # --- Authentication / JWT ------------------------------------------------
    # SECURITY: jwt_secret MUST be overridden via the environment in any non-dev
    # deployment. The default is intentionally obvious and only for local dev.
    jwt_secret: str = Field(default="dev-insecure-change-me")
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=15)
    refresh_token_expire_days: int = Field(default=7)

    # --- LLM / Gemini --------------------------------------------------------
    # Secret comes from the environment (never hardcoded). When unset, the app
    # falls back to a deterministic Echo provider so it still runs/tests.
    gemini_api_key: str | None = Field(default=None)
    gemini_model: str = Field(default="gemini-2.5-pro")
    # A faster/cheaper model for easy, non-detail-critical calls (intake parsing,
    # short agent summaries). The detail-critical itinerary stays on the main
    # model. Trims end-to-end latency without dumbing down the actual plan.
    gemini_fast_model: str = Field(default="gemini-2.5-flash")
    llm_timeout_seconds: float = Field(default=45.0)
    llm_max_retries: int = Field(default=2)

    # --- LLM / OpenRouter (used when GEMINI_API_KEY is blank) -----------------
    openrouter_api_key: str | None = Field(default=None)
    openrouter_base_url: str = Field(default="https://openrouter.ai/api/v1")
    # Gemini 2.5 retires 2026-12-01. 3.7 Flash gave the richest itineraries in
    # testing, once the planner stopped asking it for a free-text weather line.
    openrouter_model: str = Field(default="google/gemini-3.7-flash")
    openrouter_fast_model: str = Field(default="google/gemini-3.5-flash-lite")
    # Thinking tokens bill at the output rate; "low" keeps per-trip cost down.
    # Set blank to let the model decide.
    openrouter_reasoning_effort: str | None = Field(default="low")
    # Per-call output ceiling — guards credits against a runaway generation.
    # A 7-day detailed itinerary needs ~7k tokens; the planner details up to 10.
    openrouter_max_output_tokens: int = Field(default=16384)

    @property
    def llm_enabled(self) -> bool:
        """True when a real LLM provider can be used (API key configured)."""
        return bool(self.gemini_api_key or self.openrouter_api_key)

    # --- Embeddings + Vector store (memory) ----------------------------------
    # gemini-embedding-001 supports configurable output dimensionality (768 here).
    embedding_model: str = Field(default="gemini-embedding-001")
    embedding_dimension: int = Field(default=768)
    memory_top_k: int = Field(default=5)
    memory_similarity_threshold: float = Field(default=0.0)

    # Pinecone (optional — falls back to an in-memory vector store when unset).
    pinecone_api_key: str | None = Field(default=None)
    pinecone_index: str = Field(default="travel-planner-memory")
    pinecone_cloud: str = Field(default="aws")
    pinecone_region: str = Field(default="us-east-1")

    @property
    def pinecone_enabled(self) -> bool:
        """True when Pinecone is configured (else the in-memory store is used)."""
        return bool(self.pinecone_api_key)

    # --- Travel providers (Sprint 2.5) ---------------------------------------
    # Every provider is optional. When a key is unset the integration falls back
    # to a deterministic offline provider so the app stays fully functional; the
    # moment a key is added the real provider is used — no code change required.
    #
    # Amadeus Self-Service (flights + hotels) — OAuth2 client credentials.
    amadeus_api_key: str | None = Field(default=None)
    amadeus_api_secret: str | None = Field(default=None)
    # "test" (free sandbox) or "production" — controls the Amadeus base URL.
    amadeus_environment: str = Field(default="test")

    # OpenWeather (weather/forecast) — single API key.
    openweather_api_key: str | None = Field(default=None)

    # Google Places + Maps (restaurants/attractions, geocoding) — billing key.
    google_maps_api_key: str | None = Field(default=None)

    # OpenStreetMap places (Overpass POIs + Nominatim geocoding) — free, no key,
    # no card, no signup. Used as the live places provider when Google is unset.
    # Set OSM_PLACES_ENABLED=false to force the offline fallback instead.
    osm_places_enabled: bool = Field(default=True)
    osm_overpass_url: str = Field(default="https://overpass-api.de/api/interpreter")
    osm_nominatim_url: str = Field(default="https://nominatim.openstreetmap.org")

    # positionstack geocoding (maps layer) — free tier, no card. Used as the live
    # geocoder when set and Google is unset. Free plan is HTTP-only; override the
    # base URL with https:// if you upgrade to a paid plan.
    positionstack_api_key: str | None = Field(default=None)
    positionstack_base_url: str = Field(default="http://api.positionstack.com/v1")

    # Place photos via Wikimedia/Wikipedia thumbnails — free, no key, no card.
    # Enriches recommended places (e.g. "Eiffel Tower") with a real image.
    images_enabled: bool = Field(default=True)
    wikimedia_api_url: str = Field(default="https://en.wikipedia.org/w/api.php")

    # Explorable destinations catalogue (capital cities of every country) sourced
    # from the open mledoze/countries dataset — free, no key, no card, no signup.
    # Fetched at runtime (not hardcoded) so the catalogue stays dynamic. Set
    # DESTINATIONS_ENABLED=false to serve the small curated offline set instead.
    destinations_enabled: bool = Field(default=True)
    countries_dataset_url: str = Field(
        default="https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
    )
    # Country data changes rarely — cache the derived catalogue for a day.
    destinations_cache_ttl_seconds: int = Field(default=86_400)

    @property
    def positionstack_enabled(self) -> bool:
        """True when a positionstack key is configured."""
        return bool(self.positionstack_api_key)

    # Currency / FX. open.er-api.com needs no key; an optional key can point at a
    # keyed plan/base URL if you upgrade later.
    exchange_rate_base_url: str = Field(default="https://open.er-api.com/v6")
    exchange_rate_api_key: str | None = Field(default=None)

    # Booking deep links (metasearch redirect model). Results carry a "Book"/
    # "View" link to a real booking site (Google Flights / Booking.com / Google
    # Maps) pre-filled with the trip details — the external site handles payment.
    # Setting an affiliate id makes outbound Booking.com links carry the partner
    # tag for commission; unset = plain links. No code change to switch.
    booking_affiliate_id: str | None = Field(default=None)

    # Shared provider HTTP behaviour.
    provider_timeout_seconds: float = Field(default=12.0)
    provider_max_retries: int = Field(default=2)
    # Cache TTL (seconds) for provider responses. 0 disables caching.
    provider_cache_ttl_seconds: int = Field(default=900)

    @property
    def amadeus_enabled(self) -> bool:
        """True when Amadeus credentials are configured (flights + hotels)."""
        return bool(self.amadeus_api_key and self.amadeus_api_secret)

    @property
    def openweather_enabled(self) -> bool:
        """True when an OpenWeather key is configured."""
        return bool(self.openweather_api_key)

    @property
    def google_places_enabled(self) -> bool:
        """True when a Google Maps/Places key is configured."""
        return bool(self.google_maps_api_key)

    @property
    def amadeus_base_url(self) -> str:
        """Amadeus base URL for the configured environment."""
        if self.amadeus_environment.lower() == "production":
            return "https://api.amadeus.com"
        return "https://test.api.amadeus.com"

    # --- Observability -------------------------------------------------------
    log_level: str = Field(default="INFO")

    # --- Persistence (declared; wired up in later sprints) -------------------
    database_url: str | None = Field(default=None)
    redis_url: str | None = Field(default=None)

    # --- OpenAPI contact / license placeholders ------------------------------
    contact_name: str = Field(default="AI Travel Planner Team")
    contact_email: str = Field(default="engineering@aitravelplanner.app")
    license_name: str = Field(default="Proprietary")

    # --- Derived helpers -----------------------------------------------------
    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_production(self) -> bool:
        """True when running in the production environment."""
        return self.environment is Environment.PRODUCTION

    @computed_field  # type: ignore[prop-decorator]
    @property
    def docs_enabled(self) -> bool:
        """Interactive API docs are served everywhere except production."""
        return not self.is_production

    @property
    def cors_origins_list(self) -> list[str]:
        """CORS origins parsed into a clean list (blank entries removed)."""
        return [o.strip() for o in self.backend_cors_origins.split(",") if o.strip()]

    @property
    def allowed_hosts_list(self) -> list[str]:
        """Trusted hosts parsed into a list. ``*`` allows any host."""
        return [h.strip() for h in self.allowed_hosts.split(",") if h.strip()] or ["*"]

    @model_validator(mode="after")
    def _guard_production_secrets(self) -> "Settings":
        """Fail fast if a production deployment is left with a weak JWT secret.

        The dev default (and any "change-me"/"dev" placeholder or a too-short
        secret) would let anyone forge tokens. This never fires in dev/test — the
        environment must be PRODUCTION — so it's a safety net, not a nuisance.
        """
        if self.is_production:
            secret = self.jwt_secret.lower()
            if len(self.jwt_secret) < 32 or "change-me" in secret or "dev" in secret:
                raise ValueError(
                    "JWT_SECRET is insecure for production: set a strong, random "
                    'secret (e.g. `python -c "import secrets; '
                    'print(secrets.token_urlsafe(48))"`).'
                )
        return self


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance.

    Caching avoids re-reading the environment on every access and gives the app
    a single object that tests can override via dependency injection.
    """
    return Settings()
