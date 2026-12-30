"""Data access of reservations: it adds and flushes, and never commits (ADR-0030)."""

from datetime import date, datetime
from decimal import Decimal
from typing import NamedTuple

from sqlalchemy import (
    ColumnElement,
    Select,
    UnaryExpression,
    and_,
    func,
    not_,
    or_,
    select,
    true,
    update,
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.reservation import (
    Reservation,
    ReservationGroup,
    ReservationSort,
    ReservationStatus,
    ReservationStatusFilter,
)
from app.models.service import ServiceDailyViews, TouristService
from app.models.user import User, normalize_search_text

_PENDING = ReservationStatus.pending


class ListedReservation(NamedTuple):
    """A reservation as a listing shows it: the stored row and its real status (BE-17).

    The column says pending of a reservation whose payment window ended until a booking or the
    scheduled task marks it expired; the real status says expired already (ADR-0028, point 7).

    Attributes:
        reservation: The stored reservation.
        status: Its real status.
    """

    reservation: Reservation
    status: ReservationStatus


class ReservationCounts(NamedTuple):
    """How many reservations have each real status (BE-18).

    A pending reservation whose payment window ended counts as expired (ADR-0028, point 7).

    Attributes:
        pending: Pending, within their payment window.
        confirmed: Paid.
        cancelled: Cancelled.
        expired: Their payment window ended unpaid, marked expired or not.
    """

    pending: int
    confirmed: int
    cancelled: int
    expired: int


class PackageReservations(NamedTuple):
    """A package, as it is today, with the reservations made of it and its views (BE-75, BE-96).

    The views stay out of counts: a view is not a reservation, and the four counts add up to the
    initiated ones (ADR-0044).

    Attributes:
        id: The id of the package.
        name: Its current name.
        base_price: Its current price; a reservation keeps the one it was made at.
        party_size: How many people it is for.
        is_available: Whether it is active.
        deleted_at: Since when it is in the recycle bin; None when it is not.
        counts: Its reservations, by real status.
        confirmed_amount: The sum of the frozen prices of the confirmed ones.
        views: How many times it was opened.
    """

    id: int
    name: str
    base_price: Decimal
    party_size: int
    is_available: bool
    deleted_at: datetime | None
    counts: ReservationCounts
    confirmed_amount: Decimal
    views: int


class LockedReservation(NamedTuple):
    """A reservation read under a row lock, and whether it holds its date now (BE-16).

    Attributes:
        reservation: The stored reservation, with its package and the package's windows loaded.
        live: Whether it is live now: confirmed, or pending within its payment window, decided
            in SQL by _holds_its_date and never by the column alone (ADR-0028, point 7).
    """

    reservation: Reservation
    live: bool


def _holds_its_date(now: datetime) -> ColumnElement[bool]:
    """Selects the live reservations: confirmed, or pending within their payment window.

    It is the one definition of a live reservation (ADR-0028): a pending one whose expires_at
    has passed holds nothing, whether or not anything has marked it expired yet.

    Args:
        now: The current instant, in UTC.

    Returns:
        The SQL condition.
    """
    return or_(
        Reservation.status == ReservationStatus.confirmed,
        and_(Reservation.status == _PENDING, Reservation.expires_at > now),
    )


def _window_ended(now: datetime) -> ColumnElement[bool]:
    """Selects the pending reservations whose payment window ended: expired in fact.

    Written with _holds_its_date, so the two never disagree about a row (ADR-0028, point 7).

    Args:
        now: The current instant, in UTC.

    Returns:
        The SQL condition.
    """
    return and_(Reservation.status == _PENDING, not_(_holds_its_date(now)))


def _expired_in_fact(now: datetime) -> ColumnElement[bool]:
    """Selects the reservations that expired unpaid: marked expired, or pending past their window.

    Args:
        now: The current instant, in UTC.

    Returns:
        The SQL condition.
    """
    return or_(Reservation.status == ReservationStatus.expired, _window_ended(now))


def _in_group(group: ReservationGroup, today: date, now: datetime) -> ColumnElement[bool]:
    """Selects the reservations of one of the five groups a tourist reads (BE-17, BE-95).

    Each reservation is in one and only one of four: cancelled, whatever its day; expired, by the
    clock and not by the column; upcoming and past, the live ones, by their day against today.
    The fifth, all, leaves none out.

    Args:
        group: The group asked for.
        today: Today's date in Colombia.
        now: The current instant, in UTC.

    Returns:
        The SQL condition.
    """
    if group is ReservationGroup.all:
        return true()
    if group is ReservationGroup.cancelled:
        return Reservation.status == ReservationStatus.cancelled
    if group is ReservationGroup.expired:
        return _expired_in_fact(now)
    if group is ReservationGroup.upcoming:
        return and_(_holds_its_date(now), Reservation.reservation_date >= today)
    return and_(_holds_its_date(now), Reservation.reservation_date < today)


def _in_status(status: ReservationStatusFilter, now: datetime) -> ColumnElement[bool]:
    """Selects the reservations of a real status, the live ones, or those with a refund owed.

    Args:
        status: The status asked for, live or refund_pending.
        now: The current instant, in UTC.

    Returns:
        The SQL condition.
    """
    if status is ReservationStatusFilter.live:
        return _holds_its_date(now)
    if status is ReservationStatusFilter.pending:
        return and_(Reservation.status == _PENDING, _holds_its_date(now))
    if status is ReservationStatusFilter.expired:
        return _expired_in_fact(now)
    if status is ReservationStatusFilter.refund_pending:
        return and_(
            Reservation.status == ReservationStatus.cancelled,
            Reservation.refund_amount.is_not(None),
            Reservation.refunded_at.is_(None),
        )
    return Reservation.status == ReservationStatus(status.value)


def _served_within(first_day: date | None, last_day: date | None) -> list[ColumnElement[bool]]:
    """Selects the reservations of a range of days of the service; a missing end is no end.

    Both listings use it, the tourist's and the admin's, so a day means the same in both (BE-95).

    Args:
        first_day: The first day of the service, included.
        last_day: The last day of the service, included.

    Returns:
        The SQL conditions, none when neither end is given.
    """
    conditions: list[ColumnElement[bool]] = []
    if first_day is not None:
        conditions.append(Reservation.reservation_date >= first_day)
    if last_day is not None:
        conditions.append(Reservation.reservation_date <= last_day)
    return conditions


def _created_within(since: datetime | None, before: datetime | None) -> list[ColumnElement[bool]]:
    """Selects the reservations created in [since, before); a missing bound is no bound.

    Args:
        since: The first instant, included, in UTC.
        before: The instant the range ends, excluded, in UTC.

    Returns:
        The SQL conditions, none when neither bound is given.
    """
    conditions: list[ColumnElement[bool]] = []
    if since is not None:
        conditions.append(Reservation.created_at >= since)
    if before is not None:
        conditions.append(Reservation.created_at < before)
    return conditions


def _viewed_within(first_day: date | None, last_day: date | None) -> list[ColumnElement[bool]]:
    """Selects the views of a range of days in Colombia; a missing end is no end.

    Args:
        first_day: The first day, included.
        last_day: The last day, included.

    Returns:
        The SQL conditions, none when neither end is given.
    """
    conditions: list[ColumnElement[bool]] = []
    if first_day is not None:
        conditions.append(ServiceDailyViews.view_date >= first_day)
    if last_day is not None:
        conditions.append(ServiceDailyViews.view_date <= last_day)
    return conditions


def _group_order(group: ReservationGroup) -> tuple[UnaryExpression[date], UnaryExpression[int]]:
    """Orders a group: the upcoming ones soonest first, the rest latest first, the id last.

    The id breaks every tie, so a page never changes between two requests (BE-17).

    Args:
        group: The group asked for.

    Returns:
        The ORDER BY terms.
    """
    if group is ReservationGroup.upcoming:
        return Reservation.reservation_date.asc(), Reservation.id.asc()
    return Reservation.reservation_date.desc(), Reservation.id.desc()


def _sort_order(
    sort: ReservationSort,
) -> tuple[UnaryExpression[int]] | tuple[UnaryExpression[date], UnaryExpression[int]]:
    """Orders the admin's listing: the newest first, or by the day of the service (BE-95).

    The id breaks every tie, so a page never changes between two requests.

    Args:
        sort: The order asked for.

    Returns:
        The ORDER BY terms.
    """
    if sort is ReservationSort.service_day:
        return Reservation.reservation_date.asc(), Reservation.id.asc()
    return (Reservation.id.desc(),)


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

    async def lock(self, reservation_id: int, now: datetime) -> LockedReservation | None:
        """Reads a reservation and locks its row until the transaction ends (FOR UPDATE).

        On PostgreSQL, a payment, a booking or the scheduled task that writes the same row waits
        for this transaction; and this read waits for theirs and returns the row as they left
        it. SQLite has no row locks and ignores the clause. populate_existing replaces any copy
        of the row the session already holds, so the caller decides on what is stored (BE-16).

        Args:
            reservation_id: The reservation's id.
            now: The current instant, in UTC.

        Returns:
            The reservation and whether it is live; None if no reservation has that id.
        """
        stmt = (
            select(Reservation, _holds_its_date(now))
            .options(
                selectinload(Reservation.service).selectinload(TouristService.availability_windows)
            )
            .where(Reservation.id == reservation_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        row = (await self.db.execute(stmt)).tuples().first()
        if row is None:
            return None
        reservation, live = row
        return LockedReservation(reservation, bool(live))

    async def confirm(self, reservation_id: int) -> None:
        """Marks a reservation confirmed: a payment of it was approved (BE-16, ADR-0034).

        One UPDATE, run at once, so the indexes judge it now. Only one index can refuse it,
        uq_reservation_active_service_date, when another live reservation took the date of an
        expired one: going from pending or expired to confirmed never adds a row to
        uq_reservation_one_pending_per_user. So the caller knows the reason without reading
        the text of the error (ADR-0028, point 11).

        Args:
            reservation_id: The reservation's id, locked by the caller.

        Raises:
            IntegrityError: Another live reservation holds the date. The session must be rolled
                back before it is used again; the service does it.
        """
        await self.db.execute(
            update(Reservation)
            .where(Reservation.id == reservation_id)
            .values(status=ReservationStatus.confirmed)
        )

    async def expire_overdue(self, now: datetime) -> list[int]:
        """Marks expired every pending reservation whose payment window ended, of anyone.

        One UPDATE with RETURNING: on PostgreSQL a row that a concurrent booking or scheduled
        task already expired is not counted twice, since the WHERE is checked again on the
        locked row.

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

        Counted by expires_at and not by status, so a pending one that nothing has marked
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

    async def find(
        self, reservation_id: int, now: datetime, *, tourist_id: int | None
    ) -> ListedReservation | None:
        """Reads one reservation with its tourist, its package and its real status, unlocked.

        It is not lock(): nothing waits for this read, and it waits for nobody (BE-95).

        Args:
            reservation_id: The reservation's id.
            now: The current instant, in UTC.
            tourist_id: The only tourist whose reservation may be found, so another's is not
                found, as one that does not exist; None limits nothing. It has no default, so
                no caller forgets it.

        Returns:
            The reservation and its real status; None if there is none.
        """
        conditions = [Reservation.id == reservation_id]
        if tourist_id is not None:
            conditions.append(Reservation.user_id == tourist_id)
        stmt = (
            select(Reservation, _window_ended(now))
            .options(selectinload(Reservation.user), selectinload(Reservation.service))
            .where(*conditions)
        )
        listed = await self._listed(stmt)
        return listed[0] if listed else None

    async def list_of_tourist(
        self,
        user_id: int,
        group: ReservationGroup,
        today: date,
        now: datetime,
        *,
        status: ReservationStatus | None,
        first_day: date | None,
        last_day: date | None,
        limit: int,
        offset: int,
    ) -> list[ListedReservation]:
        """Returns a page of a tourist's reservations of one group, with their real status.

        A filter left as None filters nothing, and the ones given combine with the group (BE-95).
        Each reservation comes with its package loaded, whatever the package's state, so the
        answer shows its current name (BE-17).

        Args:
            user_id: The tourist's id; nobody else's reservation is read.
            group: The group asked for.
            today: Today's date in Colombia.
            now: The current instant, in UTC.
            status: The real status.
            first_day: The first day of the service, included.
            last_day: The last day of the service, included.
            limit: The most reservations to return.
            offset: How many to skip, in the group's order.

        Returns:
            The reservations, in the group's order.
        """
        conditions = [
            Reservation.user_id == user_id,
            _in_group(group, today, now),
            *_served_within(first_day, last_day),
        ]
        if status is not None:
            # The admin's filter has the four real statuses too: one condition for both listings.
            conditions.append(_in_status(ReservationStatusFilter(status.value), now))
        stmt = (
            select(Reservation, _window_ended(now))
            .options(selectinload(Reservation.service))
            .where(*conditions)
            .order_by(*_group_order(group))
            .limit(limit)
            .offset(offset)
        )
        return await self._listed(stmt)

    async def list_matching(
        self,
        now: datetime,
        *,
        cedula: str | None,
        service_id: int | None,
        status: ReservationStatusFilter | None,
        first_day: date | None,
        last_day: date | None,
        created_since: datetime | None,
        created_before: datetime | None,
        search: str | None,
        sort: ReservationSort,
        limit: int,
        offset: int,
    ) -> list[ListedReservation]:
        """Returns a page of the platform's reservations that match every filter given.

        A filter left as None filters nothing. The cedula is looked up among every account, in
        the recycle bin or not (BE-17, decision B8); one of nobody, or of an account that does
        not book, matches nothing. The search reads the normalized text of every account too
        (ADR-0039), also of one that is no longer a tourist: its reservations can still be found
        (BE-95). Each reservation comes with its tourist, its package and its real status.

        Args:
            now: The current instant, in UTC.
            cedula: The cedula of the tourist.
            service_id: The package.
            status: The real status, or live.
            first_day: The first day of the service, included.
            last_day: The last day of the service, included.
            created_since: The first instant of creation, included, in UTC.
            created_before: The instant the creation range ends, excluded, in UTC.
            search: A fragment of the tourist's full name or email, as it was typed; blank
                filters nothing.
            sort: The order.
            limit: The most reservations to return.
            offset: How many to skip, in that order.

        Returns:
            The reservations, in the order asked for.
        """
        conditions = [
            *_created_within(created_since, created_before),
            *_served_within(first_day, last_day),
        ]
        if cedula is not None:
            conditions.append(Reservation.user_id.in_(select(User.id).where(User.cedula == cedula)))
        if service_id is not None:
            conditions.append(Reservation.service_id == service_id)
        if status is not None:
            conditions.append(_in_status(status, now))
        fragment = normalize_search_text(search or "")
        if fragment:
            matches = User.search_text.contains(fragment, autoescape=True)
            conditions.append(Reservation.user_id.in_(select(User.id).where(matches)))
        stmt = (
            select(Reservation, _window_ended(now))
            .options(selectinload(Reservation.user), selectinload(Reservation.service))
            .where(*conditions)
            .order_by(*_sort_order(sort))
            .limit(limit)
            .offset(offset)
        )
        return await self._listed(stmt)

    async def count_by_status(
        self, now: datetime, *, created_since: datetime | None, created_before: datetime | None
    ) -> ReservationCounts:
        """Counts the reservations by real status, in one query (BE-18).

        Each count uses the condition the admin's status filter uses, so a count and a filtered
        listing never disagree. A missing creation bound is no bound.

        Args:
            now: The current instant, in UTC.
            created_since: The first instant of creation, included, in UTC.
            created_before: The instant the creation range ends, excluded, in UTC.

        Returns:
            The four counts; zero where there is none.
        """
        stmt = (
            select(
                func.count().filter(_in_status(ReservationStatusFilter.pending, now)),
                func.count().filter(_in_status(ReservationStatusFilter.confirmed, now)),
                func.count().filter(_in_status(ReservationStatusFilter.cancelled, now)),
                func.count().filter(_in_status(ReservationStatusFilter.expired, now)),
            )
            .select_from(Reservation)
            .where(*_created_within(created_since, created_before))
        )
        pending, confirmed, cancelled, expired = (await self.db.execute(stmt)).one()
        return ReservationCounts(pending, confirmed, cancelled, expired)

    async def count_by_package(
        self,
        now: datetime,
        *,
        created_since: datetime | None,
        created_before: datetime | None,
        viewed_from: date | None,
        viewed_to: date | None,
    ) -> list[PackageReservations]:
        """Counts the reservations and the views of every package, in one query (BE-75, BE-96).

        Every package comes, also an inactive one or one in the recycle bin. The creation range
        goes in the join and not in a WHERE, so a package with no reservation in it comes with
        zeros instead of going missing. The counts use the conditions of the count by status, so
        the rows add up to it. The amount is the price each reservation froze and is never read
        from the payments: a reservation can have several, and each one would add it again.

        The views are added in a subquery of their own (ADR-0044). Joined, each reservation would
        repeat the views and each day of views would repeat the reservations.

        Args:
            now: The current instant, in UTC.
            created_since: The first instant of creation, included, in UTC.
            created_before: The instant the creation range ends, excluded, in UTC.
            viewed_from: The first day of the views in Colombia, included.
            viewed_to: The last day of the views in Colombia, included.

        Returns:
            One row for each package, by id; none when there is no package.
        """
        confirmed = _in_status(ReservationStatusFilter.confirmed, now)
        views = (
            select(func.coalesce(func.sum(ServiceDailyViews.views), 0))
            .where(
                ServiceDailyViews.service_id == TouristService.id,
                *_viewed_within(viewed_from, viewed_to),
            )
            .scalar_subquery()
        )
        stmt = (
            select(
                TouristService.id,
                TouristService.name,
                TouristService.base_price,
                TouristService.party_size,
                TouristService.is_available,
                TouristService.deleted_at,
                func.count()
                .filter(_in_status(ReservationStatusFilter.pending, now))
                .label("pending"),
                func.count().filter(confirmed).label("confirmed"),
                func.count()
                .filter(_in_status(ReservationStatusFilter.cancelled, now))
                .label("cancelled"),
                func.count()
                .filter(_in_status(ReservationStatusFilter.expired, now))
                .label("expired"),
                func.sum(Reservation.total_amount).filter(confirmed).label("amount"),
                views.label("views"),
            )
            .select_from(TouristService)
            .outerjoin(
                Reservation,
                and_(
                    Reservation.service_id == TouristService.id,
                    *_created_within(created_since, created_before),
                ),
            )
            .group_by(TouristService.id)
            .order_by(TouristService.id.asc())
        )
        # SUM of no row is NULL. The zero is written here and not in SQL, where its number of
        # decimals would be up to each database.
        return [
            PackageReservations(
                id=row.id,
                name=row.name,
                base_price=row.base_price,
                party_size=row.party_size,
                is_available=row.is_available,
                deleted_at=row.deleted_at,
                counts=ReservationCounts(row.pending, row.confirmed, row.cancelled, row.expired),
                confirmed_amount=Decimal("0.00") if row.amount is None else row.amount,
                views=row.views,
            )
            for row in await self.db.execute(stmt)
        ]

    async def _listed(self, stmt: Select[tuple[Reservation, bool]]) -> list[ListedReservation]:
        """Runs a listing and gives each reservation its real status.

        Args:
            stmt: A select of the reservation and whether its payment window ended unpaid.

        Returns:
            The reservations with their real status, in the order of the select.
        """
        rows = (await self.db.execute(stmt)).tuples().all()
        return [
            ListedReservation(
                reservation, ReservationStatus.expired if ended else reservation.status
            )
            for reservation, ended in rows
        ]
