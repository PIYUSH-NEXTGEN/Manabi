"""Opt-in 5xx alerting must be safe, throttled, and never block a response."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from app import config, main
from app.services import alerting


@pytest.fixture(autouse=True)
def env(monkeypatch):
    alerting.reset_state()
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "")
    monkeypatch.setenv("ALERT_MIN_INTERVAL_SECONDS", "0")
    config.get_settings.cache_clear()
    yield
    alerting.reset_state()
    config.get_settings.cache_clear()


async def _drain() -> None:
    pending = list(alerting._background)
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)


def _request(path: str = "/api/problems", request_id: str = "alert-1"):
    return SimpleNamespace(
        headers={"X-Request-ID": request_id},
        state=SimpleNamespace(request_id=request_id),
        method="GET",
        url=SimpleNamespace(path=path),
    )


async def test_no_webhook_means_no_delivery(monkeypatch):
    posted: list[tuple[str, dict]] = []

    async def fake_post(url, payload):
        posted.append((url, payload))

    monkeypatch.setattr(alerting, "_post", fake_post)

    alerting.notify("unhandled_exception", "RuntimeError")
    await _drain()

    assert posted == []


async def test_notify_posts_a_redacted_slack_compatible_payload(monkeypatch):
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "https://hooks.example/manabi")
    monkeypatch.setenv("APP_ENV", "production")
    config.get_settings.cache_clear()
    posted: list[tuple[str, dict]] = []

    async def fake_post(url, payload):
        posted.append((url, payload))

    monkeypatch.setattr(alerting, "_post", fake_post)

    alerting.notify(
        "unhandled_exception",
        "RuntimeError on GET /api/problems password=hunter2",
        "req-9",
    )
    await _drain()

    assert len(posted) == 1
    url, payload = posted[0]
    assert url == "https://hooks.example/manabi"
    assert "hunter2" not in payload["text"]
    assert payload["content"] == payload["text"]
    assert payload["event"] == "unhandled_exception"
    assert payload["request_id"] == "req-9"
    assert payload["service"] == "manabi-api"


async def test_alerts_are_throttled_per_event(monkeypatch):
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "https://hooks.example/manabi")
    monkeypatch.setenv("ALERT_MIN_INTERVAL_SECONDS", "60")
    config.get_settings.cache_clear()
    posted: list[dict] = []

    async def fake_post(_url, payload):
        posted.append(payload)

    monkeypatch.setattr(alerting, "_post", fake_post)

    alerting.notify("unhandled_exception", "first")
    alerting.notify("unhandled_exception", "second")
    await _drain()

    assert len(posted) == 1

    # A different event has its own throttle bucket.
    alerting.notify("database_unavailable", "db down")
    await _drain()
    assert len(posted) == 2


async def test_a_slow_or_broken_webhook_is_swallowed(monkeypatch):
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "https://hooks.example/manabi")
    config.get_settings.cache_clear()

    async def broken_post(_url, _payload):
        raise RuntimeError("webhook down")

    monkeypatch.setattr(alerting, "_post", broken_post)

    alerting.notify("unhandled_exception", "boom")
    await _drain()

    # The failure is logged, not raised to the request handler.
    assert alerting._background == set()


def test_unhandled_exception_schedules_an_alert(monkeypatch):
    calls: list[tuple[str, str, str | None]] = []
    monkeypatch.setattr(
        main,
        "notify",
        lambda event, message, request_id=None: calls.append(
            (event, message, request_id)
        ),
    )

    response = asyncio.run(
        main.unhandled_exception_handler(_request(), RuntimeError("boom"))
    )

    assert response.status_code == 500
    assert calls == [
        ("unhandled_exception", "RuntimeError on GET /api/problems", "alert-1")
    ]
    assert json.loads(response.body)["detail"]["code"] == "internal_error"


def test_database_outage_schedules_an_alert(monkeypatch):
    from sqlalchemy.exc import OperationalError

    calls: list[str] = []
    monkeypatch.setattr(
        main,
        "notify",
        lambda event, _message, _request_id=None: calls.append(event),
    )

    response = asyncio.run(
        main.database_unavailable_handler(
            _request("/api/health"),
            OperationalError("SELECT 1", {}, ConnectionError("down")),
        )
    )

    assert response.status_code == 503
    assert calls == ["database_unavailable"]
