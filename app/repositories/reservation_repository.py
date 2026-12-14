"""Data access of reservations: it adds and flushes, and never commits (ADR-0030)."""

from datetime import date, datetime

from sqlalchemy import ColumnElement, and_, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.reservation import Reservation, ReservationStatus

_PENDING = ReservationStatus.pending


def _holds_its_date(now: datetime) -> ColumnElement[bool]:
    """Selects the live reservations: confirmed, or pending within their payment window.

    It is the one definition of a live reservation (ADR-0028): a pending one whose expires_at
    has passed holds nothing, whether or not a request has marked it expired yet.

    Args:
        now: The current instant, in UTC.

    Returns:
        The SQL condition.
    """
    return or_(
        Reservation.status == ReservationStatus.confirmed,
        and_(Reservation.status == _PENDING, Reservation.expires_at > now),
    )


class ReservationRepository:
    """Handles data access regarding the Reservation entity; the service commits (ADR-0030)."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add(self, reservation: Reservation) -> Reservation:
        """Adds a reservation and flushes it, so it gets its id and the indexes judge it now.

        Args:
            reservation: The new reservation.

        Returns:
            The same reservation, with its id.

        Raises:
            IntegrityError: An index or a key refused it. The session must be rolled back
                before it is used again; the service does it.
        """
        self.db.add(reservation)
        await self.db.flush()
        return reservation

    async def expire_overdue(self, now: datetime) -> list[int]:
        """Marks expired every pending reservation whose payment window ended, of anyone.

        One UPDATE with RETURNING: on PostgreSQL a concurrent request that already expired a
        row is not counted twice, since the WHERE is checked again on the locked row.

        Args:
            now: The current instant, in UTC.

        Returns:
            The ids of the reservations it marked expired, in ascending order.
        """
        result = await self.db.execute(
            update(Reservation)
            .where(Reservation.status == _PENDING, Reservation.expires_at <= now)
            .values(status=ReservationStatus.expired)
            .returning(Reservation.id)
        )
        return sorted(result.scalars().all())

    async def has_unpaid(self, user_id: int, now: datetime) -> bool:
        """Tells whether a tourist holds a pending reservation still within its payment window.

        Args:
            user_id: The tourist's id.
            now: The current instant, in UTC.

        Returns:
            True if the tourist has one.
        """
        stmt = select(Reservation.id).where(
            Reservation.user_id == user_id,
            Reservation.status == _PENDING,
            Reservation.expires_at > now,
        )
        return (await self.db.execute(stmt.limit(1))).first() is not None

    async def holds_date(self, service_id: int, day: date, now: datetime) -> bool:
        """Tells whether a live reservation holds a package on a date.

        Args:
            service_id: The package's id.
            day: The date.
            now: The current instant, in UTC.

        Returns:
            True if one does.
        """
        stmt = select(Reservation.id).where(
            Reservation.service_id == service_id,
            Reservation.reservation_date == day,
            _holds_its_date(now),
        )
        return (await self.db.execute(stmt.limit(1))).first() is not None

    async def count_expired_unpaid(self, user_id: int, since: datetime, now: datetime) -> int:
        """Counts a tourist's reservations whose payment window ended in (since, now], unpaid.

        Counted by expires_at and not by status, so a pending one that no request has marked
        expired yet counts as well (ADR-0028). Confirmed and cancelled ones do not count.

        Args:
            user_id: The tourist's id.
            since: The start of the window, excluded.
            now: The current instant, in UTC; the end of the window, included.

        Returns:
            How many there are.
        """
        stmt = (
            select(func.count())
            .select_from(Reservation)
            .where(
                Reservation.user_id == user_id,
                Reservation.status.in_([_PENDING, ReservationStatus.expired]),
                Reservation.expires_at > since,
                Reservation.expires_at <= now,
            )
        )
        return (await self.db.execute(stmt)).scalar_one()

    async def live_from(self, service_id: int, first_day: date, now: datetime) -> list[Reservation]:
        """Returns a package's live reservations from a date on, with their tourist loaded.

        Args:
            service_id: The package's id.
            first_day: The first date to return.
            now: The current instant, in UTC.

        Returns:
            The reservations, by date.
        """
        stmt = (
            select(Reservation)
            .options(selectinload(Reservation.user))
            .where(
                Reservation.service_id == service_id,
                Reservation.reservation_date >= first_day,
                _holds_its_date(now),
            )
            .order_by(Reservation.reservation_date, Reservation.id)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def held_days(
        self, service_id: int, first_day: date, last_day: date, now: datetime
    ) -> set[date]:
        """Returns the days, from first_day to last_day, a live reservation holds a package on.

        Only dates: the public calendar reads it, so no tourist is loaded (BE-17).

        Args:
            service_id: The package's id.
            first_day: The first day to look at.
            last_day: The last day to look at.
            now: The current instant, in UTC.

        Returns:
            The held days.
        """
        stmt = select(Reservation.reservation_date).where(
            Reservation.service_id == service_id,
            Reservation.reservation_date.between(first_day, last_day),
            _holds_its_date(now),
        )
        return set((await self.db.execute(stmt)).scalars().all())
