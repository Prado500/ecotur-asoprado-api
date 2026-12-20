"""Data access of payment attempts: it adds and flushes, and never commits (ADR-0030)."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payment import PaymentAttempt, PaymentStatus


class PaymentRepository:
    """Handles data access regarding the PaymentAttempt entity; the service commits (ADR-0030)."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add(self, attempt: PaymentAttempt) -> PaymentAttempt:
        """Adds an attempt and flushes it, so it gets its id and the indexes judge it now.

        Args:
            attempt: The new attempt.

        Returns:
            The same attempt, with its id.

        Raises:
            IntegrityError: An index, a CHECK or a key refused it. The session must be rolled
                back before it is used again.
        """
        self.db.add(attempt)
        await self.db.flush()
        return attempt

    async def pending_attempt(self, reservation_id: int) -> PaymentAttempt | None:
        """Reads the attempt of a reservation that still waits for its result, if there is one.

        A reservation has one at most (uq_payment_attempt_one_pending). The caller holds the
        reservation's row locked, so no other start of its payment adds one meanwhile. This row
        is not locked: a notice locks the attempt before the reservation, and locking it after
        the reservation here could make the two wait for each other (ADR-0034).

        Args:
            reservation_id: The reservation's id.

        Returns:
            The pending attempt; None if the reservation has none, or all have their result.
        """
        stmt = select(PaymentAttempt).where(
            PaymentAttempt.reservation_id == reservation_id,
            PaymentAttempt.status == PaymentStatus.pending,
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def lock_by_reference(self, reference: str) -> PaymentAttempt | None:
        """Reads the attempt a reference names and locks its row until the transaction ends.

        On PostgreSQL, a second notice of the same attempt waits here until the first one's
        transaction ends, and then reads the attempt as the first one left it: a notice that
        arrives twice, even at once, is applied once (ADR-0034). SQLite ignores FOR UPDATE.
        populate_existing replaces any copy of the row the session already holds.

        Args:
            reference: The reference the app gave the gateway.

        Returns:
            The attempt; None if no attempt has that reference.
        """
        stmt = (
            select(PaymentAttempt)
            .where(PaymentAttempt.reference == reference)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return (await self.db.execute(stmt)).scalars().first()
