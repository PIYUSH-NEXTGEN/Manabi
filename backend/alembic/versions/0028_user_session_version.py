"""Add a per-user session version for revoking signed session cookies.

Sessions are stateless signed cookies, so the only way to invalidate an
outstanding cookie without a server-side store is to compare a version copied
into the session with a counter on the user row. Existing rows start at 0,
which invalidates cookies minted before this deploy and forces a re-login.

Revision ID: 0028_user_session_version
Revises: 0027_analytics_day_timezone
Create Date: 2026-12-01
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0028_user_session_version"
down_revision: str | None = "0027_analytics_day_timezone"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "session_version",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "session_version")
