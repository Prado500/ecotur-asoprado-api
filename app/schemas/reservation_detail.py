"""Answers of the two routes that serve the detail of one reservation (BE-95, ADR-0042).

And the body and the answer of the route that cancels it, with the refund the detail says (BE-72).

A module of its own: the audit schemas already import the reservation ones, so naming
AuditLogResponse in app/schemas/reservation.py would close a cycle.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.payment import PaymentStatus
from app.models.reservation import ReservationStatus
from app.schemas.audit import AuditLogResponse
from app.schemas.reservation import AdminReservationResponse, OwnReservationResponse


class OwnPaymentResponse(BaseModel):
    """An approved payment of a reservation, as its tourist reads it.

    An output DTO on BaseModel, with no input rule (backlog A9). It carries both references:
    the app's finds the payment here, and the gateway's, there.

    Attributes:
        reference: The reference the app gave the gateway.
        gateway_transaction_id: The one the gateway gave back with the result; null if none.
        settled_at: When the app recorded the result, in UTC; null while there is none.
        refund_due: False for the payment that confirmed the reservation; true for one that did
            not, whose money waits to be refunded (ADR-0034).
    """

    model_config = ConfigDict(from_attributes=True)

    reference: str
    gateway_transaction_id: str | None
    settled_at: datetime | None
    refund_due: bool


class UnapprovedPaymentResponse(BaseModel):
    """A payment of a reservation that was not approved, as its tourist reads it (ADR-0046).

    An output DTO on BaseModel, with no input rule (backlog A9). It carries what a client needs
    to recognize the transaction the tourist came back with, and nothing else.

    Attributes:
        gateway_transaction_id: The id the gateway gave the transaction; null if none.
        status: Why it is here: declined, voided or error.
    """

    model_config = ConfigDict(from_attributes=True)

    gateway_transaction_id: str | None
    status: PaymentStatus


class AdminPaymentResponse(OwnPaymentResponse):
    """A payment row of a reservation, whatever its result, as an admin reads it.

    Extends OwnPaymentResponse, another output DTO (backlog A9).

    Attributes:
        id: The row's id; its audit rows carry it as their entity_id.
        status: The result; pending while the gateway has not told it.
        amount: The reservation's frozen price when the attempt started.
        payment_method: How it was paid, as the gateway names it; null if it did not say.
        created_at: When the row was stored, in UTC.
    """

    id: int
    status: PaymentStatus
    amount: Decimal
    payment_method: str | None
    created_at: datetime


class OwnReservationDetailResponse(OwnReservationResponse):
    """One reservation of its tourist: the row of the listing, its payments and its cancellation.

    No key has a default on purpose: an answer built without a list lacks the key, and cannot
    pass for a reservation with no payments. The receipt of a refund is not shown (ADR-0047).

    Attributes:
        payments: Its approved payments, by id. Empty if there is none, also in a confirmed
            reservation.
        unapproved_payments: Its declined, voided and failed payments, by id; empty if there is
            none. An attempt that waits for its result is in neither list (ADR-0046).
        can_cancel: Whether it can be cancelled now.
        refund_if_cancelled: What cancelling it now gives back, zero included; null if it cannot
            be cancelled. The client sends it back as expected_refund.
        refund_amount: What its tourist is owed for having cancelled it; null if nothing. It is
            not refund_due, which is about a payment.
        refunded_at: When that refund was done, in UTC; null while it is not.
    """

    payments: list[OwnPaymentResponse]
    unapproved_payments: list[UnapprovedPaymentResponse]
    can_cancel: bool
    refund_if_cancelled: Decimal | None
    refund_amount: Decimal | None
    refunded_at: datetime | None


class ReservationCancellation(BaseModel):
    """What a tourist sends to cancel one of their own reservations (BE-72, ADR-0047).

    Attributes:
        expected_refund: The refund_if_cancelled they read, zero included. If it is no longer
            that one, nothing is cancelled.
    """

    expected_refund: Decimal = Field(..., ge=0, decimal_places=2)


class CancelledReservationResponse(BaseModel):
    """A reservation just cancelled by its tourist (BE-72, ADR-0047).

    An output DTO on BaseModel, with no input rule (backlog A9).

    Attributes:
        id: The reservation's id.
        status: cancelled.
        refund_amount: What is owed for it; zero, and never null, if nothing is.
    """

    id: int
    status: ReservationStatus
    refund_amount: Decimal


class AdminReservationDetailResponse(AdminReservationResponse):
    """One reservation as an admin or a superadmin reads it: the row, its payments, its changes.

    Neither list has a default, as in OwnReservationDetailResponse.

    Attributes:
        payments: Every payment row of the reservation, by id.
        audit_trail: The audit rows of the reservation and of those payments, oldest first.
    """

    payments: list[AdminPaymentResponse]
    audit_trail: list[AuditLogResponse]
