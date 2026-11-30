"""Shared test setup.

Test settings are pinned before the application imports so a developer's
``backend/.env`` (which may point at a live Supabase database and a real LLM
provider) cannot leak into the suite. Without this, every TestClient startup
runs Alembic against whatever DATABASE_URL happens to be configured.

The public GET cache is process-wide by design, so tests that mutate the
catalog would otherwise see a payload cached by an earlier test in the same
run. Clear it around every test to keep each one independent.
"""

import os
import tempfile
from pathlib import Path

import pytest

# Set these before ``app`` is imported. Use assignment rather than
# ``setdefault`` so an inherited environment cannot override the test values.
# A temp file (not ``sqlite://``) keeps the engine on a pool that accepts the
# same size/timeout options as the file-backed local database.
_TEST_DATABASE = Path(tempfile.gettempdir()) / "manabi-test-suite.sqlite3"
os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DATABASE.as_posix()}"
os.environ["LLM_PROVIDER"] = "mock"
os.environ["SESSION_SECRET"] = "test-only-session-secret-not-for-production"

from app.services.public_cache import PUBLIC_CACHE  # noqa: E402


@pytest.fixture(autouse=True)
def _clear_public_cache():
    PUBLIC_CACHE.clear()
    yield
    PUBLIC_CACHE.clear()
