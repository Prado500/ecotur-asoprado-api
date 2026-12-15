"""Tests of the reservations counted by real status (BE-18; ADR-0028, point 7).

The first part of the metrics, the one that needs no payment (decision B2): a pending
reservation whose payment window ended counts as expired. The rules' clock is fixed at 15 Dec
2026, noon in Bogotá; a day of creation is a day in Colombia, which starts at 05:00 UTC.
"""

from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest

from app.models.reservation import ReservationStatus
from app.repositories.reservation_repository import ReservationCounts
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
PAST_WINDOW = NOW - timedelta(days=30)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
async def seven(persist_package, persist_reservation, persist_user) -> dict[str, Any]:
    """Seven reservations of four tourists, created on the edges of the days in Colombia.

    By real status: one pending, one confirmed, two cancelled and three expired, two of them
    still pending in the column.
    """
    package = await persist_package()
    rows = {}
    for name, day, status, expires_at, created_at in [
        ("payable", 1, PENDING, NOW + timedelta(minutes=10), datetime(2026, 12, 15, 16, 55)),
        ("paid", 2, CONFIRMED, PAST_WINDOW, datetime(2026, 12, 10, 10, 0)),
        ("ended-now", 3, PENDING, NOW, datetime(2026, 12, 13, 4, 59)),
        ("cancelled-13th", 4, CANCELLED, PAST_WINDOW, datetime(2026, 12, 13, 5, 0)),
        ("ended-earlier", 5, PENDING, NOW - timedelta(hours=1), datetime(2026, 12, 14, 4, 59)),
        ("marked-expired", 6, EXPIRED, PAST_WINDOW, datetime(2026, 12, 1, 12, 0)),
        ("cancelled-15th", 7, CANCELLED, PAST_WINDOW, datetime(2026, 12, 15, 12, 0)),
    ]:
        rows[name] = await persist_reservation(
            package,
            await persist_user(),
            day=date(2027, 1, day),
            status=status,
            expires_at=expires_at,
            created_at=created_at.replace(tzinfo=UTC),
        )
    return rows


async def test_every_reservation_counts_once_by_its_real_status(reservation_service, seven):
    """Happy path (B2): the two pending ones whose window ended count as expired."""
    counts = await reservation_service.counts_by_status(None, None)

    assert counts == ReservationCounts(pending=1, confirmed=1, cancelled=2, expired=3)
    assert sum(counts) == len(seven)


async def test_with_no_reservation_every_count_is_zero(reservation_service):
    """Edge case: the four counts are there, at zero."""
    counts = await reservation_service.counts_by_status(None, None)

    assert counts == ReservationCounts(pending=0, confirmed=0, cancelled=0, expired=0)


@pytest.mark.parametrize(
    ("created_from", "created_to", "expected"),
    [
        pytest.param(date(2026, 12, 13), None, (1, 0, 2, 1), id="from-the-13th"),
        pytest.param(None, date(2026, 12, 12), (0, 1, 0, 2), id="up-to-the-12th"),
        pytest.param(date(2026, 12, 13), date(2026, 12, 13), (0, 0, 1, 1), id="only-the-13th"),
        pytest.param(date(2027, 1, 1), None, (0, 0, 0, 0), id="a-period-with-none"),
    ],
)
async def test_the_period_is_a_range_of_creation_days_in_colombia(
    reservation_service,
    seven,
    created_from: date | None,
    created_to: date | None,
    expected: tuple[int, int, int, int],
):
    """Edge case (C9): 04:59 UTC of the 13th is the 12th in Bogotá; 05:00 is the 13th."""
    counts = await reservation_service.counts_by_status(created_from, created_to)

    assert counts == ReservationCounts(*expected)


async def test_counting_writes_nothing(reservation_service, seven, db_session):
    """Edge case: the count reads the clock; the rows stay as they were stored."""
    await reservation_service.counts_by_status(None, None)
    await db_session.rollback()

    for name in ("ended-now", "ended-earlier"):
        await db_session.refresh(seven[name])
        assert seven[name].status is PENDING
