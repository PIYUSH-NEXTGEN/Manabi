"""Private aggregate analytics for site administrators.

Two layers are reported:

- device history from `visitors` / `visitor_activity` / aggregate `page_views`,
  which predates the cookie cutover and is kept for continuity;
- people-aware counts from `page_view_events`, written since the cutover, where
  one signed-in account is one person and one cookie is one anonymous person.

The dashboard prefers the people-aware numbers and labels the older series
"active devices". Admin accounts are excluded by default so the reader does not
count themselves.
"""

from datetime import UTC, date, datetime, time, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Query, Response
from sqlalchemy import Date, String, case, cast, func, or_, select, text, union

from app import schemas
from app.config import get_settings
from app.deps import AdminUser, DB
from app.models import (
    STATUS_PUBLISHED,
    VERIFICATION_NEEDS_REVIEW,
    VERIFICATION_VERIFIED,
    PageView,
    PageViewEvent,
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
from app.services.visibility import internal_user_ids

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
    """Monthly buckets from the earliest visitor, activity, view, or event."""
    dates: list[date] = []
    first_seen = db.scalar(select(func.min(Visitor.first_seen)))
    if first_seen is not None:
        first_seen_utc = (
            first_seen.replace(tzinfo=UTC)
            if first_seen.tzinfo is None
            else first_seen.astimezone(UTC)
        )
        dates.append(first_seen_utc.astimezone(INDIA_TIMEZONE).date())

    for model in (VisitorActivity, PageView, PageViewEvent):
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


def _person_key():
    """Event person: account first, else the resolved cookie/legacy id."""
    return func.coalesce(cast(PageViewEvent.user_id, String), PageViewEvent.visitor_id)


def _event_where(internal_ids: set[int]):
    if not internal_ids:
        return ()
    return (or_(PageViewEvent.user_id.is_(None), PageViewEvent.user_id.not_in(internal_ids)),)


def _viewers_for(db, start: date, end: date, internal_ids: set[int], first_view) -> tuple[int, int]:
    """Distinct viewers and first-ever viewers for an inclusive/exclusive day range.

    "New" means the person's first recorded page view fell inside the range, so
    people-aware new/returning only knows the period since per-view tracking
    began. Device-based new/returning in the series covers legacy history.
    """
    viewers_stmt = select(func.count(func.distinct(_person_key()))).where(
        PageViewEvent.day >= start,
        PageViewEvent.day < end,
        *_event_where(internal_ids),
    )
    new_stmt = (
        select(func.count(func.distinct(_person_key())))
        .select_from(PageViewEvent)
        .join(first_view, first_view.c.person == _person_key())
        .where(
            PageViewEvent.day >= start,
            PageViewEvent.day < end,
            first_view.c.first_day >= start,
            first_view.c.first_day < end,
            *_event_where(internal_ids),
        )
    )
    viewers = int(db.scalar(viewers_stmt) or 0)
    new = int(db.scalar(new_stmt) or 0)
    return viewers, new


def _engagement_for(
    db,
    start: date | None,
    end: date | None,
    internal_ids: set[int],
    active_devices: int,
) -> dict:
    """Depth from per-view events, totals from all recorded history.

    Page and visit totals fall back to the aggregate view and activity tables so
    all-time and monthly ranges stay meaningful before the per-view cutover.
    Bounce and depth still need one row per view, so they only cover tracked
    viewers and are labelled that way in the dashboard.
    """
    filters: list = []
    if start is not None:
        filters.append(PageViewEvent.day >= start)
    if end is not None:
        filters.append(PageViewEvent.day < end)
    filters.extend(_event_where(internal_ids))

    person = _person_key()
    counts = (
        select(person.label("person"), func.count().label("views"))
        .where(*filters)
        .group_by(person)
        .subquery()
    )
    row = db.execute(
        select(
            func.count(),
            func.coalesce(func.sum(counts.c.views), 0),
            func.coalesce(func.sum(case((counts.c.views == 1, 1), else_=0)), 0),
            func.coalesce(func.sum(case((counts.c.views.between(2, 4), 1), else_=0)), 0),
            func.coalesce(func.sum(case((counts.c.views.between(5, 9), 1), else_=0)), 0),
            func.coalesce(func.sum(case((counts.c.views >= 10, 1), else_=0)), 0),
        ).select_from(counts)
    ).one()
    viewers, event_views, one, two_four, five_nine, ten_plus = (
        int(value or 0) for value in row
    )

    view_filters: list = []
    if start is not None:
        view_filters.append(PageView.day >= start)
    if end is not None:
        view_filters.append(PageView.day < end)
    view_filters.append(PageView.day_timezone.in_(("UTC", "IST")))
    aggregate_views = int(
        db.scalar(
            select(func.coalesce(func.sum(PageView.count), 0)).where(*view_filters)
        )
        or 0
    )

    visitor_person = func.coalesce(
        cast(Visitor.user_id, String), Visitor.cookie_id, Visitor.visitor_id
    )
    activity_filters: list = []
    if start is not None:
        activity_filters.append(VisitorActivity.day >= start)
    if end is not None:
        activity_filters.append(VisitorActivity.day < end)
    activity_filters.append(VisitorActivity.day_timezone.in_(("UTC", "IST")))
    if internal_ids:
        activity_filters.append(
            or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal_ids))
        )
    visits = int(
        db.scalar(
            select(func.count()).select_from(
                select(visitor_person, VisitorActivity.day)
                .select_from(VisitorActivity)
                .join(Visitor, Visitor.visitor_id == VisitorActivity.visitor_id)
                .where(*activity_filters)
                .group_by(visitor_person, VisitorActivity.day)
                .subquery()
            )
        )
        or 0
    )
    visit_viewers = int(
        db.scalar(
            select(func.count(func.distinct(visitor_person)))
            .select_from(VisitorActivity)
            .join(Visitor, Visitor.visitor_id == VisitorActivity.visitor_id)
            .where(*activity_filters)
        )
        or 0
    )
    devices = max(0, active_devices)
    return {
        "event_views": event_views,
        "visits": visits,
        "pages_per_viewer": round(aggregate_views / devices, 2) if devices else 0.0,
        "pages_per_visit": round(aggregate_views / visits, 2) if visits else 0.0,
        "active_days_per_viewer": (
            round(visits / visit_viewers, 2) if visit_viewers else 0.0
        ),
        "single_page_viewers": one,
        "bounce_rate": round(one / viewers, 4) if viewers else 0.0,
        "viewers_1_page": one,
        "viewers_2_4_pages": two_four,
        "viewers_5_9_pages": five_nine,
        "viewers_10_plus_pages": ten_plus,
    }


@router.get("", response_model=schemas.AdminAnalyticsOut)
def analytics(
    response: Response,
    db: DB,
    _admin: AdminUser,
    period: Literal["day", "week", "month", "all"] = Query(default="day"),
    page_limit: int = Query(default=50, ge=25, le=100),
    include_internal: bool = Query(default=False),
) -> schemas.AdminAnalyticsOut:
    """Return aggregate counts only; visitor identifiers never leave the DB."""
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Vary"] = "Cookie"

    retry = ANALYTICS_LIMITER.check(db, f"admin-analytics:{_admin.username.lower()}")
    if retry is not None:
        raise rate_limited(retry, "Analytics refresh limit reached. Try again shortly.")

    internal = set() if include_internal else internal_user_ids(db)

    now_utc = datetime.now(UTC)
    today = now_utc.astimezone(INDIA_TIMEZONE).date()
    buckets = (
        _all_time_buckets(db, today)
        if period == "all"
        else _buckets(period, today)
    )

    first_view_stmt = select(
        _person_key().label("person"),
        func.min(PageViewEvent.day).label("first_day"),
    ).group_by(_person_key())
    if internal:
        first_view_stmt = first_view_stmt.where(*_event_where(internal))
    first_view = first_view_stmt.subquery()

    series: list[dict] = []
    for start, end, label in buckets:
        start_dt = datetime.combine(start, time.min, tzinfo=INDIA_TIMEZONE).astimezone(UTC).replace(tzinfo=None)
        end_dt = datetime.combine(end, time.min, tzinfo=INDIA_TIMEZONE).astimezone(UTC).replace(tzinfo=None)
        activity_ids = select(VisitorActivity.visitor_id)
        if internal:
            activity_ids = activity_ids.join(
                Visitor, Visitor.visitor_id == VisitorActivity.visitor_id
            ).where(
                or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal))
            )
        activity_ids = activity_ids.where(
            VisitorActivity.day >= start,
            VisitorActivity.day < end,
            VisitorActivity.day_timezone.in_(("UTC", "IST")),
        )
        first_seen_ids = select(Visitor.visitor_id).where(
            Visitor.first_seen >= start_dt,
            Visitor.first_seen < end_dt,
        )
        if internal:
            first_seen_ids = first_seen_ids.where(
                or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal))
            )
        event_ids = select(PageViewEvent.visitor_id).where(
            PageViewEvent.day >= start,
            PageViewEvent.day < end,
            PageViewEvent.visitor_id.is_not(None),
        )
        if internal:
            event_ids = event_ids.where(
                or_(
                    PageViewEvent.user_id.is_(None),
                    PageViewEvent.user_id.not_in(internal),
                )
            )
        active_ids = union(activity_ids, first_seen_ids, event_ids).subquery()
        active = select(func.count()).select_from(active_ids).scalar_subquery()
        new_visitors_stmt = select(func.count(Visitor.visitor_id)).where(
            Visitor.first_seen >= start_dt, Visitor.first_seen < end_dt
        )
        if internal:
            new_visitors_stmt = new_visitors_stmt.where(
                or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal))
            )
        new_visitors = new_visitors_stmt.scalar_subquery()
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
        viewers, new_viewers = _viewers_for(db, start, end, internal, first_view)
        series.append(
            {
                "label": label,
                "unique_visitors": int(unique or 0),
                "new_visitors": int(new or 0),
                "returning_visitors": max(0, int(unique or 0) - int(new or 0)),
                "page_views": int(views or 0),
                "new_users": int(signups or 0),
                "viewers": viewers,
                "new_viewers": new_viewers,
                "returning_viewers": max(0, viewers - new_viewers),
            }
        )

    active_window = max(1, int(get_settings().PRESENCE_ONLINE_WINDOW_SECONDS))
    online_since = _utcnow() - timedelta(seconds=active_window)
    online_person = func.coalesce(
        cast(Visitor.user_id, String), Visitor.cookie_id, Visitor.visitor_id
    )
    # Live presence includes the reader: "Active now" should never hide the
    # person looking at it. Internal exclusion still applies to audience totals.
    online_stmt = (
        select(func.count(func.distinct(online_person)))
        .select_from(Visitor)
        .where(Visitor.last_seen >= online_since)
    )
    online_users_stmt = select(func.count(func.distinct(Visitor.user_id))).where(
        Visitor.last_seen >= online_since,
        Visitor.user_id.is_not(None),
    )
    online = db.scalar(online_stmt) or 0
    online_users = db.scalar(online_users_stmt) or 0

    people_key = func.coalesce(cast(Visitor.user_id, String), Visitor.cookie_id)
    all_time_people_stmt = select(func.count(func.distinct(people_key))).select_from(Visitor)
    if internal:
        all_time_people_stmt = all_time_people_stmt.where(
            or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal))
        )
    all_time_people = db.scalar(all_time_people_stmt) or 0
    all_time_visitors_stmt = select(
        func.count(func.distinct(Visitor.visitor_id))
    ).select_from(Visitor)
    if internal:
        all_time_visitors_stmt = all_time_visitors_stmt.where(
            or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal))
        )
    all_time_visitors = db.scalar(all_time_visitors_stmt) or 0
    all_time_views = db.scalar(select(func.coalesce(func.sum(PageView.count), 0))) or 0
    legacy_devices = db.scalar(
        select(func.count())
        .select_from(Visitor)
        .where(Visitor.user_id.is_(None), Visitor.cookie_id.is_(None))
    ) or 0

    current = series[-1]
    active_start, active_end, _ = buckets[-1]
    active_start_dt = datetime.combine(
        active_start, time.min, tzinfo=INDIA_TIMEZONE
    ).astimezone(UTC).replace(tzinfo=None)
    active_end_dt = datetime.combine(
        active_end, time.min, tzinfo=INDIA_TIMEZONE
    ).astimezone(UTC).replace(tzinfo=None)

    all_time_returning = 0
    all_time_viewers = 0
    all_time_returning_viewers = 0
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
        activity_returners = (
            select(VisitorActivity.visitor_id)
            .join(Visitor, Visitor.visitor_id == VisitorActivity.visitor_id)
            .group_by(VisitorActivity.visitor_id)
            .having(func.count(func.distinct(VisitorActivity.day)) > 1)
        )
        timestamp_returners = select(Visitor.visitor_id).where(
            last_seen_day > first_seen_day
        )
        if internal:
            activity_returners = activity_returners.where(
                or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal))
            )
            timestamp_returners = timestamp_returners.where(
                or_(Visitor.user_id.is_(None), Visitor.user_id.not_in(internal))
            )
        returning_visitors = union(
            activity_returners, timestamp_returners
        ).subquery()
        all_time_returning = db.scalar(
            select(func.count()).select_from(returning_visitors)
        ) or 0

        all_time_viewers = int(
            db.scalar(
                select(func.count(func.distinct(_person_key()))).where(
                    *_event_where(internal)
                )
            )
            or 0
        )
        multi_day = (
            select(_person_key())
            .where(*_event_where(internal))
            .group_by(_person_key())
            .having(func.count(func.distinct(PageViewEvent.day)) > 1)
        )
        all_time_returning_viewers = int(
            db.scalar(select(func.count()).select_from(multi_day.subquery())) or 0
        )
        current = {
            "label": "All time",
            "unique_visitors": int(all_time_visitors),
            "new_visitors": max(0, int(all_time_visitors) - int(all_time_returning)),
            "returning_visitors": int(all_time_returning),
            "page_views": int(all_time_views),
            "new_users": int(db.scalar(select(func.count(User.id))) or 0),
            "viewers": all_time_viewers,
            "new_viewers": max(0, all_time_viewers - all_time_returning_viewers),
            "returning_viewers": all_time_returning_viewers,
        }
        active_start_dt = datetime.min
        active_end_dt = datetime.max

    engagement = _engagement_for(
        db,
        None if period == "all" else active_start,
        None if period == "all" else active_end,
        internal,
        int(current["unique_visitors"]),
    )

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
    event_activity_filters = () if period == "all" else (
        PageViewEvent.day >= active_start,
        PageViewEvent.day < active_end,
    )
    event_ids = select(PageViewEvent.visitor_id).where(
        PageViewEvent.visitor_id.is_not(None), *event_activity_filters
    )
    if internal:
        event_ids = event_ids.where(
            or_(
                PageViewEvent.user_id.is_(None),
                PageViewEvent.user_id.not_in(internal),
            )
        )
    active_visitors = union(
        select(VisitorActivity.visitor_id).where(*active_visitor_filters),
        select(Visitor.visitor_id).where(*first_seen_filters),
        event_ids,
    ).subquery()
    signed_in_stmt = (
        select(func.count(func.distinct(Visitor.user_id)))
        .select_from(Visitor)
        .join(active_visitors, active_visitors.c.visitor_id == Visitor.visitor_id)
        .where(Visitor.user_id.is_not(None))
    )
    if internal:
        signed_in_stmt = signed_in_stmt.where(Visitor.user_id.not_in(internal))
    signed_in_visitors = db.scalar(signed_in_stmt) or 0
    # Count distinct cookie people, not device rows: one person can own several
    # legacy device rows, which is what inflated the old anonymous count.
    anonymous_visitors = db.scalar(
        select(func.count(func.distinct(Visitor.cookie_id)))
        .select_from(Visitor)
        .join(active_visitors, active_visitors.c.visitor_id == Visitor.visitor_id)
        .where(Visitor.user_id.is_(None), Visitor.cookie_id.is_not(None))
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
        "history_note": "Unique visitors and returning totals compare recorded activity with each device's first-seen date. Counts before the cookie cutover are device estimates, so switching devices or networks can count separately. Engagement depth uses one row per page view from the cutover onward, so tracked viewers are people, not devices. Aggregate route views still include every recorded view, including internal ones.",
        "current": current,
        "online_now": int(online),
        "all_time_visitors": int(all_time_visitors),
        "all_time_page_views": int(all_time_views),
        "visitors_who_viewed": int(current["viewers"]),
        "new_viewers": int(current["new_viewers"]),
        "returning_viewers": int(current["returning_viewers"]),
        "all_time_people": int(all_time_people),
        "legacy_devices": int(legacy_devices),
        "active_window_minutes": active_window // 60,
        "include_internal": include_internal,
        **engagement,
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
