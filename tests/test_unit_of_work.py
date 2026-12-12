"""Tests of the unit of work of ADR-0030 and of the audit rows it stores with the rest (BE-70).

The suite's sessions share one connection (ADR-0011, StaticPool), so a second session would see
what the first has not committed. What a rollback leaves is what shows that nothing was
committed before it.
"""

from typing import Any

import pytest
from pydantic import ValidationError
from sqlalchemy import func, select

from app.models.audit import AuditAction, AuditLog
from app.repositories.audit_repository import AuditRepository
from app.repositories.unit_of_work import UnitOfWork
from app.schemas.user import UserCreate
from app.services.audit_service import SYSTEM_ACTOR, AuditService

STAGED: dict[str, Any] = {
    "entity_name": "Reservation",
    "entity_id": "7",
    "action": AuditAction.UPDATE,
    "performed_by": SYSTEM_ACTOR,
    "changes": {"status": {"old": "pending", "new": "expired"}},
}


async def _stored_rows(db_session) -> list[tuple]:
    """Returns every audit row as (entity, id, action, author, changes), by id."""
    result = await db_session.execute(
        select(
            AuditLog.entity_name,
            AuditLog.entity_id,
            AuditLog.action,
            AuditLog.performed_by,
            AuditLog.changes,
        ).order_by(AuditLog.id)
    )
    return [tuple(row) for row in result]


async def test_a_staged_audit_row_is_stored_by_the_commit(db_session):
    """Happy path: the row the service staged is stored, as staged, when its unit commits."""
    AuditService(AuditRepository(db_session)).stage_transaction(**STAGED)

    await UnitOfWork(db_session).commit()
    await db_session.rollback()

    assert await _stored_rows(db_session) == [tuple(STAGED.values())]


async def test_a_staged_audit_row_is_gone_after_a_rollback(db_session):
    """Unhappy path: staging does not commit; after a rollback, not even a commit stores it."""
    AuditService(AuditRepository(db_session)).stage_transaction(**STAGED)
    unit_of_work = UnitOfWork(db_session)

    await unit_of_work.rollback()
    await unit_of_work.commit()

    count = await db_session.execute(select(func.count()).select_from(AuditLog))
    assert count.scalar_one() == 0


async def test_log_transaction_still_commits_on_its_own(db_session):
    """Edge case: the code before ADR-0030 keeps its own commit (backlog A3, decision B1)."""
    await AuditService(AuditRepository(db_session)).log_transaction(**STAGED)

    await UnitOfWork(db_session).rollback()

    assert await _stored_rows(db_session) == [tuple(STAGED.values())]


def test_no_account_can_take_the_system_actor_as_its_cedula():
    """Edge case: "system" is no cedula, so a row by the system never names a person."""
    with pytest.raises(ValidationError) as exc_info:
        UserCreate(
            cedula=SYSTEM_ACTOR,
            email="turista@example.com",
            first_name="Juan",
            last_name="Perez",
            password="passwordSegura123",
            data_consent=True,
        )

    assert SYSTEM_ACTOR == "system"
    assert [error["loc"] for error in exc_info.value.errors()] == [("cedula",)]
