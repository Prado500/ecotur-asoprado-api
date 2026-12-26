"""users: when each account accepted the personal data policy and which version (BE-98)

Revision ID: b98d4f1a7c63
Revises: b97e2c5a1d40
Create Date: 2026-12-26 12:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b98d4f1a7c63"
down_revision: str | Sequence[str] | None = "b97e2c5a1d40"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Adds the time and the version of the policy acceptance, NULL in every row (ADR-0040).

    No row is filled: nobody accepted a text that did not exist, and data_consent does not say
    which one. The CHECK keeps the two together: a row has both or neither. batch_alter_table
    emits plain ALTER TABLE statements on PostgreSQL and rebuilds the table on SQLite, which
    cannot add a constraint in place; the suite runs this function on SQLite.
    """
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column("privacy_policy_accepted_at", sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.add_column(
            sa.Column("accepted_privacy_policy_version", sa.String(length=40), nullable=True)
        )
        batch_op.create_check_constraint(
            "ck_users_privacy_policy_accepted_with_version",
            "(privacy_policy_accepted_at IS NULL) = (accepted_privacy_policy_version IS NULL)",
        )


def downgrade() -> None:
    """Drops the CHECK and the two columns: the acceptances stored in them are lost."""
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_constraint("ck_users_privacy_policy_accepted_with_version", type_="check")
        batch_op.drop_column("accepted_privacy_policy_version")
        batch_op.drop_column("privacy_policy_accepted_at")
