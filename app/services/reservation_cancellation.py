"""The rule of a cancellation: until when, how much is refunded, and how it is written (BE-72).

One function gives the amount, so what the tourist reads and what the cancellation applies are
the same (ADR-0047). The write has the shape of reservation_expiry.py: it stages the change and
its audit row, and the caller, which locked the reservation, ends the transaction.
"""

from datetime import datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from app.models.audit import AuditAction
from app.models.reservation import Reservation, ReservationStatus
from app.services.audit_service import AuditService, changed_fields
from app.services.availability_rules import COLOMBIA_TZ

_REFUND_SHARE = Decimal("0.80")
"""The part of what was paid that a cancellation in time gives back (rule 2 of the terms)."""

_REFUND_NOTICE = timedelta(hours=36)
"""How long before its day starts a cancellation stops being refunded."""

_CENTS = Decimal("0.01")


def refund_if_cancelled(reservation: Reservation, live: bool, now: datetime) -> Decimal | None:
    """Returns what cancelling the reservation at this instant gives back.

    A reservation can be cancelled while it is live and its day has not started in Colombia.
    What was paid is total_amount: only an approved payment of that amount confirms a
    reservation. The terms count the notice back from 23:59 of the day before and include that
    whole minute: the same as more than the notice before the midnight its day starts at.

    Args:
        reservation: The reservation, as it is stored.
        live: Whether it holds its date by its real status, never by the column alone: a
            pending one whose payment window ended is not live (ADR-0028, point 7).
        now: The current instant, timezone-aware.

    Returns:
        The amount, with two decimals; zero if it is unpaid or the notice is too short; None
        if the reservation cannot be cancelled.
    """
    day_starts = datetime.combine(reservation.reservation_date, time.min, COLOMBIA_TZ)
    if not live or now >= day_starts:
        return None
    if reservation.status != ReservationStatus.confirmed or day_starts - now <= _REFUND_NOTICE:
        return Decimal("0.00")
    return (reservation.total_amount * _REFUND_SHARE).quantize(_CENTS, rounding=ROUND_HALF_UP)


def stage_cancellation(
    audit_service: AuditService, reservation: Reservation, refund: Decimal, performed_by: str
) -> None:
    """Marks the reservation cancelled with the refund it is owed, and stages its audit row.

    It neither locks nor commits: the caller does both, so the cancellation is stored with its
    audit row or not at all (ADR-0030). A refund of zero is stored as none, since the column
    says what is owed.

    Args:
        audit_service: Stages the audit row, over the caller's session.
        reservation: The reservation, already locked and known to be cancellable.
        refund: What refund_if_cancelled gave for it.
        performed_by: The cedula of the person who cancels.
    """
    new_values = {
        "status": ReservationStatus.cancelled,
        "refund_amount": refund if refund > 0 else None,
    }
    changes = changed_fields(reservation, new_values)
    for field, value in new_values.items():
        setattr(reservation, field, value)
    audit_service.stage_transaction(
        entity_name="Reservation",
        entity_id=str(reservation.id),
        action=AuditAction.UPDATE,
        performed_by=performed_by,
        changes=changes,
    )
