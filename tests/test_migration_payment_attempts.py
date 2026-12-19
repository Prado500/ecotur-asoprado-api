"""Tests for the BE-16 migration: payment_attempts, one row per attempt to pay a reservation.

The migration runs on a SQLite database of its own, as in test_migration_party_size.py: the full
schema is created with one reservation in it, the downgrade drops the table, and each test runs
the upgrade and writes rows by SQL, so the database itself is what refuses them (ADR-0034,
ADR-0002). The SQL for PostgreSQL is checked too, written by Alembic without a database.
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
    / "b16d2a7c4e91_payment_attempts.py"
)
INSERT = text(
    "INSERT INTO payment_attempts (reservation_id, reference, status, amount, refund_due) "
    "VALUES (:reservation_id, :reference, :status, :amount, :refund_due)"
)


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _attempt(
    connection: Connection,
    reference: str,
    *,
    status: str = "approved",
    amount: str = "50000.00",
    refund_due: bool = False,
) -> None:
    """Inserts an attempt to pay the one stored reservation, by SQL and bypassing every rule."""
    connection.execute(
        INSERT,
        {
            "reservation_id": 1,
            "reference": reference,
            "status": status,
            "amount": amount,
            "refund_due": refund_due,
        },
    )


@pytest.fixture
def pre_migration_db() -> Iterator[Connection]:
    """A SQLite database of its own with one reservation, on the schema before the migration."""
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda dbapi, _: dbapi.execute("PRAGMA foreign_keys=ON"))
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            package = TouristService(
                name="Paquete De La Migracion De Pagos",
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
                    expires_at=datetime(2026, 12, 18, 20, 0, tzinfo=UTC),
                )
            )
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_upgrade_creates_the_table_with_its_indexes(pre_migration_db: Connection) -> None:
    """Happy path: no table before; after, the table and its four unique indexes."""
    assert "payment_attempts" not in inspect(pre_migration_db).get_table_names()

    _migrate(pre_migration_db, "upgrade")

    indexes = inspect(pre_migration_db).get_indexes("payment_attempts")
    assert sorted((index["name"], index["unique"]) for index in indexes) == [
        ("ix_payment_attempts_gateway_transaction_id", 1),
        ("ix_payment_attempts_reference", 1),
        ("uq_payment_attempt_one_kept_approval", 1),
        ("uq_payment_attempt_one_pending", 1),
    ]


def test_upgrade_keeps_a_refused_attempt_next_to_the_approved_one(
    pre_migration_db: Connection,
) -> None:
    """Edge case: a declined attempt and an approved one of the same reservation both stay."""
    _migrate(pre_migration_db, "upgrade")

    _attempt(pre_migration_db, "ref-declined", status="declined")
    _attempt(pre_migration_db, "ref-approved")

    rows = pre_migration_db.execute(
        text("SELECT reference, status FROM payment_attempts ORDER BY id")
    ).all()
    assert [tuple(row) for row in rows] == [
        ("ref-declined", "declined"),
        ("ref-approved", "approved"),
    ]


def test_upgrade_refuses_a_second_kept_approval(pre_migration_db: Connection) -> None:
    """Unhappy path: a reservation keeps one approved payment; a second must wait for a refund."""
    _migrate(pre_migration_db, "upgrade")
    _attempt(pre_migration_db, "ref-first")

    with pytest.raises(IntegrityError):
        _attempt(pre_migration_db, "ref-second")


def test_upgrade_admits_a_second_approval_that_waits_for_a_refund(
    pre_migration_db: Connection,
) -> None:
    """Edge case: the second approval of a reservation is stored when it is marked refund_due."""
    _migrate(pre_migration_db, "upgrade")
    _attempt(pre_migration_db, "ref-first")

    _attempt(pre_migration_db, "ref-second", refund_due=True)

    count = pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar_one()
    assert count == 2


def test_upgrade_refuses_a_second_attempt_without_a_result(pre_migration_db: Connection) -> None:
    """Unhappy path: a reservation has one pending attempt at most; the open one is given back."""
    _migrate(pre_migration_db, "upgrade")
    _attempt(pre_migration_db, "ref-open", status="pending")

    with pytest.raises(IntegrityError):
        _attempt(pre_migration_db, "ref-another", status="pending")


def test_upgrade_admits_a_pending_attempt_next_to_ones_with_a_result(
    pre_migration_db: Connection,
) -> None:
    """Edge case: once its attempts have a result, a reservation may open a new one."""
    _migrate(pre_migration_db, "upgrade")
    _attempt(pre_migration_db, "ref-declined", status="declined")
    _attempt(pre_migration_db, "ref-refund", refund_due=True)

    _attempt(pre_migration_db, "ref-open", status="pending")

    count = pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar_one()
    assert count == 3


@pytest.mark.parametrize(
    ("status", "amount", "refund_due"),
    [("declined", "50000.00", True), ("approved", "0", False), ("approved", "-1", False)],
    ids=["refund-of-a-refusal", "zero-amount", "negative-amount"],
)
def test_upgrade_refuses_what_its_checks_forbid(
    pre_migration_db: Connection, status: str, amount: str, refund_due: bool
) -> None:
    """Unhappy path: only an approved payment waits for a refund, and no amount is zero or less."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError):
        _attempt(
            pre_migration_db, "ref-checked", status=status, amount=amount, refund_due=refund_due
        )


def test_upgrade_refuses_a_reference_used_twice(pre_migration_db: Connection) -> None:
    """Unhappy path: a reference names one attempt, as the gateway expects."""
    _migrate(pre_migration_db, "upgrade")
    _attempt(pre_migration_db, "ref-once", status="declined")

    with pytest.raises(IntegrityError):
        _attempt(pre_migration_db, "ref-once", status="declined")


def test_upgrade_refuses_to_delete_a_reservation_with_attempts(
    pre_migration_db: Connection,
) -> None:
    """Unhappy path: deleting a reservation never deletes its attempts (ON DELETE RESTRICT)."""
    _migrate(pre_migration_db, "upgrade")
    _attempt(pre_migration_db, "ref-kept", status="declined")

    with pytest.raises(IntegrityError):
        pre_migration_db.execute(text("DELETE FROM reservations"))


def test_downgrade_drops_the_table(pre_migration_db: Connection) -> None:
    """Edge case: after an upgrade and a downgrade, the table is gone and the reservation stays."""
    _migrate(pre_migration_db, "upgrade")
    _migrate(pre_migration_db, "downgrade")

    assert "payment_attempts" not in inspect(pre_migration_db).get_table_names()
    assert pre_migration_db.execute(text("SELECT count(*) FROM reservations")).scalar_one() == 1


def _postgresql_statements(step: str) -> list[str]:
    """Returns the lines a migration step writes for PostgreSQL, the blank ones left out."""
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(MIGRATION))[step]()
    return [line.strip() for line in buffer.getvalue().splitlines() if line.strip()]


def test_postgresql_upgrade_creates_the_type_the_checks_and_the_partial_indexes() -> None:
    """Edge case: PostgreSQL gets the native type, both CHECKs and both indexes with a WHERE."""
    statements = _postgresql_statements("upgrade")

    assert statements[0] == (
        "CREATE TYPE payment_status AS ENUM ('pending', 'approved', 'declined', 'voided', 'error');"
    )
    assert "CONSTRAINT ck_payment_attempts_amount_positive CHECK (amount > 0)," in statements
    assert (
        "CONSTRAINT ck_payment_attempts_refund_only_if_approved "
        "CHECK (status = 'approved' OR NOT refund_due)," in statements
    )
    assert "FOREIGN KEY(reservation_id) REFERENCES reservations (id) ON DELETE RESTRICT" in (
        statements
    )
    assert statements[-4:] == [
        "CREATE UNIQUE INDEX ix_payment_attempts_reference ON payment_attempts (reference);",
        "CREATE UNIQUE INDEX ix_payment_attempts_gateway_transaction_id "
        "ON payment_attempts (gateway_transaction_id);",
        "CREATE UNIQUE INDEX uq_payment_attempt_one_kept_approval ON payment_attempts "
        "(reservation_id) WHERE status = 'approved' AND NOT refund_due;",
        "CREATE UNIQUE INDEX uq_payment_attempt_one_pending ON payment_attempts "
        "(reservation_id) WHERE status = 'pending';",
    ]


def test_postgresql_downgrade_drops_the_indexes_the_table_and_the_type() -> None:
    """Edge case: the downgrade leaves nothing behind, the type included."""
    assert _postgresql_statements("downgrade") == [
        "DROP INDEX uq_payment_attempt_one_pending;",
        "DROP INDEX uq_payment_attempt_one_kept_approval;",
        "DROP INDEX ix_payment_attempts_gateway_transaction_id;",
        "DROP INDEX ix_payment_attempts_reference;",
        "DROP TABLE payment_attempts;",
        "DROP TYPE payment_status;",
    ]
