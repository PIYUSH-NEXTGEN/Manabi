from functools import lru_cache
from typing import Literal
from urllib.parse import urlsplit

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _clean_origin(value: str, field: str) -> str:
    """Normalize an origin setting and reject anything that is not one."""
    value = (value or "").strip().rstrip("/")
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"{field} must be an absolute http(s) URL")
    if parsed.path:
        raise ValueError(f"{field} must be an origin without a path")
    if parsed.query or parsed.fragment:
        raise ValueError(f"{field} must not include a query string or fragment")
    return value


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Production requires an explicit environment so the deploy guard can reject
    # localhost origins and SQLite before the service accepts traffic.
    APP_ENV: Literal["development", "test", "production"] = "development"
    DATABASE_URL: str = "sqlite:///./app.db"
    SESSION_SECRET: str = "change-me-long-random-string"
    # Absolute session lifetime. Starlette enforces this while un-signing the
    # cookie, so an expired cookie cannot be replayed even if a browser keeps
    # it around. 14 days matches the previous implicit default.
    SESSION_MAX_AGE_SECONDS: int = 14 * 24 * 60 * 60
    BASE_URL: str = "http://localhost:5173"
    # Public origin of the browser app when it is deployed separately (for
    # example Cloudflare Pages + Render). OAuth callbacks still use BASE_URL,
    # so this only decides where users land after logging in and which origin
    # CORS accepts. Empty keeps the single-service default (redirect to "/").
    FRONTEND_URL: str = ""
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    LLM_PROVIDER: str = "mock"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = ""
    # Optional ordered Gemini key pools (comma-separated). Keys are tried in
    # order: the first healthy key serves traffic until its daily quota is
    # exhausted, then the next key takes over. A key that was exhausted becomes
    # eligible again once its quota resets, restoring the original order.
    GEMINI_API_KEYS_EVAL: str = ""
    GEMINI_API_KEYS_CHAT: str = ""
    # Optional dedicated Gemini project for the catalog chat, so chat traffic
    # shares no quota with submission evaluation. Empty falls back to the
    # shared GEMINI_API_KEY (both features on one project's quota).
    GEMINI_API_KEY_CHAT: str = ""
    GEMINI_MODEL_CHAT: str = ""
    ANTHROPIC_API_KEY: str = ""
    LLM_MODEL_FAST: str = ""
    # Chat is login-only. The daily cap is the budget guard (each message is
    # a paid LLM call), keyed per account. No hourly burst cap by choice:
    # a heavy user may spend the whole allowance in one session.
    CHAT_RATE_LIMIT_PER_DAY: int = 20

    # Submit attempts on the "Submit project" button. Every attempt costs
    # 2-3 GitHub API calls even when rejected, so failures and successes
    # share one hourly bucket per account; stacked with the 5/day and
    # 10-active-project quotas.
    SUBMIT_RATE_LIMIT_PER_HOUR: int = 10

    # Login (both the redirect and the OAuth callback) hits GitHub's OAuth
    # infrastructure and creates session traffic; real users log in a few
    # times a day, so this only bites scripted hammering. Keyed per IP.
    AUTH_LOGIN_RATE_LIMIT_PER_HOUR: int = 20

    # Star/unstar toggles on projects and problems; each click is a DB write.
    # Manual users never approach this; it stops accidental loops and scripts.
    STAR_RATE_LIMIT_PER_HOUR: int = 60

    # Sanity cap for admins, who bypass the per-user limits on problem
    # creation and progress refresh. Real admin work stays far below it;
    # a runaway or hijacked admin session gets stopped at 100/h instead of
    # silently draining the shared GitHub API quota.
    ADMIN_RATE_LIMIT_PER_HOUR: int = 100

    # Forcing a progress refresh (refresh=true) makes the server call GitHub's
    # API and can write back to the DB. Project owners are exempt; everyone
    # else (including anonymous visitors) shares this modest quota because
    # GitHub API quota is the finite resource being protected.
    PROGRESS_REFRESH_RATE_LIMIT_PER_HOUR: int = 10

    # --- Content curation ---
    # Problem creation is an authenticated publishing action with LLM/AI cost
    # imports only for ingest; the catalog is admin-curated, so user limits
    # track the moderation posture (admins exempt below).
    PROBLEM_CREATE_PER_HOUR: int = 5
    # Reports against published projects, per user per hour. Independent of the
    # chat limit so tuning one cannot silently retune the other.
    # Project reports (flags for admins to review). The duplicate guard
    # already blocks repeat reports on the same project by the same user, so
    # this caps spray across many projects: a genuine reporter stays far
    # under it, a spammer gets little throughput.
    REPORT_RATE_LIMIT_PER_HOUR: int = 5

    # --- Admin ---
    # Immutable numeric GitHub ids. This is the authoritative admin gate: a
    # login can be renamed, an id cannot.
    ADMIN_GITHUB_IDS: str = ""
    # Legacy fallback for local development and existing test fixtures. It is
    # ignored whenever ADMIN_GITHUB_IDS is set, and never consulted in
    # production, where a missing id allowlist locks admin pages instead.
    ADMIN_GITHUB_USERNAMES: str = ""
    # The private analytics screen polls at 10-second intervals while open.
    ADMIN_ANALYTICS_RATE_LIMIT_PER_HOUR: int = 600

    # --- CORS ---
    # Comma-separated list of origins allowed to call the API with cookies.
    # Local dev defaults to the Vite dev server. In production on Render, set
    # this to your Cloudflare Pages frontend URL, e.g.
    # https://manabi.pages.dev or https://your-custom-domain.com
    CORS_ALLOW_ORIGINS: str = "http://localhost:5173"

    # --- Observability ---
    # INFO keeps routine traffic quiet while recording lifecycle events and
    # dependency failures. Set DEBUG only for a targeted investigation: DEBUG
    # can be high-volume and should not stay on in production.
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    # Empty chooses JSON in production and text elsewhere. JSON is one object
    # per line, which is what hosted log viewers index reliably.
    LOG_FORMAT: Literal["", "json", "text"] = ""
    # Requests at or above this duration get an extra WARNING line. 2s is a
    # conservative starting point for this app's synchronous GitHub/LLM calls;
    # tune it against observed latency rather than a guessed SLO.
    SLOW_REQUEST_MS: int = 2000
    # Public client-error reports are bounded, truncated, and rate limited per
    # IP so the reporting channel cannot be used to flood logs.
    CLIENT_ERROR_RATE_LIMIT_PER_HOUR: int = 60
    # Optional Slack-compatible webhook for unhandled 5xx and database
    # outages. Empty disables alerts; delivery is fire-and-forget and
    # throttled per event so an outage cannot flood the channel.
    ALERT_WEBHOOK_URL: str = ""
    ALERT_MIN_INTERVAL_SECONDS: int = 60
    # Anonymous presence heartbeat: a browser pings once a minute, and a
    # visitor counts as online while last_seen is inside this window.
    PRESENCE_ONLINE_WINDOW_SECONDS: int = 300
    # The admin dashboard's "Active now" card uses a wider window so a reader
    # sees meaningful traffic instead of the handful of tabs currently open.
    PRESENCE_ACTIVE_WINDOW_SECONDS: int = 1800
    # Shared secret the Cloudflare Pages proxy sends as `x-manabi-proxy`.
    # When set, the backend trusts the forwarded client address (and country);
    # empty keeps the proxy-validated peer address.
    PROXY_SHARED_SECRET: str = ""
    # Per-visitor cap: two updates a minute leaves room for focus refetches.
    PRESENCE_RATE_LIMIT_PER_HOUR: int = 120
    # Per-IP cap is deliberately generous: a campus or office NAT can hold many
    # legitimate visitors, while a scripted flood still stops early.
    PRESENCE_IP_RATE_LIMIT_PER_HOUR: int = 3000
    # Salt for the device key (see routers/visitors.py). Empty falls back to
    # SESSION_SECRET, but setting a dedicated value avoids every visitor
    # changing identity whenever the session secret is rotated.
    PRESENCE_HASH_SALT: str = ""
    # Aggregate page views are recorded per (day, path) with no identifiers;
    # this per-IP cap keeps a single client from inflating the counts.
    VIEWS_IP_RATE_LIMIT_PER_HOUR: int = 6000
    # Optional deploy stamp for log correlation; Render also exposes the
    # commit through RENDER_GIT_COMMIT, which is used when this is empty.
    APP_VERSION: str = ""

    # --- Project submission verification ---
    RELEVANCE_VERIFY_MIN: float = 0.70
    RELEVANCE_REJECT_BELOW: float = 0.35
    CONTRIBUTOR_MIN_COMMITS: int = 3
    MAX_ACTIVE_PROJECTS_PER_USER: int = 10
    MAX_SUBMISSIONS_PER_DAY: int = 5
    PREEXISTING_REPO_DAYS: int = 180
    ALLOW_FORK_SUBMISSIONS: bool = False
    AUTO_REVERIFY_MIN_INTERVAL_HOURS: int = 24
    REPORTS_BEFORE_REVIEW: int = 3

    @field_validator("BASE_URL")
    @classmethod
    def _validate_base_url(cls, value: str) -> str:
        """Keep OAuth redirects and cookie flags on one absolute origin."""
        return _clean_origin(value, "BASE_URL")

    @field_validator("FRONTEND_URL")
    @classmethod
    def _validate_frontend_url(cls, value: str) -> str:
        """Optional separate browser origin, empty keeps same-origin mode."""
        value = (value or "").strip()
        return _clean_origin(value, "FRONTEND_URL") if value else ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
