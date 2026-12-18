"""Tests for the BE-19 rename: tourist_services.max_capacity becomes party_size, values kept.

The migration runs on a SQLite database of its own, as in test_migration_verification_sent_at.py:
the packages are written with the full schema, the downgrade puts the old name back and the
upgrade renames the column again, so the test reads what the rename leaves in existing rows. A
drop and an add would lose them: ADR-0002 renames the column because its meaning changed, not
its data. The SQL for PostgreSQL is checked too, written by Alembic without a database.
"""

import io
import runpy
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, create_engine, inspect, text
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.service import AvailabilityMode, ServiceImage, TouristService

MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b19a1c0f3e21_tourist_services_party_size.py"
)
STORED = [("Paquete Para Una Sola Persona", 1), ("Paquete Para Un Grupo Grande", 12)]


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _columns(connection: Connection) -> dict[str, bool]:
    """Maps each column of tourist_services to whether it admits NULL."""
    columns = inspect(connection).get_columns("tourist_services")
    return {column["name"]: column["nullable"] for column in columns}


def _sizes(connection: Connection, column: str) -> list[tuple[str, int]]:
    """Reads each package's name and the value of the given column, in insertion order."""
    rows = connection.execute(text(f"SELECT name, {column} FROM tourist_services ORDER BY id"))
    return [(name, size) for name, size in rows]


@pytest.fixture
def pre_migration_db() -> Iterator[Connection]:
    """A SQLite database of its own with two packages and one image, before the rename."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            packages = [
                TouristService(
                    name=name,
                    base_price=Decimal("50000.00"),
                    party_size=size,
                    availability_mode=AvailabilityMode.date_ranges,
                )
                for name, size in STORED
            ]
            session.add_all(packages)
            session.flush()
            session.add(ServiceImage(service_id=packages[1].id, image_url="https://x.test/a.jpg"))
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_rename_keeps_every_value_under_the_new_name(pre_migration_db: Connection) -> None:
    """Happy path: party_size holds each package's old max_capacity, and stays NOT NULL."""
    assert _sizes(pre_migration_db, "max_capacity") == STORED

    _migrate(pre_migration_db, "upgrade")

    columns = _columns(pre_migration_db)
    assert "max_capacity" not in columns
    assert columns["party_size"] is False
    assert _sizes(pre_migration_db, "party_size") == STORED


def test_rename_keeps_each_image_on_its_package(pre_migration_db: Connection) -> None:
    """Edge case: the rebuilt table keeps its ids, so the image still points at its package."""
    _migrate(pre_migration_db, "upgrade")

    rows = pre_migration_db.execute(
        text(
            "SELECT tourist_services.name FROM service_images "
            "JOIN tourist_services ON tourist_services.id = service_images.service_id"
        )
    )
    assert list(rows.scalars()) == ["Paquete Para Un Grupo Grande"]


def test_downgrade_puts_the_old_name_back_with_the_same_values(
    pre_migration_db: Connection,
) -> None:
    """Edge case: the downgrade is a rename too, and loses nothing."""
    _migrate(pre_migration_db, "upgrade")

    _migrate(pre_migration_db, "downgrade")

    columns = _columns(pre_migration_db)
    assert "party_size" not in columns
    assert columns["max_capacity"] is False
    assert _sizes(pre_migration_db, "max_capacity") == STORED


def _postgresql_sql(step: str) -> str:
    """Returns the SQL the migration's upgrade() or downgrade() writes for PostgreSQL.

    Alembic's offline mode: no database, the statements go to a buffer.
    """
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(MIGRATION))[step]()
    return buffer.getvalue()


def test_postgresql_gets_a_rename_and_never_a_drop() -> None:
    """Edge case: on PostgreSQL each direction is one ALTER TABLE ... RENAME; nothing is dropped."""
    upgrade, downgrade = _postgresql_sql("upgrade"), _postgresql_sql("downgrade")

    assert "ALTER TABLE tourist_services RENAME max_capacity TO party_size;" in upgrade
    assert "ALTER TABLE tourist_services RENAME party_size TO max_capacity;" in downgrade
    assert "DROP COLUMN" not in upgrade + downgrade
