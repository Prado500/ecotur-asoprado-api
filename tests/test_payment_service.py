"""Tests of PaymentService.start_payment on the suite's database (BE-16, ADR-0034).

A tourist starts an attempt to pay a reservation, or gets back the one that waits for its result.
The rules' clock is fixed at 15 Dec 2026, noon in Bogotá. Each refusal raises its domain error and
stores nothing: no attempt, no audit row.
The gateway is a double autospecced on the fake one, so what the service asks of it is checked.
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, create_autospec

import pytest
from sqlalchemy import func, select

from app.adapters.fake_payment_gateway import FakePaymentGateway
from app.core.exceptions import NotFoundError, ReservationNotPayableError
from app.models.audit import AuditAction, AuditLog
from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import ReservationStatus
from app.models.service import AvailabilityMode
from app.repositories.audit_repository import AuditRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.unit_of_work import UnitOfWork
from app.services import availability_rules
from app.services.audit_service import AuditService
from app.services.payment_gateway import Checkout, PaymentRequest
from app.services.payment_service import PaymentService

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
DAY = date(2027, 1, 20)
WINDOW_ENDS = NOW + timedelta(minutes=20)


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the payment service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def gateway() -> MagicMock:
    """The fake gateway, as a double that answers as the real fake does."""
    double: MagicMock = create_autospec(FakePaymentGateway, instance=True)
    double.start_payment.side_effect = FakePaymentGateway("secret").start_payment
    return double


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


async def _attempts(db_session) -> list[PaymentAttempt]:
    """Returns every stored attempt, by id."""
    rows = await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))
    return list(rows.scalars().all())


async def _audit_rows(db_session) -> int:
    """Counts the stored audit rows."""
    count: int = (await db_session.execute(select(func.count()).select_from(AuditLog))).scalar_one()
    return count


def _utc(moment: datetime) -> datetime:
    """Reads an instant SQLite gave back without a zone as the UTC it is (BE-31)."""
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)


async def test_a_tourist_starts_an_attempt_to_pay_a_pending_reservation(
    db_session, payment_service, gateway, persist_package, persist_user, persist_reservation
):
    """Happy path: a pending attempt with a new reference and the frozen price, audited."""
    tourist = await persist_user()
    package = await persist_package()
    # An earlier reservation, so the paid one's id is not also the attempt's or the tourist's.
    await persist_reservation(
        package, tourist, day=DAY, expires_at=NOW, status=ReservationStatus.expired
    )
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)

    started = await payment_service.start_payment(reservation.id, tourist)

    [stored] = await _attempts(db_session)
    assert stored is started.attempt
    assert (stored.reservation_id, stored.status, stored.amount, stored.refund_due) == (
        reservation.id,
        PaymentStatus.pending,
        Decimal("50000.00"),
        False,
    )
    assert len(stored.reference) == 32
    assert int(stored.reference, 16) >= 0
    assert (stored.gateway_transaction_id, stored.payment_method, stored.settled_at) == (
        None,
        None,
        None,
    )
    assert started.checkout == Checkout(f"https://pasarela-falsa.invalid/pagar/{stored.reference}")
    assert _utc(started.expires_at) == WINDOW_ENDS
    [request] = [call.args[0] for call in gateway.start_payment.call_args_list]
    assert request == PaymentRequest(
        stored.reference, Decimal("50000.00"), started.expires_at, reservation.id
    )
    [log] = (await db_session.execute(select(AuditLog))).scalars().all()
    assert (log.entity_name, log.entity_id, log.action, log.performed_by) == (
        "PaymentAttempt",
        str(stored.id),
        AuditAction.CREATE,
        tourist.cedula,
    )
    assert log.changes == {
        "reservation_id": reservation.id,
        "reference": stored.reference,
        "status": "pending",
        "amount": "50000.00",
    }
    await db_session.refresh(reservation)
    assert reservation.status is ReservationStatus.pending


async def test_a_second_call_gives_back_the_attempt_that_waits_for_its_result(
    db_session, payment_service, gateway, persist_package, persist_user, persist_reservation
):
    """Edge case (ADR-0034): one attempt without a result per reservation; the open one comes
    back with the same page, and nothing new is stored or audited."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)

    first = await payment_service.start_payment(reservation.id, tourist)
    second = await payment_service.start_payment(reservation.id, tourist)

    [stored] = await _attempts(db_session)
    assert first.attempt is stored
    assert second.attempt is stored
    assert (first.created, second.created) == (True, False)
    assert second.checkout == first.checkout
    assert _utc(second.expires_at) == WINDOW_ENDS
    requests = [call.args[0] for call in gateway.start_payment.call_args_list]
    expected = PaymentRequest(
        stored.reference, Decimal("50000.00"), first.expires_at, reservation.id
    )
    assert requests == [expected] * 2
    assert await _audit_rows(db_session) == 1


@pytest.mark.parametrize(
    ("result", "refund_due"),
    [
        (PaymentStatus.declined, False),
        (PaymentStatus.voided, False),
        (PaymentStatus.error, False),
        (PaymentStatus.approved, True),
    ],
    ids=["declined", "voided", "error", "approved-waiting-for-a-refund"],
)
async def test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one(
    db_session,
    payment_service,
    persist_package,
    persist_user,
    persist_reservation,
    result,
    refund_due,
):
    """Happy path (A10, B5): once the open attempt has its result, a new one starts and both
    stay; also after an approval that waits to be refunded, while the reservation is payable."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
    first = await payment_service.start_payment(reservation.id, tourist)
    first.attempt.status, first.attempt.refund_due = result, refund_due
    await db_session.commit()

    second = await payment_service.start_payment(reservation.id, tourist)

    assert second.created is True
    assert second.attempt.reference != first.attempt.reference
    assert [(row.id, row.status) for row in await _attempts(db_session)] == [
        (first.attempt.id, result),
        (second.attempt.id, PaymentStatus.pending),
    ]
    assert await _audit_rows(db_session) == 2


@pytest.mark.parametrize(
    ("row", "field", "value"),
    [("reservation", "expires_at", NOW), ("package", "is_available", False)],
    ids=["window-ended", "package-inactive"],
)
async def test_an_open_attempt_is_not_given_back_once_the_reservation_cannot_be_paid(
    db_session,
    payment_service,
    gateway,
    persist_package,
    persist_user,
    persist_reservation,
    row,
    field,
    value,
):
    """Unhappy path (B4, A4): with an attempt waiting, the refusal comes first, as without one."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
    await payment_service.start_payment(reservation.id, tourist)
    setattr({"reservation": reservation, "package": package}[row], field, value)
    await db_session.commit()

    with pytest.raises(ReservationNotPayableError):
        await payment_service.start_payment(reservation.id, tourist)

    assert len(await _attempts(db_session)) == 1
    assert await _audit_rows(db_session) == 1
    gateway.start_payment.assert_called_once()


async def test_an_unknown_reservation_is_not_found(
    db_session, payment_service, gateway, persist_user
):
    """Unhappy path: no reservation has the id; nothing is written."""
    tourist = await persist_user()

    with pytest.raises(NotFoundError):
        await payment_service.start_payment(999, tourist)

    assert await _attempts(db_session) == []
    assert await _audit_rows(db_session) == 0
    gateway.start_payment.assert_not_called()


@pytest.mark.parametrize(
    ("status", "expires_at"),
    [(ReservationStatus.pending, WINDOW_ENDS), (ReservationStatus.expired, NOW)],
    ids=["payable", "expired"],
)
async def test_another_tourists_reservation_is_not_found(
    db_session,
    payment_service,
    gateway,
    persist_package,
    persist_user,
    persist_reservation,
    status,
    expires_at,
):
    """Unhappy path (B6): someone else's reservation answers as one that does not exist.

    Also when it could not be paid anyway: the owner is checked first, so the answer never says
    anything about another tourist's reservation (ADR-0029, points 3 and 4).
    """
    owner, intruder = await persist_user(), await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(
        package, owner, day=DAY, expires_at=expires_at, status=status
    )

    with pytest.raises(NotFoundError):
        await payment_service.start_payment(reservation.id, intruder)

    assert await _attempts(db_session) == []
    assert await _audit_rows(db_session) == 0
    gateway.start_payment.assert_not_called()


@pytest.mark.parametrize(
    ("status", "expires_at"),
    [
        (ReservationStatus.pending, NOW),
        (ReservationStatus.pending, NOW - timedelta(minutes=5)),
        (ReservationStatus.expired, WINDOW_ENDS),
        (ReservationStatus.cancelled, WINDOW_ENDS),
        (ReservationStatus.confirmed, WINDOW_ENDS),
    ],
    ids=["window-ends-now", "window-ended", "expired", "cancelled", "paid"],
)
async def test_a_reservation_that_cannot_be_paid_is_refused(
    db_session,
    payment_service,
    gateway,
    persist_package,
    persist_user,
    persist_reservation,
    status,
    expires_at,
):
    """Unhappy path (B4): paid, cancelled, or past its window even while it says pending."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(
        package, tourist, day=DAY, expires_at=expires_at, status=status
    )

    with pytest.raises(ReservationNotPayableError):
        await payment_service.start_payment(reservation.id, tourist)

    assert await _attempts(db_session) == []
    assert await _audit_rows(db_session) == 0
    gateway.start_payment.assert_not_called()


@pytest.mark.parametrize(
    ("package_state", "windows"),
    [
        ({"is_available": False}, None),
        ({"deleted_at": NOW - timedelta(hours=1)}, None),
        (
            {"mode": AvailabilityMode.date_ranges},
            [(DAY + timedelta(days=1), DAY + timedelta(days=9))],
        ),
        ({"mode": AvailabilityMode.date_ranges}, []),
    ],
    ids=["inactive", "in-the-recycle-bin", "date-out-of-its-windows", "no-window-left"],
)
async def test_a_reservation_whose_package_no_longer_offers_its_date_is_refused(
    db_session,
    payment_service,
    gateway,
    persist_package,
    persist_user,
    persist_reservation,
    package_state,
    windows,
):
    """Unhappy path (A4, A5, B2): nobody pays for a service ASOPRADO no longer offers."""
    tourist = await persist_user()
    package = await persist_package(windows=windows, **package_state)
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)

    with pytest.raises(ReservationNotPayableError):
        await payment_service.start_payment(reservation.id, tourist)

    assert await _attempts(db_session) == []
    assert await _audit_rows(db_session) == 0
    gateway.start_payment.assert_not_called()


async def test_a_package_window_that_covers_the_date_lets_it_be_paid(
    db_session, payment_service, persist_package, persist_user, persist_reservation
):
    """Edge case: a window in date_ranges that starts and ends on the day still offers it."""
    tourist = await persist_user()
    package = await persist_package(mode=AvailabilityMode.date_ranges, windows=[(DAY, DAY)])
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)

    started = await payment_service.start_payment(reservation.id, tourist)

    assert started.attempt.status is PaymentStatus.pending
    assert len(await _attempts(db_session)) == 1
