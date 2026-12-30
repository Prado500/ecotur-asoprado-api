"""The Wompi payment gateway: the page where a tourist pays, and the events Wompi sends (BE-27).

It calls nothing (ADR-0035). The page is Wompi's Web Checkout: an address built here, whose data
is signed with the integrity secret. The result arrives later, as an event signed with the events
secret. Which environment answers, Sandbox or Production, is decided by the keys: the addresses
are the same.
"""

import hashlib
import hmac
from collections.abc import Mapping
from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated, Any, Literal
from urllib.parse import urlencode

from pydantic import BaseModel, Field, StrictInt, StringConstraints

from app.core.exceptions import InvalidPaymentEventError
from app.models.payment import PaymentStatus
from app.services.payment_gateway import Checkout, PaymentEvent, PaymentRequest

CHECKOUT_PAGE = "https://checkout.wompi.co/p/"
CURRENCY = "COP"
TRANSACTION_UPDATED = "transaction.updated"
"""The only kind of event about a payment; Wompi sends others and may add more."""

_DECIDES_THE_PAYMENT = sorted(
    ["transaction.id", "transaction.status", "transaction.amount_in_cents"]
)
"""What the signature of a payment's event has to cover: these three, each once, and no other. The
event itself says what it covers, and that list is not signed. With one missing, the list could be
pointed at copies of the signed values and the real ones changed; with one more, the end of the id
could be moved to it, because the values are signed with nothing between them."""

_MAX_SIGNED_FIELDS = 20
"""Bounds the work an event nobody has authenticated yet can ask for; Wompi's page shows three."""

_REFUSED = "El evento de pago no es válido."

# PostgreSQL stores no NUL character: a text that carries one is refused here, not by the database.
_Text = Annotated[str, StringConstraints(min_length=1, pattern=r"^[^\x00]+$")]


class _Signature(BaseModel):
    """How an event is signed: the fields of its data, in order, and the result."""

    properties: list[str] = Field(min_length=1, max_length=_MAX_SIGNED_FIELDS)
    checksum: str


class _Event(BaseModel):
    """What every event carries, whatever its kind; nothing here is trusted until it is checked."""

    event: str
    data: dict[str, Any]
    signature: _Signature
    timestamp: StrictInt


class _Transaction(BaseModel):
    """The fields the app needs of the transaction an event is about."""

    id: Annotated[_Text, Field(max_length=64)]
    reference: _Text
    status: Literal["PENDING", "APPROVED", "DECLINED", "VOIDED", "ERROR"]
    amount_in_cents: StrictInt = Field(gt=0)
    currency: Literal["COP"]
    payment_method_type: Annotated[_Text, Field(max_length=50)]


def signature_of(*parts: str) -> str:
    """Signs as Wompi does in both directions: SHA-256 of the parts, one after another.

    Args:
        parts: The texts to sign, in Wompi's order; the secret goes last.

    Returns:
        The signature, in lower-case hexadecimal.
    """
    return hashlib.sha256("".join(parts).encode()).hexdigest()


def _deadline(moment: datetime) -> str:
    """Writes an instant as Wompi's expiration-time: UTC, with milliseconds and a Z.

    PostgreSQL gives the instant back with its zone and SQLite without one; both are UTC, and
    both have to give the same text, because the text is signed.

    Args:
        moment: The instant; without a zone, it is read as UTC.

    Returns:
        The instant, such as 2023-06-09T20:28:50.000Z.
    """
    aware = moment if moment.tzinfo else moment.replace(tzinfo=UTC)
    return aware.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _signed_value(data: dict[str, Any], path: str) -> str:
    """Reads a field that the signature names, as the text Wompi signed.

    Args:
        data: The event's data.
        path: The field, from data, such as transaction.id.

    Returns:
        Its value, as text.

    Raises:
        ValueError: If there is no such field, or it is neither a text nor a whole number: how
            Wompi would write any other value is not documented.
    """
    value: Any = data
    for key in path.split("."):
        if not isinstance(value, dict) or key not in value:
            raise ValueError("the signature names a field the event does not have")
        value = value[key]
    if isinstance(value, bool) or not isinstance(value, str | int):
        raise ValueError("the signature names a field that is neither a text nor a whole number")
    return str(value)


class WompiPaymentGateway:
    """Wompi, by its Web Checkout and its events, without calling its API.

    Attributes:
        public_key: Identifies the business; it travels in the address of the page.
        integrity_secret: Signs what the page charges, so nobody changes it on the way.
        events_secret: Wompi signs its events with it; it is another secret.
        return_url: The client's page the tourist comes back to, without the reservation; None if
            the page offers no way back (ADR-0046). It comes from the settings, never from what
            the tourist sends.
    """

    def __init__(
        self,
        *,
        public_key: str,
        integrity_secret: str,
        events_secret: str,
        return_url: str | None = None,
    ) -> None:
        self.public_key = public_key
        self.integrity_secret = integrity_secret
        self.events_secret = events_secret
        self.return_url = return_url

    def start_payment(self, request: PaymentRequest) -> Checkout:
        """Builds the address of the page where an attempt is paid.

        The same attempt gives the same address, since an open attempt is given back by asking
        for its page again (ADR-0034, point 6).

        With a return_url, the page also carries the way back: that address and the id of the
        reservation being paid, which is how the client knows which one it was. Wompi's signature
        does not cover it. Coming back is not having paid: only the signed event says that
        (ADR-0046).

        Args:
            request: The attempt to pay.

        Returns:
            Wompi's page, with the attempt's data, their signature and, if there is one, the way
            back.
        """
        cents = str(int(request.amount * 100))
        deadline = _deadline(request.expires_at)
        data = {
            "public-key": self.public_key,
            "currency": CURRENCY,
            "amount-in-cents": cents,
            "reference": request.reference,
            "expiration-time": deadline,
            "signature:integrity": signature_of(
                request.reference, cents, CURRENCY, deadline, self.integrity_secret
            ),
        }
        if self.return_url is not None:
            data["redirect-url"] = f"{self.return_url}/{request.reservation_id}"
        return Checkout(url=f"{CHECKOUT_PAGE}?{urlencode(data)}")

    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent | None:
        """Checks the signature of an event, and reads it.

        Wompi signs the values that the event itself names, its timestamp and the events secret,
        so the body is parsed before it is authenticated: nothing in it is trusted, and nothing
        of it is returned, until the signature matches. The signature is the one of the body,
        in any case; Wompi repeats it in the X-Event-Checksum header, which is not read. Of a
        payment, it has to cover exactly the id, the status and the amount, in any order (ADR-0035,
        point 5). It does not cover the reference, one of the limits declared there (point 7).

        Args:
            headers: The headers of the request that brought the event; not used.
            body: The body of that request, exactly as it arrived.

        Returns:
            The event, in the app's terms; None if Wompi signed it but it is not about a payment.

        Raises:
            InvalidPaymentEventError: If the signature is missing or does not match, or the event
                is about a payment and signs other fields or lacks something the app needs.
        """
        # Whatever an unauthenticated body brings has to end in a 400, never in a 500: every
        # refusal below is a ValueError, and so is pydantic's ValidationError.
        try:
            event = _Event.model_validate_json(body)
            signed = [_signed_value(event.data, path) for path in event.signature.properties]
            expected = signature_of(*signed, str(event.timestamp), self.events_secret)
            received = event.signature.checksum.lower()
            if not hmac.compare_digest(received.encode(), expected.encode()):
                raise ValueError("the signature does not match")
            if event.event != TRANSACTION_UPDATED:
                return None
            if sorted(event.signature.properties) != _DECIDES_THE_PAYMENT:
                raise ValueError("the signature does not cover exactly what decides the payment")
            transaction = _Transaction.model_validate(event.data.get("transaction"))
        except ValueError as error:
            raise InvalidPaymentEventError(detail=_REFUSED) from error
        return PaymentEvent(
            reference=transaction.reference,
            transaction_id=transaction.id,
            status=PaymentStatus(transaction.status.lower()),
            amount=Decimal(transaction.amount_in_cents).scaleb(-2),
            payment_method=transaction.payment_method_type,
        )
