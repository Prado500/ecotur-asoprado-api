"""Tests of a tourist's own reservations, by group (BE-17; ADR-0028, point 7).

Four groups and each reservation in one: upcoming and past are the live ones by their day,
cancelled and expired the ones that did not happen (decision B11). The rules' clock is fixed at
15 Dec 2026, noon in Bogotá. A tourist holds one pending reservation at a time (ADR-0028), so
the live ones seeded here are confirmed unless a test is about a pending one.
"""

from datetime import UTC, date, datetime, timedelta

import pytest

from app.models.reservation import ReservationGroup, ReservationStatus
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TODAY = date(2026, 12, 15)
PAST_WINDOW = NOW - timedelta(days=30)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
UPCOMING, PAST = ReservationGroup.upcoming, ReservationGroup.past
NAMES = ("Ruta Del Cafe", "Ruta Del Cacao", "Ruta Del Rio")


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
async def one_of_each(persist_package, persist_reservation, persist_user) -> dict:
    """A tourist with a reservation in every situation, by name, and a second tourist's."""
    tourist, other = await persist_user(), await persist_user()
    package = await persist_package()

    async def seed(day: date, status: ReservationStatus, expires_at: datetime = PAST_WINDOW):
        return await persist_reservation(
            package, tourist, day=day, status=status, expires_at=expires_at
        )

    seeded = {
        "today": await seed(TODAY, CONFIRMED),
        "january": await seed(date(2027, 1, 6), CONFIRMED),
        "yesterday": await seed(date(2026, 12, 14), CONFIRMED),
        "cancelled-ahead": await seed(date(2027, 1, 7), CANCELLED),
        "cancelled-behind": await seed(date(2026, 12, 1), CANCELLED),
        "expired": await seed(date(2027, 1, 8), EXPIRED),
        "pending-ended-now": await seed(date(2027, 1, 9), PENDING, NOW),
    }
    await persist_reservation(
        package, other, day=date(2027, 1, 10), status=CONFIRMED, expires_at=PAST_WINDOW
    )
    return {"tourist": tourist, "ids": {name: row.id for name, row in seeded.items()}}


@pytest.mark.parametrize(
    ("group", "names"),
    [
        pytest.param(UPCOMING, ["today", "january"], id="upcoming"),
        pytest.param(PAST, ["yesterday"], id="past"),
        pytest.param(
            ReservationGroup.cancelled, ["cancelled-ahead", "cancelled-behind"], id="cancelled"
        ),
        pytest.param(ReservationGroup.expired, ["pending-ended-now", "expired"], id="expired"),
    ],
)
async def test_each_reservation_is_in_one_group_and_only_one(
    reservation_service, one_of_each, group: ReservationGroup, names: list[str]
):
    """Happy path and edges: today is upcoming, yesterday past, and the clock decides expiry."""
    ids = one_of_each["ids"]

    rows = await reservation_service.own_reservations(
        one_of_each["tourist"], group, limit=100, offset=0
    )

    assert [row.reservation.id for row in rows] == [ids[name] for name in names]


async def test_an_ended_pending_reservation_shows_as_expired_and_stays_pending(
    reservation_service, one_of_each
):
    """Edge case (A8): the status shown is the real one; the column is not touched."""
    rows = await reservation_service.own_reservations(
        one_of_each["tourist"], ReservationGroup.expired, limit=100, offset=0
    )

    assert [(row.status, row.reservation.status) for row in rows] == [
        (EXPIRED, PENDING),
        (EXPIRED, EXPIRED),
    ]


@pytest.mark.parametrize(
    ("expires_at", "group", "status"),
    [
        pytest.param(NOW + timedelta(seconds=1), UPCOMING, PENDING, id="a-second-left"),
        pytest.param(NOW, ReservationGroup.expired, EXPIRED, id="ended-now"),
    ],
)
async def test_a_pending_reservation_is_upcoming_while_payable(
    reservation_service,
    persist_package,
    persist_reservation,
    persist_user,
    expires_at: datetime,
    group: ReservationGroup,
    status: ReservationStatus,
):
    """Edge case: the window ends at expires_at; from then on it is expired, not upcoming."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=date(2027, 1, 6), expires_at=expires_at
    )

    rows = await reservation_service.own_reservations(tourist, group, limit=100, offset=0)

    assert [(row.reservation.id, row.status) for row in rows] == [(reservation.id, status)]


async def test_a_tourist_never_reads_another_tourist_reservations(
    reservation_service, one_of_each, persist_user
):
    """Unhappy path (D3): a tourist with no reservation reads none, in any group."""
    stranger = await persist_user()

    for group in ReservationGroup:
        assert (
            await reservation_service.own_reservations(stranger, group, limit=100, offset=0) == []
        )


async def test_upcoming_come_soonest_first_and_the_rest_latest_first(
    reservation_service, persist_package, persist_reservation, persist_user
):
    """Edge case: two on the same day go by id, so the order is total."""
    tourist = await persist_user()
    first, second = await persist_package(), await persist_package()
    seeded = [
        await persist_reservation(first, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW)
        for day in (date(2027, 2, 1), date(2027, 1, 6), date(2026, 12, 1), date(2026, 11, 1))
    ]
    same_day = await persist_reservation(
        second, tourist, day=date(2027, 1, 6), status=CONFIRMED, expires_at=PAST_WINDOW
    )

    upcoming = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)
    past = await reservation_service.own_reservations(tourist, PAST, limit=100, offset=0)

    assert [row.reservation.id for row in upcoming] == [seeded[1].id, same_day.id, seeded[0].id]
    assert [row.reservation.id for row in past] == [seeded[2].id, seeded[3].id]


async def test_pages_follow_the_order_without_repeating_or_skipping(
    reservation_service, persist_package, persist_reservation, persist_user
):
    """Happy path: limit and offset cut the same order into consecutive pages."""
    tourist = await persist_user()
    package = await persist_package()
    ids = [
        (
            await persist_reservation(
                package,
                tourist,
                day=TODAY + timedelta(days=n),
                status=CONFIRMED,
                expires_at=PAST_WINDOW,
            )
        ).id
        for n in range(5)
    ]

    pages = [
        await reservation_service.own_reservations(tourist, UPCOMING, limit=2, offset=offset)
        for offset in (0, 2, 4, 6)
    ]

    assert [[row.reservation.id for row in page] for page in pages] == [
        ids[0:2],
        ids[2:4],
        ids[4:5],
        [],
    ]


async def test_today_is_the_date_in_colombia(
    reservation_service, persist_package, persist_reservation, persist_user, monkeypatch
):
    """Edge case: at 23:30 of the 15th in Bogotá a reservation of the 15th is still upcoming."""
    monkeypatch.setattr(
        availability_rules, "utc_now", lambda: datetime(2026, 12, 16, 4, 30, tzinfo=UTC)
    )
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=TODAY, status=CONFIRMED, expires_at=PAST_WINDOW
    )

    upcoming = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)

    assert [row.reservation.id for row in upcoming] == [reservation.id]


async def test_each_row_comes_with_its_own_package_loaded(
    reservation_service, persist_package, persist_reservation, persist_user, db_session
):
    """Edge case (E1): each row comes with its own package, inactive or in the bin too."""
    tourist = await persist_user()
    packages = [
        await persist_package(name=NAMES[0]),
        await persist_package(name=NAMES[1], is_available=False),
        await persist_package(name=NAMES[2], deleted_at=NOW - timedelta(days=1)),
    ]
    for n, package in enumerate(packages):
        await persist_reservation(
            package, tourist, day=date(2027, 1, 6 + n), status=CONFIRMED, expires_at=PAST_WINDOW
        )
    db_session.expunge_all()

    rows = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)

    assert [row.reservation.service.name for row in rows] == list(NAMES)
