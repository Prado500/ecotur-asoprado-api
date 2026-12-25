"""users: the normalized text the account search reads (BE-97)

Revision ID: b97e2c5a1d40
Revises: b74c5e1d8a30
Create Date: 2026-12-25 11:00:00.000000

"""

import unicodedata
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b97e2c5a1d40"
down_revision: str | Sequence[str] | None = "b74c5e1d8a30"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


# Only the columns this migration reads and writes, as they are at this revision.
users = sa.table(
    "users",
    sa.column("id", sa.Integer),
    sa.column("first_name", sa.String),
    sa.column("last_name", sa.String),
    sa.column("email", sa.String),
    sa.column("search_text", sa.Text),
)


def _normalize(text: str) -> str:
    """The rule of ADR-0039 as it was on this date: no case, no accents, single spaces.

    A copy on purpose: the rule of the model can change, and this migration cannot.
    """
    decomposed = unicodedata.normalize("NFD", text.casefold())
    without_accents = "".join(char for char in decomposed if unicodedata.category(char) != "Mn")
    return " ".join(without_accents.split())


def upgrade() -> None:
    """Adds users.search_text, fills it in every account and makes it NOT NULL (ADR-0039).

    The column is born empty, because the rows that already exist have no text yet. Each one
    gets the name, the surname and the email under the rule, the deleted accounts included: the
    recycle bin is searched too. It reads rows, so it does not work with alembic --sql.
    batch_alter_table emits plain ALTER TABLE statements on PostgreSQL and rebuilds the table on
    SQLite, which cannot change a column in place; the suite runs this function on SQLite.
    """
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("search_text", sa.Text(), nullable=True))

    connection = op.get_bind()
    accounts = connection.execute(
        sa.select(users.c.id, users.c.first_name, users.c.last_name, users.c.email)
    ).all()
    for account in accounts:
        search_text = _normalize(f"{account.first_name} {account.last_name} {account.email}")
        connection.execute(
            sa.update(users).where(users.c.id == account.id).values(search_text=search_text)
        )

    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column("search_text", existing_type=sa.Text(), nullable=False)


def downgrade() -> None:
    """Drops the column: its text comes from the other three, so nothing else is lost."""
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("search_text")
