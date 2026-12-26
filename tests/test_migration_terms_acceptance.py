"""Tests for the BE-74 migration: the acceptance of the terms is born empty (ADR-0037).

The migration runs on a SQLite database of its own, as the one of ADR-0023 does in
test_migration_verification_sent_at.py: the accounts are written with the full schema, the
downgrade removes the two columns and the upgrade adds them back, so the test reads what the
upgrade leaves in existing rows. Empty means that no acceptance is on record.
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

COLUMNS = {"terms_accepted_at", "accepted_terms_version"}
CHECK_NAME = "ck_users_terms_accepted_with_version"
MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b74c5e1d8a30_users_terms_acceptance.py"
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


def _checks(connection: Connection) -> set[str | None]:
    """Names the CHECK constraints of users."""
    return {check["name"] for check in inspect(connection).get_check_constraints("users")}


@pytest.fixture
def pre_migration_db(make_user) -> Iterator[Connection]:
    """A SQLite database of its own with three accounts, on the schema before the migration.

    A pending tourist, a verified tourist and an admin: the upgrade invents no acceptance.
    """
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            session.add_all(
                [
                    make_user(is_active=False),
                    make_user(is_active=True, email_verified_at=datetime.now(UTC)),
                    make_user(role=UserRole.admin, is_active=True),
                ]
            )
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_migration_adds_the_columns_empty_in_every_row(pre_migration_db: Connection) -> None:
    """Happy path: both columns come back nullable and NULL; the rows keep what they had."""
    assert not COLUMNS & set(_columns(pre_migration_db))
    rows = text("SELECT cedula, email, data_consent, email_verified_at FROM users ORDER BY id")
    before = pre_migration_db.execute(rows).all()

    _migrate(pre_migration_db, "upgrade")

    columns = _columns(pre_migration_db)
    assert {name: columns[name] for name in COLUMNS} == dict.fromkeys(COLUMNS, True)
    acceptances = text("SELECT terms_accepted_at, accepted_terms_version FROM users")
    assert pre_migration_db.execute(acceptances).all() == [(None, None)] * 3
    assert pre_migration_db.execute(rows).all() == before


@pytest.mark.parametrize(
    "half",
    ["terms_accepted_at = CURRENT_TIMESTAMP", "accepted_terms_version = 'borrador-1'"],
    ids=["time-without-version", "version-without-time"],
)
def test_migration_adds_a_check_that_refuses_half_an_acceptance(
    pre_migration_db: Connection, half: str
) -> None:
    """Unhappy path: the database refuses a time without its version, and the reverse."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError, match=CHECK_NAME):
        pre_migration_db.execute(text(f"UPDATE users SET {half}"))


def test_migration_downgrade_drops_only_its_columns_and_keeps_the_rows(
    pre_migration_db: Connection,
) -> None:
    """Edge case: a stored acceptance goes away with its columns; the rest of users stays."""
    _migrate(pre_migration_db, "upgrade")
    pre_migration_db.execute(
        text(
            "UPDATE users SET terms_accepted_at = CURRENT_TIMESTAMP, "
            "accepted_terms_version = 'borrador-1'"
        )
    )
    checks_before = _checks(pre_migration_db)

    _migrate(pre_migration_db, "downgrade")

    assert not COLUMNS & set(_columns(pre_migration_db))
    assert checks_before - _checks(pre_migration_db) == {CHECK_NAME}
    assert "verification_sent_at" in _columns(pre_migration_db)
    assert pre_migration_db.execute(text("SELECT count(*) FROM users")).scalar_one() == 3
