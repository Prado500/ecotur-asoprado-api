"""primary keys: drop the six ix_<table>_id indexes that repeat them (BE-80)

Revision ID: b80a1d4c7e29
Revises: b70a4c1e2d93
Create Date: 2026-12-17 15:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b80a1d4c7e29'
down_revision: Union[str, Sequence[str], None] = 'b70a4c1e2d93'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Drops the index on id of six tables; each primary key keeps the index of its constraint.

    index=True on the models' id created ix_<table>_id next to the index that the primary key
    already has, on the same column. Reading a row by id does not change, and no other index
    is touched. The migrations that created the six are applied and stay as they are.
    """
    op.drop_index('ix_users_id', table_name='users')
    op.drop_index('ix_tourist_services_id', table_name='tourist_services')
    op.drop_index('ix_service_images_id', table_name='service_images')
    op.drop_index('ix_audit_logs_id', table_name='audit_logs')
    op.drop_index('ix_service_availability_windows_id', table_name='service_availability_windows')
    op.drop_index('ix_reservations_id', table_name='reservations')


def downgrade() -> None:
    """Creates the six indexes again, on id and not unique, as the migrations that made them."""
    op.create_index('ix_users_id', 'users', ['id'], unique=False)
    op.create_index('ix_tourist_services_id', 'tourist_services', ['id'], unique=False)
    op.create_index('ix_service_images_id', 'service_images', ['id'], unique=False)
    op.create_index('ix_audit_logs_id', 'audit_logs', ['id'], unique=False)
    op.create_index(
        'ix_service_availability_windows_id', 'service_availability_windows', ['id'], unique=False
    )
    op.create_index('ix_reservations_id', 'reservations', ['id'], unique=False)
