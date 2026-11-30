"""Aggregate page-view counters grouped by India Standard Time day.

Every recorded view increments one row per (IST day, path). Rows carry no IP,
cookie, visitor id or account data. The private admin analytics endpoint reads
the aggregate totals; page views are never joined to visitor identities.
"""

from datetime import UTC, date, datetime, timedelta, timezone

from fastapi import APIRouter, Request, Response, status
from sqlalchemy import select

from app import schemas
from app.deps import DB
from app.models import PageView
from app.services.ratelimit import RateLimiter, rate_limited

router = APIRouter(prefix="/api", tags=["views"])
INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30), "IST")

VIEW_IP_LIMITER = RateLimiter("VIEWS_IP_RATE_LIMIT_PER_HOUR")


def _today_ist() -> date:
    return datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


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
    body: schemas.PageViewIn, request: Request, db: DB
) -> Response:
    retry = VIEW_IP_LIMITER.check(db, f"views-ip:{_client_ip(request)}")
    if retry is not None:
        raise rate_limited(retry, "Too many page views. Try again shortly.")

    _increment(db, _today_ist(), body.path)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
