"""Private analytics endpoint: IST buckets, audience and community counters."""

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


def test_analytics_includes_audience_and_community_counters(
    client, db_session, admin
):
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

    res = client.get("/api/admin/analytics?period=day&page_limit=25")
    assert res.status_code == 200
    body = res.json()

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


def test_signed_in_counts_accounts_not_device_rows(client, db_session, admin):
    """One person can own several visitor rows (a new IP mints a new key)."""
    now = datetime.now(UTC).replace(tzinfo=None)
    ist_day = datetime.now(UTC).astimezone(INDIA_TIMEZONE).date()
    db_session.add_all(
        [
            Visitor(
                visitor_id="laptop-wifi",
                device_key="laptop-wifi",
                first_seen=now,
                last_seen=now,
                user_id=admin.id,
            ),
            Visitor(
                visitor_id="phone-mobile",
                device_key="phone-mobile",
                first_seen=now,
                last_seen=now,
                user_id=admin.id,
            ),
            VisitorActivity(
                visitor_id="laptop-wifi", day=ist_day, day_timezone="IST"
            ),
            VisitorActivity(
                visitor_id="phone-mobile", day=ist_day, day_timezone="IST"
            ),
        ]
    )
    db_session.commit()

    res = client.get("/api/admin/analytics?period=day&page_limit=25")

    assert res.status_code == 200
    body = res.json()
    assert body["signed_in_visitors"] == 1
    assert body["current"]["unique_visitors"] == 2
    # Both rows belong to the same account, so neither is anonymous.
    assert body["anonymous_visitors"] == 0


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
