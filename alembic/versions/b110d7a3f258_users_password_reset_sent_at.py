"""users: password_reset_sent_at, when the last password recovery link was issued (BE-110)

Revision ID: b110d7a3f258
Revises: b72f1c9e4a60
Create Date: 2026-12-31 12:18:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b110d7a3f258"
down_revision: str | Sequence[str] | None = "b72f1c9e4a60"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Adds users.password_reset_sent_at, NULL in every row (ADR-0048).

    No row is filled: no recovery link was ever sent before this column existed, and an empty
    value lets the account ask for one at once. batch_alter_table emits a plain ALTER TABLE on
    PostgreSQL; on SQLite, where the suite runs this function, adding a column needs no rebuild.
    """
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column("password_reset_sent_at", sa.DateTime(timezone=True), nullable=True)
        )


def downgrade() -> None:
    """Drops users.password_reset_sent_at; SQLite rebuilds the table and keeps its rows."""
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("password_reset_sent_at")
