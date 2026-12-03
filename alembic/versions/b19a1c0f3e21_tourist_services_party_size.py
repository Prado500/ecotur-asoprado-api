"""tourist_services: max_capacity renamed to party_size, every value kept (BE-19)

Revision ID: b19a1c0f3e21
Revises: a64d0c2e7f15
Create Date: 2026-12-01 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b19a1c0f3e21'
down_revision: Union[str, Sequence[str], None] = 'a64d0c2e7f15'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Renames tourist_services.max_capacity to party_size; every value stays (ADR-0002).

    A rename, never a drop and an add: the deployed databases hold packages and the column is
    NOT NULL. batch_alter_table emits ALTER TABLE ... RENAME on PostgreSQL; on SQLite, where the
    suite runs this function, it rebuilds the table and copies its rows.
    """
    with op.batch_alter_table('tourist_services') as batch_op:
        batch_op.alter_column('max_capacity', new_column_name='party_size')


def downgrade() -> None:
    """Renames party_size back to max_capacity; every value stays."""
    with op.batch_alter_table('tourist_services') as batch_op:
        batch_op.alter_column('party_size', new_column_name='max_capacity')
