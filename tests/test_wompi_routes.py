"""Integration tests of the two payment routes with Wompi as the gateway (BE-27, ADR-0035).

The settings name Wompi, with the suite's invented keys, and the test signs each event as Wompi
does (make_wompi_event); there is no network. What the routes do with a payment is the same with
any gateway and is tested with the fake one (test_payment_start_route, test_payment_webhook_route).
The clock is fixed at 15 Dec 2026, noon in Bogotá.
"""

from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from urllib.parse import parse_qsl, urlsplit

import pytest
from sqlalchemy import select

from app.adapters.fake_payment_gateway import FakePaymentGateway
from app.adapters.wompi_payment_gateway import WompiPaymentGateway
from app.api.dependencies import get_payment_gateway
from app.core.config import Settings, get_settings
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.payment import PaymentAttempt, PaymentStatus
from app.services import availability_rules
from app.services.payment_gateway import PaymentEvent

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
DAY = date(2027, 1, 20)


def _wompi_settings() -> Settings:
    """The suite's settings with Wompi as the gateway (ADR-0013, form b)."""
    return get_settings().model_copy(update={"payment_gateway": "wompi"})


def _returning_settings() -> Settings:
    """Wompi's settings, with the way back on and a client whose routes need /#."""
    return _wompi_settings().model_copy(
        update={"payment_return_enabled": True, "frontend_url": "https://front.example/#"}
    )


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation and payment services read."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def wompi_client(client):
    """The suite's client, over an app whose settings name Wompi; client clears the override."""
    app.dependency_overrides[get_settings] = _wompi_settings
    return client


@pytest.fixture
async def booking(wompi_client, persist_package, persist_user, make_auth_headers):
    """A tourist books a package: their headers and the reservation's id."""
    headers = make_auth_headers(await persist_user())
    package = await persist_package()
    booked = await wompi_client.post(
        "/reservas/",
        json={"service_id": package.id, "reservation_date": DAY.isoformat()},
        headers=headers,
    )
    return headers, booked.json()["id"]


@pytest.fixture
async def paying(wompi_client, booking):
    """That tourist starts paying: their headers, the reservation's id and the answer of the
    start."""
    headers, reservation_id = booking
    started = await wompi_client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
    return headers, reservation_id, started


async def _reservation_status(client, headers) -> str:
    """The status the tourist sees of their only reservation."""
    [row] = (await client.get("/reservas/mias", headers=headers)).json()
    status: str = row["status"]
    return status


async def _attempt_status(db_session) -> PaymentStatus:
    """The stored status of the only attempt."""
    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
    status: PaymentStatus = attempt.status
    return status


async def _audit_updates(db_session) -> list[tuple[str, str]]:
    """The UPDATE audit rows, as (entity, author), in order."""
    rows = await db_session.execute(
        select(AuditLog).where(AuditLog.action == AuditAction.UPDATE).order_by(AuditLog.id)
    )
    return [(log.entity_name, log.performed_by) for log in rows.scalars()]


def test_the_settings_choose_the_fake_gateway() -> None:
    """Happy path: fake, the suite's value, with the secret of the fake's events."""
    settings = get_settings()

    gateway = get_payment_gateway(settings)

    assert isinstance(gateway, FakePaymentGateway)
    assert gateway.events_secret == settings.payment_events_secret


def test_the_settings_choose_wompi_with_its_own_keys() -> None:
    """Happy path: wompi, each key in its place; none is the fake's secret."""
    settings = _wompi_settings()

    gateway = get_payment_gateway(settings)

    assert isinstance(gateway, WompiPaymentGateway)
    assert (gateway.public_key, gateway.integrity_secret, gateway.events_secret) == (
        settings.wompi_public_key,
        settings.wompi_integrity_secret,
        settings.wompi_events_secret,
    )


@pytest.mark.parametrize(
    ("settings", "return_url"),
    [
        (_returning_settings, "https://front.example/#/mis-reservas"),
        (_wompi_settings, None),
    ],
    ids=["return-on", "return-off"],
)
def test_the_settings_give_wompi_the_way_back(
    settings: Callable[[], Settings], return_url: str | None
) -> None:
    """Happy path and its switch: the address of the settings; none with the return off."""
    gateway = get_payment_gateway(settings())

    assert isinstance(gateway, WompiPaymentGateway)
    assert gateway.return_url == return_url


async def test_starting_a_payment_gives_wompis_page_and_again_the_same(wompi_client, paying):
    """Happy path: 201 with Wompi's page for the attempt; the open one is given back, 200, with
    the same address, though the database wrote its deadline."""
    headers, reservation_id, started = paying

    again = await wompi_client.post(f"/reservas/{reservation_id}/pagos", headers=headers)

    assert (started.status_code, again.status_code) == (201, 200)
    assert again.json() == started.json()
    page = urlsplit(started.json()["checkout_url"])
    assert (page.scheme, page.netloc, page.path) == ("https", "checkout.wompi.co", "/p/")
    carried = dict(parse_qsl(page.query))
    assert carried["reference"] == started.json()["reference"]
    assert carried["amount-in-cents"] == "5000000"
    assert carried["expiration-time"] == "2026-12-15T17:30:00.000Z"


async def test_wompis_page_brings_the_tourist_back_to_that_reservation(wompi_client, booking):
    """Happy path (ADR-0046): 201 with a page whose way back names the reservation being paid;
    the open attempt is given back, 200, with the same address."""
    app.dependency_overrides[get_settings] = _returning_settings
    headers, reservation_id = booking

    started = await wompi_client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
    again = await wompi_client.post(f"/reservas/{reservation_id}/pagos", headers=headers)

    assert (started.status_code, again.status_code) == (201, 200)
    assert again.json() == started.json()
    carried = dict(parse_qsl(urlsplit(started.json()["checkout_url"]).query))
    assert carried["redirect-url"] == f"https://front.example/#/mis-reservas/{reservation_id}"


async def test_an_approved_event_confirms_the_reservation(
    wompi_client, db_session, paying, make_wompi_event
):
    """Happy path: Wompi notifies the approval; the tourist sees the reservation paid."""
    headers, _, started = paying
    event = make_wompi_event(
        get_settings().wompi_events_secret, reference=started.json()["reference"]
    )

    response = await wompi_client.post("/pagos/eventos", json=event)

    assert response.status_code == 200
    assert set(response.json()) == {"success", "message"}
    assert response.json()["success"] is True
    assert await _reservation_status(wompi_client, headers) == "confirmed"
    assert await _attempt_status(db_session) is PaymentStatus.approved
    assert await _audit_updates(db_session) == [
        ("Reservation", "system"),
        ("PaymentAttempt", "system"),
    ]


async def test_a_declined_event_leaves_the_reservation_pending(
    wompi_client, db_session, paying, make_wompi_event
):
    """Edge case: the attempt says it was declined, and the reservation waits for another."""
    headers, _, started = paying
    event = make_wompi_event(
        get_settings().wompi_events_secret,
        reference=started.json()["reference"],
        status="DECLINED",
    )

    response = await wompi_client.post("/pagos/eventos", json=event)

    assert response.status_code == 200
    assert await _reservation_status(wompi_client, headers) == "pending"
    assert await _attempt_status(db_session) is PaymentStatus.declined


async def test_a_signed_event_of_another_kind_answers_200_and_changes_nothing(
    wompi_client, db_session, paying, make_wompi_event
):
    """Edge case (B4): it is not about a payment; a 200, so that Wompi does not send it again."""
    headers, _, _ = paying
    event = make_wompi_event(get_settings().wompi_events_secret, kind="nequi_token.updated")

    response = await wompi_client.post("/pagos/eventos", json=event)

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert await _reservation_status(wompi_client, headers) == "pending"
    assert await _attempt_status(db_session) is PaymentStatus.pending
    assert await _audit_updates(db_session) == []


@pytest.mark.parametrize("forger", ["another-secret", "the-fake-gateway"])
async def test_an_event_wompi_did_not_sign_answers_400_and_changes_nothing(
    wompi_client, db_session, paying, make_wompi_event, forger
):
    """Unhappy path: signed with another secret, or by the fake gateway with its real secret,
    which confirms nothing where the gateway is Wompi."""
    headers, _, started = paying
    reference = started.json()["reference"]
    if forger == "another-secret":
        response = await wompi_client.post(
            "/pagos/eventos", json=make_wompi_event("another-secret", reference=reference)
        )
    else:
        fake = FakePaymentGateway(get_settings().payment_events_secret)
        notice_headers, body = fake.notice(
            PaymentEvent(reference, "fake-1", PaymentStatus.approved, Decimal("50000.00"), "CARD")
        )
        response = await wompi_client.post("/pagos/eventos", content=body, headers=notice_headers)

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}
    assert await _reservation_status(wompi_client, headers) == "pending"
    assert await _attempt_status(db_session) is PaymentStatus.pending
    assert await _audit_updates(db_session) == []
