"""Integration tests of POST /reservas/{reservation_id}/pagos (BE-16; ADR-0029, ADR-0034).

A tourist starts paying one of their reservations. The rules' clock is fixed at 15 Dec 2026, noon
in Bogotá. Each refusal answers {"detail": text} with the code of ADR-0029 and stores nothing.
Who may call is the inventory's to test (tests/test_route_guards.py).
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.models.audit import AuditAction, AuditLog
from app.models.payment import PaymentAttempt, PaymentStatus
from app.models.reservation import ReservationStatus
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
DAY = date(2027, 1, 20)
WINDOW_ENDS = NOW + timedelta(minutes=20)
ANSWER_KEYS = {"reference", "status", "amount", "expires_at", "checkout_url"}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the payment service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


def _instant(text: str) -> datetime:
    """Reads an instant of the JSON; SQLite gives it back without a zone, and it is UTC (BE-31)."""
    moment = datetime.fromisoformat(text)
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)


async def _attempts(db_session) -> list[PaymentAttempt]:
    """Returns every stored attempt, by id."""
    rows = await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))
    return list(rows.scalars().all())


async def test_a_tourist_starts_paying_a_pending_reservation(
    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
):
    """Happy path: 201 with the pending attempt, its amount, the deadline and the page."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)

    response = await client.post(
        f"/reservas/{reservation.id}/pagos", headers=make_auth_headers(tourist)
    )

    assert response.status_code == 201
    answer = response.json()
    assert set(answer) == ANSWER_KEYS
    [stored] = await _attempts(db_session)
    assert answer["reference"] == stored.reference
    assert (answer["status"], answer["amount"]) == ("pending", "50000.00")
    assert _instant(answer["expires_at"]) == WINDOW_ENDS
    assert answer["checkout_url"] == f"https://pasarela-falsa.invalid/pagar/{stored.reference}"
    assert (stored.reservation_id, stored.status) == (reservation.id, PaymentStatus.pending)
    [log] = (await db_session.execute(select(AuditLog))).scalars().all()
    assert (log.entity_name, log.action, log.performed_by) == (
        "PaymentAttempt",
        AuditAction.CREATE,
        tourist.cedula,
    )


async def test_a_second_call_answers_200_with_the_attempt_that_waits(
    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
):
    """Edge case (ADR-0034): while the attempt has no result, calling again gives it back: 200,
    the same body, and still one attempt and one audit row."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
    url, headers = f"/reservas/{reservation.id}/pagos", make_auth_headers(tourist)

    first = await client.post(url, headers=headers)
    second = await client.post(url, headers=headers)

    assert (first.status_code, second.status_code) == (201, 200)
    assert second.json() == first.json()
    assert len(await _attempts(db_session)) == 1
    assert len((await db_session.execute(select(AuditLog))).scalars().all()) == 1


async def test_after_a_result_the_next_call_answers_201_with_a_new_attempt(
    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
):
    """Happy path (A10, B5): the gateway declined the first attempt; the next call starts
    another, with its own reference, and both are kept."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
    url, headers = f"/reservas/{reservation.id}/pagos", make_auth_headers(tourist)
    first = await client.post(url, headers=headers)
    [declined] = await _attempts(db_session)
    declined.status = PaymentStatus.declined
    await db_session.commit()

    second = await client.post(url, headers=headers)

    assert second.status_code == 201
    assert second.json()["reference"] != first.json()["reference"]
    assert [row.status for row in await _attempts(db_session)] == [
        PaymentStatus.declined,
        PaymentStatus.pending,
    ]


async def test_the_contract_documents_both_answers(client):
    """Edge case: the OpenAPI document gives the client both codes, with the same body."""
    response = await client.get("/openapi.json")

    answers = response.json()["paths"]["/reservas/{reservation_id}/pagos"]["post"]["responses"]
    assert {"200", "201"} <= set(answers)
    assert answers["200"]["content"] == answers["201"]["content"]


async def test_another_tourists_reservation_answers_as_one_that_does_not_exist(
    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
):
    """Unhappy path (B6): same code and same body as an unknown id; nothing of the owner shows."""
    owner, intruder = await persist_user(), await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, owner, day=DAY, expires_at=WINDOW_ENDS)
    headers = make_auth_headers(intruder)

    foreign = await client.post(f"/reservas/{reservation.id}/pagos", headers=headers)
    unknown = await client.post(f"/reservas/{reservation.id + 1}/pagos", headers=headers)

    assert (foreign.status_code, unknown.status_code) == (404, 404)
    assert foreign.json() == unknown.json()
    assert set(foreign.json()) == {"detail"}
    assert owner.cedula not in foreign.text
    assert await _attempts(db_session) == []


@pytest.mark.parametrize(
    ("status", "expires_at", "package_state"),
    [
        (ReservationStatus.pending, NOW, {}),
        (ReservationStatus.confirmed, WINDOW_ENDS, {}),
        (ReservationStatus.pending, WINDOW_ENDS, {"is_available": False}),
        (ReservationStatus.pending, WINDOW_ENDS, {"deleted_at": NOW - timedelta(hours=1)}),
    ],
    ids=["window-ended", "paid", "inactive-package", "package-in-the-recycle-bin"],
)
async def test_a_reservation_that_cannot_be_paid_answers_409(
    client,
    db_session,
    persist_package,
    persist_user,
    persist_reservation,
    make_auth_headers,
    status,
    expires_at,
    package_state,
):
    """Unhappy path (B4, A4, B2): the state does not allow it now: 409, and nothing is stored."""
    tourist = await persist_user()
    package = await persist_package(**package_state)
    reservation = await persist_reservation(
        package, tourist, day=DAY, expires_at=expires_at, status=status
    )

    response = await client.post(
        f"/reservas/{reservation.id}/pagos", headers=make_auth_headers(tourist)
    )

    assert response.status_code == 409
    assert set(response.json()) == {"detail"}
    assert isinstance(response.json()["detail"], str)
    assert await _attempts(db_session) == []
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


async def test_a_reservation_id_that_is_not_a_number_answers_422(
    client, db_session, persist_user, make_auth_headers
):
    """Edge case: the path parameter is validated before the service is asked."""
    tourist = await persist_user()

    response = await client.post("/reservas/una/pagos", headers=make_auth_headers(tourist))

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == ["reservation_id"]
    assert await _attempts(db_session) == []


async def test_the_amount_is_the_reservations_frozen_price(
    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
):
    """Edge case: a later change to the package's price does not change what the tourist pays."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
    package.base_price = Decimal("90000.00")
    await db_session.commit()

    response = await client.post(
        f"/reservas/{reservation.id}/pagos", headers=make_auth_headers(tourist)
    )

    assert response.status_code == 201
    assert response.json()["amount"] == "50000.00"
