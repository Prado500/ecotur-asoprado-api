"""Bodies and query strings of the reservation routes (BE-70, BE-17)."""

from datetime import date, datetime
from decimal import Decimal
from typing import Self

from pydantic import AliasPath, BaseModel, ConfigDict, Field, model_validator

from app.models.reservation import ReservationStatus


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
