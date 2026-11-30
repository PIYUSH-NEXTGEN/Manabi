"""Best-effort 5xx alerts to an operator webhook.

Alerts are opt-in through ``ALERT_WEBHOOK_URL``. Delivery is fire-and-forget so
a slow or broken webhook never delays an error response, and each event is
throttled so one outage cannot flood the channel. The payload is
Slack-compatible (``text``) and also carries ``content`` for Discord; values
pass through the same central redaction as the logs.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

import httpx

from app.config import get_settings
from app.logging_config import redact

logger = logging.getLogger(__name__)

_last_sent: dict[str, float] = {}
_background: set[asyncio.Task[None]] = set()


def _webhook_url() -> str:
    url = str(getattr(get_settings(), "ALERT_WEBHOOK_URL", "") or "").strip()
    return url if url.startswith(("http://", "https://")) else ""


def _throttle_seconds() -> float:
    try:
        return max(
            0.0,
            float(getattr(get_settings(), "ALERT_MIN_INTERVAL_SECONDS", 60)),
        )
    except (TypeError, ValueError):
        return 60.0


def reset_state() -> None:
    """Forget throttle timestamps and pending deliveries (tests, shutdown)."""
    _last_sent.clear()
    for task in list(_background):
        task.cancel()
    _background.clear()


def _payload(
    event: str, message: str, request_id: str | None
) -> dict[str, Any]:
    text = redact(
        f"[MANABI] {event}: {message} (request_id={request_id or '-'})"
    )
    return {
        "text": text,
        # Discord uses content; Slack ignores it.
        "content": text,
        "event": event,
        "service": "manabi-api",
        "environment": getattr(get_settings(), "APP_ENV", "unknown"),
        "request_id": request_id or None,
    }


async def _post(url: str, payload: dict[str, Any]) -> None:
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.post(url, json=payload)
        if response.status_code >= 400:
            logger.warning(
                "Alert webhook rejected status=%s",
                response.status_code,
                extra={
                    "event": "alert_delivery_failed",
                    "status": response.status_code,
                },
            )
    except Exception as exc:  # noqa: BLE001 - alerting must never raise
        logger.warning(
            "Alert webhook failed error_type=%s",
            type(exc).__name__,
            extra={
                "event": "alert_delivery_failed",
                "error_type": type(exc).__name__,
            },
        )


def notify(event: str, message: str, request_id: str | None = None) -> None:
    """Schedule one alert if a webhook is configured and the event is due."""
    url = _webhook_url()
    if not url:
        return

    now = time.monotonic()
    last = _last_sent.get(event, float("-inf"))
    if now - last < _throttle_seconds():
        return
    _last_sent[event] = now

    try:
        task = asyncio.create_task(_post(url, _payload(event, message, request_id)))
    except RuntimeError:
        # Called outside an event loop (a CLI or sync test); drop the alert
        # instead of blocking the caller.
        return
    _background.add(task)
    task.add_done_callback(_background.discard)
