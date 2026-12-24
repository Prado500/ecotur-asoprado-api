import asyncio
from collections.abc import Iterable
from datetime import UTC, datetime

from app.core.exceptions import BusinessRuleViolationError, InvalidImageUrlError, NotFoundError
from app.core.storage import AzureStorageClient, StagedImage
from app.models.audit import AuditAction
from app.models.service import (
    AvailabilityMode,
    ServiceAvailabilityWindow,
    ServiceImage,
    TouristService,
)
from app.models.user import User
from app.repositories.service_repository import ServiceRepository
from app.schemas.service import AvailabilityWindow, ServiceCreate, ServiceUpdate
from app.services.audit_service import AuditService, audit_value, changed_fields
from app.services.availability_rules import (
    Span,
    check_availability,
    check_lead_time,
    colombia_today,
)


def _spans(windows: Iterable[AvailabilityWindow | ServiceAvailabilityWindow]) -> list[Span]:
    """Returns windows, received or stored, as (first day, last day) in the order given."""
    return [(window.start_date, window.end_date) for window in windows]


def _window_rows(spans: Iterable[Span]) -> list[ServiceAvailabilityWindow]:
    """Builds the rows of a package's windows, which its delete-orphan list replaces whole."""
    return [ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in spans]


def _audited_windows(spans: Iterable[Span]) -> list[dict[str, str]]:
    """Returns windows in the JSON form an audit row stores: ISO dates, in the order given."""
    return [{"start_date": start.isoformat(), "end_date": end.isoformat()} for start, end in spans]


class TouristServicesService:
    """Encapsulates business rules and operational logic of the TouristService entity."""

    def __init__(
        self,
        service_repo: ServiceRepository,
        audit_service: AuditService,
        storage_client: AzureStorageClient,
    ):
        self.service_repo = service_repo
        self.audit_service = audit_service
        self.storage_client = storage_client

    async def create_tourist_package(
        self, package_data: ServiceCreate, current_user: User
    ) -> TouristService:
        """Creates a package, promoting its staged images to the permanent container.

        A new package only accepts blobs of the temporal container (uploaded first through
        the staging endpoint); any other URL is rejected before touching the CDN. It is born
        in the mode its creator chose, with its windows, which open no day before today in
        Colombia nor after the offer horizon (ADR-0027). A request that sends the minimum lead
        time must leave some day to book; one that does not send it is not judged (ADR-0038).
        The CREATE row records the package as stored: its saved columns, its promoted image
        URLs, in order, and its windows, by first day (ADR-0021).

        Args:
            package_data: Validated creation payload, including the image URLs and windows.
            current_user: Administrator performing the operation (audit trail).

        Returns:
            TouristService: The persisted package with its images and windows.

        Raises:
            BusinessRuleViolationError: If more than 10 images are supplied, or the mode and
                the windows break a rule of ADR-0027; checked before any image moves.
            NoBookableDayLeftError: If the request sends a minimum lead time that leaves the
                package no day to book; checked before any image moves.
            InvalidImageUrlError: If any image is not a temporal blob (checked for all of them
                before promoting any), or a temporal blob no longer exists.
            StorageUnavailableError: If the CDN fails while promoting an image.
        """
        if len(package_data.image_urls) > 10:
            raise BusinessRuleViolationError(
                detail="El número de imágenes a subir excede el límite permitido por paquete (10). "
            )

        windows = _spans(package_data.availability_windows)
        today = colombia_today()
        check_availability(package_data.availability_mode, [], windows, today)
        if "min_lead_days" in package_data.model_fields_set:
            check_lead_time(
                package_data.availability_mode, windows, today, package_data.min_lead_days
            )

        tourist_service_data = package_data.model_dump(
            exclude={"image_urls", "availability_windows"}
        )
        new_tourist_service = TouristService(**tourist_service_data)
        new_tourist_service.availability_windows = _window_rows(windows)

        raw_urls = [str(url) for url in package_data.image_urls]
        if not all(self.storage_client.is_temporal_url(raw) for raw in raw_urls):
            raise InvalidImageUrlError(
                detail="La imagen debe subirse primero por /servicios/upload-images/."
            )

        for idx, raw_url in enumerate(raw_urls):
            persistent_url = await self.storage_client.promote_to_permanent(raw_url)

            nueva_imagen = ServiceImage(image_url=persistent_url, is_primary=(idx == 0))
            new_tourist_service.images.append(nueva_imagen)

        saved = await self.service_repo.create_service(new_tourist_service)

        stored = {field: audit_value(getattr(saved, field)) for field in tourist_service_data}
        stored["image_urls"] = [image.image_url for image in saved.images]
        stored["availability_windows"] = _audited_windows(_spans(saved.availability_windows))
        await self.audit_service.log_transaction(
            entity_name="TouristService",
            entity_id=str(saved.id),
            action=AuditAction.CREATE,
            performed_by=current_user.cedula,
            changes=stored,
        )

        return saved

    async def list_active_packages(self) -> list[TouristService]:
        return await self.service_repo.get_all_active_services()

    async def list_inactive_packages(self) -> list[TouristService]:
        """Retrieves all packages that are present but hidden from the public catalog.

        These packages belong to the 'Por Activar' Kanban column. They have been
        created and are deactivated, but not logically deleted.

        Returns:
            List[TouristService]: A list of inactive package ORM entities.
        """
        return await self.service_repo.get_inactive_services()

    async def list_deleted_packages(self) -> list[TouristService]:
        """Retrieves all soft-deleted tourist packages (Recycle Bin equivalent).

        These packages belong to the 'Eliminados' Kanban column and are kept
        strictly for historical referential integrity and potential recovery.

        Returns:
            List[TouristService]: A list of logically deleted package ORM entities.
        """
        return await self.service_repo.get_deleted_services()

    async def toggle_package_status(
        self, service_id: int, is_available: bool, current_user: User
    ) -> None:
        """Mutates the public availability state of a specific non-soft-deleted package.

        Transitions a package between the 'Por Activar' and 'Activos' columns.
        Activating an active package or deactivating an inactive one changes nothing
        and writes no audit row (ADR-0021). A package whose mode and windows do not go
        together (only SQL leaves one) is not activated, active or not; deactivating checks
        nothing, so such a package can always be withdrawn (ADR-0027).

        Args:
            service_id (int): The unique identifier of the package.
            is_available (bool): Target availability (True for active, False for inactive).
            current_user (User): The administrator executing the mutation.

        Raises:
            NotFoundError: If the package does not exist or is deleted.
            BusinessRuleViolationError: If activating a package in date_ranges without
                windows or in always with windows; nothing changes.
        """
        service = await self.service_repo.get_service_by_id(service_id)

        if not service:
            raise NotFoundError(detail="Paquete no encontrado.")

        if is_available:
            # Activating opens no day: the stored windows are also the requested ones, so
            # only the rule of the mode and the windows can refuse it.
            windows = _spans(service.availability_windows)
            check_availability(service.availability_mode, windows, windows, colombia_today())

        if service.is_available != is_available:
            service.is_available = is_available
            await self.service_repo.save_service(service)

            action = AuditAction.ACTIVATE if is_available else AuditAction.DEACTIVATE
            await self.audit_service.log_transaction(
                entity_name="TouristService",
                entity_id=str(service_id),
                action=action,
                performed_by=current_user.cedula,
            )

    async def soft_delete_package(self, service_id: int, current_user: User) -> None:
        """Executes a soft deletion on a package to preserve its financial historical footprint.

        Transitions the package to the 'Eliminados' column by stamping the UTC timestamp
        and forcefully setting its availability to False to unpublish it instantly.

        Args:
            service_id (int): The unique identifier of the package to delete.
            current_user (User): The administrator executing the deletion.

        Raises:
            NotFoundError: If the package is already deleted or doesn't exist.
        """
        service = await self.service_repo.get_service_by_id(service_id)

        if not service:
            raise NotFoundError(detail="Paquete no encontrado.")

        # State Mutation Flow
        service.deleted_at = datetime.now(UTC)
        service.is_available = False

        await self.service_repo.save_service(service)
        await self.audit_service.log_transaction(
            entity_name="TouristService",
            entity_id=str(service_id),
            action=AuditAction.SOFT_DELETE,
            performed_by=current_user.cedula,
        )

    async def recover_package(self, service_id: int, current_user: User) -> None:
        """Restores a soft-deleted package back to the operational workflow.

        As a business rule, recovered packages strictly transition to the 'Por Activar'
        column (`is_available = False`) to prevent accidental public exposure without review.

        Args:
            service_id (int): The unique identifier of the deleted package.
            current_user (User): The administrator performing the recovery.

        Raises:
            BusinessRuleViolationError: If the package was not actually deleted.
        """
        # Override the default repository scope to include soft-deleted records
        service = await self.service_repo.get_service_by_id(service_id, include_deleted=True)

        if not service or service.deleted_at is None:
            raise BusinessRuleViolationError(
                detail="El paquete no está en la papelera ('Eliminados')."
            )

        # Architectural Rule: Prevent automatic publishing upon recovery
        service.deleted_at = None
        service.is_available = False

        await self.service_repo.save_service(service)

        await self.audit_service.log_transaction(
            entity_name="TouristService",
            entity_id=str(service_id),
            action=AuditAction.RECOVER,
            performed_by=current_user.cedula,
        )

    async def image_uploader(self, images_files: list[StagedImage]) -> dict:
        """Uploads images asynchronously to the Azure CDN.

        Args:
            images_files (List[StagedImage]): List of staged images to be uploaded.

        Returns:
            dict: a ServiceImageOutput compliant dictionary with the urls of the uploaded blobs.

        Raises:
            BusinessRuleViolationError: If more than 10 images are staged in a single request.
            UnsupportedMediaTypeError: If a staged file is not an image.
            StorageUnavailableError: If the Azure CDN is unavailable while uploading.
        """
        if len(images_files) > 10:
            raise BusinessRuleViolationError(
                detail="El número de imágenes a subir excede el límite permitido por paquete (10). "
            )

        blob_urls: list[str] = []
        for image_chunk in images_files:
            fresh_url = await self.storage_client.upload_image(image_chunk)
            blob_urls.append(fresh_url)

        return {"image_urls": blob_urls}

    async def update_package_details(
        self, service_id: int, update_data: ServiceUpdate, current_user: User
    ) -> TouristService:
        """Applies a partial or complete scalar update to an existing package.

        Implements SQLAlchemy's 'delete-orphan' cascade by clearing the image
        relationship array and re-instantiating it, ensuring absolute sync
        with the incoming payload.
        Only the fields whose value changes are audited, as old and new values; the
        images count as the ordered list of stored URLs, with the promoted ones as new.
        A request that changes nothing writes no audit row (ADR-0021).
        Every request is checked first, before any change or CDN call, whether or not it names
        the mode or the windows: the package keeps a mode and windows that go together, and the
        request opens no day before today nor after the offer horizon, while a window that
        already started can be sent again or shortened (ADR-0027). The windows sent replace the
        stored ones, and a request that names always deletes them; any other request keeps the
        stored ones, so a package in always with windows (only SQL leaves one) takes no update
        that does not remove them or switch it to date_ranges. They are audited whole, old and
        new, by first day, and the same windows in another order are no change.
        A request that changes the minimum lead time must leave some day to book, with the mode
        and windows the package will keep; resending the stored value is not judged (ADR-0038).

        Args:
            service_id (int): The target package ID.
            update_data (ServiceUpdate): Partial DTO containing only modified fields.
            current_user (User): The administrator executing the update.

        Returns:
            TouristService: The refreshed ORM instance after the database commit.

        Raises:
            NotFoundError: If the target package is unavailable.
            BusinessRuleViolationError: If more than 10 images are supplied, or the mode and
                the windows break a rule of ADR-0027.
            NoBookableDayLeftError: If the request changes the minimum lead time to one that
                leaves the package no day to book; raised before any change or CDN call.
            InvalidImageUrlError: If an image is neither a temporal nor a permanent CDN blob;
                raised before any blob is deleted or copied.
            StorageUnavailableError: If the CDN fails while deleting or promoting images.
        """
        service = await self.service_repo.get_service_by_id(service_id)

        if not service:
            raise NotFoundError(
                detail="Paquete no encontrado. Está deshabilitado (deleted_at != None) o no exíste."
            )

        # 0. Availability: the mode, windows and lead time the package will keep, checked first
        stored_windows = _spans(service.availability_windows)
        windows = stored_windows
        mode = (
            service.availability_mode
            if update_data.availability_mode is None
            else update_data.availability_mode
        )
        if update_data.availability_windows is not None:
            windows = _spans(update_data.availability_windows)
        elif update_data.availability_mode is AvailabilityMode.always:
            windows = []
        today = colombia_today()
        check_availability(mode, stored_windows, windows, today)
        new_lead_days = update_data.min_lead_days
        if new_lead_days is not None and new_lead_days != service.min_lead_days:
            check_lead_time(mode, windows, today, new_lead_days)

        # 1. Update primitive fields (Scalar Mutation), once what changes is read
        update_dict = update_data.model_dump(
            exclude_unset=True, exclude={"image_urls", "availability_windows"}
        )
        changes = changed_fields(service, update_dict)
        for key, value in update_dict.items():
            setattr(service, key, value)

        # 1.1 A different list of windows replaces the stored one, rows included
        if windows != stored_windows:
            service.availability_windows = _window_rows(windows)
            changes["availability_windows"] = {
                "old": _audited_windows(stored_windows),
                "new": _audited_windows(windows),
            }

        # 2. Update relational fields (Destruction and Re-creation paradigm)
        if update_data.image_urls is not None:
            # 2.1 Verify that there is room for those new images and throw exception if not.
            if len(update_data.image_urls) > 10:
                raise BusinessRuleViolationError(
                    detail=(
                        "El número de imágenes a subir excede el límite permitido "
                        "por paquete (10). "
                    )
                )

            # 2.2 Classify every URL before any side effect: temporal -> promote,
            # permanent -> keep, anything else is rejected without touching the CDN.
            raw_urls = [str(url) for url in update_data.image_urls]
            unknown_urls = [
                raw
                for raw in raw_urls
                if not self.storage_client.is_temporal_url(raw)
                and not self.storage_client.is_permanent_url(raw)
            ]
            if unknown_urls:
                raise InvalidImageUrlError(
                    detail="Las imágenes deben provenir del CDN de la plataforma."
                )

            # 2.3 Set up image comparison basis and delete removed images (if there's any)
            old_urls = [image.image_url for image in service.images]
            old_images_urls = {str(img.image_url) for img in service.images}
            urls_to_delete = old_images_urls - set(raw_urls)

            if urls_to_delete:
                delete_ops = [self.storage_client.delete_image(url) for url in urls_to_delete]
                await asyncio.gather(*delete_ops)

            # 2.4 Clearing triggers Alembic's cascade deletion of old images
            service.images.clear()

            # 2.5 Promote temporal URLs concurrently; permanent ones are kept as they are
            async def resolve_url(url: str) -> str:
                if self.storage_client.is_temporal_url(url):
                    return await self.storage_client.promote_to_permanent(url)
                return url

            # 2.6 Execute image resolution coroutines and retrieve definitive image urls
            definitive_urls = await asyncio.gather(*[resolve_url(url) for url in raw_urls])

            # 2.7 Append each definitive image url to the edited service
            for idx, url in enumerate(definitive_urls):
                nueva_imagen = ServiceImage(image_url=str(url), is_primary=(idx == 0))
                service.images.append(nueva_imagen)

            # 2.8 The images change when the ordered list of stored URLs does
            if definitive_urls != old_urls:
                changes["image_urls"] = {"old": old_urls, "new": definitive_urls}

        # 3. Register what changed on the audit table
        if changes:
            await self.audit_service.log_transaction(
                entity_name="TouristService",
                entity_id=str(service_id),
                action=AuditAction.UPDATE,
                performed_by=current_user.cedula,
                changes=changes,
            )

        return await self.service_repo.save_service(service)
