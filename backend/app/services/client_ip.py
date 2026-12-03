"""Resolve the real client address behind a trusted proxy.

Uvicorn only rewrites ``request.client`` from ``X-Forwarded-For`` when the
immediate peer is in ``FORWARDED_ALLOW_IPS``. Behind Cloudflare Pages that peer
is a Cloudflare egress address, so the default allowlist leaves every request
sharing one rate-limit bucket.

The Pages Function forwards a shared secret. When it matches, the forwarded
address is trusted; otherwise the app keeps the proxy-validated peer address so
a direct caller cannot choose its own identity.
"""

import secrets

from fastapi import Request

from app.config import get_settings


def client_ip(request: Request) -> str:
    settings = get_settings()
    expected = (settings.PROXY_SHARED_SECRET or "").strip()
    if expected:
        presented = request.headers.get("x-manabi-proxy", "")
        if secrets.compare_digest(presented, expected):
            forwarded = request.headers.get("cf-connecting-ip")
            if not forwarded:
                forwarded = request.headers.get("x-forwarded-for", "").split(",")[0]
            forwarded = forwarded.strip()
            if forwarded:
                return forwarded
    return request.client.host if request.client else "unknown"


def country_code(request: Request) -> str | None:
    """Cloudflare's two-letter country hint, validated before it is stored."""
    value = (request.headers.get("cf-ipcountry") or "").strip().upper()
    return value if len(value) == 2 and value.isalpha() else None
