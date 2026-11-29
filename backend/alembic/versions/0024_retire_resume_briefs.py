"""Retire four briefs from the web development resume pack.

The resume pack now has 16 briefs. These four source briefs were removed from
the curated pack but are still reused by the hackathon and learning tracks as
shared bases, so their rows stay in place. Marking them `removed` only takes
them out of public listings and track counts; any submitted projects linked to
them are untouched.

Downgrade is intentionally a no-op: an admin may have removed one of these
briefs independently, and a schema rollback should not republish it.

Revision ID: 0024_retire_resume_briefs
Revises: 0023_visitors_ist
Create Date: 2026-11-29
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0024_retire_resume_briefs"
down_revision: str | None = "0023_visitors_ist"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RETIRED_SOURCE_IDS = (
    "manabi-web-resume-003",
    "manabi-web-resume-011",
    "manabi-web-resume-019",
    "manabi-web-resume-020",
)


def upgrade() -> None:
    bind = op.get_bind()
    if not sa.inspect(bind).has_table("problems"):
        return
    statement = sa.text(
        "UPDATE problems SET status = 'removed' WHERE source_id = :source_id"
    )
    for source_id in RETIRED_SOURCE_IDS:
        bind.execute(statement, {"source_id": source_id})


def downgrade() -> None:
    pass
