import enum
from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Enum, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db.database import Base


class AuditAction(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """Standardized actions for the Audit Trail."""

    CREATE = "CREATE"
    UPDATE = "UPDATE"
    SOFT_DELETE = "SOFT_DELETE"
    RECOVER = "RECOVER"
    ACTIVATE = "ACTIVATE"
    DEACTIVATE = "DEACTIVATE"


class AuditedEntity(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """Types of element the Audit Trail records: every entity_name the code writes.

    A test compares it with those writes. Whoever adds a type decides whether an admin
    sees its rows: they do unless a rule says otherwise (ADR-0041).
    """

    USER = "User"
    TOURIST_SERVICE = "TouristService"
    RESERVATION = "Reservation"
    PAYMENT_ATTEMPT = "PaymentAttempt"


class AuditLog(Base):
    """SQLAlchemy domain model for the Audit Trail ecosystem.

    changes holds, on UPDATE, {field: {"old": ..., "new": ...}} for the fields that
    changed; on CREATE, the values of the new row; on any other action, None (ADR-0021).
    """

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)

    # One of AuditedEntity
    entity_name: Mapped[str] = mapped_column(String(50), index=True)

    # String to gracefully support both INT (Service ID) and VARCHAR (Cedula)
    entity_id: Mapped[str] = mapped_column(String(50), index=True)

    action: Mapped[AuditAction] = mapped_column(Enum(AuditAction, name="audit_action_enum"))

    # UPDATE: {field: {"old", "new"}}; CREATE: the values of the new row (ADR-0021)
    changes: Mapped[dict[str, Any] | None] = mapped_column(JSON().with_variant(JSONB, "postgresql"))

    # Who acted: the cedula of the person whose request made the change, or SYSTEM_ACTOR
    # ("system", app/services/audit_service.py) when no person did, as for a reservation that
    # expired unpaid (ADR-0028)
    performed_by: Mapped[str] = mapped_column(String(50), index=True)

    timestamp: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
