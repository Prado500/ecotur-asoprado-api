"""The payment gateway port: what the payments need from any gateway (BE-16, ADR-0034).

The payment service depends on this Protocol and never on an adapter. An adapter lives in
app/adapters/, which the layers contract places above the services: it imports this module, and
no service imports it. Which adapter answers is chosen by Settings.payment_gateway, in
app/api/dependencies.py.
"""

from collections.abc import Mapping
from datetime import datetime
from decimal import Decimal
from typing import NamedTuple, Protocol

from app.models.payment import PaymentStatus


class PaymentRequest(NamedTuple):
    """What the app asks a gateway to charge: one attempt to pay one reservation.

    Attributes:
        reference: The attempt's reference, unique; the gateway sends it back with the result.
        amount: The amount to charge, in Colombian pesos.
        expires_at: When the reservation's payment window ends, in UTC. A gateway that admits a
            deadline for a payment receives it; what it does with a payment tried after that
            deadline is for its adapter to check (ADR-0034, point 1).
        reservation_id: The reservation the attempt pays. A gateway that brings the tourist back
            to the client takes them to that reservation (ADR-0046, point 2).
    """

    reference: str
    amount: Decimal
    expires_at: datetime
    reservation_id: int


class Checkout(NamedTuple):
    """Where the client takes the tourist to pay one attempt.

    Attributes:
        url: The gateway's payment page for the attempt.
    """

    url: str


class PaymentEvent(NamedTuple):
    """A gateway's notice about one attempt, read once its signature is checked.

    Attributes:
        reference: The attempt's reference, as the app gave it.
        transaction_id: The gateway's id of the transaction.
        status: The transaction's result; pending while it has not ended.
        amount: The amount the gateway charged, in Colombian pesos.
        payment_method: The means of payment the gateway reports, such as CARD or NEQUI.
    """

    reference: str
    transaction_id: str
    status: PaymentStatus
    amount: Decimal
    payment_method: str


class PaymentGateway(Protocol):
    """The two directions of a payment gateway: start a payment, and read what it notifies."""

    def start_payment(self, request: PaymentRequest) -> Checkout:
        """Prepares the payment of an attempt; nothing is charged until the tourist pays.

        Args:
            request: The attempt to pay.

        Returns:
            Where the client takes the tourist to pay it.
        """

    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent | None:
        """Checks that an event comes from the gateway, and reads it.

        Args:
            headers: The headers of the request that brought the event.
            body: The body of that request, exactly as it arrived: its signature is checked
                over it, or over values it carries.

        Returns:
            The event, in the app's terms; None if the gateway signed it but it is not about a
            payment: there is nothing to apply, and it is not an error (ADR-0035).

        Raises:
            InvalidPaymentEventError: If the gateway did not sign it, or it cannot be read.
        """
