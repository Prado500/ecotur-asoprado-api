from collections.abc import Collection, Mapping
from datetime import datetime

from sqlalchemy import ColumnElement, and_, false, or_, true
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.audit import AuditAction, AuditedEntity, AuditLog
from app.models.user import User, UserRole


def _seen_through(account_roles: Collection[UserRole] | None) -> ColumnElement[bool]:
    """Returns the condition of the rows a viewer may see, shared by every read of the trail.

    It looks at users only for the rows of an account: the id of a package may equal a cedula.

    Args:
        account_roles: The current roles of the accounts whose changes to bring, in the
            recycle bin or not; the rows about anything else always come. None limits nothing.

    Returns:
        The condition to add to the query.
    """
    if account_roles is None:
        return true()
    return or_(
        AuditLog.entity_name != AuditedEntity.USER.value,
        AuditLog.entity_id.in_(select(User.cedula).where(User.role.in_(account_roles))),
    )


class AuditRepository:
    """Handles data access (SQL transactions) regarding the AuditLog entity."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_audit_log(self, audit_log: AuditLog) -> AuditLog:
        """Persists a new audit trail record into the database."""
        self.db.add(audit_log)
        await self.db.commit()
        await self.db.refresh(audit_log)
        return audit_log

    def add_audit_log(self, audit_log: AuditLog) -> None:
        """Adds an audit record to the session's open transaction, without committing it.

        The service that writes stores it together with its other writes, through its
        UnitOfWork (ADR-0030): if any of them fails, none is stored.

        Args:
            audit_log: The record to store.
        """
        self.db.add(audit_log)

    async def get_all_audit_logs(
        self,
        account_roles: Collection[UserRole] | None,
        limit: int = 20,
        offset: int = 0,
        entity_name: AuditedEntity | None = None,
        entity_id: str | None = None,
        performed_by: str | None = None,
        action: AuditAction | None = None,
        since: datetime | None = None,
        before: datetime | None = None,
    ) -> list[AuditLog]:
        """Returns one page of the audit logs, the newest first, with every filter in the query.

        The order ends in id: the rows of one transaction share their timestamp, and without a
        tiebreak a page could repeat or skip one (ADR-0041).

        Whose account changes a viewer may see is a rule of the access policy; here it is only
        a filter, applied before the page is cut, and it has no default, so no caller forgets
        it.

        Args:
            account_roles: The current roles of the accounts whose changes to bring, in the
                recycle bin or not; the rows about anything else always come. None brings every
                row, also the one of a cedula with no account.
            limit: The most rows to return.
            offset: How many to skip.
            entity_name: The type of the element changed; None filters nothing.
            entity_id: Its exact identifier; None or empty filters nothing.
            performed_by: The exact author; None or empty filters nothing.
            action: What was done to the element.
            since: The first instant, included.
            before: The instant the range ends, excluded.

        Returns:
            The matching rows, by timestamp and then id, both descending.
        """
        stmt = select(AuditLog).where(_seen_through(account_roles))

        # Dynamic SQL Query Building based on provided filters
        if entity_name is not None:
            stmt = stmt.where(AuditLog.entity_name == entity_name.value)
        if entity_id:
            stmt = stmt.where(AuditLog.entity_id == entity_id)
        if performed_by:
            stmt = stmt.where(AuditLog.performed_by == performed_by)
        if action is not None:
            stmt = stmt.where(AuditLog.action == action)
        if since is not None:
            stmt = stmt.where(AuditLog.timestamp >= since)
        if before is not None:
            stmt = stmt.where(AuditLog.timestamp < before)

        # Apply ordering and Pagination
        stmt = (
            stmt.order_by(AuditLog.timestamp.desc(), AuditLog.id.desc()).limit(limit).offset(offset)
        )

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def list_of_elements(
        self,
        elements: Mapping[AuditedEntity, Collection[str]],
        account_roles: Collection[UserRole] | None,
    ) -> list[AuditLog]:
        """Returns every audit row of a set of elements, the oldest first and without a page.

        A row matches by its type and its id together: the id of a reservation can equal that
        of a package or of a payment.

        Args:
            elements: The ids to look for, as text, under the type of each. A type without
                ids brings nothing of that type.
            account_roles: As in get_all_audit_logs, and also without a default.

        Returns:
            The matching rows, by timestamp and then id, both ascending.
        """
        asked_for = or_(
            false(),  # with no elements, no row matches
            *(
                and_(AuditLog.entity_name == entity.value, AuditLog.entity_id.in_(ids))
                for entity, ids in elements.items()
            ),
        )
        stmt = (
            select(AuditLog)
            .where(asked_for, _seen_through(account_roles))
            .order_by(AuditLog.timestamp, AuditLog.id)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
