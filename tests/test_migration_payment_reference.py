"""Tests for the BE-91 migration: a reference of payment_attempts may have several rows.

The migration runs on a SQLite database of its own, as in test_migration_payment_attempts.py:
the full schema is created with one reservation in it, the downgrade makes the reference unique
again, and the rows of a database that already took payments are written by SQL before each
upgrade, so the database itself is what keeps or refuses them (ADR-0036). The SQL for
PostgreSQL is checked too, written by Alembic without a database.
"""

import io
import runpy
from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, create_engine, event, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, TouristService
from app.models.user import User

MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b91e4a7c2d68_payment_attempts_one_row_per_transaction.py"
)
INSERT = text(
    "INSERT INTO payment_attempts "
    "(reservation_id, reference, status, amount, gateway_transaction_id, refund_due) "
    "VALUES (1, :reference, :status, 50000, :transaction, 0)"
)
ROWS = text("SELECT reference, status, gateway_transaction_id FROM payment_attempts ORDER BY id")


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _row(
    connection: Connection, reference: str, status: str, transaction: str | None = None
) -> None:
    """Inserts a row of the one stored reservation, by SQL and bypassing every rule."""
    connection.execute(
        INSERT, {"reference": reference, "status": status, "transaction": transaction}
    )


def _reference_index(connection: Connection) -> bool:
    """Tells whether the index on reference is unique."""
    [index] = [
        index
        for index in inspect(connection).get_indexes("payment_attempts")
        if index["name"] == "ix_payment_attempts_reference"
    ]
    return bool(index["unique"])


@pytest.fixture
def pre_migration_db() -> Iterator[Connection]:
    """A SQLite database of its own with one reservation, a declined attempt and an open one,
    on the schema before the migration: reservation 31 of David's round, with attempts 8 and 9."""
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda dbapi, _: dbapi.execute("PRAGMA foreign_keys=ON"))
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            package = TouristService(
                name="Paquete De La Migracion De Referencias",
                base_price=Decimal("50000.00"),
                party_size=2,
                availability_mode=AvailabilityMode.always,
            )
            tourist = User(
                cedula="1000000001",
                email="turista@test.com",
                first_name="Ana",
                last_name="Diaz",
                password_hash="test-hash",
            )
            session.add(
                Reservation(
                    service=package,
                    user=tourist,
                    reservation_date=date(2027, 1, 5),
                    status=ReservationStatus.pending,
                    total_amount=Decimal("50000.00"),
                    party_size_snapshot=2,
                    expires_at=datetime(2026, 12, 21, 20, 0, tzinfo=UTC),
                )
            )
            session.commit()
        _migrate(connection, "downgrade")
        _row(connection, "ref-8", "declined", "tx-declined")
        _row(connection, "ref-9", "pending")
        connection.commit()
        yield connection
    engine.dispose()


def test_upgrade_keeps_every_row_and_makes_the_reference_index_plain(
    pre_migration_db: Connection,
) -> None:
    """Happy path: the rows a database already has stay as they were; only the index changes."""
    assert _reference_index(pre_migration_db) is True

    _migrate(pre_migration_db, "upgrade")

    assert _reference_index(pre_migration_db) is False
    assert [tuple(row) for row in pre_migration_db.execute(ROWS)] == [
        ("ref-8", "declined", "tx-declined"),
        ("ref-9", "pending", None),
    ]


def test_upgrade_keeps_the_other_three_indexes_unique(pre_migration_db: Connection) -> None:
    """Edge case: the transaction, the kept approval and the open attempt stay unique."""
    _migrate(pre_migration_db, "upgrade")

    indexes = inspect(pre_migration_db).get_indexes("payment_attempts")
    assert sorted((index["name"], index["unique"]) for index in indexes) == [
        ("ix_payment_attempts_gateway_transaction_id", 1),
        ("ix_payment_attempts_reference", 0),
        ("uq_payment_attempt_one_kept_approval", 1),
        ("uq_payment_attempt_one_pending", 1),
    ]


def test_upgrade_admits_another_transaction_of_a_refused_reference(
    pre_migration_db: Connection,
) -> None:
    """Happy path (B2): the approval of the refused reference goes to a row of its own."""
    _migrate(pre_migration_db, "upgrade")

    _row(pre_migration_db, "ref-8", "approved", "tx-approved")

    assert [tuple(row) for row in pre_migration_db.execute(ROWS)] == [
        ("ref-8", "declined", "tx-declined"),
        ("ref-9", "pending", None),
        ("ref-8", "approved", "tx-approved"),
    ]


def test_upgrade_still_refuses_a_transaction_stored_twice(pre_migration_db: Connection) -> None:
    """Unhappy path: a transaction of the gateway is stored once, under any reference."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError):
        _row(pre_migration_db, "ref-8", "declined", "tx-declined")


def test_downgrade_makes_the_reference_unique_again(pre_migration_db: Connection) -> None:
    """Edge case: with one row per reference, the downgrade gives the unique index back."""
    _migrate(pre_migration_db, "upgrade")

    _migrate(pre_migration_db, "downgrade")

    assert _reference_index(pre_migration_db) is True
    assert pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar() == 2


def test_downgrade_refuses_a_reference_with_two_rows_and_deletes_none(
    pre_migration_db: Connection,
) -> None:
    """Unhappy path: making the reference unique would lose a transaction; no row goes."""
    _migrate(pre_migration_db, "upgrade")
    _row(pre_migration_db, "ref-8", "approved", "tx-approved")

    with pytest.raises(IntegrityError):
        _migrate(pre_migration_db, "downgrade")

    assert pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar() == 3


def _postgresql_statements(step: str) -> list[str]:
    """Returns the lines a migration step writes for PostgreSQL, the blank ones left out."""
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(MIGRATION))[step]()
    return [line.strip() for line in buffer.getvalue().splitlines() if line.strip()]


def test_postgresql_upgrade_drops_the_unique_index_and_creates_a_plain_one() -> None:
    """Edge case: two statements on PostgreSQL, and neither touches a row."""
    assert _postgresql_statements("upgrade") == [
        "DROP INDEX ix_payment_attempts_reference;",
        "CREATE INDEX ix_payment_attempts_reference ON payment_attempts (reference);",
    ]


def test_postgresql_downgrade_creates_the_unique_index_again() -> None:
    """Edge case: the downgrade gives back the index of b16d2a7c4e91, and deletes nothing."""
    assert _postgresql_statements("downgrade") == [
        "DROP INDEX ix_payment_attempts_reference;",
        "CREATE UNIQUE INDEX ix_payment_attempts_reference ON payment_attempts (reference);",
    ]
