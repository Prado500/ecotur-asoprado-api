"""Tests for the BE-98 migration: the acceptance of the data policy is born empty (ADR-0040).

The migration runs on a SQLite database of its own, as the one of ADR-0037 does in
test_migration_terms_acceptance.py: the accounts are written with the full schema, the
downgrade removes the two columns and the upgrade adds them back, so the test reads what the
upgrade leaves in existing rows. Empty means that no acceptance is on record.
"""

import runpy
from collections.abc import Iterator, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, Row, create_engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.user import UserRole

COLUMNS = {"privacy_policy_accepted_at", "accepted_privacy_policy_version"}
CHECK_NAME = "ck_users_privacy_policy_accepted_with_version"
MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b98d4f1a7c63_users_privacy_policy_acceptance.py"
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


def _other_data(connection: Connection) -> Sequence[Row[Any]]:
    """Reads every row of users, in full except for the two columns of this migration."""
    names = ", ".join(sorted(set(_columns(connection)) - COLUMNS))
    return connection.execute(text(f"SELECT {names} FROM users ORDER BY id")).all()


@pytest.fixture
def pre_migration_db(make_user) -> Iterator[Connection]:
    """A SQLite database of its own with three accounts, on the schema before the migration.

    A pending tourist, a verified tourist who accepted the terms and an admin: the upgrade
    invents no acceptance of the policy, not even for who accepted the other text.
    """
    engine = create_engine("sqlite://")
    now = datetime.now(UTC)
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            session.add_all(
                [
                    make_user(is_active=False),
                    make_user(
                        is_active=True,
                        email_verified_at=now,
                        terms_accepted_at=now,
                        accepted_terms_version="borrador-1",
                    ),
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
    terms = text("SELECT accepted_terms_version FROM users WHERE terms_accepted_at IS NOT NULL")
    assert pre_migration_db.execute(terms).scalars().all() == ["borrador-1"]
    before = _other_data(pre_migration_db)

    _migrate(pre_migration_db, "upgrade")

    columns = _columns(pre_migration_db)
    assert {name: columns[name] for name in COLUMNS} == dict.fromkeys(COLUMNS, True)
    acceptances = text(
        "SELECT privacy_policy_accepted_at, accepted_privacy_policy_version FROM users"
    )
    assert pre_migration_db.execute(acceptances).all() == [(None, None)] * 3
    assert _other_data(pre_migration_db) == before


@pytest.mark.parametrize(
    "half",
    [
        "privacy_policy_accepted_at = CURRENT_TIMESTAMP",
        "accepted_privacy_policy_version = 'borrador-1'",
    ],
    ids=["time-without-version", "version-without-time"],
)
def test_migration_adds_a_check_that_refuses_half_an_acceptance(
    pre_migration_db: Connection, half: str
) -> None:
    """Unhappy path: the database refuses a time without its version, and the reverse."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError, match=CHECK_NAME):
        pre_migration_db.execute(text(f"UPDATE users SET {half}"))


def test_migration_downgrade_drops_only_its_own_and_keeps_the_rows(
    pre_migration_db: Connection,
) -> None:
    """Edge case: a stored acceptance goes away with its columns; the rest of users stays."""
    _migrate(pre_migration_db, "upgrade")
    pre_migration_db.execute(
        text(
            "UPDATE users SET privacy_policy_accepted_at = CURRENT_TIMESTAMP, "
            "accepted_privacy_policy_version = 'borrador-1'"
        )
    )
    columns_before = set(_columns(pre_migration_db))
    checks_before = _checks(pre_migration_db)
    rows_before = _other_data(pre_migration_db)

    _migrate(pre_migration_db, "downgrade")

    assert columns_before - set(_columns(pre_migration_db)) == COLUMNS
    assert checks_before - _checks(pre_migration_db) == {CHECK_NAME}
    assert len(rows_before) == 3
    assert _other_data(pre_migration_db) == rows_before
