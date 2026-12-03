"""Live-presence counters and per-day activity markers.

Identity is a first-party signed cookie (see services/identity.py). A person is
an account when signed in, otherwise a cookie. When the cookie is missing, a
salted hash of coarse request hints names the same device, so private mode or
cleared site data does not count the visitor twice. A legacy localStorage id is
accepted only to adopt a row written before cookies existed. `last_seen`
decides whether a person is online, and a distinct-person count replaces the
old row count so one account on several devices is one person.

Nothing here is exposed per person, only two aggregate numbers.
"""

from datetime import UTC, datetime, timedelta, timezone

from fastapi import APIRouter, Request, Response
from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.exc import IntegrityError

from app import schemas
from app.config import get_settings
from app.deps import DB, OptionalUser
from app.models import Visitor, VisitorActivity
from app.services.client_ip import client_ip, country_code
from app.services.identity import (
    compute_device_key,
    resolve_visitor_id,
    set_visitor_cookie,
    touch_visitor,
)
from app.services.ratelimit import RateLimiter, rate_limited
from app.services.visibility import internal_user_ids

router = APIRouter(prefix="/api", tags=["presence"])

VISITOR_LIMITER = RateLimiter("PRESENCE_RATE_LIMIT_PER_HOUR")
IP_LIMITER = RateLimiter("PRESENCE_IP_RATE_LIMIT_PER_HOUR")
INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30), "IST")


def _utcnow() -> datetime:
    """Naive UTC matches the DateTime columns on SQLite and Postgres."""
    return datetime.now(UTC).replace(tzinfo=None)


def _record_activity(db, visitor_id: str, day, day_timezone: str = "IST") -> None:
    """Keep one activity marker per visitor and IST day, despite heartbeats."""
    dialect = db.get_bind().dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert
    elif dialect == "sqlite":
        from sqlalchemy.dialects.sqlite import insert
    else:
        exists = db.scalar(
            select(VisitorActivity.id).where(
                VisitorActivity.visitor_id == visitor_id,
                VisitorActivity.day == day,
                VisitorActivity.day_timezone == day_timezone,
            )
        )
        if exists is None:
            db.add(
                VisitorActivity(
                    visitor_id=visitor_id, day=day, day_timezone=day_timezone
                )
            )
        return

    stmt = insert(VisitorActivity).values(
        visitor_id=visitor_id, day=day, day_timezone=day_timezone
    )
    db.execute(
        stmt.on_conflict_do_nothing(
            index_elements=["visitor_id", "day", "day_timezone"]
        )
    )


def _people_key():
    """One key per online person: account first, then cookie, then legacy row."""
    return func.coalesce(
        cast(Visitor.user_id, String), Visitor.cookie_id, Visitor.visitor_id
    )


def _without_internal(stmt, internal_ids: set[int]):
    if not internal_ids:
        return stmt
    return stmt.where(
        or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal_ids))
    )


def _totals(db, now: datetime) -> schemas.PresenceOut:
    window = max(1, int(get_settings().PRESENCE_ONLINE_WINDOW_SECONDS))
    cutoff = now - timedelta(seconds=window)
    internal = internal_user_ids(db)
    # Live presence is a public, self-inclusive count: the reader is one of the
    # people online, so staff are not removed here.
    online_stmt = (
        select(func.count(func.distinct(_people_key())))
        .select_from(Visitor)
        .where(Visitor.last_seen >= cutoff)
    )
    # The public all-time figure stays a unique-visitor count for continuity:
    # every historical device row counts once. The dashboard's people totals
    # are stricter and exclude legacy anonymous devices.
    total_stmt = _without_internal(
        select(func.count(func.distinct(Visitor.visitor_id))).select_from(Visitor),
        internal,
    )
    online = db.scalar(online_stmt) or 0
    total = db.scalar(total_stmt) or 0
    return schemas.PresenceOut(online=online, total=total)


@router.post("/visitors/heartbeat", response_model=schemas.PresenceOut)
def heartbeat(
    body: schemas.HeartbeatIn,
    request: Request,
    response: Response,
    db: DB,
    user: OptionalUser,
) -> schemas.PresenceOut:
    device_key = compute_device_key(
        request, body.screen, body.cores, body.timezone
    )
    visitor_id = resolve_visitor_id(db, request, body.visitor_id, device_key)
    retry = VISITOR_LIMITER.check(db, f"presence-visitor:{visitor_id}")
    if retry is None:
        retry = IP_LIMITER.check(db, f"presence-ip:{client_ip(request)}")
    if retry is not None:
        raise rate_limited(
            retry, "Too many presence updates. Try again shortly."
        )

    now = _utcnow()
    user_id = user.id if user else None
    country = country_code(request)
    try:
        touch_visitor(db, visitor_id, now, user_id, country, device_key)
        db.flush()
        activity_day = now.replace(tzinfo=UTC).astimezone(INDIA_TIMEZONE).date()
        _record_activity(db, visitor_id, activity_day)
        db.commit()
    except IntegrityError:
        # Two heartbeats for a new identity raced; the other one inserted the
        # row, so this one only refreshes it.
        db.rollback()
        row = db.get(Visitor, visitor_id)
        if row is not None:
            row.last_seen = now
            if user_id is not None:
                row.user_id = user_id
            activity_day = now.replace(tzinfo=UTC).astimezone(INDIA_TIMEZONE).date()
            _record_activity(db, row.visitor_id, activity_day)
            db.commit()

    set_visitor_cookie(response, visitor_id)
    return _totals(db, now)
