"""Retire two briefs from the Web Dev resume track only.

Explain Your Diff Git Hook and Screen Recorder with Auto-Zoom stay available on
the hackathon and learning tracks. Only their resume rows are marked `removed`
so they leave the resume listing and counts.

Downgrade is intentionally a no-op: an admin may have removed one of these
briefs independently, and a schema rollback should not republish it.

Revision ID: 0031_retire_web_resume_021_023
Revises: 0030_retire_removed_briefs
Create Date: 2026-12-08
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0031_retire_web_resume_021_023"
down_revision: str | None = "0030_retire_removed_briefs"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RETIRED_SOURCE_IDS = (
    "manabi-web-resume-021",
    "manabi-web-resume-023",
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
