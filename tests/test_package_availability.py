"""Integration tests of a package's availability through /servicios (BE-73, ADR-0027).

POST /servicios/ requires the mode, and in date_ranges at least one window; the answer and the
CREATE row show both. Today is fixed at 15 Dec 2026, noon in Bogotá: the day of the table David
decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
"""

from datetime import UTC, date, datetime, timedelta
from typing import Any
from unittest.mock import create_autospec

import pytest
from sqlalchemy import select

from app.api.dependencies import get_storage_client
from app.core.storage import AzureStorageClient
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
from app.models.user import UserRole
from app.services import availability_rules

TEMP_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/cover.jpg"
PERMANENT_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/ecotur-images/cover.jpg"

DEC_1 = date(2026, 12, 1)
DEC_15 = date(2026, 12, 15)  # today
DEC_20 = date(2026, 12, 20)
DEC_31 = date(2026, 12, 31)
JAN_5 = date(2027, 1, 5)
JAN_10 = date(2027, 1, 10)


@pytest.fixture(autouse=True)
def today_is_december_15(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock at 15 Dec 2026, noon in Bogotá, for every test of this module."""
    noon_in_bogota = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)
    monkeypatch.setattr(availability_rules, "utc_now", lambda: noon_in_bogota)


@pytest.fixture
async def admin_headers(persist_user, make_auth_headers) -> dict[str, str]:
    """Authorization headers of a persisted admin built with the central factories."""
    admin = await persist_user(role=UserRole.admin)
    headers: dict[str, str] = make_auth_headers(admin)
    return headers


@pytest.fixture
def storage() -> Any:
    """Autospecced storage client: every URL is temporal and is promoted to PERMANENT_URL."""
    double = create_autospec(AzureStorageClient, instance=True)
    double.is_temporal_url.return_value = True
    double.is_permanent_url.return_value = False
    double.promote_to_permanent.return_value = PERMANENT_URL
    app.dependency_overrides[get_storage_client] = lambda: double
    return double


def _window(start: date, end: date) -> dict[str, str]:
    """Returns a window as the JSON of /servicios writes it."""
    return {"start_date": start.isoformat(), "end_date": end.isoformat()}


def _create_body(mode: Any, windows: list[dict[str, str]] | None = None) -> dict[str, Any]:
    """Builds a valid creation body with one staged image, the given mode and windows."""
    body: dict[str, Any] = {
        "name": "Ruta De Las Franjas Del Prado",
        "category": "otro",
        "base_price": 50000,
        "party_size": 4,
        "is_available": True,
        "image_urls": [TEMP_URL],
        "availability_mode": mode,
    }
    if windows is not None:
        body["availability_windows"] = windows
    return body


async def _stored_windows(db_session) -> list[tuple[int, date, date]]:
    """Returns every stored window as (package id, first day, last day), by first day."""
    window = ServiceAvailabilityWindow
    rows = await db_session.execute(
        select(window.service_id, window.start_date, window.end_date).order_by(window.start_date)
    )
    return [tuple(row) for row in rows]


async def _audit_rows(db_session) -> list[AuditLog]:
    """Returns every audit row written so far, oldest first."""
    result = await db_session.execute(select(AuditLog).order_by(AuditLog.id))
    return list(result.scalars().all())


async def _assert_nothing_stored(db_session, storage: Any) -> None:
    """Asserts a refused creation left no package, window, audit row or promoted image."""
    assert (await db_session.execute(select(TouristService))).scalars().all() == []
    assert await _stored_windows(db_session) == []
    assert await _audit_rows(db_session) == []
    storage.promote_to_permanent.assert_not_awaited()


# === POST /servicios/: the package is born with the mode and the windows it was given ===


async def test_create_in_date_ranges_stores_answers_and_audits_the_windows(
    client, db_session, admin_headers, storage
):
    """Happy path: windows sent out of order are stored, answered and audited by first day."""
    body = _create_body("date_ranges", [_window(JAN_5, JAN_10), _window(DEC_15, DEC_31)])

    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 201
    created = response.json()
    expected = [_window(DEC_15, DEC_31), _window(JAN_5, JAN_10)]
    assert created["availability_mode"] == "date_ranges"
    assert created["availability_windows"] == expected
    package_id = created["id"]
    assert await _stored_windows(db_session) == [
        (package_id, DEC_15, DEC_31),
        (package_id, JAN_5, JAN_10),
    ]
    stored = await db_session.get(TouristService, package_id)
    assert stored is not None
    assert stored.availability_mode is AvailabilityMode.date_ranges
    audits = await _audit_rows(db_session)
    assert [(row.action, row.entity_id) for row in audits] == [
        (AuditAction.CREATE, str(package_id))
    ]
    changes = audits[0].changes
    assert changes is not None
    assert (changes["availability_mode"], changes["availability_windows"]) == (
        "date_ranges",
        expected,
    )
    storage.promote_to_permanent.assert_awaited_once_with(TEMP_URL)


async def test_create_in_always_stores_no_window(client, db_session, admin_headers, storage):
    """Happy path: a package in always has no window, and its CREATE row says so."""
    response = await client.post("/servicios/", json=_create_body("always"), headers=admin_headers)

    assert response.status_code == 201
    created = response.json()
    assert (created["availability_mode"], created["availability_windows"]) == ("always", [])
    stored = await db_session.get(TouristService, created["id"])
    assert stored is not None
    assert stored.availability_mode is AvailabilityMode.always
    assert await _stored_windows(db_session) == []
    changes = (await _audit_rows(db_session))[0].changes
    assert changes is not None
    assert (changes["availability_mode"], changes["availability_windows"]) == ("always", [])


async def test_create_a_single_date_today(client, db_session, admin_headers, storage):
    """Edge case: a single date is a one-day window, and today can be offered.

    The minimum lead time stops booking today, not offering it (ADR-0027).
    """
    body = _create_body("date_ranges", [_window(DEC_15, DEC_15)])

    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 201
    assert response.json()["availability_windows"] == [_window(DEC_15, DEC_15)]
    assert await _stored_windows(db_session) == [(response.json()["id"], DEC_15, DEC_15)]


async def test_create_with_366_single_dates_fills_the_horizon(
    client, db_session, admin_headers, storage
):
    """Edge case: one single date for each day from today to the horizon is the longest list."""
    days = [DEC_15 + timedelta(days=offset) for offset in range(366)]
    body = _create_body("date_ranges", [_window(day, day) for day in days])

    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 201
    assert len(response.json()["availability_windows"]) == 366
    assert len(await _stored_windows(db_session)) == 366


def _without_mode() -> dict[str, Any]:
    body = _create_body("always")
    del body["availability_mode"]
    return body


@pytest.mark.parametrize(
    ("body", "field"),
    [
        pytest.param(_without_mode(), "availability_mode", id="mode-missing"),
        pytest.param(_create_body(None), "availability_mode", id="mode-null"),
        pytest.param(_create_body("sometimes"), "availability_mode", id="mode-unknown"),
        pytest.param(
            _create_body("date_ranges", [_window(DEC_15, DEC_20), _window(DEC_20, DEC_31)]),
            "availability_windows",
            id="windows-share-a-day",
        ),
        pytest.param(
            _create_body("date_ranges", [_window(DEC_20, DEC_15)]),
            "availability_windows",
            id="window-ends-before-it-starts",
        ),
        pytest.param(
            _create_body(
                "date_ranges",
                [
                    _window(DEC_15 + timedelta(days=offset), DEC_15 + timedelta(days=offset))
                    for offset in range(367)
                ],
            ),
            "availability_windows",
            id="367-windows",
        ),
        pytest.param(
            _create_body("date_ranges", [{"start_date": "2026-12-20"}]),
            "end_date",
            id="window-without-an-end",
        ),
    ],
)
async def test_create_with_a_malformed_availability_is_422_and_stores_nothing(
    client, db_session, admin_headers, storage, body, field
):
    """Unhappy path: the body breaks the shape of the mode or the windows; nothing happens."""
    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [field]
    await _assert_nothing_stored(db_session, storage)


async def test_create_with_touching_windows_is_accepted(client, db_session, admin_headers, storage):
    """Edge case: a window that starts the day after another ends shares no day with it."""
    body = _create_body(
        "date_ranges", [_window(DEC_15, DEC_20), _window(date(2026, 12, 21), DEC_31)]
    )

    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 201
    assert len(await _stored_windows(db_session)) == 2


@pytest.mark.parametrize(
    "body",
    [
        pytest.param(_create_body("date_ranges", []), id="date-ranges-with-an-empty-list"),
        pytest.param(_create_body("date_ranges"), id="date-ranges-without-the-list"),
        pytest.param(_create_body("always", [_window(DEC_15, DEC_31)]), id="always-with-windows"),
        pytest.param(_create_body("date_ranges", [_window(DEC_1, DEC_31)]), id="d11-past-days"),
        pytest.param(
            _create_body("date_ranges", [_window(date(2027, 12, 10), date(2027, 12, 16))]),
            id="past-the-horizon",
        ),
    ],
)
async def test_create_that_breaks_an_availability_rule_is_400_before_any_image_moves(
    client, db_session, admin_headers, storage, body
):
    """Unhappy path: a rule of ADR-0027 is broken; 400, and no image is promoted."""
    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}
    await _assert_nothing_stored(db_session, storage)


async def test_both_package_lists_show_the_mode_and_the_windows(
    client, db_session, admin_headers, storage
):
    """Happy path: the catalog and the inactive column show the windows an admin edits."""
    active = _create_body("date_ranges", [_window(JAN_5, JAN_10), _window(DEC_15, DEC_31)])
    inactive = {**_create_body("always"), "name": "Ruta Inactiva Del Prado", "is_available": False}
    for body in (active, inactive):
        created = await client.post("/servicios/", json=body, headers=admin_headers)
        assert created.status_code == 201

    catalog = await client.get("/servicios/")
    column = await client.get("/servicios/admin/inactivos", headers=admin_headers)

    assert (catalog.status_code, column.status_code) == (200, 200)
    shown = [
        (item["availability_mode"], item["availability_windows"])
        for item in [*catalog.json(), *column.json()]
    ]
    assert shown == [
        ("date_ranges", [_window(DEC_15, DEC_31), _window(JAN_5, JAN_10)]),
        ("always", []),
    ]


async def test_openapi_requires_the_mode_on_create_and_shows_both_on_every_answer(client):
    """Edge case: the published contract says what the client must send and what it reads."""
    schemas = (await client.get("/openapi.json")).json()["components"]["schemas"]

    required = schemas["ServiceCreate"]["required"]
    assert ("availability_mode" in required, "availability_windows" in required) == (True, False)
    for answer in ("ServiceListResponse", "ServiceDetailResponse"):
        properties = schemas[answer]["properties"]
        assert {"availability_mode", "availability_windows"} <= set(properties)
    assert sorted(schemas["AvailabilityWindow"]["required"]) == ["end_date", "start_date"]
