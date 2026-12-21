"""Payment routes: the gateway notifies the result of an attempt (BE-16, ADR-0034)."""

from fastapi import APIRouter, Depends, Request

from app.api.dependencies import get_payment_service
from app.schemas.message import MessageResponse
from app.services.payment_service import PaymentService

router = APIRouter()

EVENT_RECEIVED = "Evento recibido."
"""What the webhook answers every event the gateway signed: the gateway does not read it."""


@router.post("/eventos", response_model=MessageResponse)
async def receive_payment_event(
    request: Request,
    payment_service: PaymentService = Depends(get_payment_service),
) -> MessageResponse:
    """Public endpoint: the payment gateway notifies the result of an attempt (webhook).

    No token: the gateway signs each event, and its adapter checks the signature on the body
    exactly as it arrived, so the route reads the raw body and not a schema. Every event the
    gateway signed answers 200, also one it sends again, one of an attempt nobody started, one
    that has not ended and one that is not about a payment, because the gateway sends again
    whatever does not get a 200 (ADR-0034, ADR-0035). One it did not sign, or that cannot be
    read, answers 400 and changes nothing.

    Args:
        request (Request): The gateway's request; its headers and its body.
        payment_service (PaymentService): Injected business-logic service.

    Returns:
        MessageResponse: success and a fixed message.
    """
    await payment_service.handle_event(request.headers, await request.body())
    return MessageResponse(success=True, message=EVENT_RECEIVED)
