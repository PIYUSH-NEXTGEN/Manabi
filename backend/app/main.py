import logging
import time
import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, TimeoutError as SATimeoutError

from app.config import get_settings
from app.db import get_engine
from app.logging_config import configure_logging, request_id_var
from app.services.alerting import notify

logger = logging.getLogger(__name__)

INTERNAL_ERROR_MESSAGE = "Something went wrong on our side. Try again."
DATABASE_UNAVAILABLE_MESSAGE = "The service is temporarily unavailable. Try again shortly."
CSRF_REJECTED_MESSAGE = "This request came from an untrusted site. Reload the app and try again."

# Methods that can change state. A cross-site browser request using one of
# these must be proven same-origin before it reaches a handler.
UNSAFE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


DEFAULT_SESSION_SECRET = "change-me-long-random-string"


def _is_local_base_url(base_url: str) -> bool:
    host = (urlsplit(base_url).hostname or "").lower()
    return host in {"localhost", "127.0.0.1", "::1"}


def allowed_cors_origins(settings) -> list[str]:
    """Origins allowed to call the API with cookies.

    `FRONTEND_URL` is always allowed and `CORS_ALLOW_ORIGINS` adds more. Its
    default is the Vite dev origin, so loopback origins are dropped in
    production: a development origin must never sit on a credentialled
    allowlist in the deployed service.
    """
    raw = (getattr(settings, "CORS_ALLOW_ORIGINS", "") or "").split(",")
    raw.append(getattr(settings, "FRONTEND_URL", "") or "")
    is_production = getattr(settings, "APP_ENV", "development") == "production"
    origins: list[str] = []
    for origin in raw:
        origin = origin.strip()
        if not origin or origin in origins:
            continue
        if is_production and _is_local_base_url(origin):
            continue
        origins.append(origin)
    return origins


def _normalized_origin(raw: str | None) -> str | None:
    """scheme://host[:port] for an Origin/Referer value, or None if unusable."""
    if not raw:
        return None
    try:
        parts = urlsplit(raw.strip())
    except ValueError:
        return None
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        return None
    return f"{parts.scheme}://{parts.netloc}".lower()


def allowed_request_origins(settings) -> set[str]:
    """Origins allowed to make unsafe, cookie-authenticated requests.

    This is the credentialled CORS allowlist plus `BASE_URL`: a single-service
    deploy serves the app from BASE_URL, while a split deploy serves it from
    `FRONTEND_URL` (already in the CORS list).
    """
    origins = {
        origin.rstrip("/").lower() for origin in allowed_cors_origins(settings)
    }
    base_url = (getattr(settings, "BASE_URL", "") or "").strip().rstrip("/")
    if base_url:
        origins.add(base_url.lower())
    return origins


def cross_site_rejection(
    request: Request, settings, request_id: str
) -> JSONResponse | None:
    """Reject unsafe API requests whose browser-proven origin is not ours.

    The session cookie is sent cross-site in production (`SameSite=None`, which
    a Pages frontend needs), so cookie authentication alone does not stop a
    malicious page from submitting an approve/reject form. Browsers attach
    `Origin` to every cross-site unsafe request and cannot be made to omit it,
    so an origin that is present and not on the allowlist is a CSRF attempt.

    A missing Origin/Referer is a non-browser client (or a direct API call)
    with no ambient browser credentials to abuse, so it is allowed. JSON-only
    request bodies are a second barrier: an HTML form cannot send
    `application/json`.
    """
    if request.method not in UNSAFE_METHODS:
        return None
    if not request.url.path.startswith("/api/"):
        return None

    origin_header = request.headers.get("origin")
    referer_header = request.headers.get("referer")
    if origin_header is None and referer_header is None:
        return None

    source = origin_header if origin_header is not None else referer_header
    origin = _normalized_origin(source)
    # Same-origin requests are always legitimate (for example the API's own
    # /docs page in development); a foreign browser origin is not.
    same_origin = _normalized_origin(str(request.base_url))
    if origin is not None and (
        origin in allowed_request_origins(settings) or origin == same_origin
    ):
        return None

    logger.warning(
        "Cross-site request rejected method=%s path=%s",
        request.method,
        request.url.path,
        extra={
            "event": "csrf_rejected",
            "method": request.method,
            "path": request.url.path,
        },
    )
    return JSONResponse(
        status_code=403,
        content={"detail": {"code": "csrf_rejected", "message": CSRF_REJECTED_MESSAGE}},
        headers={"X-Request-ID": request_id},
    )


def guard_deploy_secrets(settings) -> None:
    """Fail fast on unsafe deploy settings (local dev keeps its defaults)."""
    app_env = getattr(settings, "APP_ENV", "development")
    base_url = (settings.BASE_URL or "").strip().rstrip("/")
    is_local = _is_local_base_url(base_url)

    if app_env == "production":
        parsed = urlsplit(base_url)
        if parsed.scheme != "https" or not parsed.netloc or is_local:
            raise RuntimeError(
                "APP_ENV=production requires BASE_URL to be a public https:// origin. "
                "Set BASE_URL to the deployed domain before starting the service."
            )
        database_url = str(getattr(settings, "DATABASE_URL", "")).strip().lower()
        if database_url.startswith("sqlite"):
            raise RuntimeError(
                "APP_ENV=production requires a durable non-SQLite DATABASE_URL. "
                "Set the managed Postgres connection string before starting the service."
            )
        frontend_url = (getattr(settings, "FRONTEND_URL", "") or "").strip().rstrip("/")
        if frontend_url:
            parsed_frontend = urlsplit(frontend_url)
            if parsed_frontend.scheme != "https" or not parsed_frontend.netloc:
                raise RuntimeError(
                    "APP_ENV=production requires FRONTEND_URL to be a public https:// "
                    "origin when it is set. Leave it empty for a single-service deploy."
                )

    if app_env == "production":
        # A GitHub login can be renamed by whoever owns it, so a username-only
        # admin gate can be taken over by renaming an account to the configured
        # login. Production therefore consults only the immutable numeric ids
        # (see visibility.is_admin). A missing id list disables admin access
        # instead of refusing to start: an admin-only setting must not take the
        # public API down, and failing closed keeps the gate unusable, not open.
        admin_usernames = (getattr(settings, "ADMIN_GITHUB_USERNAMES", "") or "").strip()
        admin_ids = (getattr(settings, "ADMIN_GITHUB_IDS", "") or "").strip()
        if admin_usernames and not admin_ids:
            logger.critical(
                "ADMIN_GITHUB_USERNAMES is set without ADMIN_GITHUB_IDS; admin "
                "pages stay locked until numeric GitHub ids are configured",
                extra={"event": "admin_gate_disabled"},
            )

    if is_local:
        return

    secret = (settings.SESSION_SECRET or "").strip()
    # An empty or short key still signs cookies, and a predictable key lets
    # anyone mint a session cookie for any account. Enforce real entropy on
    # deploy; the local placeholder stays convenient for development.
    if len(secret) < 32 or secret == DEFAULT_SESSION_SECRET:
        raise RuntimeError(
            "SESSION_SECRET must be at least 32 characters of random data and not the "
            "placeholder value. Generate one with "
            "python -c \"import secrets; print(secrets.token_urlsafe(32))\" before deploying."
        )


def guard_test_database(settings) -> None:
    """Tests must never migrate a real database.

    ``pytest`` sets APP_ENV=test in ``tests/conftest.py``. If a developer's
    shell or ``.env`` still supplies a Postgres URL, startup would otherwise
    run Alembic against that database. Fail loudly instead.
    """
    if getattr(settings, "APP_ENV", "") != "test":
        return
    database_url = str(getattr(settings, "DATABASE_URL", "")).strip().lower()
    if not database_url.startswith("sqlite"):
        raise RuntimeError(
            "APP_ENV=test requires a SQLite DATABASE_URL. Refusing to touch a "
            "non-SQLite database from the test suite."
        )


def _database_kind() -> str:
    """Deployment-safe database label: never include credentials or the URL."""
    url = str(get_settings().DATABASE_URL).strip().lower()
    if url.startswith("sqlite"):
        return "sqlite"
    if url.startswith(("postgres://", "postgresql://", "postgresql+")):
        return "postgres"
    return "other"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    from app import models  # noqa: F401  (ensures tables are registered)
    from app.db import Base, normalized_database_url

    try:
        settings = get_settings()
        guard_test_database(settings)
        database_url = normalized_database_url(settings.DATABASE_URL)
        if database_url.startswith("sqlite"):
            # Local dev / tests keep the create-all convenience. Production
            # (Postgres) must never silently diverge from migrations (§6.1).
            Base.metadata.create_all(get_engine())
        else:
            from app.migrations import upgrade_to_head

            upgrade_to_head()
    except Exception:
        logger.exception(
            "Service startup failed",
            extra={"event": "service_startup_failed", "database": _database_kind()},
        )
        raise

    logger.info(
        "Service started env=%s database=%s",
        get_settings().APP_ENV,
        _database_kind(),
        extra={"event": "service_startup", "database": _database_kind()},
    )
    try:
        yield
    finally:
        try:
            # Release pooled HTTP connections and DB sockets after uvicorn stops
            # accepting requests, so a redeploy never abandons them.
            from app.services import github

            await github.close_client()
            get_engine().dispose()
        finally:
            logger.info("Service stopped", extra={"event": "service_shutdown"})


def _request_id(request: Request) -> str:
    """Trust a bounded caller-supplied id, otherwise mint one for correlation."""
    raw = request.headers.get("X-Request-ID") if hasattr(request, "headers") else None
    if isinstance(raw, str):
        candidate = raw.strip()
        if (
            candidate
            and len(candidate) <= 64
            and all(char.isalnum() or char in "-_." for char in candidate)
        ):
            return candidate
    return uuid.uuid4().hex


def _request_id_from_state(request: Request) -> str:
    """Prefer the id the middleware already attached, so logs and responses match."""
    state = getattr(request, "state", None)
    existing = getattr(state, "request_id", None)
    if isinstance(existing, str) and existing:
        return existing
    return _request_id(request)


def _safe_path(request: Request) -> str:
    url = getattr(request, "url", None)
    path = getattr(url, "path", None)
    return path if isinstance(path, str) and path else "?"


def _route_template(request: Request) -> str:
    """Route template, never the raw URL: ids and query strings stay out of logs."""
    scope = getattr(request, "scope", None) or {}
    route = scope.get("route") if isinstance(scope, dict) else None
    template = getattr(route, "path", None)
    if isinstance(template, str) and template.startswith("/api"):
        return template
    return "<unmatched>"


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """One safe JSON 500 for unexpected API failures; details stay in logs."""
    request_id = _request_id_from_state(request)
    logger.error(
        "Unhandled error method=%s path=%s",
        getattr(request, "method", "?"),
        _safe_path(request),
        extra={
            "event": "unhandled_exception",
            "method": getattr(request, "method", "?"),
            "path": _safe_path(request),
            "error_type": type(exc).__name__,
        },
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    notify(
        "unhandled_exception",
        f"{type(exc).__name__} on {getattr(request, 'method', '?')} {_safe_path(request)}",
        request_id,
    )
    return JSONResponse(
        status_code=500,
        content={
            "detail": {"code": "internal_error", "message": INTERNAL_ERROR_MESSAGE}
        },
        headers={"X-Request-ID": request_id},
    )


async def database_unavailable_handler(
    request: Request, exc: OperationalError | SATimeoutError
) -> JSONResponse:
    """A dependency outage is not an application bug: report 503, not 500."""
    request_id = _request_id_from_state(request)
    logger.error(
        "Database unavailable method=%s path=%s",
        getattr(request, "method", "?"),
        _safe_path(request),
        extra={
            "event": "database_unavailable",
            "method": getattr(request, "method", "?"),
            "path": _safe_path(request),
            "database": _database_kind(),
            "error_type": type(exc).__name__,
        },
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    notify(
        "database_unavailable",
        f"{type(exc).__name__} on {getattr(request, 'method', '?')} {_safe_path(request)}",
        request_id,
    )
    return JSONResponse(
        status_code=503,
        content={
            "detail": {
                "code": "database_unavailable",
                "message": DATABASE_UNAVAILABLE_MESSAGE,
            }
        },
        headers={"X-Request-ID": request_id},
    )


def _apply_security_headers(
    response, path: str, request_id: str, settings
) -> None:
    response.headers.setdefault("X-Request-ID", request_id)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    # This app never needs to be framed by another origin; deny it to
    # stop clickjacking of the session-backed buttons.
    response.headers.setdefault("X-Frame-Options", "DENY")
    # API responses are JSON, not documents: nothing should be loadable from
    # them if a browser ever renders one directly.
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
    )
    response.headers.setdefault(
        "Permissions-Policy",
        "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()",
    )
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    response.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
    if settings.BASE_URL.startswith("https://"):
        # Render terminates TLS at its edge; HSTS still belongs on the
        # response so browsers refuse a later plain-HTTP downgrade. Do not add
        # includeSubDomains: the API may live on a shared parent domain such
        # as onrender.com, where that would poison unrelated siblings.
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
    if path.startswith("/api/"):
        # Authenticated JSON (me, dashboard, admin) must not sit in browser
        # or intermediary caches where a shared machine could replay it.
        response.headers.setdefault("Cache-Control", "no-store")


def _log_access(request: Request, status: int, duration_ms: float) -> None:
    """One access line per API request, plus a slow-request warning.

    Health probes are logged only when they fail or are slow; Render polls them
    continuously and their success lines would bury real incidents.
    """
    try:
        path = _safe_path(request)
        if not path.startswith("/api/"):
            return
        route = _route_template(request)
        slow_ms = max(1, int(getattr(get_settings(), "SLOW_REQUEST_MS", 2000)))
        extra = {
            "event": "request_completed",
            "method": getattr(request, "method", "?"),
            "path": route,
            "status": int(status),
            "duration_ms": round(float(duration_ms), 1),
        }
        if path.startswith("/api/health") and status < 500 and duration_ms < slow_ms:
            return
        if status >= 500:
            logger.error(
                "Request failed status=%s path=%s", status, route, extra={**extra, "event": "request_failed"}
            )
        else:
            logger.info("Request completed status=%s path=%s", status, route, extra=extra)
        if duration_ms >= slow_ms:
            logger.warning(
                "Slow request duration_ms=%s path=%s",
                extra["duration_ms"],
                route,
                extra={**extra, "event": "slow_request"},
            )
    except Exception:  # noqa: BLE001 - diagnostics must never break a request
        return


def create_app() -> FastAPI:
    try:
        settings = get_settings()
    except Exception:
        # Settings validation runs before the normal handler exists. Keep the
        # failure visible in platform logs even if the formatter is not ready.
        logging.basicConfig(level=logging.ERROR)
        logging.getLogger(__name__).exception(
            "Configuration failed to load", extra={"event": "config_load_failed"}
        )
        raise
    configure_logging(settings)
    try:
        guard_deploy_secrets(settings)
    except RuntimeError:
        logger.critical(
            "Deployment configuration rejected",
            extra={"event": "config_invalid", "environment": settings.APP_ENV},
        )
        raise
    app = FastAPI(title="MANABI API", lifespan=lifespan)
    # Specific dependency/timeout handlers win over the generic Exception one.
    app.add_exception_handler(OperationalError, database_unavailable_handler)
    app.add_exception_handler(SATimeoutError, database_unavailable_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_cors_origins(settings),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health/live")
    def liveness() -> dict[str, str]:
        """Process liveness only: never restart-loop on a database outage."""
        return {"status": "ok"}

    @app.get("/api/health")
    @app.get("/api/health/ready")
    def readiness() -> dict[str, str]:
        """Readiness: the service cannot serve its main API without the DB."""
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok"}

    @app.middleware("http")
    async def request_observability(request: Request, call_next):
        request_id = _request_id(request)
        request.state.request_id = request_id
        context_token = request_id_var.set(request_id)
        started = time.perf_counter()
        try:
            rejected = cross_site_rejection(request, settings, request_id)
            if rejected is not None:
                _apply_security_headers(rejected, request.url.path, request_id, settings)
                _log_access(request, rejected.status_code, (time.perf_counter() - started) * 1000)
                return rejected
            response = await call_next(request)
            duration_ms = (time.perf_counter() - started) * 1000
            _apply_security_headers(response, request.url.path, request_id, settings)
            _log_access(request, response.status_code, duration_ms)
            return response
        except Exception:
            duration_ms = (time.perf_counter() - started) * 1000
            _log_access(request, 500, duration_ms)
            raise
        finally:
            request_id_var.reset(context_token)

    from app.routers import (
        admin,
        analytics_admin,
        auth,
        chat,
        client_errors,
        problems,
        profiles,
        projects,
        recommendations,
        stats,
        visitors,
        views,
    )

    auth.setup_oauth(app)
    app.include_router(problems.router)
    app.include_router(stats.router)
    app.include_router(visitors.router)
    app.include_router(views.router)
    app.include_router(projects.router)
    app.include_router(admin.router)
    app.include_router(analytics_admin.router)
    app.include_router(admin.problems_router)
    app.include_router(auth.router)
    app.include_router(chat.router)
    app.include_router(recommendations.router)
    app.include_router(profiles.router)
    app.include_router(client_errors.router)

    return app


app = create_app()
