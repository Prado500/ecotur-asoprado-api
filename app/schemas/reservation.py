"""Bodies and query strings of the reservation routes (BE-70, BE-17, BE-72)."""

from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    AliasPath,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.models.reservation import (
    ReservationGroup,
    ReservationSort,
    ReservationStatus,
    ReservationStatusFilter,
)


def _check_order(first: date | None, last: date | None) -> None:
    """Rejects a range of days that ends before it starts; a missing end is no range to check.

    Args:
        first: The first day of the range, if given.
        last: The last day of the range, if given.

    Raises:
        ValueError: If both are given and last comes before first; the 422 handler shows it.
    """
    if first is not None and last is not None and last < first:
        raise ValueError("El rango de fechas termina antes de empezar.")


class ReservationCreate(BaseModel):
    """What a tourist sends to book a package on a date (BE-70).

    The tourist is whoever calls, never a field. Whether the date may be booked is the
    service's to judge, since it knows today and the package (ADR-0028).

    Attributes:
        service_id: The package to book.
        reservation_date: The day of the service.
    """

    service_id: int = Field(..., gt=0)
    reservation_date: date


class ReservationResponse(BaseModel):
    """A stored reservation, shown with the cedula of its tourist and never with its id.

    An output DTO on BaseModel, with no input rule (backlog A9). The cedula is read from the
    reservation's tourist, which the service has loaded.

    Attributes:
        id: The reservation's id.
        service_id: The package booked.
        cedula: The cedula of the tourist who booked it.
        reservation_date: The day of the service.
        status: pending until paid or expired (ADR-0002).
        total_amount: The package's price when booked.
        party_size_snapshot: The package's party size when booked.
        expires_at: When the payment window of a pending reservation ends, in UTC.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    service_id: int
    cedula: str = Field(validation_alias=AliasPath("user", "cedula"))
    reservation_date: date
    status: ReservationStatus
    total_amount: Decimal
    party_size_snapshot: int
    expires_at: datetime


class AvailabilityQuery(BaseModel):
    """The range of days the public calendar of a package is asked for (BE-17, ADR-0031).

    Both ends are included and required. A range that ends before it starts is malformed: 422,
    as ADR-0027 answers a backwards window (decision B7). Days before the lead time or past the
    horizon are not refused here: the service leaves them out.

    Attributes:
        date_from: The first day asked for.
        date_to: The last day asked for.
    """

    date_from: date
    date_to: date

    @model_validator(mode="after")
    def check_order(self) -> Self:
        """Rejects a range that ends before it starts."""
        _check_order(self.date_from, self.date_to)
        return self


class PageQuery(BaseModel):
    """A page of a listing: at most limit items, after skipping offset (BE-17).

    The same bounds as GET /auditoria/, the first listing of the API: 20 by default, 1 to 100.

    Attributes:
        limit: The most items to return.
        offset: How many items to skip.
    """

    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0, le=2**63 - 1)  # the largest integer PostgreSQL takes


class OwnReservationsQuery(PageQuery):
    """What a tourist sends to read their own reservations: a group, filters and a page (BE-17).

    The filters are optional and combine with the group (BE-95). Either end of the range may come
    alone; a range that ends before it starts is malformed: 422, as in the admin's listing.

    Attributes:
        group: upcoming, past, cancelled, expired or all; upcoming when it is not sent.
        status: A real status. The admin's live is not one: here it is upcoming and past.
        date_from: The first day of the service.
        date_to: The last day of the service.
    """

    group: ReservationGroup = ReservationGroup.upcoming
    status: ReservationStatus | None = None
    date_from: date | None = None
    date_to: date | None = None

    @model_validator(mode="after")
    def check_order(self) -> Self:
        """Rejects a range of service days that ends before it starts."""
        _check_order(self.date_from, self.date_to)
        return self


class OwnReservationResponse(BaseModel):
    """A reservation of the tourist who reads it (BE-17).

    An output DTO on BaseModel, with no input rule (backlog A9). The status is the real one,
    which the router puts in place of the column's: a pending reservation whose payment window
    ended shows as expired (ADR-0028, point 7). The tourist is whoever reads, so neither the
    cedula nor the id of the account is shown. The package's name is read from the
    reservation's package, which the repository loads: its current name and not a copy made
    when booking, also of a package that is inactive or in the recycle bin.

    Attributes:
        id: The reservation's id.
        service_id: The package booked.
        service_name: The package's current name.
        reservation_date: The day of the service.
        status: The real status.
        total_amount: The package's price when booked.
        party_size_snapshot: The package's party size when booked.
        expires_at: When its payment window ends or ended, in UTC.
        created_at: When it was booked, in UTC.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    service_id: int
    service_name: str = Field(validation_alias=AliasPath("service", "name"))
    reservation_date: date
    status: ReservationStatus
    total_amount: Decimal
    party_size_snapshot: int
    expires_at: datetime
    created_at: datetime


class ReservationFilters(PageQuery):
    """What an admin sends to list the platform's reservations: six filters and an order (BE-17).

    They combine, and none is required (decision B9). Either end of a range may come alone; a
    range that ends before it starts is malformed: 422, as in the calendar (B15).

    Attributes:
        cedula: The cedula of the tourist, also of an account in the recycle bin.
        service_id: The package.
        status: A real status; live: confirmed, or pending within its window (B14); or
            refund_pending: cancelled, with a refund not marked as done (ADR-0047).
        date_from: The first day of the service.
        date_to: The last day of the service.
        created_from: The first day of creation, a day in Colombia.
        created_to: The last day of creation, a day in Colombia.
        search: A fragment of the tourist's full name or email, whatever its case and accents;
            blank filters nothing. The bounds are those of the account listing (ADR-0039).
        sort: newest, or service_day; newest when it is not sent (BE-95).
    """

    cedula: str | None = Field(None, pattern=r"^[^\x00]*$")  # no NUL, which PostgreSQL refuses
    service_id: int | None = Field(None, gt=0)
    status: ReservationStatusFilter | None = None
    date_from: date | None = None
    date_to: date | None = None
    created_from: date | None = None
    created_to: date | None = None
    search: str | None = Field(None, max_length=150, pattern=r"^[^\x00]*$")
    sort: ReservationSort = ReservationSort.newest

    @model_validator(mode="after")
    def check_ranges(self) -> Self:
        """Rejects a range of service days, or of creation days, that ends before it starts."""
        _check_order(self.date_from, self.date_to)
        _check_order(self.created_from, self.created_to)
        return self


class AdminReservationResponse(OwnReservationResponse):
    """A reservation as an admin or a superadmin lists it: whose it is, too (BE-17).

    Extends OwnReservationResponse, another output DTO (backlog A9). The tourist is shown by
    the cedula, the name and the email (BE-95) and never by the id (ADR-0028, point 13), read
    from the reservation's tourist, which the repository loads. The phone is not shown. The
    refund is what the tourist is owed for having cancelled, not a payment's refund_due.

    Attributes:
        cedula: The cedula of the tourist who booked it.
        first_name: The first name on that account.
        last_name: The last name on that account.
        email: The email of that account.
        tourist_deleted_at: When that account went to the recycle bin; null while it is not
            there (decision B13).
        refund_amount: What the tourist is owed for having cancelled it; null if nothing.
        refunded_at: When that refund was marked as done, in UTC; null while it is not.
        refund_receipt: The receipt it was marked with; null while it is not (ADR-0047).
    """

    cedula: str = Field(validation_alias=AliasPath("user", "cedula"))
    first_name: str = Field(validation_alias=AliasPath("user", "first_name"))
    last_name: str = Field(validation_alias=AliasPath("user", "last_name"))
    email: str = Field(validation_alias=AliasPath("user", "email"))
    tourist_deleted_at: datetime | None = Field(validation_alias=AliasPath("user", "deleted_at"))
    refund_amount: Decimal | None
    refunded_at: datetime | None
    refund_receipt: str | None


class RefundMark(BaseModel):
    """What an admin sends to mark a refund as done (BE-72, ADR-0047).

    Attributes:
        refund_receipt: The proof that ASOPRADO paid it back, outside the app: from 1 to 100
            characters once trimmed, as many as its column holds.
    """

    refund_receipt: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=100,
            pattern=r"^[^\x00]*$",  # no NUL, which PostgreSQL refuses
        ),
    ]


class RefundedReservationResponse(BaseModel):
    """A reservation whose refund was just marked as done (BE-72, ADR-0047).

    An output DTO on BaseModel, with no input rule (backlog A9).

    Attributes:
        id: The reservation's id.
        refund_amount: What was owed.
        refunded_at: When it was marked, in UTC.
        refund_receipt: The receipt it was marked with.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    refund_amount: Decimal
    refunded_at: datetime
    refund_receipt: str


class CreationPeriod(BaseModel):
    """The period the counts are asked for: days of creation in Colombia (BE-18, BE-75).

    The counts by status and the metrics by package both take it, so they agree about a period.
    In the metrics it also cuts the views, by the day of each one (ADR-0044). Both ends are
    included and optional, and either may come alone; without them, everything counts. A period
    that ends before it starts is malformed: 422, as in the listing (decision B15).

    Attributes:
        created_from: The first day, in Colombia: of creation and, in the metrics, of the views.
        created_to: The last day, in Colombia: of creation and, in the metrics, of the views.
    """

    created_from: date | None = None
    created_to: date | None = None

    @model_validator(mode="after")
    def check_order(self) -> Self:
        """Rejects a period that ends before it starts."""
        _check_order(self.created_from, self.created_to)
        return self


class ReservationCountsResponse(BaseModel):
    """How many reservations have each real status (BE-18).

    The four are always there, zero included. A pending reservation whose payment window ended
    counts as expired (ADR-0028, point 7); a confirmed one was paid: an approved payment
    confirmed it (ADR-0034).

    Attributes:
        pending: Pending, within their payment window.
        confirmed: Paid.
        cancelled: Cancelled.
        expired: Their payment window ended unpaid.
    """

    pending: int
    confirmed: int
    cancelled: int
    expired: int


class ReservationFiguresResponse(ReservationCountsResponse):
    """The reservations of a package, or of the whole platform, in a period (BE-75, ADR-0043).

    Extends ReservationCountsResponse, another output DTO (backlog A9). The rate arrives
    computed: the client shows it and never works it out again.

    Attributes:
        initiated: The sum of the four counts.
        confirmed_amount: The sum of the prices the confirmed ones froze when booked.
        conversion_rate: Confirmed over initiated, from 0 to 1 with four decimals; null when
            none was initiated.
    """

    initiated: int
    confirmed_amount: Decimal
    conversion_rate: float | None


class PackageMetricsResponse(BaseModel):
    """A package, as it is today, with its views and the figures of its reservations (BE-75).

    Attributes:
        id: The package's id.
        name: Its current name.
        base_price: Its current price; a reservation keeps the one it was made at.
        party_size: How many people it is for.
        is_available: Whether it is active.
        deleted_at: Since when it is in the recycle bin; null when it is not.
        views: How many times it was opened in the period; zero when nobody did (ADR-0044).
        reservations: The figures of its reservations created in the period.
    """

    id: int
    name: str
    base_price: Decimal
    party_size: int
    is_available: bool
    deleted_at: datetime | None
    views: int
    reservations: ReservationFiguresResponse


class PlatformMetricsResponse(BaseModel):
    """The metrics of every package and of the whole platform (BE-75, ADR-0043).

    Attributes:
        active_packages: How many packages are active today, whatever the period.
        total_views: The sum of the views of the packages (ADR-0044).
        totals: The figures of the platform. Its rate is its own: rates are not averaged.
        packages: Every package, also inactive or in the recycle bin, by id.
    """

    active_packages: int
    total_views: int
    totals: ReservationFiguresResponse
    packages: list[PackageMetricsResponse]
