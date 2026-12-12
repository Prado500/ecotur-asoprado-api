"""Tests of ReservationRepository on the suite's database (BE-70, ADR-0028, ADR-0030).

Rows are seeded through the ORM, bypassing every rule. The clock is a parameter here: NOW is 15
Dec 2026, noon in Bogotá. What a rollback leaves shows what the repository did not commit.
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, TouristService
from app.repositories.reservation_repository import ReservationRepository

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)
DAY = date(2027, 1, 20)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired


async def _package(db_session) -> TouristService:
    """Commits a package in always and returns it."""
    package = TouristService(
        name="Ruta De Las Reservas Del Prado",
        base_price=Decimal("50000.00"),
        party_size=4,
        availability_mode=AvailabilityMode.always,
    )
    db_session.add(package)
    await db_session.commit()
    return package


def _reservation(
    service_id: int,
    user_id: int,
    *,
    day: date = DAY,
    status: ReservationStatus = PENDING,
    expires_at: datetime = NOW + timedelta(minutes=10),
) -> Reservation:
    """Builds a reservation with valid values; by default, pending and still payable."""
    return Reservation(
        service_id=service_id,
        user_id=user_id,
        reservation_date=day,
        status=status,
        total_amount=Decimal("50000.00"),
        party_size_snapshot=4,
        expires_at=expires_at,
    )


async def _seed(db_session, *rows: Reservation) -> list[int]:
    """Commits the rows and returns their ids, in the order given."""
    db_session.add_all(rows)
    await db_session.commit()
    return [row.id for row in rows]


async def _states(db_session) -> dict[int, ReservationStatus]:
    """Returns the status of every stored reservation, by id."""
    rows = await db_session.execute(select(Reservation.id, Reservation.status))
    return dict(rows.tuples().all())


async def test_add_flushes_the_reservation_without_committing_it(db_session, persist_user):
    """Happy path: the reservation gets its id at once; a rollback leaves no row."""
    user = await persist_user()
    package = await _package(db_session)
    repository = ReservationRepository(db_session)

    reservation = await repository.add(_reservation(package.id, user.id))
    assert reservation.id is not None
    await db_session.rollback()

    assert await _states(db_session) == {}


async def test_add_lets_the_tourist_index_refuse_a_second_pending(db_session, persist_user):
    """Unhappy path: the flush meets the index, so the refusal comes from add itself."""
    user = await persist_user()
    package = await _package(db_session)
    await _seed(db_session, _reservation(package.id, user.id))

    with pytest.raises(IntegrityError):
        await ReservationRepository(db_session).add(
            _reservation(package.id, user.id, day=DAY + timedelta(days=1))
        )
    await db_session.rollback()

    assert list((await _states(db_session)).values()) == [PENDING]


async def test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else(
    db_session, persist_user
):
    """Happy path and edges: expires_at equal to now has ended; a paid or cancelled one keeps
    the expires_at of its window, already past, and stays as it is."""
    first, second = await persist_user(), await persist_user()
    package, other = await _package(db_session), await _package(db_session)
    past = NOW - timedelta(hours=1)
    ids = await _seed(
        db_session,
        _reservation(package.id, first.id, expires_at=NOW - timedelta(hours=3)),
        _reservation(other.id, second.id, day=DAY + timedelta(days=1), expires_at=NOW),
        _reservation(
            package.id, second.id, day=DAY + timedelta(days=2), status=CONFIRMED, expires_at=past
        ),
        _reservation(
            package.id, first.id, day=DAY + timedelta(days=3), status=CANCELLED, expires_at=past
        ),
    )

    expired = await ReservationRepository(db_session).expire_overdue(NOW)
    await db_session.commit()

    assert expired == ids[:2]
    assert await _states(db_session) == {
        ids[0]: EXPIRED,
        ids[1]: EXPIRED,
        ids[2]: CONFIRMED,
        ids[3]: CANCELLED,
    }


async def test_expire_overdue_leaves_a_payable_pending_and_commits_nothing(
    db_session, persist_user
):
    """Edge case: a window that ends after now is untouched; a rollback undoes the rest."""
    first, second = await persist_user(), await persist_user()
    package = await _package(db_session)
    ids = await _seed(
        db_session,
        _reservation(package.id, first.id, expires_at=NOW + timedelta(microseconds=1)),
        _reservation(package.id, second.id, day=DAY + timedelta(days=1), expires_at=NOW),
    )

    expired = await ReservationRepository(db_session).expire_overdue(NOW)
    await db_session.rollback()

    assert expired == [ids[1]]
    assert await _states(db_session) == {ids[0]: PENDING, ids[1]: PENDING}


@pytest.mark.parametrize(
    ("status", "expires_at", "expected"),
    [
        pytest.param(PENDING, NOW + timedelta(minutes=1), True, id="pending-payable"),
        pytest.param(PENDING, NOW, False, id="pending-ended-now"),
        pytest.param(EXPIRED, NOW + timedelta(minutes=1), False, id="expired"),
        pytest.param(CONFIRMED, NOW + timedelta(minutes=1), False, id="confirmed"),
    ],
)
async def test_has_unpaid_sees_only_a_payable_pending(
    db_session, persist_user, status, expires_at, expected
):
    """Edges: an ended window is no longer unpaid, even while its status still says pending."""
    user, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    await _seed(db_session, _reservation(package.id, user.id, status=status, expires_at=expires_at))
    repository = ReservationRepository(db_session)

    assert await repository.has_unpaid(user.id, NOW) is expected
    assert await repository.has_unpaid(other.id, NOW) is False


@pytest.mark.parametrize(
    ("status", "expires_at", "expected"),
    [
        pytest.param(PENDING, NOW + timedelta(minutes=1), True, id="pending-payable"),
        pytest.param(CONFIRMED, NOW - timedelta(days=1), True, id="confirmed"),
        pytest.param(PENDING, NOW, False, id="pending-ended-now"),
        pytest.param(EXPIRED, NOW + timedelta(minutes=1), False, id="expired"),
        pytest.param(CANCELLED, NOW + timedelta(minutes=1), False, id="cancelled"),
    ],
)
async def test_holds_date_sees_only_live_reservations(
    db_session, persist_user, status, expires_at, expected
):
    """Edges: a confirmed one holds its date whatever its expires_at; an ended pending, none."""
    user = await persist_user()
    package, other = await _package(db_session), await _package(db_session)
    await _seed(db_session, _reservation(package.id, user.id, status=status, expires_at=expires_at))
    repository = ReservationRepository(db_session)

    assert await repository.holds_date(package.id, DAY, NOW) is expected
    assert await repository.holds_date(package.id, DAY + timedelta(days=1), NOW) is False
    assert await repository.holds_date(other.id, DAY, NOW) is False


async def test_count_expired_unpaid_counts_the_ended_windows_of_the_last_hours(
    db_session, persist_user
):
    """Edges: (since, now] by expires_at; pending and expired count, paid or cancelled do not."""
    user, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    since = NOW - timedelta(hours=24)
    days = iter(DAY + timedelta(days=n) for n in range(10))
    await _seed(
        db_session,
        _reservation(package.id, user.id, day=next(days), status=EXPIRED, expires_at=since),
        _reservation(
            package.id,
            user.id,
            day=next(days),
            status=EXPIRED,
            expires_at=since + timedelta(microseconds=1),
        ),
        _reservation(package.id, user.id, day=next(days), status=EXPIRED, expires_at=NOW),
        _reservation(package.id, user.id, day=next(days), expires_at=NOW - timedelta(hours=1)),
        _reservation(
            package.id,
            user.id,
            day=next(days),
            status=CONFIRMED,
            expires_at=NOW - timedelta(hours=1),
        ),
        _reservation(
            package.id,
            user.id,
            day=next(days),
            status=CANCELLED,
            expires_at=NOW - timedelta(hours=1),
        ),
        _reservation(
            package.id,
            other.id,
            day=next(days),
            status=EXPIRED,
            expires_at=NOW - timedelta(hours=1),
        ),
    )
    repository = ReservationRepository(db_session)

    assert await repository.count_expired_unpaid(user.id, since, NOW) == 3
    assert await repository.count_expired_unpaid(other.id, since, NOW) == 1


async def test_a_payable_pending_is_not_counted_as_expired(db_session, persist_user):
    """Edge case: a window that has not ended yet is not an unpaid expiry."""
    user = await persist_user()
    package = await _package(db_session)
    await _seed(
        db_session, _reservation(package.id, user.id, expires_at=NOW + timedelta(seconds=1))
    )

    since = NOW - timedelta(hours=24)
    assert await ReservationRepository(db_session).count_expired_unpaid(user.id, since, NOW) == 0


async def test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist(
    db_session, persist_user
):
    """Happy path and edges: from first_day on, live only, this package only, by date."""
    first, second, third = [await persist_user() for _ in range(3)]
    package, other = await _package(db_session), await _package(db_session)
    late, early, before, ended, freed, elsewhere = await _seed(
        db_session,
        _reservation(package.id, first.id, day=DAY + timedelta(days=5), status=CONFIRMED),
        _reservation(package.id, second.id, day=DAY),
        _reservation(package.id, third.id, day=DAY - timedelta(days=1), status=CONFIRMED),
        _reservation(package.id, third.id, day=DAY + timedelta(days=1), expires_at=NOW),
        _reservation(package.id, first.id, day=DAY + timedelta(days=2), status=EXPIRED),
        _reservation(other.id, first.id, day=DAY + timedelta(days=3), status=CONFIRMED),
    )
    db_session.expunge_all()

    live = await ReservationRepository(db_session).live_from(package.id, DAY, NOW)

    assert [(row.id, row.user.cedula) for row in live] == [
        (early, second.cedula),
        (late, first.cedula),
    ]
