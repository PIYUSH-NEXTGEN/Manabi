from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

Difficulty = Literal["beginner", "intermediate", "advanced"]
FieldEnum = Literal["web-dev", "aiml"]
DomainEnum = Literal[
    "healthcare", "education", "agriculture", "fintech", "climate", "governance",
    "transport", "disaster-management", "industry", "social-impact", "developer-tools", "cybersecurity", "computer-vision", "iot-embedded", "distributed-systems", "ml", "devops-cloud", "nlp-llm", "cloud", "blockchain", "web3", "databases", "systems", "other",
]
GoalEnum = Literal["resume", "hackathon", "learning"]


MAX_TITLE = 300
MAX_SOURCE_NAME = 255  # matches problems.source_name's String(255)
MAX_SUMMARY = 8000
MAX_SHORT = 2000
MAX_TAG = 40
MAX_DATASET_URL = 500

_problem_tag_item = Annotated[str, Field(min_length=1, max_length=MAX_TAG)]


class BuildGuidePhase(BaseModel):
    """One phase of a curated build guide (stack-agnostic roadmap)."""

    title: str = Field(min_length=1, max_length=200)
    summary: str = Field(default="", max_length=2000)
    steps: list[Annotated[str, Field(min_length=1, max_length=600)]] = Field(
        default_factory=list, max_length=12
    )


class TeamRole(BaseModel):
    """One person's job on a hackathon team."""

    role: str = Field(min_length=1, max_length=120)
    covers: str = Field(default="", max_length=2000)


class TeamPlan(BaseModel):
    note: str = Field(default="", max_length=2000)
    roles: list[TeamRole] = Field(default_factory=list, max_length=6)
    milestones: list[Annotated[str, Field(min_length=1, max_length=600)]] = (
        Field(default_factory=list, max_length=8)
    )


class PitchBeat(BaseModel):
    """One spoken part of the pitch, in order."""

    heading: str = Field(min_length=1, max_length=120)
    text: str = Field(default="", max_length=3000)


class JudgeQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=600)
    answer: str = Field(default="", max_length=3000)


class PitchGuide(BaseModel):
    one_liner: str = Field(default="", max_length=600)
    beats: list[PitchBeat] = Field(default_factory=list, max_length=8)
    judge_questions: list[JudgeQuestion] = Field(default_factory=list, max_length=8)


class ScopeLevel(BaseModel):
    """MVP vs standout bar for a resume-track brief."""

    level: str = Field(min_length=1, max_length=120)
    text: str = Field(default="", max_length=3000)
    checks: list[Annotated[str, Field(min_length=1, max_length=600)]] = (
        Field(default_factory=list, max_length=10)
    )


class TargetRole(BaseModel):
    """Which job title this project signals, and how."""

    role: str = Field(min_length=1, max_length=120)
    how_it_helps: str = Field(default="", max_length=2000)


class ResumeBullet(BaseModel):
    """Bullet template for a CV, with a filled example."""

    bullet: str = Field(min_length=1, max_length=800)
    example: str = Field(default="", max_length=800)


class InterviewPoint(BaseModel):
    question: str = Field(min_length=1, max_length=600)
    answer: str = Field(default="", max_length=3000)


class ResumeKit(BaseModel):
    scope_levels: list[ScopeLevel] = Field(default_factory=list, max_length=2)
    target_roles: list[TargetRole] = Field(default_factory=list, max_length=6)
    resume_bullets: list[ResumeBullet] = Field(default_factory=list, max_length=6)
    interview_points: list[InterviewPoint] = Field(
        default_factory=list, max_length=8
    )
    differentiators: list[Annotated[str, Field(min_length=1, max_length=600)]] = (
        Field(default_factory=list, max_length=6)
    )


class ProblemCard(BaseModel):
    title: str = Field(min_length=1, max_length=MAX_TITLE)
    summary: str = Field(min_length=1, max_length=MAX_SUMMARY)
    who_affected: str = Field(min_length=1, max_length=MAX_SHORT)
    why_matters: str = Field(min_length=1, max_length=MAX_SHORT)
    field: FieldEnum
    domain: DomainEnum
    difficulty: Difficulty
    est_hours: int = Field(ge=1, le=1000)
    tech_tags: list[_problem_tag_item] = Field(max_length=25)
    datasets: list[dict] = Field(max_length=15)
    approaches: list[Annotated[str, Field(min_length=1, max_length=800)]] = Field(max_length=8)
    source_name: str = Field(min_length=1, max_length=MAX_SOURCE_NAME)
    source_id: str | None = Field(default=None, max_length=100)
    source_url: str | None = Field(default=None, max_length=MAX_DATASET_URL)
    source_note: str | None = Field(default=None, max_length=MAX_TITLE)


class ProblemSummary(BaseModel):
    """Card-sized projection for list endpoints.

    `summary` is shortened to whole sentences that fit a card (the detail
    endpoint keeps the full brief). The board and the home carousel only render
    these fields; the curated build guide, datasets and pitch/resume material
    belong to the detail response. Shipping them per card made a 24-item list
    116 KB.
    """

    id: int
    title: str
    summary: str
    field: FieldEnum
    domain: DomainEnum
    difficulty: Difficulty
    est_hours: int
    tech_tags: list[_problem_tag_item]
    source_name: str
    project_count: int
    completed_count: int = 0
    # stars: total count is public; starred_by_me needs a logged-in viewer
    # (False for anonymous requests)
    star_count: int = 0
    starred_by_me: bool = False
    goal: GoalEnum | None = None


class ProblemOut(ProblemSummary):
    """Full brief, including the sections only the detail page renders."""

    who_affected: str
    why_matters: str
    ai_fields: list[str]
    origin: str = "manual"
    source_year: int | None = None
    edition: str | None = None
    organisation: str | None = None
    deadline: date | None = None
    source_id: str | None = None
    source_url: str | None = None
    source_note: str | None = None
    learning_concepts: list[str] = []
    datasets: list[dict] = []
    approaches: list[str] = []
    build_guide: list[BuildGuidePhase] | None = None
    team_plan: TeamPlan | None = None
    pitch_guide: PitchGuide | None = None
    resume_kit: ResumeKit | None = None


class ProjectCreate(BaseModel):
    repo_url: str
    solution_summary: str | None = Field(default=None, max_length=400)
    demo_url: str | None = Field(default=None, max_length=500)
    open_for_contributors: bool = False


class ProjectPatch(BaseModel):
    """PATCH /api/projects/{id}: the repo link itself is immutable (§7.2)."""

    solution_summary: str | None = Field(default=None, max_length=400)
    open_for_contributors: bool | None = None
    demo_url: str | None = Field(default=None, max_length=500)


class HeatmapDay(BaseModel):
    """One day of public GitHub push activity (UTC date)."""

    date: str  # YYYY-MM-DD
    count: int


class HeatmapOut(BaseModel):
    days: list[HeatmapDay]
    total: int
    window_days: int


class ReportIn(BaseModel):
    reason: str = Field(min_length=1, max_length=300)


class AdminSubmissionOut(BaseModel):
    id: int
    problem_id: int
    problem_title: str
    repo_url: str
    repo_owner: str
    repo_name: str
    submitter: str
    submitter_avatar_url: str | None = None
    verification_status: str
    ownership_basis: str | None = None
    relevance_score: float | None = None
    relevance_reason: str | None = None
    solution_summary: str | None = None
    review_note: str | None = None
    demo_url: str | None = None
    reflection: str | None = None
    open_for_contributors: bool
    report_count: int = 0
    created_at: datetime
    completed_at: datetime | None = None


class AdminSubmissionsOut(BaseModel):
    items: list[AdminSubmissionOut]
    total: int


class AdminSubmissionActionOut(BaseModel):
    ok: bool
    project_id: int
    verification_status: str


class Progress(BaseModel):
    status: Literal["not_started", "active", "stale"]
    commit_count: int
    last_commit_at: str | None
    has_readme: bool
    recent_commits: list[dict]
    open_issues: list[dict]


class ProjectOut(BaseModel):
    id: int
    problem_id: int
    problem_title: str
    repo_url: str
    repo_owner: str
    repo_name: str
    open_for_contributors: bool
    owner: dict
    progress: Progress | None
    progress_updated_at: datetime | None
    verification_status: str = "needs_review"
    solution_summary: str | None = None
    completed_at: datetime | None = None
    demo_url: str | None = None
    reflection: str | None = None
    # stars: total count is public; starred_by_me needs a logged-in viewer
    # (False for anonymous requests)
    star_count: int = 0
    starred_by_me: bool = False
    # owner/admin-only fields: never shown to anonymous viewers or other users
    relevance_reason: str | None = None
    # True when the AI reviewer was unavailable and the offline keyword check
    # produced the outcome; the UI explains the fallback to the owner.
    relevance_offline: bool = False
    ownership_basis: str | None = None
    review_note: str | None = None


class ProblemDetail(ProblemOut):
    original_text: str
    projects: list[ProjectOut]
    display_policy: Literal["summary_only", "summary_plus_excerpt"] = "summary_plus_excerpt"


class ProblemIn(ProblemCard):
    """POST /api/problems body: the ProblemCard contract above, plus optional
    ai_fields (a curated ingest may mark which fields the AI authored)."""

    ai_fields: list[str] = []


class RecommendationItem(BaseModel):
    problem: ProblemOut
    score: int
    reasons: list[str]


class RecommendationsOut(BaseModel):
    items: list[RecommendationItem]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=1000)


class ChatPageContext(BaseModel):
    problem_id: int | None = Field(default=None, ge=1)


class ChatIn(BaseModel):
    messages: list[ChatMessage] = Field(max_length=12, min_length=1)
    page_context: ChatPageContext | None = None


class ChatProblemItem(BaseModel):
    id: int
    title: str
    field: FieldEnum
    difficulty: Difficulty


class ChatOut(BaseModel):
    reply: str
    problems: list[ChatProblemItem]


class Facet(BaseModel):
    value: str
    count: int
    last_updated: datetime | None = None


class FacetsOut(BaseModel):
    fields: list[Facet]
    domains: list[Facet]
    difficulties: list[Facet]
    goals: list[Facet]
    tech_tags: list[Facet]
    sources: list[Facet]


class StatsOut(BaseModel):
    problems: int
    sources: int
    fields: int
    projects: int


class HeartbeatIn(BaseModel):
    """Presence heartbeat.

    `visitor_id` is the browser's old localStorage id: still accepted so an
    existing row can be adopted instead of double-counted, but no longer used
    as the identity. The three device hints are coarse and version-free; they
    only separate devices that share one IP address, and the server hashes
    them together with the request's IP and User-Agent.
    """

    visitor_id: str = Field(
        min_length=16, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )
    screen: str | None = Field(
        default=None, max_length=11, pattern=r"^\d{2,5}x\d{2,5}$"
    )
    cores: int | None = Field(default=None, ge=0, le=256)
    timezone: str | None = Field(
        default=None, max_length=64, pattern=r"^[A-Za-z0-9_+\-/]+$"
    )


class PresenceOut(BaseModel):
    online: int
    total: int


class AdminAnalyticsBucket(BaseModel):
    label: str
    unique_visitors: int
    new_visitors: int
    returning_visitors: int
    page_views: int
    new_users: int
    # People-aware counts from page_view_events (zero before the cookie cutover).
    viewers: int = 0
    new_viewers: int = 0
    returning_viewers: int = 0


class AdminAnalyticsPage(BaseModel):
    path: str
    page_views: int


class AdminAnalyticsOut(BaseModel):
    period: Literal["day", "week", "month", "all"]
    timezone: str
    history_note: str
    current: AdminAnalyticsBucket
    online_now: int
    all_time_visitors: int
    all_time_page_views: int
    series: list[AdminAnalyticsBucket]
    top_pages: list[AdminAnalyticsPage]
    top_pages_total: int

    # People-aware counters. `visitors_who_viewed` is always <= page_views.
    visitors_who_viewed: int = 0
    new_viewers: int = 0
    returning_viewers: int = 0
    all_time_people: int = 0
    legacy_devices: int = 0
    active_window_minutes: int = 5
    include_internal: bool = False

    # Engagement for the selected period. Page and visit totals use all recorded
    # history; bounce and depth use per-view events from the cookie cutover. A
    # visit is one active device on one IST day.
    event_views: int = 0
    visits: int = 0
    pages_per_viewer: float = 0
    pages_per_visit: float = 0
    active_days_per_viewer: float = 0
    single_page_viewers: int = 0
    bounce_rate: float = 0
    viewers_1_page: int = 0
    viewers_2_4_pages: int = 0
    viewers_5_9_pages: int = 0
    viewers_10_plus_pages: int = 0

    # Community and audience counters, all derived from the same database.
    online_users: int
    signed_in_visitors: int
    anonymous_visitors: int
    problem_page_views: int
    project_page_views: int
    other_page_views: int
    total_users: int
    new_projects: int
    all_time_projects: int
    verified_projects: int
    pending_projects: int
    rejected_projects: int
    open_contributor_projects: int
    completed_projects: int
    all_time_problems: int
    all_time_stars: int
    all_time_reports: int


class PageViewIn(BaseModel):
    """Route path to count.

    `visitor_id` is optional: the server prefers the signed cookie, then the
    device key derived from the request and these hints, then this legacy
    localStorage id, then mints one. The resolved id is stored on the per-view
    event, never exposed.
    """

    path: str = Field(min_length=1, max_length=255, pattern=r"^/")
    visitor_id: str | None = Field(
        default=None, min_length=16, max_length=64, pattern=r"^[A-Za-z0-9_-]+$"
    )
    screen: str | None = Field(
        default=None, max_length=11, pattern=r"^\d{2,5}x\d{2,5}$"
    )
    cores: int | None = Field(default=None, ge=0, le=256)
    timezone: str | None = Field(
        default=None, max_length=64, pattern=r"^[A-Za-z0-9_+\-/]+$"
    )


class ProblemsListOut(BaseModel):
    items: list[ProblemSummary]
    total: int


class ClientErrorIn(BaseModel):
    """A bounded browser failure report. Free text is truncated server-side."""

    event: Literal["error", "unhandledrejection", "react_error_boundary"] = "error"
    message: str = Field(default="", max_length=1000)
    error_name: str | None = Field(default=None, max_length=100)
    stack: str | None = Field(default=None, max_length=4000)
    component_stack: str | None = Field(default=None, max_length=4000)
    route: str | None = Field(default=None, max_length=300)
    app_version: str | None = Field(default=None, max_length=100)
    backend_request_id: str | None = Field(default=None, max_length=64)


class AdminGoalSetIn(BaseModel):
    goal: GoalEnum | None = None


class AdminGoalOut(BaseModel):
    ok: bool
    problem_id: int
    goal: GoalEnum | None = None


