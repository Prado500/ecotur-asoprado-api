from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, Path, Query, UploadFile, status

from app.api.dependencies import (
    AdminDep,
    get_current_admin_user,
    get_package_view_service,
    get_reservation_service,
    get_service_service,
)
from app.core.storage import StagedImage
from app.schemas.message import MessageResponse
from app.schemas.reservation import AvailabilityQuery
from app.schemas.service import (
    ServiceCreate,
    ServiceDetailResponse,
    ServiceImageOutput,
    ServiceListResponse,
    ServiceMessageResponse,
    ServiceUpdate,
    ServiceUpdateResponse,
)
from app.services.package_view_service import PackageViewService
from app.services.reservation_service import ReservationService
from app.services.tourist_services_service import TouristServicesService

# -------------------------------------------------------------------
# ROUTER SEGMENTATION (RBAC at the transport boundary)
# Authorization is centralized in the router layer: admin routes inherit
# the get_current_admin_user dependency from admin_router, so handlers
# only inject the user when the service actually needs the identity
# (e.g. audit trail emission). Public routes carry no auth dependency.
# -------------------------------------------------------------------

public_router = APIRouter()
admin_router = APIRouter(dependencies=[Depends(get_current_admin_user)])

# The id in the notice of a view, bounded to its INTEGER column: PostgreSQL refuses a larger one.
_ViewedPackageId = Annotated[int, Path(gt=0, le=2**31 - 1)]

# Texts the end user reads after a change of state: the router builds the answer and the
# service returns no text (ADR-0024).
PACKAGE_ACTIVATED_MESSAGE = "El paquete ha sido activado exitosamente."
PACKAGE_DEACTIVATED_MESSAGE = "El paquete ha sido desactivado exitosamente."
PACKAGE_DELETED_MESSAGE = "Paquete movido a la papelera (Eliminado lógicamente)."
PACKAGE_RECOVERED_MESSAGE = "Paquete recuperado. Se encuentra en la sección 'Por Activar'."


# -------------------------------------------------------------------
# PUBLIC ENDPOINTS
# -------------------------------------------------------------------


@public_router.get("/", response_model=list[ServiceListResponse])
async def listar_paquetes(service_service: TouristServicesService = Depends(get_service_service)):
    """Public endpoint: Returns a list of all tourist services created which are in active state.

    Args:
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        List[ServiceListResponse]: Public catalog of active tourist packages.
    """
    return await service_service.list_active_packages()


@public_router.get("/{service_id}/disponibilidad", response_model=list[date])
async def read_availability(
    service_id: int,
    query: Annotated[AvailabilityQuery, Query()],
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> list[date]:
    """Public endpoint: the days of a range on which a package may be booked (BE-17, ADR-0031).

    The calendar of the client, asked without signing in. Only dates: no reservation and no
    tourist is shown. Days before the package's lead time or past the horizon are left out, not
    refused, so a client asks for whole months; an active package with no open day answers an
    empty list. The query writes nothing.

    Args:
        service_id (int): The package's id.
        query (AvailabilityQuery): The first and the last day asked for.
        reservation_service (ReservationService): Injected business-logic service.

    Returns:
        list[date]: The open days, by date.
    """
    return await reservation_service.available_days(service_id, query.date_from, query.date_to)


@public_router.post("/{service_id}/vistas", status_code=status.HTTP_204_NO_CONTENT)
async def record_package_view(
    service_id: _ViewedPackageId,
    package_view_service: PackageViewService = Depends(get_package_view_service),
) -> None:
    """Public endpoint: the client says that someone opened a package (BE-96, ADR-0044).

    Each notice of an active package adds one view to its count of today in Colombia. The answer
    has no content and never tells the count, which only an admin reads. No token is read: the
    client does not send the notice when the session is an admin's or a superadmin's, and one
    that arrives counts. Nothing limits how many arrive, so the count can be inflated: it
    compares packages, it proves nothing.

    Args:
        service_id (int): The package that was opened.
        package_view_service (PackageViewService): Injected business-logic service.

    Raises:
        NotFoundError: 404 if no package has that id, or it is in the recycle bin.
        PackageNotActiveError: 409 if the package is inactive.
    """
    await package_view_service.record_view(service_id)


# -------------------------------------------------------------------
# ADMIN ENDPOINTS
# -------------------------------------------------------------------


@admin_router.post(
    "/upload-images/", response_model=ServiceImageOutput, status_code=status.HTTP_200_OK
)
async def upload_images(
    service_service: TouristServicesService = Depends(get_service_service),
    images: list[UploadFile] = File(...),
):
    """Protected endpoint: Allows image uploading via service-layer delegation per tourist service.

    Images arrive as multipart/form-data binaries, which FastAPI must accept as-is to
    prevent a 422 error before the payload reaches the service layer. The transport
    reads each stream into a transport-neutral StagedImage and closes it, so the
    service layer never depends on the UploadFile contract.

    Args:
        service_service (TouristServicesService): Injected business-logic service.
        images (List[UploadFile]): Image binaries to stage in Azure Blob Storage.

    Returns:
        ServiceImageOutput: JSON representation containing a list of urls redirecting
            to images stored inside Azure Blob Storage.
    """
    staged_images: list[StagedImage] = []
    for image in images:
        staged_images.append(
            StagedImage(
                filename=image.filename or "",
                content_type=image.content_type or "",
                content=await image.read(),
            )
        )
        await image.close()

    return await service_service.image_uploader(images_files=staged_images)


@admin_router.post("/", response_model=ServiceDetailResponse, status_code=status.HTTP_201_CREATED)
async def crear_paquete(
    paquete: ServiceCreate,
    usuario_actual: AdminDep,
    service_service: TouristServicesService = Depends(get_service_service),
):
    """Protected endpoint: Delegates tourist services creation to TouristServicesService.

    The admin identity is forwarded to the service because creation is a state
    mutation that MUST emit an audit trail entry.

    Args:
        paquete (ServiceCreate): Validated payload describing the new tourist package.
        usuario_actual (User): Authenticated administrator executing the mutation.
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        ServiceDetailResponse: JSON representation of the tourist service just created.
    """
    return await service_service.create_tourist_package(
        package_data=paquete, current_user=usuario_actual
    )


@admin_router.get("/admin/inactivos", response_model=list[ServiceListResponse])
async def listar_inactivos(service_service: TouristServicesService = Depends(get_service_service)):
    """Protected Endpoint: Retrieves the collection of inactive packages.

    Serves the 'Por Activar' Kanban column for the administrative UI.
    Requires an active JWT session with an 'admin' role payload.

    Args:
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        List[ServiceListResponse]: A list of inactive package ORM entities.
    """
    return await service_service.list_inactive_packages()


@admin_router.get("/admin/eliminados", response_model=list[ServiceDetailResponse])
async def listar_eliminados(service_service: TouristServicesService = Depends(get_service_service)):
    """Protected Endpoint: Retrieves the collection of soft-deleted packages.

    Serves the 'Eliminados' Kanban column. Returns a detailed DTO structure
    including the timestamp of deletion to comply with Data Governance audits.

    Args:
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        List[ServiceDetailResponse]: A list of logically deleted package ORM entities.
    """
    return await service_service.list_deleted_packages()


@admin_router.put("/{service_id}", response_model=ServiceUpdateResponse)
async def modificar_paquete(
    service_id: int,
    update_payload: ServiceUpdate,
    usuario_actual: AdminDep,
    service_service: TouristServicesService = Depends(get_service_service),
    reservation_service: ReservationService = Depends(get_reservation_service),
) -> ServiceUpdateResponse:
    """Protected Endpoint: Modifies existing attributes of a target package.

    Expects a partial or full JSON payload. Image URL lists are handled through
    absolute replacement (destructive update). The answer also lists the live reservations
    left on dates the package no longer offers, without touching any (BE-70).

    Args:
        service_id (int): The unique identifier of the package to update.
        update_payload (ServiceUpdate): Partial DTO containing only modified fields.
        usuario_actual (User): Authenticated administrator executing the mutation.
        service_service (TouristServicesService): Injected business-logic service.
        reservation_service (ReservationService): Injected service that reads the reservations.

    Returns:
        ServiceUpdateResponse: The refreshed package and the reservations it left outside.
    """
    package = await service_service.update_package_details(
        service_id, update_payload, usuario_actual
    )
    left_outside = await reservation_service.reservations_left_outside(package)
    detail = ServiceDetailResponse.model_validate(package)
    return ServiceUpdateResponse.model_validate(
        {**dict(detail), "reservations_left_outside": left_outside}
    )


@admin_router.patch("/{service_id}/activar", response_model=MessageResponse)
async def activar_paquete(
    service_id: int,
    usuario_actual: AdminDep,
    service_service: TouristServicesService = Depends(get_service_service),
) -> dict[str, bool | str]:
    """Protected Endpoint: Triggers a state mutation transitioning a package to active.

    The package will immediately become visible in the public tourist catalog.

    Args:
        service_id (int): The unique identifier of the package to activate.
        usuario_actual (User): Authenticated administrator executing the mutation.
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        dict: Success flag and the message to show, also when the package was already active.
    """
    await service_service.toggle_package_status(service_id, True, usuario_actual)
    return {"success": True, "message": PACKAGE_ACTIVATED_MESSAGE}


@admin_router.patch("/{service_id}/desactivar", response_model=MessageResponse)
async def desactivar_paquete(
    service_id: int,
    usuario_actual: AdminDep,
    service_service: TouristServicesService = Depends(get_service_service),
) -> dict[str, bool | str]:
    """Protected Endpoint: Triggers a state mutation transitioning a package to inactive.

    The package is un-published from the public catalog but remains structurally intact.

    Args:
        service_id (int): The unique identifier of the package to deactivate.
        usuario_actual (User): Authenticated administrator executing the mutation.
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        dict: Success flag and the message to show, also when the package was already inactive.
    """
    await service_service.toggle_package_status(service_id, False, usuario_actual)
    return {"success": True, "message": PACKAGE_DEACTIVATED_MESSAGE}


@admin_router.delete("/{service_id}", response_model=ServiceMessageResponse)
async def borrar_paquete_logico(
    service_id: int,
    usuario_actual: AdminDep,
    service_service: TouristServicesService = Depends(get_service_service),
) -> dict[str, bool | str | int]:
    """Protected Endpoint: Performs a logical deletion (Soft Delete) on the target package.

    This fulfills the referential integrity constraints avoiding hard deletions.
    The package is hidden and stamped with a UTC deletion timestamp.

    Args:
        service_id (int): The unique identifier of the package to delete.
        usuario_actual (User): Authenticated administrator executing the mutation.
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        dict: Success flag, the message to show and the package identifier (UID).
    """
    await service_service.soft_delete_package(service_id, usuario_actual)
    return {"success": True, "message": PACKAGE_DELETED_MESSAGE, "UID": service_id}


@admin_router.patch("/{service_id}/recuperar", response_model=ServiceMessageResponse)
async def recuperar_paquete(
    service_id: int,
    usuario_actual: AdminDep,
    service_service: TouristServicesService = Depends(get_service_service),
) -> dict[str, bool | str | int]:
    """Protected Endpoint: Recovers a soft-deleted package.

    Resets the deletion timestamp and forces the package state to inactive
    to require manual publishing validation.

    Args:
        service_id (int): The unique identifier of the package to recover.
        usuario_actual (User): Authenticated administrator executing the mutation.
        service_service (TouristServicesService): Injected business-logic service.

    Returns:
        dict: Success flag, the message to show and the package identifier (UID).
    """
    await service_service.recover_package(service_id, usuario_actual)
    return {"success": True, "message": PACKAGE_RECOVERED_MESSAGE, "UID": service_id}


router = APIRouter()
router.include_router(public_router)
router.include_router(admin_router)
