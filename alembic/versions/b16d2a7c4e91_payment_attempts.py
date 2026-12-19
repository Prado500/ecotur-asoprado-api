"""payment_attempts: every attempt to pay a reservation (BE-16)

Revision ID: b16d2a7c4e91
Revises: b81a3e6f0c52
Create Date: 2026-12-18 15:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b16d2a7c4e91'
down_revision: Union[str, Sequence[str], None] = 'b81a3e6f0c52'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

PAYMENT_STATUS = sa.Enum(
    'pending', 'approved', 'declined', 'voided', 'error', name='payment_status'
)
KEPT_APPROVAL = "status = 'approved' AND NOT refund_due"
ONE_PENDING = "status = 'pending'"


def upgrade() -> None:
    """Creates payment_attempts, its status type, its unique indexes and its two CHECKs.

    One row per attempt, the refused ones too (ADR-0034). The database keeps what the money
    depends on: a reference and a gateway transaction are stored once; a reservation keeps one
    approved payment and has one attempt without a result at most, and only an approved one
    can wait to be refunded; the amount is positive. Each partial index has the same WHERE on
    PostgreSQL and on SQLite, where the suite runs this function (BE-31). The foreign key is
    ON DELETE RESTRICT: deleting a reservation never deletes its attempts. The table is born
    empty.
    """
    op.create_table(
        'payment_attempts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('reservation_id', sa.Integer(), nullable=False),
        sa.Column('reference', sa.String(length=64), nullable=False),
        sa.Column('status', PAYMENT_STATUS, nullable=False),
        sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('gateway_transaction_id', sa.String(length=64), nullable=True),
        sa.Column('payment_method', sa.String(length=50), nullable=True),
        sa.Column('refund_due', sa.Boolean(), nullable=False),
        sa.Column(
            'created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column('settled_at', sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint('amount > 0', name='ck_payment_attempts_amount_positive'),
        sa.CheckConstraint(
            "status = 'approved' OR NOT refund_due",
            name='ck_payment_attempts_refund_only_if_approved',
        ),
        sa.ForeignKeyConstraint(['reservation_id'], ['reservations.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'ix_payment_attempts_reference', 'payment_attempts', ['reference'], unique=True
    )
    op.create_index(
        'ix_payment_attempts_gateway_transaction_id',
        'payment_attempts',
        ['gateway_transaction_id'],
        unique=True,
    )
    op.create_index(
        'uq_payment_attempt_one_kept_approval',
        'payment_attempts',
        ['reservation_id'],
        unique=True,
        postgresql_where=sa.text(KEPT_APPROVAL),
        sqlite_where=sa.text(KEPT_APPROVAL),
    )
    op.create_index(
        'uq_payment_attempt_one_pending',
        'payment_attempts',
        ['reservation_id'],
        unique=True,
        postgresql_where=sa.text(ONE_PENDING),
        sqlite_where=sa.text(ONE_PENDING),
    )


def downgrade() -> None:
    """Drops the indexes, the table and the payment_status type."""
    op.drop_index('uq_payment_attempt_one_pending', table_name='payment_attempts')
    op.drop_index('uq_payment_attempt_one_kept_approval', table_name='payment_attempts')
    op.drop_index('ix_payment_attempts_gateway_transaction_id', table_name='payment_attempts')
    op.drop_index('ix_payment_attempts_reference', table_name='payment_attempts')
    op.drop_table('payment_attempts')
    PAYMENT_STATUS.drop(op.get_bind())
