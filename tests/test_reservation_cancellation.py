"""Tests of the rule that cancels a reservation and says how much is refunded (BE-72; ADR-0047).

The amount is a pure function of the reservation and an instant, so its cases give the instant in
UTC and touch no database. The write runs over the real audit service and the test's own session.
"""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditAction, AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.repositories.audit_repository import AuditRepository
from app.services.audit_service import AuditService
from app.services.reservation_cancellation import refund_if_cancelled, stage_cancellation

DAY = date(2027, 3, 3)
IN_TIME = datetime(2027, 2, 20, 17, 0, tzinfo=UTC)
WINDOW_END = datetime(2027, 2, 20, 17, 15, tzinfo=UTC)
PRICE, REFUND, NOTHING = Decimal("50000.00"), Decimal("40000.00"), Decimal("0.00")
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired


def _reservation(
    status: ReservationStatus = CONFIRMED, total_amount: Decimal = PRICE
) -> Reservation:
    """Builds a reservation of March 3, 2027 that is never stored."""
    return Reservation(reservation_date=DAY, status=status, total_amount=total_amount)


async def _stored(
    db_session: AsyncSession, reservation_id: int
) -> tuple[ReservationStatus, Decimal | None]:
    """Returns the status and the refund of a reservation as the database has them."""
    row = await db_session.execute(
        select(Reservation.status, Reservation.refund_amount).where(
            Reservation.id == reservation_id
        )
    )
    return row.tuples().one()


async def _audit_rows(db_session) -> list[tuple]:
    """Returns every audit row as (entity, id, action, author, changes), in order."""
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


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        pytest.param(datetime(2027, 3, 1, 16, 59, 30, tzinfo=UTC), REFUND, id="11:59:30"),
        pytest.param(datetime(2027, 3, 1, 16, 59, 59, tzinfo=UTC), REFUND, id="11:59:59"),
        pytest.param(datetime(2027, 3, 1, 17, 0, 0, tzinfo=UTC), NOTHING, id="12:00:00"),
    ],
)
def test_the_refund_ends_after_the_whole_minute_of_the_limit(now: datetime, expected: Decimal):
    """Edge case: on March 1 in Colombia, 11:59 is still in time to its last second."""
    assert refund_if_cancelled(_reservation(), live=True, now=now) == expected


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        pytest.param(datetime(2027, 3, 3, 4, 59, 59, tzinfo=UTC), NOTHING, id="day-before"),
        pytest.param(datetime(2027, 3, 3, 5, 0, 0, tzinfo=UTC), None, id="its-day"),
        pytest.param(datetime(2027, 3, 4, 17, 0, 0, tzinfo=UTC), None, id="past-day"),
    ],
)
def test_cancelling_ends_when_the_day_starts_in_colombia(now: datetime, expected: Decimal | None):
    """Edge case: 23:59:59 of March 2 in Colombia is already March 3 in UTC, and still in time."""
    assert refund_if_cancelled(_reservation(), live=True, now=now) == expected


@pytest.mark.parametrize(
    ("paid", "expected"),
    [("50000.00", "40000.00"), ("50000.33", "40000.26")],
)
def test_the_refund_is_a_share_of_what_was_paid_with_two_decimals(paid: str, expected: str):
    """Happy path: the text is compared too, since the client sends the amount back as it reads."""
    refund = refund_if_cancelled(_reservation(total_amount=Decimal(paid)), live=True, now=IN_TIME)

    assert str(refund) == expected


def test_an_unpaid_reservation_can_be_cancelled_and_is_refunded_nothing():
    """Happy path: a live pending reservation can be cancelled, and nobody paid anything."""
    refund = refund_if_cancelled(_reservation(PENDING), live=True, now=IN_TIME)

    assert str(refund) == "0.00"


@pytest.mark.parametrize("status", [PENDING, CANCELLED, EXPIRED])
def test_a_reservation_that_is_not_live_cannot_be_cancelled(status: ReservationStatus):
    """Unhappy path: the caller's real status decides, even if the column still says pending."""
    assert refund_if_cancelled(_reservation(status), live=False, now=IN_TIME) is None


async def test_a_cancellation_with_a_refund_is_written_and_audited(
    db_session, persist_user, persist_package, persist_reservation
):
    """Happy path: one UPDATE row by the tourist carries the status and the amount, as text."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=WINDOW_END, status=CONFIRMED
    )

    stage_cancellation(
        AuditService(AuditRepository(db_session)), reservation, REFUND, tourist.cedula
    )
    await db_session.commit()

    assert await _stored(db_session, reservation.id) == (CANCELLED, REFUND)
    assert await _audit_rows(db_session) == [
        (
            "Reservation",
            str(reservation.id),
            AuditAction.UPDATE,
            tourist.cedula,
            {
                "status": {"old": "confirmed", "new": "cancelled"},
                "refund_amount": {"old": None, "new": "40000.00"},
            },
        )
    ]


async def test_a_cancellation_without_a_refund_leaves_the_amount_empty(
    db_session, persist_user, persist_package, persist_reservation
):
    """Edge case: zero is stored as no refund, and the audit row carries only the status."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=WINDOW_END
    )

    stage_cancellation(
        AuditService(AuditRepository(db_session)), reservation, NOTHING, tourist.cedula
    )
    await db_session.commit()

    assert await _stored(db_session, reservation.id) == (CANCELLED, None)
    assert await _audit_rows(db_session) == [
        (
            "Reservation",
            str(reservation.id),
            AuditAction.UPDATE,
            tourist.cedula,
            {"status": {"old": "pending", "new": "cancelled"}},
        )
    ]


async def test_staging_a_cancellation_never_commits(
    db_session, persist_user, persist_package, persist_reservation
):
    """Edge case: the caller ends the transaction, so a rollback leaves nothing."""
    tourist = await persist_user()
    cedula = tourist.cedula
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=WINDOW_END, status=CONFIRMED
    )
    reservation_id = reservation.id

    stage_cancellation(AuditService(AuditRepository(db_session)), reservation, REFUND, cedula)
    await db_session.flush()
    await db_session.rollback()

    assert await _stored(db_session, reservation_id) == (CONFIRMED, None)
    assert await _audit_rows(db_session) == []
