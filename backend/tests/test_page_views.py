from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.models import PageView, PageViewEvent, Visitor
from app.routers import views

HINTS = {"screen": "1920x1080", "cores": 8, "timezone": "Asia/Kolkata"}


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = factory()
    app.dependency_overrides[get_db] = lambda: session
    yield session
    app.dependency_overrides.clear()
    session.close()


@pytest.fixture
def client(db_session):
    with TestClient(app) as test_client:
        yield test_client


def _record(
    client: TestClient,
    path: str,
    visitor_id: str | None = None,
    hints: dict | None = None,
):
    body = {"path": path, **(hints or {})}
    if visitor_id is not None:
        body["visitor_id"] = visitor_id
    return client.post("/api/views", json=body)


def test_first_view_creates_aggregate_and_event(
    client, db_session: Session, monkeypatch
):
    expected_day = date(2026, 12, 1)
    monkeypatch.setattr(views, "_today_ist", lambda: expected_day)
    res = _record(client, "/problems")
    assert res.status_code == 204
    assert "manabi_vid" in res.headers["set-cookie"]

    rows = db_session.scalars(select(PageView)).all()
    assert len(rows) == 1
    assert rows[0].path == "/problems"
    assert rows[0].day == expected_day
    assert rows[0].day_timezone == "IST"
    assert rows[0].count == 1

    events = db_session.scalars(select(PageViewEvent)).all()
    assert len(events) == 1
    assert events[0].path == "/problems"
    assert events[0].day == expected_day
    assert events[0].visitor_id
    person = db_session.get(Visitor, events[0].visitor_id)
    assert person is not None
    assert person.cookie_id == events[0].visitor_id


def test_repeat_view_increments_aggregate_and_keeps_events(
    client, db_session: Session
):
    _record(client, "/")
    _record(client, "/")
    _record(client, "/")

    rows = db_session.scalars(select(PageView)).all()
    assert len(rows) == 1
    assert rows[0].count == 3
    # One cookie on this client means one person and three view events.
    events = db_session.scalars(select(PageViewEvent)).all()
    assert len(events) == 3
    assert len({event.visitor_id for event in events}) == 1


def test_paths_are_counted_separately(client, db_session: Session):
    _record(client, "/")
    _record(client, "/problems")
    _record(client, "/problems")

    counts = {
        row.path: row.count for row in db_session.scalars(select(PageView)).all()
    }
    assert counts == {"/": 1, "/problems": 2}


def test_body_visitor_id_is_used_when_no_cookie_exists(
    client, db_session: Session
):
    _record(client, "/", visitor_id="visitor-aaaaaaaa")
    event = db_session.scalars(select(PageViewEvent)).one()
    assert event.visitor_id == "visitor-aaaaaaaa"
    person = db_session.get(Visitor, "visitor-aaaaaaaa")
    assert person is not None
    assert person.cookie_id == "visitor-aaaaaaaa"


def test_two_different_devices_are_two_viewers(client, db_session: Session):
    _record(client, "/")
    with TestClient(app, client=("198.51.100.9", 50000)) as other:
        _record(other, "/")

    events = db_session.scalars(select(PageViewEvent)).all()
    assert len(events) == 2
    assert len({event.visitor_id for event in events}) == 2


def test_same_device_without_cookie_is_one_viewer(client, db_session: Session):
    _record(client, "/", visitor_id="visitor-bbbbbbbb", hints=HINTS)
    client.cookies.clear()
    _record(client, "/", visitor_id="visitor-cccccccc", hints=HINTS)

    events = db_session.scalars(select(PageViewEvent)).all()
    assert len(events) == 2
    assert len({event.visitor_id for event in events}) == 1
    assert len(db_session.scalars(select(Visitor)).all()) == 1


def test_path_must_start_with_a_slash(client):
    assert client.post("/api/views", json={"path": "problems"}).status_code == 422
    assert client.post("/api/views", json={"path": ""}).status_code == 422


def test_no_public_read_endpoint(client):
    assert client.get("/api/views").status_code == 405
