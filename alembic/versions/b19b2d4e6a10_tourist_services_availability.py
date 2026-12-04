"""tourist_services: availability_mode and min_lead_days; service_availability_windows (BE-19)

Revision ID: b19b2d4e6a10
Revises: b19a1c0f3e21
Create Date: 2026-12-01 14:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b19b2d4e6a10'
down_revision: Union[str, Sequence[str], None] = 'b19a1c0f3e21'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

AVAILABILITY_MODE = sa.Enum('always', 'date_ranges', name='availability_mode')


def upgrade() -> None:
    """Adds when a package can be booked and how far ahead, and the table of its windows.

    A package created from now on is born in date_ranges with no window, so nobody can book it
    until its dates are registered (backlog BE-73); the packages this migration finds stay
    bookable any day, so the UPDATE sets every one of them to always (ADR-0026).
    min_lead_days is 1 in every row, old and new, and a CHECK keeps it from going
    below 1. batch_alter_table emits plain ALTER TABLE statements on PostgreSQL; on SQLite,
    where the suite runs this function, the CHECK makes it rebuild the table.
    """
    AVAILABILITY_MODE.create(op.get_bind())
    with op.batch_alter_table('tourist_services') as batch_op:
        batch_op.add_column(
            sa.Column(
                'availability_mode',
                AVAILABILITY_MODE,
                server_default='date_ranges',
                nullable=False,
            )
        )
        batch_op.add_column(
            sa.Column('min_lead_days', sa.Integer(), server_default='1', nullable=False)
        )
        batch_op.create_check_constraint(
            'ck_tourist_services_min_lead_days_at_least_one', 'min_lead_days >= 1'
        )
    op.execute("UPDATE tourist_services SET availability_mode = 'always'")
    op.create_table(
        'service_availability_windows',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('service_id', sa.Integer(), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=False),
        sa.CheckConstraint(
            'end_date >= start_date',
            name='ck_service_availability_windows_end_not_before_start',
        ),
        sa.ForeignKeyConstraint(['service_id'], ['tourist_services.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'ix_service_availability_windows_id', 'service_availability_windows', ['id']
    )


def downgrade() -> None:
    """Drops the windows, the two columns, their CHECK and the availability_mode type."""
    op.drop_index('ix_service_availability_windows_id', table_name='service_availability_windows')
    op.drop_table('service_availability_windows')
    with op.batch_alter_table('tourist_services') as batch_op:
        batch_op.drop_constraint('ck_tourist_services_min_lead_days_at_least_one', type_='check')
        batch_op.drop_column('min_lead_days')
        batch_op.drop_column('availability_mode')
    AVAILABILITY_MODE.drop(op.get_bind())
