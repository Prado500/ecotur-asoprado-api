"""Tests for the reservations table: one service, one date, one live reservation (BE-19), and one
pending reservation per tourist (BE-70, ADR-0028).

Three views. The suite's own database (db_session, foreign keys on) is built from the models, so
it shows what they declare: the partial unique index of ADR-0002 and the RESTRICT keys. A SQLite
database of its own runs the migration, as in test_migration_verification_sent_at.py. And the
migration's SQL for PostgreSQL is written without a database (Alembic's offline mode), so the
WHERE of the index and the reservation_status type are checked as PostgreSQL would receive them.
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
from sqlalchemy import Connection, create_engine, delete, func, inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.db.database import Base
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, TouristService
from app.models.user import User

VERSIONS = Path(__file__).resolve().parents[1] / "alembic" / "versions"
MIGRATION = VERSIONS / "b19c3f5a7b32_reservations.py"
ONE_PENDING_MIGRATION = VERSIONS / "b70a4c1e2d93_reservations_one_pending_per_user.py"
JUNE_20, JUNE_21 = date(2027, 6, 20), date(2027, 6, 21)
LIVE = [ReservationStatus.pending, ReservationStatus.confirmed]
FREED = [ReservationStatus.cancelled, ReservationStatus.expired]


def _package() -> TouristService:
    """Builds a transient package with valid values, not attached to any session."""
    return TouristService(
        name="Paquete De Prueba Automatizada",
        base_price=Decimal("50000.00"),
        party_size=2,
        availability_mode=AvailabilityMode.date_ranges,
    )


def _reservation(
    service_id: int,
    user_id: int,
    *,
    day: date = JUNE_20,
    status: ReservationStatus = ReservationStatus.pending,
) -> Reservation:
    """Builds a transient reservation with valid values for the given service and user."""
    return Reservation(
        service_id=service_id,
        user_id=user_id,
        reservation_date=day,
        status=status,
        total_amount=Decimal("50000.00"),
        party_size_snapshot=2,
        expires_at=datetime(2027, 6, 1, 12, 30, tzinfo=UTC),
    )


async def _stored_package(db_session: AsyncSession) -> TouristService:
    """Commits a package and returns it."""
    package = _package()
    db_session.add(package)
    await db_session.commit()
    return package


async def _count(db_session: AsyncSession, model: type[Base]) -> int:
    """Counts the rows of a model's table as the test's session sees them."""
    result = await db_session.execute(select(func.count()).select_from(model))
    return result.scalar_one()


async def _refused(db_session: AsyncSession, row: Reservation) -> None:
    """Asserts the database refuses the row, and leaves the session usable."""
    db_session.add(row)
    with pytest.raises(IntegrityError):
        await db_session.commit()
    await db_session.rollback()


# === What the models declare, on the suite's database ===


async def test_a_pending_reservation_is_stored_with_both_timestamps(db_session, persist_user):
    """Happy path: the database fills created_at and updated_at."""
    user = await persist_user()
    package = await _stored_package(db_session)
    reservation = _reservation(package.id, user.id)
    db_session.add(reservation)
    await db_session.commit()

    await db_session.refresh(reservation)

    assert reservation.status is ReservationStatus.pending
    assert reservation.created_at is not None
    assert reservation.updated_at is not None


@pytest.mark.parametrize("held_by", LIVE)
@pytest.mark.parametrize("second", LIVE)
async def test_a_second_live_reservation_of_the_same_service_and_date_is_refused(
    db_session, persist_user, held_by, second
):
    """Unhappy path: while one is pending or confirmed, the index refuses another one."""
    user, other = await persist_user(), await persist_user()
    package = await _stored_package(db_session)
    db_session.add(_reservation(package.id, user.id, status=held_by))
    await db_session.commit()

    await _refused(db_session, _reservation(package.id, other.id, status=second))

    assert await _count(db_session, Reservation) == 1


@pytest.mark.parametrize("freed_by", FREED)
async def test_a_cancelled_or_expired_reservation_frees_its_date(
    db_session, persist_user, freed_by
):
    """Edge case: the index only covers live states, so the date can be booked again."""
    user = await persist_user()
    package = await _stored_package(db_session)
    db_session.add_all(
        [
            _reservation(package.id, user.id, status=freed_by),
            _reservation(package.id, user.id, status=freed_by),
        ]
    )
    await db_session.commit()

    db_session.add(_reservation(package.id, user.id))
    await db_session.commit()

    assert await _count(db_session, Reservation) == 3


async def test_another_date_or_another_service_is_independent(db_session, persist_user):
    """Edge case: the index is on the pair; the same date of another service is free too."""
    users = [await persist_user() for _ in range(3)]
    package = await _stored_package(db_session)
    other = await _stored_package(db_session)
    db_session.add_all(
        [
            _reservation(package.id, users[0].id),
            _reservation(package.id, users[1].id, day=JUNE_21),
            _reservation(other.id, users[2].id),
        ]
    )
    await db_session.commit()

    assert await _count(db_session, Reservation) == 3


async def test_a_second_pending_reservation_of_the_same_tourist_is_refused(
    db_session, persist_user
):
    """Unhappy path: a tourist holds one pending reservation, of any service and date."""
    user = await persist_user()
    package = await _stored_package(db_session)
    other = await _stored_package(db_session)
    db_session.add(_reservation(package.id, user.id))
    await db_session.commit()

    await _refused(db_session, _reservation(other.id, user.id, day=JUNE_21))

    assert await _count(db_session, Reservation) == 1


async def test_a_tourist_keeps_one_pending_and_any_number_in_other_states(db_session, persist_user):
    """Edge case: the tourist's index covers pending only; the other states do not count."""
    user = await persist_user()
    package = await _stored_package(db_session)
    db_session.add_all(
        [
            _reservation(package.id, user.id, day=date(2027, 6, day), status=status)
            for day, status in [
                (1, ReservationStatus.confirmed),
                (2, ReservationStatus.confirmed),
                (3, ReservationStatus.cancelled),
                (4, ReservationStatus.expired),
                (5, ReservationStatus.expired),
                (6, ReservationStatus.pending),
            ]
        ]
    )
    await db_session.commit()

    assert await _count(db_session, Reservation) == 6


async def test_a_reservation_of_a_missing_service_or_user_is_refused(db_session, persist_user):
    """Unhappy path: both foreign keys point at stored rows."""
    user_id = (await persist_user()).id
    package_id = (await _stored_package(db_session)).id

    await _refused(db_session, _reservation(999, user_id))
    await _refused(db_session, _reservation(package_id, 999))

    assert await _count(db_session, Reservation) == 0


@pytest.mark.parametrize("owner", [TouristService, User])
async def test_deleting_the_service_or_the_user_of_a_reservation_is_refused(
    db_session, persist_user, owner
):
    """Unhappy path: ON DELETE RESTRICT; a reservation is never deleted with its owner."""
    user = await persist_user()
    package = await _stored_package(db_session)
    db_session.add(_reservation(package.id, user.id))
    await db_session.commit()
    owner_id = package.id if owner is TouristService else user.id

    with pytest.raises(IntegrityError):
        await db_session.execute(delete(owner).where(owner.id == owner_id))
    await db_session.rollback()

    assert await _count(db_session, Reservation) == 1
    assert await _count(db_session, owner) == 1


# === What the migration does, on a SQLite database of its own ===


def _migrate(connection: Connection, step: str, migration: Path = MIGRATION) -> None:
    """Runs upgrade() or downgrade() of a migration, with its own op."""
    functions = runpy.run_path(str(migration))
    with Operations.context(MigrationContext.configure(connection)):
        functions[step]()


def _insert(connection: Connection, status: str, day: str = "2027-06-20") -> None:
    """Inserts a reservation of service 1 by user 1 on the given day, in the given state."""
    connection.execute(
        text(
            "INSERT INTO reservations (service_id, user_id, reservation_date, status, "
            "total_amount, party_size_snapshot, expires_at) "
            "VALUES (1, 1, :day, :status, 50000, 2, '2027-06-01 12:30:00')"
        ),
        {"status": status, "day": day},
    )


def _add_the_index_on_id(connection: Connection) -> None:
    """Creates ix_reservations_id, which the table had from b19c3f5a7b32 until BE-80.

    The models no longer declare it (BE-80), so create_all leaves it out. The schema before
    each migration under test had it, and the downgrade of b19c3f5a7b32 drops it.
    """
    connection.execute(text("CREATE INDEX ix_reservations_id ON reservations (id)"))


@pytest.fixture
def pre_migration_db(make_user) -> Iterator[Connection]:
    """A SQLite database of its own with a user and a package, before the reservations table."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        _add_the_index_on_id(connection)
        connection.commit()
        with Session(connection) as session:
            session.add_all([make_user(), _package()])
            session.commit()
        _migrate(connection, "downgrade")
        connection.commit()
        yield connection
    engine.dispose()


def test_migration_creates_the_table_with_its_partial_index(pre_migration_db: Connection) -> None:
    """Happy path: after the upgrade a cancelled reservation and a pending one share a date."""
    assert "reservations" not in inspect(pre_migration_db).get_table_names()

    _migrate(pre_migration_db, "upgrade")
    _insert(pre_migration_db, "cancelled")
    _insert(pre_migration_db, "pending")

    count = pre_migration_db.execute(text("SELECT count(*) FROM reservations")).scalar_one()
    assert count == 2


def test_migration_index_refuses_a_second_live_reservation(pre_migration_db: Connection) -> None:
    """Unhappy path: the index the migration creates refuses a second live reservation."""
    _migrate(pre_migration_db, "upgrade")
    _insert(pre_migration_db, "pending")

    with pytest.raises(IntegrityError):
        _insert(pre_migration_db, "confirmed")


def test_migration_downgrade_drops_the_table_and_keeps_the_rest(
    pre_migration_db: Connection,
) -> None:
    """Edge case: the downgrade removes only the reservations table."""
    _migrate(pre_migration_db, "upgrade")

    _migrate(pre_migration_db, "downgrade")

    tables = set(inspect(pre_migration_db).get_table_names())
    assert "reservations" not in tables
    assert {"users", "tourist_services", "service_availability_windows"} <= tables


@pytest.fixture
def before_one_pending_db(make_user) -> Iterator[Connection]:
    """A SQLite database of its own with a user and a package, before the per-tourist index."""
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        Base.metadata.create_all(connection)
        _add_the_index_on_id(connection)
        connection.commit()
        with Session(connection) as session:
            session.add_all([make_user(), _package()])
            session.commit()
        _migrate(connection, "downgrade", ONE_PENDING_MIGRATION)
        connection.commit()
        yield connection
    engine.dispose()


def _index_names(connection: Connection) -> list[str]:
    """Returns the names of the indexes of reservations, sorted."""
    return sorted(str(index["name"]) for index in inspect(connection).get_indexes("reservations"))


def test_one_pending_migration_refuses_a_second_pending_of_a_tourist(
    before_one_pending_db: Connection,
) -> None:
    """Unhappy path: after the upgrade, the same tourist cannot hold two pending reservations."""
    _migrate(before_one_pending_db, "upgrade", ONE_PENDING_MIGRATION)
    _insert(before_one_pending_db, "pending")
    _insert(before_one_pending_db, "confirmed", day="2027-06-21")

    with pytest.raises(IntegrityError):
        _insert(before_one_pending_db, "pending", day="2027-06-22")


def test_one_pending_migration_downgrade_drops_only_its_index(
    before_one_pending_db: Connection,
) -> None:
    """Edge case: before the upgrade, and after a downgrade, two pending of one tourist fit."""
    assert _index_names(before_one_pending_db) == [
        "ix_reservations_id",
        "uq_reservation_active_service_date",
    ]
    _migrate(before_one_pending_db, "upgrade", ONE_PENDING_MIGRATION)
    _migrate(before_one_pending_db, "downgrade", ONE_PENDING_MIGRATION)

    _insert(before_one_pending_db, "pending")
    _insert(before_one_pending_db, "pending", day="2027-06-21")

    assert _index_names(before_one_pending_db) == [
        "ix_reservations_id",
        "uq_reservation_active_service_date",
    ]


# === The migration's SQL for PostgreSQL, written without a database ===


def _postgresql_sql(step: str, migration: Path = MIGRATION) -> str:
    """Returns the SQL a migration's upgrade() or downgrade() writes for PostgreSQL."""
    buffer = io.StringIO()
    context = MigrationContext.configure(
        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
    )
    with Operations.context(context):
        runpy.run_path(str(migration))[step]()
    return buffer.getvalue()


def test_postgresql_upgrade_creates_the_status_type_and_the_where_of_the_index() -> None:
    """Edge case: what SQLite cannot show, the type and the WHERE, is in the PostgreSQL SQL."""
    sql = _postgresql_sql("upgrade")

    assert (
        "CREATE TYPE reservation_status AS ENUM ('pending', 'confirmed', 'cancelled', 'expired');"
        in sql
    )
    assert (
        "CREATE UNIQUE INDEX uq_reservation_active_service_date ON reservations "
        "(service_id, reservation_date) WHERE status IN ('pending', 'confirmed');" in sql
    )
    assert sql.count("ON DELETE RESTRICT") == 2


def test_postgresql_downgrade_drops_the_status_type() -> None:
    """Edge case: the downgrade leaves no reservation_status type behind (ADR-0010)."""
    sql = _postgresql_sql("downgrade")

    assert "DROP TABLE reservations;" in sql
    assert "DROP TYPE reservation_status;" in sql


def test_postgresql_one_pending_migration_writes_the_where_and_drops_only_the_index() -> None:
    """Edge case: the WHERE SQLite cannot show is in the PostgreSQL SQL, both ways."""
    upgrade = _postgresql_sql("upgrade", ONE_PENDING_MIGRATION)
    downgrade = _postgresql_sql("downgrade", ONE_PENDING_MIGRATION)

    assert (
        "CREATE UNIQUE INDEX uq_reservation_one_pending_per_user ON reservations (user_id) "
        "WHERE status = 'pending';" in upgrade
    )
    assert "DROP INDEX uq_reservation_one_pending_per_user;" in downgrade
    assert "DROP TABLE" not in downgrade
