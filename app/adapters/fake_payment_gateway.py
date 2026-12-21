"""The fake payment gateway: local and without network, for the suite and for development.

It stands in for Wompi where PAYMENT_GATEWAY is fake (ADR-0034). It charges nothing: whoever
simulates a payment decides its result, and ``notice`` builds the event the gateway would send
about it, signed as ``interpret_event`` checks. The event has the shape of Wompi's
transaction.updated; its signature is simpler than Wompi's: an HMAC-SHA256 of the whole body with
the events secret, in the X-Event-Checksum header.
"""

import hashlib
import hmac
import json
from collections.abc import Mapping
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, StrictInt, ValidationError

from app.core.exceptions import InvalidPaymentEventError
from app.models.payment import PaymentStatus
from app.services.payment_gateway import Checkout, PaymentEvent, PaymentRequest

CHECKSUM_HEADER = "X-Event-Checksum"
"""The header that carries the event's signature, as in Wompi."""

CHECKOUT_URL = "https://pasarela-falsa.invalid/pagar/{reference}"
"""The fake payment page: the .invalid domain never resolves, so nobody pays there by mistake."""

_REFUSED = "El evento de pago no es válido."


class _Transaction(BaseModel):
    """The transaction an event is about, as the gateway writes it."""

    id: str = Field(min_length=1, max_length=64)
    reference: str = Field(min_length=1, max_length=64)
    status: Literal["PENDING", "APPROVED", "DECLINED", "VOIDED", "ERROR"]
    amount_in_cents: StrictInt = Field(gt=0)
    payment_method_type: str = Field(min_length=1, max_length=50)


class _Data(BaseModel):
    """The data of a transaction.updated event."""

    transaction: _Transaction


class _Event(BaseModel):
    """The body of the only event the fake gateway sends."""

    event: Literal["transaction.updated"]
    data: _Data


def _header(headers: Mapping[str, str], name: str) -> str:
    """Returns a header's value whatever the case of its name, or an empty text.

    Args:
        headers: The request's headers.
        name: The header's name.

    Returns:
        Its value; empty when the request does not carry it.
    """
    return next((value for key, value in headers.items() if key.lower() == name.lower()), "")


class FakePaymentGateway:
    """A payment gateway that runs in the process: it neither charges nor calls anything.

    Attributes:
        events_secret: The secret that signs its events (Settings.payment_events_secret).
    """

    def __init__(self, events_secret: str) -> None:
        self.events_secret = events_secret

    def start_payment(self, request: PaymentRequest) -> Checkout:
        """Gives the fake payment page of an attempt; the deadline is not used.

        Args:
            request: The attempt to pay.

        Returns:
            A page under the .invalid domain, named by the attempt's reference.
        """
        return Checkout(url=CHECKOUT_URL.format(reference=request.reference))

    def checksum(self, body: bytes) -> str:
        """Signs a body as this gateway does: HMAC-SHA256 with the events secret, in hex.

        Args:
            body: The body to sign, as it travels.

        Returns:
            The signature, in lower-case hexadecimal.
        """
        return hmac.new(self.events_secret.encode(), body, hashlib.sha256).hexdigest()

    def notice(self, event: PaymentEvent) -> tuple[dict[str, str], bytes]:
        """Builds the signed event this gateway would send about an attempt.

        It is how the fake gateway notifies without a network: the suite, or whoever simulates a
        payment, sends these headers and this body to the webhook.

        Args:
            event: The result to notify.

        Returns:
            The headers, with the signature, and the body.
        """
        transaction = {
            "id": event.transaction_id,
            "reference": event.reference,
            "status": event.status.value.upper(),
            "amount_in_cents": int(event.amount * 100),
            "payment_method_type": event.payment_method,
        }
        body = json.dumps({"event": "transaction.updated", "data": {"transaction": transaction}})
        encoded = body.encode()
        return {CHECKSUM_HEADER: self.checksum(encoded)}, encoded

    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent:
        """Checks the signature of an event, and reads it.

        The signature is checked first, over the body as it arrived, and compared in constant
        time; nothing of an unsigned body is read.

        Args:
            headers: The headers of the request that brought the event.
            body: The body of that request, exactly as it arrived.

        Returns:
            The event, in the app's terms.

        Raises:
            InvalidPaymentEventError: If the signature is missing or does not match, or the body
                is not a transaction.updated event with every field the app needs.
        """
        received = _header(headers, CHECKSUM_HEADER)
        if not hmac.compare_digest(received.encode(), self.checksum(body).encode()):
            raise InvalidPaymentEventError(detail=_REFUSED)
        try:
            transaction = _Event.model_validate_json(body).data.transaction
        except ValidationError as error:
            raise InvalidPaymentEventError(detail=_REFUSED) from error
        return PaymentEvent(
            reference=transaction.reference,
            transaction_id=transaction.id,
            status=PaymentStatus(transaction.status.lower()),
            amount=Decimal(transaction.amount_in_cents).scaleb(-2),
            payment_method=transaction.payment_method_type,
        )
