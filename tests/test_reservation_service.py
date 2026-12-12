"""Tests of ReservationService on the suite's database (BE-70; ADR-0028, ADR-0029, ADR-0030).

The service runs over the real repositories and the test's own session, which stands for the
request's. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá. A failed call is followed
by the rollback the end of a request does, and then the test reads what was stored.
"""

from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, OperationalError

from app.core.config import Settings, get_settings
from app.core.exceptions import (
    BusinessRuleViolationError,
    DateAlreadyReservedError,
    NotFoundError,
    PackageNotBookableError,
    PendingReservationExistsError,
    UnpaidReservationsCooldownError,
)
from app.models.audit import AuditAction, AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.service_repository import ServiceRepository
from app.repositories.unit_of_work import UnitOfWork
from app.schemas.reservation import ReservationCreate, ReservationResponse
from app.services import availability_rules
from app.services.audit_service import SYSTEM_ACTOR, AuditService
from app.services.reservation_service import ReservationService

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TOMORROW = date(2026, 12, 16)
JANUARY = (date(2027, 1, 5), date(2027, 1, 10))
PENDING, CONFIRMED, EXPIRED = (
    ReservationStatus.pending,
    ReservationStatus.confirmed,
    ReservationStatus.expired,
)
EXPIRED_CHANGE = {"status": {"old": "pending", "new": "expired"}}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def service_for(db_session) -> Callable[..., ReservationService]:
    """Builds the service over the test's session, with the suite's settings or overrides."""

    def _build(**overrides: Any) -> ReservationService:
        settings: Settings = get_settings().model_copy(update=overrides)
        return ReservationService(
            ReservationRepository(db_session),
            ServiceRepository(db_session),
            AuditService(AuditRepository(db_session)),
            UnitOfWork(db_session),
            settings,
        )

    return _build


async def _package(
    db_session,
    *,
    mode: AvailabilityMode = AvailabilityMode.always,
    windows: list[tuple[date, date]] | None = None,
    is_available: bool = True,
    deleted_at: datetime | None = None,
) -> TouristService:
    """Commits a package, through the ORM and bypassing every rule, and returns it."""
    package = TouristService(
        name="Ruta De Las Reservas Del Prado",
        base_price=Decimal("50000.00"),
        party_size=4,
        availability_mode=mode,
        is_available=is_available,
        deleted_at=deleted_at,
    )
    package.availability_windows = [
        ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in windows or []
    ]
    db_session.add(package)
    await db_session.commit()
    return package


async def _seed(
    db_session,
    package: TouristService,
    user: User,
    *,
    day: date = TOMORROW,
    status: ReservationStatus = PENDING,
    expires_at: datetime = NOW + timedelta(minutes=10),
) -> int:
    """Commits a reservation, bypassing every rule, and returns its id."""
    reservation = Reservation(
        service_id=package.id,
        user_id=user.id,
        reservation_date=day,
        status=status,
        total_amount=Decimal("50000.00"),
        party_size_snapshot=4,
        expires_at=expires_at,
    )
    db_session.add(reservation)
    await db_session.commit()
    return reservation.id


def _booking(package_id: int, day: date = TOMORROW) -> ReservationCreate:
    """The body of a booking."""
    return ReservationCreate(service_id=package_id, reservation_date=day)


async def _reservations(db_session) -> dict[int, ReservationStatus]:
    """Returns the status of every stored reservation, by id."""
    rows = await db_session.execute(select(Reservation.id, Reservation.status))
    return dict(rows.tuples().all())


async def _audit_rows(db_session) -> list[tuple[str, str, AuditAction, str, Any]]:
    """Returns every audit row as (entity, id, action, author, changes), by id."""
    rows = await db_session.execute(
        select(
            AuditLog.entity_name,
            AuditLog.entity_id,
            AuditLog.action,
            AuditLog.performed_by,
            AuditLog.changes,
        ).order_by(AuditLog.id)
    )
    return [tuple(row) for row in rows]


# === The reservation is stored with its frozen price and its payment window ===


async def test_a_tourist_books_a_package_for_tomorrow(db_session, persist_user, service_for):
    """Happy path: pending, the package's price and size, 30 minutes to pay, one CREATE row."""
    tourist = await persist_user()
    package = await _package(db_session)

    reservation = await service_for().create_reservation(_booking(package.id), tourist)

    answer = ReservationResponse.model_validate(reservation).model_dump(mode="json")
    assert answer == {
        "id": reservation.id,
        "service_id": package.id,
        "cedula": tourist.cedula,
        "reservation_date": "2026-12-16",
        "status": "pending",
        "total_amount": "50000.00",
        "party_size_snapshot": 4,
        "expires_at": "2026-12-15T17:30:00Z",
    }
    assert await _reservations(db_session) == {reservation.id: PENDING}
    assert await _audit_rows(db_session) == [
        (
            "Reservation",
            str(reservation.id),
            AuditAction.CREATE,
            tourist.cedula,
            {
                "service_id": package.id,
                "reservation_date": "2026-12-16",
                "status": "pending",
                "total_amount": "50000.00",
                "party_size_snapshot": 4,
                "expires_at": "2026-12-15T17:30:00Z",
            },
        )
    ]


async def test_the_payment_window_is_a_setting(db_session, persist_user, service_for):
    """Edge case: the window comes from the settings, not from a fixed 30 (decision B3)."""
    tourist = await persist_user()
    package = await _package(db_session)

    reservation = await service_for(reservation_payment_minutes=1).create_reservation(
        _booking(package.id), tourist
    )

    assert reservation.expires_at == NOW + timedelta(minutes=1)


async def test_the_price_and_the_party_size_stay_frozen(db_session, persist_user, service_for):
    """Edge case: changing the package later does not change the reservation (ADR-0002)."""
    tourist = await persist_user()
    package = await _package(db_session)
    reservation = await service_for().create_reservation(_booking(package.id), tourist)

    package.base_price, package.party_size = Decimal("90000.00"), 8
    await db_session.commit()
    await db_session.refresh(reservation)

    assert (reservation.total_amount, reservation.party_size_snapshot) == (Decimal("50000.00"), 4)


async def test_today_is_the_date_in_colombia(
    db_session, persist_user, service_for, monkeypatch: pytest.MonkeyPatch
):
    """Edge case: at 23:30 in Bogotá it is already the 16th in UTC, and the 16th is tomorrow."""
    monkeypatch.setattr(
        availability_rules, "utc_now", lambda: datetime(2026, 12, 16, 4, 30, tzinfo=UTC)
    )
    tourist = await persist_user()
    package = await _package(db_session)

    reservation = await service_for().create_reservation(_booking(package.id), tourist)

    assert reservation.reservation_date == TOMORROW


# === Rejections before any write: nothing is stored ===


@pytest.mark.parametrize(
    ("package_state", "day", "error"),
    [
        pytest.param({}, TOMORROW - timedelta(days=1), BusinessRuleViolationError, id="today"),
        pytest.param({}, date(2026, 12, 1), BusinessRuleViolationError, id="past"),
        pytest.param({}, date(2027, 12, 16), BusinessRuleViolationError, id="horizon-plus-one"),
        pytest.param({"is_available": False}, TOMORROW, PackageNotBookableError, id="inactive"),
        pytest.param({"deleted_at": NOW}, TOMORROW, NotFoundError, id="in-the-recycle-bin"),
        pytest.param(
            {"mode": AvailabilityMode.date_ranges, "windows": [JANUARY]},
            TOMORROW,
            PackageNotBookableError,
            id="outside-the-windows",
        ),
        pytest.param(
            {"mode": AvailabilityMode.date_ranges},
            TOMORROW,
            PackageNotBookableError,
            id="date-ranges-without-windows",
        ),
        pytest.param(
            {"windows": [JANUARY]},
            date(2027, 1, 6),
            PackageNotBookableError,
            id="always-with-windows",
        ),
    ],
)
async def test_a_day_or_a_package_that_cannot_be_booked_stores_nothing(
    db_session, persist_user, service_for, package_state, day, error
):
    """Unhappy path: 400 for the date sent, 409 for the package's state, 404 in the bin."""
    tourist, other = await persist_user(), await persist_user()
    package = await _package(db_session, **package_state)
    overdue = await _seed(
        db_session, package, other, day=date(2027, 2, 1), expires_at=NOW - timedelta(hours=1)
    )

    with pytest.raises(error):
        await service_for().create_reservation(_booking(package.id, day), tourist)
    await db_session.rollback()

    assert await _reservations(db_session) == {overdue: PENDING}
    assert await _audit_rows(db_session) == []


async def test_a_package_that_does_not_exist_is_not_found(db_session, persist_user, service_for):
    """Unhappy path: an id that names no package, deleted or not, is a 404."""
    tourist = await persist_user()

    with pytest.raises(NotFoundError):
        await service_for().create_reservation(_booking(999), tourist)

    assert await _reservations(db_session) == {}


async def test_a_date_inside_a_window_is_booked(db_session, persist_user, service_for):
    """Happy path: in date_ranges, both ends of a window may be booked."""
    first, second = await persist_user(), await persist_user()
    package = await _package(db_session, mode=AvailabilityMode.date_ranges, windows=[JANUARY])

    one = await service_for().create_reservation(_booking(package.id, JANUARY[0]), first)
    other = await service_for().create_reservation(_booking(package.id, JANUARY[1]), second)

    assert await _reservations(db_session) == {one.id: PENDING, other.id: PENDING}


# === The tourist's own state ===


async def test_a_tourist_with_a_payable_pending_cannot_book_another(
    db_session, persist_user, service_for
):
    """Unhappy path: one unpaid reservation at a time, in the whole platform (decision A6)."""
    tourist = await persist_user()
    package, other = await _package(db_session), await _package(db_session)
    held = await _seed(db_session, other, tourist, day=date(2027, 2, 1))

    with pytest.raises(PendingReservationExistsError):
        await service_for().create_reservation(_booking(package.id), tourist)

    assert await _reservations(db_session) == {held: PENDING}
    assert await _audit_rows(db_session) == []


async def test_the_tourist_own_pending_answers_before_a_taken_date(
    db_session, persist_user, service_for
):
    """Edge case (C4): with both rules broken, the answer is about the tourist, not the other."""
    tourist, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    await _seed(db_session, package, tourist, day=date(2027, 2, 1))
    await _seed(db_session, package, other)

    with pytest.raises(PendingReservationExistsError):
        await service_for().create_reservation(_booking(package.id), tourist)


async def test_an_ended_pending_of_the_tourist_expires_and_frees_her(
    db_session, persist_user, service_for
):
    """Edge case: her pending that nobody expired yet expires now, by the system, and she books."""
    tourist = await persist_user()
    package = await _package(db_session)
    ended = await _seed(db_session, package, tourist, day=date(2027, 2, 1), expires_at=NOW)

    reservation = await service_for().create_reservation(_booking(package.id), tourist)

    assert await _reservations(db_session) == {ended: EXPIRED, reservation.id: PENDING}
    rows = await _audit_rows(db_session)
    assert [row[:4] for row in rows] == [
        ("Reservation", str(ended), AuditAction.UPDATE, SYSTEM_ACTOR),
        ("Reservation", str(reservation.id), AuditAction.CREATE, tourist.cedula),
    ]
    assert rows[0][4] == EXPIRED_CHANGE


@pytest.mark.parametrize(
    ("expired_ago", "settings", "refused"),
    [
        pytest.param([1, 2, 3], {}, True, id="three-in-the-last-hours"),
        pytest.param([1, 2], {}, False, id="two"),
        pytest.param([1, 2, 24], {}, False, id="the-oldest-just-left-the-window"),
        pytest.param([1], {"unpaid_reservations_limit": 1}, True, id="a-limit-of-one"),
        pytest.param(
            [2, 3, 4], {"unpaid_reservations_window_hours": 1}, False, id="a-window-of-one-hour"
        ),
    ],
)
async def test_a_tourist_who_let_reservations_expire_unpaid_waits(
    db_session, persist_user, service_for, expired_ago, settings, refused
):
    """Unhappy path and edges: counted by expires_at in the last 24 hours (decision A7)."""
    tourist = await persist_user()
    package = await _package(db_session)
    for n, hours in enumerate(expired_ago):
        await _seed(
            db_session,
            package,
            tourist,
            day=date(2027, 2, 1 + n),
            status=EXPIRED,
            expires_at=NOW - timedelta(hours=hours),
        )
    service = service_for(**settings)

    if refused:
        with pytest.raises(UnpaidReservationsCooldownError):
            await service.create_reservation(_booking(package.id), tourist)
    else:
        await service.create_reservation(_booking(package.id), tourist)

    assert len(await _reservations(db_session)) == len(expired_ago) + (0 if refused else 1)


async def test_an_ended_pending_that_nobody_expired_counts_for_the_wait(
    db_session, persist_user, service_for
):
    """Edge case: three ended windows, one of them still pending in the table, are three."""
    tourist = await persist_user()
    package = await _package(db_session)
    for n, status in enumerate([EXPIRED, EXPIRED, PENDING]):
        await _seed(
            db_session,
            package,
            tourist,
            day=date(2027, 2, 1 + n),
            status=status,
            expires_at=NOW - timedelta(hours=n + 1),
        )

    with pytest.raises(UnpaidReservationsCooldownError):
        await service_for().create_reservation(_booking(package.id), tourist)
    await db_session.rollback()

    assert sorted((await _reservations(db_session)).values()) == [EXPIRED, EXPIRED, PENDING]


# === The date of the package ===


@pytest.mark.parametrize(
    ("status", "expires_at"),
    [
        pytest.param(PENDING, NOW + timedelta(minutes=1), id="by-a-payable-pending"),
        pytest.param(CONFIRMED, NOW - timedelta(days=1), id="by-a-confirmed-one"),
    ],
)
async def test_a_date_held_by_another_tourist_cannot_be_booked(
    db_session, persist_user, service_for, status, expires_at
):
    """Unhappy path: the index of ADR-0002 refuses it; the service says which rule it was."""
    tourist, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    held = await _seed(db_session, package, other, status=status, expires_at=expires_at)

    with pytest.raises(DateAlreadyReservedError):
        await service_for().create_reservation(_booking(package.id), tourist)

    assert await _reservations(db_session) == {held: status}
    assert await _audit_rows(db_session) == []


async def test_an_ended_pending_frees_its_date_and_every_ended_one_expires(
    db_session, persist_user, service_for
):
    """Happy path (C1): the 10:30 case; the request expires every ended pending, of anyone."""
    tourist, other, third = [await persist_user() for _ in range(3)]
    package, elsewhere = await _package(db_session), await _package(db_session)
    on_the_date = await _seed(db_session, package, other, expires_at=NOW - timedelta(minutes=30))
    far_away = await _seed(
        db_session, elsewhere, third, day=date(2027, 3, 1), expires_at=NOW - timedelta(days=2)
    )

    reservation = await service_for().create_reservation(_booking(package.id), tourist)

    assert await _reservations(db_session) == {
        on_the_date: EXPIRED,
        far_away: EXPIRED,
        reservation.id: PENDING,
    }
    rows = await _audit_rows(db_session)
    assert [row[1:4] for row in rows] == [
        (str(on_the_date), AuditAction.UPDATE, SYSTEM_ACTOR),
        (str(far_away), AuditAction.UPDATE, SYSTEM_ACTOR),
        (str(reservation.id), AuditAction.CREATE, tourist.cedula),
    ]
    assert [row[4] for row in rows[:2]] == [EXPIRED_CHANGE, EXPIRED_CHANGE]


# === The three writes go together (decision B1) ===


@pytest.mark.parametrize("with_an_ended_pending", [False, True], ids=["alone", "with-an-expiry"])
async def test_a_failed_audit_write_stores_neither_the_reservation_nor_the_expiries(
    db_session, persist_user, service_for, with_an_ended_pending
):
    """Unhappy path: with the audit table gone, the commit fails and nothing is stored."""
    tourist, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    stored = {}
    if with_an_ended_pending:
        ended = await _seed(db_session, package, other, expires_at=NOW - timedelta(minutes=30))
        stored = {ended: PENDING}
    await db_session.execute(text("DROP TABLE audit_logs"))
    await db_session.commit()

    with pytest.raises(OperationalError):
        await service_for().create_reservation(_booking(package.id), tourist)
    await db_session.rollback()

    assert await _reservations(db_session) == stored


async def test_a_refusal_the_service_cannot_name_rolls_back_and_is_raised(
    db_session, persist_user, service_for
):
    """Edge case: a constraint that is neither index is raised as it is, and nothing stays."""
    tourist, other = await persist_user(), await persist_user()
    package = await _package(db_session)
    ended = await _seed(
        db_session, package, other, day=date(2027, 2, 1), expires_at=NOW - timedelta(minutes=30)
    )
    await db_session.execute(
        text(
            "CREATE TRIGGER refuse_reservations BEFORE INSERT ON reservations "
            "BEGIN SELECT RAISE(ABORT, 'refused'); END"
        )
    )
    await db_session.commit()

    with pytest.raises(IntegrityError):
        await service_for().create_reservation(_booking(package.id), tourist)
    await db_session.rollback()

    assert await _reservations(db_session) == {ended: PENDING}
    assert await _audit_rows(db_session) == []
