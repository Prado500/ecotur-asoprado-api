"""Tests of the sweep a booking and the scheduled task share (BE-82; ADR-0030, ADR-0032).

It runs over the real repositories and the test's own session. The rules' clock is fixed at 15
Dec 2026, noon in Bogotá. What a rollback leaves shows who committed.
"""

from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError

from app.models.audit import AuditAction, AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.repositories.audit_repository import AuditRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.unit_of_work import UnitOfWork
from app.schemas.reservation import ReservationCreate
from app.services import availability_rules
from app.services.audit_service import SYSTEM_ACTOR, AuditService
from app.services.reservation_expiry import expire_overdue_reservations, stage_expiries

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TOMORROW = date(2026, 12, 16)
DAY = date(2027, 1, 20)
PENDING, EXPIRED = ReservationStatus.pending, ReservationStatus.expired
EXPIRED_CHANGE = {"status": {"old": "pending", "new": "expired"}}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the sweep and a booking read."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


async def _sweep(db_session) -> int:
    """Runs the sweep of the scheduled task over the test's session."""
    return await expire_overdue_reservations(
        ReservationRepository(db_session),
        AuditService(AuditRepository(db_session)),
        UnitOfWork(db_session),
    )


async def _statuses(db_session) -> dict[int, ReservationStatus]:
    """Returns the status of every stored reservation, by id."""
    rows = await db_session.execute(select(Reservation.id, Reservation.status))
    return dict(rows.tuples().all())


async def _expiry_rows(db_session) -> list[tuple]:
    """Returns the audit rows by the system as (entity, id, action, changes), by entity id."""
    rows = await db_session.execute(
        select(AuditLog.entity_name, AuditLog.entity_id, AuditLog.action, AuditLog.changes)
        .where(AuditLog.performed_by == SYSTEM_ACTOR)
        .order_by(AuditLog.entity_id, AuditLog.id)
    )
    return [tuple(row) for row in rows]


async def test_the_sweep_stores_each_expiry_with_its_audit_row(
    db_session, persist_user, persist_package, persist_reservation
):
    """Happy path: every ended window, of anyone, is stored expired with one row by the system."""
    first, second, third = [await persist_user() for _ in range(3)]
    package, other = await persist_package(), await persist_package()
    ended = await persist_reservation(package, first, day=DAY, expires_at=NOW - timedelta(days=2))
    ends_now = await persist_reservation(other, second, day=DAY, expires_at=NOW)
    payable = await persist_reservation(
        package, third, day=DAY + timedelta(days=1), expires_at=NOW + timedelta(minutes=1)
    )

    expired = await _sweep(db_session)
    await db_session.rollback()

    assert expired == 2
    assert await _statuses(db_session) == {
        ended.id: EXPIRED,
        ends_now.id: EXPIRED,
        payable.id: PENDING,
    }
    assert await _expiry_rows(db_session) == [
        ("Reservation", str(ended.id), AuditAction.UPDATE, EXPIRED_CHANGE),
        ("Reservation", str(ends_now.id), AuditAction.UPDATE, EXPIRED_CHANGE),
    ]


async def test_the_shared_part_stages_and_never_commits(
    db_session, persist_user, persist_package, persist_reservation
):
    """Edge case (condition 1 of David): the caller commits, so a rollback leaves nothing."""
    ended = await persist_reservation(
        await persist_package(), await persist_user(), day=DAY, expires_at=NOW
    )
    ended_id = ended.id

    staged = await stage_expiries(
        ReservationRepository(db_session), AuditService(AuditRepository(db_session)), NOW
    )
    await db_session.rollback()

    assert staged == 1
    assert await _statuses(db_session) == {ended_id: PENDING}
    assert await _expiry_rows(db_session) == []


async def test_a_sweep_with_nothing_overdue_writes_nothing(
    db_session, persist_user, persist_package, persist_reservation
):
    """Edge case: most runs of the task find nothing, and that is no error."""
    payable = await persist_reservation(
        await persist_package(),
        await persist_user(),
        day=DAY,
        expires_at=NOW + timedelta(microseconds=1),
    )

    assert await _sweep(db_session) == 0

    assert await _statuses(db_session) == {payable.id: PENDING}
    assert await _expiry_rows(db_session) == []


async def test_a_failed_audit_write_leaves_the_reservation_unexpired(
    db_session, persist_user, persist_package, persist_reservation
):
    """Unhappy path: with the audit table gone the sweep fails, and no expiry is stored."""
    ended = await persist_reservation(
        await persist_package(), await persist_user(), day=DAY, expires_at=NOW
    )
    ended_id = ended.id
    await db_session.execute(text("DROP TABLE audit_logs"))
    await db_session.commit()

    with pytest.raises(OperationalError):
        await _sweep(db_session)
    await db_session.rollback()

    assert await _statuses(db_session) == {ended_id: PENDING}


@pytest.mark.parametrize("sweeps_first", [True, False], ids=["sweep-first", "booking-first"])
async def test_a_sweep_and_a_booking_audit_an_expiry_once(
    db_session,
    persist_user,
    persist_package,
    persist_reservation,
    reservation_service,
    sweeps_first,
):
    """Edge case: whichever of the two comes first expires the reservation; the other does not."""
    other, tourist = await persist_user(), await persist_user()
    package = await persist_package()
    ended = await persist_reservation(package, other, day=TOMORROW, expires_at=NOW)
    booking = ReservationCreate(service_id=package.id, reservation_date=TOMORROW)

    if sweeps_first:
        assert await _sweep(db_session) == 1
    booked = await reservation_service.create_reservation(booking, tourist)
    if not sweeps_first:
        assert await _sweep(db_session) == 0

    assert await _statuses(db_session) == {ended.id: EXPIRED, booked.id: PENDING}
    assert await _expiry_rows(db_session) == [
        ("Reservation", str(ended.id), AuditAction.UPDATE, EXPIRED_CHANGE)
    ]
