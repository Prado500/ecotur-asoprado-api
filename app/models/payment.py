import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db.database import Base

# A reservation keeps one approved payment: any other approval of it waits to be refunded
# (ADR-0034). The same text goes to both dialects, so the suite on SQLite enforces it (BE-31).
_KEPT_APPROVAL = "status = 'approved' AND NOT refund_due"
# A reservation has one attempt without a result at most: while it waits, starting a payment
# gives that one back instead of adding another (ADR-0034). The same text on both dialects.
_ONE_PENDING = "status = 'pending'"


class PaymentStatus(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """Enumeration of the results of a payment attempt (ADR-0034).

    Stored in PostgreSQL as the native ENUM type ``payment_status``. The four final ones are
    those a gateway reports when a transaction ends.

    Attributes:
        pending: Started, with no result from the gateway yet.
        approved: The gateway took the money.
        declined: The bank or the gateway refused it.
        voided: The gateway voided it.
        error: The gateway could not process it.
    """

    pending = "pending"
    approved = "approved"
    declined = "declined"
    voided = "voided"
    error = "error"


class PaymentAttempt(Base):
    """SQLAlchemy domain model for an attempt to pay a reservation, one row per transaction.

    Every attempt is kept, the refused ones too, with its time and its result: a tourist who
    says she was charged twice is answered from these rows. ``reference`` is the one the app
    gives the gateway, and ``gateway_transaction_id`` the one the gateway gives back with the
    result, stored once. An attempt starts as one pending row; the gateway may take another
    transaction on its reference after a refusal, and each one after the first gets a row of
    its own, born with its result: a reference may have several rows (BE-91, ADR-0036).
    ``amount`` is the reservation's frozen price when the attempt started, in all its rows.
    A reservation has one pending attempt at most: the open one is given back, not doubled.
    ``refund_due`` marks an approved payment that did not confirm its reservation, because the
    reservation could no longer be paid or another payment had already confirmed it; nobody
    refunds it automatically until backlog BE-71. Deleting a reservation never deletes its
    attempts: the foreign key is ``ON DELETE RESTRICT``, as in ADR-0026.
    """

    __tablename__ = "payment_attempts"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_payment_attempts_amount_positive"),
        CheckConstraint(
            "status = 'approved' OR NOT refund_due",
            name="ck_payment_attempts_refund_only_if_approved",
        ),
        Index(
            "uq_payment_attempt_one_kept_approval",
            "reservation_id",
            unique=True,
            postgresql_where=text(_KEPT_APPROVAL),
            sqlite_where=text(_KEPT_APPROVAL),
        ),
        Index(
            "uq_payment_attempt_one_pending",
            "reservation_id",
            unique=True,
            postgresql_where=text(_ONE_PENDING),
            sqlite_where=text(_ONE_PENDING),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    reservation_id: Mapped[int] = mapped_column(ForeignKey("reservations.id", ondelete="RESTRICT"))
    reference: Mapped[str] = mapped_column(String(64), index=True)
    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus, name="payment_status"))
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    gateway_transaction_id: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    payment_method: Mapped[str | None] = mapped_column(String(50))
    refund_due: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
