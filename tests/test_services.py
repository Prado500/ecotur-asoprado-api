"""
Integration test suite for the TouristService administrative operations.

This module validates the Kanban column data retrievals and state mutations,
ensuring strict adherence to Data Governance policies (Soft Deletions) and
Role-Based Access Control (RBAC).
"""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from unittest.mock import create_autospec

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.api.dependencies import get_storage_client
from app.api.routers import service as service_router
from app.core.exceptions import (
    InvalidImageUrlError,
    StorageUnavailableError,
    UnsupportedMediaTypeError,
)
from app.core.storage import AzureStorageClient, StagedImage
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.service import AvailabilityMode, ServiceCategory, ServiceImage, TouristService
from app.models.user import UserRole
from app.schemas.service import ServiceCreate, ServiceUpdate

# ==========================================
# TEST FIXTURES (Context Setup)
# ==========================================


@pytest.fixture
async def admin_headers(persist_user, make_auth_headers) -> dict:
    """Authorization headers of a persisted admin built with the central factories."""
    admin = await persist_user(role=UserRole.admin)
    headers: dict = make_auth_headers(admin)
    return headers


@pytest.fixture
async def test_package(db_session) -> TouristService:
    """
    Seeds a standard, active tourist package into the test database.

    It is in always, so an update leaves it valid without windows (ADR-0027).

    Args:
        db_session: The active SQLAlchemy asynchronous test session.

    Returns:
        TouristService: The persisted ORM entity instance.
    """
    service = TouristService(
        name="Paquete De Prueba Automatizada",
        description=(
            "Una descripción detallada y extensa para pasar los validadores estrictos "
            "de Pydantic sin problemas."
        ),
        category=ServiceCategory.agroturismo,
        base_price=50000.00,
        party_size=15,
        is_available=True,
        availability_mode=AvailabilityMode.always,
    )
    db_session.add(service)
    await db_session.commit()
    await db_session.refresh(service)
    return service


# ==========================================
# TEST CASES
# ==========================================


async def test_deactivate_and_activate_package(client, admin_headers, test_package, db_session):
    """
    Validates the boolean toggling mechanism for public availability.

    Asserts that the PATCH endpoints correctly transition the package
    between 'Active' and 'Inactive' states without altering other fields.
    """
    # 1. ACT: Trigger deactivation (Move to 'Por Activar')
    deactivate_response = await client.patch(
        f"/servicios/{test_package.id}/desactivar", headers=admin_headers
    )
    assert deactivate_response.status_code == 200

    # 2. ASSERT: Verify database mutation
    await db_session.refresh(test_package)
    assert test_package.is_available is False

    # 3. ACT: Trigger activation (Move back to 'Activos')
    activate_response = await client.patch(
        f"/servicios/{test_package.id}/activar", headers=admin_headers
    )
    assert activate_response.status_code == 200

    # 4. ASSERT: Verify database restoration
    await db_session.refresh(test_package)
    assert test_package.is_available is True


async def test_soft_delete_and_recover(client, admin_headers, test_package, db_session):
    """
    Validates the logical deletion flow and the business recovery rules.

    Asserts that deletions stamp a UTC timestamp and that recoveries
    strictly force the package into an inactive state to prevent
    unauthorized public exposure.
    """
    # 1. ACT: Perform logical deletion
    delete_response = await client.delete(f"/servicios/{test_package.id}", headers=admin_headers)
    assert delete_response.status_code == 200

    # 2. ASSERT: Verify the soft deletion state
    await db_session.refresh(test_package)
    assert test_package.deleted_at is not None
    assert test_package.is_available is False

    # 3. ACT: Perform recovery
    recover_response = await client.patch(
        f"/servicios/{test_package.id}/recuperar", headers=admin_headers
    )
    assert recover_response.status_code == 200

    # 4. ASSERT: Verify recovery business rules (Timestamp cleared, MUST remain inactive)
    await db_session.refresh(test_package)
    assert test_package.deleted_at is None
    assert test_package.is_available is False


async def test_update_package_details(client, admin_headers, test_package, db_session):
    """
    Validates deep updates on an existing package entity.

    Asserts that scalar properties (like name and capacity) are updated properly
    and that relational arrays (images) can be overwritten safely.
    """
    update_payload: dict[str, Any] = {
        "name": "Paquete Modificado Exitosamente",
        "party_size": 25,
        "image_urls": [
            "https://ecoturasopradocdn2026.blob.core.windows.net/ecotur-images/ejemplo.jpg"
        ],
    }

    # 1. ACT: Submit partial update payload
    update_response = await client.put(
        f"/servicios/{test_package.id}", json=update_payload, headers=admin_headers
    )

    # 2. ASSERT: Verify HTTP response format
    assert update_response.status_code == 200
    response_data = update_response.json()
    assert response_data["name"] == update_payload["name"]
    assert response_data["party_size"] == update_payload["party_size"]
    assert len(response_data["images"]) == 1
    assert response_data["images"][0]["image_url"] == update_payload["image_urls"][0]

    # 3. ASSERT: Verify database persistence
    await db_session.refresh(test_package)
    assert test_package.name == "Paquete Modificado Exitosamente"
    assert test_package.party_size == 25


async def test_upload_images_staging_endpoint(client, admin_headers):
    """
    Validates the ephemeral CDN staging endpoint.
    Asserts that multipart/form-data binaries are correctly ingested and
    translated into a JSON payload containing the temporal URLs.
    """
    fake_file = ("images", ("test_image.jpg", b"fake_binary_payload", "image/jpeg"))

    response = await client.post(
        "/servicios/upload-images/", files=[fake_file], headers=admin_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert "image_urls" in data
    assert len(data["image_urls"]) == 1
    assert "temp-ecotur-images" in data["image_urls"][0]


async def test_upload_images_ceiling_limit_rejection(client, admin_headers):
    """
    Validates the fail-fast ceiling gate on the staging endpoint.
    Asserts that 11 multipart images are rejected with 400 before any
    Azure Blob Storage I/O is attempted.
    """
    files = [("images", (f"image_{i}.jpg", b"payload", "image/jpeg")) for i in range(11)]

    response = await client.post("/servicios/upload-images/", files=files, headers=admin_headers)

    assert response.status_code == 400
    assert "detail" in response.json()

    storage_mock = app.dependency_overrides[get_storage_client]()
    storage_mock.upload_image.assert_not_awaited()


async def test_upload_images_storage_outage_returns_503(client, admin_headers):
    """
    Validates the CDN outage translation to 503 Service Unavailable.
    Asserts the storage client was invoked exactly once with a well-formed
    StagedImage built by the transport layer from the multipart binary.
    """
    failing_client = create_autospec(AzureStorageClient, instance=True)
    failing_client.upload_image.side_effect = StorageUnavailableError("cdn outage")
    app.dependency_overrides[get_storage_client] = lambda: failing_client

    fake_file = ("images", ("test_image.jpg", b"fake_binary_payload", "image/jpeg"))
    response = await client.post(
        "/servicios/upload-images/", files=[fake_file], headers=admin_headers
    )

    assert response.status_code == 503
    assert "detail" in response.json()

    failing_client.upload_image.assert_awaited_once_with(
        StagedImage("test_image.jpg", "image/jpeg", b"fake_binary_payload")
    )
    staged = failing_client.upload_image.call_args.args[0]
    assert isinstance(staged, StagedImage)


async def test_toggle_nonexistent_package_returns_404(client, admin_headers):
    """Unhappy path: activating a package that does not exist yields 404, not a mutation."""
    response = await client.patch("/servicios/999999/activar", headers=admin_headers)

    assert response.status_code == 404
    assert "detail" in response.json()


async def test_soft_delete_nonexistent_package_returns_404(client, admin_headers):
    """Unhappy path: soft-deleting a package that does not exist yields 404."""
    response = await client.delete("/servicios/999999", headers=admin_headers)

    assert response.status_code == 404
    assert "detail" in response.json()


async def test_update_nonexistent_package_returns_404(client, admin_headers):
    """Unhappy path: updating a package that does not exist yields 404."""
    payload = {"name": "Un Paquete Que No Existe En La Base"}

    response = await client.put("/servicios/999999", json=payload, headers=admin_headers)

    assert response.status_code == 404
    assert "detail" in response.json()


async def test_recover_package_not_in_trash_returns_400(client, admin_headers, test_package):
    """Edge case: recovering a package that was never soft-deleted is a 400 rule violation."""
    response = await client.patch(f"/servicios/{test_package.id}/recuperar", headers=admin_headers)

    assert response.status_code == 400
    assert "detail" in response.json()


async def test_recover_nonexistent_package_returns_400(client, admin_headers):
    """Edge case: recovering a package that does not exist is a 400 rule violation."""
    response = await client.patch("/servicios/999999/recuperar", headers=admin_headers)

    assert response.status_code == 400
    assert "detail" in response.json()


async def test_update_package_image_ceiling_limit_rejection(client, admin_headers, test_package):
    """
    Validates the Fail-Fast mechanism preventing database and CDN bloat.
    Asserts that payloads exceeding the 10-image limit are intercepted and rejected
    prior to any Azure Blob Storage I/O execution.
    """
    # Forge a malicious payload with 11 images
    malicious_payload = {
        "image_urls": [
            f"https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/{i}.jpg"
            for i in range(11)
        ]
    }

    response = await client.put(
        f"/servicios/{test_package.id}", json=malicious_payload, headers=admin_headers
    )

    assert response.status_code == 422
    assert "image_urls" in response.text


async def test_update_package_concurrent_reconciliation(
    client, admin_headers, test_package, db_session
):
    """
    Validates the concurrent CDN reconciliation pattern (Constructive and Destructive).

    Phase 1: Submits temporal URLs and asserts they are promoted to permanent URLs.
    Phase 2: Submits a differential payload, asserting that missing URLs trigger the
             deletion workflow and new temporal URLs are appended cleanly.
    """
    # --- PHASE 1: Constructive Promotion ---
    initial_payload = {
        "image_urls": [
            "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/cover.jpg",
            "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/gallery1.jpg",
        ]
    }

    res1 = await client.put(
        f"/servicios/{test_package.id}", json=initial_payload, headers=admin_headers
    )
    assert res1.status_code == 200

    images_phase_1 = res1.json()["images"]
    assert len(images_phase_1) == 2
    assert images_phase_1[0]["is_primary"] is True
    assert images_phase_1[1]["is_primary"] is False
    # Assert wrapper correctly promoted the URLs (mock removed 'temp-')
    assert "temp-" not in images_phase_1[0]["image_url"]

    # --- PHASE 2: Destructive Pruning & State Reconstruction ---
    # We drop 'gallery1.jpg', keep 'cover.jpg' (now permanent), and add a new temporal image
    second_payload = {
        "image_urls": [
            images_phase_1[0]["image_url"],  # Pre-existing permanent URL
            "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/new_gallery.jpg",
        ]
    }

    res2 = await client.put(
        f"/servicios/{test_package.id}", json=second_payload, headers=admin_headers
    )
    assert res2.status_code == 200

    images_phase_2 = res2.json()["images"]
    assert len(images_phase_2) == 2

    # The first image must remain entirely untouched (idempotency)
    assert images_phase_2[0]["image_url"] == images_phase_1[0]["image_url"]
    # The new image must have been promoted
    assert "temp-" not in images_phase_2[1]["image_url"]


# ==========================================
# POST /servicios/ — image URL classification (BE-01, phase C)
# ==========================================

TEMP_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/cover.jpg"
PERMANENT_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/ecotur-images/cover.jpg"


def _create_payload(image_urls: list[str]) -> dict:
    """Builds a valid ServiceCreate body carrying the given image URLs."""
    return {
        "name": "Paquete De Imagenes Validadas",
        "category": "otro",
        "description": "Cuerpo valido para probar la clasificacion de URLs de imagen.",
        "base_price": 50000,
        "party_size": 10,
        "is_available": True,
        "image_urls": image_urls,
        "availability_mode": "always",
    }


@pytest.fixture
def storage_double():
    """Autospecced storage client injected through dependency_overrides.

    is_temporal_url defaults to True; each test overrides what it needs.
    """
    double = create_autospec(AzureStorageClient, instance=True)
    double.is_temporal_url.return_value = True
    double.is_permanent_url.return_value = False
    app.dependency_overrides[get_storage_client] = lambda: double
    return double


async def _assert_nothing_persisted(db_session) -> None:
    """Asserts the failed request left neither a package nor an audit row behind."""
    packages = (await db_session.execute(select(TouristService))).scalars().all()
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert packages == []
    assert audits == []


async def test_create_package_rejects_foreign_url(
    client, admin_headers, storage_double, db_session
):
    """Unhappy path: a URL foreign to the CDN is a 400 before touching storage."""
    storage_double.is_temporal_url.return_value = False

    response = await client.post(
        "/servicios/",
        json=_create_payload(["https://evil.example/temp-ecotur-images/x.jpg"]),
        headers=admin_headers,
    )

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    storage_double.is_temporal_url.assert_called_once_with(
        "https://evil.example/temp-ecotur-images/x.jpg"
    )
    storage_double.promote_to_permanent.assert_not_awaited()
    await _assert_nothing_persisted(db_session)


async def test_create_package_rejects_permanent_url(
    client, admin_headers, storage_double, db_session
):
    """Edge case: creating only accepts temporal blobs; a permanent URL is a 400."""
    storage_double.is_temporal_url.return_value = False
    storage_double.is_permanent_url.return_value = True

    response = await client.post(
        "/servicios/", json=_create_payload([PERMANENT_URL]), headers=admin_headers
    )

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    storage_double.promote_to_permanent.assert_not_awaited()
    await _assert_nothing_persisted(db_session)


async def test_create_package_missing_temporal_blob_returns_400(
    client, admin_headers, storage_double, db_session
):
    """Unhappy path: the adapter reports a missing source blob as a 400."""
    storage_double.promote_to_permanent.side_effect = InvalidImageUrlError("missing")

    response = await client.post(
        "/servicios/", json=_create_payload([TEMP_URL]), headers=admin_headers
    )

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    storage_double.promote_to_permanent.assert_awaited_once_with(TEMP_URL)
    await _assert_nothing_persisted(db_session)


async def test_create_package_promotion_outage_returns_503(
    client, admin_headers, storage_double, db_session
):
    """Unhappy path: an Azure outage during promotion is a 503 and persists nothing."""
    storage_double.promote_to_permanent.side_effect = StorageUnavailableError("copy")

    response = await client.post(
        "/servicios/", json=_create_payload([TEMP_URL]), headers=admin_headers
    )

    assert response.status_code == 503
    assert isinstance(response.json()["detail"], str)
    await _assert_nothing_persisted(db_session)


async def test_create_package_promotes_temporal_url(
    client, admin_headers, storage_double, db_session
):
    """Happy path: a temporal URL is promoted and stored as the primary image.

    The CREATE row records the package as stored, not the body sent (BE-61, ADR-0021).
    """
    storage_double.promote_to_permanent.return_value = PERMANENT_URL

    response = await client.post(
        "/servicios/", json=_create_payload([TEMP_URL]), headers=admin_headers
    )

    assert response.status_code == 201
    images = response.json()["images"]
    assert len(images) == 1
    assert images[0]["image_url"] == PERMANENT_URL
    assert images[0]["is_primary"] is True
    storage_double.promote_to_permanent.assert_awaited_once_with(TEMP_URL)
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert [(a.action, a.entity_id, a.changes) for a in audits] == [
        (
            AuditAction.CREATE,
            str(response.json()["id"]),
            {
                "name": "Paquete De Imagenes Validadas",
                "description": "Cuerpo valido para probar la clasificacion de URLs de imagen.",
                "category": "otro",
                "base_price": "50000.00",
                "party_size": 10,
                "is_available": True,
                "availability_mode": "always",
                "image_urls": [PERMANENT_URL],
                "availability_windows": [],
                "min_lead_days": 1,
            },
        )
    ]


async def test_upload_images_non_image_returns_415(client, admin_headers, storage_double):
    """Unhappy path: the adapter's unsupported-media error reaches the client as 415."""
    storage_double.upload_image.side_effect = UnsupportedMediaTypeError("mime")
    fake_file = ("images", ("notes.bin", b"binary", "application/octet-stream"))

    response = await client.post(
        "/servicios/upload-images/", files=[fake_file], headers=admin_headers
    )

    assert response.status_code == 415
    assert isinstance(response.json()["detail"], str)
    storage_double.upload_image.assert_awaited_once_with(
        StagedImage("notes.bin", "application/octet-stream", b"binary")
    )
    staged = storage_double.upload_image.call_args.args[0]
    assert isinstance(staged, StagedImage)


# ==========================================
# Image URL classification before side effects (BE-01, phase D)
# ==========================================

CDN_BASE = "https://ecoturasopradocdn2026.blob.core.windows.net"
FOREIGN_URL = "https://evil.example/temp-ecotur-images/x.jpg"


@pytest.fixture
def classifying_storage(storage_double):
    """Storage double whose URL classification follows the real CDN prefixes."""
    storage_double.is_temporal_url.side_effect = lambda url: url.startswith(
        f"{CDN_BASE}/temp-ecotur-images/"
    )
    storage_double.is_permanent_url.side_effect = lambda url: url.startswith(
        f"{CDN_BASE}/ecotur-images/"
    )
    return storage_double


async def _stored_image_urls(db_session, service_id: int) -> list[str]:
    """Returns the image URLs currently persisted for the given package."""
    rows = await db_session.execute(
        select(ServiceImage.image_url).where(ServiceImage.service_id == service_id)
    )
    return sorted(rows.scalars().all())


@pytest.mark.parametrize("foreign", [FOREIGN_URL, "https://s3.wasabisys.com/ejemplo.jpg"])
async def test_update_package_rejects_foreign_url_without_side_effects(
    client, admin_headers, classifying_storage, test_package, db_session, foreign
):
    """Unhappy path: a foreign URL is a 400 and no blob is deleted, copied or recorded."""
    db_session.add(ServiceImage(service_id=test_package.id, image_url=PERMANENT_URL))
    await db_session.commit()
    package_id = test_package.id

    response = await client.put(
        f"/servicios/{package_id}",
        json={"image_urls": [TEMP_URL, foreign]},
        headers=admin_headers,
    )

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    classifying_storage.delete_image.assert_not_awaited()
    classifying_storage.promote_to_permanent.assert_not_awaited()
    assert await _stored_image_urls(db_session, package_id) == [PERMANENT_URL]
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert audits == []


async def test_update_package_keeps_permanent_and_promotes_temporal(
    client, admin_headers, classifying_storage, test_package
):
    """Happy path: permanent URLs are kept verbatim, temporal ones are promoted."""
    classifying_storage.promote_to_permanent.return_value = f"{CDN_BASE}/ecotur-images/new.jpg"

    response = await client.put(
        f"/servicios/{test_package.id}",
        json={"image_urls": [PERMANENT_URL, TEMP_URL]},
        headers=admin_headers,
    )

    assert response.status_code == 200
    urls = [img["image_url"] for img in response.json()["images"]]
    assert urls == [PERMANENT_URL, f"{CDN_BASE}/ecotur-images/new.jpg"]
    classifying_storage.promote_to_permanent.assert_awaited_once_with(TEMP_URL)


async def test_create_package_validates_all_urls_before_promoting(
    client, admin_headers, classifying_storage, db_session
):
    """Edge case: a foreign URL after valid temporal ones promotes nothing."""
    second_temp = f"{CDN_BASE}/temp-ecotur-images/second.jpg"

    response = await client.post(
        "/servicios/",
        json=_create_payload([TEMP_URL, second_temp, FOREIGN_URL]),
        headers=admin_headers,
    )

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    classifying_storage.promote_to_permanent.assert_not_awaited()
    await _assert_nothing_persisted(db_session)


# === A9: package responses describe the stored package, not the form ===
# ServiceListResponse and ServiceDetailResponse must return a stored package as it is: a row
# that predates or bypasses the ServiceBase rules (length, price floor, capacity cap,
# title-case) is still readable. ServiceCreate and ServiceUpdate keep rejecting and
# normalizing what the form receives. Packages are seeded through the ORM, no schema involved.

LIST_RESPONSE_KEYS = {
    "name",
    "description",
    "category",
    "base_price",
    "party_size",
    "is_available",
    "availability_mode",
    "availability_windows",
    "min_lead_days",
    "id",
    "images",
}
DETAIL_RESPONSE_KEYS = LIST_RESPONSE_KEYS | {"created_at", "deleted_at"}
# PUT answers the package and the reservations it left outside (BE-70).
UPDATE_RESPONSE_KEYS = DETAIL_RESPONSE_KEYS | {"reservations_left_outside"}


async def _persist_package(db_session, **overrides) -> TouristService:
    """Seeds a package through the ORM with valid defaults, bypassing the form DTOs.

    The default mode is always, so an update leaves the package valid without windows
    (ADR-0027).

    Args:
        db_session: The active SQLAlchemy asynchronous test session.
        **overrides: Column values that replace the valid defaults.

    Returns:
        TouristService: The committed and refreshed ORM entity.
    """
    values: dict = {
        "name": "Paquete De Prueba Automatizada",
        "base_price": Decimal("50000.00"),
        "party_size": 15,
        "category": ServiceCategory.agroturismo,
        "is_available": True,
        "availability_mode": AvailabilityMode.always,
    }
    values.update(overrides)
    package = TouristService(**values)
    db_session.add(package)
    await db_session.commit()
    await db_session.refresh(package)
    return package


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "Tour corto"),
        ("name", "Paquete " + "a" * 70),
        ("base_price", Decimal("1000.00")),
        ("party_size", 50),
        ("description", "d" * 1001),
        ("name", "Ruta Cafetera DeLaCruz"),
    ],
    ids=[
        "short_name",
        "long_name",
        "price_below_floor",
        "capacity_over_cap",
        "long_description",
        "mixed_case_name",
    ],
)
async def test_public_catalog_returns_stored_package_verbatim(client, db_session, field, value):
    """A stored value the form would reject or rewrite is returned exactly as stored."""
    package = await _persist_package(db_session, **{field: value})

    response = await client.get("/servicios/")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    item = body[0]
    assert set(item) == LIST_RESPONSE_KEYS
    assert item["id"] == package.id
    if field == "base_price":
        assert Decimal(item["base_price"]) == value
    else:
        assert item[field] == value


async def test_public_catalog_survives_one_off_rule_package(client, db_session):
    """One off-rule package among valid ones does not take the public catalog down."""
    valid_one = await _persist_package(db_session)
    valid_two = await _persist_package(db_session)
    off_rule = await _persist_package(db_session, name="Tour corto")

    response = await client.get("/servicios/")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 3
    assert {item["id"] for item in body} == {valid_one.id, valid_two.id, off_rule.id}


async def test_inactive_column_returns_off_rule_package(client, db_session, admin_headers):
    """The inactive Kanban column returns an off-rule package as stored."""
    package = await _persist_package(db_session, is_available=False, party_size=50)

    response = await client.get("/servicios/admin/inactivos", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == package.id
    assert body[0]["party_size"] == 50


async def test_deleted_column_returns_off_rule_package(client, db_session, admin_headers):
    """The recycle-bin column returns an off-rule deleted package with its detail keys."""
    package = await _persist_package(
        db_session, deleted_at=datetime.now(UTC), base_price=Decimal("1000.00")
    )

    response = await client.get("/servicios/admin/eliminados", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    item = body[0]
    assert set(item) == DETAIL_RESPONSE_KEYS
    assert item["id"] == package.id
    assert Decimal(item["base_price"]) == Decimal("1000.00")
    assert item["deleted_at"] is not None


async def test_update_on_off_rule_package_returns_200_with_persisted_change(
    client, db_session, admin_headers
):
    """PUT on an off-rule package answers 200 and the change is persisted."""
    package = await _persist_package(db_session, name="Tour corto")

    response = await client.put(
        f"/servicios/{package.id}", json={"party_size": 10}, headers=admin_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Tour corto"
    assert body["party_size"] == 10
    await db_session.refresh(package)
    assert package.party_size == 10
    assert package.name == "Tour corto"


async def test_create_still_rejects_short_name(client, db_session, admin_headers, storage_double):
    """The create form keeps rejecting a short name with 422 and no side effect."""
    payload = {**_create_payload([TEMP_URL]), "name": "Tour corto"}

    response = await client.post("/servicios/", json=payload, headers=admin_headers)

    assert response.status_code == 422
    body = response.json()
    assert [error["raw_field"] for error in body["detalle"]] == ["name"]
    await _assert_nothing_persisted(db_session)
    storage_double.promote_to_permanent.assert_not_awaited()


async def test_update_still_rejects_capacity_over_limit(client, db_session, admin_headers):
    """The update form keeps rejecting a capacity over the cap and leaves the row intact."""
    package = await _persist_package(db_session)

    response = await client.put(
        f"/servicios/{package.id}", json={"party_size": 50}, headers=admin_headers
    )

    assert response.status_code == 422
    body = response.json()
    assert [error["raw_field"] for error in body["detalle"]] == ["party_size"]
    await db_session.refresh(package)
    assert package.party_size == 15


async def test_create_still_title_cases_name(client, db_session, admin_headers, storage_double):
    """The create form keeps normalizing the package name to title-case before persisting."""
    storage_double.promote_to_permanent.return_value = PERMANENT_URL
    payload = {**_create_payload([TEMP_URL]), "name": "ruta cafetera del magdalena"}

    response = await client.post("/servicios/", json=payload, headers=admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Ruta Cafetera Del Magdalena"
    stored = await db_session.get(TouristService, body["id"])
    assert stored is not None
    assert stored.name == "Ruta Cafetera Del Magdalena"
    storage_double.promote_to_permanent.assert_awaited_once_with(TEMP_URL)


# === BE-37: an explicit null on a NOT NULL package column is a 422 (ADR-0020) ===
# ServiceUpdate rejects the null before the service runs: no row changes, no blob is deleted or
# promoted and no audit row is written. description keeps clearing with null, and
# image_urls: null keeps the images.


@pytest.mark.parametrize("field", ["name", "category", "base_price", "party_size", "is_available"])
async def test_be37_null_on_not_null_package_field_returns_422_without_side_effects(
    client, db_session, admin_headers, storage_double, field
):
    """Unhappy path: 422 naming the field; the row, the CDN and the audit log are untouched."""
    package = await _persist_package(db_session)
    stored_before = getattr(package, field)

    response = await client.put(
        f"/servicios/{package.id}", json={field: None}, headers=admin_headers
    )

    assert response.status_code == 422
    errors = response.json()["detalle"]
    assert [error["raw_field"] for error in errors] == [field]
    assert isinstance(errors[0]["message"], str)
    await db_session.refresh(package)
    assert getattr(package, field) == stored_before
    storage_double.delete_image.assert_not_awaited()
    storage_double.promote_to_permanent.assert_not_awaited()
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


@pytest.mark.parametrize(
    "image_urls", [pytest.param([TEMP_URL], id="replace"), pytest.param([], id="empty")]
)
async def test_be37_null_beside_new_images_touches_no_blob(
    client, db_session, admin_headers, classifying_storage, image_urls
):
    """Unhappy path: before BE-37 the 409 came after the CDN calls; now no blob is touched."""
    package = await _persist_package(db_session)
    package_id = package.id
    db_session.add(ServiceImage(service_id=package_id, image_url=PERMANENT_URL))
    await db_session.commit()

    response = await client.put(
        f"/servicios/{package_id}",
        json={"name": None, "image_urls": image_urls},
        headers=admin_headers,
    )

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == ["name"]
    classifying_storage.delete_image.assert_not_awaited()
    classifying_storage.promote_to_permanent.assert_not_awaited()
    assert await _stored_image_urls(db_session, package_id) == [PERMANENT_URL]
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


async def test_be37_null_on_description_still_clears_it(client, db_session, admin_headers):
    """Happy path: the description column admits empty, so null clears it and is audited."""
    package = await _persist_package(db_session, description="Recorrido por la reserva")

    response = await client.put(
        f"/servicios/{package.id}", json={"description": None}, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["description"] is None
    await db_session.refresh(package)
    assert package.description is None
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert [audit.changes for audit in audits] == [
        {"description": {"old": "Recorrido por la reserva", "new": None}}
    ]


async def test_be37_null_on_image_urls_still_keeps_the_images(
    client, db_session, admin_headers, classifying_storage
):
    """Edge case: image_urls null is still a 200 that leaves the images and the CDN alone."""
    package = await _persist_package(db_session)
    package_id = package.id
    db_session.add(ServiceImage(service_id=package_id, image_url=PERMANENT_URL))
    await db_session.commit()

    response = await client.put(
        f"/servicios/{package_id}", json={"image_urls": None}, headers=admin_headers
    )

    assert response.status_code == 200
    assert [image["image_url"] for image in response.json()["images"]] == [PERMANENT_URL]
    classifying_storage.delete_image.assert_not_awaited()
    classifying_storage.promote_to_permanent.assert_not_awaited()
    assert await _stored_image_urls(db_session, package_id) == [PERMANENT_URL]
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


@pytest.mark.parametrize(
    ("role", "expected_status"),
    [pytest.param(None, 401, id="anonymous"), pytest.param(UserRole.tourist, 403, id="tourist")],
)
async def test_be37_package_guard_answers_before_the_null(
    client, db_session, persist_user, make_auth_headers, role, expected_status
):
    """Unhappy path: the admin guard answers 401 or 403 before the body is validated."""
    package = await _persist_package(db_session)
    headers = {} if role is None else make_auth_headers(await persist_user(role=role))

    response = await client.put(f"/servicios/{package.id}", json={"name": None}, headers=headers)

    assert response.status_code == expected_status
    assert isinstance(response.json()["detail"], str)
    await db_session.refresh(package)
    assert package.name == "Paquete De Prueba Automatizada"


# === BE-38: a package update audits only what changes, as old and new values (ADR-0021) ===
# Scalars are compared with the stored row before any setattr; images, as the ordered list of
# stored URLs, with the promoted ones as new. A request that changes nothing, and activating
# an active package or deactivating an inactive one, answer as before and write no audit row.


async def _audit_rows(db_session) -> list[AuditLog]:
    """Returns every audit row written so far, oldest first."""
    result = await db_session.execute(select(AuditLog).order_by(AuditLog.id))
    return list(result.scalars().all())


def _columns(package: TouristService) -> tuple:
    """Returns the columns a PUT can change, to compare them before and after."""
    return (
        package.name,
        package.description,
        package.category,
        package.base_price,
        package.party_size,
        package.is_available,
    )


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({"name": "Paquete De Prueba Automatizada"}, id="name-same"),
        pytest.param({"name": "paquete de prueba automatizada"}, id="name-normalized"),
        pytest.param({"base_price": 50000}, id="price-same-value"),
        pytest.param({"is_available": True}, id="available-same"),
        pytest.param({"description": None}, id="description-null-already-null"),
        pytest.param({"image_urls": []}, id="empty-images-without-images"),
    ],
)
async def test_be38_unchanged_package_update_returns_200_without_audit_row(
    client, db_session, admin_headers, storage_double, payload
):
    """Edge case: every key sent already holds its value; 200, no CDN call and no audit row."""
    package = await _persist_package(db_session)
    before = _columns(package)

    response = await client.put(f"/servicios/{package.id}", json=payload, headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["id"] == package.id
    await db_session.refresh(package)
    assert _columns(package) == before
    storage_double.delete_image.assert_not_awaited()
    storage_double.promote_to_permanent.assert_not_awaited()
    assert await _audit_rows(db_session) == []


async def test_be38_resent_image_list_returns_200_without_audit_row(
    client, db_session, admin_headers, classifying_storage
):
    """Edge case: the stored URLs sent again in the same order are no change (P5)."""
    second_url = f"{CDN_BASE}/ecotur-images/second.jpg"
    package = await _persist_package(db_session)
    package_id = package.id
    db_session.add_all(
        [
            ServiceImage(service_id=package_id, image_url=PERMANENT_URL, is_primary=True),
            ServiceImage(service_id=package_id, image_url=second_url, is_primary=False),
        ]
    )
    await db_session.commit()

    response = await client.put(
        f"/servicios/{package_id}",
        json={"image_urls": [PERMANENT_URL, second_url]},
        headers=admin_headers,
    )

    assert response.status_code == 200
    urls = [image["image_url"] for image in response.json()["images"]]
    assert urls == [PERMANENT_URL, second_url]
    classifying_storage.delete_image.assert_not_awaited()
    classifying_storage.promote_to_permanent.assert_not_awaited()
    assert await _audit_rows(db_session) == []


async def test_be38_reordered_image_list_audits_the_new_order(
    client, db_session, admin_headers, classifying_storage
):
    """Edge case: the same URLs in another order are a change: the first one is the primary."""
    second_url = f"{CDN_BASE}/ecotur-images/second.jpg"
    package = await _persist_package(db_session)
    package_id = package.id
    db_session.add_all(
        [
            ServiceImage(service_id=package_id, image_url=PERMANENT_URL, is_primary=True),
            ServiceImage(service_id=package_id, image_url=second_url, is_primary=False),
        ]
    )
    await db_session.commit()

    response = await client.put(
        f"/servicios/{package_id}",
        json={"image_urls": [second_url, PERMANENT_URL]},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["images"][0]["image_url"] == second_url
    classifying_storage.delete_image.assert_not_awaited()
    audits = await _audit_rows(db_session)
    assert [a.changes for a in audits] == [
        {"image_urls": {"old": [PERMANENT_URL, second_url], "new": [second_url, PERMANENT_URL]}}
    ]


async def test_be38_partial_package_change_audits_only_the_changed_field(
    client, db_session, admin_headers
):
    """Happy path: of two keys sent, only the changed one is audited, with its old value."""
    package = await _persist_package(db_session)

    response = await client.put(
        f"/servicios/{package.id}",
        json={"name": "Paquete De Prueba Automatizada", "party_size": 20},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["party_size"] == 20
    await db_session.refresh(package)
    assert package.party_size == 20
    audits = await _audit_rows(db_session)
    assert [(a.action, a.entity_id, a.changes) for a in audits] == [
        (AuditAction.UPDATE, str(package.id), {"party_size": {"old": 15, "new": 20}})
    ]


async def test_be38_price_change_audits_old_and_new_values(client, db_session, admin_headers):
    """Happy path: the price is compared by value and audited as text, old and new."""
    package = await _persist_package(db_session)

    response = await client.put(
        f"/servicios/{package.id}", json={"base_price": 60000}, headers=admin_headers
    )

    assert response.status_code == 200
    await db_session.refresh(package)
    assert package.base_price == Decimal("60000.00")
    audits = await _audit_rows(db_session)
    assert [a.changes for a in audits] == [{"base_price": {"old": "50000.00", "new": "60000.00"}}]


async def test_be38_image_change_audits_the_stored_urls(
    client, db_session, admin_headers, classifying_storage
):
    """Happy path: new is the list as stored, with the temporal URL already promoted (P6)."""
    promoted_url = f"{CDN_BASE}/ecotur-images/new.jpg"
    classifying_storage.promote_to_permanent.return_value = promoted_url
    package = await _persist_package(db_session)
    package_id = package.id
    db_session.add(ServiceImage(service_id=package_id, image_url=PERMANENT_URL, is_primary=True))
    await db_session.commit()

    response = await client.put(
        f"/servicios/{package_id}",
        json={"image_urls": [PERMANENT_URL, TEMP_URL]},
        headers=admin_headers,
    )

    assert response.status_code == 200
    classifying_storage.promote_to_permanent.assert_awaited_once_with(TEMP_URL)
    assert await _stored_image_urls(db_session, package_id) == [PERMANENT_URL, promoted_url]
    audits = await _audit_rows(db_session)
    assert [a.changes for a in audits] == [
        {"image_urls": {"old": [PERMANENT_URL], "new": [PERMANENT_URL, promoted_url]}}
    ]


@pytest.mark.parametrize(
    ("route", "is_available"),
    [
        pytest.param("activar", True, id="activate-active"),
        pytest.param("desactivar", False, id="deactivate-inactive"),
    ],
)
async def test_be38_status_route_without_change_returns_200_without_audit_row(
    client, db_session, admin_headers, route, is_available
):
    """Edge case: activating an active package or deactivating an inactive one writes no row."""
    package = await _persist_package(db_session, is_available=is_available)

    response = await client.patch(f"/servicios/{package.id}/{route}", headers=admin_headers)

    assert response.status_code == 200
    assert set(response.json()) == {"success", "message"}
    await db_session.refresh(package)
    assert package.is_available is is_available
    assert await _audit_rows(db_session) == []


@pytest.mark.parametrize(
    ("route", "is_available", "action"),
    [
        pytest.param("activar", False, AuditAction.ACTIVATE, id="activate-inactive"),
        pytest.param("desactivar", True, AuditAction.DEACTIVATE, id="deactivate-active"),
    ],
)
async def test_be38_status_route_with_change_audits_the_action(
    client, db_session, admin_headers, route, is_available, action
):
    """Happy path: a real change of state still writes its ACTIVATE or DEACTIVATE row."""
    package = await _persist_package(db_session, is_available=is_available)

    response = await client.patch(f"/servicios/{package.id}/{route}", headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["success"] is True
    await db_session.refresh(package)
    assert package.is_available is not is_available
    audits = await _audit_rows(db_session)
    assert [(a.action, a.entity_id, a.changes) for a in audits] == [(action, str(package.id), None)]


# === BE-38: the price reads with the two decimals of its column (ADR-0021) ===


@pytest.mark.parametrize(
    ("sent", "answered"),
    [
        pytest.param(50000, "50000.00", id="integer"),
        pytest.param(50000.5, "50000.50", id="one-decimal"),
        pytest.param(50000.75, "50000.75", id="two-decimals"),
    ],
)
async def test_be38_create_answers_the_price_with_two_decimals(
    client, db_session, admin_headers, storage_double, sent, answered
):
    """Happy path: POST answers the price as its column stores it, the same as GET."""
    storage_double.promote_to_permanent.return_value = PERMANENT_URL
    payload = {**_create_payload([TEMP_URL]), "base_price": sent}

    created = await client.post("/servicios/", json=payload, headers=admin_headers)
    listed = await client.get("/servicios/")

    assert created.status_code == 201
    assert created.json()["base_price"] == answered
    assert [package["base_price"] for package in listed.json()] == [answered]
    stored = await db_session.get(TouristService, created.json()["id"])
    assert stored is not None
    assert stored.base_price == Decimal(answered)


@pytest.mark.parametrize(
    ("sent", "answered"),
    [
        pytest.param(60000, "60000.00", id="integer"),
        pytest.param(60000.5, "60000.50", id="one-decimal"),
        pytest.param(60000.75, "60000.75", id="two-decimals"),
    ],
)
async def test_be38_update_answers_the_price_with_two_decimals(
    client, db_session, admin_headers, sent, answered
):
    """Happy path: PUT answers the new price as its column stores it, the same as GET."""
    package = await _persist_package(db_session)

    updated = await client.put(
        f"/servicios/{package.id}", json={"base_price": sent}, headers=admin_headers
    )
    listed = await client.get("/servicios/")

    assert updated.status_code == 200
    assert updated.json()["base_price"] == answered
    assert [item["base_price"] for item in listed.json()] == [answered]
    await db_session.refresh(package)
    assert package.base_price == Decimal(answered)


def test_be38_schema_keeps_rejecting_a_third_decimal() -> None:
    """Unhappy path: two decimals are written, never rounded; a third one is still a 422.

    Checked on both DTOs: ServiceCreate, through ServiceBase, and ServiceUpdate.
    """
    create_payload = {
        "name": "Caminata por el sendero ecologico",
        "base_price": "50000.555",
        "party_size": "10",
        "availability_mode": "always",
    }
    for schema, payload in (
        (ServiceCreate, create_payload),
        (ServiceUpdate, {"base_price": "50000.555"}),
    ):
        with pytest.raises(ValidationError) as exc_info:
            schema.model_validate(payload)

        assert [error["loc"] for error in exc_info.value.errors()] == [("base_price",)], schema


# === BE-61: the CREATE row of a package records it as stored (ADR-0021) ===


async def test_be61_create_audits_every_promoted_url_in_order(
    client, db_session, admin_headers, storage_double
):
    """Edge case: with two images, the CREATE row lists both promoted URLs in the order sent."""
    second_temp = f"{CDN_BASE}/temp-ecotur-images/second.jpg"
    second_permanent = f"{CDN_BASE}/ecotur-images/second.jpg"
    storage_double.promote_to_permanent.side_effect = [PERMANENT_URL, second_permanent]

    response = await client.post(
        "/servicios/", json=_create_payload([TEMP_URL, second_temp]), headers=admin_headers
    )

    assert response.status_code == 201
    urls = [image["image_url"] for image in response.json()["images"]]
    assert urls == [PERMANENT_URL, second_permanent]
    awaited = [call.args for call in storage_double.promote_to_permanent.await_args_list]
    assert awaited == [(TEMP_URL,), (second_temp,)]
    audits = await _audit_rows(db_session)
    assert [a.action for a in audits] == [AuditAction.CREATE]
    changes = audits[0].changes
    assert changes is not None
    assert changes["image_urls"] == [PERMANENT_URL, second_permanent]


# === BE-65: each package route answers its schema, built by the router (ADR-0024) ===


@pytest.mark.parametrize(
    ("route", "is_available", "message"),
    [
        pytest.param("activar", False, "PACKAGE_ACTIVATED_MESSAGE", id="activate-inactive"),
        pytest.param("activar", True, "PACKAGE_ACTIVATED_MESSAGE", id="activate-active"),
        pytest.param("desactivar", True, "PACKAGE_DEACTIVATED_MESSAGE", id="deactivate-active"),
        pytest.param("desactivar", False, "PACKAGE_DEACTIVATED_MESSAGE", id="deactivate-inactive"),
    ],
)
async def test_be65_status_route_answers_only_success_and_its_message(
    client, db_session, admin_headers, route, is_available, message
):
    """Happy path and edge case: with or without a change, the body is the route's own message."""
    package = await _persist_package(db_session, is_available=is_available)

    response = await client.patch(f"/servicios/{package.id}/{route}", headers=admin_headers)

    assert response.status_code == 200
    assert list(response.json().items()) == [
        ("success", True),
        ("message", getattr(service_router, message)),
    ]


async def test_be65_soft_delete_answers_its_message_and_the_package_id(
    client, db_session, admin_headers
):
    """Happy path: the body is success, the route's message and UID, in that order, no more."""
    package = await _persist_package(db_session)
    package_id = package.id

    response = await client.delete(f"/servicios/{package_id}", headers=admin_headers)

    assert response.status_code == 200
    assert list(response.json().items()) == [
        ("success", True),
        ("message", service_router.PACKAGE_DELETED_MESSAGE),
        ("UID", package_id),
    ]
    await db_session.refresh(package)
    assert package.deleted_at is not None


async def test_be65_recover_answers_its_message_and_the_package_id(
    client, db_session, admin_headers
):
    """Happy path: the body is success, the route's message and UID, in that order, no more."""
    package = await _persist_package(db_session, is_available=False, deleted_at=datetime.now(UTC))
    package_id = package.id

    response = await client.patch(f"/servicios/{package_id}/recuperar", headers=admin_headers)

    assert response.status_code == 200
    assert list(response.json().items()) == [
        ("success", True),
        ("message", service_router.PACKAGE_RECOVERED_MESSAGE),
        ("UID", package_id),
    ]
    await db_session.refresh(package)
    assert package.deleted_at is None


@pytest.mark.parametrize(
    ("method", "path", "schema_name"),
    [
        pytest.param("patch", "/servicios/{service_id}/activar", "MessageResponse", id="activate"),
        pytest.param(
            "patch", "/servicios/{service_id}/desactivar", "MessageResponse", id="deactivate"
        ),
        pytest.param("delete", "/servicios/{service_id}", "ServiceMessageResponse", id="delete"),
        pytest.param(
            "patch", "/servicios/{service_id}/recuperar", "ServiceMessageResponse", id="recover"
        ),
    ],
)
async def test_be65_package_route_declares_its_response_schema(client, method, path, schema_name):
    """Edge case: the 200 answer of each route points to its schema in the OpenAPI."""
    spec = (await client.get("/openapi.json")).json()

    answer = spec["paths"][path][method]["responses"]["200"]["content"]["application/json"]
    assert answer["schema"] == {"$ref": f"#/components/schemas/{schema_name}"}


async def test_be65_service_message_response_documents_three_required_keys_in_order(client):
    """Edge case: the schema lists success, message and UID, in the body's order, all required."""
    spec = (await client.get("/openapi.json")).json()

    schema = spec["components"]["schemas"]["ServiceMessageResponse"]
    assert [(name, field.get("type")) for name, field in schema["properties"].items()] == [
        ("success", "boolean"),
        ("message", "string"),
        ("UID", "integer"),
    ]
    assert sorted(schema["required"]) == ["UID", "message", "success"]


# === BE-19: the package JSON says party_size, and max_capacity is gone (ADR-0002) ===
# A breaking change: a client that still sends max_capacity cannot create a package, and on an
# update the old key is ignored, like any unknown key.


async def test_be19_create_with_the_old_key_is_422_and_stores_nothing(
    client, db_session, admin_headers, storage_double
):
    """Unhappy path: a body with max_capacity and no party_size is a 422 with no side effect."""
    payload = _create_payload([TEMP_URL])
    payload["max_capacity"] = payload.pop("party_size")

    response = await client.post("/servicios/", json=payload, headers=admin_headers)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == ["party_size"]
    await _assert_nothing_persisted(db_session)
    storage_double.promote_to_permanent.assert_not_awaited()


async def test_be19_update_with_only_the_old_key_changes_nothing(client, db_session, admin_headers):
    """Edge case: an update with only max_capacity is ignored; nothing changes or is audited."""
    package = await _persist_package(db_session)

    response = await client.put(
        f"/servicios/{package.id}", json={"max_capacity": 10}, headers=admin_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert set(body) == UPDATE_RESPONSE_KEYS
    assert body["party_size"] == 15
    await db_session.refresh(package)
    assert package.party_size == 15
    assert await _audit_rows(db_session) == []


async def test_be19_every_package_schema_publishes_party_size_only(client):
    """Edge case: the OpenAPI of the four package schemas names party_size, never max_capacity."""
    schemas = (await client.get("/openapi.json")).json()["components"]["schemas"]

    for name in ("ServiceCreate", "ServiceUpdate", "ServiceListResponse", "ServiceDetailResponse"):
        properties = schemas[name]["properties"]
        assert ("party_size" in properties, "max_capacity" in properties) == (True, False), name
    assert "party_size" in schemas["ServiceCreate"]["required"]
