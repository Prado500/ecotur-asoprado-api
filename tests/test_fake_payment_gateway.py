"""Unit tests of the fake payment gateway (BE-16, ADR-0034): it signs, notifies and checks.

No database and no network: the adapter runs in the process. Each refused event raises
InvalidPaymentEventError, the one error the webhook turns into 400, whatever went wrong.
"""

import json
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.adapters.fake_payment_gateway import CHECKSUM_HEADER, FakePaymentGateway
from app.core.exceptions import InvalidPaymentEventError
from app.models.payment import PaymentStatus
from app.services.payment_gateway import PaymentEvent, PaymentGateway, PaymentRequest

SECRET = "unit-test-events-secret"
EVENT = PaymentEvent(
    reference="a" * 32,
    transaction_id="fake-1",
    status=PaymentStatus.approved,
    amount=Decimal("50000.00"),
    payment_method="CARD",
)


@pytest.fixture
def gateway() -> FakePaymentGateway:
    return FakePaymentGateway(SECRET)


def _signed(gateway: FakePaymentGateway, payload: object) -> tuple[dict[str, str], bytes]:
    """Signs any payload with the gateway's secret, so only its content can be refused."""
    body = json.dumps(payload).encode()
    return {CHECKSUM_HEADER: gateway.checksum(body)}, body


def _transaction(**changes: object) -> dict[str, object]:
    """A valid transaction.updated payload, with the given fields of its transaction changed."""
    transaction: dict[str, object] = {
        "id": "fake-1",
        "reference": "a" * 32,
        "status": "APPROVED",
        "amount_in_cents": 5000000,
        "payment_method_type": "CARD",
    }
    transaction.update(changes)
    return {"event": "transaction.updated", "data": {"transaction": transaction}}


def test_the_fake_gateway_implements_the_port() -> None:
    """Happy path: the adapter has the port's two methods; mypy checks their signatures."""
    port: PaymentGateway = FakePaymentGateway(SECRET)

    assert callable(port.start_payment)
    assert callable(port.interpret_event)


def test_start_payment_gives_a_page_that_never_resolves(gateway: FakePaymentGateway) -> None:
    """Happy path: the fake page is named by the reference, under the .invalid domain."""
    request = PaymentRequest("b" * 32, Decimal("50000.00"), datetime(2026, 12, 18, tzinfo=UTC), 31)

    checkout = gateway.start_payment(request)

    assert checkout.url == f"https://pasarela-falsa.invalid/pagar/{'b' * 32}"


@pytest.mark.parametrize("status", list(PaymentStatus))
def test_a_notice_reads_back_as_the_same_event(
    gateway: FakePaymentGateway, status: PaymentStatus
) -> None:
    """Happy path: what the gateway notifies, it reads back, for each of the five results."""
    event = EVENT._replace(status=status)

    headers, body = gateway.notice(event)

    assert gateway.interpret_event(headers, body) == event


def test_a_notice_has_the_shape_of_a_wompi_transaction_event(
    gateway: FakePaymentGateway,
) -> None:
    """Edge case: the body is Wompi's transaction.updated, the amount in cents."""
    headers, body = gateway.notice(EVENT)

    assert json.loads(body) == _transaction()
    assert headers == {CHECKSUM_HEADER: gateway.checksum(body)}


def test_the_checksum_header_is_found_whatever_its_case(gateway: FakePaymentGateway) -> None:
    """Edge case: header names are case-insensitive, and the server writes them in lower case."""
    _, body = gateway.notice(EVENT)

    assert gateway.interpret_event({"x-event-checksum": gateway.checksum(body)}, body) == EVENT


def test_cents_become_pesos_with_two_decimals(gateway: FakePaymentGateway) -> None:
    """Edge case: 12345 cents are 123.45 pesos, kept exactly as the column stores them."""
    headers, body = _signed(gateway, _transaction(amount_in_cents=12345))

    assert gateway.interpret_event(headers, body).amount == Decimal("123.45")


def test_an_event_signed_with_another_secret_is_refused(gateway: FakePaymentGateway) -> None:
    """Unhappy path: an impostor who does not know the secret cannot sign an event."""
    headers, body = FakePaymentGateway("another-secret").notice(EVENT)

    with pytest.raises(InvalidPaymentEventError):
        gateway.interpret_event(headers, body)


def test_an_event_changed_after_signing_is_refused(gateway: FakePaymentGateway) -> None:
    """Unhappy path: the signature covers the whole body; changing the result breaks it."""
    headers, body = gateway.notice(EVENT._replace(status=PaymentStatus.declined))

    with pytest.raises(InvalidPaymentEventError):
        gateway.interpret_event(headers, body.replace(b"DECLINED", b"APPROVED"))


@pytest.mark.parametrize(
    "headers",
    [{}, {CHECKSUM_HEADER: ""}, {CHECKSUM_HEADER: "ñ" * 64}],
    ids=["missing", "empty", "not-ascii"],
)
def test_an_event_without_a_valid_checksum_is_refused(
    gateway: FakePaymentGateway, headers: dict[str, str]
) -> None:
    """Unhappy path: no header, an empty one, or one that is not even ASCII: refused, no crash."""
    _, body = gateway.notice(EVENT)

    with pytest.raises(InvalidPaymentEventError):
        gateway.interpret_event(headers, body)


@pytest.mark.parametrize(
    "payload",
    [
        {"event": "nequi_token.updated", "data": _transaction()["data"]},
        {"event": "transaction.updated", "data": {}},
        _transaction(status="REFUNDED"),
        _transaction(amount_in_cents="5000000"),
        _transaction(amount_in_cents=50000.0),
        _transaction(amount_in_cents=0),
        _transaction(reference=""),
        _transaction(reference="r" * 65),
        _transaction(id=None),
        _transaction(payment_method_type="M" * 51),
        ["not", "an", "object"],
    ],
    ids=[
        "other-event",
        "no-transaction",
        "unknown-status",
        "amount-as-text",
        "amount-as-float",
        "zero-amount",
        "empty-reference",
        "reference-too-long",
        "no-transaction-id",
        "method-too-long",
        "not-an-object",
    ],
)
def test_a_signed_event_the_app_cannot_read_is_refused(
    gateway: FakePaymentGateway, payload: object
) -> None:
    """Unhappy path: signed, but not a transaction.updated with every field the app stores."""
    headers, body = _signed(gateway, payload)

    with pytest.raises(InvalidPaymentEventError):
        gateway.interpret_event(headers, body)


def test_a_signed_body_that_is_not_json_is_refused(gateway: FakePaymentGateway) -> None:
    """Edge case: a body that is not JSON at all, even signed, is refused and not a crash."""
    body = b"status=APPROVED"

    with pytest.raises(InvalidPaymentEventError):
        gateway.interpret_event({CHECKSUM_HEADER: gateway.checksum(body)}, body)
