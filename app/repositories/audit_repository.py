from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.audit import AuditAction, AuditLog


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
        limit: int = 20,
        offset: int = 0,
        entity_name: str | None = None,
        entity_id: str | None = None,
        performed_by: str | None = None,
        action: AuditAction | None = None,
        since: datetime | None = None,
        before: datetime | None = None,
    ) -> list[AuditLog]:
        """Returns one page of the audit logs, the newest first, with every filter in the query.

        The order ends in id: the rows of one transaction share their timestamp, and without a
        tiebreak a page could repeat or skip one (ADR-0041).

        Args:
            limit: The most rows to return.
            offset: How many to skip.
            entity_name: The type of the element changed; None or empty filters nothing.
            entity_id: Its exact identifier; None or empty filters nothing.
            performed_by: The exact author; None or empty filters nothing.
            action: What was done to the element.
            since: The first instant, included.
            before: The instant the range ends, excluded.

        Returns:
            The matching rows, by timestamp and then id, both descending.
        """
        stmt = select(AuditLog)

        # Dynamic SQL Query Building based on provided filters
        if entity_name:
            stmt = stmt.where(AuditLog.entity_name == entity_name)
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
