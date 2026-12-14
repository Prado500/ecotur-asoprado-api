"""Tests of the platform's reservations as an admin lists them (BE-17; ADR-0028, point 7).

Five optional filters that combine (decision B9): the tourist's cedula, the package, the real
status or live (B14), the day of the service and the day of creation in Colombia (B15). The
rules' clock is fixed at 15 Dec 2026, noon in Bogotá.
"""

from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest

from app.models.reservation import ReservationStatus, ReservationStatusFilter
from app.models.user import UserRole
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
PAST_WINDOW = NOW - timedelta(days=30)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
FIRST_NAME, SECOND_NAME = "Ruta Del Cafe", "Ruta Del Cacao"
NO_FILTER: dict[str, Any] = {
    "cedula": None,
    "service_id": None,
    "status": None,
    "date_from": None,
    "date_to": None,
    "created_from": None,
    "created_to": None,
}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
async def platform(persist_package, persist_reservation, persist_user) -> dict[str, Any]:
    """Two tourists, one in the recycle bin, an admin, two packages and five reservations.

    Ids grow in the order of the table: a1 < a2 < b1 < b2 < b3. The creation instants sit on
    the edges of the days in Colombia, which start at 05:00 UTC.
    """
    ana = await persist_user()
    bea = await persist_user(deleted_at=NOW - timedelta(days=1), is_active=False)
    admin = await persist_user(role=UserRole.admin)
    first = await persist_package(name=FIRST_NAME)
    second = await persist_package(name=SECOND_NAME)
    rows = {}
    for name, tourist, package, day, status, expires_at, created_at in [
        ("a1", ana, first, date(2027, 1, 6), CONFIRMED, PAST_WINDOW, datetime(2026, 12, 10, 10, 0)),
        ("a2", ana, second, date(2027, 1, 7), PENDING, NOW + timedelta(minutes=10), NOW),
        ("b1", bea, first, date(2027, 1, 8), PENDING, NOW, datetime(2026, 12, 13, 4, 59)),
        (
            "b2",
            bea,
            second,
            date(2026, 12, 1),
            CANCELLED,
            PAST_WINDOW,
            datetime(2026, 12, 13, 5, 0),
        ),
        ("b3", bea, first, date(2027, 1, 9), EXPIRED, PAST_WINDOW, datetime(2026, 12, 14, 4, 59)),
    ]:
        rows[name] = await persist_reservation(
            package,
            tourist,
            day=day,
            status=status,
            expires_at=expires_at,
            created_at=created_at.replace(tzinfo=UTC),
        )
    return {
        "ana": ana,
        "bea": bea,
        "admin": admin,
        "first": first,
        "second": second,
        "ids": {name: row.id for name, row in rows.items()},
    }


async def _names(reservation_service, platform: dict[str, Any], **filters: Any) -> list[str]:
    """Lists with the filters given (the rest left out) and names what came back, in order."""
    by_id = {row_id: name for name, row_id in platform["ids"].items()}
    rows = await reservation_service.matching_reservations(
        **{**NO_FILTER, **filters}, limit=100, offset=0
    )
    return [by_id[row.reservation.id] for row in rows]


async def test_with_no_filter_every_reservation_comes_newest_first(reservation_service, platform):
    """Happy path: no filter lists all, by id from the newest."""
    assert await _names(reservation_service, platform) == ["b3", "b2", "b1", "a2", "a1"]


@pytest.mark.parametrize(
    ("whose", "names"),
    [
        pytest.param("ana", ["a2", "a1"], id="an-active-tourist"),
        pytest.param("bea", ["b3", "b2", "b1"], id="a-tourist-in-the-recycle-bin"),
        pytest.param("admin", [], id="an-admin-books-nothing"),
    ],
)
async def test_the_cedula_filter_finds_the_reservations_of_its_tourist(
    reservation_service, platform, whose: str, names: list[str]
):
    """Happy path and edges: the recycle bin is searched too (B8); an admin has none (B12)."""
    cedula = platform[whose].cedula

    assert await _names(reservation_service, platform, cedula=cedula) == names


async def test_a_filter_that_names_nobody_gives_an_empty_page(reservation_service, platform):
    """Unhappy path (B12): an unknown cedula or package is no error, just nothing."""
    assert await _names(reservation_service, platform, cedula="9999999999") == []
    assert await _names(reservation_service, platform, service_id=platform["second"].id + 1) == []


async def test_the_package_filter(reservation_service, platform):
    """Happy path: only the reservations of that package."""
    names = await _names(reservation_service, platform, service_id=platform["first"].id)

    assert names == ["b3", "b1", "a1"]


@pytest.mark.parametrize(
    ("status", "names"),
    [
        pytest.param(ReservationStatusFilter.pending, ["a2"], id="pending-means-payable"),
        pytest.param(ReservationStatusFilter.confirmed, ["a1"], id="confirmed"),
        pytest.param(ReservationStatusFilter.cancelled, ["b2"], id="cancelled"),
        pytest.param(ReservationStatusFilter.expired, ["b3", "b1"], id="expired-by-the-clock"),
        pytest.param(ReservationStatusFilter.live, ["a2", "a1"], id="live"),
    ],
)
async def test_the_status_filter_reads_the_real_status(
    reservation_service, platform, status: ReservationStatusFilter, names: list[str]
):
    """Edge case (B9.3, B14): b1 is pending in the column and expired by the clock."""
    assert await _names(reservation_service, platform, status=status) == names


async def test_each_row_shows_the_real_status_and_its_tourist(
    reservation_service, platform, db_session
):
    """Edge case (A8, B13): b1 shows expired; the tourist comes loaded, in the bin or not."""
    db_session.expunge_all()

    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=100, offset=0)

    by_id = {row.reservation.id: row for row in rows}
    b1 = by_id[platform["ids"]["b1"]]
    assert (b1.status, b1.reservation.status) == (EXPIRED, PENDING)
    assert b1.reservation.user.cedula == platform["bea"].cedula
    assert b1.reservation.user.deleted_at is not None
    assert by_id[platform["ids"]["a1"]].reservation.user.deleted_at is None


async def test_each_row_comes_with_its_own_package(reservation_service, platform, db_session):
    """Edge case (E1): each reservation comes with its package loaded, and not another's."""
    db_session.expunge_all()

    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=100, offset=0)

    shown = {row.reservation.id: row.reservation.service.name for row in rows}
    ids = platform["ids"]
    assert shown == {
        ids["a1"]: FIRST_NAME,
        ids["a2"]: SECOND_NAME,
        ids["b1"]: FIRST_NAME,
        ids["b2"]: SECOND_NAME,
        ids["b3"]: FIRST_NAME,
    }


@pytest.mark.parametrize(
    ("bounds", "names"),
    [
        pytest.param({"date_from": date(2027, 1, 7)}, ["b3", "b1", "a2"], id="only-from"),
        pytest.param({"date_to": date(2027, 1, 7)}, ["b2", "a2", "a1"], id="only-to"),
        pytest.param(
            {"date_from": date(2027, 1, 7), "date_to": date(2027, 1, 8)}, ["b1", "a2"], id="both"
        ),
    ],
)
async def test_the_range_of_service_days_includes_its_ends(
    reservation_service, platform, bounds: dict[str, date], names: list[str]
):
    """Happy path and edges (B15): either end alone is a range; both ends count."""
    assert await _names(reservation_service, platform, **bounds) == names


@pytest.mark.parametrize(
    ("bounds", "names"),
    [
        pytest.param({"created_from": date(2026, 12, 13)}, ["b3", "b2", "a2"], id="from-the-13th"),
        pytest.param({"created_to": date(2026, 12, 12)}, ["b1", "a1"], id="up-to-the-12th"),
        pytest.param(
            {"created_from": date(2026, 12, 13), "created_to": date(2026, 12, 13)},
            ["b3", "b2"],
            id="only-the-13th",
        ),
    ],
)
async def test_a_day_of_creation_is_a_day_in_colombia(
    reservation_service, platform, bounds: dict[str, date], names: list[str]
):
    """Edge case (B15): 04:59 UTC of the 13th is still the 12th in Bogotá; 05:00 is the 13th."""
    assert await _names(reservation_service, platform, **bounds) == names


async def test_the_filters_combine(reservation_service, platform):
    """Happy path: every filter given must match."""
    bea, ana = platform["bea"].cedula, platform["ana"].cedula

    assert await _names(
        reservation_service, platform, cedula=bea, status=ReservationStatusFilter.expired
    ) == ["b3", "b1"]
    assert await _names(
        reservation_service, platform, cedula=ana, service_id=platform["first"].id
    ) == ["a1"]


async def test_a_page_is_a_slice_of_the_same_order(reservation_service, platform):
    """Happy path: limit and offset cut the newest-first order."""
    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=2, offset=1)

    assert [row.reservation.id for row in rows] == [platform["ids"]["b2"], platform["ids"]["b1"]]
