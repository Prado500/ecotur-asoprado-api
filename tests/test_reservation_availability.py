"""Tests of the availability of a package by range (BE-17; ADR-0002, ADR-0028, ADR-0031).

The calendar a client shows before booking. The rules' clock is fixed at 15 Dec 2026, noon in
Bogotá, so the days that may be booked run from 16 Dec 2026 to 15 Dec 2027. The query reads and
never writes: a pending reservation whose payment window ended frees its day and stays pending.
"""

from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy import select

from app.core.exceptions import NotFoundError
from app.models.audit import AuditLog
from app.models.reservation import ReservationStatus
from app.models.service import AvailabilityMode
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TOMORROW = date(2026, 12, 16)
HORIZON = date(2027, 12, 15)  # today plus 365 days, written out so the number is pinned
JANUARY = (date(2027, 1, 5), date(2027, 1, 10))
PAYABLE = NOW + timedelta(minutes=10)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


def _days(first: date, last: date) -> list[date]:
    """Every day from first to last, both included."""
    return [first + timedelta(days=n) for n in range((last - first).days + 1)]


async def test_an_active_package_opens_every_bookable_day_of_the_range(
    reservation_service, persist_package
):
    """Happy path: from yesterday to the 20th, today and yesterday are left out (B7)."""
    package = await persist_package()

    days = await reservation_service.available_days(
        package.id, date(2026, 12, 14), date(2026, 12, 20)
    )

    assert days == _days(TOMORROW, date(2026, 12, 20))


@pytest.mark.parametrize(
    ("status", "expires_at", "held"),
    [
        pytest.param(PENDING, PAYABLE, True, id="payable-pending"),
        pytest.param(CONFIRMED, NOW - timedelta(hours=1), True, id="confirmed"),
        pytest.param(PENDING, NOW, False, id="pending-ended-now"),
        pytest.param(EXPIRED, NOW - timedelta(hours=1), False, id="expired"),
        pytest.param(CANCELLED, PAYABLE, False, id="cancelled"),
    ],
)
async def test_only_a_live_reservation_holds_its_day(
    reservation_service,
    persist_package,
    persist_reservation,
    persist_user,
    status: ReservationStatus,
    expires_at: datetime,
    held: bool,
):
    """Happy path and edges: live is confirmed, or pending within its window (ADR-0028, 7)."""
    package = await persist_package()
    await persist_reservation(
        package, await persist_user(), day=date(2027, 1, 6), status=status, expires_at=expires_at
    )

    days = await reservation_service.available_days(package.id, *JANUARY)

    assert days == [day for day in _days(*JANUARY) if not (held and day == date(2027, 1, 6))]


async def test_the_query_marks_nothing_and_audits_nothing(
    reservation_service, persist_package, persist_reservation, persist_user, db_session
):
    """Edge case (B1): an ended pending reservation frees its day and is left pending."""
    package = await persist_package()
    ended = await persist_reservation(
        package, await persist_user(), day=date(2027, 1, 6), expires_at=NOW - timedelta(hours=1)
    )

    days = await reservation_service.available_days(package.id, *JANUARY)
    await db_session.rollback()

    assert date(2027, 1, 6) in days
    await db_session.refresh(ended)
    assert ended.status is PENDING
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


async def test_a_reservation_of_another_package_holds_nothing_here(
    reservation_service, persist_package, persist_reservation, persist_user
):
    """Unhappy path for the holder: the day is held per package (ADR-0002)."""
    package, other = await persist_package(), await persist_package()
    await persist_reservation(other, await persist_user(), day=date(2027, 1, 6), expires_at=PAYABLE)

    days = await reservation_service.available_days(package.id, *JANUARY)

    assert days == _days(*JANUARY)


async def test_a_package_in_date_ranges_opens_only_the_days_of_its_windows(
    reservation_service, persist_package
):
    """Happy path: the window's two ends count, the days around it do not."""
    package = await persist_package(mode=AvailabilityMode.date_ranges, windows=[JANUARY])

    days = await reservation_service.available_days(package.id, date(2027, 1, 1), date(2027, 1, 31))

    assert days == _days(*JANUARY)


async def test_the_lead_time_is_the_package_own(reservation_service, persist_package):
    """Edge case: with 3 days of lead time the first open day is the 18th."""
    package = await persist_package(min_lead_days=3)

    days = await reservation_service.available_days(package.id, TOMORROW, date(2026, 12, 20))

    assert days == _days(date(2026, 12, 18), date(2026, 12, 20))


@pytest.mark.parametrize(
    ("date_from", "date_to"),
    [
        pytest.param(date(2026, 11, 1), date(2026, 11, 30), id="a-month-in-the-past"),
        pytest.param(date(2026, 12, 15), date(2026, 12, 15), id="only-today"),
        pytest.param(HORIZON + timedelta(days=1), date(2028, 1, 31), id="a-range-past-the-horizon"),
    ],
)
async def test_a_range_out_of_the_bookable_days_is_empty(
    reservation_service, persist_package, date_from: date, date_to: date
):
    """Edge case (B7): nothing is refused for its dates; the answer is just empty."""
    package = await persist_package()

    assert await reservation_service.available_days(package.id, date_from, date_to) == []


async def test_years_of_range_give_the_days_up_to_the_horizon(reservation_service, persist_package):
    """Edge case: a range of fifteen years walks no more than the bookable days."""
    package = await persist_package()

    days = await reservation_service.available_days(
        package.id, date(2020, 1, 1), date(2035, 12, 31)
    )

    assert days == _days(TOMORROW, HORIZON)
    assert len(days) == 365


@pytest.mark.parametrize(
    "package_shape",
    [
        pytest.param({"is_available": False}, id="inactive"),
        pytest.param({"windows": [JANUARY]}, id="always-with-windows"),
        pytest.param({"mode": AvailabilityMode.date_ranges}, id="date-ranges-without-windows"),
    ],
)
async def test_an_inactive_or_malformed_package_has_no_open_day(
    reservation_service, persist_package, package_shape: dict
):
    """Unhappy path: no open day, and no error (B4 and the recommendation of C7)."""
    package = await persist_package(**package_shape)

    assert await reservation_service.available_days(package.id, *JANUARY) == []


async def test_a_package_in_the_recycle_bin_is_not_found_as_one_that_does_not_exist(
    reservation_service, persist_package
):
    """Unhappy path (B3): the same error and text for the recycle bin and for an unknown id."""
    package = await persist_package(deleted_at=NOW - timedelta(days=1))

    with pytest.raises(NotFoundError) as in_the_bin:
        await reservation_service.available_days(package.id, *JANUARY)
    with pytest.raises(NotFoundError) as unknown:
        await reservation_service.available_days(package.id + 1, *JANUARY)

    assert in_the_bin.value.detail == unknown.value.detail


async def test_today_is_the_date_in_colombia(
    reservation_service, persist_package, monkeypatch: pytest.MonkeyPatch
):
    """Edge case: at 23:30 of the 15th in Bogotá it is already the 16th in UTC."""
    monkeypatch.setattr(
        availability_rules, "utc_now", lambda: datetime(2026, 12, 16, 4, 30, tzinfo=UTC)
    )
    package = await persist_package()

    days = await reservation_service.available_days(package.id, TOMORROW, date(2026, 12, 18))

    assert days == _days(TOMORROW, date(2026, 12, 18))
