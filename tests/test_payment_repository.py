"""Tests of PaymentRepository on the suite's database (BE-16, ADR-0030, ADR-0034).

Rows are seeded through the ORM, bypassing every rule. What a rollback leaves shows what the
repository did not commit.
"""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import Reservation
from app.repositories.payment_repository import PaymentRepository

EXPIRES_AT = datetime(2026, 12, 15, 17, 30, tzinfo=UTC)


@pytest.fixture
async def reservation(persist_package, persist_user, persist_reservation) -> Reservation:
    """A pending reservation of a tourist, committed."""
    package = await persist_package()
    tourist = await persist_user()
    stored: Reservation = await persist_reservation(
        package, tourist, day=date(2027, 1, 20), expires_at=EXPIRES_AT
    )
    return stored


def _attempt(
    reservation_id: int, reference: str, status: PaymentStatus = PaymentStatus.pending
) -> PaymentAttempt:
    """Builds an attempt to pay a reservation, pending unless told otherwise."""
    return PaymentAttempt(
        reservation_id=reservation_id,
        reference=reference,
        status=status,
        amount=Decimal("50000.00"),
    )


async def _count(db_session) -> int:
    """Counts the stored attempts."""
    count: int = (
        await db_session.execute(select(func.count()).select_from(PaymentAttempt))
    ).scalar_one()
    return count


async def test_add_flushes_the_attempt_without_committing_it(db_session, reservation):
    """Happy path: the attempt gets its id and its defaults at once; a rollback leaves no row."""
    attempt = await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))

    assert attempt.id is not None
    assert attempt.refund_due is False
    await db_session.rollback()
    assert await _count(db_session) == 0


async def test_add_lets_the_reference_index_refuse_a_repeated_reference(db_session, reservation):
    """Unhappy path: the flush asks the index at once, so the error comes from add."""
    repository = PaymentRepository(db_session)
    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))

    with pytest.raises(IntegrityError):
        await repository.add(_attempt(reservation.id, "ref-1"))


async def test_add_lets_the_key_refuse_an_attempt_of_no_reservation(db_session, reservation):
    """Unhappy path: an attempt of a reservation that does not exist is refused by its key."""
    with pytest.raises(IntegrityError):
        await PaymentRepository(db_session).add(_attempt(reservation.id + 1, "ref-1"))


async def test_add_lets_the_index_refuse_a_second_pending_attempt(db_session, reservation):
    """Unhappy path: a reservation has one attempt without a result at most (ADR-0034)."""
    repository = PaymentRepository(db_session)
    await repository.add(_attempt(reservation.id, "ref-1"))

    with pytest.raises(IntegrityError):
        await repository.add(_attempt(reservation.id, "ref-2"))


async def test_pending_attempt_reads_the_one_that_waits_for_its_result(db_session, reservation):
    """Happy path: the reservation's pending attempt, and not the one that has its result."""
    repository = PaymentRepository(db_session)
    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
    waiting = await repository.add(_attempt(reservation.id, "ref-2"))

    assert await repository.pending_attempt(reservation.id) is waiting


async def test_pending_attempt_returns_none_when_the_reservation_has_none(
    db_session, reservation, persist_package, persist_user, persist_reservation
):
    """Unhappy path: its attempt has a result, and another reservation's pending one is not its."""
    other = await persist_reservation(
        await persist_package(), await persist_user(), day=date(2027, 1, 21), expires_at=EXPIRES_AT
    )
    repository = PaymentRepository(db_session)
    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
    await repository.add(_attempt(other.id, "ref-2"))

    assert await repository.pending_attempt(reservation.id) is None
