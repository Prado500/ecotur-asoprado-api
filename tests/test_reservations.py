"""Integration tests of POST /reservas/ (BE-70; ADR-0028, ADR-0029).

A tourist books a package on a date. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá.
Each rejection answers {"detail": text} with the code of ADR-0029, stores nothing, and never
shows anything of another tourist or of another reservation (decision B5).
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import select

from app.core.config import get_settings
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
from app.models.user import User
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TOMORROW = date(2026, 12, 16)
JANUARY = (date(2027, 1, 5), date(2027, 1, 10))
ANSWER_KEYS = {
    "id",
    "service_id",
    "cedula",
    "reservation_date",
    "status",
    "total_amount",
    "party_size_snapshot",
    "expires_at",
}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


async def _package(
    db_session,
    *,
    mode: AvailabilityMode = AvailabilityMode.always,
    windows: list[tuple[date, date]] | None = None,
    is_available: bool = True,
    deleted_at: datetime | None = None,
) -> TouristService:
    """Commits a package, through the ORM and bypassing every rule, and returns it."""
    package = TouristService(
        name="Ruta De Las Reservas Del Prado",
        base_price=Decimal("50000.00"),
        party_size=4,
        availability_mode=mode,
        is_available=is_available,
        deleted_at=deleted_at,
    )
    package.availability_windows = [
        ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in windows or []
    ]
    db_session.add(package)
    await db_session.commit()
    return package


async def _seed(
    db_session,
    package: TouristService,
    user: User,
    *,
    day: date = TOMORROW,
    status: ReservationStatus = ReservationStatus.pending,
    expires_at: datetime = NOW + timedelta(minutes=10),
) -> int:
    """Commits a reservation, bypassing every rule, and returns its id."""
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


async def _book(client, headers: dict[str, str], body: dict[str, Any]):
    """Sends a booking."""
    return await client.post("/reservas/", json=body, headers=headers)


def _body(package_id: int, day: date = TOMORROW) -> dict[str, Any]:
    """The JSON of a booking."""
    return {"service_id": package_id, "reservation_date": day.isoformat()}


async def _reservation_ids(db_session) -> list[int]:
    """Returns the id of every stored reservation."""
    return list(
        (await db_session.execute(select(Reservation.id).order_by(Reservation.id))).scalars()
    )


async def test_a_tourist_books_and_reads_the_end_of_the_payment_window(
    client, db_session, persist_user, make_auth_headers
):
    """Happy path: 201 with the reservation, the tourist's cedula and the instant to pay by."""
    tourist = await persist_user()
    package = await _package(db_session)

    response = await _book(client, make_auth_headers(tourist), _body(package.id))

    assert response.status_code == 201
    answer = response.json()
    assert answer == {
        "id": answer["id"],
        "service_id": package.id,
        "cedula": tourist.cedula,
        "reservation_date": "2026-12-16",
        "status": "pending",
        "total_amount": "50000.00",
        "party_size_snapshot": 4,
        "expires_at": "2026-12-15T17:30:00Z",
    }
    assert await _reservation_ids(db_session) == [answer["id"]]
    audit = (await db_session.execute(select(AuditLog))).scalars().all()
    assert [(row.entity_id, row.action, row.performed_by) for row in audit] == [
        (str(answer["id"]), AuditAction.CREATE, tourist.cedula)
    ]


async def test_the_payment_window_comes_from_the_settings(
    client, db_session, persist_user, make_auth_headers
):
    """Edge case: with a one-minute window, the answer says one minute from now (decision B3)."""
    tourist = await persist_user()
    package = await _package(db_session)
    short = get_settings().model_copy(update={"reservation_payment_minutes": 1})
    app.dependency_overrides[get_settings] = lambda: short

    response = await _book(client, make_auth_headers(tourist), _body(package.id))

    assert response.status_code == 201
    assert response.json()["expires_at"] == "2026-12-15T17:01:00Z"


@pytest.mark.parametrize(
    "verified_at",
    [pytest.param(None, id="never-verified"), pytest.param(NOW, id="verified")],
)
async def test_an_active_tourist_books_whether_or_not_the_email_was_verified(
    client, db_session, persist_user, make_auth_headers, verified_at
):
    """Edge case (decision B6): the only door is is_active, as in the login."""
    tourist = await persist_user(email_verified_at=verified_at)
    package = await _package(db_session)

    response = await _book(client, make_auth_headers(tourist), _body(package.id))

    assert response.status_code == 201
    assert set(response.json()) == ANSWER_KEYS


async def _other_tourist_holding(db_session, persist_user, package: TouristService) -> User:
    """Persists a tourist with a payable pending reservation of the package, tomorrow."""
    other: User = await persist_user(first_name="Otraturista", last_name="Ajena")
    await _seed(db_session, package, other)
    return other


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        pytest.param("unknown-package", 404, id="unknown-package"),
        pytest.param("today", 400, id="today"),
        pytest.param("past-the-horizon", 400, id="past-the-horizon"),
        pytest.param("inactive", 409, id="inactive"),
        pytest.param("in-the-recycle-bin", 404, id="in-the-recycle-bin"),
        pytest.param("outside-the-windows", 409, id="outside-the-windows"),
        pytest.param("malformed", 409, id="malformed"),
        pytest.param("unpaid-expired", 409, id="three-expired-unpaid"),
        pytest.param("own-pending", 409, id="own-pending"),
        pytest.param("taken", 409, id="date-taken-by-another"),
        pytest.param("taken-and-own-pending", 409, id="both"),
    ],
)
async def test_a_rejection_answers_its_code_and_shows_nobody_else(
    client, db_session, persist_user, make_auth_headers, case, expected
):
    """Unhappy path: the code of ADR-0029, only a detail, and no data of another reservation."""
    tourist = await persist_user()
    states: dict[str, dict[str, Any]] = {
        "inactive": {"is_available": False},
        "in-the-recycle-bin": {"is_available": False, "deleted_at": NOW},
        "outside-the-windows": {"mode": AvailabilityMode.date_ranges, "windows": [JANUARY]},
        "malformed": {"mode": AvailabilityMode.date_ranges},
    }
    state = states.get(case, {})
    package = await _package(db_session, **state)
    elsewhere = await _package(db_session)
    other = await _other_tourist_holding(
        db_session, persist_user, package if case.startswith("taken") else elsewhere
    )
    if case in ("own-pending", "taken-and-own-pending"):
        await _seed(db_session, elsewhere, tourist, day=date(2027, 2, 1))
    if case == "unpaid-expired":
        for n in range(3):
            await _seed(
                db_session,
                elsewhere,
                tourist,
                day=date(2027, 2, 2 + n),
                status=ReservationStatus.expired,
                expires_at=NOW - timedelta(hours=n + 1),
            )
    day = {"today": NOW.date(), "past-the-horizon": date(2027, 12, 16)}.get(case, TOMORROW)
    package_id = 999 if case == "unknown-package" else package.id
    stored = await _reservation_ids(db_session)

    response = await _book(client, make_auth_headers(tourist), _body(package_id, day))

    assert response.status_code == expected
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)
    for private in (other.cedula, other.email, other.first_name, other.last_name):
        assert private not in response.text
    assert await _reservation_ids(db_session) == stored


async def test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist(
    client, db_session, persist_user, make_auth_headers
):
    """Edge case (P3): an id in the recycle bin gets the code and the body of an unknown id, so
    the answer does not tell which ids existed; the route books a package out of the bin."""
    tourist = await persist_user()
    binned = await _package(db_session, is_available=False, deleted_at=NOW)
    live = await _package(db_session)
    headers = make_auth_headers(tourist)

    in_the_bin = await _book(client, headers, _body(binned.id))
    unknown = await _book(client, headers, _body(999))
    booked = await _book(client, headers, _body(live.id))

    assert in_the_bin.status_code == 404
    assert (unknown.status_code, unknown.json()) == (in_the_bin.status_code, in_the_bin.json())
    assert booked.status_code == 201
    assert await _reservation_ids(db_session) == [booked.json()["id"]]


@pytest.mark.parametrize(
    ("body", "fields"),
    [
        pytest.param({}, ["service_id", "reservation_date"], id="empty"),
        pytest.param({"service_id": 1}, ["reservation_date"], id="no-date"),
        pytest.param(
            {"service_id": 1, "reservation_date": "2026-13-40"}, ["reservation_date"], id="bad-date"
        ),
        pytest.param(
            {"service_id": 0, "reservation_date": "2026-12-16"}, ["service_id"], id="service-zero"
        ),
    ],
)
async def test_a_malformed_booking_is_422_and_stores_nothing(
    client, db_session, persist_user, make_auth_headers, body, fields
):
    """Unhappy path: the DTO rejects the body before the service is called."""
    tourist = await persist_user()

    response = await _book(client, make_auth_headers(tourist), body)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == fields
    assert await _reservation_ids(db_session) == []


async def test_the_openapi_publishes_the_route_and_its_bodies(client):
    """Edge case: the contract the client reads: what it sends and what it gets back."""
    spec = (await client.get("/openapi.json")).json()

    post = spec["paths"]["/reservas/"]["post"]
    schemas = spec["components"]["schemas"]
    assert set(post["responses"]) == {"201", "422"}
    assert sorted(schemas["ReservationCreate"]["required"]) == ["reservation_date", "service_id"]
    assert set(schemas["ReservationResponse"]["properties"]) == ANSWER_KEYS
