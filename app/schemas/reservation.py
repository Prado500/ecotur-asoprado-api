"""Bodies of the reservation routes (BE-70)."""

from datetime import date, datetime
from decimal import Decimal

from pydantic import AliasPath, BaseModel, ConfigDict, Field

from app.models.reservation import ReservationStatus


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
