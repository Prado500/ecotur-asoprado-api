"""service_daily_views: how many times each package was opened, by day (BE-96)

Revision ID: b96e4a2d7c15
Revises: b98d4f1a7c63
Create Date: 2026-12-29 09:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b96e4a2d7c15"
down_revision: str | Sequence[str] | None = "b98d4f1a7c63"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Creates service_daily_views, empty: one row for each package and day (ADR-0044).

    The key is the package and the day, so the database keeps one count for each day, and
    adding a view can rely on it. The foreign key is ON DELETE RESTRICT, as the one of the
    reservations: deleting a package never deletes its numbers. No row is filled, because
    nothing counted the views before, and no other table changes.
    """
    op.create_table(
        "service_daily_views",
        sa.Column("service_id", sa.Integer(), nullable=False),
        sa.Column("view_date", sa.Date(), nullable=False),
        sa.Column("views", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["service_id"], ["tourist_services.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("service_id", "view_date"),
    )


def downgrade() -> None:
    """Drops the table: the views stored in it are lost."""
    op.drop_table("service_daily_views")
