"""Tests of ReservationRepository on the suite's database (BE-70, ADR-0028, ADR-0030).

Rows are seeded through the ORM, bypassing every rule. The clock is a parameter here: NOW is 15
Dec 2026, noon in Bogotá. What a rollback leaves shows what the repository did not commit.
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, TouristService
from app.repositories.reservation_repository import (
    PackageReservations,
    ReservationCounts,
    ReservationRepository,
)

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)
DAY = date(2027, 1, 20)
VIEW_DAY = date(2026, 12, 10)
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


@pytest.mark.parametrize(
    ("status", "expires_at", "live"),
    [
        (PENDING, NOW + timedelta(seconds=1), True),
        (PENDING, NOW, False),
        (CONFIRMED, NOW - timedelta(days=1), True),
        (EXPIRED, NOW + timedelta(minutes=10), False),
        (CANCELLED, NOW + timedelta(minutes=10), False),
    ],
    ids=["payable-pending", "ended-pending", "confirmed", "expired", "cancelled"],
)
async def test_lock_says_whether_the_reservation_is_live_by_the_clock(
    db_session, persist_user, status, expires_at, live
):
    """Happy path and edges: live is decided as _holds_its_date does, not by the column."""
    user = await persist_user()
    package = await _package(db_session)
    [reservation_id] = await _seed(
        db_session, _reservation(package.id, user.id, status=status, expires_at=expires_at)
    )

    locked = await ReservationRepository(db_session).lock(reservation_id, NOW)

    assert locked is not None
    assert (locked.reservation.id, locked.reservation.status, locked.live) == (
        reservation_id,
        status,
        live,
    )


async def test_lock_loads_the_package_and_its_windows(db_session, persist_user):
    """Happy path: the package and its windows come loaded, so the caller can judge the date."""
    user = await persist_user()
    package = await _package(db_session)
    [reservation_id] = await _seed(db_session, _reservation(package.id, user.id))
    db_session.expunge_all()

    locked = await ReservationRepository(db_session).lock(reservation_id, NOW)

    assert locked is not None
    assert locked.reservation.service.id == package.id
    assert locked.reservation.service.availability_windows == []


async def test_lock_returns_none_for_an_unknown_id(db_session):
    """Unhappy path: no reservation has the id."""
    assert await ReservationRepository(db_session).lock(999, NOW) is None


async def test_lock_reads_the_row_for_update_on_postgresql(
    db_session, persist_user, sent_to_postgresql
):
    """Edge case: the read locks the row on PostgreSQL, where payments run concurrently."""
    user = await persist_user()
    package = await _package(db_session)
    [reservation_id] = await _seed(db_session, _reservation(package.id, user.id))
    db_session.expunge_all()

    await ReservationRepository(db_session).lock(reservation_id, NOW)

    reads = [sql for sql in sent_to_postgresql if "\nFROM reservations" in sql]
    assert len(reads) == 1
    assert reads[0].endswith("FOR UPDATE")


async def test_lock_replaces_a_stale_copy_the_session_holds(db_session, persist_user):
    """Edge case: another writer expired the row; the copy in the session still says pending."""
    user = await persist_user()
    package = await _package(db_session)
    held = _reservation(package.id, user.id)
    [reservation_id] = await _seed(db_session, held)
    await db_session.execute(
        update(Reservation).where(Reservation.id == reservation_id).values(status=EXPIRED),
        execution_options={"synchronize_session": False},
    )
    assert held.status is PENDING

    locked = await ReservationRepository(db_session).lock(reservation_id, NOW)

    assert locked is not None
    assert locked.reservation is held
    assert held.status is EXPIRED


async def test_confirm_marks_a_payable_pending_confirmed_without_committing(
    db_session, persist_user
):
    """Happy path: the column says confirmed; a rollback leaves the reservation pending."""
    user = await persist_user()
    package = await _package(db_session)
    [reservation_id] = await _seed(db_session, _reservation(package.id, user.id))
    repository = ReservationRepository(db_session)

    await repository.confirm(reservation_id)
    assert await _states(db_session) == {reservation_id: CONFIRMED}
    await db_session.rollback()

    assert await _states(db_session) == {reservation_id: PENDING}


async def test_confirm_revives_an_expired_reservation_whose_date_is_free(db_session, persist_user):
    """Edge case (B1): no live reservation holds the date, so the expired one takes it back."""
    user, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    expired, freed = await _seed(
        db_session,
        _reservation(package.id, user.id, status=EXPIRED, expires_at=NOW),
        _reservation(package.id, other.id, status=CANCELLED),
    )

    await ReservationRepository(db_session).confirm(expired)
    await db_session.commit()

    assert await _states(db_session) == {expired: CONFIRMED, freed: CANCELLED}


async def test_confirm_lets_the_index_refuse_an_expired_whose_date_was_taken(
    db_session, persist_user
):
    """Unhappy path (B1): another live reservation took the date; the error comes at once."""
    user, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    expired, taker = await _seed(
        db_session,
        _reservation(package.id, user.id, status=EXPIRED, expires_at=NOW),
        _reservation(package.id, other.id),
    )

    with pytest.raises(IntegrityError):
        await ReservationRepository(db_session).confirm(expired)
    await db_session.rollback()

    assert await _states(db_session) == {expired: EXPIRED, taker: PENDING}


async def _by_package(
    db_session,
    *,
    since: datetime | None = None,
    before: datetime | None = None,
    viewed_from: date | None = None,
    viewed_to: date | None = None,
) -> list[PackageReservations]:
    """Counts the reservations and the views of each package, of any day unless told otherwise."""
    return await ReservationRepository(db_session).count_by_package(
        NOW,
        created_since=since,
        created_before=before,
        viewed_from=viewed_from,
        viewed_to=viewed_to,
    )


async def test_count_by_package_counts_each_real_status(
    db_session, persist_package, persist_user, persist_reservation
):
    """Happy path and edge: a pending whose window ended counts as expired, by the clock."""
    package = await persist_package(name="Cabalgata Por La Ribera")
    seeds = [
        (PENDING, NOW + timedelta(seconds=1)),
        (PENDING, NOW),
        (CONFIRMED, NOW - timedelta(days=1)),
        (CANCELLED, NOW - timedelta(days=1)),
        (EXPIRED, NOW - timedelta(days=1)),
    ]
    for offset, (status, expires_at) in enumerate(seeds):
        await persist_reservation(
            package,
            await persist_user(),
            day=DAY + timedelta(days=offset),
            status=status,
            expires_at=expires_at,
        )

    rows = await _by_package(db_session)

    assert rows == [
        PackageReservations(
            id=package.id,
            name="Cabalgata Por La Ribera",
            base_price=Decimal("50000.00"),
            party_size=4,
            is_available=True,
            deleted_at=None,
            counts=ReservationCounts(pending=1, confirmed=1, cancelled=1, expired=2),
            confirmed_amount=Decimal("50000.00"),
            views=0,
        )
    ]


async def test_count_by_package_adds_the_frozen_price_of_the_confirmed_ones_of_each_package(
    db_session, persist_package, persist_user, persist_reservation
):
    """Happy path and edge: each package adds its own, and a later price changes no sum."""
    tourist = await persist_user()
    cheap = await persist_package(base_price=Decimal("60000.50"))
    dear = await persist_package(base_price=Decimal("85000.00"))
    for package, status, offset in [
        (cheap, CONFIRMED, 0),
        (cheap, CONFIRMED, 1),
        (cheap, PENDING, 2),
        (dear, CONFIRMED, 0),
        (dear, CANCELLED, 1),
        (dear, EXPIRED, 2),
    ]:
        await persist_reservation(
            package,
            tourist,
            day=DAY + timedelta(days=offset),
            status=status,
            expires_at=NOW + timedelta(minutes=10),
        )
    dear.base_price = Decimal("99000.00")
    await db_session.commit()

    rows = await _by_package(db_session)

    assert [(row.id, row.base_price, row.confirmed_amount) for row in rows] == [
        (cheap.id, Decimal("60000.50"), Decimal("120001.00")),
        (dear.id, Decimal("99000.00"), Decimal("85000.00")),
    ]


async def test_count_by_package_gives_zeros_to_a_package_without_reservations(
    db_session, persist_package
):
    """Edge case: the package comes, with counts and an amount in zero and never empty."""
    package = await persist_package()

    [row] = await _by_package(db_session)

    assert (row.id, row.counts) == (package.id, ReservationCounts(0, 0, 0, 0))
    assert str(row.confirmed_amount) == "0.00"


async def test_count_by_package_cuts_the_reservations_and_not_the_packages(
    db_session, persist_package, persist_user, persist_reservation
):
    """Edge case: the start is included and the end is not; a package with none still comes."""
    tourist = await persist_user()
    since, before = NOW - timedelta(days=2), NOW - timedelta(days=1)
    inside, outside = await persist_package(), await persist_package()
    for package, created_at, offset in [
        (inside, since, 0),
        (inside, before - timedelta(seconds=1), 1),
        (inside, before, 2),
        (outside, since - timedelta(seconds=1), 0),
        (outside, before, 1),
    ]:
        await persist_reservation(
            package,
            tourist,
            day=DAY + timedelta(days=offset),
            status=CONFIRMED,
            expires_at=NOW,
            created_at=created_at,
        )

    async def confirmed(**bounds: datetime) -> list[tuple[int, int, str]]:
        rows = await _by_package(db_session, **bounds)
        return [(row.id, row.counts.confirmed, str(row.confirmed_amount)) for row in rows]

    assert await confirmed(since=since, before=before) == [
        (inside.id, 2, "100000.00"),
        (outside.id, 0, "0.00"),
    ]
    assert await confirmed(since=since) == [
        (inside.id, 3, "150000.00"),
        (outside.id, 1, "50000.00"),
    ]
    assert await confirmed(before=before) == [
        (inside.id, 2, "100000.00"),
        (outside.id, 1, "50000.00"),
    ]


async def test_count_by_package_keeps_the_numbers_of_an_inactive_and_a_deleted_package(
    db_session, persist_package, persist_user, persist_reservation
):
    """Edge case (E1): neither loses its reservations; the rows go by id, not by name."""
    inactive = await persist_package(
        name="Zona De Pesca", base_price=Decimal("70000.00"), is_available=False
    )
    deleted = await persist_package(
        name="Avistamiento De Aves",
        base_price=Decimal("30000.00"),
        is_available=False,
        deleted_at=NOW - timedelta(days=3),
    )
    for package in (inactive, deleted):
        for offset, status in enumerate((CONFIRMED, PENDING)):
            await persist_reservation(
                package,
                await persist_user(),
                day=DAY + timedelta(days=offset),
                status=status,
                expires_at=NOW - timedelta(hours=1),
            )
    await db_session.refresh(deleted)
    assert deleted.deleted_at is not None

    rows = await _by_package(db_session)

    counts = ReservationCounts(pending=0, confirmed=1, cancelled=0, expired=1)
    assert [
        (row.id, row.is_available, row.deleted_at, row.counts, row.confirmed_amount) for row in rows
    ] == [
        (inactive.id, False, None, counts, Decimal("70000.00")),
        (deleted.id, False, deleted.deleted_at, counts, Decimal("30000.00")),
    ]


async def test_count_by_package_is_empty_without_packages(db_session):
    """Edge case: no package, no row."""
    assert await _by_package(db_session) == []


async def test_count_by_package_adds_a_reservation_once_whatever_its_payments(
    db_session, persist_package, persist_user, persist_reservation
):
    """Edge case (ADR-0036): one without payments and one with three each add their price once."""
    tourist = await persist_user()
    unpaid_row, paid_thrice = await persist_package(), await persist_package()
    await persist_reservation(unpaid_row, tourist, day=DAY, status=CONFIRMED, expires_at=NOW)
    reservation = await persist_reservation(
        paid_thrice, tourist, day=DAY, status=CONFIRMED, expires_at=NOW
    )
    db_session.add_all(
        PaymentAttempt(
            reservation_id=reservation.id,
            reference=reference,
            status=status,
            amount=reservation.total_amount,
            refund_due=refund_due,
        )
        for reference, status, refund_due in [
            ("ref-1", PaymentStatus.declined, False),
            ("ref-2", PaymentStatus.approved, False),
            ("ref-3", PaymentStatus.approved, True),
        ]
    )
    await db_session.commit()

    rows = await _by_package(db_session)

    once = ReservationCounts(pending=0, confirmed=1, cancelled=0, expired=0)
    assert [(row.id, row.counts, row.confirmed_amount) for row in rows] == [
        (unpaid_row.id, once, Decimal("50000.00")),
        (paid_thrice.id, once, Decimal("50000.00")),
    ]


async def test_count_by_package_is_one_ordered_statement_that_never_reads_payments(
    db_session, persist_package, sent_to_postgresql
):
    """Edge case: one statement sees one instant; SQLite gives this order even when not asked."""
    await persist_package()
    await persist_package()
    sent_to_postgresql.clear()

    await _by_package(db_session)

    assert len(sent_to_postgresql) == 1
    assert "service_daily_views" in sent_to_postgresql[0]
    assert "payment_attempts" not in sent_to_postgresql[0]
    assert "ORDER BY tourist_services.id" in sent_to_postgresql[0]


async def test_count_by_package_multiplies_neither_the_views_nor_the_reservations(
    db_session, persist_package, persist_user, persist_reservation, persist_views
):
    """Happy path (BE-96): two reservations and two days of views; a join would give 4 and 6."""
    tourist = await persist_user()
    package = await persist_package(base_price=Decimal("50000.00"))
    for offset in range(2):
        await persist_reservation(
            package,
            tourist,
            day=DAY + timedelta(days=offset),
            status=CONFIRMED,
            expires_at=NOW,
        )
    await persist_views(package, VIEW_DAY, 2)
    await persist_views(package, VIEW_DAY + timedelta(days=1), 1)

    [row] = await _by_package(db_session)

    assert row.counts == ReservationCounts(pending=0, confirmed=2, cancelled=0, expired=0)
    assert (row.views, str(row.confirmed_amount)) == (3, "100000.00")


async def test_count_by_package_gives_each_package_its_own_views(
    db_session, persist_package, persist_views
):
    """Happy path and edge: two packages opened the same day, and one nobody opened, in zero."""
    first, unopened, second = [await persist_package() for _ in range(3)]
    await persist_views(first, VIEW_DAY, 4)
    await persist_views(second, VIEW_DAY, 7)

    rows = await _by_package(db_session)

    assert [(row.id, row.views) for row in rows] == [
        (first.id, 4),
        (unopened.id, 0),
        (second.id, 7),
    ]


@pytest.mark.parametrize(
    ("first_offset", "last_offset", "expected"),
    [
        pytest.param(None, None, 111, id="no period"),
        pytest.param(1, None, 110, id="only the first day"),
        pytest.param(None, 1, 11, id="only the last day"),
        pytest.param(1, 1, 10, id="one day"),
        pytest.param(0, 2, 111, id="both ends included"),
        pytest.param(3, None, 0, id="after every view"),
        pytest.param(None, -1, 0, id="before every view"),
    ],
)
async def test_count_by_package_cuts_the_views_by_their_day(
    db_session, persist_package, persist_views, first_offset, last_offset, expected
):
    """Edge case: both ends are included; a period without views keeps the package, in zero."""
    package = await persist_package()
    for offset, views in enumerate((1, 10, 100)):
        await persist_views(package, VIEW_DAY + timedelta(days=offset), views)

    def day(offset: int | None) -> date | None:
        return None if offset is None else VIEW_DAY + timedelta(days=offset)

    rows = await _by_package(db_session, viewed_from=day(first_offset), viewed_to=day(last_offset))

    assert [(row.id, row.views) for row in rows] == [(package.id, expected)]


async def test_count_by_package_cuts_the_views_and_the_reservations_apart(
    db_session, persist_package, persist_user, persist_reservation, persist_views
):
    """Edge case: the period of one of them never cuts the other."""
    package = await persist_package()
    await persist_reservation(
        package, await persist_user(), day=DAY, status=CONFIRMED, expires_at=NOW, created_at=NOW
    )
    await persist_views(package, VIEW_DAY, 5)

    [views_cut] = await _by_package(db_session, viewed_from=VIEW_DAY + timedelta(days=1))
    [reservations_cut] = await _by_package(db_session, since=NOW + timedelta(seconds=1))

    assert (views_cut.views, views_cut.counts.confirmed) == (0, 1)
    assert (reservations_cut.views, reservations_cut.counts.confirmed) == (5, 0)


async def test_count_by_package_keeps_the_views_of_an_inactive_and_a_deleted_package(
    db_session, persist_package, persist_views
):
    """Edge case: a package that is no longer offered does not lose its views."""
    inactive = await persist_package(is_available=False)
    deleted = await persist_package(is_available=False, deleted_at=NOW - timedelta(days=3))
    await persist_views(inactive, VIEW_DAY, 30)
    await persist_views(deleted, VIEW_DAY, 8)

    rows = await _by_package(db_session)

    assert [(row.id, row.views) for row in rows] == [(inactive.id, 30), (deleted.id, 8)]
