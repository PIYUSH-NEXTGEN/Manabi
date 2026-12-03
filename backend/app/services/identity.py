"""First-party visitor identity.

A signed cookie names the browser. The database stores the raw (unsigned) id
in ``Visitor.cookie_id``; only the cookie carries the signed form. A person is
an account when signed in, otherwise a cookie. The legacy localStorage id is
accepted only to adopt a row written before cookies existed.

The cookie is HttpOnly and SameSite=None in production so a split deploy
(Cloudflare Pages frontend, Render API) can send it. The value is signed with
``SESSION_SECRET`` under a visitor-specific salt, so a forged cookie is
rejected without exposing the raw id to script.
"""

import re
import secrets

from fastapi import Request, Response
from itsdangerous import BadSignature, URLSafeSerializer

from app.config import get_settings
from app.models import Visitor

COOKIE_NAME = "manabi_vid"
COOKIE_SALT = "manabi-visitor-id"
COOKIE_MAX_AGE = 365 * 24 * 60 * 60

_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{16,64}$")


def valid_visitor_id(value: str | None) -> bool:
    return bool(value) and bool(_ID_PATTERN.fullmatch(value))


def _serializer() -> URLSafeSerializer:
    return URLSafeSerializer(get_settings().SESSION_SECRET, salt=COOKIE_SALT)


def read_visitor_id(request: Request) -> str | None:
    """Return the raw id from a valid signed cookie, else None."""
    raw = request.cookies.get(COOKIE_NAME)
    if not raw:
        return None
    try:
        value = _serializer().loads(raw)
    except BadSignature:
        return None
    return value if isinstance(value, str) and valid_visitor_id(value) else None


def resolve_visitor_id(request: Request, legacy_id: str | None) -> str:
    """Cookie first, then the legacy localStorage id, then a fresh id."""
    current = read_visitor_id(request)
    if current:
        return current
    if valid_visitor_id(legacy_id):
        return legacy_id
    return secrets.token_hex(16)


def set_visitor_cookie(response: Response, visitor_id: str) -> None:
    settings = get_settings()
    production = settings.APP_ENV == "production"
    response.set_cookie(
        COOKIE_NAME,
        _serializer().dumps(visitor_id),
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        secure=production,
        samesite="none" if production else "lax",
        path="/",
    )


def touch_visitor(
    db,
    visitor_id: str,
    now,
    user_id: int | None,
    country: str | None,
) -> str:
    """Create or refresh the Visitor row for this identity.

    ``visitor_id`` is already the resolved person id, so new rows use it as the
    primary key and as ``cookie_id``. A legacy row with the same id is adopted
    by filling ``cookie_id``. ``device_key`` is left untouched: it is a
    historical fallback, no longer an identity.
    """
    row = db.get(Visitor, visitor_id)
    if row is None:
        db.add(
            Visitor(
                visitor_id=visitor_id,
                cookie_id=visitor_id,
                first_seen=now,
                last_seen=now,
                user_id=user_id,
                country=country,
            )
        )
        return visitor_id

    row.last_seen = now
    if row.cookie_id is None:
        row.cookie_id = visitor_id
    if user_id is not None:
        row.user_id = user_id
    if country and not row.country:
        row.country = country
    return row.visitor_id
