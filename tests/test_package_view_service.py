"""Tests of PackageViewService.record_view on the suite's database (BE-96, ADR-0044).

A view is one opening of an active package, added to the count of its day in Colombia. The rules'
clock is fixed at 15 Dec 2026, noon in Bogotá. Two notices at the same instant cannot be tried on
SQLite, whose suite has a single connection: what is checked here is that the sum is one statement
that the database does by itself. The round against PostgreSQL tries the rest.
"""

from datetime import UTC, date, datetime

import pytest
from sqlalchemy import func, select

from app.core.exceptions import NotFoundError, PackageNotActiveError
from app.models.audit import AuditLog
from app.models.service import ServiceDailyViews
from app.repositories.service_repository import ServiceRepository
from app.repositories.unit_of_work import UnitOfWork
from app.services import availability_rules
from app.services.package_view_service import PackageViewService

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TODAY = date(2026, 12, 15)


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one that says which day a view belongs to."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def view_service(db_session) -> PackageViewService:
    """The view service over the test's own session."""
    return PackageViewService(ServiceRepository(db_session), UnitOfWork(db_session))


async def _stored_views(db_session) -> list[tuple[int, date, int]]:
    """Returns every stored count as (package, day, views), by package and day.

    It reads the columns and not the entity, so a row the test's session already holds is not
    given back as it was.
    """
    rows = await db_session.execute(
        select(
            ServiceDailyViews.service_id, ServiceDailyViews.view_date, ServiceDailyViews.views
        ).order_by(ServiceDailyViews.service_id, ServiceDailyViews.view_date)
    )
    return [(service_id, day, views) for service_id, day, views in rows]


async def _store_views(db_session, service_id: int, day: date, views: int) -> None:
    """Commits the count of a package on a day, as if other notices had left it there."""
    db_session.add(ServiceDailyViews(service_id=service_id, view_date=day, views=views))
    await db_session.commit()


# ==========================================
# A VIEW THAT COUNTS
# ==========================================


async def test_the_first_view_of_a_day_stores_one_and_the_second_adds_to_it(
    db_session, view_service, persist_package
):
    """Happy path: one row for the package and the day, and each opening adds one."""
    package_id = (await persist_package()).id

    await view_service.record_view(package_id)
    after_the_first = await _stored_views(db_session)
    await view_service.record_view(package_id)

    assert after_the_first == [(package_id, TODAY, 1)]
    assert await _stored_views(db_session) == [(package_id, TODAY, 2)]


async def test_a_recorded_view_is_committed(db_session, view_service, persist_package):
    """Edge case: the service ends its transaction, so a later rollback takes nothing away."""
    package_id = (await persist_package()).id

    await view_service.record_view(package_id)
    await db_session.rollback()

    assert await _stored_views(db_session) == [(package_id, TODAY, 1)]


async def test_a_view_adds_to_the_row_another_notice_stored(
    db_session, view_service, persist_package
):
    """Edge case: the row of the day is already there, which is what the first two notices meet."""
    package_id = (await persist_package()).id
    await _store_views(db_session, package_id, TODAY, 7)

    await view_service.record_view(package_id)

    assert await _stored_views(db_session) == [(package_id, TODAY, 8)]


async def test_two_packages_opened_the_same_day_keep_their_own_count(
    db_session, view_service, persist_package
):
    """Edge case: the count is of a package and a day, not of the day alone."""
    first_id = (await persist_package(name="Cabalgata Por La Ribera")).id
    second_id = (await persist_package(name="Ruta Del Cacao")).id

    for package_id in (first_id, second_id, first_id):
        await view_service.record_view(package_id)

    assert await _stored_views(db_session) == [(first_id, TODAY, 2), (second_id, TODAY, 1)]


async def test_the_day_of_a_view_changes_at_midnight_in_colombia(
    db_session, view_service, persist_package, monkeypatch
):
    """Edge case: 04:59 and 05:00 UTC are one day in UTC and two in Colombia, with a row each."""
    package_id = (await persist_package()).id

    for instant in (
        datetime(2026, 12, 16, 4, 59, tzinfo=UTC),
        datetime(2026, 12, 16, 5, 0, tzinfo=UTC),
    ):
        monkeypatch.setattr(availability_rules, "utc_now", lambda fixed=instant: fixed)
        await view_service.record_view(package_id)

    assert await _stored_views(db_session) == [
        (package_id, date(2026, 12, 15), 1),
        (package_id, date(2026, 12, 16), 1),
    ]


async def test_a_view_leaves_no_audit_row(db_session, view_service, persist_package):
    """Edge case: opening a package changes no element, so the history says nothing of it."""
    package_id = (await persist_package()).id

    await view_service.record_view(package_id)

    assert await _stored_views(db_session) == [(package_id, TODAY, 1)]
    audited = await db_session.execute(select(func.count()).select_from(AuditLog))
    assert audited.scalar_one() == 0


# ==========================================
# HOW IT ADDS
# ==========================================


async def test_the_database_adds_the_view_in_a_single_statement(
    db_session, persist_package, sent_to_postgresql
):
    """Edge case: nothing is read first, and the new count comes from the stored one.

    A count read in Python and written back loses views when two notices arrive at once. The
    statement compiled for PostgreSQL shows who adds.
    """
    package_id = (await persist_package()).id
    sent_to_postgresql.clear()

    await ServiceRepository(db_session).add_view(package_id, TODAY)

    [statement] = sent_to_postgresql
    assert statement.startswith("INSERT INTO service_daily_views ")
    _, on_conflict = statement.split(" ON CONFLICT ")
    assert on_conflict.startswith(
        "(service_id, view_date) DO UPDATE SET views = (service_daily_views.views + "
    )


async def test_the_repository_leaves_the_commit_to_its_caller(db_session, persist_package):
    """Edge case (ADR-0030): a view added without a commit goes away with the transaction."""
    package_id = (await persist_package()).id

    await ServiceRepository(db_session).add_view(package_id, TODAY)
    before_the_rollback = await _stored_views(db_session)
    await db_session.rollback()

    assert before_the_rollback == [(package_id, TODAY, 1)]
    assert await _stored_views(db_session) == []


# ==========================================
# A VIEW THAT DOES NOT COUNT
# ==========================================


async def test_a_view_of_an_inactive_package_is_refused(db_session, view_service, persist_package):
    """Unhappy path: an inactive package is not in the catalog, and its count stays as it was."""
    package_id = (await persist_package(is_available=False)).id
    await _store_views(db_session, package_id, TODAY, 7)

    with pytest.raises(PackageNotActiveError):
        await view_service.record_view(package_id)

    assert await _stored_views(db_session) == [(package_id, TODAY, 7)]


@pytest.mark.parametrize(
    "is_available", [pytest.param(False, id="inactive"), pytest.param(True, id="still-available")]
)
async def test_a_package_in_the_recycle_bin_is_not_found(
    db_session, view_service, persist_package, is_available
):
    """Unhappy path: a deleted package is not found, whatever its availability says."""
    package_id = (await persist_package(is_available=is_available, deleted_at=NOW)).id
    await _store_views(db_session, package_id, TODAY, 7)

    with pytest.raises(NotFoundError):
        await view_service.record_view(package_id)

    assert await _stored_views(db_session) == [(package_id, TODAY, 7)]


async def test_an_unknown_package_is_not_found(db_session, view_service, persist_package):
    """Unhappy path: an id of no package is not found, and no other package gains the view."""
    package_id = (await persist_package()).id
    await _store_views(db_session, package_id, TODAY, 7)

    with pytest.raises(NotFoundError):
        await view_service.record_view(package_id + 1)

    assert await _stored_views(db_session) == [(package_id, TODAY, 7)]
