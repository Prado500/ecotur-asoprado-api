"""Tests for the BE-97 migration: every stored account gets its search text (ADR-0039).

The migration runs on a SQLite database of its own, as the one of ADR-0037 does in
test_migration_terms_acceptance.py: the accounts are written with the full schema, the
downgrade removes the column and the upgrade adds it back, so the test reads what the upgrade
computes for existing rows. The expected texts are literals: the migration carries its own copy
of the rule, and comparing it with the model's would not say which of the two is right.
"""

import runpy
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, create_engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.user import UserRole

COLUMN = "search_text"
MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b97e2c5a1d40_users_search_text.py"
)


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _columns(connection: Connection) -> dict[str, bool]:
    """Maps each column of users to whether it admits NULL."""
    columns = inspect(connection).get_columns("users")
    return {column["name"]: column["nullable"] for column in columns}


def _constraints(connection: Connection) -> tuple[set[str | None], set[str | None]]:
    """Names the CHECK constraints and the indexes of users."""
    inspector = inspect(connection)
    return (
        {check["name"] for check in inspector.get_check_constraints("users")},
        {index["name"] for index in inspector.get_indexes("users")},
    )


@pytest.fixture
def empty_db() -> Iterator[Connection]:
    """A SQLite database of its own, without accounts, on the schema before the migration."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


@pytest.fixture
def pre_migration_db(make_user) -> Iterator[Connection]:
    """The same database with three accounts whose names carry accents, one of them deleted."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            session.add_all(
                [
                    make_user(
                        first_name="José", last_name="Núñez Pérez", email="jose.nunez@correo.com"
                    ),
                    make_user(
                        first_name="Ángela",
                        last_name="Agüero",
                        email="angela@correo.com",
                        deleted_at=datetime.now(UTC),
                    ),
                    make_user(
                        role=UserRole.admin,
                        first_name="  ANA   María ",
                        last_name="Ñáñez",
                        email="ana_p@correo.com",
                    ),
                ]
            )
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_migration_fills_the_text_of_every_account(pre_migration_db: Connection) -> None:
    """Happy path: every account, the deleted one included, gets its text and keeps the rest."""
    columns_before = _columns(pre_migration_db)
    constraints_before = _constraints(pre_migration_db)
    assert COLUMN not in columns_before
    rows = text(f"SELECT {', '.join(columns_before)} FROM users ORDER BY id")
    before = pre_migration_db.execute(rows).all()

    _migrate(pre_migration_db, "upgrade")

    texts = text("SELECT search_text FROM users ORDER BY id")
    assert pre_migration_db.execute(texts).scalars().all() == [
        "jose nunez perez jose.nunez@correo.com",
        "angela aguero angela@correo.com",
        "ana maria nanez ana_p@correo.com",
    ]
    assert pre_migration_db.execute(rows).all() == before
    assert _columns(pre_migration_db) == {**columns_before, COLUMN: False}
    assert _constraints(pre_migration_db) == constraints_before


def test_migration_leaves_a_column_that_refuses_null(pre_migration_db: Connection) -> None:
    """Unhappy path: after the upgrade, the database refuses an account without its text."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError, match=COLUMN):
        pre_migration_db.execute(text("UPDATE users SET search_text = NULL"))


def test_migration_upgrades_a_table_without_rows(empty_db: Connection) -> None:
    """Edge case: with no account to fill, the column is added and is mandatory all the same."""
    assert COLUMN not in _columns(empty_db)

    _migrate(empty_db, "upgrade")

    assert _columns(empty_db)[COLUMN] is False
    assert empty_db.execute(text("SELECT count(*) FROM users")).scalar_one() == 0


def test_migration_downgrade_drops_only_its_column(pre_migration_db: Connection) -> None:
    """Edge case: the downgrade gives back the table the upgrade found, rows included."""
    columns_before = _columns(pre_migration_db)
    constraints_before = _constraints(pre_migration_db)
    rows = text(f"SELECT {', '.join(columns_before)} FROM users ORDER BY id")
    before = pre_migration_db.execute(rows).all()
    _migrate(pre_migration_db, "upgrade")
    assert COLUMN in _columns(pre_migration_db)

    _migrate(pre_migration_db, "downgrade")

    assert _columns(pre_migration_db) == columns_before
    assert _constraints(pre_migration_db) == constraints_before
    assert pre_migration_db.execute(rows).all() == before
