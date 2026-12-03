"""Page-view counters grouped by India Standard Time day.

Every recorded view increments one aggregate row per (IST day, path) and writes
one event row carrying the resolved person id. The aggregate table stays the
source of total counts (including legacy history); the event table lets the
private dashboard report distinct viewers instead of device rows. Neither table
is exposed per person.
"""

from datetime import UTC, date, datetime, timedelta, timezone

from fastapi import APIRouter, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import schemas
from app.deps import DB, OptionalUser
from app.models import PageView, PageViewEvent
from app.services.client_ip import client_ip, country_code
from app.services.identity import (
    compute_device_key,
    resolve_visitor_id,
    set_visitor_cookie,
    touch_visitor,
)
from app.services.ratelimit import RateLimiter, rate_limited

router = APIRouter(prefix="/api", tags=["views"])
INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30), "IST")

VIEW_IP_LIMITER = RateLimiter("VIEWS_IP_RATE_LIMIT_PER_HOUR")


def _utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _today_ist() -> date:
    return datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()


def _increment(db, day, path: str, day_timezone: str = "IST") -> None:
    dialect = db.get_bind().dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert
    elif dialect == "sqlite":
        from sqlalchemy.dialects.sqlite import insert
    else:
        # Unknown dialect: keep a portable read-then-write fallback.
        row = db.scalar(
            select(PageView).where(
                PageView.day == day,
                PageView.path == path,
                PageView.day_timezone == day_timezone,
            )
        )
        if row is None:
            db.add(PageView(day=day, path=path, count=1, day_timezone=day_timezone))
        else:
            row.count += 1
        return

    stmt = insert(PageView).values(
        day=day, path=path, count=1, day_timezone=day_timezone
    )
    db.execute(
        stmt.on_conflict_do_update(
            index_elements=[PageView.day, PageView.path, PageView.day_timezone],
            set_={"count": PageView.count + 1},
        )
    )


@router.post("/views", status_code=status.HTTP_204_NO_CONTENT)
def record_view(
    body: schemas.PageViewIn,
    request: Request,
    db: DB,
    user: OptionalUser,
) -> Response:
    device_key = compute_device_key(
        request, body.screen, body.cores, body.timezone
    )
    visitor_id = resolve_visitor_id(db, request, body.visitor_id, device_key)
    retry = VIEW_IP_LIMITER.check(db, f"views-ip:{client_ip(request)}")
    if retry is not None:
        raise rate_limited(retry, "Too many page views. Try again shortly.")

    now = _utcnow()
    day = _today_ist()
    country = country_code(request)
    user_id = user.id if user else None

    def write() -> None:
        touch_visitor(db, visitor_id, now, user_id, country, device_key)
        _increment(db, day, body.path)
        db.add(
            PageViewEvent(
                visitor_id=visitor_id,
                user_id=user_id,
                path=body.path,
                created_at=now,
                day=day,
                day_timezone="IST",
                country=country,
            )
        )

    try:
        write()
        db.commit()
    except IntegrityError:
        # Two first views raced to insert the same new visitor; retry on the
        # row the other request created so the view is not lost.
        db.rollback()
        write()
        db.commit()

    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    set_visitor_cookie(response, visitor_id)
    return response
