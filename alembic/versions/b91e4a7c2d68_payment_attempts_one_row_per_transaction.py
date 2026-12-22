"""payment_attempts: one row per transaction, so a reference may have several (BE-91)

Revision ID: b91e4a7c2d68
Revises: b16d2a7c4e91
Create Date: 2026-12-21 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b91e4a7c2d68'
down_revision: Union[str, Sequence[str], None] = 'b16d2a7c4e91'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Lets a reference have several rows: one per transaction of the gateway (ADR-0036).

    The gateway takes another transaction on a reference whose first one was refused, and
    each transaction is kept in a row of its own. The unique index on reference becomes a
    plain one, with the same name, which the lookups by reference keep using. Every other
    index and CHECK stays, the unique one on the gateway's transaction among them: a
    transaction is still stored once. No row changes.
    """
    op.drop_index('ix_payment_attempts_reference', table_name='payment_attempts')
    op.create_index(
        'ix_payment_attempts_reference', 'payment_attempts', ['reference'], unique=False
    )


def downgrade() -> None:
    """Makes the reference unique again, as b16d2a7c4e91 created it.

    It does not delete a row to get there: if a reference has two, creating the index fails,
    and on PostgreSQL the whole downgrade is undone, since its DDL is transactional.
    """
    op.drop_index('ix_payment_attempts_reference', table_name='payment_attempts')
    op.create_index(
        'ix_payment_attempts_reference', 'payment_attempts', ['reference'], unique=True
    )
