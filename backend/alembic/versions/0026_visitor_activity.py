"""Record a privacy-preserving daily activity marker per visitor.

Revision ID: 0026_visitor_activity
Revises: 0025_retire_resume_009
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0026_visitor_activity"
down_revision: str | None = "0025_retire_resume_009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "visitor_activity",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("visitor_id", sa.String(length=64), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(
            ["visitor_id"], ["visitors.visitor_id"], ondelete="CASCADE"
        ),
        sa.UniqueConstraint(
            "visitor_id", "day", name="uq_visitor_activity_visitor_day"
        ),
    )
    op.create_index("ix_visitor_activity_day", "visitor_activity", ["day"])

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        # Match the existing public schema lockdown: only the app's owning
        # database role may read the activity table.
        bind.execute(
            sa.text('ALTER TABLE public."visitor_activity" ENABLE ROW LEVEL SECURITY')
        )


def downgrade() -> None:
    op.drop_index("ix_visitor_activity_day", table_name="visitor_activity")
    op.drop_table("visitor_activity")
