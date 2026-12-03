"""Cookie visitor identity and per-view events.

`visitors.cookie_id` stores the raw first-party cookie id so several heartbeats
from one browser are one person. `page_view_events` records one row per view,
letting the dashboard report distinct viewers instead of device rows. The
aggregate `page_views` table is unchanged and remains the total-count source.

Revision ID: 0029_visitor_cookie_and_events
Revises: 0028_user_session_version
Create Date: 2026-12-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0029_visitor_cookie_and_events"
down_revision: str | None = "0028_user_session_version"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _create_visitors_ist() -> None:
    """Rebuild the read-only view after SQLite recreates the table."""
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        first_seen = "(first_seen AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Kolkata'"
        last_seen = "(last_seen AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Kolkata'"
        create = "CREATE OR REPLACE VIEW visitors_ist AS"
    else:
        first_seen = "datetime(first_seen, '+330 minutes')"
        last_seen = "datetime(last_seen, '+330 minutes')"
        create = "CREATE VIEW visitors_ist AS"
    op.execute(
        f"""
        {create}
        SELECT visitor_id,
               device_key,
               {first_seen} AS first_seen_ist,
               {last_seen} AS last_seen_ist,
               user_id
        FROM visitors
        """
    )


def upgrade() -> None:
    # SQLite supports ADD COLUMN directly; batch mode would recreate the table
    # and invalidate the `visitors_ist` view that reads from it.
    op.add_column("visitors", sa.Column("cookie_id", sa.String(length=64), nullable=True))
    op.add_column("visitors", sa.Column("country", sa.String(length=2), nullable=True))
    op.create_index("ix_visitors_cookie_id", "visitors", ["cookie_id"], unique=True)

    op.create_table(
        "page_view_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("visitor_id", sa.String(length=64), nullable=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column(
            "day_timezone",
            sa.String(length=3),
            nullable=False,
            server_default=sa.text("'UTC'"),
        ),
        sa.Column("country", sa.String(length=2), nullable=True),
    )
    op.create_index(
        "ix_page_view_events_day_path", "page_view_events", ["day", "path"]
    )
    op.create_index(
        "ix_page_view_events_visitor_day", "page_view_events", ["visitor_id", "day"]
    )
    op.create_index(
        "ix_page_view_events_user_day", "page_view_events", ["user_id", "day"]
    )


def downgrade() -> None:
    op.drop_index("ix_page_view_events_user_day", table_name="page_view_events")
    op.drop_index("ix_page_view_events_visitor_day", table_name="page_view_events")
    op.drop_index("ix_page_view_events_day_path", table_name="page_view_events")
    op.drop_table("page_view_events")
    op.drop_index("ix_visitors_cookie_id", table_name="visitors")
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.drop_column("visitors", "country")
        op.drop_column("visitors", "cookie_id")
    else:
        # SQLite drops columns by recreating the table, so retire the view
        # first and rebuild it afterwards.
        op.execute("DROP VIEW IF EXISTS visitors_ist")
        with op.batch_alter_table("visitors") as batch:
            batch.drop_column("country")
            batch.drop_column("cookie_id")
        _create_visitors_ist()
