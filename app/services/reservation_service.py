"""Reservations: booked (BE-70; ADR-0028 to ADR-0030), read (BE-17; ADR-0031) and cancelled.

A tourist cancels their own, and an admin marks as done the refund it is owed (BE-72; ADR-0047).
"""

from datetime import UTC, date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import NamedTuple

from sqlalchemy.exc import IntegrityError

from app.core.config import Settings
from app.core.exceptions import (
    CancellationConflictError,
    DateAlreadyReservedError,
    NotFoundError,
    PackageNotBookableError,
    PendingReservationExistsError,
    UnpaidReservationsCooldownError,
)
from app.models.audit import AuditAction
from app.models.reservation import (
    Reservation,
    ReservationGroup,
    ReservationSort,
    ReservationStatus,
    ReservationStatusFilter,
)
from app.models.service import TouristService
from app.models.user import User
from app.repositories.reservation_repository import (
    ListedReservation,
    PackageReservations,
    ReservationCounts,
    ReservationRepository,
)
from app.repositories.service_repository import ServiceRepository
from app.repositories.unit_of_work import UnitOfWork
from app.schemas.reservation import ReservationCreate
from app.services import availability_rules
from app.services.audit_service import AuditService, audit_value, changed_fields
from app.services.reservation_cancellation import refund_if_cancelled, stage_cancellation
from app.services.reservation_expiry import stage_expiries

# The columns the CREATE row records: the reservation as stored (ADR-0021, point 6).
_AUDITED_COLUMNS = (
    "service_id",
    "reservation_date",
    "status",
    "total_amount",
    "party_size_snapshot",
    "expires_at",
)


class ReservationFigures(NamedTuple):
    """What a set of reservations adds up to: those of a package, or all of them (BE-75).

    Attributes:
        counts: How many have each real status.
        initiated: How many there are: every reservation created counts as initiated.
        confirmed_amount: The sum of the frozen prices of the confirmed ones.
        conversion_rate: Confirmed over initiated, from 0 to 1 with four decimals; None when
            none was initiated.
    """

    counts: ReservationCounts
    initiated: int
    confirmed_amount: Decimal
    conversion_rate: float | None


class PackageMetrics(NamedTuple):
    """A package and the figures of its reservations (BE-75).

    Attributes:
        package: The package as it is today, with its reservations counted and its views.
        figures: Those reservations, with their rate.
    """

    package: PackageReservations
    figures: ReservationFigures


class PlatformMetrics(NamedTuple):
    """The figures of every package and of the whole platform, at one instant (BE-75).

    Attributes:
        active_packages: How many packages the public catalog shows today.
        total_views: How many times all the packages were opened; no figure counts it (ADR-0044).
        totals: The figures of every reservation, with a rate of their own.
        packages: One entry for each package, by id.
    """

    active_packages: int
    total_views: int
    totals: ReservationFigures
    packages: list[PackageMetrics]


def _figures(counts: ReservationCounts, confirmed_amount: Decimal) -> ReservationFigures:
    """Completes the counts of a set of reservations with its size and its conversion rate.

    The only place that computes the rate (ADR-0043). It divides decimals, and an exact half goes
    up: 1 of 32 is 0.03125 and gives 0.0313.

    Args:
        counts: How many reservations have each real status.
        confirmed_amount: The value of the confirmed ones.

    Returns:
        The figures. The rate is None without reservations: a zero would say nobody paid.
    """
    initiated = sum(counts)
    rate = None
    if initiated:
        exact = Decimal(counts.confirmed) / initiated
        rate = float(exact.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
    return ReservationFigures(counts, initiated, confirmed_amount, rate)


def _midnight_in_colombia(day: date) -> datetime:
    """Returns the instant, in UTC, at which a day starts in Colombia (UTC-5 fixed, ADR-0027).

    Args:
        day: A calendar date in Colombia.

    Returns:
        Its first instant, in UTC, the zone every stored instant is in.
    """
    return datetime.combine(day, time.min, availability_rules.COLOMBIA_TZ).astimezone(UTC)


def _creation_bounds(
    first: date | None, last: date | None
) -> tuple[datetime | None, datetime | None]:
    """Turns a range of creation days in Colombia into instants in UTC: [since, before).

    Whoever filters "created on 13 December" thinks of the day in Colombia (BE-17, decision
    B15): from 00:00 of the 13th to 00:00 of the 14th in Bogotá. A missing day is no bound.

    Args:
        first: The first day of creation, included.
        last: The last day of creation, included.

    Returns:
        The first instant, included, and the instant the range ends, excluded.
    """
    since = None if first is None else _midnight_in_colombia(first)
    before = None if last is None else _midnight_in_colombia(last + timedelta(days=1))
    return since, before


class ReservationService:
    """Business rules of reservations. It ends its own transaction (ADR-0030)."""

    def __init__(
        self,
        reservation_repo: ReservationRepository,
        service_repo: ServiceRepository,
        audit_service: AuditService,
        unit_of_work: UnitOfWork,
        settings: Settings,
    ) -> None:
        self.reservation_repo = reservation_repo
        self.service_repo = service_repo
        self.audit_service = audit_service
        self.unit_of_work = unit_of_work
        self.settings = settings

    async def create_reservation(self, data: ReservationCreate, tourist: User) -> Reservation:
        """Books a package on a date for a tourist: a pending reservation with a frozen price.

        It checks, in this order: the package exists and is not in the recycle bin; the date
        is past the package's lead time and within the offer horizon, from today in Colombia;
        the package is active and offers the date; the tourist has not let too many
        reservations expire unpaid lately. Then, in one transaction (ADR-0030), it marks
        expired every pending reservation of the platform whose payment window ended, each
        with an audit row by SYSTEM_ACTOR; inserts the reservation, with the price and the
        party size of the package and its payment window; and audits it as stored, by the
        tourist.

        Two indexes decide the last two rules: one pending reservation per tourist, and one
        live reservation per package and date. When one refuses the insert, everything rolls
        back and the database is asked which rule it was, the tourist's first, without
        reading the text of the error (ADR-0028).

        Args:
            data: The package and the date.
            tourist: The tourist who books, as the tourist guard resolved them.

        Returns:
            The stored reservation, with its tourist.

        Raises:
            NotFoundError: If no package has that id, or the package is in the recycle bin.
            BusinessRuleViolationError: If the date is before the lead time or past the horizon.
            PackageNotBookableError: If the package is inactive, malformed, or does not offer
                the date.
            UnpaidReservationsCooldownError: If the tourist let the configured number of
                reservations expire unpaid within the configured hours.
            PendingReservationExistsError: If the tourist holds a payable pending reservation.
            DateAlreadyReservedError: If a live reservation holds the package on that date.
        """
        now = availability_rules.utc_now()
        today = availability_rules.colombia_today()
        day = data.reservation_date
        # A rollback expires every loaded row, and an async session cannot reload one implicitly.
        tourist_id, cedula = tourist.id, tourist.cedula

        # The repository leaves the recycle bin out, so a package there is not found (ADR-0029).
        package = await self.service_repo.get_service_by_id(data.service_id)
        if package is None:
            raise NotFoundError(detail="Paquete no encontrado.")
        package_id = package.id
        availability_rules.check_reservation_day(day, today, package.min_lead_days)
        if not package.is_available:
            raise PackageNotBookableError(detail="El paquete no está disponible para reservas.")
        windows = [(window.start_date, window.end_date) for window in package.availability_windows]
        if not availability_rules.offers_day(package.availability_mode, windows, day):
            raise PackageNotBookableError(detail="El paquete no se ofrece en la fecha elegida.")
        since = now - timedelta(hours=self.settings.unpaid_reservations_window_hours)
        expired_unpaid = await self.reservation_repo.count_expired_unpaid(tourist_id, since, now)
        if expired_unpaid >= self.settings.unpaid_reservations_limit:
            raise UnpaidReservationsCooldownError(
                detail=(
                    "Dejó vencer varias reservas sin pagar en las últimas horas; "
                    "podrá reservar de nuevo más tarde."
                )
            )

        await stage_expiries(self.reservation_repo, self.audit_service, now)
        reservation = Reservation(
            service_id=package_id,
            user=tourist,
            reservation_date=day,
            status=ReservationStatus.pending,
            total_amount=package.base_price,
            party_size_snapshot=package.party_size,
            expires_at=now + timedelta(minutes=self.settings.reservation_payment_minutes),
        )
        try:
            await self.reservation_repo.add(reservation)
        except IntegrityError:
            await self.unit_of_work.rollback()
            if await self.reservation_repo.has_unpaid(tourist_id, now):
                raise PendingReservationExistsError(
                    detail=(
                        "Ya tiene una reserva sin pagar: páguela, cancélela o espere a que "
                        "venza antes de hacer otra."
                    )
                ) from None
            if await self.reservation_repo.holds_date(package_id, day, now):
                raise DateAlreadyReservedError(
                    detail="La fecha elegida ya está reservada para este paquete."
                ) from None
            raise

        self.audit_service.stage_transaction(
            entity_name="Reservation",
            entity_id=str(reservation.id),
            action=AuditAction.CREATE,
            performed_by=cedula,
            changes={
                column: audit_value(getattr(reservation, column)) for column in _AUDITED_COLUMNS
            },
        )
        await self.unit_of_work.commit()
        return reservation

    async def cancel_own(
        self, reservation_id: int, tourist: User, expected_refund: Decimal
    ) -> Reservation:
        """Cancels a reservation of the tourist, paid or not, and records what it is owed.

        It locks the reservation and checks, in this order: it exists and is the tourist's; it
        can be cancelled, by its real status and its day (refund_if_cancelled); and the refund
        is still the one the tourist read, so nobody cancels expecting another amount. The
        cancellation and its audit row are stored together (ADR-0030). It neither reads nor
        writes the payments: a gateway notice locks the payment first and then the reservation,
        so touching them here could leave both waiting (ADR-0047, point 11).

        Args:
            reservation_id: The reservation's id.
            tourist: The tourist who cancels, as the tourist guard resolved them.
            expected_refund: The amount the tourist read before confirming.

        Returns:
            The cancelled reservation; its refund_amount is None when nothing is owed.

        Raises:
            NotFoundError: If no reservation has that id, or it is another tourist's: both get
                the same answer, so nobody learns which reservations exist (ADR-0029).
            CancellationConflictError: If it is already cancelled, its payment window ended or
                its day has come; or if the refund is no longer the expected one.
        """
        now = availability_rules.utc_now()
        locked = await self.reservation_repo.lock(reservation_id, now)
        if locked is None or locked.reservation.user_id != tourist.id:
            raise NotFoundError(detail="Reserva no encontrada.")
        reservation = locked.reservation
        refund = refund_if_cancelled(reservation, locked.live, now)
        if refund is None:
            raise CancellationConflictError(
                detail=(
                    "La reserva ya no se puede cancelar: ya fue cancelada, venció o llegó su día."
                )
            )
        if refund != expected_refund:
            raise CancellationConflictError(
                detail=(
                    "El valor de la devolución cambió y la reserva no se canceló: "
                    "revísela de nuevo antes de confirmar."
                )
            )
        stage_cancellation(self.audit_service, reservation, refund, tourist.cedula)
        await self.unit_of_work.commit()
        return reservation

    async def mark_refunded(self, reservation_id: int, receipt: str, admin: User) -> Reservation:
        """Marks as done the refund of a cancelled reservation, which ASOPRADO paid outside.

        It locks only the reservation, as cancel_own does, so of two admins at once only one
        marks it. The mark and its audit row are stored together (ADR-0030). It cannot be
        undone: the tourist already reads the refund as done (ADR-0047, point 8).

        Args:
            reservation_id: The reservation's id.
            receipt: The proof of the refund, validated by the DTO.
            admin: The admin or superadmin who marks it, as the admin guard resolved them.

        Returns:
            The reservation, with when its refund was done and its receipt.

        Raises:
            NotFoundError: If no reservation has that id.
            CancellationConflictError: If it is owed nothing, or its refund is already done.
        """
        now = availability_rules.utc_now()
        locked = await self.reservation_repo.lock(reservation_id, now)
        if locked is None:
            raise NotFoundError(detail="Reserva no encontrada.")
        reservation = locked.reservation
        if reservation.refund_amount is None or reservation.refunded_at is not None:
            raise CancellationConflictError(
                detail="La reserva no tiene una devolución pendiente: no se le debe o ya se hizo."
            )
        changes = changed_fields(reservation, {"refunded_at": now, "refund_receipt": receipt})
        reservation.refunded_at = now
        reservation.refund_receipt = receipt
        self.audit_service.stage_transaction(
            entity_name="Reservation",
            entity_id=str(reservation.id),
            action=AuditAction.UPDATE,
            performed_by=admin.cedula,
            changes=changes,
        )
        await self.unit_of_work.commit()
        return reservation

    async def reservations_left_outside(self, package: TouristService) -> list[Reservation]:
        """Returns a package's live reservations, from today on, on dates it does not offer.

        Live means confirmed, or pending within its payment window: one whose window ended
        holds nothing and is not listed, marked expired or not (ADR-0028). It writes nothing
        and touches no reservation; what ASOPRADO does with them is backlog BE-71.

        Args:
            package: The package as stored, with its windows loaded.

        Returns:
            The reservations, by date, with their tourist loaded.
        """
        now = availability_rules.utc_now()
        windows = [(window.start_date, window.end_date) for window in package.availability_windows]
        live = await self.reservation_repo.live_from(
            package.id, availability_rules.colombia_today(), now
        )
        return [
            reservation
            for reservation in live
            if not availability_rules.offers_day(
                package.availability_mode, windows, reservation.reservation_date
            )
        ]

    async def available_days(self, service_id: int, date_from: date, date_to: date) -> list[date]:
        """Returns the days of a range on which a package may be booked; it reads and never writes.

        The calendar of the public route (ADR-0031): a package in the recycle bin is not found,
        as one that does not exist (ADR-0029, point 3); an inactive package has no open day; and
        an active one opens the days of the range, from its lead time to the horizon in
        Colombia, that it offers and no live reservation holds. A pending reservation whose
        payment window ended holds nothing, marked expired or not (ADR-0028, point 7): this
        query marks nothing, so it leaves no row changed and no audit row.

        Args:
            service_id: The package's id.
            date_from: The first day asked for.
            date_to: The last day asked for, not before date_from.

        Returns:
            The open days, by date; empty when there is none.

        Raises:
            NotFoundError: If no package has that id, or the package is in the recycle bin.
        """
        package = await self.service_repo.get_service_by_id(service_id)
        if package is None:
            raise NotFoundError(detail="Paquete no encontrado.")
        if not package.is_available:
            return []
        bookable = availability_rules.bookable_span(
            availability_rules.colombia_today(), package.min_lead_days
        )
        held = await self.reservation_repo.held_days(
            package.id, bookable[0], bookable[1], availability_rules.utc_now()
        )
        windows = [(window.start_date, window.end_date) for window in package.availability_windows]
        return availability_rules.open_days(
            package.availability_mode, windows, (date_from, date_to), bookable, held
        )

    async def own_reservations(
        self,
        tourist: User,
        group: ReservationGroup,
        *,
        status: ReservationStatus | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        limit: int,
        offset: int,
    ) -> list[ListedReservation]:
        """Returns a page of a tourist's own reservations of one group (BE-17).

        Only the tourist's: whoever calls reads nobody else's. The status of each is the real
        one, so a pending reservation whose payment window ended is expired here (ADR-0028,
        point 7). Upcoming and past are measured against today in Colombia. The status and the
        days of the service are optional and combine with the group (BE-95); a combination that
        nothing matches gives an empty page.

        Args:
            tourist: The tourist who asks, as the tourist guard resolved them.
            group: upcoming, past, cancelled, expired or all.
            status: The real status.
            date_from: The first day of the service, included.
            date_to: The last day of the service, included.
            limit: The most reservations to return.
            offset: How many to skip.

        Returns:
            The reservations with their real status: upcoming ones soonest first, the others
            latest first.
        """
        return await self.reservation_repo.list_of_tourist(
            tourist.id,
            group,
            availability_rules.colombia_today(),
            availability_rules.utc_now(),
            status=status,
            first_day=date_from,
            last_day=date_to,
            limit=limit,
            offset=offset,
        )

    async def matching_reservations(
        self,
        *,
        cedula: str | None,
        service_id: int | None,
        status: ReservationStatusFilter | None,
        date_from: date | None,
        date_to: date | None,
        created_from: date | None,
        created_to: date | None,
        search: str | None = None,
        sort: ReservationSort = ReservationSort.newest,
        limit: int,
        offset: int,
    ) -> list[ListedReservation]:
        """Returns a page of the platform's reservations, filtered, for an admin (BE-17).

        Six optional filters, combined (decision B9): the tourist's cedula, also of an account
        in the recycle bin (B8); the package; the real status, live (B14) or refund_pending, the
        refunds still owed (ADR-0047); a range of days of the service; a range of days of
        creation, each a day in Colombia (B15); and a search by the tourist's name or email,
        among every account (BE-95). With no filter, every reservation. A filter that matches
        nothing gives an empty page (B12).

        Args:
            cedula: The cedula of the tourist.
            service_id: The package.
            status: The real status, live or refund_pending.
            date_from: The first day of the service, included.
            date_to: The last day of the service, included.
            created_from: The first day of creation in Colombia, included.
            created_to: The last day of creation in Colombia, included.
            search: A fragment of the tourist's full name or email; blank filters nothing.
            sort: The order: newest, or by the day of the service.
            limit: The most reservations to return.
            offset: How many to skip.

        Returns:
            The reservations with their tourist and their real status, in the order asked for.
        """
        created_since, created_before = _creation_bounds(created_from, created_to)
        return await self.reservation_repo.list_matching(
            availability_rules.utc_now(),
            cedula=cedula,
            service_id=service_id,
            status=status,
            first_day=date_from,
            last_day=date_to,
            created_since=created_since,
            created_before=created_before,
            search=search,
            sort=sort,
            limit=limit,
            offset=offset,
        )

    async def counts_by_status(
        self, created_from: date | None, created_to: date | None
    ) -> ReservationCounts:
        """Counts the platform's reservations by real status, for an admin (BE-18).

        Confirmed are the paid ones: an approved payment confirmed them (ADR-0034). A pending
        reservation whose payment window ended counts as expired, and one revived by a late
        payment counts as confirmed. The optional period is a range of days of creation in
        Colombia, as in the listing.

        Args:
            created_from: The first day of creation in Colombia, included.
            created_to: The last day of creation in Colombia, included.

        Returns:
            The four counts.
        """
        created_since, created_before = _creation_bounds(created_from, created_to)
        return await self.reservation_repo.count_by_status(
            availability_rules.utc_now(),
            created_since=created_since,
            created_before=created_before,
        )

    async def metrics_by_package(
        self, created_from: date | None, created_to: date | None
    ) -> PlatformMetrics:
        """Returns the reservations of each package, their value, their rate and its views (BE-75).

        For an admin (ADR-0043). A reservation counts in the period it was created, a range of
        days in Colombia, and is worth the price it froze. The same period cuts the views, by the
        day of each one (ADR-0044), and never the packages: every package comes, also an inactive
        one or one in the recycle bin.
        One query reads it all and the totals are added over its rows, so the numbers of an
        answer always match.

        Args:
            created_from: The first day in Colombia, included: of creation, and of the views.
            created_to: The last day in Colombia, included: of creation, and of the views.

        Returns:
            The figures and the views of each package, by id, those of the platform, and how many
            packages are active today.
        """
        created_since, created_before = _creation_bounds(created_from, created_to)
        rows = await self.reservation_repo.count_by_package(
            availability_rules.utc_now(),
            created_since=created_since,
            created_before=created_before,
            viewed_from=created_from,
            viewed_to=created_to,
        )
        totals = ReservationCounts(
            pending=sum(row.counts.pending for row in rows),
            confirmed=sum(row.counts.confirmed for row in rows),
            cancelled=sum(row.counts.cancelled for row in rows),
            expired=sum(row.counts.expired for row in rows),
        )
        amount = sum((row.confirmed_amount for row in rows), Decimal("0.00"))
        return PlatformMetrics(
            active_packages=sum(row.is_available and row.deleted_at is None for row in rows),
            total_views=sum(row.views for row in rows),
            totals=_figures(totals, amount),
            packages=[
                PackageMetrics(row, _figures(row.counts, row.confirmed_amount)) for row in rows
            ],
        )
