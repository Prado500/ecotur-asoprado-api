"""tourist_services: availability_mode without a default (BE-81)

Revision ID: b81a3e6f0c52
Revises: b80a1d4c7e29
Create Date: 2026-12-17 15:10:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b81a3e6f0c52'
down_revision: Union[str, Sequence[str], None] = 'b80a1d4c7e29'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Drops the default of availability_mode, so the database refuses a package without a mode.

    The API has required the mode since BE-73 (ADR-0027); the default only reached a row
    inserted by SQL without one, which became a package in date_ranges with no window
    (ADR-0033). The column stays NOT NULL and no row changes; b19b2d4e6a10, which created the
    default, stays as it is. batch_alter_table emits a plain ALTER TABLE on PostgreSQL; on
    SQLite, where the suite runs this function, it rebuilds the table.
    """
    with op.batch_alter_table('tourist_services') as batch_op:
        batch_op.alter_column('availability_mode', server_default=None)


def downgrade() -> None:
    """Gives availability_mode its default back, date_ranges, as b19b2d4e6a10 created it."""
    with op.batch_alter_table('tourist_services') as batch_op:
        batch_op.alter_column('availability_mode', server_default='date_ranges')
