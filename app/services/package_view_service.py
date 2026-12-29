"""Views of a package: each opening adds one to the count of its day (BE-96, ADR-0044)."""

from app.core.exceptions import NotFoundError, PackageNotActiveError
from app.repositories.service_repository import ServiceRepository
from app.repositories.unit_of_work import UnitOfWork
from app.services import availability_rules


class PackageViewService:
    """Business rule of a package view: which openings count, and on which day.

    It is apart from TouristServicesService, which needs the image storage to be built: a view
    has nothing to do with it. It records nothing about who looked, and leaves no audit row.

    Attributes:
        service_repo: Data access for packages and for their views.
        unit_of_work: Ends the transaction of the same session.
    """

    def __init__(self, service_repo: ServiceRepository, unit_of_work: UnitOfWork) -> None:
        self.service_repo = service_repo
        self.unit_of_work = unit_of_work

    async def record_view(self, service_id: int) -> None:
        """Adds one view to an active package, on today's date in Colombia, and stores it.

        The package is not locked between the check and the sum: if an admin deactivates it in
        that instant, the view counts. It is a statistic, not money.

        Args:
            service_id: The package that was opened.

        Raises:
            NotFoundError: If no package has that id, or it is in the recycle bin.
            PackageNotActiveError: If the package is inactive.
        """
        package = await self.service_repo.get_service_by_id(service_id)
        if package is None:
            raise NotFoundError(detail="Paquete no encontrado.")
        if not package.is_available:
            raise PackageNotActiveError(detail="El paquete no está activo.")

        await self.service_repo.add_view(service_id, availability_rules.colombia_today())
        await self.unit_of_work.commit()
