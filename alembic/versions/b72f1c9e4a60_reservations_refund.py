"""reservations: the refund a cancelled reservation is owed, and when it was done (BE-72)

Revision ID: b72f1c9e4a60
Revises: b96e4a2d7c15
Create Date: 2026-12-30 18:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b72f1c9e4a60"
down_revision: str | Sequence[str] | None = "b96e4a2d7c15"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Adds refund_amount, refunded_at and refund_receipt, NULL in every row (ADR-0047).

    No row is filled: nobody was owed a refund for cancelling before the app let them cancel.
    The CHECKs keep the three coherent: an amount is above zero and only of a cancelled
    reservation, and a refund is done with its receipt and only where one is owed. No index is
    added. batch_alter_table emits plain ALTER TABLE statements on PostgreSQL and rebuilds the
    table on SQLite, which cannot add a constraint in place; the suite runs this function on
    SQLite.
    """
    with op.batch_alter_table("reservations") as batch_op:
        batch_op.add_column(sa.Column("refund_amount", sa.Numeric(10, 2), nullable=True))
        batch_op.add_column(sa.Column("refunded_at", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(sa.Column("refund_receipt", sa.String(length=100), nullable=True))
        batch_op.create_check_constraint(
            "ck_reservations_refund_amount_positive", "refund_amount > 0"
        )
        batch_op.create_check_constraint(
            "ck_reservations_refund_only_if_cancelled",
            "refund_amount IS NULL OR status = 'cancelled'",
        )
        batch_op.create_check_constraint(
            "ck_reservations_refunded_with_receipt",
            "(refunded_at IS NULL) = (refund_receipt IS NULL)",
        )
        batch_op.create_check_constraint(
            "ck_reservations_refunded_only_if_due",
            "refunded_at IS NULL OR refund_amount IS NOT NULL",
        )


def downgrade() -> None:
    """Drops the four CHECKs and the three columns: the refunds stored in them are lost."""
    with op.batch_alter_table("reservations") as batch_op:
        batch_op.drop_constraint("ck_reservations_refunded_only_if_due", type_="check")
        batch_op.drop_constraint("ck_reservations_refunded_with_receipt", type_="check")
        batch_op.drop_constraint("ck_reservations_refund_only_if_cancelled", type_="check")
        batch_op.drop_constraint("ck_reservations_refund_amount_positive", type_="check")
        batch_op.drop_column("refund_receipt")
        batch_op.drop_column("refunded_at")
        batch_op.drop_column("refund_amount")
