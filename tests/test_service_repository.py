"""
Repository test suite for ServiceRepository: save_service, and the windows a package loads.

Runs against the real repository and a real session: save_service's contract is what
it does with the row in the database, and that cannot be observed through a double.
"""

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import delete, select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.service import (
    AvailabilityMode,
    ServiceAvailabilityWindow,
    ServiceCategory,
    ServiceImage,
    TouristService,
)
from app.repositories.service_repository import ServiceRepository


@pytest.fixture
def repo(db_session: AsyncSession) -> ServiceRepository:
    """Builds the repository under test on the test's own session."""
    return ServiceRepository(db_session)


def _package(**overrides: Any) -> TouristService:
    """Builds a transient package with valid defaults, not attached to any session."""
    values: dict[str, Any] = {
        "name": "Paquete De Prueba Automatizada",
        "base_price": Decimal("50000.00"),
        "party_size": 15,
        "category": ServiceCategory.agroturismo,
        "is_available": True,
        "availability_mode": AvailabilityMode.date_ranges,
    }
    values.update(overrides)
    return TouristService(**values)


async def _persist(db_session: AsyncSession, package: TouristService) -> TouristService:
    """Commits a package and reloads its columns, leaving its images unloaded."""
    db_session.add(package)
    await db_session.commit()
    await db_session.refresh(package, attribute_names=["id", "deleted_at", "is_available"])
    return package


async def test_save_service_commits_pending_changes_and_returns_the_row(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """The pending change survives a later rollback, and the row returned is this id's of two."""
    package = await _persist(db_session, _package())
    await _persist(db_session, _package(name="Paquete Vecino De Prueba"))
    package.is_available = False

    saved = await repo.save_service(package)
    await db_session.rollback()
    await db_session.refresh(saved)

    assert saved.id == package.id
    assert saved.is_available is False


async def test_save_service_raises_when_the_row_never_existed(
    repo: ServiceRepository,
) -> None:
    """A row that was never inserted breaks the invariant, so there is nothing to return."""
    with pytest.raises(NoResultFound):
        await repo.save_service(_package(id=999_999))


async def test_save_service_raises_when_the_row_was_physically_deleted(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """A row deleted from the table before the call raises instead of returning None."""
    package = await _persist(db_session, _package())
    await db_session.execute(delete(TouristService).where(TouristService.id == package.id))
    await db_session.commit()

    with pytest.raises(NoResultFound):
        await repo.save_service(package)


async def test_save_service_returns_a_soft_deleted_row(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """A soft-deleted row still exists, so saving it returns it with its own deletion date."""
    deleted_at = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)
    package = await _persist(db_session, _package(deleted_at=deleted_at))
    await _persist(db_session, _package(name="Paquete Vecino De Prueba"))

    saved = await repo.save_service(package)

    assert saved.id == package.id
    # SQLite returns the column without its time zone.
    assert saved.deleted_at == deleted_at.replace(tzinfo=None)


async def test_save_service_returns_the_row_with_its_images_loaded(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Images read after the call need no lazy load, which would raise MissingGreenlet."""
    image_url = "https://cdn.example.test/ecotur-images/package.jpg"
    package = await _persist(db_session, _package())
    db_session.add(ServiceImage(service_id=package.id, image_url=image_url))
    await db_session.commit()

    saved = await repo.save_service(package)

    assert [image.image_url for image in saved.images] == [image_url]


# === BE-73: a package loads its availability windows with it (ADR-0027) ===
# Every read that feeds a package answer or the update loads them; a lazy load would raise
# MissingGreenlet. They come by first day, and replacing the list deletes the rows that left it.

JUNE_1 = date(2027, 6, 1)
JUNE_5 = date(2027, 6, 5)
JUNE_12 = date(2027, 6, 12)


async def _store_windows(
    db_session: AsyncSession, service_id: int, spans: list[tuple[date, date]]
) -> None:
    """Commits windows for a stored package, in the order given, without loading its list."""
    db_session.add_all(
        ServiceAvailabilityWindow(service_id=service_id, start_date=start, end_date=end)
        for start, end in spans
    )
    await db_session.commit()


def _spans(package: TouristService) -> list[tuple[date, date]]:
    """Returns the windows a package holds, as (first day, last day)."""
    return [(window.start_date, window.end_date) for window in package.availability_windows]


async def test_get_service_by_id_loads_the_windows_by_their_first_day(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Happy path: the windows come loaded and by first day, not in the order they were stored."""
    package = await _persist(db_session, _package())
    await _store_windows(db_session, package.id, [(JUNE_12, JUNE_12), (JUNE_1, JUNE_5)])

    found = await repo.get_service_by_id(package.id)

    assert found is not None
    assert _spans(found) == [(JUNE_1, JUNE_5), (JUNE_12, JUNE_12)]


async def test_get_service_by_id_loads_only_the_windows_of_that_package(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Edge case: a neighbour's windows stay with it, and a package without any loads []."""
    package = await _persist(db_session, _package())
    neighbour = await _persist(db_session, _package(name="Paquete Vecino De Prueba"))
    await _store_windows(db_session, neighbour.id, [(JUNE_1, JUNE_5)])

    found = await repo.get_service_by_id(package.id)

    assert found is not None
    assert found.availability_windows == []


async def test_get_all_active_services_loads_their_windows(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Edge case: the public catalog answers ServiceListResponse, which reads the windows."""
    package = await _persist(db_session, _package())
    await _store_windows(db_session, package.id, [(JUNE_12, JUNE_12), (JUNE_1, JUNE_5)])

    active = await repo.get_all_active_services()

    assert [_spans(row) for row in active] == [[(JUNE_1, JUNE_5), (JUNE_12, JUNE_12)]]


async def test_get_inactive_services_loads_their_windows(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Edge case: the inactive column answers ServiceListResponse too, and reads them."""
    package = await _persist(db_session, _package(is_available=False))
    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5)])

    inactive = await repo.get_inactive_services()

    assert [_spans(row) for row in inactive] == [[(JUNE_1, JUNE_5)]]


async def test_get_deleted_services_loads_their_windows(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Edge case: the recycle bin answers ServiceDetailResponse, which reads the windows."""
    deleted_at = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)
    package = await _persist(db_session, _package(deleted_at=deleted_at))
    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5)])

    deleted = await repo.get_deleted_services()

    assert [_spans(row) for row in deleted] == [[(JUNE_1, JUNE_5)]]


async def test_create_service_stores_the_windows_and_returns_them_loaded(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Happy path: windows set on a new package are inserted with it and come back loaded."""
    package = _package()
    package.availability_windows = [ServiceAvailabilityWindow(start_date=JUNE_1, end_date=JUNE_5)]

    created = await repo.create_service(package)

    assert _spans(created) == [(JUNE_1, JUNE_5)]
    window = ServiceAvailabilityWindow
    rows = await db_session.execute(select(window.service_id, window.start_date, window.end_date))
    assert [tuple(row) for row in rows] == [(created.id, JUNE_1, JUNE_5)]


async def test_create_service_returns_an_untouched_list_loaded_and_empty(
    repo: ServiceRepository,
) -> None:
    """Edge case: a package whose list was never set answers [] instead of a lazy load."""
    created = await repo.create_service(_package())

    assert created.availability_windows == []


async def test_save_service_returns_the_row_with_its_windows_loaded(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Edge case: windows stored apart from the package are loaded by the call."""
    package = await _persist(db_session, _package())
    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5)])

    saved = await repo.save_service(package)

    assert _spans(saved) == [(JUNE_1, JUNE_5)]


async def test_save_service_replaces_the_windows_and_deletes_the_rows_that_left(
    db_session: AsyncSession, repo: ServiceRepository
) -> None:
    """Happy path: a new list replaces the stored one; the rows that left it are deleted."""
    package = await _persist(db_session, _package())
    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5), (JUNE_12, JUNE_12)])
    found = await repo.get_service_by_id(package.id)
    assert found is not None
    found.availability_windows = [ServiceAvailabilityWindow(start_date=JUNE_1, end_date=JUNE_12)]

    saved = await repo.save_service(found)

    assert _spans(saved) == [(JUNE_1, JUNE_12)]
    window = ServiceAvailabilityWindow
    rows = await db_session.execute(select(window.service_id, window.start_date, window.end_date))
    assert [tuple(row) for row in rows] == [(package.id, JUNE_1, JUNE_12)]
