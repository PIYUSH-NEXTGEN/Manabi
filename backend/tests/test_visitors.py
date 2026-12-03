from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app import config
from app.db import Base, get_db
from app.deps import get_optional_user
from app.main import app
from app.models import User, Visitor
from app.routers import visitors
from app.routers.visitors import _utcnow

WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
MAC = "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/605.1.15"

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


def _heartbeat(
    client: TestClient,
    visitor_id: str,
    *,
    user_agent: str = WINDOWS,
    language: str = "en-US",
    hints: dict | None = HINTS,
    forwarded_for: str | None = None,
    cf_connecting_ip: str | None = None,
    proxy_secret: str | None = None,
):
    headers = {"user-agent": user_agent, "accept-language": language}
    if forwarded_for is not None:
        headers["x-forwarded-for"] = forwarded_for
    if cf_connecting_ip is not None:
        headers["cf-connecting-ip"] = cf_connecting_ip
    if proxy_secret is not None:
        headers["x-manabi-proxy"] = proxy_secret
    return client.post(
        "/api/visitors/heartbeat",
        json={"visitor_id": visitor_id, **(hints if hints is not None else {})},
        headers=headers,
    )


def _cookie(client: TestClient) -> str | None:
    return client.cookies.get("manabi_vid")


def test_first_heartbeat_counts_one_and_sets_cookie(client, db_session: Session):
    res = _heartbeat(client, "visitor-aaaaaaaa")
    assert res.status_code == 200
    assert res.json() == {"online": 1, "total": 1}

    assert "manabi_vid" in res.headers["set-cookie"]
    assert "HttpOnly" in res.headers["set-cookie"]
    assert _cookie(client) is not None

    row = db_session.scalars(select(Visitor)).one()
    assert row.cookie_id == row.visitor_id
    assert row.first_seen == row.last_seen
    # New rows are cookie people with a salted device key as a storage-less
    # fallback.
    assert row.device_key is not None


def test_repeat_heartbeat_updates_last_seen_without_new_row(client, db_session: Session):
    _heartbeat(client, "visitor-cccccccc")
    row = db_session.scalars(select(Visitor)).one()
    original_first_seen = row.first_seen

    assert _heartbeat(client, "visitor-cccccccc").json() == {
        "online": 1,
        "total": 1,
    }

    db_session.expire_all()
    refreshed = db_session.scalars(select(Visitor)).one()
    assert refreshed.first_seen == original_first_seen
    assert refreshed.last_seen >= original_first_seen


def test_clearing_cookie_but_keeping_legacy_id_adopts_same_person(client, db_session: Session):
    assert _heartbeat(client, "visitor-bbbbbbbb").json() == {
        "online": 1,
        "total": 1,
    }
    client.cookies.clear()
    assert _heartbeat(client, "visitor-bbbbbbbb").json() == {
        "online": 1,
        "total": 1,
    }
    assert len(db_session.scalars(select(Visitor)).all()) == 1


def test_clearing_cookie_and_id_creates_a_new_person(client):
    assert _heartbeat(client, "visitor-dddddddd").json() == {
        "online": 1,
        "total": 1,
    }
    client.cookies.clear()
    other = _heartbeat(
        client,
        "visitor-eeeeeeee",
        user_agent=MAC,
        hints={"screen": "2560x1440", "cores": 10, "timezone": "Europe/Paris"},
    )
    assert other.json() == {"online": 2, "total": 2}


def test_clearing_cookie_and_id_on_the_same_device_keeps_one_person(client):
    """Incognito or cleared site data must not add a visitor for this device."""
    assert _heartbeat(client, "visitor-rrrrrrrr").json() == {
        "online": 1,
        "total": 1,
    }
    client.cookies.clear()
    again = _heartbeat(client, "visitor-ssssssss")
    assert again.json() == {"online": 1, "total": 1}


def test_cached_frontend_without_hints_does_not_write_a_device_key(
    client, db_session: Session
):
    """An old cached bundle sends no hints; it must not claim a bogus key."""
    assert _heartbeat(client, "visitor-vvvvvvvv", hints=None).json() == {
        "online": 1,
        "total": 1,
    }
    row = db_session.scalars(select(Visitor)).one()
    assert row.device_key is None

    # A current tab with hints adopts the same cookie row instead of adding one.
    assert _heartbeat(client, "visitor-vvvvvvvv").json() == {
        "online": 1,
        "total": 1,
    }
    db_session.expire_all()
    row = db_session.scalars(select(Visitor)).one()
    assert row.device_key is not None


def test_current_key_replaces_a_stale_key_and_merges_the_private_row(
    db_session: Session,
):
    """A pre-fix row may hold a key derived without hints; the live key wins."""
    with TestClient(app, client=("203.0.113.7", 50000)) as normal:
        assert _heartbeat(normal, "visitor-wwwwwwww").json() == {
            "online": 1,
            "total": 1,
        }
    row = db_session.scalars(select(Visitor)).one()
    row.device_key = "s" * 40
    db_session.commit()

    with TestClient(app, client=("203.0.113.7", 50000)) as private:
        assert _heartbeat(private, "visitor-xxxxxxxx").json() == {
            "online": 2,
            "total": 2,
        }
    db_session.expire_all()
    rows = db_session.scalars(select(Visitor)).all()
    assert len(rows) == 2
    live_key = next(
        current.device_key
        for current in rows
        if current.cookie_id == "visitor-xxxxxxxx"
    )
    assert live_key != "s" * 40

    # The normal tab checks in: its cookie row wins, folds the private row in,
    # and adopts the live key so the next private session matches it.
    with TestClient(app, client=("203.0.113.7", 50000)) as normal:
        assert _heartbeat(normal, "visitor-wwwwwwww").json() == {
            "online": 1,
            "total": 1,
        }
    db_session.expire_all()
    rows = db_session.scalars(select(Visitor)).all()
    assert len(rows) == 1
    assert rows[0].device_key == live_key

    with TestClient(app, client=("203.0.113.7", 50000)) as private:
        assert _heartbeat(private, "visitor-yyyyyyyy").json() == {
            "online": 1,
            "total": 1,
        }
    db_session.expire_all()
    assert len(db_session.scalars(select(Visitor)).all()) == 1


def test_one_account_on_two_devices_counts_once_online(db_session):
    user = User(github_id=4242, username="two-devices")
    db_session.add(user)
    db_session.commit()
    app.dependency_overrides[get_optional_user] = lambda: user
    try:
        with TestClient(app, client=("203.0.113.7", 50000)) as laptop:
            assert _heartbeat(laptop, "visitor-tttttttt").json() == {
                "online": 1,
                "total": 1,
            }
        with TestClient(app, client=("198.51.100.9", 50000)) as phone:
            assert _heartbeat(phone, "visitor-uuuuuuuu").json() == {
                "online": 1,
                "total": 2,
            }
    finally:
        app.dependency_overrides.pop(get_optional_user, None)


def test_legacy_row_is_adopted_instead_of_duplicated(client, db_session: Session):
    legacy = Visitor(
        visitor_id="visitor-legacy01",
        first_seen=_utcnow() - timedelta(days=3),
        last_seen=_utcnow() - timedelta(days=3),
    )
    db_session.add(legacy)
    db_session.commit()

    assert _heartbeat(client, "visitor-legacy01").json() == {
        "online": 1,
        "total": 1,
    }

    db_session.expire_all()
    row = db_session.get(Visitor, "visitor-legacy01")
    assert row is not None
    assert row.cookie_id == "visitor-legacy01"
    # Adopting keeps the original row (and its first_seen) instead of adding.
    assert row.first_seen <= _utcnow() - timedelta(days=2)


def test_stale_person_stays_in_total_but_not_online(client, db_session: Session):
    stale = Visitor(
        visitor_id="visitor-gggggggg",
        cookie_id="visitor-gggggggg",
        first_seen=_utcnow() - timedelta(hours=2),
        last_seen=_utcnow() - timedelta(hours=2),
    )
    db_session.add(stale)
    db_session.commit()

    res = _heartbeat(client, "visitor-hhhhhhhh")
    assert res.status_code == 200
    assert res.json() == {"online": 1, "total": 2}


def test_legacy_anonymous_devices_count_online_and_in_the_public_total(
    db_session: Session,
):
    """Legacy rows have no cookie or account, but they are still people online."""
    db_session.add_all(
        [
            Visitor(visitor_id="legacy-device-1"),
            Visitor(visitor_id="legacy-device-2"),
        ]
    )
    db_session.commit()
    totals = visitors._totals(db_session, _utcnow())
    assert totals.online == 2
    assert totals.total == 2


def test_invalid_visitor_id_is_rejected(client):
    assert _heartbeat(client, "short").status_code == 422
    assert _heartbeat(client, "bad id with spaces").status_code == 422


def test_invalid_device_hints_are_rejected(client):
    bad_screen = _heartbeat(
        client, "visitor-iiiiiiii", hints={"screen": "wide", "cores": 8}
    )
    assert bad_screen.status_code == 422
    too_many_cores = _heartbeat(
        client, "visitor-jjjjjjjj", hints={"screen": "1920x1080", "cores": 9999}
    )
    assert too_many_cores.status_code == 422


def test_forwarded_headers_do_not_change_identity(client):
    """Only the cookie or legacy id identifies a person, never a header."""
    first = _heartbeat(
        client, "visitor-kkkkkkkk", forwarded_for="203.0.113.7, 10.0.0.4"
    )
    assert first.json() == {"online": 1, "total": 1}

    again = _heartbeat(
        client,
        "visitor-kkkkkkkk",
        forwarded_for="198.51.100.9",
        cf_connecting_ip="192.0.2.5",
    )
    assert again.json() == {"online": 1, "total": 1}


def test_distinct_legacy_ids_are_distinct_people(db_session):
    with TestClient(app, client=("203.0.113.7", 50000)) as first_client:
        assert _heartbeat(first_client, "visitor-oooooooo").json() == {
            "online": 1,
            "total": 1,
        }

    with TestClient(app, client=("198.51.100.9", 50000)) as other_client:
        assert _heartbeat(other_client, "visitor-pppppppp").json() == {
            "online": 2,
            "total": 2,
        }


def test_unparseable_forwarded_address_is_ignored(client):
    res = _heartbeat(client, "visitor-nnnnnnnn", forwarded_for="not-an-address")
    assert res.status_code == 200
    assert res.json() == {"online": 1, "total": 1}


def test_proxy_secret_lets_the_real_client_ip_reach_the_limiter(
    client, db_session, monkeypatch
):
    seen: list[str] = []

    def capture(_db, key: str):
        seen.append(key)
        return None

    monkeypatch.setenv("PROXY_SHARED_SECRET", "proxy-secret")
    config.get_settings.cache_clear()
    monkeypatch.setattr(visitors.IP_LIMITER, "check", capture)
    try:
        _heartbeat(
            client,
            "visitor-qqqqqqqq",
            proxy_secret="proxy-secret",
            cf_connecting_ip="203.0.113.7",
        )
    finally:
        config.get_settings.cache_clear()

    assert "presence-ip:203.0.113.7" in seen
