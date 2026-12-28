"""Data access of payment attempts: it adds and flushes, and never commits (ADR-0030)."""

from sqlalchemy import exists, select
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

    async def list_of_reservation(self, reservation_id: int) -> list[PaymentAttempt]:
        """Reads every payment row of a reservation, whatever its result, unlocked (BE-95).

        Args:
            reservation_id: The reservation's id.

        Returns:
            The rows, by id; empty if nobody tried to pay it.
        """
        stmt = (
            select(PaymentAttempt)
            .where(PaymentAttempt.reservation_id == reservation_id)
            .order_by(PaymentAttempt.id)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def lock_by_reference(self, reference: str) -> PaymentAttempt | None:
        """Reads the first row of a reference and locks it until the transaction ends.

        A reference may have several rows, one per transaction of the gateway (ADR-0036); the
        first one, the lowest id, is the attempt the app started, and the only one that can be
        pending. Every notice of the reference locks that same row, so on PostgreSQL a second
        notice waits here until the first one's transaction ends; holds_transaction, read after
        this lock, then finds what the first one stored. SQLite ignores FOR UPDATE.
        populate_existing replaces any copy of the row the session already holds.

        Args:
            reference: The reference the app gave the gateway.

        Returns:
            The reference's first row; None if no attempt has that reference.
        """
        stmt = (
            select(PaymentAttempt)
            .where(PaymentAttempt.reference == reference)
            .order_by(PaymentAttempt.id)
            .limit(1)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def holds_transaction(self, transaction_id: str) -> bool:
        """Tells whether a transaction of the gateway is already stored, under any reference.

        A notice that arrives twice counts once by this read (ADR-0036). The caller makes it
        after lock_by_reference: on PostgreSQL each statement sees what was committed before it
        began, so a notice that waited for the lock sees the row the first one stored. The row
        is not locked; the unique index on the transaction stays as the net.

        Args:
            transaction_id: The id the gateway gave the transaction.

        Returns:
            True if a row already holds that transaction.
        """
        stmt = select(exists().where(PaymentAttempt.gateway_transaction_id == transaction_id))
        return bool((await self.db.execute(stmt)).scalar())
