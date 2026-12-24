from datetime import date, datetime
from decimal import Decimal
from itertools import pairwise
from typing import Annotated

from pydantic import AliasPath, BaseModel, ConfigDict, Field, HttpUrl, field_validator

from app.models.reservation import ReservationStatus
from app.models.service import AvailabilityMode, ServiceCategory
from app.schemas.message import MessageResponse
from app.schemas.partial_update import NoExplicitNull

# Scale of tourist_services.base_price, NUMERIC(10, 2): every price is written with two decimals.
_CENTS = Decimal("0.01")

# Most windows a package may list: one single date for each day a request may open, today and
# the next 365 (ADR-0027).
MAX_AVAILABILITY_WINDOWS = 366

# Longest minimum lead time of a package, in days: the booking horizon of ADR-0027, and so the
# last value that leaves a day to book.
MAX_LEAD_DAYS = 365


class ServiceImageResponse(BaseModel):
    id: int
    image_url: str
    is_primary: bool
    model_config = ConfigDict(from_attributes=True)


class AvailabilityWindow(BaseModel):
    """A span of days on which a package can be booked, both ends included (ADR-0027).

    The same class is received and answered: it carries no validator, so it reads any stored
    window as it is (backlog A9). The rules on a list of windows run in the input DTOs.

    Attributes:
        start_date: First day of the window.
        end_date: Last day of the window; the same as start_date for a single date.
    """

    start_date: date
    end_date: date
    model_config = ConfigDict(from_attributes=True)


def _sorted_without_overlap(windows: list[AvailabilityWindow]) -> list[AvailabilityWindow]:
    """Sorts the windows by first day and rejects one that ends early or overlaps another.

    Two windows of a package that share a day make no sense, since a package is booked at most
    once per day (ADR-0027). The dates themselves (past, horizon) are the service's to judge.

    Args:
        windows: The windows received, in any order.

    Returns:
        The same windows, by first day.

    Raises:
        ValueError: If a window ends before it starts, or two windows share a day; the 422
            handler shows its message.
    """
    ordered = sorted(windows, key=lambda window: window.start_date)
    if any(window.end_date < window.start_date for window in ordered):
        raise ValueError("Una franja no puede terminar antes de empezar.")
    if any(later.start_date <= earlier.end_date for earlier, later in pairwise(ordered)):
        raise ValueError("Dos franjas del paquete no pueden compartir fechas.")
    return ordered


class ServiceBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(
        ...,
        min_length=20,
        max_length=65,
        description="Nombre del paquete (mínimo 20 caracteres, máximo 65)",
    )
    description: str | None = Field(None, max_length=1000)
    category: ServiceCategory = Field(default=ServiceCategory.otro)

    base_price: Decimal = Field(
        ...,
        ge=40000,
        max_digits=10,
        decimal_places=2,
        description="Precio base en COP. No puede ser inferior a $40,000",
    )

    party_size: int = Field(..., gt=0, le=30, description="Personas que cubre el paquete")
    is_available: bool = Field(default=False)

    # === TITLE DATA HYGIENE ===
    @field_validator("name")
    @classmethod
    def format_service_name(cls, v: str) -> str:
        """Transforms inputs such as 'pAqUeTe tuRIsTiCo' into 'Paquete Turístico'.

        It implements title case employing .title()
        """
        # Elimination of double whitespaces ("Tour   por el rio" -> "Tour por el rio")
        clean = " ".join(v.split())

        return clean.title()

    @field_validator("base_price")
    @classmethod
    def format_base_price(cls, v: Decimal) -> Decimal:
        """Writes the price with the two decimals of its column: 50000 becomes 50000.00."""
        return v.quantize(_CENTS)


class ServiceCreate(ServiceBase):
    """Creation payload of a tourist package.

    The availability mode is required, and in date_ranges at least one window: no package is
    born in a mode nobody chose (ADR-0027). The windows come by first day and none overlaps
    another; whether their dates may be opened is checked by the service, which knows today.
    """

    # HttpUrl delegates the image url string domain and protocol verification to Rust.
    image_urls: list[HttpUrl] = Field(
        default=[],
        max_length=10,
        description=(
            "Lista de URLs de imágenes. La primera será la principal. "
            "Asegúrese de haber pegado un link que empiece por http:// o https://"
        ),
    )
    availability_mode: AvailabilityMode = Field(
        ...,
        description=(
            "'always': se reserva cualquier día; 'date_ranges': solo los días de sus franjas."
        ),
    )
    availability_windows: list[AvailabilityWindow] = Field(
        default=[],
        max_length=MAX_AVAILABILITY_WINDOWS,
        description=(
            "Franjas de fechas, con los dos extremos incluidos; una fecha suelta es una franja "
            "de un día. Al menos una con 'date_ranges' y ninguna con 'always'."
        ),
    )
    min_lead_days: int = Field(
        default=1,
        ge=1,
        le=MAX_LEAD_DAYS,
        description="Antelación mínima: con cuántos días de anticipación hay que reservar",
    )

    @field_validator("availability_windows")
    @classmethod
    def sort_windows(cls, v: list[AvailabilityWindow]) -> list[AvailabilityWindow]:
        """Sorts the windows by first day and rejects a backwards or overlapping one."""
        return _sorted_without_overlap(v)


class ServiceListResponse(BaseModel):
    """Serialized catalog view of a stored tourist package.

    Declared on BaseModel on purpose: it describes what is stored and never re-applies
    the input rules of ServiceBase (length, price floor, capacity cap, title-case), so
    one off-rule package cannot take the public catalog down (backlog A9). It shows the
    mode and the windows the package keeps, by first day, where the client reads and edits
    them (ADR-0027).
    """

    name: str
    description: str | None = None
    category: ServiceCategory = ServiceCategory.otro
    base_price: Decimal
    party_size: int
    is_available: bool = False
    availability_mode: AvailabilityMode
    availability_windows: list[AvailabilityWindow] = []
    min_lead_days: int
    id: int
    images: list[ServiceImageResponse] = []
    model_config = ConfigDict(from_attributes=True)


class ServiceDetailResponse(BaseModel):
    """Serialized detail view of a stored tourist package, with its timestamps and availability.

    Same rationale as ServiceListResponse: no input rules on output (backlog A9). It shows the
    mode and the windows the package keeps, by first day (ADR-0027).
    """

    name: str
    description: str | None = None
    category: ServiceCategory = ServiceCategory.otro
    base_price: Decimal
    party_size: int
    is_available: bool = False
    availability_mode: AvailabilityMode
    availability_windows: list[AvailabilityWindow] = []
    min_lead_days: int
    id: int
    created_at: datetime
    deleted_at: datetime | None = None
    images: list[ServiceImageResponse] = []
    model_config = ConfigDict(from_attributes=True)


class ReservationLeftOutside(BaseModel):
    """A live reservation on a date its package no longer offers (BE-70).

    The admin who edited the package reads which reservation and whose, to act on it
    (backlog BE-71); the tourist is shown by the cedula and never by the id.

    Attributes:
        id: The reservation's id.
        cedula: The cedula of its tourist.
        reservation_date: The day of the service, which the package no longer offers.
        status: pending or confirmed.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    cedula: str = Field(validation_alias=AliasPath("user", "cedula"))
    reservation_date: date
    status: ReservationStatus


class ServiceUpdateResponse(ServiceDetailResponse):
    """Answer of PUT /servicios/{id}: the package, and the live reservations it left outside.

    Extends ServiceDetailResponse, another output DTO (backlog A9). The list holds the live
    reservations, from today in Colombia on, on dates the package no longer offers, by date;
    empty when there is none. It is the state after the edit and not what this request
    changed, so a reservation left outside by an earlier edit is listed again (BE-70).
    """

    reservations_left_outside: list[ReservationLeftOutside]


class ServiceImageOutput(BaseModel):
    image_urls: list[HttpUrl] = Field(default_factory=list, max_length=10)


class ServiceUpdate(BaseModel):
    """Partial update of a tourist package: only the fields present in the payload change.

    An explicit null is accepted only on description, whose column admits empty, and on
    image_urls, where it leaves the images as they are; on any other field it is a 422
    (ADR-0020). availability_windows, when present, is the whole list the package keeps and
    replaces the stored one (ADR-0027).
    """

    name: Annotated[str | None, NoExplicitNull] = Field(None, min_length=20, max_length=65)
    description: str | None = Field(None, max_length=1000)
    category: Annotated[ServiceCategory | None, NoExplicitNull] = None
    base_price: Annotated[Decimal | None, NoExplicitNull] = Field(
        None, ge=40000, max_digits=10, decimal_places=2
    )
    party_size: Annotated[int | None, NoExplicitNull] = Field(None, gt=0, le=30)
    is_available: Annotated[bool | None, NoExplicitNull] = None
    image_urls: list[HttpUrl] | None = Field(None, max_length=10)
    availability_mode: Annotated[AvailabilityMode | None, NoExplicitNull] = None
    availability_windows: Annotated[list[AvailabilityWindow] | None, NoExplicitNull] = Field(
        None, max_length=MAX_AVAILABILITY_WINDOWS
    )
    min_lead_days: Annotated[int | None, NoExplicitNull] = Field(None, ge=1, le=MAX_LEAD_DAYS)

    @field_validator("name")
    @classmethod
    def format_service_name(cls, v: str) -> str:
        """Title-cases the package name and collapses repeated whitespace."""
        clean = " ".join(v.split())
        return clean.title()

    @field_validator("base_price")
    @classmethod
    def format_base_price(cls, v: Decimal) -> Decimal:
        """Writes the price with the two decimals of its column: 50000 becomes 50000.00."""
        return v.quantize(_CENTS)

    @field_validator("availability_windows")
    @classmethod
    def sort_windows(cls, v: list[AvailabilityWindow]) -> list[AvailabilityWindow]:
        """Sorts the windows by first day and rejects a backwards or overlapping one."""
        return _sorted_without_overlap(v)


class ServiceMessageResponse(MessageResponse):
    """Body of the routes that move a package to or from the recycle bin (BE-65).

    Extends MessageResponse, another output DTO, never an input one (backlog A9). The keys
    keep their current names and order, so the body the client reads does not change; UID
    is renamed only by backlog P2.

    Attributes:
        UID: Identifier of the package the route acted on.
    """

    UID: int
