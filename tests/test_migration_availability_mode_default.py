"""Tests for the BE-81 migration: tourist_services.availability_mode loses its default.

The migration runs on a SQLite database of its own, as in test_migration_party_size.py: two
packages are written with the full schema, the downgrade gives the column its default back and
the upgrade drops it again, so the test reads what a row that names no mode gets on each side
(ADR-0033). The SQL for PostgreSQL is checked too, written by Alembic without a database.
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
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.service import AvailabilityMode, TouristService

MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py"
)
STORED = [
    ("Paquete Que Ya Existia Siempre", AvailabilityMode.always),
    ("Paquete Que Ya Existia Con Fechas", AvailabilityMode.date_ranges),
]
WITHOUT_A_MODE = text(
    "INSERT INTO tourist_services (name, category, base_price, party_size, is_available) "
    "VALUES ('Paquete Sin Modo', 'otro', 50000, 2, 0)"
)


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _modes(connection: Connection) -> list[tuple[str, str]]:
    """Reads each package's name and availability mode, in insertion order."""
    rows = connection.execute(
        text("SELECT name, availability_mode FROM tourist_services ORDER BY id")
    )
    return [(name, mode) for name, mode in rows]


def _mode_column(connection: Connection) -> tuple[bool, str | None]:
    """Says whether availability_mode admits NULL, and its default as SQLite keeps it."""
    columns = inspect(connection).get_columns("tourist_services")
    column = next(column for column in columns if column["name"] == "availability_mode")
    return column["nullable"], column["default"]


@pytest.fixture
def pre_migration_db() -> Iterator[Connection]:
    """A SQLite database of its own with two packages, on the schema before the migration."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            session.add_all(
                TouristService(
                    name=name, base_price=Decimal("50000.00"), party_size=2, availability_mode=mode
                )
                for name, mode in STORED
            )
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_upgrade_drops_the_default_and_keeps_the_column_not_null(
    pre_migration_db: Connection,
) -> None:
    """Happy path: before the upgrade the column has date_ranges by default; after, nothing."""
    assert _mode_column(pre_migration_db) == (False, "'date_ranges'")

    _migrate(pre_migration_db, "upgrade")

    assert _mode_column(pre_migration_db) == (False, None)


def test_upgrade_refuses_a_package_that_names_no_mode(pre_migration_db: Connection) -> None:
    """Unhappy path: after the upgrade, a row inserted without a mode is refused."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError):
        pre_migration_db.execute(WITHOUT_A_MODE)


def test_upgrade_keeps_the_lead_time_check(pre_migration_db: Connection) -> None:
    """Unhappy path: SQLite rebuilds the table, and the CHECK of the lead time comes with it."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError):
        pre_migration_db.execute(text("UPDATE tourist_services SET min_lead_days = 0"))


def test_upgrade_keeps_every_package_and_its_mode(pre_migration_db: Connection) -> None:
    """Edge case: no row changes; each package keeps the mode it was stored with."""
    _migrate(pre_migration_db, "upgrade")

    assert _modes(pre_migration_db) == [(name, mode.value) for name, mode in STORED]


def test_downgrade_gives_a_package_without_a_mode_date_ranges(
    pre_migration_db: Connection,
) -> None:
    """Edge case: after an upgrade and a downgrade, a row without a mode gets date_ranges."""
    _migrate(pre_migration_db, "upgrade")
    _migrate(pre_migration_db, "downgrade")

    pre_migration_db.execute(WITHOUT_A_MODE)

    assert _modes(pre_migration_db)[-1] == ("Paquete Sin Modo", "date_ranges")


def _postgresql_statements(step: str) -> list[str]:
    """Returns the statements a migration step writes for PostgreSQL, one per line."""
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(MIGRATION))[step]()
    return [line for line in buffer.getvalue().splitlines() if line]


def test_postgresql_upgrade_only_drops_the_default() -> None:
    """Edge case: on PostgreSQL the upgrade is one ALTER; no table is rebuilt, no row is read."""
    assert _postgresql_statements("upgrade") == [
        "ALTER TABLE tourist_services ALTER COLUMN availability_mode DROP DEFAULT;"
    ]


def test_postgresql_downgrade_sets_date_ranges_again() -> None:
    """Edge case: the downgrade gives the column back the default b19b2d4e6a10 gave it."""
    assert _postgresql_statements("downgrade") == [
        "ALTER TABLE tourist_services ALTER COLUMN availability_mode SET DEFAULT 'date_ranges';"
    ]
