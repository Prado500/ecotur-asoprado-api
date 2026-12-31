import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.database import Base
from app.models.service import TouristService
from app.models.user import User

# A reservation holds its service and date while it is pending or confirmed (ADR-0002). The same
# text goes to both dialects, so the suite on SQLite enforces what PostgreSQL does (BE-31).
_HOLDS_ITS_DATE = "status IN ('pending', 'confirmed')"

# A tourist has at most one unpaid reservation at a time, in the whole platform (ADR-0028).
_UNPAID = "status = 'pending'"


class ReservationStatus(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """Enumeration of the states of a reservation (ADR-0002).

    Stored in PostgreSQL as the native ENUM type ``reservation_status``.

    Attributes:
        pending: Created and waiting for its payment until ``expires_at``.
        confirmed: Paid.
        cancelled: Cancelled by its tourist or by ASOPRADO.
        expired: Its payment window passed without a payment.
    """

    pending = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"
    expired = "expired"


class ReservationGroup(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """The five groups a tourist reads their own reservations by (BE-17, BE-95).

    Not stored: it is how the tourist's listing asks. Each reservation is in one and only one of
    the first four, by its real status (ADR-0028, point 7) and, when live, by its day against
    today in Colombia; all has every one of them.

    Attributes:
        upcoming: Live, on today or a later day.
        past: Live, on yesterday or an earlier day.
        cancelled: Cancelled, whatever its day.
        expired: Its payment window ended unpaid, marked expired or not.
        all: Every reservation of the tourist.
    """

    upcoming = "upcoming"
    past = "past"
    cancelled = "cancelled"
    expired = "expired"
    all = "all"


class ReservationStatusFilter(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """What an admin filters the platform's reservations by (BE-17, BE-72).

    Not stored: it is how the admin's listing asks. The four statuses are the real ones
    (ADR-0028, point 7), live is either of the two that hold a date, and refund_pending is part
    of the cancelled ones (ADR-0047).

    Attributes:
        pending: Pending, within its payment window.
        confirmed: Paid.
        cancelled: Cancelled.
        expired: Its payment window ended unpaid, marked expired or not.
        live: Confirmed, or pending within its payment window.
        refund_pending: Cancelled, with a refund that ASOPRADO has not marked as done.
    """

    pending = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"
    expired = "expired"
    live = "live"
    refund_pending = "refund_pending"


class ReservationSort(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """The orders an admin reads the platform's reservations in (BE-95).

    Not stored: it is how the admin's listing asks.

    Attributes:
        newest: The last one created first, by id.
        service_day: By the day of the service, the earliest first, and then by id.
    """

    newest = "newest"
    service_day = "service_day"


class Reservation(Base):
    """SQLAlchemy domain model for one tourist service booked on one date by one user.

    ADR-0002: a service can be booked at most once per date. The partial unique index
    ``uq_reservation_active_service_date`` lets the database refuse a second pending or
    confirmed reservation of the same service and date, while cancelled and expired ones free
    the date. The partial unique index ``uq_reservation_one_pending_per_user`` lets a tourist
    hold one pending reservation at a time (ADR-0028). The price and the party size are copied
    when booking, so a later change to the service does not change the reservation. Deleting a
    service or a user never deletes its reservations: both foreign keys are
    ``ON DELETE RESTRICT`` (BE-19). ``user`` is its tourist, read to show the cedula and never
    the id (BE-70). ``service`` is its package, read to show its current name, also of a
    package that is inactive or in the recycle bin (BE-17).

    ``refund_amount`` is what the tourist is owed for cancelling, NULL when nothing is owed;
    ``refunded_at`` and ``refund_receipt`` say when ASOPRADO paid it back, outside the app, and
    with which receipt (ADR-0047). None of them is ``PaymentAttempt.refund_due``, which marks
    an approved payment that did not confirm its reservation and is owed in full.
    """

    __tablename__ = "reservations"
    __table_args__ = (
        Index(
            "uq_reservation_active_service_date",
            "service_id",
            "reservation_date",
            unique=True,
            postgresql_where=text(_HOLDS_ITS_DATE),
            sqlite_where=text(_HOLDS_ITS_DATE),
        ),
        Index(
            "uq_reservation_one_pending_per_user",
            "user_id",
            unique=True,
            postgresql_where=text(_UNPAID),
            sqlite_where=text(_UNPAID),
        ),
        CheckConstraint("refund_amount > 0", name="ck_reservations_refund_amount_positive"),
        CheckConstraint(
            "refund_amount IS NULL OR status = 'cancelled'",
            name="ck_reservations_refund_only_if_cancelled",
        ),
        CheckConstraint(
            "(refunded_at IS NULL) = (refund_receipt IS NULL)",
            name="ck_reservations_refunded_with_receipt",
        ),
        CheckConstraint(
            "refunded_at IS NULL OR refund_amount IS NOT NULL",
            name="ck_reservations_refunded_only_if_due",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="RESTRICT"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    reservation_date: Mapped[date] = mapped_column()
    status: Mapped[ReservationStatus] = mapped_column(
        Enum(ReservationStatus, name="reservation_status")
    )
    total_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    party_size_snapshot: Mapped[int] = mapped_column()
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    refund_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    refunded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    refund_receipt: Mapped[str | None] = mapped_column(String(100))

    user: Mapped[User] = relationship()
    service: Mapped[TouristService] = relationship()
