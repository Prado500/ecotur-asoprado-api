"""Expiry of unpaid reservations: one sweep, shared by a booking and the scheduled task (BE-82).

Every reader already takes a pending reservation whose payment window ended as expired, by the
clock (ADR-0028, point 7). The sweep writes it down: it marks the row expired and audits it.
A booking runs it inside its own transaction (ReservationService.create_reservation, ADR-0030);
the scheduled command runs it in one of its own (app/cli/expire_reservations.py, ADR-0032).
"""

from datetime import datetime

from app.models.audit import AuditAction
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.unit_of_work import UnitOfWork
from app.services import availability_rules
from app.services.audit_service import SYSTEM_ACTOR, AuditService


async def stage_expiries(
    reservation_repo: ReservationRepository, audit_service: AuditService, now: datetime
) -> int:
    """Marks expired every reservation whose payment window ended, and stages its audit row.

    It never commits: the caller ends the transaction, so a booking stores the expiries with
    its reservation or not at all (ADR-0030). Each row is an UPDATE by SYSTEM_ACTOR, since no
    person caused it (ADR-0028, point 9).

    Args:
        reservation_repo: Data access for reservations, over the caller's session.
        audit_service: Stages the audit rows, over the same session.
        now: The current instant, in UTC.

    Returns:
        How many reservations it marked expired.
    """
    expired_ids = await reservation_repo.expire_overdue(now)
    for expired_id in expired_ids:
        audit_service.stage_transaction(
            entity_name="Reservation",
            entity_id=str(expired_id),
            action=AuditAction.UPDATE,
            performed_by=SYSTEM_ACTOR,
            changes={"status": {"old": "pending", "new": "expired"}},
        )
    return len(expired_ids)


async def expire_overdue_reservations(
    reservation_repo: ReservationRepository,
    audit_service: AuditService,
    unit_of_work: UnitOfWork,
) -> int:
    """Runs the sweep in a transaction of its own: what the scheduled task does (ADR-0032).

    The expiries and their audit rows are stored together or not at all. Running it again, or
    next to a booking, is safe: a reservation already marked expired is not marked again.

    Args:
        reservation_repo: Data access for reservations.
        audit_service: Stages the audit rows, over the same session.
        unit_of_work: Ends the transaction of that session.

    Returns:
        How many reservations it expired; 0 when none was overdue.
    """
    expired = await stage_expiries(reservation_repo, audit_service, availability_rules.utc_now())
    await unit_of_work.commit()
    return expired
