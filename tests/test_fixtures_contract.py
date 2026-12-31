"""Contract tests for the shared doubles and sessions of tests/conftest.py."""

from decimal import Decimal
from typing import Any

import pytest
from fastapi_mail import FastMail
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_storage_client
from app.api.routers import user as user_router
from app.core import email as email_module
from app.core.email import send_verification_email as real_send_verification_email
from app.core.storage import AzureStorageClient
from app.db.database import get_db
from app.main import app
from app.models.service import AvailabilityMode, ServiceImage, TouristService
from app.models.user import User

CDN_PREFIX = "https://ecoturasopradocdn2026.blob.core.windows.net/"
TEMP = f"{CDN_PREFIX}temp-ecotur-images/a.jpg"
PERM = f"{CDN_PREFIX}ecotur-images/a.jpg"


def test_storage_double_is_specced_on_the_adapter():
    """The global storage double is an instance of the real adapter class."""
    double = app.dependency_overrides[get_storage_client]()

    assert isinstance(double, AzureStorageClient)


def test_storage_double_rejects_unknown_attribute():
    """A method the adapter does not define does not exist on the double."""
    double = app.dependency_overrides[get_storage_client]()

    assert not hasattr(double, "upload_images")


async def test_storage_double_rejects_a_call_off_the_adapter_signature():
    """Awaiting an adapter method with the wrong arguments raises TypeError."""
    double = app.dependency_overrides[get_storage_client]()

    with pytest.raises(TypeError):
        await double.upload_image()


async def test_storage_double_mirrors_the_cdn_url_rules():
    """The double promotes temporary URLs and classifies them like the adapter."""
    double = app.dependency_overrides[get_storage_client]()

    assert await double.promote_to_permanent(TEMP) == PERM
    assert double.is_temporal_url(TEMP) is True
    assert double.is_permanent_url(TEMP) is False
    assert double.is_permanent_url(PERM) is True
    double.promote_to_permanent.assert_awaited_once_with(TEMP)


async def test_email_dispatch_double_is_autouse_and_autospecced(mock_send_email: Any):
    """The router's email dispatch is the autouse double, and it keeps the real signature."""
    double: Any = user_router.send_verification_email
    assert double is mock_send_email

    with pytest.raises(TypeError):
        await double(recipient="x")

    double.assert_not_called()


def test_email_dispatch_is_patched_without_requesting_the_fixture():
    """The autouse email double is active in a test that does not request it."""
    assert user_router.send_verification_email is not real_send_verification_email


async def test_smtp_client_double_is_autouse_and_autospecced(send_message: Any):
    """The SMTP client's send_message is the autouse double, and it keeps the real signature."""
    double: Any = email_module.fast_mail.send_message
    assert double is send_message

    with pytest.raises(TypeError):
        await double(recipient="x")

    double.assert_not_called()


def test_smtp_client_is_doubled_without_requesting_the_fixture():
    """In a test that requests no double, the SMTP client is still the suite's (BE-110)."""
    send_message: Any = email_module.fast_mail.send_message

    assert getattr(send_message, "__func__", None) is not FastMail.send_message


async def test_each_request_gets_its_own_session(client, db_session):
    """Each request receives a fresh app session, never the test's own session."""
    first_request = app.dependency_overrides[get_db]()
    second_request = app.dependency_overrides[get_db]()

    first_session = await anext(first_request)
    second_session = await anext(second_request)
    await second_request.aclose()
    await first_request.aclose()

    assert first_session is not db_session
    assert second_session is not first_session


async def test_app_flush_without_commit_is_invisible_to_the_test(client, db_session, make_user):
    """A row the app flushes but never commits is gone once its session closes."""
    request = app.dependency_overrides[get_db]()
    app_session = await anext(request)

    app_session.add(make_user())
    await app_session.flush()
    await request.aclose()

    count = await db_session.scalar(select(func.count()).select_from(User))
    assert count == 0


async def test_app_commit_is_visible_to_the_test(client, db_session, make_user):
    """A row the app commits is visible to the test's session."""
    user = make_user()
    request = app.dependency_overrides[get_db]()
    app_session = await anext(request)

    app_session.add(user)
    await app_session.commit()
    await request.aclose()

    result = await db_session.execute(select(User).where(User.cedula == user.cedula))
    rows = result.scalars().all()
    assert [row.email for row in rows] == [user.email]


# === BE-19: the suite's SQLite enforces foreign keys, as PostgreSQL does ===


def _package() -> TouristService:
    """Builds a transient package with valid values, not attached to any session."""
    return TouristService(
        name="Paquete De Prueba Automatizada",
        base_price=Decimal("50000.00"),
        party_size=15,
        availability_mode=AvailabilityMode.date_ranges,
    )


async def _image_count(db_session: AsyncSession) -> int:
    """Counts the rows of service_images as the test's session sees them."""
    result = await db_session.execute(select(func.count()).select_from(ServiceImage))
    return result.scalar_one()


async def test_be19_an_image_of_a_stored_package_is_accepted(db_session):
    """Happy path: a row whose foreign key points at a stored package is stored."""
    package = _package()
    db_session.add(package)
    await db_session.commit()

    db_session.add(ServiceImage(service_id=package.id, image_url=PERM))
    await db_session.commit()

    assert await _image_count(db_session) == 1


async def test_be19_the_test_session_refuses_an_image_of_a_missing_package(db_session):
    """Unhappy path: the test's own session rejects a key that points at no row."""
    db_session.add(ServiceImage(service_id=999, image_url=PERM))

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()
    assert await _image_count(db_session) == 0


async def test_be19_an_app_session_refuses_an_image_of_a_missing_package(client, db_session):
    """Unhappy path: the session a request receives rejects it too (ADR-0011)."""
    request = app.dependency_overrides[get_db]()
    app_session = await anext(request)
    app_session.add(ServiceImage(service_id=999, image_url=PERM))

    with pytest.raises(IntegrityError):
        await app_session.commit()

    await request.aclose()
    assert await _image_count(db_session) == 0


async def test_be19_deleting_a_package_row_deletes_its_images_in_the_database(db_session):
    """Edge case: ON DELETE CASCADE runs in the database, with no ORM cascade involved."""
    package = _package()
    db_session.add(package)
    await db_session.commit()
    db_session.add(ServiceImage(service_id=package.id, image_url=PERM))
    await db_session.commit()

    await db_session.execute(delete(TouristService).where(TouristService.id == package.id))
    await db_session.commit()

    assert await _image_count(db_session) == 0
