"""Private aggregate analytics for site administrators."""

from datetime import date, datetime, time, timedelta
from typing import Literal

from fastapi import APIRouter, Query, Response
from sqlalchemy import func, select

from app import schemas
from app.config import get_settings
from app.deps import AdminUser, DB
from app.models import PageView, Visitor, VisitorActivity
from app.routers.visitors import _utcnow
from app.services.ratelimit import RateLimiter, rate_limited

router = APIRouter(prefix="/api/admin/analytics", tags=["admin-analytics"])
ANALYTICS_LIMITER = RateLimiter("ADMIN_RATE_LIMIT_PER_HOUR")


def _month_start(day: date) -> date:
    return day.replace(day=1)


def _shift_month(day: date, months: int) -> date:
    index = day.year * 12 + day.month - 1 + months
    year, month = divmod(index, 12)
    return date(year, month + 1, 1)


def _buckets(period: str, today: date) -> list[tuple[date, date, str]]:
    if period == "day":
        starts = [today - timedelta(days=n) for n in range(29, -1, -1)]
        return [(start, start + timedelta(days=1), start.isoformat()) for start in starts]
    if period == "week":
        this_week = today - timedelta(days=today.weekday())
        starts = [this_week - timedelta(weeks=n) for n in range(11, -1, -1)]
        return [(start, start + timedelta(days=7), start.isoformat()) for start in starts]

    this_month = _month_start(today)
    starts = [_shift_month(this_month, -n) for n in range(11, -1, -1)]
    return [
        (start, _shift_month(start, 1), start.strftime("%Y-%m"))
        for start in starts
    ]


@router.get("", response_model=schemas.AdminAnalyticsOut)
def analytics(
    response: Response,
    db: DB,
    _admin: AdminUser,
    period: Literal["day", "week", "month"] = Query(default="day"),
) -> schemas.AdminAnalyticsOut:
    """Return aggregate counts only; visitor identifiers never leave the DB."""
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Vary"] = "Cookie"

    retry = ANALYTICS_LIMITER.check(db, "admin-analytics")
    if retry is not None:
        raise rate_limited(retry, "Analytics refresh limit reached. Try again shortly.")

    today = _utcnow().date()
    buckets = _buckets(period, today)
    series: list[dict] = []
    for start, end, label in buckets:
        start_dt = datetime.combine(start, time.min)
        end_dt = datetime.combine(end, time.min)
        active = (
            select(func.count(func.distinct(VisitorActivity.visitor_id)))
            .where(VisitorActivity.day >= start, VisitorActivity.day < end)
            .scalar_subquery()
        )
        new_visitors = (
            select(func.count(func.distinct(VisitorActivity.visitor_id)))
            .join(Visitor, Visitor.visitor_id == VisitorActivity.visitor_id)
            .where(
                VisitorActivity.day >= start,
                VisitorActivity.day < end,
                Visitor.first_seen >= start_dt,
                Visitor.first_seen < end_dt,
            )
            .scalar_subquery()
        )
        page_views = (
            select(func.coalesce(func.sum(PageView.count), 0))
            .where(PageView.day >= start, PageView.day < end)
            .scalar_subquery()
        )
        unique, new, views = db.execute(select(active, new_visitors, page_views)).one()
        series.append(
            {
                "label": label,
                "unique_visitors": int(unique or 0),
                "new_visitors": int(new or 0),
                "returning_visitors": max(0, int(unique or 0) - int(new or 0)),
                "page_views": int(views or 0),
            }
        )

    online_window = max(1, int(get_settings().PRESENCE_ONLINE_WINDOW_SECONDS))
    online_since = _utcnow() - timedelta(seconds=online_window)
    online = db.scalar(
        select(func.count()).select_from(Visitor).where(Visitor.last_seen >= online_since)
    ) or 0
    all_time_visitors = db.scalar(select(func.count()).select_from(Visitor)) or 0
    all_time_views = db.scalar(select(func.coalesce(func.sum(PageView.count), 0))) or 0
    current = series[-1]
    active_start, active_end, _ = buckets[-1]
    top_pages = db.execute(
        select(PageView.path, func.sum(PageView.count).label("views"))
        .where(PageView.day >= active_start, PageView.day < active_end)
        .group_by(PageView.path)
        .order_by(func.sum(PageView.count).desc(), PageView.path.asc())
        .limit(8)
    ).all()

    return {
        "period": period,
        "timezone": "UTC",
        "history_note": "Visitor activity history begins when daily tracking is deployed. Earlier visitor rows only retain first_seen and last_seen.",
        "current": current,
        "online_now": int(online),
        "all_time_visitors": int(all_time_visitors),
        "all_time_page_views": int(all_time_views),
        "series": series,
        "top_pages": [
            {"path": path, "page_views": int(views)} for path, views in top_pages
        ],
    }
