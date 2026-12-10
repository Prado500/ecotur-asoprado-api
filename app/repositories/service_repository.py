from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.models.service import TouristService


class ServiceRepository:
    """Handles data access (SQL transactions) regarding TouristService entity."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_service(self, service: TouristService) -> TouristService:
        """Creates a TouristService and returns it with its images and windows loaded."""
        self.db.add(service)
        await self.db.commit()
        # The freshest db registry, in which all the tourist service's images are properly
        # linked to their corresponding service, is retrieved.
        stmt = (
            select(TouristService)
            .options(
                selectinload(TouristService.images),
                selectinload(TouristService.availability_windows),
            )
            .where(TouristService.id == service.id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_all_active_services(self) -> list[TouristService]:
        """Returns the active TouristService entities, with their images and windows loaded."""
        stmt = (
            select(TouristService)
            .options(
                selectinload(TouristService.images),
                selectinload(TouristService.availability_windows),
            )
            .where(TouristService.is_available == True, TouristService.deleted_at.is_(None))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_inactive_services(self) -> list[TouristService]:
        """Returns the inactive TouristService entities, with their images and windows loaded."""
        stmt = (
            select(TouristService)
            .options(
                selectinload(TouristService.images),
                selectinload(TouristService.availability_windows),
            )
            .where(TouristService.is_available == False, TouristService.deleted_at.is_(None))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_deleted_services(self) -> list[TouristService]:
        """Returns the deleted TouristService entities, with their images and windows loaded."""
        stmt = (
            select(TouristService)
            .options(
                selectinload(TouristService.images),
                selectinload(TouristService.availability_windows),
            )
            .where(TouristService.deleted_at.is_not(None))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_service_by_id(
        self, service_id: int, include_deleted: bool = False
    ) -> TouristService | None:
        """Returns a TouristService based on its id.

        If no 2nd-positional argument is given, it will bring only non-deleted tourist services.
        Otherwise, it will retrieve a package even if it was soft-deleted. Its images and its
        windows come loaded, so the update can replace them.
        """
        stmt = (
            select(TouristService)
            .options(
                selectinload(TouristService.images),
                selectinload(TouristService.availability_windows),
            )
            .where(TouristService.id == service_id)
        )
        if not include_deleted:
            stmt = stmt.where(TouristService.deleted_at.is_(None))

        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def save_service(self, service: TouristService) -> TouristService:
        """Commits changes to an existing service and refreshes relationships.

        Args:
            service (TouristService): The tracked entity whose changes are committed.

        Returns:
            TouristService: The committed row, with its images and windows loaded.

        Raises:
            NoResultFound: The row is gone. It was just committed and nothing deletes rows
                physically, so this is a broken invariant, not a business case.
            StaleDataError: The commit flushed a pending change to a row that another session had
                already deleted (the UPDATE matched no row): the same broken invariant, caught
                earlier.
        """
        await self.db.commit()
        stmt = (
            select(TouristService)
            .options(
                selectinload(TouristService.images),
                selectinload(TouristService.availability_windows),
            )
            .where(TouristService.id == service.id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()
