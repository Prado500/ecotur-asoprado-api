"""Integration tests of POST /pagos/eventos, the payment webhook (BE-16; ADR-0029, ADR-0034).

The gateway is the fake one, with the suite's events secret: the test signs each notice as the
gateway would and sends it as the gateway does, with no token. The clock is fixed at 15 Dec
2026, noon in Bogotá. Who may call is the inventory's to test (tests/test_route_guards.py).
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.adapters.fake_payment_gateway import CHECKSUM_HEADER, FakePaymentGateway
from app.core.config import get_settings
from app.models.audit import AuditAction, AuditLog
from app.models.payment import PaymentAttempt, PaymentStatus
from app.services import availability_rules
from app.services.payment_gateway import PaymentEvent

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
DAY = date(2027, 1, 20)


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation and payment services read."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def gateway() -> FakePaymentGateway:
    """The fake gateway with the secret the app checks, from the suite's settings."""
    return FakePaymentGateway(get_settings().payment_events_secret)


def _notice(
    gateway: FakePaymentGateway,
    reference: str,
    status: PaymentStatus = PaymentStatus.approved,
    transaction_id: str = "fake-1",
) -> tuple[dict[str, str], bytes]:
    """The gateway's signed notice about a transaction of 50 000 pesos, paid by card."""
    event = PaymentEvent(reference, transaction_id, status, Decimal("50000.00"), "CARD")
    return gateway.notice(event)


async def _paying(client, persist_package, persist_user, make_auth_headers):
    """A tourist books a package and starts paying it, through the API; returns what is needed."""
    tourist = await persist_user()
    package = await persist_package()
    headers = make_auth_headers(tourist)
    booked = await client.post(
        "/reservas/",
        json={"service_id": package.id, "reservation_date": DAY.isoformat()},
        headers=headers,
    )
    started = await client.post(f"/reservas/{booked.json()['id']}/pagos", headers=headers)
    return headers, booked.json()["id"], started.json()["reference"]


async def _audit_updates(db_session) -> list[tuple[str, str]]:
    """The UPDATE audit rows, as (entity, author), in order."""
    rows = await db_session.execute(
        select(AuditLog).where(AuditLog.action == AuditAction.UPDATE).order_by(AuditLog.id)
    )
    return [(log.entity_name, log.performed_by) for log in rows.scalars()]


async def test_a_fake_payment_confirms_the_reservation_end_to_end(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers
):
    """Happy path: book, start paying, the gateway notifies approval, the tourist sees it paid."""
    headers, reservation_id, reference = await _paying(
        client, persist_package, persist_user, make_auth_headers
    )
    notice_headers, body = _notice(gateway, reference)

    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)

    assert response.status_code == 200
    answer = response.json()
    assert set(answer) == {"success", "message"}
    assert answer["success"] is True
    mine = await client.get("/reservas/mias", headers=headers)
    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]
    assert await _audit_updates(db_session) == [
        ("Reservation", "system"),
        ("PaymentAttempt", "system"),
    ]


async def test_the_same_notice_twice_answers_200_and_counts_once(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers
):
    """Unhappy path guarded: the gateway sends again; 200 both times, one change."""
    _, _, reference = await _paying(client, persist_package, persist_user, make_auth_headers)
    notice_headers, body = _notice(gateway, reference)

    first = await client.post("/pagos/eventos", content=body, headers=notice_headers)
    second = await client.post("/pagos/eventos", content=body, headers=notice_headers)

    assert (first.status_code, second.status_code) == (200, 200)
    assert first.json() == second.json()
    assert len(await _audit_updates(db_session)) == 2


async def test_a_declined_notice_answers_200_and_leaves_the_reservation_pending(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers
):
    """Edge case (B5): the bank refused; the attempt says so and the reservation waits."""
    headers, reservation_id, reference = await _paying(
        client, persist_package, persist_user, make_auth_headers
    )
    notice_headers, body = _notice(gateway, reference, PaymentStatus.declined)

    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)

    assert response.status_code == 200
    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
    assert attempt.status is PaymentStatus.declined
    mine = await client.get("/reservas/mias", headers=headers)
    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "pending")]


async def test_a_notice_of_an_attempt_nobody_started_answers_200_and_changes_nothing(
    client, db_session, gateway
):
    """Edge case: signed by the gateway, but no attempt has the reference; no retry is wanted."""
    notice_headers, body = _notice(gateway, "f" * 32)

    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)

    assert response.status_code == 200
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


@pytest.mark.parametrize(
    "tamper",
    ["another-secret", "no-checksum", "changed-body"],
)
async def test_a_notice_the_gateway_did_not_sign_answers_400_and_changes_nothing(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers, tamper
):
    """Unhappy path: an impostor's notice, one without a checksum, or one changed on the way."""
    headers, reservation_id, reference = await _paying(
        client, persist_package, persist_user, make_auth_headers
    )
    signer = FakePaymentGateway("another-secret") if tamper == "another-secret" else gateway
    notice_headers, body = _notice(signer, reference, PaymentStatus.declined)
    if tamper == "no-checksum":
        notice_headers = {}
    if tamper == "changed-body":
        body = body.replace(b"DECLINED", b"APPROVED")

    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}
    assert isinstance(response.json()["detail"], str)
    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
    assert attempt.status is PaymentStatus.pending
    mine = await client.get("/reservas/mias", headers=headers)
    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "pending")]


async def test_the_signature_covers_the_body_exactly_as_it_arrived(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers
):
    """Edge case: compact JSON ending in CRLF, as cmd's echo writes it; nothing re-serializes it."""
    headers, reservation_id, reference = await _paying(
        client, persist_package, persist_user, make_auth_headers
    )
    transaction = (
        f'{{"id":"pg-1","reference":"{reference}","status":"APPROVED",'
        '"amount_in_cents":5000000,"payment_method_type":"CARD"}'
    )
    body = f'{{"event":"transaction.updated","data":{{"transaction":{transaction}}}}}\r\n'.encode()

    response = await client.post(
        "/pagos/eventos", content=body, headers={CHECKSUM_HEADER: gateway.checksum(body)}
    )

    assert response.status_code == 200
    mine = await client.get("/reservas/mias", headers=headers)
    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]


async def test_a_signed_body_that_is_not_an_event_answers_400(client, gateway):
    """Unhappy path: the signature is right, but the body is no event the app knows."""
    body = b'{"event": "transaction.updated"}'

    response = await client.post(
        "/pagos/eventos", content=body, headers={CHECKSUM_HEADER: gateway.checksum(body)}
    )

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}


async def test_a_late_approval_with_the_date_taken_answers_200_and_waits_for_a_refund(
    client, db_session, gateway, monkeypatch, persist_package, persist_user, make_auth_headers
):
    """Edge case (B1): the notice is accepted, as any the gateway signed; the refund is BE-71's."""
    tourist, other = await persist_user(), await persist_user()
    package = await persist_package()
    booking = {"service_id": package.id, "reservation_date": DAY.isoformat()}
    headers = make_auth_headers(tourist)
    booked = await client.post("/reservas/", json=booking, headers=headers)
    started = await client.post(f"/reservas/{booked.json()['id']}/pagos", headers=headers)
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW + timedelta(hours=1))
    taken = await client.post("/reservas/", json=booking, headers=make_auth_headers(other))
    notice_headers, body = _notice(gateway, started.json()["reference"])

    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)

    assert (taken.status_code, response.status_code) == (201, 200)
    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
    assert (attempt.status, attempt.refund_due) == (PaymentStatus.approved, True)
    expired = await client.get("/reservas/mias?group=expired", headers=headers)
    assert [(row["id"], row["status"]) for row in expired.json()] == [
        (booked.json()["id"], "expired")
    ]
    assert await _audit_updates(db_session) == [
        ("Reservation", "system"),
        ("PaymentAttempt", "system"),
    ]


async def test_a_payment_made_again_on_a_refused_page_confirms_the_reservation_end_to_end(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers
):
    """Happy path (BE-91): refused, then paid on the same page; 200 both times, two rows of
    the same reference, and the tourist sees the reservation paid."""
    headers, reservation_id, reference = await _paying(
        client, persist_package, persist_user, make_auth_headers
    )
    refused = _notice(gateway, reference, PaymentStatus.declined, "fake-1")
    approved = _notice(gateway, reference, PaymentStatus.approved, "fake-2")

    first = await client.post("/pagos/eventos", content=refused[1], headers=refused[0])
    second = await client.post("/pagos/eventos", content=approved[1], headers=approved[0])

    assert (first.status_code, second.status_code) == (200, 200)
    assert first.json() == second.json()
    rows = (await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))).scalars()
    assert [(row.reference, row.status, row.gateway_transaction_id) for row in rows] == [
        (reference, PaymentStatus.declined, "fake-1"),
        (reference, PaymentStatus.approved, "fake-2"),
    ]
    mine = await client.get("/reservas/mias", headers=headers)
    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]


async def test_paying_the_refused_page_after_opening_another_leaves_nothing_to_pay(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers
):
    """Edge case (C4 of BE-91): "Pagar" after the refusal gives another page (201); the old one
    is paid and confirms the reservation; "Pagar" again answers 409."""
    headers, reservation_id, reference = await _paying(
        client, persist_package, persist_user, make_auth_headers
    )
    refused = _notice(gateway, reference, PaymentStatus.declined, "fake-1")
    await client.post("/pagos/eventos", content=refused[1], headers=refused[0])
    reopened = await client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
    approved = _notice(gateway, reference, PaymentStatus.approved, "fake-2")

    paid = await client.post("/pagos/eventos", content=approved[1], headers=approved[0])

    assert (reopened.status_code, paid.status_code) == (201, 200)
    assert reopened.json()["reference"] != reference
    mine = await client.get("/reservas/mias", headers=headers)
    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]
    again = await client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
    assert again.status_code == 409
    assert set(again.json()) == {"detail"}


async def test_a_notice_of_a_transaction_already_stored_answers_200_and_changes_nothing(
    client, db_session, gateway, persist_package, persist_user, make_auth_headers
):
    """Unhappy path guarded (C2 of BE-91): only an altered notice names another attempt with a
    stored transaction (ADR-0035, point 7); it is a repeated one, and changes nothing."""
    _, reservation_id, reference = await _paying(
        client, persist_package, persist_user, make_auth_headers
    )
    paid = _notice(gateway, reference)
    await client.post("/pagos/eventos", content=paid[1], headers=paid[0])
    db_session.add(
        PaymentAttempt(
            reservation_id=reservation_id,
            reference="e" * 32,
            status=PaymentStatus.pending,
            amount=Decimal("50000.00"),
        )
    )
    await db_session.commit()
    altered = _notice(gateway, "e" * 32)

    response = await client.post("/pagos/eventos", content=altered[1], headers=altered[0])

    assert response.status_code == 200
    assert set(response.json()) == {"success", "message"}
    rows = (await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))).scalars()
    assert [(row.status, row.gateway_transaction_id) for row in rows] == [
        (PaymentStatus.approved, "fake-1"),
        (PaymentStatus.pending, None),
    ]
    assert len(await _audit_updates(db_session)) == 2
