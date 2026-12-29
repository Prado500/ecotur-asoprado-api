"""Tests for the BE-96 migration: service_daily_views, the views of each package by day.

The migration runs on a SQLite database of its own, as in test_migration_payment_attempts.py: the
full schema is created with two packages, a tourist and a reservation in it, the downgrade drops
the table, and each test runs the upgrade and writes rows by SQL, so the database itself is what
refuses them (ADR-0044, ADR-0002). The SQL for PostgreSQL is checked too, written by Alembic
without a database.
"""

import io
import runpy
from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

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
    / "b96e4a2d7c15_service_daily_views.py"
)
TABLE = "service_daily_views"
BOOKED_PACKAGE = 1
UNBOOKED_PACKAGE = 2
UNKNOWN_PACKAGE = 999


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _add_views(connection: Connection, service_id: int, day: str, views: int = 1) -> None:
    """Inserts the count of a package on a day, by SQL and bypassing every rule."""
    connection.execute(
        text(
            "INSERT INTO service_daily_views (service_id, view_date, views) "
            "VALUES (:service_id, :view_date, :views)"
        ),
        {"service_id": service_id, "view_date": day, "views": views},
    )


def _stored_views(connection: Connection) -> list[tuple[Any, ...]]:
    """Returns every row of the table, by package and day."""
    rows = connection.execute(
        text(
            "SELECT service_id, view_date, views FROM service_daily_views "
            "ORDER BY service_id, view_date"
        )
    )
    return [tuple(row) for row in rows]


def _other_tables(connection: Connection) -> dict[str, list[tuple[Any, ...]]]:
    """Returns the rows of every table but the one under test, as the database stores them."""
    return {
        name: [tuple(row) for row in connection.execute(text(f"SELECT * FROM {name} ORDER BY id"))]
        for name in inspect(connection).get_table_names()
        if name != TABLE
    }


@pytest.fixture
def pre_migration_db() -> Iterator[Connection]:
    """A SQLite database of its own, on the schema before the migration.

    It has two packages, a tourist and a reservation of the first package. The second one has no
    reservation, so nothing but its views can keep it from being deleted.
    """
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda dbapi, _: dbapi.execute("PRAGMA foreign_keys=ON"))
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        connection.commit()
        with Session(connection) as session:
            booked, unbooked = (
                TouristService(
                    id=service_id,
                    name=name,
                    base_price=Decimal("50000.00"),
                    party_size=2,
                    availability_mode=AvailabilityMode.always,
                )
                for service_id, name in (
                    (BOOKED_PACKAGE, "Paquete Con Reserva"),
                    (UNBOOKED_PACKAGE, "Paquete Sin Reserva"),
                )
            )
            tourist = User(
                cedula="1000000001",
                email="turista@test.com",
                first_name="Ana",
                last_name="Diaz",
                password_hash="test-hash",
            )
            reservation = Reservation(
                service=booked,
                user=tourist,
                reservation_date=date(2027, 1, 5),
                status=ReservationStatus.pending,
                total_amount=Decimal("50000.00"),
                party_size_snapshot=2,
                expires_at=datetime(2026, 12, 29, 20, 0, tzinfo=UTC),
            )
            session.add_all([unbooked, reservation])
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_upgrade_creates_the_table_empty_and_changes_no_other_row(
    pre_migration_db: Connection,
) -> None:
    """Happy path: no table before; after, it is there and empty, and the other rows are equal."""
    assert TABLE not in inspect(pre_migration_db).get_table_names()
    before = _other_tables(pre_migration_db)
    assert {name: len(rows) for name, rows in before.items() if rows} == {
        "tourist_services": 2,
        "users": 1,
        "reservations": 1,
    }

    _migrate(pre_migration_db, "upgrade")

    assert _stored_views(pre_migration_db) == []
    assert _other_tables(pre_migration_db) == before


def test_upgrade_creates_three_required_columns_and_no_index(pre_migration_db: Connection) -> None:
    """Edge case: every column is NOT NULL and has no default; the key is the only index."""
    _migrate(pre_migration_db, "upgrade")

    inspector = inspect(pre_migration_db)
    assert [
        (column["name"], column["nullable"], column["default"])
        for column in inspector.get_columns(TABLE)
    ] == [("service_id", False, None), ("view_date", False, None), ("views", False, None)]
    assert inspector.get_pk_constraint(TABLE)["constrained_columns"] == ["service_id", "view_date"]
    assert inspector.get_indexes(TABLE) == []


def test_upgrade_refuses_a_package_and_a_day_twice(pre_migration_db: Connection) -> None:
    """Unhappy path: a package has one count for each day."""
    _migrate(pre_migration_db, "upgrade")
    _add_views(pre_migration_db, BOOKED_PACKAGE, "2026-12-29", views=7)

    with pytest.raises(IntegrityError):
        _add_views(pre_migration_db, BOOKED_PACKAGE, "2026-12-29")

    assert _stored_views(pre_migration_db) == [(BOOKED_PACKAGE, "2026-12-29", 7)]


def test_upgrade_admits_the_day_of_another_package_and_another_day(
    pre_migration_db: Connection,
) -> None:
    """Edge case: neither the day nor the package is unique on its own."""
    _migrate(pre_migration_db, "upgrade")

    _add_views(pre_migration_db, BOOKED_PACKAGE, "2026-12-29", views=1)
    _add_views(pre_migration_db, UNBOOKED_PACKAGE, "2026-12-29", views=2)
    _add_views(pre_migration_db, BOOKED_PACKAGE, "2026-12-30", views=3)

    assert _stored_views(pre_migration_db) == [
        (BOOKED_PACKAGE, "2026-12-29", 1),
        (BOOKED_PACKAGE, "2026-12-30", 3),
        (UNBOOKED_PACKAGE, "2026-12-29", 2),
    ]


def test_upgrade_refuses_the_views_of_an_unknown_package(pre_migration_db: Connection) -> None:
    """Unhappy path: a count belongs to a stored package."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError):
        _add_views(pre_migration_db, UNKNOWN_PACKAGE, "2026-12-29")

    assert _stored_views(pre_migration_db) == []


def test_upgrade_refuses_to_delete_a_package_with_views(pre_migration_db: Connection) -> None:
    """Unhappy path: deleting a package never deletes its views (ON DELETE RESTRICT).

    The package has no reservation, and without its views the same DELETE works: they are what
    keeps it.
    """
    _migrate(pre_migration_db, "upgrade")
    _add_views(pre_migration_db, UNBOOKED_PACKAGE, "2026-12-29", views=4)
    delete_package = text(f"DELETE FROM tourist_services WHERE id = {UNBOOKED_PACKAGE}")

    with pytest.raises(IntegrityError):
        pre_migration_db.execute(delete_package)

    assert _stored_views(pre_migration_db) == [(UNBOOKED_PACKAGE, "2026-12-29", 4)]
    pre_migration_db.execute(text("DELETE FROM service_daily_views"))
    assert pre_migration_db.execute(delete_package).rowcount == 1


def test_downgrade_drops_only_the_table(pre_migration_db: Connection) -> None:
    """Edge case: with views stored, the table goes; the packages and the reservation stay."""
    before = _other_tables(pre_migration_db)
    _migrate(pre_migration_db, "upgrade")
    _add_views(pre_migration_db, BOOKED_PACKAGE, "2026-12-29", views=5)

    _migrate(pre_migration_db, "downgrade")

    assert TABLE not in inspect(pre_migration_db).get_table_names()
    assert _other_tables(pre_migration_db) == before


def _postgresql_statements(step: str) -> list[str]:
    """Returns the lines a migration step writes for PostgreSQL, the blank ones left out."""
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(MIGRATION))[step]()
    return [line.strip() for line in buffer.getvalue().splitlines() if line.strip()]


def test_postgresql_upgrade_creates_the_composite_key_and_the_restrict() -> None:
    """Edge case: PostgreSQL gets one statement, and service_id is a plain integer, not SERIAL."""
    assert _postgresql_statements("upgrade") == [
        "CREATE TABLE service_daily_views (",
        "service_id INTEGER NOT NULL,",
        "view_date DATE NOT NULL,",
        "views INTEGER NOT NULL,",
        "PRIMARY KEY (service_id, view_date),",
        "FOREIGN KEY(service_id) REFERENCES tourist_services (id) ON DELETE RESTRICT",
        ");",
    ]


def test_postgresql_downgrade_drops_the_table() -> None:
    """Edge case: the downgrade is one statement and touches no other table."""
    assert _postgresql_statements("downgrade") == ["DROP TABLE service_daily_views;"]
