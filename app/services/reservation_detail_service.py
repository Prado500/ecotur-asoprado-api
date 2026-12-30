"""The detail of one reservation, for its tourist and for an admin (BE-95, ADR-0042)."""

from datetime import datetime
from decimal import Decimal
from typing import NamedTuple

from app.core.exceptions import NotFoundError
from app.models.audit import AuditedEntity, AuditLog
from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import ReservationStatus
from app.models.user import User
from app.repositories.payment_repository import PaymentRepository
from app.repositories.read_snapshot import ReadSnapshot
from app.repositories.reservation_repository import ListedReservation, ReservationRepository
from app.services import availability_rules
from app.services.audit_service import AuditService
from app.services.reservation_cancellation import refund_if_cancelled

# The results that are not an approval. pending is not one of them: it is having no result yet.
_NOT_APPROVED = frozenset({PaymentStatus.declined, PaymentStatus.voided, PaymentStatus.error})

# The real statuses of a reservation that no longer holds its date; any other is live.
_NOT_LIVE = frozenset({ReservationStatus.cancelled, ReservationStatus.expired})


class OwnReservationDetail(NamedTuple):
    """A reservation as its tourist reads it.

    Attributes:
        listed: The reservation and its real status.
        payments: Its approved payments, by id: the one that confirmed it, and those that wait
            to be refunded (refund_due).
        unapproved_payments: Its declined, voided and failed payments, by id. Apart, because
            their refund_due is false too, which in payments means "this one confirmed the
            reservation" (ADR-0046).
        refund_if_cancelled: What cancelling it now gives back, zero included; None if it
            cannot be cancelled (ADR-0047).
    """

    listed: ListedReservation
    payments: list[PaymentAttempt]
    unapproved_payments: list[PaymentAttempt]
    refund_if_cancelled: Decimal | None


class PlatformReservationDetail(NamedTuple):
    """A reservation as an admin reads it.

    Attributes:
        listed: The reservation and its real status.
        payments: Every payment row of it, whatever its result, by id.
        audit_trail: The audit rows of the reservation and of those payments, oldest first.
    """

    listed: ListedReservation
    payments: list[PaymentAttempt]
    audit_trail: list[AuditLog]


class ReservationDetailService:
    """Reads one reservation with its payments; it writes nothing.

    It is apart from ReservationService because it only reads: it needs no unit of work and no
    settings, and whoever books needs neither the payments nor the snapshot. Every read of a
    detail sees one instant of the database (ReadSnapshot).
    """

    def __init__(
        self,
        snapshot: ReadSnapshot,
        reservation_repo: ReservationRepository,
        payment_repo: PaymentRepository,
        audit_service: AuditService,
    ) -> None:
        self.snapshot = snapshot
        self.reservation_repo = reservation_repo
        self.payment_repo = payment_repo
        self.audit_service = audit_service

    async def own_detail(self, tourist: User, reservation_id: int) -> OwnReservationDetail:
        """Returns one of a tourist's own reservations with its payments that have a result.

        A payment is chosen by its result, never by being the last one nor by its reference:
        after an approval, the gateway may still bring another transaction (ADR-0036). The
        approved ones and the ones that were not go in two lists, and the attempt that waits for
        its result, in neither (ADR-0046). The refund comes from the function the cancellation
        applies, at the instant the real status was read at (ADR-0047).

        Args:
            tourist: The tourist who asks, as the tourist guard resolved them.
            reservation_id: The reservation's id.

        Returns:
            The reservation with its real status, its approved payments, those that were not
            approved, and what cancelling it now gives back.

        Raises:
            NotFoundError: If no reservation has that id, or it is another tourist's: both get
                the same answer, so nobody learns which reservations exist.
        """
        await self.snapshot.begin()
        now = availability_rules.utc_now()
        listed = await self._find(reservation_id, now, tourist_id=tourist.id)
        payments = await self.payment_repo.list_of_reservation(reservation_id)
        return OwnReservationDetail(
            listed,
            payments=[payment for payment in payments if payment.status is PaymentStatus.approved],
            unapproved_payments=[
                payment for payment in payments if payment.status in _NOT_APPROVED
            ],
            refund_if_cancelled=refund_if_cancelled(
                listed.reservation, listed.status not in _NOT_LIVE, now
            ),
        )

    async def platform_detail(self, viewer: User, reservation_id: int) -> PlatformReservationDetail:
        """Returns any reservation with every payment row and its audit rows.

        The audit rows of a payment are stored under the payment's id, so they are looked for
        with the reservation's. Which of them the viewer sees, the access policy says (ADR-0041).

        Args:
            viewer: The admin or superadmin who asks, as the admin guard resolved them.
            reservation_id: The reservation's id.

        Returns:
            The reservation with its real status, its payments and its audit rows.

        Raises:
            NotFoundError: If no reservation has that id.
        """
        await self.snapshot.begin()
        listed = await self._find(reservation_id, availability_rules.utc_now(), tourist_id=None)
        payments = await self.payment_repo.list_of_reservation(reservation_id)
        audit_trail = await self.audit_service.trail_of(
            viewer,
            {
                AuditedEntity.RESERVATION: [str(reservation_id)],
                AuditedEntity.PAYMENT_ATTEMPT: [str(payment.id) for payment in payments],
            },
        )
        return PlatformReservationDetail(listed, payments, audit_trail)

    async def _find(
        self, reservation_id: int, now: datetime, *, tourist_id: int | None
    ) -> ListedReservation:
        """Reads the reservation, or says it does not exist.

        Args:
            reservation_id: The reservation's id.
            now: The instant its real status is decided at, in UTC.
            tourist_id: The only tourist whose reservation may be found; None for anyone's.

        Returns:
            The reservation and its real status.

        Raises:
            NotFoundError: If the repository finds none.
        """
        listed = await self.reservation_repo.find(reservation_id, now, tourist_id=tourist_id)
        if listed is None:
            raise NotFoundError(detail="Reserva no encontrada.")
        return listed
