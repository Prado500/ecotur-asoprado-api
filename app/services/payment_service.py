"""Payments of reservations: a tourist starts one, and the gateway settles it (BE-16, ADR-0034)."""

from collections.abc import Mapping
from datetime import date, datetime
from typing import NamedTuple
from uuid import uuid4

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import NotFoundError, ReservationNotPayableError
from app.models.audit import AuditAction
from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import TouristService
from app.models.user import User
from app.repositories.payment_repository import PaymentRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.unit_of_work import UnitOfWork
from app.services import availability_rules
from app.services.audit_service import SYSTEM_ACTOR, AuditService, audit_value, changed_fields
from app.services.payment_gateway import Checkout, PaymentEvent, PaymentGateway, PaymentRequest

# The columns the CREATE row of an attempt records: the attempt as stored (ADR-0021, point 6).
_STARTED_COLUMNS = ("reservation_id", "reference", "status", "amount")
# And those of a later transaction's row, born with its result (ADR-0036).
_ANOTHER_TRANSACTION_COLUMNS = (
    *_STARTED_COLUMNS,
    "gateway_transaction_id",
    "payment_method",
    "settled_at",
    "refund_due",
)


class StartedPayment(NamedTuple):
    """The attempt the tourist pays, and where: a new one, or the one that waits for its result.

    Attributes:
        attempt: The stored attempt, pending.
        checkout: The gateway's page for it.
        expires_at: When the reservation's payment window ends, in UTC: the deadline to pay.
        created: True if this call started the attempt; False if it gave back the open one.
    """

    attempt: PaymentAttempt
    checkout: Checkout
    expires_at: datetime
    created: bool


def _still_offered(package: TouristService, day: date) -> bool:
    """Tells whether a reservation's package still offers its day (A4, A5 and B2 of BE-16).

    Args:
        package: The reservation's package, with its windows loaded.
        day: The reservation's day.

    Returns:
        True if the package is out of the recycle bin, active, and offers the day by its mode
        and its windows.
    """
    windows = [(window.start_date, window.end_date) for window in package.availability_windows]
    return (
        package.deleted_at is None
        and package.is_available
        and availability_rules.offers_day(package.availability_mode, windows, day)
    )


def _may_confirm(
    reservation: Reservation, live: bool, attempt: PaymentAttempt, event: PaymentEvent, today: date
) -> bool:
    """Tells whether an approved payment may confirm its reservation (B1 to B3 of BE-16).

    It may when the gateway charged the attempt's amount, the reservation is neither paid nor
    cancelled, and its package still offers its date. One whose window ended may be confirmed
    too (B1), but not if its day has come: an exception declared for want of notice
    (ADR-0034). Whether its date is free, the index decides.

    Args:
        reservation: The reservation, locked, with its package and windows loaded.
        live: Whether it is live now (ADR-0028, point 7).
        attempt: The approved attempt.
        event: The gateway's notice of the approval.
        today: Today's date in Colombia.

    Returns:
        True if the reservation may be confirmed; False if the payment waits to be refunded.
    """
    return (
        event.amount == attempt.amount
        and reservation.status in (ReservationStatus.pending, ReservationStatus.expired)
        and _still_offered(reservation.service, reservation.reservation_date)
        and (live or reservation.reservation_date > today)
    )


class PaymentService:
    """Business rules of payments. It ends its own transaction (ADR-0030)."""

    def __init__(
        self,
        payment_repo: PaymentRepository,
        reservation_repo: ReservationRepository,
        audit_service: AuditService,
        unit_of_work: UnitOfWork,
        gateway: PaymentGateway,
    ) -> None:
        self.payment_repo = payment_repo
        self.reservation_repo = reservation_repo
        self.audit_service = audit_service
        self.unit_of_work = unit_of_work
        self.gateway = gateway

    async def start_payment(self, reservation_id: int, tourist: User) -> StartedPayment:
        """Starts an attempt to pay a tourist's reservation, and asks the gateway for its page.

        It locks the reservation's row and checks, in this order: the reservation exists and is
        the tourist's; it is not paid; it is live, by the clock and not by the column (ADR-0028,
        point 7); its package is out of the recycle bin, active, and offers its date. A
        reservation has one attempt without a result at most (ADR-0034): if one waits, it is
        given back with its page, and nothing is stored or audited, since nothing changes
        (ADR-0021); the request's session ends the transaction, as on a refusal. Otherwise, in
        one transaction (ADR-0030), it stores a pending attempt with a new reference and the
        reservation's frozen price, and audits it as stored, by the tourist. Once an attempt
        has its result, the next call starts a new one, and each attempt is kept (B5, A6).

        Args:
            reservation_id: The reservation to pay.
            tourist: The tourist who pays, as the tourist guard resolved them.

        Returns:
            The attempt, the gateway's page, the deadline to pay, and whether it is new.

        Raises:
            NotFoundError: If no reservation has that id, or it is another tourist's: both get
                the same answer, so nobody learns which reservations exist (ADR-0029).
            ReservationNotPayableError: If the reservation is paid, cancelled or its window
                ended, or its package is inactive, in the recycle bin, or no longer offers the
                date.
        """
        # A failed transaction expires every loaded row; read what is needed first (ADR-0030).
        tourist_id, cedula = tourist.id, tourist.cedula
        locked = await self.reservation_repo.lock(reservation_id, availability_rules.utc_now())
        if locked is None or locked.reservation.user_id != tourist_id:
            raise NotFoundError(detail="Reserva no encontrada.")
        reservation = locked.reservation
        if reservation.status is ReservationStatus.confirmed:
            raise ReservationNotPayableError(detail="La reserva ya está pagada.")
        if not locked.live:
            raise ReservationNotPayableError(
                detail="La reserva ya no se puede pagar: su plazo terminó o fue cancelada."
            )
        if not _still_offered(reservation.service, reservation.reservation_date):
            raise ReservationNotPayableError(
                detail="El paquete de la reserva ya no se ofrece en esa fecha."
            )

        waiting = await self.payment_repo.pending_attempt(reservation.id)
        if waiting is not None:
            checkout = self._checkout(waiting, reservation.expires_at)
            return StartedPayment(waiting, checkout, reservation.expires_at, created=False)

        attempt = await self.payment_repo.add(
            PaymentAttempt(
                reservation_id=reservation.id,
                reference=uuid4().hex,
                status=PaymentStatus.pending,
                amount=reservation.total_amount,
            )
        )
        checkout = self._checkout(attempt, reservation.expires_at)
        self.audit_service.stage_transaction(
            entity_name="PaymentAttempt",
            entity_id=str(attempt.id),
            action=AuditAction.CREATE,
            performed_by=cedula,
            changes={column: audit_value(getattr(attempt, column)) for column in _STARTED_COLUMNS},
        )
        await self.unit_of_work.commit()
        return StartedPayment(attempt, checkout, reservation.expires_at, created=True)

    def _checkout(self, attempt: PaymentAttempt, expires_at: datetime) -> Checkout:
        """Asks the gateway for the page where an attempt is paid, open until the deadline.

        Args:
            attempt: The pending attempt, new or given back.
            expires_at: When the reservation's payment window ends, in UTC.

        Returns:
            The gateway's page for the attempt.
        """
        return self.gateway.start_payment(
            PaymentRequest(attempt.reference, attempt.amount, expires_at, attempt.reservation_id)
        )

    async def handle_event(self, headers: Mapping[str, str], body: bytes) -> None:
        """Applies a gateway's notice about an attempt; a notice that arrives twice counts once.

        The gateway reads the notice first: one it did not sign, or cannot read, raises before
        anything is read or written. A notice that is not about a payment (ADR-0035), whose
        transaction has not ended, of an attempt nobody started, or of a transaction already
        stored, changes nothing. Any other transaction counts, also one on a reference that
        already has its result (ADR-0036). When the index of live dates refuses a confirmation,
        everything is undone and the notice is applied again, as a payment that waits to be
        refunded (ADR-0034).

        Args:
            headers: The headers of the request that brought the notice.
            body: Its body, exactly as it arrived.

        Raises:
            InvalidPaymentEventError: If the gateway did not sign the notice, or cannot read it.
        """
        event = self.gateway.interpret_event(headers, body)
        if event is None:
            return
        now = availability_rules.utc_now()
        if not await self._settle(event, now, may_confirm=True):
            await self.unit_of_work.rollback()
            await self._settle(event, now, may_confirm=False)

    async def _settle(self, event: PaymentEvent, now: datetime, *, may_confirm: bool) -> bool:
        """Records an ended transaction of an attempt and, if approved, decides the reservation.

        In one transaction (ADR-0030): the attempt's first row is locked, and only then is the
        transaction looked for, so a notice that waited for the lock finds it (ADR-0036). An
        approved payment then locks the reservation's row and confirms it if _may_confirm
        allows it; otherwise it waits to be refunded, and the reservation does not change. The
        result, the gateway's transaction, the means of payment and the instant go to the
        attempt's row while it is pending, with an UPDATE audit row of what changed; once it
        has a result, to a new row of the same reference, amount and reservation, with a CREATE
        audit row of it as stored. Both by SYSTEM_ACTOR (ADR-0021, ADR-0028 point 9).

        Args:
            event: The gateway's notice, already checked.
            now: The current instant, in UTC.
            may_confirm: False on the second try, after the index refused the confirmation.

        Returns:
            False if the index of live dates refused the confirmation, with nothing committed:
            the caller rolls back and tries again without confirming. True otherwise.
        """
        if event.status is PaymentStatus.pending:
            return True
        attempt = await self.payment_repo.lock_by_reference(event.reference)
        if attempt is None or await self.payment_repo.holds_transaction(event.transaction_id):
            return True
        refund_due = False
        if event.status is PaymentStatus.approved:
            locked = await self.reservation_repo.lock(attempt.reservation_id, now)
            # The foreign key keeps the reservation of every attempt (ON DELETE RESTRICT).
            assert locked is not None
            reservation, today = locked.reservation, availability_rules.colombia_today()
            if may_confirm and _may_confirm(reservation, locked.live, attempt, event, today):
                old_status = reservation.status
                try:
                    await self.reservation_repo.confirm(reservation.id)
                except IntegrityError:
                    return False
                self.audit_service.stage_transaction(
                    entity_name="Reservation",
                    entity_id=str(reservation.id),
                    action=AuditAction.UPDATE,
                    performed_by=SYSTEM_ACTOR,
                    changes={"status": {"old": audit_value(old_status), "new": "confirmed"}},
                )
            else:
                refund_due = True
        settled = {
            "status": event.status,
            "gateway_transaction_id": event.transaction_id,
            "payment_method": event.payment_method,
            "settled_at": now,
            "refund_due": refund_due,
        }
        if attempt.status is PaymentStatus.pending:
            # Compared before writing: an UPDATE records only what changed (ADR-0021).
            changes = changed_fields(attempt, settled)
            for field in changes:
                setattr(attempt, field, settled[field])
            self.audit_service.stage_transaction(
                entity_name="PaymentAttempt",
                entity_id=str(attempt.id),
                action=AuditAction.UPDATE,
                performed_by=SYSTEM_ACTOR,
                changes=changes,
            )
        else:
            another = await self.payment_repo.add(
                PaymentAttempt(
                    reservation_id=attempt.reservation_id,
                    reference=attempt.reference,
                    amount=attempt.amount,
                    **settled,
                )
            )
            self.audit_service.stage_transaction(
                entity_name="PaymentAttempt",
                entity_id=str(another.id),
                action=AuditAction.CREATE,
                performed_by=SYSTEM_ACTOR,
                changes={
                    column: audit_value(getattr(another, column))
                    for column in _ANOTHER_TRANSACTION_COLUMNS
                },
            )
        await self.unit_of_work.commit()
        return True
