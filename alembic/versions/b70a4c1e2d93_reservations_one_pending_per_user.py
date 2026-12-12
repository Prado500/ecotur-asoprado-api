"""reservations: one unpaid reservation per tourist (BE-70)

Revision ID: b70a4c1e2d93
Revises: b19c3f5a7b32
Create Date: 2026-12-11 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b70a4c1e2d93'
down_revision: Union[str, Sequence[str], None] = 'b19c3f5a7b32'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

UNPAID = "status = 'pending'"


def upgrade() -> None:
    """Creates the partial unique index that lets a tourist hold one pending reservation.

    A tourist has at most one unpaid reservation at a time, in the whole platform (ADR-0028).
    The index has the same WHERE on PostgreSQL and on SQLite, where the suite runs this
    function (BE-31). It fails if a tourist already has two pending reservations; nothing wrote
    the table before BE-70, so only a row inserted by hand could make it fail.
    """
    op.create_index(
        'uq_reservation_one_pending_per_user',
        'reservations',
        ['user_id'],
        unique=True,
        postgresql_where=sa.text(UNPAID),
        sqlite_where=sa.text(UNPAID),
    )


def downgrade() -> None:
    """Drops the index; the table and its other indexes stay."""
    op.drop_index('uq_reservation_one_pending_per_user', table_name='reservations')
