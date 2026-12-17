"""Tests for the BE-80 migration: the index on id that repeated the primary key of six tables.

The migration runs on a SQLite database of its own, as in test_migration_verification_sent_at.py:
the tables are built from the models, which no longer declare those indexes; the downgrade
creates them as the schema had them, and the upgrade drops them again. The SQL for PostgreSQL
is checked too, written by Alembic without a database.
"""

import io
import runpy
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, create_engine, inspect
from sqlalchemy.exc import OperationalError

from app.db.database import Base

MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py"
)
# In the order of the migrations that created them.
TABLES = [
    "users",
    "tourist_services",
    "service_images",
    "audit_logs",
    "service_availability_windows",
    "reservations",
]
ON_ID = {f"ix_{table}_id": (table, ["id"], False) for table in TABLES}


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _indexes(connection: Connection) -> dict[str, tuple[str, list[str | None], bool]]:
    """Maps each index of the database to its table, its columns and whether it is unique."""
    inspector = inspect(connection)
    return {
        str(index["name"]): (table, list(index["column_names"]), bool(index["unique"]))
        for table in inspector.get_table_names()
        for index in inspector.get_indexes(table)
    }


@pytest.fixture
def pre_migration_db() -> Iterator[Connection]:
    """A SQLite database of its own, on the schema before the migration (its downgrade applied)."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_upgrade_drops_the_six_indexes_on_id_and_keeps_the_rest(
    pre_migration_db: Connection,
) -> None:
    """Happy path: the upgrade removes the six indexes on id, and every other index stays."""
    before = _indexes(pre_migration_db)

    _migrate(pre_migration_db, "upgrade")

    assert {name: before[name] for name in ON_ID} == ON_ID
    assert _indexes(pre_migration_db) == {
        name: index for name, index in before.items() if name not in ON_ID
    }


def test_downgrade_creates_each_index_on_id_and_not_unique(pre_migration_db: Connection) -> None:
    """Edge case: after an upgrade and a downgrade, each table has its index on id again."""
    _migrate(pre_migration_db, "upgrade")

    _migrate(pre_migration_db, "downgrade")

    indexes = _indexes(pre_migration_db)
    assert {name: index for name, index in indexes.items() if name in ON_ID} == ON_ID


def test_upgrade_fails_on_a_database_that_lacks_them(pre_migration_db: Connection) -> None:
    """Unhappy path: a second upgrade finds no index to drop, and fails instead of passing."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(OperationalError):
        _migrate(pre_migration_db, "upgrade")


def test_downgrade_fails_on_a_database_that_has_them(pre_migration_db: Connection) -> None:
    """Unhappy path: a second downgrade finds the indexes already there, and fails."""
    with pytest.raises(OperationalError):
        _migrate(pre_migration_db, "downgrade")


def _postgresql_statements(step: str) -> list[str]:
    """Returns the statements a migration step writes for PostgreSQL, one per line."""
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(MIGRATION))[step]()
    return [line for line in buffer.getvalue().splitlines() if line]


def test_postgresql_upgrade_drops_the_six_by_name_and_nothing_else() -> None:
    """Edge case: on PostgreSQL the upgrade is six DROP INDEX, one per table, in order."""
    assert _postgresql_statements("upgrade") == [f"DROP INDEX {name};" for name in ON_ID]


def test_postgresql_downgrade_creates_them_on_id() -> None:
    """Edge case: the downgrade creates each one on id and not unique, as the first ones were."""
    assert _postgresql_statements("downgrade") == [
        f"CREATE INDEX ix_{table}_id ON {table} (id);" for table in TABLES
    ]
