"""Tests for the BE-19 availability schema: when a package can be booked, and its windows.

Two databases. The suite's own (db_session) is built from the models, so it shows what the
models declare. A SQLite database of its own runs the migration, as in
test_migration_verification_sent_at.py: two packages are written with the full schema, the
downgrade removes what the migration adds and the upgrade adds it back, so the test reads what
the upgrade leaves in the packages it finds and what a package inserted afterwards gets. And
the migration's SQL for PostgreSQL is written without a database (Alembic's offline mode), so the
type, the CHECKs and the fill are checked as PostgreSQL would receive them.
"""

import io
import runpy
import sqlite3
from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, create_engine, delete, func, inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService

MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "b19b2d4e6a10_tourist_services_availability.py"
)
FOUND = ["Paquete Que Ya Existia Uno", "Paquete Que Ya Existia Dos"]
JUNE_7, JUNE_12, JUNE_15, JUNE_16 = (date(2027, 6, day) for day in (7, 12, 15, 16))


def _package(name: str = "Paquete De Prueba Automatizada", **overrides: Any) -> TouristService:
    """Builds a transient package in date_ranges, not attached to any session."""
    return TouristService(
        name=name,
        base_price=Decimal("50000.00"),
        party_size=2,
        availability_mode=AvailabilityMode.date_ranges,
        **overrides,
    )


async def _stored_package(db_session: AsyncSession) -> TouristService:
    """Commits a package with no lead time given and returns it."""
    package = _package()
    db_session.add(package)
    await db_session.commit()
    return package


async def _count(db_session: AsyncSession, model: type[Base]) -> int:
    """Counts the rows of a model's table as the test's session sees them."""
    result = await db_session.execute(select(func.count()).select_from(model))
    return result.scalar_one()


def _broken_constraint(refused: pytest.ExceptionInfo[IntegrityError]) -> str:
    """Names the kind of constraint a refused row broke, by SQLite's code and not its message."""
    error = refused.value.orig
    assert isinstance(error, sqlite3.IntegrityError)
    return error.sqlite_errorname


# === What the models declare, on the suite's database ===


async def test_a_new_package_is_born_with_a_one_day_lead_and_no_window(db_session):
    """Happy path: the package keeps the mode it names, and the database fills a lead of 1."""
    package = await _stored_package(db_session)

    await db_session.refresh(package)

    assert (package.availability_mode, package.min_lead_days) == (AvailabilityMode.date_ranges, 1)
    assert await _count(db_session, ServiceAvailabilityWindow) == 0


async def test_a_package_that_names_no_mode_is_refused(db_session):
    """Unhappy path: the column has no default (ADR-0033), so a row without a mode is refused."""
    with pytest.raises(IntegrityError) as refused:
        await db_session.execute(
            text(
                "INSERT INTO tourist_services (name, category, base_price, party_size, "
                "is_available) VALUES ('Paquete Sin Modo', 'otro', 50000, 2, 0)"
            )
        )

    await db_session.rollback()
    assert _broken_constraint(refused) == "SQLITE_CONSTRAINT_NOTNULL"
    assert await _count(db_session, TouristService) == 0


@pytest.mark.parametrize("lead", [0, -1])
async def test_a_lead_time_below_one_day_is_refused(db_session, lead):
    """Unhappy path: the CHECK refuses 0 and a negative lead time, and nothing is stored."""
    db_session.add(_package(min_lead_days=lead))

    with pytest.raises(IntegrityError) as refused:
        await db_session.commit()

    await db_session.rollback()
    assert _broken_constraint(refused) == "SQLITE_CONSTRAINT_CHECK"
    assert await _count(db_session, TouristService) == 0


async def test_a_window_that_ends_before_it_starts_is_refused(db_session):
    """Unhappy path: the CHECK refuses a window whose last day comes before its first."""
    package = await _stored_package(db_session)
    db_session.add(
        ServiceAvailabilityWindow(service_id=package.id, start_date=JUNE_16, end_date=JUNE_7)
    )

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()
    assert await _count(db_session, ServiceAvailabilityWindow) == 0


async def test_a_window_of_a_missing_package_is_refused(db_session):
    """Unhappy path: a window must belong to a stored package."""
    db_session.add(ServiceAvailabilityWindow(service_id=999, start_date=JUNE_7, end_date=JUNE_16))

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()
    assert await _count(db_session, ServiceAvailabilityWindow) == 0


async def test_single_dates_and_overlapping_windows_are_stored(db_session):
    """Edge case: a single date is a one-day window, and the database stores two that overlap.

    The application never sends two overlapping windows of one package (ADR-0027); the rule
    lives in the application only, so this one still holds in the database.
    """
    package = await _stored_package(db_session)
    spans = [(JUNE_12, JUNE_12), (JUNE_15, JUNE_15), (JUNE_7, JUNE_16)]
    db_session.add_all(
        ServiceAvailabilityWindow(service_id=package.id, start_date=start, end_date=end)
        for start, end in spans
    )
    await db_session.commit()

    window = ServiceAvailabilityWindow
    result = await db_session.execute(
        select(window.start_date, window.end_date).order_by(window.id)
    )
    assert [tuple(row) for row in result] == spans


async def test_deleting_a_package_row_deletes_its_windows(db_session):
    """Edge case: ON DELETE CASCADE removes the windows in the database, as with the images."""
    package = await _stored_package(db_session)
    db_session.add(
        ServiceAvailabilityWindow(service_id=package.id, start_date=JUNE_7, end_date=JUNE_16)
    )
    await db_session.commit()

    await db_session.execute(delete(TouristService).where(TouristService.id == package.id))
    await db_session.commit()

    assert await _count(db_session, ServiceAvailabilityWindow) == 0


# === What the migration does, on a SQLite database of its own ===


def _migrate(connection: Connection, step: str) -> None:
    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
    migration = runpy.run_path(str(MIGRATION))
    with Operations.context(MigrationContext.configure(connection)):
        migration[step]()


def _availability(connection: Connection) -> list[tuple[str, str, int]]:
    """Reads each package's name, availability mode and lead time, in insertion order."""
    rows = connection.execute(
        text("SELECT name, availability_mode, min_lead_days FROM tourist_services ORDER BY id")
    )
    return [(name, mode, lead) for name, mode, lead in rows]


def _columns(connection: Connection) -> set[str]:
    """Names the columns of tourist_services."""
    return {column["name"] for column in inspect(connection).get_columns("tourist_services")}


def _add_the_index_on_id(connection: Connection) -> None:
    """Creates ix_service_availability_windows_id, which the table had until BE-80.

    The models no longer declare it (BE-80), so create_all leaves it out; the downgrade of the
    migration under test drops it.
    """
    connection.execute(
        text("CREATE INDEX ix_service_availability_windows_id ON service_availability_windows (id)")
    )


@pytest.fixture
def pre_migration_db() -> Iterator[Connection]:
    """A SQLite database of its own with two packages, on the schema before the migration."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        _add_the_index_on_id(connection)
        connection.commit()
        with Session(connection) as session:
            session.add_all(_package(name) for name in FOUND)
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_migration_leaves_the_packages_it_finds_in_always(pre_migration_db: Connection) -> None:
    """Happy path: every package stored before BE-19 stays bookable any day, one day ahead."""
    assert {"availability_mode", "min_lead_days"} & _columns(pre_migration_db) == set()

    _migrate(pre_migration_db, "upgrade")

    assert _availability(pre_migration_db) == [(name, "always", 1) for name in FOUND]


def test_migration_gives_a_package_inserted_later_date_ranges(
    pre_migration_db: Connection,
) -> None:
    """Edge case: a package inserted after the upgrade, naming neither column, has no dates."""
    _migrate(pre_migration_db, "upgrade")

    pre_migration_db.execute(
        text(
            "INSERT INTO tourist_services (name, category, base_price, party_size, is_available) "
            "VALUES ('Paquete Creado Despues', 'otro', 50000, 2, 0)"
        )
    )

    assert _availability(pre_migration_db) == [
        *[(name, "always", 1) for name in FOUND],
        ("Paquete Creado Despues", "date_ranges", 1),
    ]


def test_migration_refuses_a_lead_time_below_one_day(pre_migration_db: Connection) -> None:
    """Unhappy path: after the upgrade the CHECK is in the table the migration built."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError):
        pre_migration_db.execute(text("UPDATE tourist_services SET min_lead_days = 0"))


def test_migration_refuses_a_window_that_ends_before_it_starts(
    pre_migration_db: Connection,
) -> None:
    """Unhappy path: the windows table is born with its CHECK."""
    _migrate(pre_migration_db, "upgrade")

    with pytest.raises(IntegrityError):
        pre_migration_db.execute(
            text(
                "INSERT INTO service_availability_windows (service_id, start_date, end_date) "
                "VALUES (1, '2027-06-16', '2027-06-07')"
            )
        )


def test_migration_downgrade_drops_what_it_added_and_keeps_the_packages(
    pre_migration_db: Connection,
) -> None:
    """Edge case: the downgrade removes the table, both columns and the CHECK; packages stay."""
    _migrate(pre_migration_db, "upgrade")

    _migrate(pre_migration_db, "downgrade")

    inspector = inspect(pre_migration_db)
    assert "service_availability_windows" not in inspector.get_table_names()
    assert {"availability_mode", "min_lead_days"} & _columns(pre_migration_db) == set()
    assert inspector.get_check_constraints("tourist_services") == []
    names = pre_migration_db.execute(text("SELECT name FROM tourist_services ORDER BY id"))
    assert list(names.scalars()) == FOUND


# === The migration's SQL for PostgreSQL, written without a database ===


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


def test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always() -> None:
    """Edge case: the type and both CHECKs reach PostgreSQL; the fill runs after the column."""
    sql = _postgresql_sql("upgrade")

    add_column = (
        "ALTER TABLE tourist_services ADD COLUMN availability_mode availability_mode "
        "DEFAULT 'date_ranges' NOT NULL;"
    )
    fill = "UPDATE tourist_services SET availability_mode = 'always';"
    assert "CREATE TYPE availability_mode AS ENUM ('always', 'date_ranges');" in sql
    assert sql.index(add_column) < sql.index(fill)
    assert (
        "ALTER TABLE tourist_services ADD CONSTRAINT "
        "ck_tourist_services_min_lead_days_at_least_one CHECK (min_lead_days >= 1);" in sql
    )
    assert (
        "CONSTRAINT ck_service_availability_windows_end_not_before_start "
        "CHECK (end_date >= start_date)" in sql
    )


def test_postgresql_downgrade_drops_the_availability_mode_type() -> None:
    """Edge case: the downgrade leaves no availability_mode type behind (ADR-0010)."""
    sql = _postgresql_sql("downgrade")

    assert "DROP TABLE service_availability_windows;" in sql
    assert "DROP TYPE availability_mode;" in sql
