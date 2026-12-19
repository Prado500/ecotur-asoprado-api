"""Bodies of the payment routes (BE-16, ADR-0034)."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.payment import PaymentStatus


class PaymentStartResponse(BaseModel):
    """An attempt to pay a reservation that has just started, and where the tourist pays it.

    An output DTO on BaseModel, with no input rule (backlog A9). The client takes the tourist to
    checkout_url; the result arrives later, from the gateway to the webhook, never from the
    client (ADR-0034).

    Attributes:
        reference: The attempt's reference, unique; the gateway's notice names it.
        status: pending: the attempt waits for the gateway's result.
        amount: What the tourist pays: the reservation's frozen price.
        expires_at: When the reservation's payment window ends, in UTC: the deadline to pay.
        checkout_url: The gateway's page where the tourist pays.
    """

    reference: str
    status: PaymentStatus
    amount: Decimal
    expires_at: datetime
    checkout_url: str
