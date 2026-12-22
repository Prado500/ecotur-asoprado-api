"""Tests of PaymentService.handle_event on the suite's database (BE-16, ADR-0034).

A tourist starts an attempt at noon in Bogotá, 15 Dec 2026, with the window ending at 12:20;
the gateway's notice arrives at NOW or, for B1, at LATER, after the window. The fake gateway
signs each notice as the real fake does; only the notice that is not about a payment, which the
fake never sends, comes from a double. Two notices at the same instant are PostgreSQL's to test
(David's steps); here they arrive one after the other. A notice of another transaction on a
reference that already has its result is ADR-0036's: its row is a new one, born with its result.
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from unittest.mock import create_autospec

import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import OperationalError

from app.adapters.fake_payment_gateway import FakePaymentGateway
from app.core.exceptions import InvalidPaymentEventError, ReservationNotPayableError
from app.models.audit import AuditAction, AuditLog
from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import (
    Reservation,
    ReservationGroup,
    ReservationStatus,
    ReservationStatusFilter,
)
from app.models.service import AvailabilityMode, TouristService
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.unit_of_work import UnitOfWork
from app.services import availability_rules
from app.services.audit_service import AuditService
from app.services.payment_gateway import PaymentEvent, PaymentGateway
from app.services.payment_service import PaymentService
from app.services.reservation_expiry import expire_overdue_reservations

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
WINDOW_ENDS = NOW + timedelta(minutes=20)
LATER = NOW + timedelta(minutes=50)  # B1: the notice arrives after the window
DAY = date(2027, 1, 20)
SECRET = "settlement-test-events-secret"
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
EXPIRED = ReservationStatus.expired


class Clock:
    """The rules' clock, which a test moves forward."""

    def __init__(self) -> None:
        self.now = NOW

    def __call__(self) -> datetime:
        return self.now


@pytest.fixture(autouse=True)
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    """Fixes the rules' clock at NOW; a test moves it with clock.now = LATER."""
    fixed = Clock()
    monkeypatch.setattr(availability_rules, "utc_now", fixed)
    return fixed


@pytest.fixture
def gateway() -> FakePaymentGateway:
    return FakePaymentGateway(SECRET)


@pytest.fixture
def payment_service(db_session, gateway) -> PaymentService:
    """The payment service over the test's own session, as get_payment_service builds it."""
    return PaymentService(
        PaymentRepository(db_session),
        ReservationRepository(db_session),
        AuditService(AuditRepository(db_session)),
        UnitOfWork(db_session),
        gateway,
    )


@pytest.fixture
async def booked(
    persist_package, persist_user, persist_reservation
) -> tuple[TouristService, User, Reservation]:
    """A package in always, a tourist and their pending reservation, within its window."""
    package = await persist_package()
    tourist = await persist_user()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
    return package, tourist, reservation


async def _start(payment_service: PaymentService, reservation: Reservation, tourist: User):
    """Starts an attempt to pay the reservation, at the clock's time, and returns it."""
    return (await payment_service.start_payment(reservation.id, tourist)).attempt


async def _notify(
    payment_service: PaymentService,
    gateway: FakePaymentGateway,
    attempt: PaymentAttempt,
    status: PaymentStatus = PaymentStatus.approved,
    *,
    transaction_id: str = "fake-1",
    amount: Decimal = Decimal("50000.00"),
) -> None:
    """Sends the gateway's signed notice about an attempt to the service, as the webhook does."""
    event = PaymentEvent(attempt.reference, transaction_id, status, amount, "CARD")
    await payment_service.handle_event(*gateway.notice(event))


async def _state[Row: (Reservation, PaymentAttempt)](db_session, row: Row) -> Row:
    """Re-reads a row as stored, by its key, even after a rollback expired the copy held here."""
    key = inspect(row).identity
    assert key is not None
    stored: Row | None = await db_session.get(type(row), key, populate_existing=True)
    assert stored is not None
    return stored


async def _audit(db_session) -> list[tuple[str, AuditAction, str, dict | None]]:
    """Every audit row after the attempts' CREATE rows: entity, action, author and changes."""
    rows = await db_session.execute(
        select(AuditLog).where(AuditLog.action != AuditAction.CREATE).order_by(AuditLog.id)
    )
    return [(log.entity_name, log.action, log.performed_by, log.changes) for log in rows.scalars()]


async def _rows(db_session) -> list[tuple[str, PaymentStatus, str | None, bool]]:
    """Every stored row of an attempt, by id: reference, status, transaction and refund_due."""
    rows = await db_session.execute(
        select(PaymentAttempt).order_by(PaymentAttempt.id).execution_options(populate_existing=True)
    )
    return [
        (row.reference, row.status, row.gateway_transaction_id, row.refund_due)
        for row in rows.scalars()
    ]


async def _by_system(db_session) -> list[tuple[str, AuditAction, dict | None]]:
    """Every audit row by the system, in order: entity, action and changes."""
    rows = await db_session.execute(
        select(AuditLog).where(AuditLog.performed_by == "system").order_by(AuditLog.id)
    )
    return [(log.entity_name, log.action, log.changes) for log in rows.scalars()]


async def _expire_all(db_session) -> None:
    """Marks every pending reservation expired, by SQL, as the sweep would after the window."""
    await db_session.execute(text("UPDATE reservations SET status = 'expired'"))
    await db_session.commit()


async def test_an_approved_notice_confirms_a_payable_reservation(
    db_session, payment_service, gateway, booked
):
    """Happy path (A3): pending, approved → confirmed; both changes audited by system."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)

    await _notify(payment_service, gateway, attempt)

    stored = await _state(db_session, attempt)
    assert (
        stored.status,
        stored.gateway_transaction_id,
        stored.payment_method,
        stored.refund_due,
    ) == (PaymentStatus.approved, "fake-1", "CARD", False)
    assert stored.settled_at is not None
    assert (await _state(db_session, reservation)).status is CONFIRMED
    [confirmation, settlement] = await _audit(db_session)
    assert confirmation == (
        "Reservation",
        AuditAction.UPDATE,
        "system",
        {"status": {"old": "pending", "new": "confirmed"}},
    )
    assert settlement[:3] == ("PaymentAttempt", AuditAction.UPDATE, "system")
    assert settlement[3] is not None
    assert set(settlement[3]) == {
        "status",
        "gateway_transaction_id",
        "payment_method",
        "settled_at",
    }
    assert settlement[3]["status"] == {"old": "pending", "new": "approved"}


async def test_the_same_notice_twice_counts_once(db_session, payment_service, gateway, booked):
    """Unhappy path guarded: a repeated notice changes nothing and leaves no second audit row."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt)
    before = await _audit(db_session)

    await _notify(payment_service, gateway, attempt)

    assert await _audit(db_session) == before
    assert (await _state(db_session, reservation)).status is CONFIRMED


async def test_a_refused_attempt_keeps_the_reservation_and_the_next_one_pays_it(
    db_session, payment_service, gateway, booked
):
    """Happy path (A6, B5): declined at first, approved after; both attempts stay, with results."""
    _, tourist, reservation = booked
    refused = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, refused, PaymentStatus.declined)
    assert (await _state(db_session, reservation)).status is PENDING

    paid = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, paid, transaction_id="fake-2")

    rows = await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))
    assert [(row.status, row.gateway_transaction_id) for row in rows.scalars()] == [
        (PaymentStatus.declined, "fake-1"),
        (PaymentStatus.approved, "fake-2"),
    ]
    assert (await _state(db_session, reservation)).status is CONFIRMED


@pytest.mark.parametrize("status", [PaymentStatus.voided, PaymentStatus.error])
async def test_any_other_end_is_kept_and_leaves_the_reservation_pending(
    db_session, payment_service, gateway, booked, status
):
    """Edge case (B5): voided and error are results too; only the attempt changes."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)

    await _notify(payment_service, gateway, attempt, status)

    assert (await _state(db_session, attempt)).status is status
    assert (await _state(db_session, reservation)).status is PENDING
    [(entity, *_)] = await _audit(db_session)
    assert entity == "PaymentAttempt"


async def test_a_notice_of_a_transaction_that_has_not_ended_changes_nothing(
    db_session, payment_service, gateway, booked
):
    """Edge case: a pending notice is no result; the attempt keeps waiting for one."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)

    await _notify(payment_service, gateway, attempt, PaymentStatus.pending)

    stored = await _state(db_session, attempt)
    assert (stored.status, stored.gateway_transaction_id) == (PaymentStatus.pending, None)
    assert await _audit(db_session) == []


async def test_a_notice_of_an_attempt_nobody_started_changes_nothing(
    db_session, payment_service, gateway, booked
):
    """Unhappy path: the reference names no attempt; nothing is written."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    stranger = PaymentAttempt(reference="f" * 32, amount=Decimal("50000.00"))

    await _notify(payment_service, gateway, stranger)

    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
    assert (await _state(db_session, reservation)).status is PENDING
    assert await _audit(db_session) == []


async def test_a_signed_notice_that_is_not_about_a_payment_changes_nothing(
    db_session, payment_service, booked
):
    """Edge case (ADR-0035): the gateway signed it and there is nothing to apply: no error, and
    nothing is written."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    other_gateway = create_autospec(PaymentGateway, instance=True)
    other_gateway.interpret_event.return_value = None
    payment_service.gateway = other_gateway

    await payment_service.handle_event({"x-any": "header"}, b"any body")

    other_gateway.interpret_event.assert_called_once_with({"x-any": "header"}, b"any body")
    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
    assert (await _state(db_session, reservation)).status is PENDING
    assert await _audit(db_session) == []


async def test_a_notice_the_gateway_did_not_sign_is_refused_before_reading(
    db_session, payment_service, booked
):
    """Unhappy path: signed with another secret, it raises, and nothing is written."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    impostor = FakePaymentGateway("not-the-secret")

    with pytest.raises(InvalidPaymentEventError):
        await _notify(payment_service, impostor, attempt)

    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
    assert (await _state(db_session, reservation)).status is PENDING


@pytest.mark.parametrize("swept", [True, False], ids=["marked-expired", "still-says-pending"])
async def test_a_late_approval_revives_an_expired_reservation_whose_date_is_free(
    db_session, payment_service, gateway, booked, clock, swept
):
    """Happy path (B1): the window ended, no one took the date; the reservation is confirmed."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    clock.now = LATER
    if swept:
        await _expire_all(db_session)

    await _notify(payment_service, gateway, attempt)

    assert (await _state(db_session, reservation)).status is CONFIRMED
    assert (await _state(db_session, attempt)).refund_due is False
    old = "expired" if swept else "pending"
    assert (await _audit(db_session))[0][3] == {"status": {"old": old, "new": "confirmed"}}


async def test_a_late_approval_whose_date_was_taken_waits_to_be_refunded(
    db_session, payment_service, gateway, booked, clock, persist_user, persist_reservation
):
    """Unhappy path (B1): another live reservation holds the date; the index refuses, and the
    attempt is kept approved and marked refund_due; neither reservation changes."""
    package, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    clock.now = LATER
    await _expire_all(db_session)
    other = await persist_user()
    taker = await persist_reservation(
        package, other, day=DAY, expires_at=LATER + timedelta(minutes=5)
    )

    await _notify(payment_service, gateway, attempt)

    stored = await _state(db_session, attempt)
    assert (stored.status, stored.refund_due) == (PaymentStatus.approved, True)
    assert (await _state(db_session, reservation)).status is EXPIRED
    assert (await _state(db_session, taker)).status is PENDING
    [(entity, action, author, changes)] = await _audit(db_session)
    assert (entity, action, author) == ("PaymentAttempt", AuditAction.UPDATE, "system")
    assert changes is not None
    assert changes["refund_due"] == {"old": False, "new": True}


@pytest.mark.parametrize(
    ("package_change", "late"),
    [
        ({"is_available": False}, False),
        ({"deleted_at": NOW}, False),
        ({"availability_mode": AvailabilityMode.date_ranges}, False),
        ({"is_available": False}, True),
        ({"deleted_at": NOW}, True),
    ],
    ids=[
        "inactive",
        "in-the-recycle-bin",
        "date-left-its-window",
        "late-and-inactive",
        "late-and-in-the-bin",
    ],
)
async def test_an_approval_of_a_reservation_that_could_no_longer_be_paid_waits_to_be_refunded(
    db_session, payment_service, gateway, booked, clock, package_change, late
):
    """Unhappy path (B2, B3): the package was withdrawn after the payment started; also late,
    with the date free (C6): an expired reservation is confirmed only if its package still
    offers its date."""
    package, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    for field, value in package_change.items():
        setattr(package, field, value)
    await db_session.commit()
    if late:
        clock.now = LATER
        await _expire_all(db_session)

    await _notify(payment_service, gateway, attempt)

    stored = await _state(db_session, attempt)
    assert (stored.status, stored.refund_due) == (PaymentStatus.approved, True)
    assert (await _state(db_session, reservation)).status is (EXPIRED if late else PENDING)
    assert [entity for entity, *_ in await _audit(db_session)] == ["PaymentAttempt"]


async def test_a_second_approval_of_a_paid_reservation_waits_to_be_refunded(
    db_session, payment_service, gateway, booked
):
    """Unhappy path (C6): a net. With one open attempt per reservation, a second approval has no
    normal path; one stored by hand and approved after the first is refunded, not kept."""
    _, tourist, reservation = booked
    first = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, first)
    second = await PaymentRepository(db_session).add(
        PaymentAttempt(
            reservation_id=reservation.id,
            reference="e" * 32,
            status=PaymentStatus.pending,
            amount=Decimal("50000.00"),
        )
    )
    await db_session.commit()

    await _notify(payment_service, gateway, second, transaction_id="fake-2")

    assert (await _state(db_session, second)).refund_due is True
    assert (await _state(db_session, first)).refund_due is False
    assert (await _state(db_session, reservation)).status is CONFIRMED


async def test_an_approval_of_another_amount_waits_to_be_refunded(
    db_session, payment_service, gateway, booked
):
    """Unhappy path (C6): the gateway charged what the attempt did not ask for."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)

    await _notify(payment_service, gateway, attempt, amount=Decimal("49999.00"))

    assert (await _state(db_session, attempt)).refund_due is True
    assert (await _state(db_session, reservation)).status is PENDING


@pytest.mark.parametrize(
    ("day", "revived"),
    [(date(2026, 12, 15), False), (date(2026, 12, 16), True)],
    ids=["its-day-is-today", "its-day-is-tomorrow"],
)
async def test_a_late_approval_revives_only_a_reservation_whose_day_is_ahead(
    db_session,
    payment_service,
    gateway,
    clock,
    persist_package,
    persist_user,
    persist_reservation,
    day,
    revived,
):
    """Edge case (C6): a late approval does not revive a reservation for today or earlier, the
    exception declared for want of notice."""
    package, tourist = await persist_package(), await persist_user()
    reservation = await persist_reservation(package, tourist, day=day, expires_at=WINDOW_ENDS)
    attempt = await _start(payment_service, reservation, tourist)
    clock.now = LATER
    await _expire_all(db_session)

    await _notify(payment_service, gateway, attempt)

    assert (await _state(db_session, reservation)).status is (CONFIRMED if revived else EXPIRED)
    assert (await _state(db_session, attempt)).refund_due is not revived


async def test_the_sweep_first_then_the_approval_revives_the_reservation(
    db_session, payment_service, gateway, booked, clock
):
    """Edge case (C4): the scheduled task expires it before the notice; B1 confirms it."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    clock.now = LATER
    db_session.expunge_all()  # the task runs in a session of its own
    await expire_overdue_reservations(
        ReservationRepository(db_session),
        AuditService(AuditRepository(db_session)),
        UnitOfWork(db_session),
    )

    await _notify(payment_service, gateway, attempt)

    assert (await _state(db_session, reservation)).status is CONFIRMED
    assert [changes for _, _, _, changes in await _audit(db_session)][:2] == [
        {"status": {"old": "pending", "new": "expired"}},
        {"status": {"old": "expired", "new": "confirmed"}},
    ]


async def test_the_approval_first_then_the_sweep_leaves_the_reservation_paid(
    db_session, payment_service, gateway, booked, clock
):
    """Edge case (C4): the notice confirms it in its window; the task finds nothing to expire."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt)
    clock.now = LATER
    db_session.expunge_all()  # the task runs in a session of its own

    expired = await expire_overdue_reservations(
        ReservationRepository(db_session),
        AuditService(AuditRepository(db_session)),
        UnitOfWork(db_session),
    )

    assert expired == 0
    assert (await _state(db_session, reservation)).status is CONFIRMED


async def test_nothing_is_stored_when_the_audit_row_cannot_be(
    db_session, payment_service, gateway, booked
):
    """Unhappy path (ADR-0030): without the audit table, neither the result nor the confirmation
    stays."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await db_session.execute(text("DROP TABLE audit_logs"))
    await db_session.commit()

    with pytest.raises(OperationalError):
        await _notify(payment_service, gateway, attempt)
    await db_session.rollback()

    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
    assert (await _state(db_session, reservation)).status is PENDING


async def test_every_reader_sees_a_revived_reservation_as_paid(
    db_session, payment_service, gateway, booked, clock, reservation_service
):
    """Edge case (C5): once revived, it is confirmed for the four queries of ADR-0031, holds its
    date in the calendar, and no longer counts towards the wait for unpaid reservations."""
    package, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    clock.now = LATER
    await _expire_all(db_session)
    await _notify(payment_service, gateway, attempt)

    upcoming = await reservation_service.own_reservations(
        tourist, ReservationGroup.upcoming, limit=20, offset=0
    )
    expired = await reservation_service.matching_reservations(
        cedula=None,
        service_id=None,
        status=ReservationStatusFilter.expired,
        date_from=None,
        date_to=None,
        created_from=None,
        created_to=None,
        limit=20,
        offset=0,
    )
    counts = await reservation_service.counts_by_status(None, None)
    open_days = await reservation_service.available_days(package.id, DAY, DAY)
    unpaid = await ReservationRepository(db_session).count_expired_unpaid(
        tourist.id, LATER - timedelta(hours=24), LATER
    )

    assert [(row.reservation.id, row.status) for row in upcoming] == [(reservation.id, CONFIRMED)]
    assert expired == []
    assert counts._asdict() == {"pending": 0, "confirmed": 1, "cancelled": 0, "expired": 0}
    assert open_days == []
    assert unpaid == 0


@pytest.mark.parametrize(
    "first", [PaymentStatus.declined, PaymentStatus.voided, PaymentStatus.error]
)
async def test_an_approval_after_a_result_of_the_same_reference_confirms_the_reservation(
    db_session, payment_service, gateway, booked, first
):
    """Happy path (B1, B2 of BE-91): Wompi takes another transaction on a refused reference;
    it is kept in a row of its own and confirms the reservation, as any approved payment."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt, first, transaction_id="tx-refused")

    await _notify(payment_service, gateway, attempt, transaction_id="tx-approved")

    ref = attempt.reference
    assert await _rows(db_session) == [
        (ref, first, "tx-refused", False),
        (ref, PaymentStatus.approved, "tx-approved", False),
    ]
    assert (await _state(db_session, reservation)).status is CONFIRMED
    [*_, confirmation, created] = await _by_system(db_session)
    assert confirmation == (
        "Reservation",
        AuditAction.UPDATE,
        {"status": {"old": "pending", "new": "confirmed"}},
    )
    assert created[:2] == ("PaymentAttempt", AuditAction.CREATE)
    assert created[2] is not None
    assert {key: value for key, value in created[2].items() if key != "settled_at"} == {
        "reservation_id": reservation.id,
        "reference": ref,
        "status": "approved",
        "amount": "50000.00",
        "gateway_transaction_id": "tx-approved",
        "payment_method": "CARD",
        "refund_due": False,
    }
    assert created[2]["settled_at"].startswith("2026-12-15T17:00:00")


async def test_an_approval_after_a_refusal_whose_date_was_taken_waits_to_be_refunded(
    db_session, payment_service, gateway, booked, clock, persist_user, persist_reservation
):
    """Unhappy path (B1 of BE-91, David's case): the tourist pays later on the refused page and
    another reservation holds the date; the payment is kept and waits to be refunded."""
    package, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")
    clock.now = LATER
    await _expire_all(db_session)
    taker = await persist_reservation(
        package, await persist_user(), day=DAY, expires_at=LATER + timedelta(minutes=5)
    )

    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")

    assert [row[1:] for row in await _rows(db_session)] == [
        (PaymentStatus.declined, "tx-1", False),
        (PaymentStatus.approved, "tx-2", True),
    ]
    assert (await _state(db_session, reservation)).status is EXPIRED
    assert (await _state(db_session, taker)).status is PENDING
    [*_, (entity, action, changes)] = await _by_system(db_session)
    assert (entity, action) == ("PaymentAttempt", AuditAction.CREATE)
    assert changes is not None
    assert (changes["status"], changes["refund_due"]) == ("approved", True)


async def test_a_second_refusal_of_a_reference_is_kept_in_a_row_of_its_own(
    db_session, payment_service, gateway, booked
):
    """Edge case (B2 of BE-91): two refused transactions, two rows; the reservation waits."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")

    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-2")

    assert [row[1:] for row in await _rows(db_session)] == [
        (PaymentStatus.declined, "tx-1", False),
        (PaymentStatus.declined, "tx-2", False),
    ]
    assert (await _state(db_session, reservation)).status is PENDING
    assert [(entity, action) for entity, action, _ in await _by_system(db_session)] == [
        ("PaymentAttempt", AuditAction.UPDATE),
        ("PaymentAttempt", AuditAction.CREATE),
    ]


async def test_a_refusal_after_an_approval_is_kept_and_the_reservation_stays_paid(
    db_session, payment_service, gateway, booked
):
    """Edge case (case 4 of the probe; Wompi does not send it): the refusal gets its row and
    changes nothing else."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt, transaction_id="tx-1")

    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-2")

    assert [row[1:] for row in await _rows(db_session)] == [
        (PaymentStatus.approved, "tx-1", False),
        (PaymentStatus.declined, "tx-2", False),
    ]
    assert (await _state(db_session, reservation)).status is CONFIRMED


async def test_an_approval_after_an_approval_of_the_same_reference_waits_to_be_refunded(
    db_session, payment_service, gateway, booked
):
    """Unhappy path (A5, point 8; Wompi does not send it): the reservation keeps one approved
    payment, and the second waits to be refunded."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt, transaction_id="tx-1")

    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")

    assert [row[1:] for row in await _rows(db_session)] == [
        (PaymentStatus.approved, "tx-1", False),
        (PaymentStatus.approved, "tx-2", True),
    ]
    assert (await _state(db_session, reservation)).status is CONFIRMED


async def test_an_approval_of_another_amount_after_a_refusal_waits_to_be_refunded(
    db_session, payment_service, gateway, booked
):
    """Unhappy path: the new row keeps the attempt's amount, and the one charged decides."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")

    await _notify(
        payment_service, gateway, attempt, transaction_id="tx-2", amount=Decimal("49999.00")
    )

    [_, another] = (
        await db_session.execute(
            select(PaymentAttempt)
            .order_by(PaymentAttempt.id)
            .execution_options(populate_existing=True)
        )
    ).scalars()
    assert (another.amount, another.refund_due) == (Decimal("50000.00"), True)
    assert (await _state(db_session, reservation)).status is PENDING


async def test_the_same_notice_of_another_transaction_twice_counts_once(
    db_session, payment_service, gateway, booked
):
    """Unhappy path guarded (C2 of BE-91): the transaction is found, so nothing is written."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")
    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")
    before = (await _rows(db_session), await _by_system(db_session))

    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")

    assert (await _rows(db_session), await _by_system(db_session)) == before


async def test_a_transaction_already_stored_under_another_reference_changes_nothing(
    db_session, payment_service, gateway, booked
):
    """Unhappy path (C2 of BE-91): a transaction counts once, whatever reference the notice
    names; the attempt it names keeps waiting."""
    _, tourist, reservation = booked
    first = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, first)
    second = await PaymentRepository(db_session).add(
        PaymentAttempt(
            reservation_id=reservation.id,
            reference="e" * 32,
            status=PaymentStatus.pending,
            amount=Decimal("50000.00"),
        )
    )
    await db_session.commit()
    before = await _by_system(db_session)

    await _notify(payment_service, gateway, second)

    assert (await _state(db_session, second)).status is PaymentStatus.pending
    assert await _by_system(db_session) == before


async def test_an_approval_on_the_refused_reference_leaves_the_new_attempt_open(
    db_session, payment_service, gateway, booked
):
    """Edge case (C4 of BE-91; reservation 31 of David's round): "Pagar" opened another
    attempt after the refusal, and the old page is paid; the reservation is confirmed, and the
    new attempt stays pending, since a paid reservation is not paid again."""
    _, tourist, reservation = booked
    refused = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, refused, PaymentStatus.declined, transaction_id="tx-1")
    opened = await _start(payment_service, reservation, tourist)

    await _notify(payment_service, gateway, refused, transaction_id="tx-2")

    assert await _rows(db_session) == [
        (refused.reference, PaymentStatus.declined, "tx-1", False),
        (opened.reference, PaymentStatus.pending, None, False),
        (refused.reference, PaymentStatus.approved, "tx-2", False),
    ]
    assert (await _state(db_session, reservation)).status is CONFIRMED
    with pytest.raises(ReservationNotPayableError):
        await payment_service.start_payment(reservation.id, tourist)


async def test_paying_the_attempt_left_open_too_waits_to_be_refunded(
    db_session, payment_service, gateway, booked
):
    """Unhappy path (C4 of BE-91): the tourist also pays the new attempt; that payment waits
    to be refunded, and the one that confirmed is kept."""
    _, tourist, reservation = booked
    refused = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, refused, PaymentStatus.declined, transaction_id="tx-1")
    opened = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, refused, transaction_id="tx-2")

    await _notify(payment_service, gateway, opened, transaction_id="tx-3")

    assert [row[1:] for row in await _rows(db_session)] == [
        (PaymentStatus.declined, "tx-1", False),
        (PaymentStatus.approved, "tx-3", True),
        (PaymentStatus.approved, "tx-2", False),
    ]
    assert (await _state(db_session, reservation)).status is CONFIRMED


async def test_an_approval_on_the_refused_reference_after_the_new_attempt_paid_is_refunded(
    db_session, payment_service, gateway, booked
):
    """Unhappy path (C4 of BE-91): the new attempt confirmed first; the old page's payment is
    kept in a row of its own and waits to be refunded."""
    _, tourist, reservation = booked
    refused = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, refused, PaymentStatus.declined, transaction_id="tx-1")
    opened = await _start(payment_service, reservation, tourist)
    await _notify(payment_service, gateway, opened, transaction_id="tx-2")

    await _notify(payment_service, gateway, refused, transaction_id="tx-3")

    assert await _rows(db_session) == [
        (refused.reference, PaymentStatus.declined, "tx-1", False),
        (opened.reference, PaymentStatus.approved, "tx-2", False),
        (refused.reference, PaymentStatus.approved, "tx-3", True),
    ]
    assert (await _state(db_session, reservation)).status is CONFIRMED


async def test_a_notice_looks_for_its_transaction_only_after_locking_its_attempt(
    db_session, payment_service, gateway, booked, sent_to_postgresql
):
    """Edge case (C2 of BE-91): on PostgreSQL a second notice waits for the lock, and only a
    read made after it sees what the first one stored; the reservation is locked after both."""
    _, tourist, reservation = booked
    attempt = await _start(payment_service, reservation, tourist)
    sent_to_postgresql.clear()

    await _notify(payment_service, gateway, attempt)

    lock, lookup, *rest = sent_to_postgresql
    assert lock.startswith("SELECT payment_attempts.id")
    assert lock.endswith("FOR UPDATE")
    assert lookup.startswith("SELECT EXISTS")
    assert any(read.startswith("SELECT reservations.id") for read in rest)
