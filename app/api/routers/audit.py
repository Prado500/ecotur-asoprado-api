from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_audit_service, get_current_admin_user
from app.schemas.audit import AuditHistoryQuery, AuditLogResponse
from app.services.audit_service import AuditService

router = APIRouter(dependencies=[Depends(get_current_admin_user)])


@router.get("/", response_model=list[AuditLogResponse])
async def obtener_historial_auditoria(
    query: Annotated[AuditHistoryQuery, Query()],
    audit_service: AuditService = Depends(get_audit_service),
):
    """Protected Endpoint: Retrieves the global audit history.

    The router-level admin guard is the only role check on this route
    (ADR-0012, point 3); the handler needs no identity, so it injects none.
    The filters combine and the page is cut after them (ADR-0041).

    Args:
        query (AuditHistoryQuery): The filters and the page.
        audit_service (AuditService): Injected business-logic service.

    Returns:
        list[AuditLogResponse]: The matching rows, newest first.
    """
    return await audit_service.retrieve_audit_history(query)
