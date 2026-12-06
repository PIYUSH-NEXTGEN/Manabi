"""Retire six briefs that were removed from every track.

The six projects below are gone from the curated packs. Their rows stay in
place so any submitted projects linked to them are untouched, but marking them
`removed` takes them out of public listings and track counts. Game-Playing AI
is only retired from the AI/ML resume track; its learning row stays published.

Downgrade is intentionally a no-op: an admin may have removed one of these
briefs independently, and a schema rollback should not republish it.

Revision ID: 0030_retire_removed_briefs
Revises: 0029_visitor_cookie_and_events
Create Date: 2026-12-07
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0030_retire_removed_briefs"
down_revision: str | None = "0029_visitor_cookie_and_events"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RETIRED_SOURCE_IDS = (
    # Engineering Knowledge Copilot (resume, hackathon, learning)
    "manabi-aiml-resume-015",
    "manabi-aiml-hackathon-021",
    "manabi-aiml-learning-019",
    # Autonomous Engineering Problem Solver (resume, hackathon, learning)
    "manabi-aiml-resume-018",
    "manabi-aiml-hackathon-022",
    "manabi-aiml-learning-037",
    # Export Readiness Assistant for Small Businesses (resume, hackathon)
    "manabi-web-resume-005",
    "manabi-web-hackathon-006",
    # Storefront Builder for Local Shops (resume, learning)
    "manabi-web-resume-010",
    "manabi-web-learning-018",
    # Sequence Alignment & Gene Finder Lab (resume, learning)
    "manabi-web-resume-016",
    "manabi-web-learning-025",
    # Developer News Aggregator (learning)
    "manabi-web-learning-013",
    # Game-Playing AI (AI/ML resume only; the learning row stays published)
    "manabi-aiml-resume-021",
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
