"""Tests of the two routes that serve the detail of one reservation (BE-95; ADR-0042).

The payments that were not approved, in a list apart, are BE-105's (ADR-0046).

GET /reservas/mias/{reservation_id} is for its tourist, and GET /reservas/{reservation_id} for an
admin or a superadmin. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá, and the gateway
is the fake one, with the suite's events secret. The 401 and the 403 of the other roles are the
inventory's to test (tests/test_route_guards.py); what the service reads,
tests/test_reservation_detail_service.py's.
"""

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import event

from app.adapters.fake_payment_gateway import FakePaymentGateway
from app.core.config import get_settings
from app.main import app
from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import Reservation, ReservationStatus
from app.models.user import User, UserRole
from app.services import availability_rules
from app.services.payment_gateway import PaymentEvent

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
WINDOW_ENDS = NOW + timedelta(minutes=20)
DAY = date(2027, 1, 20)
LARGEST_ID = 2**31 - 1  # the largest an INTEGER column holds
OWN, PLATFORM = "/reservas/mias", "/reservas"

LISTED_KEYS = {
    "id",
    "service_id",
    "service_name",
    "reservation_date",
    "status",
    "total_amount",
    "party_size_snapshot",
    "expires_at",
    "created_at",
}
OWN_KEYS = LISTED_KEYS | {"payments", "unapproved_payments"}
ADMIN_KEYS = LISTED_KEYS | {
    "payments",
    "cedula",
    "first_name",
    "last_name",
    "email",
    "tourist_deleted_at",
    "audit_trail",
}
OWN_PAYMENT_KEYS = {"reference", "gateway_transaction_id", "settled_at", "refund_due"}
UNAPPROVED_PAYMENT_KEYS = {"gateway_transaction_id", "status"}
ADMIN_PAYMENT_KEYS = OWN_PAYMENT_KEYS | {"id", "status", "amount", "payment_method", "created_at"}
AUDIT_KEYS = {
    "id",
    "entity_name",
    "entity_id",
    "action",
    "changes",
    "performed_by",
    "timestamp",
}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the services read."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
async def booked(persist_package, persist_user, persist_reservation) -> tuple[User, Reservation]:
    """A tourist and their pending reservation, within its payment window."""
    tourist = await persist_user(phone="3001234567")
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=WINDOW_ENDS
    )
    return tourist, reservation


@pytest.fixture
async def admin_headers(persist_user, make_auth_headers) -> dict[str, str]:
    """The bearer headers of an admin."""
    headers: dict[str, str] = make_auth_headers(await persist_user(role=UserRole.admin))
    return headers


@pytest.fixture
def isolation_of_reads(db_session) -> Iterator[list[tuple[str, str | None]]]:
    """Records each SELECT any session sends and the isolation level its connection carries.

    The level is the one asked for as an option of the connection: None when nobody asked, or
    when it was asked for with a transaction open, which SQLAlchemy ignores. The requests'
    sessions share the engine with the test's, so their reads are recorded too.

    Yields:
        list[tuple[str, str | None]]: The statements with their level, in order.
    """
    reads: list[tuple[str, str | None]] = []

    def record(conn, _cursor, statement, _parameters, _context, _executemany) -> None:
        if statement.startswith("SELECT"):
            reads.append((statement, conn.get_execution_options().get("isolation_level")))

    engine = db_session.get_bind()
    event.listen(engine, "before_cursor_execute", record)
    yield reads
    event.remove(engine, "before_cursor_execute", record)


async def _pay(
    client, reservation_id: int, headers: dict[str, str], status: PaymentStatus, transaction: str
) -> str:
    """Starts a payment and sends the gateway's signed notice; returns the app's reference."""
    started = await client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
    assert started.status_code == 201
    reference: str = started.json()["reference"]
    gateway = FakePaymentGateway(get_settings().payment_events_secret)
    notice_headers, body = gateway.notice(
        PaymentEvent(reference, transaction, status, Decimal("50000.00"), "CARD")
    )
    noticed = await client.post("/pagos/eventos", content=body, headers=notice_headers)
    assert noticed.status_code == 200
    return reference


# ==========================================
# WHAT EACH READER GETS
# ==========================================


async def test_a_refusal_and_an_approval_read_by_the_tourist_and_by_an_admin(
    client, persist_package, persist_user, make_auth_headers, admin_headers
):
    """Happy path (P1, D3): booked, refused and paid through the API; the exact keys of both."""
    tourist = await persist_user(cedula="1020304050", phone="3001234567")
    headers = make_auth_headers(tourist)
    package = await persist_package()
    booking = await client.post(
        "/reservas/",
        json={"service_id": package.id, "reservation_date": DAY.isoformat()},
        headers=headers,
    )
    reservation_id = booking.json()["id"]
    refused = await _pay(client, reservation_id, headers, PaymentStatus.declined, "tx-1")
    paid = await _pay(client, reservation_id, headers, PaymentStatus.approved, "tx-2")

    own = await client.get(f"{OWN}/{reservation_id}", headers=headers)
    platform = await client.get(f"{PLATFORM}/{reservation_id}", headers=admin_headers)

    assert (own.status_code, platform.status_code) == (200, 200)
    mine, anyones = own.json(), platform.json()
    assert set(mine) == OWN_KEYS
    assert (mine["id"], mine["status"], mine["service_name"]) == (
        reservation_id,
        "confirmed",
        package.name,
    )
    [payment] = mine["payments"]
    assert set(payment) == OWN_PAYMENT_KEYS
    assert (payment["reference"], payment["gateway_transaction_id"], payment["refund_due"]) == (
        paid,
        "tx-2",
        False,
    )
    assert datetime.fromisoformat(payment["settled_at"]).replace(tzinfo=UTC) == NOW
    [unapproved] = mine["unapproved_payments"]
    assert set(unapproved) == UNAPPROVED_PAYMENT_KEYS
    assert (unapproved["gateway_transaction_id"], unapproved["status"]) == ("tx-1", "declined")

    assert set(anyones) == ADMIN_KEYS
    assert (anyones["id"], anyones["status"]) == (reservation_id, "confirmed")
    assert (anyones["cedula"], anyones["first_name"], anyones["last_name"], anyones["email"]) == (
        tourist.cedula,
        tourist.first_name,
        tourist.last_name,
        tourist.email,
    )
    assert anyones["tourist_deleted_at"] is None
    assert all(set(attempt) == ADMIN_PAYMENT_KEYS for attempt in anyones["payments"])
    assert [
        (p["reference"], p["status"], p["gateway_transaction_id"], p["payment_method"])
        for p in anyones["payments"]
    ] == [(refused, "declined", "tx-1", "CARD"), (paid, "approved", "tx-2", "CARD")]
    assert {Decimal(p["amount"]) for p in anyones["payments"]} == {Decimal("50000.00")}

    first, second = (str(p["id"]) for p in anyones["payments"])
    assert all(set(row) == AUDIT_KEYS for row in anyones["audit_trail"])
    assert [
        (row["entity_name"], row["entity_id"], row["action"], row["performed_by"])
        for row in anyones["audit_trail"]
    ] == [
        ("Reservation", str(reservation_id), "CREATE", "1020304050"),
        ("PaymentAttempt", first, "CREATE", "1020304050"),
        ("PaymentAttempt", first, "UPDATE", "system"),
        ("PaymentAttempt", second, "CREATE", "1020304050"),
        ("Reservation", str(reservation_id), "UPDATE", "system"),
        ("PaymentAttempt", second, "UPDATE", "system"),
    ]


async def test_an_expired_reservation_shows_the_payment_to_refund(
    client, db_session, persist_package, persist_reservation, persist_user, make_auth_headers
):
    """Edge case (P1): the column still says pending; the money arrived and is owed."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=DAY, expires_at=NOW
    )
    db_session.add(
        PaymentAttempt(
            reservation_id=reservation.id,
            reference="ref-late",
            status=PaymentStatus.approved,
            amount=Decimal("50000.00"),
            gateway_transaction_id="tx-late",
            refund_due=True,
            settled_at=NOW,
        )
    )
    await db_session.commit()

    response = await client.get(f"{OWN}/{reservation.id}", headers=make_auth_headers(tourist))

    assert response.status_code == 200
    answer = response.json()
    assert answer["status"] == "expired"
    assert [(p["reference"], p["refund_due"]) for p in answer["payments"]] == [("ref-late", True)]
    await db_session.refresh(reservation)
    assert reservation.status is ReservationStatus.pending


async def test_an_attempt_without_a_result_shows_its_empty_fields_to_an_admin(
    client, db_session, booked, make_auth_headers, admin_headers
):
    """Edge case: the three nullable fields go out as null, and the tourist gets two empty lists."""
    tourist, reservation = booked
    db_session.add(
        PaymentAttempt(
            reservation_id=reservation.id,
            reference="ref-open",
            status=PaymentStatus.pending,
            amount=Decimal("50000.00"),
        )
    )
    await db_session.commit()

    own = await client.get(f"{OWN}/{reservation.id}", headers=make_auth_headers(tourist))
    platform = await client.get(f"{PLATFORM}/{reservation.id}", headers=admin_headers)

    assert own.status_code == 200
    assert (own.json()["payments"], own.json()["unapproved_payments"]) == ([], [])
    assert platform.status_code == 200
    [attempt] = platform.json()["payments"]
    assert (attempt["reference"], attempt["status"]) == ("ref-open", "pending")
    assert (
        attempt["gateway_transaction_id"],
        attempt["settled_at"],
        attempt["payment_method"],
    ) == (
        None,
        None,
        None,
    )


async def test_a_refusal_stored_without_its_transaction_goes_out_as_null(
    client, db_session, booked, make_auth_headers
):
    """Edge case (BE-105, A9): the column admits null, so such a row is an answer and not a 500."""
    tourist, reservation = booked
    db_session.add(
        PaymentAttempt(
            reservation_id=reservation.id,
            reference="ref-refused",
            status=PaymentStatus.declined,
            amount=Decimal("50000.00"),
        )
    )
    await db_session.commit()

    response = await client.get(f"{OWN}/{reservation.id}", headers=make_auth_headers(tourist))

    assert response.status_code == 200
    assert response.json()["payments"] == []
    assert response.json()["unapproved_payments"] == [
        {"gateway_transaction_id": None, "status": "declined"}
    ]


# ==========================================
# WHAT IS NOT FOUND, NOT ALLOWED OR MALFORMED
# ==========================================


async def test_another_tourist_reservation_answers_as_one_that_does_not_exist(
    client, booked, persist_user, make_auth_headers
):
    """Unhappy path (P2): 404 and the same body, while its own tourist reads it."""
    tourist, reservation = booked
    stranger = make_auth_headers(await persist_user())

    owner = await client.get(f"{OWN}/{reservation.id}", headers=make_auth_headers(tourist))
    foreign = await client.get(f"{OWN}/{reservation.id}", headers=stranger)
    missing = await client.get(f"{OWN}/{reservation.id + 1}", headers=stranger)

    assert owner.status_code == 200
    assert (foreign.status_code, missing.status_code) == (404, 404)
    assert set(foreign.json()) == {"detail"}
    assert foreign.json() == missing.json()


async def test_an_admin_asking_for_no_reservation_gets_404(client, booked, admin_headers):
    """Unhappy path: the id of no reservation, while the one that exists answers."""
    _, reservation = booked

    found = await client.get(f"{PLATFORM}/{reservation.id}", headers=admin_headers)
    missing = await client.get(f"{PLATFORM}/{reservation.id + 1}", headers=admin_headers)

    assert (found.status_code, missing.status_code) == (200, 404)
    assert set(missing.json()) == {"detail"}


@pytest.mark.parametrize(
    ("path", "role"),
    [
        pytest.param(OWN, UserRole.tourist, id="own"),
        pytest.param(PLATFORM, UserRole.admin, id="platform"),
    ],
)
async def test_an_id_outside_its_column_answers_422_and_the_largest_one_404(
    client, persist_user, make_auth_headers, path: str, role: UserRole
):
    """Unhappy path and edge: PostgreSQL refuses an id over INTEGER, so it never gets there."""
    headers = make_auth_headers(await persist_user(role=role))

    for malformed in (0, -1, LARGEST_ID + 1, 2**63, "una"):
        response = await client.get(f"{path}/{malformed}", headers=headers)
        assert response.status_code == 422, malformed
        assert [e["raw_field"] for e in response.json()["detalle"]] == ["reservation_id"]
    largest = await client.get(f"{path}/{LARGEST_ID}", headers=headers)
    assert largest.status_code == 404


async def test_a_tourist_who_became_an_admin_no_longer_enters_the_tourist_route(
    client, db_session, booked, make_auth_headers
):
    """Edge case (C9): the guard reads the role of today; the admin's route still finds it."""
    account, reservation = booked
    headers = make_auth_headers(account)
    account.role = UserRole.admin
    await db_session.commit()

    own = await client.get(f"{OWN}/{reservation.id}", headers=headers)
    platform = await client.get(f"{PLATFORM}/{reservation.id}", headers=headers)

    assert own.status_code == 403
    assert (platform.status_code, platform.json()["cedula"]) == (200, account.cedula)


# ==========================================
# HOW THE ROUTES READ, AND THE CONTRACT
# ==========================================


async def test_after_the_guard_every_read_of_a_detail_runs_in_the_snapshot(
    client, booked, make_auth_headers, admin_headers, isolation_of_reads
):
    """Edge case (E1): with the real guard, only the read of the account is outside."""
    tourist, reservation = booked
    for path, headers, tables in [
        (OWN, make_auth_headers(tourist), {"reservations", "payment_attempts"}),
        (PLATFORM, admin_headers, {"reservations", "payment_attempts", "audit_logs"}),
    ]:
        isolation_of_reads.clear()

        response = await client.get(f"{path}/{reservation.id}", headers=headers)

        assert response.status_code == 200
        (account, level), *reads = isolation_of_reads
        assert "FROM users" in account
        assert level is None
        assert {level for _, level in reads} == {"SERIALIZABLE"}
        for table in tables:
            assert any(f"FROM {table}" in statement for statement, _ in reads)


async def test_the_listings_read_outside_any_snapshot(
    client, booked, make_auth_headers, admin_headers, isolation_of_reads
):
    """Edge case (E1): only a detail asks for the mode, and it does not stay in the connection."""
    tourist, reservation = booked
    own_headers = make_auth_headers(tourist)
    detail = await client.get(f"{OWN}/{reservation.id}", headers=own_headers)
    assert detail.status_code == 200
    isolation_of_reads.clear()

    mine = await client.get(OWN, headers=own_headers)
    everyone = await client.get(f"{PLATFORM}/", headers=admin_headers)

    assert [row["id"] for row in mine.json()] == [reservation.id]
    assert [row["id"] for row in everyone.json()] == [reservation.id]
    assert {level for _, level in isolation_of_reads} == {None}


def test_the_contract_requires_the_lists_and_bounds_the_id():
    """Happy path: no list has a default, so a missing one cannot look like "no payments"."""
    spec = app.openapi()
    schemas = spec["components"]["schemas"]

    for path, answer, lists in [
        (
            f"{OWN}/{{reservation_id}}",
            "OwnReservationDetailResponse",
            {"payments", "unapproved_payments"},
        ),
        (
            f"{PLATFORM}/{{reservation_id}}",
            "AdminReservationDetailResponse",
            {"payments", "audit_trail"},
        ),
    ]:
        operation: dict[str, Any] = spec["paths"][path]["get"]
        content = operation["responses"]["200"]["content"]["application/json"]
        assert content["schema"]["$ref"].endswith(f"/{answer}")
        assert lists <= set(schemas[answer]["required"])
        [parameter] = operation["parameters"]
        assert (parameter["name"], parameter["schema"]["exclusiveMinimum"]) == ("reservation_id", 0)
        assert parameter["schema"]["maximum"] == LARGEST_ID
