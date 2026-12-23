"""users: when each account accepted the terms and which version (BE-74)

Revision ID: b74c5e1d8a30
Revises: b91e4a7c2d68
Create Date: 2026-12-23 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b74c5e1d8a30'
down_revision: Union[str, Sequence[str], None] = 'b91e4a7c2d68'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Adds users.terms_accepted_at and users.accepted_terms_version, NULL in every row (ADR-0037).

    No row is filled: nobody accepted the terms before they existed, and the migration does not
    invent it. The CHECK keeps the two together: a row has both or neither. batch_alter_table
    emits plain ALTER TABLE statements on PostgreSQL and rebuilds the table on SQLite, which
    cannot add a constraint in place; the suite runs this function on SQLite.
    """
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(
            sa.Column('terms_accepted_at', sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.add_column(
            sa.Column('accepted_terms_version', sa.String(length=40), nullable=True)
        )
        batch_op.create_check_constraint(
            'ck_users_terms_accepted_with_version',
            '(terms_accepted_at IS NULL) = (accepted_terms_version IS NULL)',
        )


def downgrade() -> None:
    """Drops the CHECK and the two columns: the acceptances stored in them are lost."""
    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_constraint('ck_users_terms_accepted_with_version', type_='check')
        batch_op.drop_column('accepted_terms_version')
        batch_op.drop_column('terms_accepted_at')
