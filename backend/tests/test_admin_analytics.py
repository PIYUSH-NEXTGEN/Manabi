"""Private analytics endpoint: IST buckets, people-aware audience, community."""

from datetime import UTC, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import config
from app.db import Base, get_db
from app.deps import get_current_user
from app.main import app
from app.models import (
    VERIFICATION_VERIFIED,
    PageView,
    PageViewEvent,
    Problem,
    ProblemStar,
    Project,
    ProjectReport,
    ProjectStar,
    User,
    Visitor,
    VisitorActivity,
)

INDIA_TIMEZONE = timezone(timedelta(hours=5, minutes=30), "IST")


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("ADMIN_GITHUB_USERNAMES", "octocat")
    config.get_settings.cache_clear()
    yield
    config.get_settings.cache_clear()


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = factory()
    app.dependency_overrides[get_db] = lambda: session
    yield session
    app.dependency_overrides.clear()
    session.close()
    app.dependency_overrides.pop(get_current_user, None)


@pytest.fixture
def admin(db_session):
    user = User(github_id=42, username="octocat", name="Octo")
    db_session.add(user)
    db_session.commit()
    app.dependency_overrides[get_current_user] = lambda: user
    return user


@pytest.fixture
def client(db_session):
    with TestClient(app) as test_client:
        yield test_client


def test_analytics_reports_people_not_device_rows(client, db_session, admin):
    now = datetime.now(UTC).replace(tzinfo=None)
    ist_day = datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()

    member = User(github_id=7, username="helper", created_at=now)
    db_session.add(member)
    db_session.flush()

    db_session.add_all(
        [
            Visitor(
                visitor_id="member-laptop",
                device_key="member-laptop",
                first_seen=now,
                last_seen=now,
                user_id=member.id,
            ),
            Visitor(
                visitor_id="member-phone",
                device_key="member-phone",
                first_seen=now,
                last_seen=now,
                user_id=member.id,
            ),
            VisitorActivity(
                visitor_id="member-laptop", day=ist_day, day_timezone="IST"
            ),
            VisitorActivity(
                visitor_id="member-phone", day=ist_day, day_timezone="IST"
            ),
            Visitor(
                visitor_id="admin-device",
                cookie_id="admin-device",
                first_seen=now,
                last_seen=now,
                user_id=admin.id,
            ),
            VisitorActivity(
                visitor_id="admin-device", day=ist_day, day_timezone="IST"
            ),
            PageViewEvent(
                visitor_id=None,
                user_id=member.id,
                path="/problems",
                created_at=now,
                day=ist_day,
                day_timezone="IST",
            ),
            PageViewEvent(
                visitor_id=None,
                user_id=member.id,
                path="/problems",
                created_at=now,
                day=ist_day,
                day_timezone="IST",
            ),
            PageViewEvent(
                visitor_id="admin-device",
                user_id=admin.id,
                path="/",
                created_at=now,
                day=ist_day,
                day_timezone="IST",
            ),
            PageView(day=ist_day, path="/problems", count=2, day_timezone="IST"),
            PageView(day=ist_day, path="/", count=1, day_timezone="IST"),
        ]
    )
    db_session.commit()

    body = client.get(
        "/api/admin/analytics?period=day&page_limit=25&include_internal=true"
    ).json()

    assert body["current"]["page_views"] == 3
    assert body["current"]["unique_visitors"] == 3  # three device rows
    assert body["current"]["viewers"] == 2  # admin + member
    assert body["visitors_who_viewed"] == 2
    assert body["signed_in_visitors"] == 2
    assert body["all_time_people"] == 2
    assert body["all_time_visitors"] == 3
    assert body["online_now"] == 2
    assert body["include_internal"] is True
    assert body["event_views"] == 3
    assert body["visits"] == 2
    assert body["pages_per_viewer"] == 1.0
    assert body["pages_per_visit"] == 1.5
    assert body["active_days_per_viewer"] == 1.0
    assert body["single_page_viewers"] == 1
    assert body["bounce_rate"] == 0.5
    assert body["viewers_1_page"] == 1
    assert body["viewers_2_4_pages"] == 1
    assert body["viewers_5_9_pages"] == 0
    assert body["viewers_10_plus_pages"] == 0

    default = client.get("/api/admin/analytics?period=day&page_limit=25").json()

    assert default["current"]["viewers"] == 1
    assert default["visitors_who_viewed"] == 1
    assert default["all_time_people"] == 1
    assert default["all_time_visitors"] == 2
    assert default["online_now"] == 2
    assert default["include_internal"] is False
    assert default["event_views"] == 2
    assert default["visits"] == 1
    assert default["pages_per_viewer"] == 1.5
    assert default["pages_per_visit"] == 3.0
    assert default["single_page_viewers"] == 0
    assert default["bounce_rate"] == 0.0


def test_anonymous_cookie_people_count_once_and_legacy_devices_are_separate(
    client, db_session, admin
):
    now = datetime.now(UTC).replace(tzinfo=None)
    ist_day = datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()
    db_session.add_all(
        [
            Visitor(
                visitor_id="cookie-person",
                cookie_id="cookie-person",
                first_seen=now,
                last_seen=now,
            ),
            VisitorActivity(
                visitor_id="cookie-person", day=ist_day, day_timezone="IST"
            ),
            Visitor(visitor_id="legacy-device", first_seen=now, last_seen=now),
            VisitorActivity(
                visitor_id="legacy-device", day=ist_day, day_timezone="IST"
            ),
        ]
    )
    db_session.commit()

    body = client.get(
        "/api/admin/analytics?period=day&page_limit=25&include_internal=true"
    ).json()

    assert body["anonymous_visitors"] == 1
    assert body["signed_in_visitors"] == 0
    assert body["all_time_people"] == 1
    assert body["legacy_devices"] == 1


def test_internal_accounts_are_excluded_by_default(client, db_session, admin):
    now = datetime.now(UTC).replace(tzinfo=None)
    ist_day = datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()
    db_session.add_all(
        [
            Visitor(
                visitor_id="admin-device",
                cookie_id="admin-device",
                first_seen=now,
                last_seen=now,
                user_id=admin.id,
            ),
            VisitorActivity(
                visitor_id="admin-device", day=ist_day, day_timezone="IST"
            ),
            PageViewEvent(
                visitor_id="admin-device",
                user_id=admin.id,
                path="/",
                created_at=now,
                day=ist_day,
                day_timezone="IST",
            ),
        ]
    )
    db_session.commit()

    default = client.get("/api/admin/analytics?period=day&page_limit=25").json()
    assert default["online_now"] == 1
    assert default["current"]["unique_visitors"] == 0
    assert default["current"]["returning_visitors"] == 0
    assert default["visitors_who_viewed"] == 0
    assert default["all_time_people"] == 0

    included = client.get(
        "/api/admin/analytics?period=day&page_limit=25&include_internal=true"
    ).json()
    assert included["online_now"] == 1
    assert included["current"]["unique_visitors"] == 1
    assert included["visitors_who_viewed"] == 1
    assert included["all_time_people"] == 1


def test_event_only_returning_visitor_counts_in_daily_devices(
    client, db_session, admin
):
    now = datetime.now(UTC).replace(tzinfo=None)
    ist_day = datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()
    db_session.add_all(
        [
            Visitor(
                visitor_id="returning-viewer",
                cookie_id="returning-viewer",
                first_seen=now - timedelta(days=2),
                last_seen=now,
            ),
            PageViewEvent(
                visitor_id="returning-viewer",
                path="/problems",
                created_at=now,
                day=ist_day,
                day_timezone="IST",
            ),
            PageView(day=ist_day, path="/problems", count=1, day_timezone="IST"),
        ]
    )
    db_session.commit()

    body = client.get("/api/admin/analytics?period=day&page_limit=25").json()

    assert body["current"]["unique_visitors"] == 1
    assert body["current"]["new_visitors"] == 0
    assert body["current"]["returning_visitors"] == 1
    assert body["current"]["viewers"] == 1
    assert body["visitors_who_viewed"] == 1
    assert body["event_views"] == 1


def test_analytics_includes_community_counters(client, db_session, admin):
    now = datetime.now(UTC).replace(tzinfo=None)
    ist_day = datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()

    member = User(github_id=7, username="helper", created_at=now)
    db_session.add(member)
    db_session.flush()

    problem = Problem(
        title="Flood alert app",
        summary="Predict floods",
        who_affected="Ministry X",
        why_matters="Saves people",
        field="aiml",
        domain="disaster-management",
        difficulty="intermediate",
        est_hours=30,
        tech_tags=["python"],
        datasets=[],
        approaches=[],
        source_name="Smart India Hackathon 2026",
        source_id="SIH26001",
        original_text="verbatim",
    )
    db_session.add(problem)
    db_session.flush()

    project = Project(
        problem_id=problem.id,
        user_id=member.id,
        repo_owner="octocat",
        repo_name="flood-alert",
        repo_url="https://github.com/octocat/flood-alert",
        verification_status=VERIFICATION_VERIFIED,
        created_at=now,
    )
    db_session.add(project)
    db_session.flush()

    db_session.add_all(
        [
            Visitor(
                visitor_id="device-1",
                device_key="device-1",
                first_seen=now,
                last_seen=now,
                user_id=admin.id,
            ),
            VisitorActivity(
                visitor_id="device-1", day=ist_day, day_timezone="IST"
            ),
            PageView(day=ist_day, path="/problems", count=5, day_timezone="IST"),
            PageView(day=ist_day, path="/", count=2, day_timezone="IST"),
            ProjectStar(project_id=project.id, user_id=admin.id),
            ProblemStar(problem_id=problem.id, user_id=admin.id),
            ProjectReport(
                project_id=project.id,
                reporter_user_id=admin.id,
                reason="Broken demo link",
            ),
        ]
    )
    db_session.commit()

    body = client.get(
        "/api/admin/analytics?period=day&page_limit=25&include_internal=true"
    ).json()

    assert body["timezone"] == "Asia/Kolkata"
    assert body["current"]["new_users"] == 2
    assert body["current"]["page_views"] == 7
    assert body["series"][-1]["new_users"] == 2
    assert body["online_users"] == 1
    assert body["signed_in_visitors"] == 1
    assert body["total_users"] == 2
    assert body["new_projects"] == 1
    assert body["all_time_projects"] == 1
    assert body["verified_projects"] == 1
    assert body["pending_projects"] == 0
    assert body["all_time_problems"] == 1
    assert body["all_time_stars"] == 2
    assert body["all_time_reports"] == 1
    assert body["top_pages"][0] == {"path": "/problems", "page_views": 5}


def test_analytics_requires_admin(client, db_session):
    db_session.add(User(github_id=8, username="visitor"))
    db_session.commit()

    res = client.get("/api/admin/analytics?period=day&page_limit=25")
    assert res.status_code == 401


def test_all_time_returning_includes_legacy_visitor_timestamps(
    client, db_session, admin
):
    now = datetime.now(UTC).replace(tzinfo=None)
    today_ist = datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()
    db_session.add_all(
        [
            Visitor(
                visitor_id="legacy-returner",
                first_seen=now - timedelta(days=10),
                last_seen=now,
            ),
            Visitor(
                visitor_id="activity-returner",
                first_seen=now,
                last_seen=now,
            ),
            VisitorActivity(
                visitor_id="activity-returner",
                day=today_ist - timedelta(days=1),
                day_timezone="IST",
            ),
            VisitorActivity(
                visitor_id="activity-returner",
                day=today_ist,
                day_timezone="IST",
            ),
            Visitor(
                visitor_id="same-day-heartbeat",
                first_seen=now,
                last_seen=now + timedelta(minutes=1),
            ),
            VisitorActivity(
                visitor_id="same-day-heartbeat",
                day=today_ist,
                day_timezone="IST",
            ),
        ]
    )
    db_session.commit()

    response = client.get("/api/admin/analytics?period=all&page_limit=25")

    assert response.status_code == 200
    assert response.json()["current"]["returning_visitors"] == 2
