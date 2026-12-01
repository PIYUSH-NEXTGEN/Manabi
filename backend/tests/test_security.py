from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from pydantic import ValidationError

from app.config import Settings, get_settings
from app.main import (
    DEFAULT_SESSION_SECRET,
    allowed_cors_origins,
    app,
    create_app,
    guard_deploy_secrets,
)


def settings(
    base_url: str,
    secret: str,
    app_env: str = "development",
    database_url: str = "postgresql://user:pass@db.example/manabi",
) -> SimpleNamespace:
    return SimpleNamespace(
        APP_ENV=app_env,
        BASE_URL=base_url,
        SESSION_SECRET=secret,
        DATABASE_URL=database_url,
    )


@pytest.mark.parametrize(
    "secret",
    [DEFAULT_SESSION_SECRET, "", "   ", "short-but-not-the-placeholder"],
)
def test_deploy_guard_rejects_weak_session_secrets(secret):
    with pytest.raises(RuntimeError, match="SESSION_SECRET"):
        guard_deploy_secrets(settings("https://manabi.example.com", secret))


def test_deploy_guard_accepts_a_long_random_secret():
    guard_deploy_secrets(settings("https://manabi.example.com", "a" * 43))


def test_deploy_guard_keeps_local_defaults_convenient():
    guard_deploy_secrets(settings("http://localhost:5173", DEFAULT_SESSION_SECRET))
    guard_deploy_secrets(settings("http://127.0.0.1:8000", ""))


def test_production_rejects_http_and_localhost_origins():
    for base_url in (
        "http://manabi.example.com",
        "https://localhost:8443",
        "https://127.0.0.1:8443",
    ):
        with pytest.raises(RuntimeError, match="BASE_URL"):
            guard_deploy_secrets(
                settings(base_url, "a" * 43, app_env="production")
            )


def test_production_rejects_sqlite_database():
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        guard_deploy_secrets(
            settings(
                "https://manabi.example.com",
                "a" * 43,
                app_env="production",
                database_url="sqlite:///./app.db",
            )
        )


def test_production_accepts_public_https_and_postgres():
    guard_deploy_secrets(
        settings(
            "https://manabi.example.com",
            "a" * 43,
            app_env="production",
            database_url="postgres://user:pass@db.example/manabi",
        )
    )


@pytest.mark.parametrize(
    "base_url",
    [
        "manabi.example.com",
        "ftp://manabi.example.com",
        "https://manabi.example.com/path",
        "https://manabi.example.com/?query=1",
    ],
)
def test_base_url_must_be_a_plain_http_origin(base_url):
    with pytest.raises(ValidationError, match="BASE_URL"):
        Settings(BASE_URL=base_url, _env_file=None)


def test_development_keeps_the_vite_cors_origin():
    assert allowed_cors_origins(
        SimpleNamespace(
            APP_ENV="development",
            CORS_ALLOW_ORIGINS="http://localhost:5173",
            FRONTEND_URL="",
        )
    ) == ["http://localhost:5173"]


def test_production_drops_loopback_cors_origins():
    origins = allowed_cors_origins(
        SimpleNamespace(
            APP_ENV="production",
            CORS_ALLOW_ORIGINS="http://localhost:5173,https://manabi.example.com",
            FRONTEND_URL="https://manabi.example.com/",
        )
    )
    assert "http://localhost:5173" not in origins
    # FRONTEND_URL is de-duplicated against the explicit list.
    assert origins.count("https://manabi.example.com") == 1


def test_production_keeps_a_configured_public_origin():
    assert allowed_cors_origins(
        SimpleNamespace(
            APP_ENV="production",
            CORS_ALLOW_ORIGINS="http://127.0.0.1:8000",
            FRONTEND_URL="https://manabi.pages.dev",
        )
    ) == ["https://manabi.pages.dev"]


def test_security_headers_and_api_no_store():
    with TestClient(app) as client:
        res = client.get("/api/this-route-does-not-exist")
    assert res.status_code == 404
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert res.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert res.headers["X-Frame-Options"] == "DENY"
    assert res.headers["Content-Security-Policy"] == (
        "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    )
    assert res.headers["Permissions-Policy"].startswith("camera=()")
    assert res.headers["Cross-Origin-Opener-Policy"] == "same-origin"
    assert res.headers["X-Permitted-Cross-Domain-Policies"] == "none"
    assert res.headers["Cache-Control"] == "no-store"
    assert "Strict-Transport-Security" not in res.headers


def test_production_starts_but_locks_out_a_username_only_admin_gate(caplog):
    """An admin-only misconfiguration must not take the public API down."""
    deploy = settings("https://manabi.example.com", "a" * 43, app_env="production")
    deploy.ADMIN_GITHUB_USERNAMES = "octocat"
    deploy.ADMIN_GITHUB_IDS = ""

    with caplog.at_level("CRITICAL"):
        guard_deploy_secrets(deploy)

    assert any(record.event == "admin_gate_disabled" for record in caplog.records)


def test_production_ignores_the_username_allowlist(monkeypatch):
    """Fail closed: no ids configured means no admins, not a renamed login."""
    from app.services import visibility

    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("ADMIN_GITHUB_USERNAMES", "octocat")
    monkeypatch.setenv("ADMIN_GITHUB_IDS", "")
    get_settings.cache_clear()
    try:
        assert not visibility.is_admin(
            SimpleNamespace(github_id=7, username="octocat")
        )
    finally:
        get_settings.cache_clear()


def test_admin_ids_override_the_mutable_username_list(monkeypatch):
    from app.services import visibility

    monkeypatch.setenv("ADMIN_GITHUB_IDS", "42")
    monkeypatch.setenv("ADMIN_GITHUB_USERNAMES", "octocat")
    get_settings.cache_clear()
    try:
        assert visibility.is_admin(SimpleNamespace(github_id=42, username="renamed"))
        # A renamed account must not inherit admin by matching the old login.
        assert not visibility.is_admin(SimpleNamespace(github_id=43, username="octocat"))
    finally:
        get_settings.cache_clear()


def test_unsafe_requests_with_a_foreign_origin_are_rejected():
    with TestClient(app) as client:
        res = client.post(
            "/api/auth/logout",
            headers={"Origin": "https://evil.example"},
        )
        referer = client.post(
            "/api/auth/logout",
            headers={"Referer": "https://evil.example/page"},
        )
        null_origin = client.post(
            "/api/auth/logout",
            headers={"Origin": "null"},
        )

    assert res.status_code == 403
    assert res.json()["detail"]["code"] == "csrf_rejected"
    assert referer.status_code == 403
    assert null_origin.status_code == 403


def test_unsafe_requests_with_an_allowed_origin_are_accepted():
    with TestClient(app) as client:
        res = client.post(
            "/api/auth/logout",
            headers={"Origin": "http://localhost:5173"},
        )
        # Same-origin requests (including the API's own /docs page) pass.
        same_origin = client.post(
            "/api/auth/logout",
            headers={"Origin": "http://testserver"},
        )
        # A non-browser client sends neither Origin nor Referer and is allowed;
        # it has no ambient browser credentials to be tricked into using.
        bare = client.post("/api/auth/logout")

    assert res.status_code == 200
    assert same_origin.status_code == 200
    assert bare.status_code == 200


def test_read_requests_are_not_origin_gated():
    with TestClient(app) as client:
        res = client.get("/api/auth/me", headers={"Origin": "https://evil.example"})

    # 401 is the normal unauthenticated answer; CSRF must not turn it into 403.
    assert res.status_code == 401


def test_https_production_sets_hsts_and_secure_session_cookie(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("BASE_URL", "https://manabi.example.com")
    monkeypatch.setenv("SESSION_SECRET", "a" * 43)
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@db.example/manabi")
    get_settings.cache_clear()
    try:
        secure_app = create_app()
        response = TestClient(secure_app).get("/api/this-route-does-not-exist")
        session_middleware = next(
            middleware
            for middleware in secure_app.user_middleware
            if middleware.cls.__name__ == "SessionMiddleware"
        )
    finally:
        get_settings.cache_clear()

    assert response.headers["Strict-Transport-Security"] == "max-age=31536000"
    assert session_middleware.kwargs["https_only"] is True
    assert session_middleware.kwargs["max_age"] == 14 * 24 * 60 * 60
