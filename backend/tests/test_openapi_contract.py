"""The committed API contract must match what the backend actually serves."""

import json
from pathlib import Path

from app.main import app

DOCS = Path(__file__).resolve().parents[2] / "docs" / "openapi.json"


def test_committed_openapi_contract_matches_the_application():
    committed = json.loads(DOCS.read_text(encoding="utf-8"))
    generated = json.loads(json.dumps(app.openapi()))

    assert generated == committed, (
        "docs/openapi.json is stale. From backend/ run "
        "`python scripts/export_openapi.py`, then from frontend/ run "
        "`npm run gen:api`, and commit both files."
    )
