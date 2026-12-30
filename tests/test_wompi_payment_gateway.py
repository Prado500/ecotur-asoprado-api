"""Unit tests of the Wompi adapter (BE-27, ADR-0035): the page it builds, the events it reads.

No database and no network: the adapter calls nothing. The events have the shape of Wompi's page
and are signed by the test (make_wompi_event), with invented secrets. Each refusal raises
InvalidPaymentEventError, the one error the webhook turns into 400, whatever the body brings.
"""

import hashlib
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any
from urllib.parse import parse_qsl, urlsplit

import pytest

from app.adapters.wompi_payment_gateway import WompiPaymentGateway
from app.core.exceptions import InvalidPaymentEventError
from app.models.payment import PaymentStatus
from app.services.payment_gateway import PaymentEvent, PaymentGateway, PaymentRequest

PUBLIC_KEY = "unit-test-public-key"
INTEGRITY_SECRET = "unit-test-integrity-secret"
EVENTS_SECRET = "unit-test-events-secret"
RETURN_URL = "https://front.example/#/mis-reservas"
REFERENCE = "a" * 32
REQUEST = PaymentRequest(
    REFERENCE, Decimal("50000.00"), datetime(2026, 12, 15, 17, 20, 0, 123456, tzinfo=UTC), 31
)

EventFactory = Callable[..., dict[str, Any]]


@pytest.fixture
def gateway() -> WompiPaymentGateway:
    return WompiPaymentGateway(
        public_key=PUBLIC_KEY, integrity_secret=INTEGRITY_SECRET, events_secret=EVENTS_SECRET
    )


@pytest.fixture
def returning_gateway() -> WompiPaymentGateway:
    """The same gateway, with an address the tourist returns to."""
    return WompiPaymentGateway(
        public_key=PUBLIC_KEY,
        integrity_secret=INTEGRITY_SECRET,
        events_secret=EVENTS_SECRET,
        return_url=RETURN_URL,
    )


def _query(url: str) -> dict[str, str]:
    """The data the address of a page carries, decoded."""
    return dict(parse_qsl(urlsplit(url).query, strict_parsing=True))


def _read(gateway: WompiPaymentGateway, event: object) -> PaymentEvent | None:
    """Gives the adapter an event as its body arrives, with no header."""
    return gateway.interpret_event({}, json.dumps(event).encode())


# --- The page where a tourist pays ---


def test_the_wompi_gateway_implements_the_port(gateway: WompiPaymentGateway) -> None:
    """Happy path: the adapter has the port's two methods; mypy checks their signatures."""
    port: PaymentGateway = gateway

    assert callable(port.start_payment)
    assert callable(port.interpret_event)


def test_the_page_carries_the_attempt_signed(gateway: WompiPaymentGateway) -> None:
    """Happy path: Wompi's address with its five required data and the deadline, signed in
    Wompi's order: reference, amount, currency, deadline and secret."""
    url = gateway.start_payment(REQUEST).url

    signed = f"{REFERENCE}5000000COP2026-12-15T17:20:00.123Z{INTEGRITY_SECRET}"
    assert url.startswith("https://checkout.wompi.co/p/?")
    assert _query(url) == {
        "public-key": PUBLIC_KEY,
        "currency": "COP",
        "amount-in-cents": "5000000",
        "reference": REFERENCE,
        "expiration-time": "2026-12-15T17:20:00.123Z",
        "signature:integrity": hashlib.sha256(signed.encode()).hexdigest(),
    }


def test_the_page_never_carries_a_secret(gateway: WompiPaymentGateway) -> None:
    """Unhappy path guarded: the address reaches the browser; only the public key may go in it."""
    url = gateway.start_payment(REQUEST).url

    assert INTEGRITY_SECRET not in url
    assert EVENTS_SECRET not in url


@pytest.mark.parametrize(
    "expires_at",
    [
        REQUEST.expires_at,
        REQUEST.expires_at.replace(tzinfo=None),
        REQUEST.expires_at.astimezone(timezone(timedelta(hours=-5))),
    ],
    ids=["utc", "without-zone-as-sqlite", "bogota"],
)
def test_the_same_attempt_gives_the_same_page(
    gateway: WompiPaymentGateway, expires_at: datetime
) -> None:
    """Edge case: an open attempt is given back by asking again, and each database writes the
    same instant its own way: the address, and its signature, do not change."""
    again = gateway.start_payment(REQUEST._replace(expires_at=expires_at))

    assert again == gateway.start_payment(REQUEST)


@pytest.mark.parametrize(
    ("moment", "text"),
    [
        (datetime(2026, 12, 15, 17, 20, tzinfo=UTC), "2026-12-15T17:20:00.000Z"),
        (datetime(2026, 12, 31, 23, 59, 59, 999999, tzinfo=UTC), "2026-12-31T23:59:59.999Z"),
    ],
    ids=["no-fraction", "never-rounds-up"],
)
def test_the_deadline_always_has_three_decimals(
    gateway: WompiPaymentGateway, moment: datetime, text: str
) -> None:
    """Edge case: the format of Wompi's page, without going past the reservation's window."""
    url = gateway.start_payment(REQUEST._replace(expires_at=moment)).url

    assert _query(url)["expiration-time"] == text


@pytest.mark.parametrize(
    ("amount", "cents"),
    [("40000.00", "4000000"), ("123.45", "12345"), ("99999999.99", "9999999999")],
)
def test_pesos_become_cents_exactly(gateway: WompiPaymentGateway, amount: str, cents: str) -> None:
    """Edge case: no decimal is lost, up to the largest amount the column stores."""
    url = gateway.start_payment(REQUEST._replace(amount=Decimal(amount))).url

    assert _query(url)["amount-in-cents"] == cents


# --- The way back from that page (BE-105, ADR-0046) ---


def test_the_page_brings_the_tourist_back_to_the_reservation(
    gateway: WompiPaymentGateway, returning_gateway: WompiPaymentGateway
) -> None:
    """Happy path: the address given plus the reservation's id, its # included; the other data,
    and their signature, are the ones of a page with no way back."""
    url = returning_gateway.start_payment(REQUEST).url

    assert _query(url) == {
        **_query(gateway.start_payment(REQUEST).url),
        "redirect-url": "https://front.example/#/mis-reservas/31",
    }


def test_another_reservation_changes_only_the_way_back(
    returning_gateway: WompiPaymentGateway,
) -> None:
    """Edge case: the id goes nowhere else in the page, nor in what is signed."""
    page = _query(returning_gateway.start_payment(REQUEST).url)

    other = _query(returning_gateway.start_payment(REQUEST._replace(reservation_id=32)).url)

    assert other == {**page, "redirect-url": "https://front.example/#/mis-reservas/32"}


def test_the_same_attempt_gives_the_same_page_with_a_way_back(
    returning_gateway: WompiPaymentGateway,
) -> None:
    """Edge case: an open attempt is given back by asking again, also with a way back."""
    again = returning_gateway.start_payment(REQUEST)

    assert again == returning_gateway.start_payment(REQUEST)


def test_the_page_with_a_way_back_never_carries_a_secret(
    returning_gateway: WompiPaymentGateway,
) -> None:
    """Unhappy path guarded: one more datum in the address, and still no secret."""
    url = returning_gateway.start_payment(REQUEST).url

    assert INTEGRITY_SECRET not in url
    assert EVENTS_SECRET not in url


# --- The events Wompi sends ---


@pytest.mark.parametrize("status", list(PaymentStatus))
def test_a_signed_transaction_is_read(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, status: PaymentStatus
) -> None:
    """Happy path: each of Wompi's five results, in the app's terms, the cents in pesos."""
    event = make_wompi_event(EVENTS_SECRET, status=status.value.upper(), amount_in_cents=5000050)

    assert _read(gateway, event) == PaymentEvent(
        reference=REFERENCE,
        transaction_id="11-1797354000-10001",
        status=status,
        amount=Decimal("50000.50"),
        payment_method="CARD",
    )


def test_the_signature_is_read_in_any_case(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Edge case: Wompi's page writes its example in upper case."""
    event = make_wompi_event(EVENTS_SECRET)
    event["signature"]["checksum"] = event["signature"]["checksum"].upper()

    assert _read(gateway, event) is not None


def test_the_order_of_what_is_signed_is_read_from_each_event(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Edge case: Wompi may sign the three fields in another order, without telling."""
    properties = ("transaction.amount_in_cents", "transaction.status", "transaction.id")

    assert _read(gateway, make_wompi_event(EVENTS_SECRET, properties=properties)) is not None


@pytest.mark.parametrize(
    "headers",
    [{}, {"X-Event-Checksum": "f" * 64}],
    ids=["missing", "another-signature"],
)
def test_the_checksum_header_is_not_read(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, headers: dict[str, str]
) -> None:
    """Edge case: the signature of the body decides; the header is only a copy of it."""
    body = json.dumps(make_wompi_event(EVENTS_SECRET)).encode()

    assert gateway.interpret_event(headers, body) is not None


def test_a_reference_the_app_never_gives_is_read(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Edge case: longer than any of the app's, it names no attempt: the service ignores it."""
    event = _read(gateway, make_wompi_event(EVENTS_SECRET, reference="r" * 300))

    assert event is not None
    assert event.reference == "r" * 300


@pytest.mark.parametrize("kind", ["nequi_token.updated", "bancolombia_transfer_token.updated"])
def test_a_signed_event_of_another_kind_is_not_about_a_payment(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, kind: str
) -> None:
    """Edge case (B4): Wompi signed it and there is nothing to apply: no event, and no error."""
    data = {"token": {"id": "token-1", "status": "APPROVED"}}
    event = make_wompi_event(
        EVENTS_SECRET, kind=kind, data=data, properties=("token.id", "token.status")
    )

    assert _read(gateway, event) is None


def test_an_unsigned_event_of_another_kind_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Unhappy path: the signature is checked before the kind; an impostor always gets a 400."""
    event = make_wompi_event("another-secret", kind="nequi_token.updated")

    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, event)


@pytest.mark.parametrize(
    ("field", "value"),
    [("status", "APPROVED"), ("amount_in_cents", 100), ("id", "11-1797354000-10002")],
)
def test_a_signed_field_changed_on_the_way_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, field: str, value: object
) -> None:
    """Unhappy path: a declined payment cannot be passed off as approved, nor its amount."""
    event = make_wompi_event(EVENTS_SECRET, status="DECLINED")
    event["data"]["transaction"][field] = value

    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, event)


def test_an_event_signed_with_another_secret_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Unhappy path: the integrity secret is another one, and it does not sign events."""
    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, make_wompi_event(INTEGRITY_SECRET))


def test_a_signature_pointed_at_copies_of_the_signed_values_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Unhappy path: the list of signed fields is not signed. Whoever holds a declined event
    could point it at copies of its values and write APPROVED in the real field: the signature
    matches, and it is refused because it does not cover what decides the payment."""
    event = make_wompi_event(EVENTS_SECRET, status="DECLINED")
    transaction = event["data"]["transaction"]
    event["data"]["copy"] = dict(transaction)
    transaction["status"] = "APPROVED"
    event["signature"]["properties"] = ["copy.id", "copy.status", "copy.amount_in_cents"]

    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, event)


def test_an_id_split_between_two_fields_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Unhappy path: the values are signed with nothing between them. Whoever holds an approved
    event could move the end of its id to a field of their own, named right after it: the signed
    text is the same and the id is another, so the app would not know it has already counted it."""
    event = make_wompi_event(EVENTS_SECRET)
    transaction = event["data"]["transaction"]
    transaction["id"], event["data"]["rest"] = transaction["id"][:-1], transaction["id"][-1]
    properties = ("transaction.id", "rest", "transaction.status", "transaction.amount_in_cents")
    event["signature"]["properties"] = list(properties)
    signed_anew = make_wompi_event(EVENTS_SECRET, data=event["data"], properties=properties)
    assert signed_anew == event, "the signature has to match, or the list is not what is tested"

    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, event)


@pytest.mark.parametrize(
    "properties",
    [
        ("transaction.id", "transaction.status"),
        (
            "transaction.id",
            "transaction.status",
            "transaction.amount_in_cents",
            "transaction.amount_in_cents",
        ),
        (
            "transaction.id",
            "transaction.status",
            "transaction.amount_in_cents",
            "transaction.reference",
        ),
    ],
    ids=["one-missing", "one-twice", "a-fourth"],
)
def test_a_payment_signed_over_other_fields_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, properties: tuple[str, ...]
) -> None:
    """Unhappy path: well signed, but a payment signs its id, its status and its amount, each
    once, and nothing else; Wompi may change the list, and then the adapter has to change."""
    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, make_wompi_event(EVENTS_SECRET, properties=properties))


def test_the_signature_does_not_cover_the_reference(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
) -> None:
    """Declared limit (B3, ADR-0035, backlog BE-89): with the fields of Wompi's example, another
    reference passes. If this fails one day, the limit is gone and its texts have to go too."""
    event = make_wompi_event(EVENTS_SECRET)
    event["data"]["transaction"]["reference"] = "b" * 32

    read = _read(gateway, event)

    assert read is not None
    assert read.reference == "b" * 32


@pytest.mark.parametrize(
    "body",
    [b"", b"status=APPROVED", "ñ".encode("latin-1"), b"[]", b"null", b"{}", b"[" * 100_000],
    ids=["empty", "form", "not-utf-8", "list", "null", "no-fields", "nested-without-end"],
)
def test_a_body_that_is_not_an_event_is_refused(gateway: WompiPaymentGateway, body: bytes) -> None:
    """Unhappy path: the body is parsed before it is authenticated, and none of these crashes."""
    with pytest.raises(InvalidPaymentEventError):
        gateway.interpret_event({}, body)


@pytest.mark.parametrize("field", ["event", "data", "signature", "timestamp"])
@pytest.mark.parametrize("value", ["absent", None, True, ["x"]], ids=str)
def test_an_event_without_what_every_event_has_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, field: str, value: object
) -> None:
    """Unhappy path: each field of the envelope, absent or of another type."""
    event = make_wompi_event(EVENTS_SECRET)
    if value == "absent":
        del event[field]
    else:
        event[field] = value

    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, event)


@pytest.mark.parametrize(
    "signature",
    [
        {"properties": ["transaction.id"]},
        {"properties": ["transaction.id"], "checksum": None},
        {"properties": ["transaction.id"], "checksum": ""},
        {"properties": ["transaction.id"], "checksum": "ñ" * 64},
        {"checksum": "f" * 64},
        {"properties": "transaction.id", "checksum": "f" * 64},
        {"properties": [1], "checksum": "f" * 64},
        {"properties": [], "checksum": "f" * 64},
        {"properties": ["transaction.unknown"], "checksum": "f" * 64},
        {"properties": ["transaction.id.deeper"], "checksum": "f" * 64},
        {"properties": ["transaction"], "checksum": "f" * 64},
        {"properties": ["transaction.redirect_url"], "checksum": "f" * 64},
        {"properties": [""], "checksum": "f" * 64},
    ],
    ids=[
        "no-checksum",
        "null-checksum",
        "empty-checksum",
        "checksum-not-ascii",
        "no-properties",
        "properties-as-text",
        "properties-of-numbers",
        "nothing-signed",
        "unknown-field",
        "field-inside-a-text",
        "field-is-an-object",
        "field-is-null",
        "empty-field-name",
    ],
)
def test_a_signature_that_cannot_be_checked_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, signature: dict[str, object]
) -> None:
    """Unhappy path: whoever sends the body chooses what it says is signed; none crashes."""
    event = make_wompi_event(EVENTS_SECRET)
    event["signature"] = signature

    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, event)


@pytest.mark.parametrize(("named", "accepted"), [(20, True), (21, False)])
def test_a_signature_names_twenty_fields_at_most(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, named: int, accepted: bool
) -> None:
    """Edge case: an event that is not about a payment may sign any fields, but the list bounds
    the work an unauthenticated body asks for."""
    event = make_wompi_event(
        EVENTS_SECRET, kind="nequi_token.updated", properties=("transaction.id",) * named
    )

    if accepted:
        assert _read(gateway, event) is None
    else:
        with pytest.raises(InvalidPaymentEventError):
            _read(gateway, event)


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "REFUNDED"},
        {"status": "approved"},
        {"currency": "USD"},
        {"currency": None},
        {"amount_in_cents": "5000000"},
        {"amount_in_cents": 0},
        {"reference": ""},
        {"reference": None},
        {"reference": "a\x00b"},
        {"id": "i" * 65},
        {"payment_method_type": None},
        {"payment_method_type": "M" * 51},
    ],
    ids=[
        "unknown-status",
        "status-in-lower-case",
        "another-currency",
        "no-currency",
        "amount-as-text",
        "zero-amount",
        "empty-reference",
        "no-reference",
        "nul-in-reference",
        "id-too-long",
        "no-method",
        "method-too-long",
    ],
)
def test_a_signed_transaction_the_app_cannot_read_is_refused(
    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, changes: dict[str, object]
) -> None:
    """Unhappy path: signed and about a payment, but it lacks something the app stores or
    decides with. It is a 400: Wompi sends it again, and its Debugger shows it."""
    with pytest.raises(InvalidPaymentEventError):
        _read(gateway, make_wompi_event(EVENTS_SECRET, **changes))
