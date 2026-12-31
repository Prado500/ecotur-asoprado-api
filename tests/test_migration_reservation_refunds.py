"""Tests for the BE-72 migration: a cancelled reservation keeps the refund it is owed (ADR-0047).

The migration runs on a SQLite database of its own, as the one of ADR-0037 does in
test_migration_terms_acceptance.py: the reservations are written with the full schema, the
downgrade removes the three columns and the upgrade adds them back, so the test reads what the
upgrade leaves in existing rows. The foreign keys stay off: SQLite rebuilds the table, and with
them on it refuses to drop one that another table points at. The SQL for PostgreSQL, which adds
the columns in place, is checked too, written by Alembic without a database.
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
from sqlalchemy import Connection, create_engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, TouristService

COLUMNS = {"refund_amount", "refunded_at", "refund_receipt"}
CHECKS = {
    "ck_reservations_refund_amount_positive",
    "ck_reservations_refund_only_if_cancelled",
    "ck_reservations_refunded_with_receipt",
    "ck_reservations_refunded_only_if_due",
}
WHERE_BY_INDEX = {
    "uq_reservation_active_service_date": "status IN ('pending', 'confirmed')",
    "uq_reservation_one_pending_per_user": "status = 'pending'",
}
STATUSES = [
    ReservationStatus.pending,
    ReservationStatus.confirmed,
    ReservationStatus.cancelled,
]
MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b72f1c9e4a60_reservations_refund.py"
)
KEPT = text(
    "SELECT id, service_id, user_id, reservation_date, status, total_amount, "
    "party_size_snapshot, expires_at, created_at, updated_at FROM reservations ORDER BY id"
)


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _columns(connection: Connection) -> dict[str, bool]:
    """Maps each column of reservations to whether it admits NULL."""
    columns = inspect(connection).get_columns("reservations")
    return {column["name"]: column["nullable"] for column in columns}


def _checks(connection: Connection) -> set[str | None]:
    """Names the CHECK constraints of reservations."""
    return {check["name"] for check in inspect(connection).get_check_constraints("reservations")}


def _where_by_index(connection: Connection) -> dict[str, str]:
    """Maps each index of reservations to the WHERE SQLite has stored for it."""
    rows = connection.execute(
        text(
            "SELECT name, sql FROM sqlite_master "
            "WHERE type = 'index' AND tbl_name = 'reservations' AND sql IS NOT NULL"
        )
    ).all()
    return {name: sql.partition(" WHERE ")[2] for name, sql in rows}


def _set_refund(
    connection: Connection,
    status: ReservationStatus,
    amount: str | None,
    refunded_at: str | None,
    receipt: str | None,
) -> None:
    """Writes the refund of the reservation in the given status, by SQL and bypassing every rule."""
    connection.execute(
        text(
            "UPDATE reservations SET refund_amount = :amount, refunded_at = :refunded_at, "
            "refund_receipt = :receipt WHERE status = :status"
        ),
        {
            "amount": amount,
            "refunded_at": refunded_at,
            "receipt": receipt,
            "status": status.value,
        },
    )


@pytest.fixture
def pre_migration_db(make_user) -> Iterator[Connection]:
    """A SQLite database of its own with three reservations, on the schema before the migration.

    One pending, one confirmed and one cancelled: the upgrade gives a refund to none of them.
    """
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            package = TouristService(
                name="Paquete De La Migracion De Devoluciones",
                base_price=Decimal("50000.00"),
                party_size=2,
                availability_mode=AvailabilityMode.always,
            )
            tourist = make_user()
            session.add_all(
                [
                    Reservation(
                        service=package,
                        user=tourist,
                        reservation_date=date(2027, 3, day),
                        status=status,
                        total_amount=Decimal("50000.00"),
                        party_size_snapshot=2,
                        expires_at=datetime(2026, 12, 30, 20, 0, tzinfo=UTC),
                    )
                    for day, status in enumerate(STATUSES, start=1)
                ]
            )
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_migration_adds_the_columns_empty_in_every_row(pre_migration_db: Connection) -> None:
    """Happy path: the three columns come back nullable and NULL; the rows keep what they had."""
    assert not COLUMNS & set(_columns(pre_migration_db))
    before = pre_migration_db.execute(KEPT).all()

    _migrate(pre_migration_db, "upgrade")

    columns = _columns(pre_migration_db)
    assert {name: columns[name] for name in COLUMNS} == dict.fromkeys(COLUMNS, True)
    refunds = text("SELECT refund_amount, refunded_at, refund_receipt FROM reservations")
    assert pre_migration_db.execute(refunds).all() == [(None, None, None)] * 3
    assert pre_migration_db.execute(KEPT).all() == before
    assert len(before) == 3


def test_migration_keeps_both_partial_indexes_up_and_down(pre_migration_db: Connection) -> None:
    """Edge case: rebuilding the table on SQLite loses neither index, nor its WHERE."""
    assert _where_by_index(pre_migration_db) == WHERE_BY_INDEX

    _migrate(pre_migration_db, "upgrade")
    assert _where_by_index(pre_migration_db) == WHERE_BY_INDEX

    _migrate(pre_migration_db, "downgrade")
    assert _where_by_index(pre_migration_db) == WHERE_BY_INDEX


@pytest.mark.parametrize(
    ("amount", "refunded_at", "receipt"),
    [
        (None, None, None),
        ("40000.00", None, None),
        ("40000.00", "2027-02-20 15:00:00", "NEQUI-123"),
    ],
    ids=["no-refund", "refund-due", "refund-done"],
)
def test_migration_admits_a_cancelled_reservation_with_or_without_refund(
    pre_migration_db: Connection,
    amount: str | None,
    refunded_at: str | None,
    receipt: str | None,
) -> None:
    """Happy path: cancelled and owed nothing, owed a refund, or already paid back."""
    _migrate(pre_migration_db, "upgrade")

    _set_refund(pre_migration_db, ReservationStatus.cancelled, amount, refunded_at, receipt)

    stored = pre_migration_db.execute(
        text(
            "SELECT refund_amount, refunded_at, refund_receipt FROM reservations "
            "WHERE status = 'cancelled'"
        )
    ).one()
    assert tuple(stored) == (
        None if amount is None else Decimal(amount),
        refunded_at,
        receipt,
    )


@pytest.mark.parametrize(
    ("status", "amount", "refunded_at", "receipt", "check_name"),
    [
        (
            ReservationStatus.cancelled,
            "0",
            None,
            None,
            "ck_reservations_refund_amount_positive",
        ),
        (
            ReservationStatus.cancelled,
            "-1",
            None,
            None,
            "ck_reservations_refund_amount_positive",
        ),
        (
            ReservationStatus.confirmed,
            "40000.00",
            None,
            None,
            "ck_reservations_refund_only_if_cancelled",
        ),
        (
            ReservationStatus.cancelled,
            "40000.00",
            "2027-02-20 15:00:00",
            None,
            "ck_reservations_refunded_with_receipt",
        ),
        (
            ReservationStatus.cancelled,
            "40000.00",
            None,
            "NEQUI-123",
            "ck_reservations_refunded_with_receipt",
        ),
        (
            ReservationStatus.cancelled,
            None,
            "2027-02-20 15:00:00",
            "NEQUI-123",
            "ck_reservations_refunded_only_if_due",
        ),
    ],
    ids=[
        "zero-amount",
        "negative-amount",
        "refund-of-a-confirmed",
        "time-without-receipt",
        "receipt-without-time",
        "done-without-amount",
    ],
)
def test_migration_refuses_a_refund_its_checks_forbid(
    pre_migration_db: Connection,
    status: ReservationStatus,
    amount: str | None,
    refunded_at: str | None,
    receipt: str | None,
    check_name: str,
) -> None:
    """Unhappy path: each CHECK refuses, by its name, the refund that breaks it."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError, match=check_name):
        _set_refund(pre_migration_db, status, amount, refunded_at, receipt)


def test_migration_downgrade_drops_only_its_columns_and_keeps_the_rows(
    pre_migration_db: Connection,
) -> None:
    """Edge case: a stored refund goes away with its columns; the rest of the rows stays."""
    before = pre_migration_db.execute(KEPT).all()
    columns_before = set(_columns(pre_migration_db))
    _migrate(pre_migration_db, "upgrade")
    _set_refund(
        pre_migration_db,
        ReservationStatus.cancelled,
        "40000.00",
        "2027-02-20 15:00:00",
        "NEQUI-123",
    )
    checks_before = _checks(pre_migration_db)

    _migrate(pre_migration_db, "downgrade")

    assert set(_columns(pre_migration_db)) == columns_before
    assert checks_before - _checks(pre_migration_db) == CHECKS
    assert pre_migration_db.execute(KEPT).all() == before


def _postgresql_statements(step: str) -> list[str]:
    """Returns the lines a migration step writes for PostgreSQL, the blank ones left out."""
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(MIGRATION))[step]()
    return [line.strip() for line in buffer.getvalue().splitlines() if line.strip()]


def test_postgresql_upgrade_adds_the_columns_and_checks_in_place() -> None:
    """Edge case: PostgreSQL gets seven ALTER TABLE and never a new table with the rows copied."""
    assert _postgresql_statements("upgrade") == [
        "ALTER TABLE reservations ADD COLUMN refund_amount NUMERIC(10, 2);",
        "ALTER TABLE reservations ADD COLUMN refunded_at TIMESTAMP WITH TIME ZONE;",
        "ALTER TABLE reservations ADD COLUMN refund_receipt VARCHAR(100);",
        "ALTER TABLE reservations ADD CONSTRAINT ck_reservations_refund_amount_positive "
        "CHECK (refund_amount > 0);",
        "ALTER TABLE reservations ADD CONSTRAINT ck_reservations_refund_only_if_cancelled "
        "CHECK (refund_amount IS NULL OR status = 'cancelled');",
        "ALTER TABLE reservations ADD CONSTRAINT ck_reservations_refunded_with_receipt "
        "CHECK ((refunded_at IS NULL) = (refund_receipt IS NULL));",
        "ALTER TABLE reservations ADD CONSTRAINT ck_reservations_refunded_only_if_due "
        "CHECK (refunded_at IS NULL OR refund_amount IS NOT NULL);",
    ]


def test_postgresql_downgrade_drops_the_checks_and_then_the_columns() -> None:
    """Edge case: the four CHECKs go by name before the columns they read."""
    assert _postgresql_statements("downgrade") == [
        "ALTER TABLE reservations DROP CONSTRAINT ck_reservations_refunded_only_if_due;",
        "ALTER TABLE reservations DROP CONSTRAINT ck_reservations_refunded_with_receipt;",
        "ALTER TABLE reservations DROP CONSTRAINT ck_reservations_refund_only_if_cancelled;",
        "ALTER TABLE reservations DROP CONSTRAINT ck_reservations_refund_amount_positive;",
        "ALTER TABLE reservations DROP COLUMN refund_receipt;",
        "ALTER TABLE reservations DROP COLUMN refunded_at;",
        "ALTER TABLE reservations DROP COLUMN refund_amount;",
    ]
