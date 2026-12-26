from datetime import date, datetime
from typing import Any, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.audit import AuditAction
from app.schemas.reservation import PageQuery


class AuditLogBase(BaseModel):
    """Base Data Transfer Object for Audit Logs."""

    entity_name: str
    entity_id: str
    action: AuditAction
    changes: dict[str, Any] | None = None
    performed_by: str


class AuditLogCreate(AuditLogBase):
    """DTO the Service Layer uses internally to dispatch records to the Audit Repository."""

    pass


class AuditLogResponse(AuditLogBase):
    """DTO that serializes backend audit data for the frontend administrative dashboards."""

    id: int
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class AuditHistoryQuery(PageQuery):
    """What an admin sends to read the audit trail: six optional filters and a page (BE-94).

    They combine, and none is required (ADR-0041). An empty text filters nothing. No text takes
    a null character, which PostgreSQL refuses. Either day may come alone; a range that ends
    before it starts is malformed: 422, as in the reservation listing.

    Attributes:
        entity_name: The type of the element changed.
        entity_id: The exact identifier of the element changed.
        performed_by: The exact author: a cedula, or "system" when no person acted.
        action: What was done to the element.
        date_from: The first day of the changes, a day in Colombia.
        date_to: The last day of the changes, a day in Colombia.
    """

    entity_name: str | None = Field(None, pattern=r"^[^\x00]*$")
    entity_id: str | None = Field(None, pattern=r"^[^\x00]*$")
    performed_by: str | None = Field(None, max_length=50, pattern=r"^[^\x00]*$")
    action: AuditAction | None = None
    date_from: date | None = None
    date_to: date | None = None

    @model_validator(mode="after")
    def check_order(self) -> Self:
        """Rejects a range of days that ends before it starts."""
        if (
            self.date_from is not None
            and self.date_to is not None
            and self.date_to < self.date_from
        ):
            raise ValueError("El rango de fechas termina antes de empezar.")
        return self
