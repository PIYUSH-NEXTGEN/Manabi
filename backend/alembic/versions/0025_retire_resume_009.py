"""Retire the Paperless Scholarship brief from the web development resume pack.

The resume pack now has 15 briefs. The scholarship source brief was removed from
the curated pack but is still reused by the hackathon and learning tracks as a
shared base, so its row stays in place. Marking it `removed` only takes it out
of public listings and track counts; any submitted projects linked to it are
untouched.

Downgrade is intentionally a no-op: an admin may have removed this brief
independently, and a schema rollback should not republish it.

Revision ID: 0025_retire_resume_009
Revises: 0024_retire_resume_briefs
Create Date: 2026-11-29
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0025_retire_resume_009"
down_revision: str | None = "0024_retire_resume_briefs"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RETIRED_SOURCE_IDS = ("manabi-web-resume-009",)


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
