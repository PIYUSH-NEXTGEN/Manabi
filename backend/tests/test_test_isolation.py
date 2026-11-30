"""The test suite must never depend on a developer's .env or a live database."""

from types import SimpleNamespace

import pytest

from app.config import get_settings
from app.main import guard_test_database


def test_suite_runs_with_sqlite_and_the_mock_llm():
    settings = get_settings()

    assert settings.APP_ENV == "test"
    assert settings.DATABASE_URL.startswith("sqlite")
    assert settings.LLM_PROVIDER == "mock"


def test_startup_guard_rejects_a_postgres_database_in_test_mode():
    settings = SimpleNamespace(
        APP_ENV="test",
        DATABASE_URL="postgresql://user:pass@db.example/manabi",
    )

    with pytest.raises(RuntimeError, match="SQLite"):
        guard_test_database(settings)


def test_startup_guard_leaves_development_and_production_alone():
    for app_env in ("development", "production"):
        guard_test_database(
            SimpleNamespace(
                APP_ENV=app_env,
                DATABASE_URL="postgresql://user:pass@db.example/manabi",
            )
        )
