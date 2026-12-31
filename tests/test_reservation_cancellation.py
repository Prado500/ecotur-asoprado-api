"""Tests of cancelling a reservation and of the refund it is owed (BE-72; ADR-0047).

The amount is a pure function of the reservation and an instant, so its cases give the instant in
UTC and touch no database. The write runs over the real audit service and the test's own session.
The service cancels and marks the refund as done, with the rules' clock fixed.
"""

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import event, select, text, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import CancellationConflictError, NotFoundError
from app.models.audit import AuditAction, AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.models.user import UserRole
from app.repositories.audit_repository import AuditRepository
from app.schemas.reservation import ReservationCreate
from app.services import availability_rules
from app.services.audit_service import AuditService
from app.services.reservation_cancellation import refund_if_cancelled, stage_cancellation

DAY = date(2027, 3, 3)
IN_TIME = datetime(2027, 2, 20, 17, 0, tzinfo=UTC)
WINDOW_END = datetime(2027, 2, 20, 17, 15, tzinfo=UTC)
TOO_LATE = datetime(2027, 3, 1, 17, 0, tzinfo=UTC)  # noon in Bogotá: the limit just passed
ITS_DAY = datetime(2027, 3, 3, 5, 0, tzinfo=UTC)  # its first instant in Bogotá
PRICE, REFUND, NOTHING = Decimal("50000.00"), Decimal("40000.00"), Decimal("0.00")
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
RECEIPT = "Transfer 000123"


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


# --- The service: a tourist cancels ---


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """The rules' clock, in time for the refund until a test moves it.

    Returns:
        SimpleNamespace: Its now attribute is the instant the service reads.
    """
    current = SimpleNamespace(now=IN_TIME)
    monkeypatch.setattr(availability_rules, "utc_now", lambda: current.now)
    return current


@pytest.fixture
async def booked(persist_user, persist_package, persist_reservation):
    """Async factory of a committed reservation of March 3, 2027, with its tourist."""

    async def _book(status: ReservationStatus = CONFIRMED) -> SimpleNamespace:
        tourist, package = await persist_user(), await persist_package()
        row = await persist_reservation(
            package, tourist, day=DAY, expires_at=WINDOW_END, status=status
        )
        return SimpleNamespace(
            id=row.id, tourist=tourist, cedula=tourist.cedula, package_id=package.id
        )

    return _book


@pytest.fixture
async def owed(db_session, booked):
    """A cancelled reservation whose refund is still owed."""
    reservation = await booked(CANCELLED)
    await db_session.execute(
        update(Reservation).where(Reservation.id == reservation.id).values(refund_amount=REFUND)
    )
    await db_session.commit()
    return reservation


@pytest.fixture
def sent(db_session) -> Iterator[list[str]]:
    """Records every statement sent to the database, the ones of a flush included."""
    statements: list[str] = []

    def record(_conn, _cursor, statement, _parameters, _context, _executemany) -> None:
        statements.append(statement)

    engine = db_session.get_bind()
    event.listen(engine, "before_cursor_execute", record)
    yield statements
    event.remove(engine, "before_cursor_execute", record)


async def _refund_mark(
    db_session: AsyncSession, reservation_id: int
) -> tuple[datetime | None, str | None]:
    """Returns when the refund was done and its receipt as the database has them.

    SQLite gives the instant back without its zone, which is UTC.
    """
    row = await db_session.execute(
        select(Reservation.refunded_at, Reservation.refund_receipt).where(
            Reservation.id == reservation_id
        )
    )
    refunded_at, receipt = row.tuples().one()
    return refunded_at and refunded_at.replace(tzinfo=UTC), receipt


async def test_cancelling_an_unpaid_reservation_frees_its_tourist_and_its_date(
    db_session, reservation_service, clock, booked, persist_user
):
    """Happy path: nothing is owed; the tourist books again, and someone else takes the date."""
    unpaid, other = await booked(PENDING), await persist_user()

    cancelled = await reservation_service.cancel_own(unpaid.id, unpaid.tourist, NOTHING)

    assert (cancelled.id, cancelled.status, cancelled.refund_amount) == (unpaid.id, CANCELLED, None)
    assert await _stored(db_session, unpaid.id) == (CANCELLED, None)
    for tourist, day in ((unpaid.tourist, DAY + timedelta(days=1)), (other, DAY)):
        again = await reservation_service.create_reservation(
            ReservationCreate(service_id=unpaid.package_id, reservation_date=day), tourist
        )
        assert await _stored(db_session, again.id) == (PENDING, None)


@pytest.mark.parametrize(
    ("now", "refund", "stored"),
    [
        pytest.param(IN_TIME, REFUND, REFUND, id="in-time"),
        pytest.param(TOO_LATE, NOTHING, None, id="too-late"),
    ],
)
async def test_cancelling_a_paid_reservation_stores_what_is_owed(
    db_session, reservation_service, clock, booked, now, refund, stored
):
    """Happy path and edge: past the limit it is cancelled too, and nothing is owed."""
    paid = await booked()
    clock.now = now

    cancelled = await reservation_service.cancel_own(paid.id, paid.tourist, refund)

    assert (cancelled.id, cancelled.status, cancelled.refund_amount) == (paid.id, CANCELLED, stored)
    await db_session.rollback()  # only what the service committed is left
    assert await _stored(db_session, paid.id) == (CANCELLED, stored)
    changes: dict[str, dict[str, str | None]] = {"status": {"old": "confirmed", "new": "cancelled"}}
    if stored is not None:
        changes["refund_amount"] = {"old": None, "new": str(stored)}
    assert await _audit_rows(db_session) == [
        ("Reservation", str(paid.id), AuditAction.UPDATE, paid.cedula, changes)
    ]


async def test_a_reservation_of_someone_else_is_refused_as_one_that_does_not_exist(
    db_session, reservation_service, clock, booked, persist_user
):
    """Unhappy path: both refusals are the same, so nobody learns which reservations exist."""
    paid, other = await booked(), await persist_user()

    with pytest.raises(NotFoundError) as not_theirs:
        await reservation_service.cancel_own(paid.id, other, REFUND)
    with pytest.raises(NotFoundError) as missing:
        await reservation_service.cancel_own(paid.id + 1, other, REFUND)
    await db_session.commit()  # nothing was left staged either

    assert not_theirs.value.detail == missing.value.detail
    assert await _stored(db_session, paid.id) == (CONFIRMED, None)
    assert await _audit_rows(db_session) == []


@pytest.mark.parametrize(
    ("status", "now"),
    [
        pytest.param(CANCELLED, IN_TIME, id="already-cancelled"),
        pytest.param(PENDING, WINDOW_END, id="expired-by-the-clock"),
        pytest.param(EXPIRED, IN_TIME, id="marked-expired"),
        pytest.param(CONFIRMED, ITS_DAY, id="its-day-is-today"),
        pytest.param(CONFIRMED, ITS_DAY + timedelta(days=1), id="its-day-was-yesterday"),
    ],
)
async def test_a_reservation_that_cannot_be_cancelled_stays_as_it_is(
    db_session, reservation_service, clock, booked, status, now
):
    """Unhappy path: the real status and the day decide, and nothing is written."""
    reservation = await booked(status)
    clock.now = now

    with pytest.raises(CancellationConflictError):
        await reservation_service.cancel_own(reservation.id, reservation.tourist, NOTHING)
    await db_session.commit()  # nothing was left staged either

    assert await _stored(db_session, reservation.id) == (status, None)
    assert await _audit_rows(db_session) == []


async def test_an_amount_that_the_limit_changed_cancels_nothing(
    db_session, reservation_service, clock, booked
):
    """Unhappy path: the tourist read the refund, and the limit passed before confirming."""
    paid = await booked()
    clock.now = TOO_LATE

    with pytest.raises(CancellationConflictError):
        await reservation_service.cancel_own(paid.id, paid.tourist, REFUND)
    await db_session.commit()  # nothing was left staged either

    assert await _stored(db_session, paid.id) == (CONFIRMED, None)
    assert await _audit_rows(db_session) == []


async def test_an_amount_that_a_payment_changed_cancels_nothing(
    db_session, reservation_service, clock, booked
):
    """Unhappy path: it was paid after the read; the session still holds the unpaid copy."""
    unpaid = await booked(PENDING)
    await db_session.execute(
        update(Reservation)
        .where(Reservation.id == unpaid.id)
        .values(status=CONFIRMED)
        .execution_options(synchronize_session=False)
    )
    await db_session.commit()

    with pytest.raises(CancellationConflictError):
        await reservation_service.cancel_own(unpaid.id, unpaid.tourist, NOTHING)
    await db_session.commit()  # nothing was left staged either

    assert await _stored(db_session, unpaid.id) == (CONFIRMED, None)
    assert await _audit_rows(db_session) == []


# --- The service: an admin marks the refund as done ---


async def test_marking_a_refund_stores_when_and_its_receipt(
    db_session, reservation_service, clock, owed, persist_user
):
    """Happy path: one UPDATE row by the admin carries both, and the amount does not change."""
    admin = await persist_user(role=UserRole.admin)
    cedula = admin.cedula

    marked = await reservation_service.mark_refunded(owed.id, RECEIPT, admin)

    assert (marked.id, marked.refunded_at, marked.refund_receipt) == (owed.id, IN_TIME, RECEIPT)
    await db_session.rollback()  # only what the service committed is left
    assert await _refund_mark(db_session, owed.id) == (IN_TIME, RECEIPT)
    assert await _stored(db_session, owed.id) == (CANCELLED, REFUND)
    assert await _audit_rows(db_session) == [
        (
            "Reservation",
            str(owed.id),
            AuditAction.UPDATE,
            cedula,
            {
                "refunded_at": {"old": None, "new": "2027-02-20T17:00:00Z"},
                "refund_receipt": {"old": None, "new": RECEIPT},
            },
        )
    ]


async def test_a_refund_is_marked_only_once(
    db_session, reservation_service, clock, owed, persist_user
):
    """Unhappy path: the second mark is refused, and the first receipt and its hour stay."""
    admin = await persist_user(role=UserRole.admin)
    await reservation_service.mark_refunded(owed.id, RECEIPT, admin)
    clock.now = TOO_LATE

    with pytest.raises(CancellationConflictError):
        await reservation_service.mark_refunded(owed.id, "Transfer 000999", admin)
    await db_session.commit()  # nothing was left staged either

    assert await _refund_mark(db_session, owed.id) == (IN_TIME, RECEIPT)
    assert len(await _audit_rows(db_session)) == 1


@pytest.mark.parametrize("status", [CANCELLED, CONFIRMED])
async def test_a_reservation_without_a_refund_cannot_be_marked(
    db_session, reservation_service, clock, booked, persist_user, status
):
    """Unhappy path: nothing is owed to one cancelled without a refund, or not cancelled."""
    reservation, admin = await booked(status), await persist_user(role=UserRole.admin)

    with pytest.raises(CancellationConflictError):
        await reservation_service.mark_refunded(reservation.id, RECEIPT, admin)
    await db_session.commit()  # nothing was left staged either

    assert await _refund_mark(db_session, reservation.id) == (None, None)
    assert await _audit_rows(db_session) == []


async def test_a_reservation_that_does_not_exist_cannot_be_marked(
    db_session, reservation_service, clock, owed, persist_user
):
    """Unhappy path: an unknown id is not found, and the one that is owed stays pending."""
    admin = await persist_user(role=UserRole.admin)

    with pytest.raises(NotFoundError):
        await reservation_service.mark_refunded(owed.id + 1, RECEIPT, admin)
    await db_session.commit()  # nothing was left staged either

    assert await _refund_mark(db_session, owed.id) == (None, None)
    assert await _audit_rows(db_session) == []


# --- Both writes: with their audit row or not at all, and locking only the reservation ---


async def test_a_cancellation_whose_audit_row_fails_is_not_stored(
    db_session, reservation_service, clock, booked
):
    """Unhappy path: with the audit table gone, the reservation is still confirmed."""
    paid = await booked()
    await db_session.execute(text("DROP TABLE audit_logs"))
    await db_session.commit()

    with pytest.raises(OperationalError):
        await reservation_service.cancel_own(paid.id, paid.tourist, REFUND)
    await db_session.rollback()

    assert await _stored(db_session, paid.id) == (CONFIRMED, None)


async def test_a_mark_whose_audit_row_fails_is_not_stored(
    db_session, reservation_service, clock, owed, persist_user
):
    """Unhappy path: with the audit table gone, the refund is still owed."""
    admin = await persist_user(role=UserRole.admin)
    await db_session.execute(text("DROP TABLE audit_logs"))
    await db_session.commit()

    with pytest.raises(OperationalError):
        await reservation_service.mark_refunded(owed.id, RECEIPT, admin)
    await db_session.rollback()

    assert await _refund_mark(db_session, owed.id) == (None, None)


async def test_cancelling_and_marking_lock_the_reservation_and_never_touch_its_payments(
    reservation_service, clock, booked, persist_user, sent, sent_to_postgresql
):
    """Edge case: a gateway notice locks the payment first, so touching it here could deadlock."""
    paid, admin = await booked(), await persist_user(role=UserRole.admin)
    sent.clear()
    sent_to_postgresql.clear()

    await reservation_service.cancel_own(paid.id, paid.tourist, REFUND)
    await reservation_service.mark_refunded(paid.id, RECEIPT, admin)

    assert sum(statement.startswith("UPDATE reservations") for statement in sent) == 2
    assert not [statement for statement in sent if "payment_attempts" in statement]
    locks = [statement for statement in sent_to_postgresql if "FOR UPDATE" in statement]
    assert len(locks) == 2
    assert all("FROM reservations" in statement for statement in locks)
