"""Tests of the detail of one reservation, its snapshot and its reads (BE-95; ADR-0042).

The payments that were not approved, in a list apart, are BE-105's (ADR-0046).

The service runs over the real repositories and the test's own session, which stands for the
request's. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá. A payment notice that lands
between two reads cannot be tried here, since the suite has one connection: PostgreSQL showed it
(docs/deuda/BE-95/medicion-foto.md). What these tests hold is that every read runs on a
connection that carries the options of the snapshot.
"""

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import event, func, select, text
from sqlalchemy.dialects.postgresql import asyncpg
from sqlalchemy.exc import OperationalError

from app.adapters.fake_payment_gateway import FakePaymentGateway
from app.core.exceptions import NotFoundError
from app.models.audit import AuditAction, AuditLog
from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import Reservation, ReservationStatus
from app.models.user import User, UserRole
from app.repositories.audit_repository import AuditRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.read_snapshot import SNAPSHOT_OPTIONS, ReadSnapshot
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.unit_of_work import UnitOfWork
from app.schemas.reservation import ReservationCreate
from app.services import availability_rules
from app.services.audit_service import AuditService
from app.services.payment_gateway import PaymentEvent
from app.services.payment_service import PaymentService
from app.services.reservation_detail_service import ReservationDetailService

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
WINDOW_ENDS = NOW + timedelta(minutes=20)
DAY = date(2027, 1, 20)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
EXPIRED = ReservationStatus.expired


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the services read."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def detail_service(db_session) -> ReservationDetailService:
    """The detail service over the test's own session, snapshot included."""
    return ReservationDetailService(
        ReadSnapshot(db_session),
        ReservationRepository(db_session),
        PaymentRepository(db_session),
        AuditService(AuditRepository(db_session)),
    )


@pytest.fixture
async def booked(persist_package, persist_user, persist_reservation) -> tuple[User, Reservation]:
    """A tourist and their pending reservation, within its payment window."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=WINDOW_ENDS
    )
    return tourist, reservation


@pytest.fixture
def persist_attempt(db_session):
    """Factory that commits a payment row through the ORM, bypassing every rule."""

    async def _persist(
        reservation: Reservation,
        status: PaymentStatus,
        *,
        reference: str = "ref-1",
        **columns: Any,
    ) -> PaymentAttempt:
        attempt = PaymentAttempt(
            reservation_id=reservation.id,
            reference=reference,
            status=status,
            amount=Decimal("50000.00"),
            **columns,
        )
        db_session.add(attempt)
        await db_session.commit()
        return attempt

    return _persist


@pytest.fixture
def isolation_of_reads(db_session) -> Iterator[list[tuple[str, str | None]]]:
    """Records each SELECT sent to the database and the isolation level its connection carries.

    The level is the one asked for as an option of the connection: None when nobody asked, or
    when it was asked for with a transaction open, which SQLAlchemy ignores.

    Yields:
        list[tuple[str, str | None]]: The statements with their level, in order.
    """
    reads: list[tuple[str, str | None]] = []

    def record(conn, _cursor, statement, _parameters, _context, _executemany) -> None:
        if statement.startswith("SELECT"):
            reads.append((statement, conn.get_execution_options().get("isolation_level")))

    engine = db_session.get_bind()
    event.listen(engine, "before_cursor_execute", record)
    yield reads
    event.remove(engine, "before_cursor_execute", record)


async def _audit_count(db_session) -> int:
    """Counts the stored audit rows."""
    count: int = (await db_session.execute(select(func.count()).select_from(AuditLog))).scalar_one()
    return count


# ==========================================
# WHAT A TOURIST READS
# ==========================================


async def test_a_tourist_reads_their_reservation_with_its_package_and_themselves(
    detail_service, booked
):
    """Happy path: the reservation, its real status, and what the answer shows, all loaded."""
    tourist, reservation = booked

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert detail.listed.reservation.id == reservation.id
    assert detail.listed.status is PENDING
    assert detail.listed.reservation.user.cedula == tourist.cedula
    assert detail.listed.reservation.service.id == reservation.service_id
    assert (detail.payments, detail.unapproved_payments) == ([], [])


async def test_another_tourist_reservation_is_not_found_like_one_that_does_not_exist(
    detail_service, booked, persist_user
):
    """Unhappy path (B1): both raise the same error, so nobody learns which ones exist."""
    _, reservation = booked
    stranger = await persist_user()

    with pytest.raises(NotFoundError) as foreign:
        await detail_service.own_detail(stranger, reservation.id)
    with pytest.raises(NotFoundError) as missing:
        await detail_service.own_detail(stranger, reservation.id + 1)

    assert str(foreign.value) == str(missing.value)


async def test_a_pending_reservation_past_its_window_reads_as_expired(
    db_session, detail_service, persist_package, persist_reservation, persist_user
):
    """Edge case (A2): both readers get the real status, and the column stays pending."""
    tourist, admin = await persist_user(), await persist_user(role=UserRole.admin)
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=NOW
    )

    own = await detail_service.own_detail(tourist, reservation.id)
    platform = await detail_service.platform_detail(admin, reservation.id)

    assert (own.listed.status, platform.listed.status) == (EXPIRED, EXPIRED)
    await db_session.refresh(reservation)
    assert reservation.status is PENDING


async def test_a_confirmed_reservation_without_payments_has_both_lists_empty(
    detail_service, persist_package, persist_reservation, persist_user
):
    """Edge case: a confirmed reservation with no payment row is answered all the same."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=WINDOW_ENDS, status=CONFIRMED
    )

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert detail.listed.status is CONFIRMED
    assert (detail.payments, detail.unapproved_payments) == ([], [])


async def test_a_refusal_and_an_approval_of_the_same_reference_go_each_to_its_list(
    detail_service, booked, persist_attempt
):
    """Edge case (C3): a reference may have several rows; the result chooses, not the reference."""
    tourist, reservation = booked
    declined = await persist_attempt(reservation, PaymentStatus.declined)
    approved = await persist_attempt(reservation, PaymentStatus.approved)

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert [payment.id for payment in detail.payments] == [approved.id]
    assert [payment.id for payment in detail.unapproved_payments] == [declined.id]


async def test_a_tourist_sees_both_approvals_and_which_one_did_not_confirm(
    detail_service, booked, persist_attempt
):
    """Edge case (C3): the one that confirmed is not the last; refund_due tells them apart."""
    tourist, reservation = booked
    kept = await persist_attempt(reservation, PaymentStatus.approved)
    owed = await persist_attempt(
        reservation, PaymentStatus.approved, reference="ref-2", refund_due=True
    )

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert [(payment.id, payment.refund_due) for payment in detail.payments] == [
        (kept.id, False),
        (owed.id, True),
    ]


async def test_a_tourist_sees_the_payment_to_refund_of_an_expired_reservation(
    detail_service, persist_package, persist_reservation, persist_user, persist_attempt
):
    """Edge case (P1): the money arrived although the reservation expired."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=NOW, status=EXPIRED
    )
    owed = await persist_attempt(reservation, PaymentStatus.approved, refund_due=True)

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert detail.listed.status is EXPIRED
    assert [(payment.id, payment.refund_due) for payment in detail.payments] == [(owed.id, True)]


@pytest.mark.parametrize(
    "status", [PaymentStatus.declined, PaymentStatus.voided, PaymentStatus.error]
)
async def test_a_payment_that_was_not_approved_is_only_in_its_own_list(
    detail_service, booked, persist_attempt, status: PaymentStatus
):
    """Unhappy path (BE-105): its refund_due is false too, so payments must not carry it."""
    tourist, reservation = booked
    attempt = await persist_attempt(reservation, status)

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert detail.payments == []
    assert [(payment.id, payment.status) for payment in detail.unapproved_payments] == [
        (attempt.id, status)
    ]


async def test_an_attempt_without_a_result_is_in_neither_list(
    detail_service, booked, persist_attempt
):
    """Edge case (BE-105): the gateway has not refused it, and it has no transaction to look for."""
    tourist, reservation = booked
    await persist_attempt(reservation, PaymentStatus.pending)

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert (detail.payments, detail.unapproved_payments) == ([], [])


async def test_the_payments_not_approved_come_by_id(detail_service, booked, persist_attempt):
    """Edge case (BE-105): two refusals stored out of order, with the approval between them."""
    tourist, reservation = booked
    for attempt_id, status in [
        (13, PaymentStatus.declined),
        (12, PaymentStatus.approved),
        (11, PaymentStatus.declined),
    ]:
        await persist_attempt(reservation, status, id=attempt_id)

    detail = await detail_service.own_detail(tourist, reservation.id)

    assert [payment.id for payment in detail.unapproved_payments] == [11, 13]
    assert [payment.id for payment in detail.payments] == [12]


# ==========================================
# WHAT AN ADMIN READS
# ==========================================


@pytest.mark.parametrize("role", [UserRole.admin, UserRole.superadmin])
async def test_an_admin_reads_every_attempt_by_id_and_of_no_other_reservation(
    detail_service,
    booked,
    persist_attempt,
    persist_package,
    persist_reservation,
    persist_user,
    role: UserRole,
):
    """Happy path (P1): the five results of anyone's reservation, stored here out of order."""
    _, reservation = booked
    other = await persist_reservation(
        await persist_package(), await persist_user(), day=DAY, expires_at=WINDOW_ENDS
    )
    for attempt_id, status in [
        (15, PaymentStatus.pending),
        (11, PaymentStatus.declined),
        (14, PaymentStatus.approved),
        (12, PaymentStatus.voided),
        (13, PaymentStatus.error),
    ]:
        await persist_attempt(reservation, status, id=attempt_id)
    await persist_attempt(other, PaymentStatus.approved, reference="ref-other", id=10)

    detail = await detail_service.platform_detail(await persist_user(role=role), reservation.id)

    assert detail.listed.reservation.id == reservation.id
    assert [(payment.id, payment.status) for payment in detail.payments] == [
        (11, PaymentStatus.declined),
        (12, PaymentStatus.voided),
        (13, PaymentStatus.error),
        (14, PaymentStatus.approved),
        (15, PaymentStatus.pending),
    ]


async def test_an_admin_asking_for_no_reservation_gets_not_found(
    detail_service, booked, persist_user
):
    """Unhappy path: the id of no reservation, while another one exists."""
    _, reservation = booked
    admin = await persist_user(role=UserRole.admin)

    with pytest.raises(NotFoundError):
        await detail_service.platform_detail(admin, reservation.id + 1)


async def test_an_admin_reads_the_whole_story_of_a_reservation_and_only_its_own(
    db_session, detail_service, reservation_service, persist_package, persist_user
):
    """Happy path (D3): booked, refused and paid through the real services, the six rows in order.

    The ids collide on purpose: a package, an account and the payments of another reservation
    have rows under the same numbers.
    """
    gateway = FakePaymentGateway("detail-test-events-secret")
    payments = PaymentService(
        PaymentRepository(db_session),
        ReservationRepository(db_session),
        AuditService(AuditRepository(db_session)),
        UnitOfWork(db_session),
        gateway,
    )

    async def pay(reservation: Reservation, tourist: User, status: PaymentStatus, tx: str) -> str:
        """Starts an attempt, sends its notice, and returns the attempt's id as text."""
        attempt = (await payments.start_payment(reservation.id, tourist)).attempt
        notice = PaymentEvent(attempt.reference, tx, status, attempt.amount, "CARD")
        await payments.handle_event(*gateway.notice(notice))
        return str(attempt.id)

    package = await persist_package()
    tourist, other_tourist = await persist_user(cedula="1020304050"), await persist_user()
    admin = await persist_user(role=UserRole.admin)
    reservation = await reservation_service.create_reservation(
        ReservationCreate(service_id=package.id, reservation_date=DAY), tourist
    )
    other = await reservation_service.create_reservation(
        ReservationCreate(service_id=package.id, reservation_date=DAY + timedelta(days=1)),
        other_tourist,
    )
    refused = await pay(reservation, tourist, PaymentStatus.declined, "tx-1")
    await pay(other, other_tourist, PaymentStatus.approved, "tx-2")
    paid = await pay(reservation, tourist, PaymentStatus.approved, "tx-3")
    reservation_id = str(reservation.id)
    db_session.add_all(
        AuditLog(
            entity_name=entity_name,
            entity_id=entity_id,
            action=AuditAction.UPDATE,
            performed_by="1",
        )
        for entity_name in ("TouristService", "User")
        for entity_id in (reservation_id, refused, paid)
    )
    await db_session.commit()

    detail = await detail_service.platform_detail(admin, reservation.id)

    assert detail.listed.status is CONFIRMED
    assert [
        (row.entity_name, row.entity_id, row.action, row.performed_by) for row in detail.audit_trail
    ] == [
        ("Reservation", reservation_id, AuditAction.CREATE, "1020304050"),
        ("PaymentAttempt", refused, AuditAction.CREATE, "1020304050"),
        ("PaymentAttempt", refused, AuditAction.UPDATE, "system"),
        ("PaymentAttempt", paid, AuditAction.CREATE, "1020304050"),
        ("Reservation", reservation_id, AuditAction.UPDATE, "system"),
        ("PaymentAttempt", paid, AuditAction.UPDATE, "system"),
    ]


# ==========================================
# HOW A DETAIL READS
# ==========================================


async def test_a_detail_writes_nothing_and_locks_nothing(
    db_session,
    detail_service,
    persist_package,
    persist_reservation,
    persist_user,
    persist_attempt,
    sent_to_postgresql,
):
    """Edge case (A2): not even for a reservation whose window ended, which a booking expires."""
    tourist, admin = await persist_user(), await persist_user(role=UserRole.admin)
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=NOW
    )
    await persist_attempt(reservation, PaymentStatus.pending)
    await db_session.refresh(reservation)
    stored = (reservation.status, reservation.updated_at)
    rows_before = await _audit_count(db_session)
    sent_to_postgresql.clear()

    await detail_service.own_detail(tourist, reservation.id)
    await detail_service.platform_detail(admin, reservation.id)

    sent = list(sent_to_postgresql)
    assert sent
    assert all(sql.startswith("SELECT") and "FOR UPDATE" not in sql for sql in sent)
    assert await _audit_count(db_session) == rows_before
    await db_session.refresh(reservation)
    assert (reservation.status, reservation.updated_at) == stored


async def test_both_details_ask_postgresql_for_the_payments_by_id(
    detail_service, booked, persist_attempt, persist_user, sent_to_postgresql
):
    """Edge case: SQLite returns the rows by id unasked, and PostgreSQL promises no order.

    The lists the other tests compare come sorted from SQLite with or without the clause, so
    this one reads the statement PostgreSQL would get (backlog BE-31).
    """
    tourist, reservation = booked
    await persist_attempt(reservation, PaymentStatus.approved)
    admin = await persist_user(role=UserRole.admin)
    sent_to_postgresql.clear()

    await detail_service.own_detail(tourist, reservation.id)
    await detail_service.platform_detail(admin, reservation.id)

    reads = [sql for sql in sent_to_postgresql if "FROM payment_attempts" in sql]
    assert len(reads) == 2
    assert all(sql.endswith("ORDER BY payment_attempts.id") for sql in reads)


@pytest.mark.parametrize(
    ("method", "role", "tables"),
    [
        pytest.param(
            "own_detail", UserRole.tourist, {"reservations", "payment_attempts"}, id="tourist"
        ),
        pytest.param(
            "platform_detail",
            UserRole.admin,
            {"reservations", "payment_attempts", "audit_logs"},
            id="admin",
        ),
    ],
)
async def test_every_read_of_a_detail_runs_in_the_snapshot(
    db_session,
    detail_service,
    booked,
    persist_user,
    isolation_of_reads,
    method: str,
    role: UserRole,
    tables: set[str],
):
    """Edge case (E1): the guard leaves a transaction open, and the mode still takes effect.

    Asked for with that transaction open, or after a first read, or never, some read would run
    on a connection without the option.
    """
    tourist, reservation = booked
    reader = tourist if role is UserRole.tourist else await persist_user(role=role)
    await db_session.commit()
    await db_session.execute(select(User).where(User.id == reader.id))  # what the guard does
    assert db_session.in_transaction()
    assert [level for _, level in isolation_of_reads][-1] is None
    isolation_of_reads.clear()

    await getattr(detail_service, method)(reader, reservation.id)

    assert {level for _, level in isolation_of_reads} == {"SERIALIZABLE"}
    for table in tables:
        assert any(f"FROM {table}" in statement for statement, _ in isolation_of_reads)


def test_the_postgresql_options_are_the_snapshot_and_the_driver_knows_them():
    """Edge case (E1): SQLAlchemy says nothing of an option it does not know, so this does."""
    options = SNAPSHOT_OPTIONS["postgresql"]
    dialect = asyncpg.dialect()

    assert options == {"isolation_level": "REPEATABLE READ", "postgresql_readonly": True}
    assert set(options) <= set(dialect.connection_characteristics)
    assert options["isolation_level"] in dialect.get_isolation_level_values(None)


async def test_a_database_without_snapshot_options_is_an_error_and_not_an_answer(
    detail_service, booked, monkeypatch: pytest.MonkeyPatch
):
    """Unhappy path (E1): a dialect nobody thought of never answers without a snapshot."""
    tourist, reservation = booked
    monkeypatch.delitem(SNAPSHOT_OPTIONS, "sqlite")

    with pytest.raises(KeyError):
        await detail_service.own_detail(tourist, reservation.id)


async def test_a_failed_read_is_not_answered_as_a_reservation_without_payments(
    db_session, detail_service, booked
):
    """Unhappy path: a failure of the database reaches the caller."""
    tourist, reservation = booked
    await db_session.execute(text("DROP TABLE payment_attempts"))
    await db_session.commit()

    with pytest.raises(OperationalError):
        await detail_service.own_detail(tourist, reservation.id)
