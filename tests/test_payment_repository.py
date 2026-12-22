"""Tests of PaymentRepository on the suite's database (BE-16, ADR-0030, ADR-0034).

Rows are seeded through the ORM, bypassing every rule. What a rollback leaves shows what the
repository did not commit.
"""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import func, select, update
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


async def test_add_stores_another_transaction_of_a_reference_in_a_row_of_its_own(
    db_session, reservation
):
    """Edge case (BE-91): a reference may have several rows, one per transaction."""
    repository = PaymentRepository(db_session)
    first = await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))

    second = await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.approved))

    assert (first.reference, second.reference) == ("ref-1", "ref-1")
    assert second.id != first.id
    assert await _count(db_session) == 2


async def test_add_lets_the_transaction_index_refuse_a_transaction_stored_twice(
    db_session, reservation
):
    """Unhappy path: the flush asks the index at once, so the error comes from add."""
    repository = PaymentRepository(db_session)
    first = _attempt(reservation.id, "ref-1", PaymentStatus.declined)
    first.gateway_transaction_id = "tx-1"
    await repository.add(first)
    again = _attempt(reservation.id, "ref-2", PaymentStatus.declined)
    again.gateway_transaction_id = "tx-1"

    with pytest.raises(IntegrityError):
        await repository.add(again)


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


async def test_lock_by_reference_reads_the_attempt_it_names(db_session, reservation):
    """Happy path: the attempt with that reference, and no other."""
    repository = PaymentRepository(db_session)
    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
    second = await repository.add(_attempt(reservation.id, "ref-2"))
    await db_session.commit()

    assert await repository.lock_by_reference("ref-2") is second


async def test_lock_by_reference_returns_none_for_an_unknown_reference(db_session, reservation):
    """Unhappy path: no attempt has the reference, also when another one exists."""
    repository = PaymentRepository(db_session)
    await repository.add(_attempt(reservation.id, "ref-1"))

    assert await repository.lock_by_reference("ref-unknown") is None


async def test_lock_by_reference_reads_the_row_for_update_on_postgresql(
    db_session, reservation, sent_to_postgresql
):
    """Edge case: two notices of the same attempt are serialized by this lock on PostgreSQL."""
    await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
    sent_to_postgresql.clear()

    await PaymentRepository(db_session).lock_by_reference("ref-1")

    [read] = sent_to_postgresql
    assert read.startswith("SELECT payment_attempts.id")
    assert read.endswith("FOR UPDATE")


async def test_pending_attempt_reads_without_a_lock_on_postgresql(
    db_session, reservation, sent_to_postgresql
):
    """Edge case: starting a payment locks only the reservation; locking the attempt after it
    would invert the order a notice keeps (attempt, then reservation) (ADR-0034)."""
    await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
    sent_to_postgresql.clear()

    await PaymentRepository(db_session).pending_attempt(reservation.id)

    [read] = sent_to_postgresql
    assert read.startswith("SELECT payment_attempts.id")
    assert "FOR UPDATE" not in read


async def test_lock_by_reference_replaces_a_stale_copy_the_session_holds(db_session, reservation):
    """Edge case: another notice settled the attempt; the copy in the session still says pending."""
    held = await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
    await db_session.commit()
    await db_session.execute(
        update(PaymentAttempt)
        .where(PaymentAttempt.id == held.id)
        .values(status=PaymentStatus.declined),
        execution_options={"synchronize_session": False},
    )
    assert held.status is PaymentStatus.pending

    locked = await PaymentRepository(db_session).lock_by_reference("ref-1")

    assert locked is held
    assert held.status is PaymentStatus.declined


async def test_lock_by_reference_reads_the_first_row_of_a_reference_with_several(
    db_session, reservation
):
    """Happy path (ADR-0036): the attempt the app started, not a later transaction's row."""
    repository = PaymentRepository(db_session)
    started = await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.approved))
    await db_session.commit()

    assert await repository.lock_by_reference("ref-1") is started


async def test_lock_by_reference_locks_one_row_by_its_id_on_postgresql(
    db_session, reservation, sent_to_postgresql
):
    """Edge case: every notice of a reference locks the same row, the one with the lowest id."""
    await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
    sent_to_postgresql.clear()

    await PaymentRepository(db_session).lock_by_reference("ref-1")

    [read] = sent_to_postgresql
    assert read.endswith("ORDER BY payment_attempts.id \n LIMIT %(param_1)s FOR UPDATE")


async def test_holds_transaction_finds_a_transaction_stored_under_any_reference(
    db_session, reservation
):
    """Happy path: the transaction is found by its id alone, whatever reference holds it."""
    stored = _attempt(reservation.id, "ref-1", PaymentStatus.declined)
    stored.gateway_transaction_id = "tx-1"
    await PaymentRepository(db_session).add(stored)

    assert await PaymentRepository(db_session).holds_transaction("tx-1") is True


async def test_holds_transaction_is_false_for_a_transaction_not_stored(db_session, reservation):
    """Unhappy path: an attempt without a transaction, or with another one, does not hold it."""
    repository = PaymentRepository(db_session)
    other = _attempt(reservation.id, "ref-1", PaymentStatus.declined)
    other.gateway_transaction_id = "tx-1"
    await repository.add(other)
    await repository.add(_attempt(reservation.id, "ref-2"))

    assert await repository.holds_transaction("tx-2") is False


async def test_holds_transaction_reads_without_a_lock_on_postgresql(
    db_session, reservation, sent_to_postgresql
):
    """Edge case: the lock is the reference's; this read only looks (ADR-0036)."""
    sent_to_postgresql.clear()

    await PaymentRepository(db_session).holds_transaction("tx-1")

    [read] = sent_to_postgresql
    assert read.startswith("SELECT EXISTS (SELECT *")
    assert "FOR UPDATE" not in read
