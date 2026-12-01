"""Private aggregate analytics for site administrators."""

from datetime import UTC, date, datetime, time, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Query, Response
from sqlalchemy import Date, case, cast, func, select, text, union

from app import schemas
from app.config import get_settings
from app.deps import AdminUser, DB
from app.models import (
    STATUS_PUBLISHED,
    VERIFICATION_NEEDS_REVIEW,
    VERIFICATION_VERIFIED,
    PageView,
    Problem,
    ProblemStar,
    Project,
    ProjectReport,
    ProjectStar,
    VERIFICATION_REJECTED,
    User,
    Visitor,
    VisitorActivity,
)
from app.routers.visitors import _utcnow
from app.services.ratelimit import RateLimiter, rate_limited

router = APIRouter(prefix="/api/admin/analytics", tags=["admin-analytics"])
ANALYTICS_LIMITER = RateLimiter("ADMIN_ANALYTICS_RATE_LIMIT_PER_HOUR")
INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30), "IST")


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

    if period == "all":
        return []

    this_month = _month_start(today)
    starts = [_shift_month(this_month, -n) for n in range(11, -1, -1)]
    return [
        (start, _shift_month(start, 1), start.strftime("%Y-%m"))
        for start in starts
    ]


def _all_time_buckets(db, today: date) -> list[tuple[date, date, str]]:
    """Monthly buckets from the earliest visitor, activity, or view in storage."""
    dates: list[date] = []
    first_seen = db.scalar(select(func.min(Visitor.first_seen)))
    if first_seen is not None:
        first_seen_utc = (
            first_seen.replace(tzinfo=UTC)
            if first_seen.tzinfo is None
            else first_seen.astimezone(UTC)
        )
        dates.append(first_seen_utc.astimezone(INDIA_TIMEZONE).date())

    for model in (VisitorActivity, PageView):
        first_day = db.scalar(select(func.min(model.day)))
        if first_day is not None:
            dates.append(first_day)

    first_month = _month_start(min(dates)) if dates else _month_start(today)
    last_month = _month_start(today)
    starts: list[date] = []
    cursor = first_month
    while cursor <= last_month:
        starts.append(cursor)
        cursor = _shift_month(cursor, 1)
    return [
        (start, _shift_month(start, 1), start.strftime("%Y-%m"))
        for start in starts
    ]


@router.get("", response_model=schemas.AdminAnalyticsOut)
def analytics(
    response: Response,
    db: DB,
    _admin: AdminUser,
    period: Literal["day", "week", "month", "all"] = Query(default="day"),
    page_limit: int = Query(default=50, ge=25, le=100),
) -> schemas.AdminAnalyticsOut:
    """Return aggregate counts only; visitor identifiers never leave the DB."""
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Vary"] = "Cookie"

    retry = ANALYTICS_LIMITER.check(db, f"admin-analytics:{_admin.username.lower()}")
    if retry is not None:
        raise rate_limited(retry, "Analytics refresh limit reached. Try again shortly.")

    now_utc = datetime.now(UTC)
    today = now_utc.astimezone(INDIA_TIMEZONE).date()
    buckets = (
        _all_time_buckets(db, today)
        if period == "all"
        else _buckets(period, today)
    )
    series: list[dict] = []
    for start, end, label in buckets:
        start_dt = datetime.combine(start, time.min, tzinfo=INDIA_TIMEZONE).astimezone(UTC).replace(tzinfo=None)
        end_dt = datetime.combine(end, time.min, tzinfo=INDIA_TIMEZONE).astimezone(UTC).replace(tzinfo=None)
        active_ids = union(
            select(VisitorActivity.visitor_id).where(
                VisitorActivity.day >= start,
                VisitorActivity.day < end,
                VisitorActivity.day_timezone.in_(("UTC", "IST")),
            ),
            select(Visitor.visitor_id).where(
                Visitor.first_seen >= start_dt,
                Visitor.first_seen < end_dt,
            ),
        ).subquery()
        active = select(func.count()).select_from(active_ids).scalar_subquery()
        new_visitors = (
            select(func.count(Visitor.visitor_id))
            .where(Visitor.first_seen >= start_dt, Visitor.first_seen < end_dt)
            .scalar_subquery()
        )
        page_views = (
            select(func.coalesce(func.sum(PageView.count), 0))
            .where(
                PageView.day >= start,
                PageView.day < end,
                PageView.day_timezone.in_(("UTC", "IST")),
            )
            .scalar_subquery()
        )
        new_users = (
            select(func.count(User.id))
            .where(User.created_at >= start_dt, User.created_at < end_dt)
            .scalar_subquery()
        )
        unique, new, views, signups = db.execute(
            select(active, new_visitors, page_views, new_users)
        ).one()
        series.append(
            {
                "label": label,
                "unique_visitors": int(unique or 0),
                "new_visitors": int(new or 0),
                "returning_visitors": max(0, int(unique or 0) - int(new or 0)),
                "page_views": int(views or 0),
                "new_users": int(signups or 0),
            }
        )

    online_window = max(1, int(get_settings().PRESENCE_ONLINE_WINDOW_SECONDS))
    online_since = _utcnow() - timedelta(seconds=online_window)
    online = db.scalar(
        select(func.count()).select_from(Visitor).where(Visitor.last_seen >= online_since)
    ) or 0
    all_time_visitors = db.scalar(select(func.count()).select_from(Visitor)) or 0
    all_time_views = db.scalar(select(func.coalesce(func.sum(PageView.count), 0))) or 0
    online_users = db.scalar(
        select(func.count(func.distinct(Visitor.user_id))).where(
            Visitor.last_seen >= online_since,
            Visitor.user_id.is_not(None),
        )
    ) or 0
    current = series[-1]
    active_start, active_end, _ = buckets[-1]
    active_start_dt = datetime.combine(
        active_start, time.min, tzinfo=INDIA_TIMEZONE
    ).astimezone(UTC).replace(tzinfo=None)
    active_end_dt = datetime.combine(
        active_end, time.min, tzinfo=INDIA_TIMEZONE
    ).astimezone(UTC).replace(tzinfo=None)
    # Count accounts, not device rows: one person can own several visitor rows
    # (a new IP mints a new device key), which would report more signed-in
    # people than there are registered users.
    signed_in_visitors = db.scalar(
        select(func.count(func.distinct(Visitor.user_id)))
        .select_from(VisitorActivity)
        .join(Visitor, Visitor.visitor_id == VisitorActivity.visitor_id)
        .where(
            VisitorActivity.day >= active_start,
            VisitorActivity.day < active_end,
            VisitorActivity.day_timezone.in_(("UTC", "IST")),
            Visitor.user_id.is_not(None),
        )
    ) or 0
    if period == "all":
        if db.get_bind().dialect.name == "postgresql":
            first_seen_day = cast(
                Visitor.first_seen + text("INTERVAL '330 minutes'"), Date
            )
            last_seen_day = cast(
                Visitor.last_seen + text("INTERVAL '330 minutes'"), Date
            )
        else:
            first_seen_day = func.date(Visitor.first_seen, "+330 minutes")
            last_seen_day = func.date(Visitor.last_seen, "+330 minutes")
        returning_visitors = union(
            select(VisitorActivity.visitor_id)
            .group_by(VisitorActivity.visitor_id)
            .having(func.count(func.distinct(VisitorActivity.day)) > 1),
            select(Visitor.visitor_id).where(last_seen_day > first_seen_day),
        ).subquery()
        all_time_returning = db.scalar(
            select(func.count()).select_from(returning_visitors)
        ) or 0
        current = {
            "label": "All time",
            "unique_visitors": int(all_time_visitors),
            "new_visitors": max(0, int(all_time_visitors) - int(all_time_returning)),
            "returning_visitors": int(all_time_returning),
            "page_views": int(all_time_views),
            "new_users": int(db.scalar(select(func.count(User.id))) or 0),
        }
        active_start_dt = datetime.min
        active_end_dt = datetime.max
    community = db.execute(
        select(
            select(func.count(User.id)).scalar_subquery(),
            select(func.count(Project.id))
            .where(
                Project.created_at >= active_start_dt,
                Project.created_at < active_end_dt,
            )
            .scalar_subquery(),
            select(func.count(Project.id)).scalar_subquery(),
            select(func.count(Project.id))
            .where(Project.verification_status == VERIFICATION_VERIFIED)
            .scalar_subquery(),
            select(func.count(Project.id))
            .where(Project.verification_status == VERIFICATION_NEEDS_REVIEW)
            .scalar_subquery(),
            select(func.count(Project.id))
            .where(Project.verification_status == VERIFICATION_REJECTED)
            .scalar_subquery(),
            select(func.count(Project.id))
            .where(Project.open_for_contributors.is_(True))
            .scalar_subquery(),
            select(func.count(Project.id))
            .where(Project.completed_at.is_not(None))
            .scalar_subquery(),
            select(func.count(Problem.id))
            .where(Problem.status == STATUS_PUBLISHED)
            .scalar_subquery(),
            select(func.count(ProjectStar.id)).scalar_subquery(),
            select(func.count(ProblemStar.id)).scalar_subquery(),
            select(func.count(ProjectReport.id)).scalar_subquery(),
        )
    ).one()
    (
        total_users,
        new_projects,
        all_time_projects,
        verified_projects,
        pending_projects,
        rejected_projects,
        open_contributor_projects,
        completed_projects,
        all_time_problems,
        project_stars,
        problem_stars,
        all_time_reports,
    ) = (int(value or 0) for value in community)
    page_range_filters = (
        PageView.day_timezone.in_(("UTC", "IST")),
    ) if period == "all" else (
        PageView.day >= active_start,
        PageView.day < active_end,
        PageView.day_timezone.in_(("UTC", "IST")),
    )
    content_views = db.execute(
        select(
            func.coalesce(
                func.sum(case((PageView.path.like("/problems/%"), PageView.count), else_=0)), 0
            ),
            func.coalesce(
                func.sum(case((PageView.path.like("/projects/%"), PageView.count), else_=0)), 0
            ),
            func.coalesce(
                func.sum(
                    case(
                        (
                            PageView.path.not_like("/problems/%")
                            & PageView.path.not_like("/projects/%"),
                            PageView.count,
                        ),
                        else_=0,
                    )
                ),
                0,
            ),
        ).where(*page_range_filters)
    ).one()
    problem_page_views, project_page_views, other_page_views = (
        int(value or 0) for value in content_views
    )
    active_visitor_filters = (
        VisitorActivity.day_timezone.in_(("UTC", "IST")),
    ) if period == "all" else (
        VisitorActivity.day >= active_start,
        VisitorActivity.day < active_end,
        VisitorActivity.day_timezone.in_(("UTC", "IST")),
    )
    first_seen_filters = () if period == "all" else (
        Visitor.first_seen >= active_start_dt,
        Visitor.first_seen < active_end_dt,
    )
    active_visitors = union(
        select(VisitorActivity.visitor_id).where(*active_visitor_filters),
        select(Visitor.visitor_id).where(*first_seen_filters),
    ).subquery()
    signed_in_visitors = db.scalar(
        select(func.count(func.distinct(Visitor.user_id)))
        .select_from(Visitor)
        .join(active_visitors, active_visitors.c.visitor_id == Visitor.visitor_id)
        .where(Visitor.user_id.is_not(None))
    ) or 0
    # Counted directly instead of subtracting accounts from device rows, which
    # would report anonymous visitors that do not exist once one account owns
    # more than one device row.
    anonymous_visitors = db.scalar(
        select(func.count(func.distinct(Visitor.visitor_id)))
        .select_from(Visitor)
        .join(active_visitors, active_visitors.c.visitor_id == Visitor.visitor_id)
        .where(Visitor.user_id.is_(None))
    ) or 0
    top_pages = db.execute(
        select(PageView.path, func.sum(PageView.count).label("views"))
        .where(*page_range_filters)
        .group_by(PageView.path)
        .order_by(func.sum(PageView.count).desc(), PageView.path.asc())
        .limit(page_limit)
    ).all()
    top_pages_total = db.scalar(
        select(func.count()).select_from(
            select(PageView.path)
            .where(*page_range_filters)
            .group_by(PageView.path)
            .subquery()
        )
    ) or 0

    return {
        "period": period,
        "timezone": "Asia/Kolkata",
        "history_note": "Old daily rows retain UTC date labels because the database did not store individual event timestamps. All new activity and page views use IST day buckets. For older visitors without daily activity markers, returning visits are inferred when first_seen and last_seen fall on different IST dates; a session spanning midnight can count as a return.",
        "current": current,
        "online_now": int(online),
        "all_time_visitors": int(all_time_visitors),
        "all_time_page_views": int(all_time_views),
        "online_users": int(online_users),
        "signed_in_visitors": int(signed_in_visitors),
        "anonymous_visitors": int(anonymous_visitors),
        "problem_page_views": problem_page_views,
        "project_page_views": project_page_views,
        "other_page_views": other_page_views,
        "total_users": int(total_users),
        "new_projects": int(new_projects),
        "all_time_projects": int(all_time_projects),
        "verified_projects": int(verified_projects),
        "pending_projects": int(pending_projects),
        "rejected_projects": int(rejected_projects),
        "open_contributor_projects": int(open_contributor_projects),
        "completed_projects": int(completed_projects),
        "all_time_problems": int(all_time_problems),
        "all_time_stars": int(project_stars) + int(problem_stars),
        "all_time_reports": int(all_time_reports),
        "series": series,
        "top_pages": [
            {"path": path, "page_views": int(views)} for path, views in top_pages
        ],
        "top_pages_total": int(top_pages_total),
    }
