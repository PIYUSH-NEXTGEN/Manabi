from datetime import date, datetime, timezone

from sqlalchemy import CheckConstraint, JSON, Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def as_utc(dt: datetime) -> datetime:
    """SQLite stores naive UTC datetimes; treat any naive value as UTC."""
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


# Review-lifecycle values for Problem.status (§6.2). Public read paths only
# ever surface PUBLISHED rows; everything else lives in the review queue.
STATUS_PUBLISHED = "published"
STATUS_PENDING_REVIEW = "pending_review"
STATUS_REJECTED = "rejected"
STATUS_REMOVED = "removed"

ORIGIN_MANUAL = "manual"

# Project submission verification (§5). Hard GitHub/LLM failures mean a
# submission is rejected at submit time with no row at all; this column tracks
# the lifecycle of stored rows.
VERIFICATION_VERIFIED = "verified"
VERIFICATION_NEEDS_REVIEW = "needs_review"
VERIFICATION_REJECTED = "rejected"
VERIFICATION_STATUSES = (VERIFICATION_VERIFIED, VERIFICATION_NEEDS_REVIEW, VERIFICATION_REJECTED)

OWNERSHIP_OWNER = "owner"
OWNERSHIP_PUSH_ACCESS = "push_access"
OWNERSHIP_CONTRIBUTOR = "contributor"

# Manual track curation (§ board "Browse by goal"): admins label a problem as
# resume / hackathon / learning material. Null = unlabelled (never filtered in).
GOAL_RESUME = "resume"
GOAL_HACKATHON = "hackathon"
GOAL_LEARNING = "learning"
GOAL_VALUES = (GOAL_RESUME, GOAL_HACKATHON, GOAL_LEARNING)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    github_id: Mapped[int] = mapped_column(Integer, unique=True, index=True)
    username: Mapped[str] = mapped_column(String(255), index=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    github_token: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # Copied into the signed session at login and re-checked on every request.
    # Incrementing it invalidates all of the user's outstanding sessions.
    session_version: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0", nullable=False
    )
    signals_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    signals_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    projects: Mapped[list["Project"]] = relationship(back_populates="user")


class Problem(Base):
    __tablename__ = "problems"
    __table_args__ = (
        UniqueConstraint("source_name", "source_id", name="uq_problem_source"),
        # Review/goal values are enforced below the application too: seed
        # scripts, admin actions and future workers all write this table.
        CheckConstraint(
            "status IN ('published', 'pending_review', 'rejected', 'removed')",
            name="ck_problems_status",
        ),
        CheckConstraint(
            "goal IS NULL OR goal IN ('resume', 'hackathon', 'learning')",
            name="ck_problems_goal",
        ),
        CheckConstraint(
            "est_hours >= 1 AND est_hours <= 1000",
            name="ck_problems_est_hours",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    who_affected: Mapped[str] = mapped_column(Text, nullable=False)
    why_matters: Mapped[str] = mapped_column(Text, nullable=False)
    field: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    domain: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    est_hours: Mapped[int] = mapped_column(Integer, nullable=False)
    tech_tags: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    datasets: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    approaches: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    source_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    source_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    ai_fields: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    # Review lifecycle: public read paths only ever surface published rows;
    # origin marks manual curation now that the crawler is gone.
    status: Mapped[str] = mapped_column(String(20), default=STATUS_PUBLISHED, nullable=False)
    origin: Mapped[str] = mapped_column(String(20), default=ORIGIN_MANUAL, nullable=False)
    source_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    edition: Mapped[str | None] = mapped_column(String(100), nullable=True)
    organisation: Mapped[str | None] = mapped_column(String(255), nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    goal: Mapped[str | None] = mapped_column(String(20), nullable=True)
    # Learning-track extras: concepts the builder picks up while finishing the
    # brief. Empty for non-learning (and older learning) rows.
    learning_concepts: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    # Optional curated build guide: an ordered list of phase dicts
    # ({title, summary, steps}). Null = no curated guide; the UI derives a
    # lightweight phase roadmap from `approaches` instead.
    build_guide: Mapped[list | None] = mapped_column(JSON, nullable=True)
    # Hackathon extras (one curated row so far): a role/time-boxed team plan
    # and a pitch script with likely judge questions. Null for non-hackathon
    # rows.
    team_plan: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    pitch_guide: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # Resume-track extras (one curated row so far): scope levels, target
    # roles, resume bullets, interview points, and differentiators. Null
    # for non-resume rows.
    resume_kit: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    creator: Mapped[User | None] = relationship()
    projects: Mapped[list["Project"]] = relationship(back_populates="problem")
    stars: Mapped[list["ProblemStar"]] = relationship(
        back_populates="problem", cascade="all, delete-orphan"
    )


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint("problem_id", "user_id", "repo_owner", "repo_name", name="uq_project_repo"),
        CheckConstraint(
            "verification_status IN ('verified', 'needs_review', 'rejected')",
            name="ck_projects_verification_status",
        ),
        CheckConstraint(
            "ownership_basis IS NULL OR ownership_basis IN ('owner', 'push_access', 'contributor')",
            name="ck_projects_ownership_basis",
        ),
        # One GitHub repo (immutable id) may be submitted by a user at most once
        # across everything; null repo_github_id (legacy rows) is exempt.
        Index(
            "uq_project_repo_github_id_user_id",
            "repo_github_id",
            "user_id",
            unique=True,
            sqlite_where=text("repo_github_id IS NOT NULL"),
            postgresql_where=text("repo_github_id IS NOT NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    problem_id: Mapped[int] = mapped_column(ForeignKey("problems.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    repo_owner: Mapped[str] = mapped_column(String(255), nullable=False)
    repo_name: Mapped[str] = mapped_column(String(255), nullable=False)
    repo_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    open_for_contributors: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    progress_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    progress_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    # --- submission verification (0005) ---
    verification_status: Mapped[str] = mapped_column(
        String(20), default=VERIFICATION_NEEDS_REVIEW, nullable=False, index=True
    )
    ownership_basis: Mapped[str | None] = mapped_column(String(20), nullable=True)
    solution_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    relevance_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    relevance_reason: Mapped[str | None] = mapped_column(String(300), nullable=True)
    relevance_checked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    repo_github_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    repo_created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    demo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    reflection: Mapped[str | None] = mapped_column(Text, nullable=True)

    problem: Mapped[Problem] = relationship(back_populates="projects")
    user: Mapped[User] = relationship(back_populates="projects")
    reports: Mapped[list["ProjectReport"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    stars: Mapped[list["ProjectStar"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )


class ProjectReport(Base):
    __tablename__ = "project_reports"
    __table_args__ = (UniqueConstraint("project_id", "reporter_user_id", name="uq_project_report_project_reporter"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reporter_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    reason: Mapped[str] = mapped_column(String(300), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    project: Mapped[Project] = relationship(back_populates="reports")


class ProjectStar(Base):
    """A star on a submitted project. One per (project, user) pair."""

    __tablename__ = "project_stars"
    __table_args__ = (UniqueConstraint("project_id", "user_id", name="uq_project_star_project_user"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    project: Mapped[Project] = relationship(back_populates="stars")


class ProblemStar(Base):
    """A star on a problem brief. One per (problem, user) pair."""

    __tablename__ = "problem_stars"
    __table_args__ = (UniqueConstraint("problem_id", "user_id", name="uq_problem_star_problem_user"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    problem_id: Mapped[int] = mapped_column(
        ForeignKey("problems.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    problem: Mapped[Problem] = relationship(back_populates="stars")


class RateLimitHit(Base):
    """One recorded rate-limit hit. Sliding-window limiters count these rows,
    so the counters live in the DB and survive restarts and multi-worker
    deploys (every worker counts the same table)."""

    __tablename__ = "rate_limit_hits"
    __table_args__ = (
        Index("ix_rate_limit_hits_bucket_key_created", "bucket", "key", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bucket: Mapped[str] = mapped_column(String(64), nullable=False)
    key: Mapped[str] = mapped_column(String(191), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)


class Visitor(Base):
    """One person seen by presence or page views.

    Identity is the raw id from the signed first-party cookie (`cookie_id`).
    Rows written before cookies existed have `cookie_id = NULL`; they are kept
    as legacy devices. `device_key` is the salted fallback used when the cookie
    is missing (private mode or cleared site data), so the same device is not
    counted again. `last_seen` decides whether a person is online; a signed-in
    person is keyed by `user_id` so several devices collapse into one account.
    """

    __tablename__ = "visitors"

    visitor_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    device_key: Mapped[str | None] = mapped_column(
        String(64), nullable=True, unique=True, index=True
    )
    # Raw (unsigned) id from the signed first-party cookie. NULL on rows written
    # before the cookie scheme; those stay as legacy devices.
    cookie_id: Mapped[str | None] = mapped_column(
        String(64), nullable=True, unique=True, index=True
    )
    country: Mapped[str | None] = mapped_column(String(2), nullable=True)
    first_seen: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    last_seen: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, nullable=False, index=True
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )


class VisitorActivity(Base):
    """One privacy-preserving activity marker per visitor and day/timezone."""

    __tablename__ = "visitor_activity"
    __table_args__ = (
        UniqueConstraint(
            "visitor_id", "day", "day_timezone",
            name="uq_visitor_activity_visitor_day_timezone",
        ),
        Index("ix_visitor_activity_day", "day"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    visitor_id: Mapped[str] = mapped_column(
        ForeignKey("visitors.visitor_id", ondelete="CASCADE"), nullable=False
    )
    day: Mapped[date] = mapped_column(Date, nullable=False)
    day_timezone: Mapped[str] = mapped_column(
        String(3), nullable=False, default="UTC", server_default="UTC"
    )


class PageView(Base):
    """Aggregate page views: one row per route path per calendar day.

    No visitor id, IP, cookie or account data is stored, only the running
    count for a path. The private admin analytics endpoint reads aggregate
    counts; it never associates a view with a visitor or account. New rows use
    IST calendar days; legacy rows retain their original UTC grouping.
    """

    __tablename__ = "page_views"
    __table_args__ = (
        UniqueConstraint("day", "path", "day_timezone", name="uq_page_views_day_path_timezone"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    day: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    path: Mapped[str] = mapped_column(String(255), nullable=False)
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    day_timezone: Mapped[str] = mapped_column(
        String(3), nullable=False, default="UTC", server_default="UTC"
    )


class PageViewEvent(Base):
    """One row per recorded page view, for people-aware analytics.

    The aggregate `page_views` table stays the source of total counts (including
    legacy history). This table starts at the cookie cutover and carries the
    resolved person id and account id so the dashboard can report distinct
    viewers instead of device rows. It is never exposed per person.
    """

    __tablename__ = "page_view_events"
    __table_args__ = (
        Index("ix_page_view_events_day_path", "day", "path"),
        Index("ix_page_view_events_visitor_day", "visitor_id", "day"),
        Index("ix_page_view_events_user_day", "user_id", "day"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    visitor_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    path: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    day: Mapped[date] = mapped_column(Date, nullable=False)
    day_timezone: Mapped[str] = mapped_column(
        String(3), nullable=False, default="UTC", server_default="UTC"
    )
    country: Mapped[str | None] = mapped_column(String(2), nullable=True)
