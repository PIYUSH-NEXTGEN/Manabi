"""Retire two briefs from the Web Dev hackathon track only.

Explain Your Diff Git Hook and Screen Recorder with Auto-Zoom already left the
resume track. They stay available on the learning track; only their hackathon
rows are marked `removed` so they leave the hackathon listing and counts.

Downgrade is intentionally a no-op: an admin may have removed one of these
briefs independently, and a schema rollback should not republish it.

Revision ID: 0032_retire_hackathon_023_024
Revises: 0031_retire_web_resume_021_023
Create Date: 2026-12-08
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0032_retire_hackathon_023_024"
down_revision: str | None = "0031_retire_web_resume_021_023"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RETIRED_SOURCE_IDS = (
    "manabi-web-hackathon-023",
    "manabi-web-hackathon-024",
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
