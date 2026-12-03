"""First-party visitor identity.

A signed cookie names the browser. The database stores the raw (unsigned) id
in ``Visitor.cookie_id``; only the cookie carries the signed form. A person is
an account when signed in, otherwise a cookie.

When the cookie is gone (private mode, cleared site data) identity falls back
to a salted hash of coarse request signals, so the same device is not counted
again just because its storage was wiped. The hash is built from the client IP,
OS family, primary language, screen size, CPU cores and timezone; it contains
nothing that is stored raw, and the salt keeps it from being reversible by
enumerating addresses. The legacy localStorage id is still accepted to adopt
rows written before either scheme existed.

The cookie is HttpOnly and SameSite=None in production so a split deploy
(Cloudflare Pages frontend, Render API) can send it. The value is signed with
``SESSION_SECRET`` under a visitor-specific salt, so a forged cookie is
rejected without exposing the raw id to script.
"""

import hashlib
import re
import secrets

from fastapi import Request, Response
from itsdangerous import BadSignature, URLSafeSerializer
from sqlalchemy import select, update

from app.config import get_settings
from app.models import PageViewEvent, Visitor, VisitorActivity
from app.services.client_ip import client_ip

COOKIE_NAME = "manabi_vid"
COOKIE_SALT = "manabi-visitor-id"
COOKIE_MAX_AGE = 365 * 24 * 60 * 60

_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{16,64}$")

# Version-free OS families: a browser update must not invent a new visitor.
_OS_HINTS = (
    ("android", "android"),
    ("iphone", "ios"),
    ("ipad", "ios"),
    ("ipod", "ios"),
    ("windows", "windows"),
    ("cros", "chromeos"),
    ("macintosh", "macos"),
    ("mac os x", "macos"),
    ("linux", "linux"),
)


def valid_visitor_id(value: str | None) -> bool:
    return bool(value) and bool(_ID_PATTERN.fullmatch(value))


def _serializer() -> URLSafeSerializer:
    return URLSafeSerializer(get_settings().SESSION_SECRET, salt=COOKIE_SALT)


def _os_family(user_agent: str) -> str:
    lowered = user_agent.lower()
    for hint, family in _OS_HINTS:
        if hint in lowered:
            return family
    return "other"


def compute_device_key(
    request: Request,
    screen: str | None = None,
    cores: int | None = None,
    timezone: str | None = None,
) -> str | None:
    """Salted browser-independent key for this device.

    The inputs are deliberately coarse and version-free: the hash must survive
    a browser update, private mode and a site-data wipe. The salt never reaches
    the browser; without it the hash could be reversed by enumerating the IPv4
    space.

    Returns ``None`` unless every hint is present. An older cached frontend
    sends no hints; hashing only IP/OS/language for it would write a key that
    can never match a current tab (which sends hints), so every private window
    would look like a new device. Such requests keep the cookie/legacy identity
    only, and a later hint-bearing request can adopt the row instead.
    """
    screen = (screen or "").strip()
    timezone = (timezone or "").strip()
    if not screen or not cores or cores <= 0 or not timezone:
        return None

    settings = get_settings()
    salt = settings.PRESENCE_HASH_SALT or settings.SESSION_SECRET
    language = (
        request.headers.get("accept-language", "").split(",")[0].strip().lower()
    )
    parts = (
        salt,
        client_ip(request),
        _os_family(request.headers.get("user-agent", "")),
        language,
        screen,
        str(cores),
        timezone.lower(),
    )
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:40]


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


def _merge_visitor(db, canonical: Visitor, other: Visitor) -> None:
    """Fold ``other`` into ``canonical`` and keep child rows attached.

    Called when the cookie, the localStorage id and the device key point at
    different rows for what is really one device. The canonical row keeps its
    primary key and cookie; activity already recorded under ``other`` moves
    over, and a same-day duplicate is dropped because of the unique
    (visitor_id, day, timezone) constraint.
    """
    if canonical is other:
        return

    seen = set(
        db.execute(
            select(VisitorActivity.day, VisitorActivity.day_timezone).where(
                VisitorActivity.visitor_id == canonical.visitor_id
            )
        ).all()
    )
    for activity in db.scalars(
        select(VisitorActivity).where(VisitorActivity.visitor_id == other.visitor_id)
    ).all():
        key = (activity.day, activity.day_timezone)
        if key in seen:
            db.delete(activity)
        else:
            activity.visitor_id = canonical.visitor_id
            seen.add(key)

    db.execute(
        update(PageViewEvent)
        .where(PageViewEvent.visitor_id == other.visitor_id)
        .values(visitor_id=canonical.visitor_id)
    )

    if other.first_seen and (
        canonical.first_seen is None or other.first_seen < canonical.first_seen
    ):
        canonical.first_seen = other.first_seen
    if other.last_seen and (
        canonical.last_seen is None or other.last_seen > canonical.last_seen
    ):
        canonical.last_seen = other.last_seen
    if canonical.user_id is None:
        canonical.user_id = other.user_id
    if not canonical.country:
        canonical.country = other.country
    if canonical.cookie_id is None:
        canonical.cookie_id = other.cookie_id

    # Clear the unique key before the delete so the canonical row can claim it
    # immediately afterwards without a unique-constraint race.
    other.device_key = None
    db.delete(other)
    db.flush()


def resolve_visitor_id(
    db,
    request: Request,
    legacy_id: str | None,
    device_key: str | None = None,
) -> str:
    """Cookie first, then the device key, then the legacy id, then a new id.

    The cookie wins because it is the most stable identity for a normal
    browser. Without it, an existing device row is reused so clearing storage
    or opening a private window does not create another visitor. A conflicting
    row for the same device is merged into the chosen row.
    """
    current = read_visitor_id(request)
    legacy = legacy_id if valid_visitor_id(legacy_id) else None

    cookie_row = db.get(Visitor, current) if current else None
    device_row = (
        db.scalar(select(Visitor).where(Visitor.device_key == device_key))
        if device_key
        else None
    )
    legacy_row = db.get(Visitor, legacy) if legacy else None
    if legacy_row is cookie_row or legacy_row is device_row:
        legacy_row = None

    canonical = cookie_row or device_row or legacy_row
    if canonical is None:
        return legacy or secrets.token_hex(16)

    others: list[Visitor] = []
    for candidate in (device_row, legacy_row):
        if (
            candidate is not None
            and candidate is not canonical
            and all(candidate is not seen for seen in others)
        ):
            others.append(candidate)
    for other in others:
        _merge_visitor(db, canonical, other)

    # The current request's key is authoritative: it was just derived from the
    # live hints, while an existing row may hold a stale key written by a cached
    # frontend that sent no hints. Adopting it lets the next private session
    # (which sends the same hints) match this row instead of creating another.
    if device_key and canonical.device_key != device_key:
        canonical.device_key = device_key
    return canonical.visitor_id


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
    device_key: str | None = None,
) -> str:
    """Create or refresh the Visitor row for this identity.

    ``visitor_id`` is already the resolved person id, so new rows use it as the
    primary key and as ``cookie_id``. A legacy row with the same id is adopted
    by filling ``cookie_id``.
    """
    row = db.get(Visitor, visitor_id)
    if row is None:
        db.add(
            Visitor(
                visitor_id=visitor_id,
                device_key=device_key,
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
    if device_key and row.device_key is None:
        row.device_key = device_key
    if user_id is not None:
        row.user_id = user_id
    if country and not row.country:
        row.country = country
    return row.visitor_id
