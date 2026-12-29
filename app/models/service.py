import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.database import Base


class ServiceCategory(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """Enumeration of the categories a tourist service can belong to.

    Stored in PostgreSQL as the native ENUM type ``servicecategory``.
    """

    agroturismo = "agroturismo"
    recreacional = "recreacional"
    metalmecanico = "metalmecanico"
    otro = "otro"


class AvailabilityMode(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """Enumeration of the days on which a tourist service can be booked (ADR-0002).

    Stored in PostgreSQL as the native ENUM type ``availability_mode``.

    Attributes:
        always: Any day, once the minimum lead time has passed.
        date_ranges: Only the days that one of its availability windows covers.
    """

    always = "always"
    date_ranges = "date_ranges"


class TouristService(Base):
    """SQLAlchemy domain model for a tourist service offered on the platform.

    Owns its images and its availability windows: deleting a service removes them both in the
    ORM (``delete-orphan`` cascade) and in the database (``ON DELETE CASCADE`` foreign key).
    The images load in the order they were stored (by id), so the first one is the primary
    image and the same list reads the same on every database (ADR-0021); the windows load by
    their first day.

    ``availability_mode`` has no default, so the database refuses a row that does not name
    its mode (ADR-0033); the packages stored before BE-19 were migrated to ``always``
    (ADR-0026). The minimum lead time is at least one day, and the database enforces it.
    """

    __tablename__ = "tourist_services"
    __table_args__ = (
        CheckConstraint(
            "min_lead_days >= 1", name="ck_tourist_services_min_lead_days_at_least_one"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    description: Mapped[str | None] = mapped_column(Text)
    category: Mapped[ServiceCategory] = mapped_column(
        Enum(ServiceCategory, name="servicecategory"), default=ServiceCategory.otro
    )
    base_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    party_size: Mapped[int] = mapped_column()
    availability_mode: Mapped[AvailabilityMode] = mapped_column(
        Enum(AvailabilityMode, name="availability_mode"),
    )
    min_lead_days: Mapped[int] = mapped_column(server_default="1")
    is_available: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    images: Mapped[list[ServiceImage]] = relationship(
        back_populates="service",
        cascade="all, delete-orphan",
        order_by=lambda: ServiceImage.id,
    )
    availability_windows: Mapped[list[ServiceAvailabilityWindow]] = relationship(
        cascade="all, delete-orphan",
        order_by=lambda: ServiceAvailabilityWindow.start_date,
    )


class ServiceImage(Base):
    """SQLAlchemy domain model for an image attached to a tourist service."""

    __tablename__ = "service_images"

    id: Mapped[int] = mapped_column(primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="CASCADE"))
    image_url: Mapped[str] = mapped_column(Text)
    is_primary: Mapped[bool | None] = mapped_column(default=False)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    service: Mapped[TouristService] = relationship(back_populates="images")


class ServiceAvailabilityWindow(Base):
    """SQLAlchemy domain model for a span of days on which a tourist service can be booked.

    Read only when the service is in ``date_ranges`` (ADR-0002). Both ends are included, so a
    single date is a window whose first and last days are the same. The database lets two
    windows of one service overlap, and a day is open if any of them covers it (ADR-0002,
    addendum, point 4); the application never stores two that overlap (ADR-0027). Deleting the
    service deletes its windows, in the ORM and in the database, as it does its images.
    """

    __tablename__ = "service_availability_windows"
    __table_args__ = (
        CheckConstraint(
            "end_date >= start_date", name="ck_service_availability_windows_end_not_before_start"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="CASCADE"))
    start_date: Mapped[date] = mapped_column()
    end_date: Mapped[date] = mapped_column()


class ServiceDailyViews(Base):
    """SQLAlchemy domain model for how many times a tourist service was opened on one day.

    One row for each service and day of Colombia, and the two are its key (ADR-0044). It names
    nobody: no account, no address and no device. A day without a row is a day without views.
    Deleting a service that has views is refused, as with its reservations, so the service has
    no relationship to them.
    """

    __tablename__ = "service_daily_views"

    service_id: Mapped[int] = mapped_column(
        ForeignKey("tourist_services.id", ondelete="RESTRICT"), primary_key=True
    )
    view_date: Mapped[date] = mapped_column(primary_key=True)
    views: Mapped[int] = mapped_column()
