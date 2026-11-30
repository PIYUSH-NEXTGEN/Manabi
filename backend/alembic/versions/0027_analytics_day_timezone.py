"""Keep legacy UTC day buckets distinct from new IST activity.

Existing rows only have date-level totals, so their event times cannot be
converted precisely. This migration tags existing rows as UTC and lets new
rows for the same date/path or visitor/day be stored separately as IST.

Revision ID: 0027_analytics_day_timezone
Revises: 0026_visitor_activity
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0027_analytics_day_timezone"
down_revision: str | None = "0026_visitor_activity"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("visitor_activity") as batch:
        batch.add_column(
            sa.Column(
                "day_timezone", sa.String(length=3), nullable=False,
                server_default=sa.text("'UTC'"),
            )
        )
        batch.drop_constraint("uq_visitor_activity_visitor_day", type_="unique")
        batch.create_unique_constraint(
            "uq_visitor_activity_visitor_day_timezone",
            ["visitor_id", "day", "day_timezone"],
        )

    with op.batch_alter_table("page_views") as batch:
        batch.add_column(
            sa.Column(
                "day_timezone", sa.String(length=3), nullable=False,
                server_default=sa.text("'UTC'"),
            )
        )
        batch.drop_constraint("uq_page_views_day_path", type_="unique")
        batch.create_unique_constraint(
            "uq_page_views_day_path_timezone",
            ["day", "path", "day_timezone"],
        )


def downgrade() -> None:
    # Down-conversion can encounter rows for the same key in both timezones.
    # Merge page-view totals and remove duplicate activity markers first.
    bind = op.get_bind()
    bind.execute(
        sa.text(
            "DELETE FROM visitor_activity a USING visitor_activity b "
            "WHERE a.visitor_id = b.visitor_id AND a.day = b.day "
            "AND a.id > b.id"
        ) if bind.dialect.name == "postgresql" else sa.text(
            "DELETE FROM visitor_activity WHERE id NOT IN "
            "(SELECT MIN(id) FROM visitor_activity GROUP BY visitor_id, day)"
        )
    )

    if bind.dialect.name == "postgresql":
        bind.execute(
            sa.text(
                "UPDATE page_views p SET count = p.count + COALESCE((SELECT SUM(q.count) "
                "FROM page_views q WHERE q.day = p.day AND q.path = p.path "
                "AND q.id <> p.id), 0) WHERE p.id = (SELECT MIN(q.id) FROM page_views q "
                "WHERE q.day = p.day AND q.path = p.path)"
            )
        )
        bind.execute(
            sa.text(
                "DELETE FROM page_views p USING page_views q "
                "WHERE p.day = q.day AND p.path = q.path AND p.id > q.id"
            )
        )
    else:
        bind.execute(
            sa.text(
                "UPDATE page_views AS p SET count = (SELECT SUM(q.count) FROM page_views q "
                "WHERE q.day = p.day AND q.path = p.path) WHERE p.id IN "
                "(SELECT MIN(id) FROM page_views GROUP BY day, path)"
            )
        )
        bind.execute(
            sa.text(
                "DELETE FROM page_views WHERE id NOT IN "
                "(SELECT MIN(id) FROM page_views GROUP BY day, path)"
            )
        )

    with op.batch_alter_table("page_views") as batch:
        batch.drop_constraint("uq_page_views_day_path_timezone", type_="unique")
        batch.create_unique_constraint(
            "uq_page_views_day_path", ["day", "path"]
        )
        batch.drop_column("day_timezone")

    with op.batch_alter_table("visitor_activity") as batch:
        batch.drop_constraint(
            "uq_visitor_activity_visitor_day_timezone", type_="unique"
        )
        batch.create_unique_constraint(
            "uq_visitor_activity_visitor_day", ["visitor_id", "day"]
        )
        batch.drop_column("day_timezone")
