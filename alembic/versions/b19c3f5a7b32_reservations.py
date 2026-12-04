"""reservations: one service, one date, one live reservation (BE-19)

Revision ID: b19c3f5a7b32
Revises: b19b2d4e6a10
Create Date: 2026-12-01 14:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b19c3f5a7b32'
down_revision: Union[str, Sequence[str], None] = 'b19b2d4e6a10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

RESERVATION_STATUS = sa.Enum(
    'pending', 'confirmed', 'cancelled', 'expired', name='reservation_status'
)
HOLDS_ITS_DATE = "status IN ('pending', 'confirmed')"


def upgrade() -> None:
    """Creates reservations, its status type and the partial unique index of ADR-0002.

    The index holds a service and a date while a reservation is pending or confirmed; it has
    the same WHERE on PostgreSQL and on SQLite, where the suite runs this function (BE-31).
    Both foreign keys are ON DELETE RESTRICT: deleting a service or a user never deletes its
    reservations. The table is born empty; nothing writes it until backlog BE-70.
    """
    op.create_table(
        'reservations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('service_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('reservation_date', sa.Date(), nullable=False),
        sa.Column('status', RESERVATION_STATUS, nullable=False),
        sa.Column('total_amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('party_size_snapshot', sa.Integer(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            'created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            'updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(['service_id'], ['tourist_services.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_reservations_id', 'reservations', ['id'])
    op.create_index(
        'uq_reservation_active_service_date',
        'reservations',
        ['service_id', 'reservation_date'],
        unique=True,
        postgresql_where=sa.text(HOLDS_ITS_DATE),
        sqlite_where=sa.text(HOLDS_ITS_DATE),
    )


def downgrade() -> None:
    """Drops the index, the table and the reservation_status type."""
    op.drop_index('uq_reservation_active_service_date', table_name='reservations')
    op.drop_index('ix_reservations_id', table_name='reservations')
    op.drop_table('reservations')
    RESERVATION_STATUS.drop(op.get_bind())
