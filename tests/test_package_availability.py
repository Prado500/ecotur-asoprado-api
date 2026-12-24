"""Integration tests of a package's availability through /servicios (BE-73, ADR-0027).

POST /servicios/ requires the mode, and in date_ranges at least one window; the answer and the
CREATE row show both. PUT /servicios/{id} replaces the list with the one sent and opens no past
day, and PATCH /servicios/{id}/activar refuses a package whose mode and windows do not go
together. POST and PUT also take the minimum lead time, every answer shows it, and one that
leaves the package no day to book is refused (BE-92). Today is fixed at 15 Dec 2026, noon in
Bogotá: the day of the table David decided on (docs/deuda/BE-73/verificacion.md, addendum,
decision 11).
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any
from unittest.mock import create_autospec

import pytest
from sqlalchemy import select

from app.api.dependencies import get_storage_client
from app.core.storage import AzureStorageClient
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
from app.models.user import User, UserRole
from app.schemas import service as service_schemas
from app.services import availability_rules

TEMP_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/cover.jpg"
PERMANENT_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/ecotur-images/cover.jpg"

DEC_1 = date(2026, 12, 1)
DEC_15 = date(2026, 12, 15)  # today
DEC_20 = date(2026, 12, 20)
DEC_31 = date(2026, 12, 31)
JAN_5 = date(2027, 1, 5)
JAN_10 = date(2027, 1, 10)

# Keys of ServiceDetailResponse, the answer of POST /servicios; PUT adds one (BE-70).
DETAIL_KEYS = {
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
    "created_at",
    "deleted_at",
    "images",
}
UPDATE_KEYS = DETAIL_KEYS | {"reservations_left_outside"}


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


# === PUT /servicios/{id}: the list sent is the list the package keeps (decisions 8, 9 and 11) ===


async def _stored_package(
    db_session,
    mode: AvailabilityMode,
    spans: list[tuple[date, date]],
    *,
    is_available: bool = True,
    min_lead_days: int = 1,
) -> TouristService:
    """Seeds a package through the ORM in the given mode and windows, bypassing DTOs and rules."""
    package = TouristService(
        name="Ruta De Las Franjas Del Prado",
        base_price=Decimal("50000.00"),
        party_size=4,
        is_available=is_available,
        availability_mode=mode,
        min_lead_days=min_lead_days,
    )
    package.availability_windows = [
        ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in spans
    ]
    db_session.add(package)
    await db_session.commit()
    return package


async def _put(client, headers, package_id: int, body: dict[str, Any]):
    """Sends an update of a package."""
    return await client.put(f"/servicios/{package_id}", json=body, headers=headers)


@pytest.mark.parametrize(
    ("sent", "kept"),
    [
        pytest.param(
            [(DEC_1, DEC_31), (JAN_5, JAN_10)],
            [(DEC_1, DEC_31), (JAN_5, JAN_10)],
            id="d11-resend-december-and-add-january",
        ),
        pytest.param([(DEC_1, DEC_20)], [(DEC_1, DEC_20)], id="d11-shorten"),
    ],
)
async def test_update_replaces_the_list_and_audits_the_old_and_the_new(
    client, db_session, admin_headers, storage, sent, kept
):
    """Happy path: a December window that already started is resent, extended or shortened."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
    body = {"availability_windows": [_window(start, end) for start, end in sent]}

    response = await _put(client, admin_headers, package.id, body)

    assert response.status_code == 200
    assert response.json()["availability_windows"] == [_window(s, e) for s, e in kept]
    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in kept]
    audits = await _audit_rows(db_session)
    assert [(row.action, row.changes) for row in audits] == [
        (
            AuditAction.UPDATE,
            {
                "availability_windows": {
                    "old": [_window(DEC_1, DEC_31)],
                    "new": [_window(s, e) for s, e in kept],
                }
            },
        )
    ]


async def _hold(
    db_session,
    package: TouristService,
    user: User,
    day: date,
    *,
    status: ReservationStatus = ReservationStatus.pending,
    expires_at: datetime = datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
) -> int:
    """Seeds a reservation through the ORM; by default pending and payable until 18:00 UTC."""
    reservation = Reservation(
        service_id=package.id,
        user_id=user.id,
        reservation_date=day,
        status=status,
        total_amount=Decimal("50000.00"),
        party_size_snapshot=4,
        expires_at=expires_at,
    )
    db_session.add(reservation)
    await db_session.commit()
    return reservation.id


async def _reservation_rows(db_session) -> list[tuple[int, date, ReservationStatus]]:
    """Returns every stored reservation as (id, date, status), by id."""
    rows = await db_session.execute(
        select(Reservation.id, Reservation.reservation_date, Reservation.status).order_by(
            Reservation.id
        )
    )
    return [tuple(row) for row in rows]


async def test_shortening_a_window_tells_which_reservations_it_left_outside(
    client, db_session, admin_headers, persist_user
):
    """Happy path (BE-70): the reservations stay as they were, and the answer names the one
    left outside, by its tourist's cedula (decision 9 of BE-73, decision A10 of BE-70)."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
    tourist, other = await persist_user(), await persist_user()
    christmas = date(2026, 12, 25)
    outside = await _hold(db_session, package, tourist, christmas)
    await _hold(db_session, package, other, DEC_20)
    before = await _reservation_rows(db_session)

    response = await _put(
        client, admin_headers, package.id, {"availability_windows": [_window(DEC_1, DEC_20)]}
    )

    assert response.status_code == 200
    answer = response.json()
    assert set(answer) == UPDATE_KEYS
    assert answer["reservations_left_outside"] == [
        {
            "id": outside,
            "cedula": tourist.cedula,
            "reservation_date": "2026-12-25",
            "status": "pending",
        }
    ]
    assert await _stored_windows(db_session) == [(package.id, DEC_1, DEC_20)]
    assert await _reservation_rows(db_session) == before


async def test_a_confirmed_reservation_left_outside_is_listed_and_by_date(
    client, db_session, admin_headers, persist_user
):
    """Happy path: confirmed ones count whatever their expires_at; today counts; by date."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
    first, second = await persist_user(), await persist_user()
    late = await _hold(
        db_session,
        package,
        first,
        DEC_31,
        status=ReservationStatus.confirmed,
        expires_at=datetime(2026, 12, 1, tzinfo=UTC),
    )
    today = await _hold(db_session, package, second, DEC_15)

    response = await _put(
        client, admin_headers, package.id, {"availability_windows": [_window(DEC_20, DEC_20)]}
    )

    assert response.status_code == 200
    assert [
        (item["id"], item["cedula"], item["status"])
        for item in response.json()["reservations_left_outside"]
    ] == [(today, second.cedula, "pending"), (late, first.cedula, "confirmed")]


@pytest.mark.parametrize(
    ("day", "status", "expires_at", "elsewhere"),
    [
        pytest.param(
            date(2026, 12, 25),
            ReservationStatus.pending,
            datetime(2026, 12, 15, 17, 0, tzinfo=UTC),
            False,
            id="a-pending-whose-window-ended",
        ),
        pytest.param(
            date(2026, 12, 25),
            ReservationStatus.expired,
            datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
            False,
            id="expired",
        ),
        pytest.param(
            date(2026, 12, 25),
            ReservationStatus.cancelled,
            datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
            False,
            id="cancelled",
        ),
        pytest.param(
            date(2026, 12, 14),
            ReservationStatus.confirmed,
            datetime(2026, 12, 1, tzinfo=UTC),
            False,
            id="a-day-before-today",
        ),
        pytest.param(
            date(2026, 12, 25),
            ReservationStatus.confirmed,
            datetime(2026, 12, 1, tzinfo=UTC),
            True,
            id="of-another-package",
        ),
    ],
)
async def test_a_reservation_that_holds_no_date_ahead_of_this_package_is_not_listed(
    client, db_session, admin_headers, persist_user, day, status, expires_at, elsewhere
):
    """Edge case: only live reservations, from today on, of this package are listed."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
    other = await _stored_package(db_session, AvailabilityMode.always, [])
    tourist = await persist_user()
    await _hold(
        db_session,
        other if elsewhere else package,
        tourist,
        day,
        status=status,
        expires_at=expires_at,
    )

    response = await _put(
        client, admin_headers, package.id, {"availability_windows": [_window(DEC_15, DEC_20)]}
    )

    assert response.status_code == 200
    assert response.json()["reservations_left_outside"] == []


async def test_an_edit_that_keeps_the_windows_still_lists_what_was_left_outside(
    client, db_session, admin_headers, persist_user
):
    """Edge case: the list is the state after the edit; a price change shows it again."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_20)])
    tourist = await persist_user()
    outside = await _hold(db_session, package, tourist, date(2026, 12, 25))

    response = await _put(client, admin_headers, package.id, {"base_price": 60000})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()["reservations_left_outside"]] == [outside]


async def test_switching_to_always_leaves_no_reservation_outside(
    client, db_session, admin_headers, persist_user
):
    """Edge case: a package in always offers every day, so nothing is left outside."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_20)])
    tourist = await persist_user()
    await _hold(db_session, package, tourist, date(2026, 12, 25))

    response = await _put(client, admin_headers, package.id, {"availability_mode": "always"})

    assert response.status_code == 200
    assert response.json()["reservations_left_outside"] == []


async def test_switching_to_always_deletes_the_windows(client, db_session, admin_headers):
    """Happy path: always and windows do not coexist; the switch audits both changes."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_15, DEC_31)])

    response = await _put(client, admin_headers, package.id, {"availability_mode": "always"})

    assert response.status_code == 200
    answer = response.json()
    assert (answer["availability_mode"], answer["availability_windows"]) == ("always", [])
    assert await _stored_windows(db_session) == []
    await db_session.refresh(package)
    assert package.availability_mode is AvailabilityMode.always
    assert [row.changes for row in await _audit_rows(db_session)] == [
        {
            "availability_mode": {"old": "date_ranges", "new": "always"},
            "availability_windows": {"old": [_window(DEC_15, DEC_31)], "new": []},
        }
    ]


async def test_switching_to_date_ranges_needs_and_stores_new_windows(
    client, db_session, admin_headers
):
    """Happy path: a package in always moves to date_ranges with windows that open from today."""
    package = await _stored_package(db_session, AvailabilityMode.always, [])
    body = {"availability_mode": "date_ranges", "availability_windows": [_window(DEC_20, DEC_31)]}

    response = await _put(client, admin_headers, package.id, body)

    assert response.status_code == 200
    assert await _stored_windows(db_session) == [(package.id, DEC_20, DEC_31)]
    assert [row.changes for row in await _audit_rows(db_session)] == [
        {
            "availability_mode": {"old": "always", "new": "date_ranges"},
            "availability_windows": {"old": [], "new": [_window(DEC_20, DEC_31)]},
        }
    ]


async def test_resending_the_same_windows_in_another_order_changes_nothing(
    client, db_session, admin_headers
):
    """Edge case: the list is compared by first day; the same windows are no change (ADR-0021)."""
    package = await _stored_package(
        db_session, AvailabilityMode.date_ranges, [(DEC_15, DEC_20), (JAN_5, JAN_10)]
    )
    body = {
        "availability_mode": "date_ranges",
        "availability_windows": [_window(JAN_5, JAN_10), _window(DEC_15, DEC_20)],
    }

    response = await _put(client, admin_headers, package.id, body)

    assert response.status_code == 200
    assert response.json()["availability_windows"] == [
        _window(DEC_15, DEC_20),
        _window(JAN_5, JAN_10),
    ]
    assert await _stored_windows(db_session) == [
        (package.id, DEC_15, DEC_20),
        (package.id, JAN_5, JAN_10),
    ]
    assert await _audit_rows(db_session) == []


@pytest.mark.parametrize(
    ("body", "mode", "kept"),
    [
        pytest.param(
            {"availability_windows": [_window(DEC_20, DEC_31)]},
            AvailabilityMode.date_ranges,
            [(DEC_20, DEC_31)],
            id="with-windows",
        ),
        pytest.param({"availability_mode": "always"}, AvailabilityMode.always, [], id="to-always"),
    ],
)
async def test_an_update_that_leaves_the_package_valid_is_accepted_whole(
    client, db_session, admin_headers, body, mode, kept
):
    """Edge case: a package in date_ranges without windows (after BE-73, only SQL leaves one)
    takes an update that leaves it valid, the other fields included (P6 b)."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [])

    response = await _put(client, admin_headers, package.id, {**body, "party_size": 6})

    assert response.status_code == 200
    assert response.json()["party_size"] == 6
    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in kept]
    await db_session.refresh(package)
    assert (package.availability_mode, package.party_size) == (mode, 6)


@pytest.mark.parametrize(
    ("mode", "spans", "body"),
    [
        pytest.param(
            AvailabilityMode.date_ranges,
            [(DEC_1, DEC_31)],
            {"availability_windows": [_window(date(2026, 11, 25), DEC_31)]},
            id="d11-stretch-into-november",
        ),
        pytest.param(
            AvailabilityMode.date_ranges,
            [(DEC_20, DEC_31)],
            {"availability_windows": [_window(DEC_1, date(2026, 12, 10)), _window(DEC_20, DEC_31)]},
            id="d11-add-a-window-that-already-passed",
        ),
        pytest.param(
            AvailabilityMode.date_ranges,
            [(DEC_15, DEC_31)],
            {"availability_windows": []},
            id="date-ranges-left-without-windows",
        ),
        pytest.param(
            AvailabilityMode.always,
            [],
            {"availability_mode": "date_ranges"},
            id="date-ranges-without-windows-from-always",
        ),
        pytest.param(
            AvailabilityMode.always,
            [],
            {"availability_windows": [_window(DEC_20, DEC_31)]},
            id="windows-on-a-package-in-always",
        ),
        pytest.param(
            AvailabilityMode.date_ranges,
            [(DEC_15, DEC_31)],
            {"availability_mode": "always", "availability_windows": [_window(DEC_15, DEC_31)]},
            id="always-with-windows",
        ),
        pytest.param(
            AvailabilityMode.date_ranges,
            [],
            {"party_size": 6},
            id="p6-a-package-left-without-windows",
        ),
        pytest.param(
            AvailabilityMode.always,
            [(DEC_20, DEC_31)],
            {"party_size": 6},
            id="p12-a-package-in-always-with-windows",
        ),
    ],
)
async def test_update_that_breaks_an_availability_rule_is_400_and_changes_nothing(
    client, db_session, admin_headers, storage, mode, spans, body
):
    """Unhappy path: 400 before any change or CDN call, even with new images in the body."""
    package = await _stored_package(db_session, mode, spans)

    response = await _put(client, admin_headers, package.id, {**body, "image_urls": [TEMP_URL]})

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}
    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
    await db_session.refresh(package)
    assert package.availability_mode is mode
    assert await _audit_rows(db_session) == []
    storage.promote_to_permanent.assert_not_awaited()
    storage.delete_image.assert_not_awaited()


@pytest.mark.parametrize(
    ("body", "field"),
    [
        pytest.param({"availability_mode": None}, "availability_mode", id="mode-null"),
        pytest.param({"availability_windows": None}, "availability_windows", id="windows-null"),
        pytest.param(
            {"availability_windows": [_window(DEC_15, DEC_20), _window(DEC_20, DEC_31)]},
            "availability_windows",
            id="windows-share-a-day",
        ),
    ],
)
async def test_update_with_a_malformed_availability_is_422_and_changes_nothing(
    client, db_session, admin_headers, body, field
):
    """Unhappy path: null on the mode or the list, or two windows sharing a day (ADR-0020)."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_15, DEC_31)])

    response = await _put(client, admin_headers, package.id, body)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [field]
    assert await _stored_windows(db_session) == [(package.id, DEC_15, DEC_31)]
    assert await _audit_rows(db_session) == []


# === A malformed package: in date_ranges without windows, or in always with windows ===
# After BE-73 only SQL leaves one. The API does not operate on it until a request fixes it, and
# reading it never fails (docs/deuda/BE-73/verificacion.md, addendum 3).


@pytest.mark.parametrize(
    ("spans", "body", "audits"),
    [
        pytest.param(
            [(DEC_20, DEC_31)],
            {"availability_windows": []},
            [{"availability_windows": {"old": [_window(DEC_20, DEC_31)], "new": []}}],
            id="p12-an-empty-list",
        ),
        pytest.param(
            [(DEC_20, DEC_31)],
            {"availability_mode": "always"},
            [{"availability_windows": {"old": [_window(DEC_20, DEC_31)], "new": []}}],
            id="p12-naming-always",
        ),
        pytest.param([], {"availability_windows": []}, [], id="an-empty-list-on-a-valid-package"),
    ],
)
async def test_an_empty_list_or_always_leaves_a_package_in_always_without_windows(
    client, db_session, admin_headers, spans, body, audits
):
    """Happy path and edge case: [] or naming always deletes the windows of a package in always,
    with their audit row; [] on one without windows changes nothing and writes no row (P12 b)."""
    package = await _stored_package(db_session, AvailabilityMode.always, spans)

    response = await _put(client, admin_headers, package.id, body)

    assert response.status_code == 200
    answer = response.json()
    assert (answer["availability_mode"], answer["availability_windows"]) == ("always", [])
    assert await _stored_windows(db_session) == []
    await db_session.refresh(package)
    assert package.availability_mode is AvailabilityMode.always
    assert [row.changes for row in await _audit_rows(db_session)] == audits


@pytest.mark.parametrize(
    "spans",
    [
        pytest.param([(DEC_20, DEC_31)], id="windows-ahead"),
        pytest.param([(DEC_1, date(2026, 12, 10))], id="windows-that-already-passed"),
    ],
)
async def test_naming_date_ranges_keeps_the_windows_of_a_package_in_always(
    client, db_session, admin_headers, spans
):
    """Edge case: no rule of its own, the general one (P12 b). The package keeps date_ranges and
    its stored windows; that opens no day, so it is valid even if they already passed."""
    package = await _stored_package(db_session, AvailabilityMode.always, spans)

    response = await _put(client, admin_headers, package.id, {"availability_mode": "date_ranges"})

    assert response.status_code == 200
    assert response.json()["availability_windows"] == [_window(s, e) for s, e in spans]
    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
    await db_session.refresh(package)
    assert package.availability_mode is AvailabilityMode.date_ranges
    assert [row.changes for row in await _audit_rows(db_session)] == [
        {"availability_mode": {"old": "always", "new": "date_ranges"}}
    ]


@pytest.mark.parametrize(
    ("mode", "spans", "is_available"),
    [
        pytest.param(AvailabilityMode.date_ranges, [], False, id="date-ranges-without-windows"),
        pytest.param(AvailabilityMode.always, [(DEC_20, DEC_31)], False, id="always-with-windows"),
        pytest.param(AvailabilityMode.date_ranges, [], True, id="already-active"),
    ],
)
async def test_activating_a_malformed_package_is_400_and_changes_nothing(
    client, db_session, admin_headers, mode, spans, is_available
):
    """Unhappy path: activar refuses a package whose mode and windows do not go together, also
    one already active; nothing changes and no audit row is written (P11 b)."""
    package = await _stored_package(db_session, mode, spans, is_available=is_available)

    response = await client.patch(f"/servicios/{package.id}/activar", headers=admin_headers)

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}
    await db_session.refresh(package)
    assert (package.is_available, package.availability_mode) == (is_available, mode)
    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
    assert await _audit_rows(db_session) == []


async def test_activating_a_package_whose_window_already_started_is_accepted(
    client, db_session, admin_headers
):
    """Happy path: activating opens no day, so a window that began before today is no reason to
    refuse it; only the mode and the windows are checked (P11 b)."""
    package = await _stored_package(
        db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)], is_available=False
    )

    response = await client.patch(f"/servicios/{package.id}/activar", headers=admin_headers)

    assert response.status_code == 200
    await db_session.refresh(package)
    assert package.is_available is True
    audits = await _audit_rows(db_session)
    assert [(row.action, row.entity_id) for row in audits] == [
        (AuditAction.ACTIVATE, str(package.id))
    ]


@pytest.mark.parametrize(
    ("mode", "spans"),
    [
        pytest.param(AvailabilityMode.date_ranges, [], id="date-ranges-without-windows"),
        pytest.param(AvailabilityMode.always, [(DEC_20, DEC_31)], id="always-with-windows"),
    ],
)
async def test_a_malformed_package_can_be_deactivated_deleted_and_recovered(
    client, db_session, admin_headers, mode, spans
):
    """Edge case: desactivar, the recycle bin and recuperar check nothing, so a malformed package
    can be withdrawn; recovering it leaves it inactive, waiting to be activated (P11 b)."""
    package = await _stored_package(db_session, mode, spans)
    url = f"/servicios/{package.id}"

    statuses = [
        (await client.patch(f"{url}/desactivar", headers=admin_headers)).status_code,
        (await client.delete(url, headers=admin_headers)).status_code,
        (await client.patch(f"{url}/recuperar", headers=admin_headers)).status_code,
    ]

    assert statuses == [200, 200, 200]
    await db_session.refresh(package)
    assert (package.is_available, package.deleted_at) == (False, None)
    assert package.availability_mode is mode
    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
    assert [row.action for row in await _audit_rows(db_session)] == [
        AuditAction.DEACTIVATE,
        AuditAction.SOFT_DELETE,
        AuditAction.RECOVER,
    ]


# === The minimum lead time: how many days ahead a tourist must book (BE-92) ===


@pytest.mark.parametrize(
    ("sent", "kept"),
    [
        pytest.param({"min_lead_days": 5}, 5, id="sent"),
        pytest.param({}, 1, id="absent-is-one"),
        pytest.param({"min_lead_days": 365}, 365, id="the-longest"),
    ],
)
async def test_create_stores_answers_and_audits_the_lead_time(
    client, db_session, admin_headers, storage, sent, kept
):
    """Happy path and edge cases: the value sent, or 1, is stored, answered and audited."""
    body = {**_create_body("always"), **sent}

    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 201
    created = response.json()
    assert set(created) == DETAIL_KEYS
    assert created["min_lead_days"] == kept
    stored = await db_session.get(TouristService, created["id"])
    assert stored is not None
    assert stored.min_lead_days == kept
    audits = await _audit_rows(db_session)
    assert [row.action for row in audits] == [AuditAction.CREATE]
    changes = audits[0].changes
    assert changes is not None
    assert changes["min_lead_days"] == kept


@pytest.mark.parametrize("value", [0, 366, None, "x"])
async def test_create_with_an_invalid_lead_time_is_422_and_stores_nothing(
    client, db_session, admin_headers, storage, value
):
    """Unhappy path: out of 1 to 365, null or not a number; the answer names the field."""
    body = {**_create_body("always"), "min_lead_days": value}

    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == ["min_lead_days"]
    await _assert_nothing_stored(db_session, storage)


async def test_update_changes_the_lead_time_once_and_the_calendar_follows(
    client, db_session, admin_headers
):
    """Happy path: 1 to 7 is answered and audited; resending 7 writes no other row, and the
    public calendar starts seven days from today."""
    package = await _stored_package(db_session, AvailabilityMode.always, [])

    response = await _put(client, admin_headers, package.id, {"min_lead_days": 7})
    repeated = await _put(client, admin_headers, package.id, {"min_lead_days": 7})
    calendar = await client.get(
        f"/servicios/{package.id}/disponibilidad",
        params={"date_from": DEC_15.isoformat(), "date_to": DEC_31.isoformat()},
    )

    assert (response.status_code, repeated.status_code, calendar.status_code) == (200, 200, 200)
    assert set(response.json()) == UPDATE_KEYS
    assert (response.json()["min_lead_days"], repeated.json()["min_lead_days"]) == (7, 7)
    await db_session.refresh(package)
    assert package.min_lead_days == 7
    assert [(row.action, row.changes) for row in await _audit_rows(db_session)] == [
        (AuditAction.UPDATE, {"min_lead_days": {"old": 1, "new": 7}})
    ]
    assert calendar.json()[0] == (DEC_15 + timedelta(days=7)).isoformat()


@pytest.mark.parametrize("value", [0, 366, None])
async def test_update_with_an_invalid_lead_time_is_422_and_changes_nothing(
    client, db_session, admin_headers, value
):
    """Unhappy path: out of 1 to 365, or an explicit null (ADR-0020)."""
    package = await _stored_package(db_session, AvailabilityMode.always, [], min_lead_days=7)

    response = await _put(client, admin_headers, package.id, {"min_lead_days": value})

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == ["min_lead_days"]
    await db_session.refresh(package)
    assert package.min_lead_days == 7
    assert await _audit_rows(db_session) == []


async def test_update_without_the_lead_time_keeps_it(client, db_session, admin_headers):
    """Edge case: an absent field means it does not change (ADR-0020)."""
    package = await _stored_package(db_session, AvailabilityMode.always, [], min_lead_days=7)

    response = await _put(client, admin_headers, package.id, {"party_size": 6})

    assert response.status_code == 200
    assert response.json()["min_lead_days"] == 7
    await db_session.refresh(package)
    assert (package.min_lead_days, package.party_size) == (7, 6)
    assert [row.changes for row in await _audit_rows(db_session)] == [
        {"party_size": {"old": 4, "new": 6}}
    ]


async def test_the_catalog_reads_a_stored_lead_time_above_the_limit(client, db_session):
    """Edge case: the answers carry no input rule, so an off-rule row is still read (A9)."""
    package = await _stored_package(db_session, AvailabilityMode.always, [], min_lead_days=400)

    response = await client.get("/servicios/")

    assert response.status_code == 200
    assert [(item["id"], item["min_lead_days"]) for item in response.json()] == [(package.id, 400)]


async def test_raising_the_lead_time_keeps_the_live_reservations(
    client, db_session, admin_headers, persist_user
):
    """Edge case: whoever booked with the earlier lead time keeps the reservation, and the
    answer does not list it: the package still offers its date."""
    package = await _stored_package(db_session, AvailabilityMode.always, [])
    tourist = await persist_user()
    held = await _hold(db_session, package, tourist, DEC_20)

    response = await _put(client, admin_headers, package.id, {"min_lead_days": 10})

    assert response.status_code == 200
    answer = response.json()
    assert (answer["min_lead_days"], answer["reservations_left_outside"]) == (10, [])
    assert await _reservation_rows(db_session) == [(held, DEC_20, ReservationStatus.pending)]


def test_the_longest_lead_time_is_the_booking_horizon():
    """Edge case: schemas cannot import from services, so only this test keeps both equal."""
    assert service_schemas.MAX_LEAD_DAYS == availability_rules.OFFER_HORIZON_DAYS


@pytest.mark.parametrize(
    ("window", "min_lead_days"),
    [
        pytest.param(_window(date(2027, 1, 1), JAN_5), 30, id="all-within-the-lead-time"),
        pytest.param(_window(DEC_15, DEC_15), 1, id="only-today-with-an-explicit-one"),
    ],
)
async def test_create_with_a_lead_time_that_leaves_no_bookable_day_is_409(
    client, db_session, admin_headers, storage, window, min_lead_days
):
    """Unhappy path: the package would be on sale and impossible to book; nothing is stored and
    no image is promoted (ADR-0038)."""
    body = {**_create_body("date_ranges", [window]), "min_lead_days": min_lead_days}

    response = await client.post("/servicios/", json=body, headers=admin_headers)

    assert response.status_code == 409
    assert set(response.json()) == {"detail"}
    await _assert_nothing_stored(db_session, storage)


@pytest.mark.parametrize(
    ("mode", "spans", "body"),
    [
        pytest.param(
            AvailabilityMode.date_ranges,
            [(JAN_5, JAN_10)],
            {"min_lead_days": 30},
            id="over-the-stored-window",
        ),
        pytest.param(
            AvailabilityMode.always,
            [],
            {
                "min_lead_days": 30,
                "availability_mode": "date_ranges",
                "availability_windows": [_window(JAN_5, JAN_10)],
            },
            id="over-the-mode-and-window-sent",
        ),
    ],
)
async def test_update_to_a_lead_time_that_leaves_no_bookable_day_is_409(
    client, db_session, admin_headers, storage, mode, spans, body
):
    """Unhappy path: judged with the mode and windows the package would keep, before any change
    or CDN call, even with new images in the body (ADR-0038)."""
    package = await _stored_package(db_session, mode, spans)

    response = await _put(client, admin_headers, package.id, {**body, "image_urls": [TEMP_URL]})

    assert response.status_code == 409
    assert set(response.json()) == {"detail"}
    await db_session.refresh(package)
    assert (package.min_lead_days, package.availability_mode) == (1, mode)
    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
    assert await _audit_rows(db_session) == []
    storage.promote_to_permanent.assert_not_awaited()
    storage.delete_image.assert_not_awaited()


async def test_update_of_the_lead_time_and_a_longer_window_is_accepted(
    client, db_session, admin_headers
):
    """Happy path: the window sent with the lead time is the one that counts, not the stored."""
    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(JAN_5, JAN_10)])
    jan_20 = date(2027, 1, 20)
    body = {"min_lead_days": 30, "availability_windows": [_window(JAN_5, jan_20)]}

    response = await _put(client, admin_headers, package.id, body)

    assert response.status_code == 200
    assert response.json()["min_lead_days"] == 30
    await db_session.refresh(package)
    assert package.min_lead_days == 30
    assert await _stored_windows(db_session) == [(package.id, JAN_5, jan_20)]
    assert [row.changes for row in await _audit_rows(db_session)] == [
        {
            "min_lead_days": {"old": 1, "new": 30},
            "availability_windows": {
                "old": [_window(JAN_5, JAN_10)],
                "new": [_window(JAN_5, jan_20)],
            },
        }
    ]


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({"party_size": 6}, id="absent"),
        pytest.param({"min_lead_days": 30, "party_size": 6}, id="resent-unchanged"),
    ],
)
async def test_update_that_keeps_the_lead_time_is_not_judged_by_it(
    client, db_session, admin_headers, body
):
    """Edge case: a package already left with no bookable day takes any other change, also from
    a form that resends the stored lead time (ADR-0038)."""
    package = await _stored_package(
        db_session, AvailabilityMode.date_ranges, [(JAN_5, JAN_10)], min_lead_days=30
    )

    response = await _put(client, admin_headers, package.id, body)

    assert response.status_code == 200
    assert (response.json()["min_lead_days"], response.json()["party_size"]) == (30, 6)
    await db_session.refresh(package)
    assert (package.min_lead_days, package.party_size) == (30, 6)
    assert [row.changes for row in await _audit_rows(db_session)] == [
        {"party_size": {"old": 4, "new": 6}}
    ]
