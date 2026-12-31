"""Tests of the platform's reservations as an admin lists them (BE-17; ADR-0028, point 7).

Six optional filters that combine (decision B9): the tourist's cedula, the package, the real
status, live (B14) or refund_pending (BE-72), the day of the service, the day of creation in
Colombia (B15) and a search by the tourist's name or email (BE-95); and the order, newest or by
the day of the service. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá.
"""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest

from app.main import app
from app.models.reservation import ReservationStatus, ReservationStatusFilter
from app.models.user import UserRole
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
PAST_WINDOW = NOW - timedelta(days=30)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
FIRST_NAME, SECOND_NAME = "Ruta Del Cafe", "Ruta Del Cacao"
NO_FILTER: dict[str, Any] = {
    "cedula": None,
    "service_id": None,
    "status": None,
    "date_from": None,
    "date_to": None,
    "created_from": None,
    "created_to": None,
}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
async def platform(persist_package, persist_reservation, persist_user) -> dict[str, Any]:
    """Two tourists, one in the recycle bin, an admin, two packages and five reservations.

    Ids grow in the order of the table: a1 < a2 < b1 < b2 < b3. The creation instants sit on
    the edges of the days in Colombia, which start at 05:00 UTC.
    """
    ana = await persist_user()
    bea = await persist_user(deleted_at=NOW - timedelta(days=1), is_active=False)
    admin = await persist_user(role=UserRole.admin)
    first = await persist_package(name=FIRST_NAME)
    second = await persist_package(name=SECOND_NAME)
    rows = {}
    for name, tourist, package, day, status, expires_at, created_at in [
        ("a1", ana, first, date(2027, 1, 6), CONFIRMED, PAST_WINDOW, datetime(2026, 12, 10, 10, 0)),
        ("a2", ana, second, date(2027, 1, 7), PENDING, NOW + timedelta(minutes=10), NOW),
        ("b1", bea, first, date(2027, 1, 8), PENDING, NOW, datetime(2026, 12, 13, 4, 59)),
        (
            "b2",
            bea,
            second,
            date(2026, 12, 1),
            CANCELLED,
            PAST_WINDOW,
            datetime(2026, 12, 13, 5, 0),
        ),
        ("b3", bea, first, date(2027, 1, 9), EXPIRED, PAST_WINDOW, datetime(2026, 12, 14, 4, 59)),
    ]:
        rows[name] = await persist_reservation(
            package,
            tourist,
            day=day,
            status=status,
            expires_at=expires_at,
            created_at=created_at.replace(tzinfo=UTC),
        )
    return {
        "ana": ana,
        "bea": bea,
        "admin": admin,
        "first": first,
        "second": second,
        "ids": {name: row.id for name, row in rows.items()},
    }


async def _names(reservation_service, platform: dict[str, Any], **filters: Any) -> list[str]:
    """Lists with the filters given (the rest left out) and names what came back, in order."""
    by_id = {row_id: name for name, row_id in platform["ids"].items()}
    rows = await reservation_service.matching_reservations(
        **{**NO_FILTER, **filters}, limit=100, offset=0
    )
    return [by_id[row.reservation.id] for row in rows]


async def test_with_no_filter_every_reservation_comes_newest_first(reservation_service, platform):
    """Happy path: no filter lists all, by id from the newest."""
    assert await _names(reservation_service, platform) == ["b3", "b2", "b1", "a2", "a1"]


@pytest.mark.parametrize(
    ("whose", "names"),
    [
        pytest.param("ana", ["a2", "a1"], id="an-active-tourist"),
        pytest.param("bea", ["b3", "b2", "b1"], id="a-tourist-in-the-recycle-bin"),
        pytest.param("admin", [], id="an-admin-books-nothing"),
    ],
)
async def test_the_cedula_filter_finds_the_reservations_of_its_tourist(
    reservation_service, platform, whose: str, names: list[str]
):
    """Happy path and edges: the recycle bin is searched too (B8); an admin has none (B12)."""
    cedula = platform[whose].cedula

    assert await _names(reservation_service, platform, cedula=cedula) == names


async def test_a_filter_that_names_nobody_gives_an_empty_page(reservation_service, platform):
    """Unhappy path (B12): an unknown cedula or package is no error, just nothing."""
    assert await _names(reservation_service, platform, cedula="9999999999") == []
    assert await _names(reservation_service, platform, service_id=platform["second"].id + 1) == []


async def test_the_package_filter(reservation_service, platform):
    """Happy path: only the reservations of that package."""
    names = await _names(reservation_service, platform, service_id=platform["first"].id)

    assert names == ["b3", "b1", "a1"]


@pytest.mark.parametrize(
    ("status", "names"),
    [
        pytest.param(ReservationStatusFilter.pending, ["a2"], id="pending-means-payable"),
        pytest.param(ReservationStatusFilter.confirmed, ["a1"], id="confirmed"),
        pytest.param(ReservationStatusFilter.cancelled, ["b2"], id="cancelled"),
        pytest.param(ReservationStatusFilter.expired, ["b3", "b1"], id="expired-by-the-clock"),
        pytest.param(ReservationStatusFilter.live, ["a2", "a1"], id="live"),
    ],
)
async def test_the_status_filter_reads_the_real_status(
    reservation_service, platform, status: ReservationStatusFilter, names: list[str]
):
    """Edge case (B9.3, B14): b1 is pending in the column and expired by the clock."""
    assert await _names(reservation_service, platform, status=status) == names


async def test_refund_pending_finds_only_the_refunds_still_owed(
    reservation_service, platform, db_session, persist_reservation
):
    """Happy path (BE-72): not the one paid back, nor b2, cancelled with nothing owed, nor a1."""
    for name, day, refunded_at, receipt in [
        ("owed", date(2027, 1, 11), None, None),
        ("paid-back", date(2027, 1, 12), NOW, "Transfer 000123"),
    ]:
        row = await persist_reservation(
            platform["first"], platform["ana"], day=day, status=CANCELLED, expires_at=PAST_WINDOW
        )
        row.refund_amount = Decimal("40000.00")
        row.refunded_at, row.refund_receipt = refunded_at, receipt
        platform["ids"][name] = row.id
    await db_session.commit()

    assert await _names(
        reservation_service, platform, status=ReservationStatusFilter.refund_pending
    ) == ["owed"]
    assert await _names(
        reservation_service, platform, status=ReservationStatusFilter.cancelled
    ) == ["paid-back", "owed", "b2"]


async def test_each_row_shows_the_real_status_and_its_tourist(
    reservation_service, platform, db_session
):
    """Edge case (A8, B13): b1 shows expired; the tourist comes loaded, in the bin or not."""
    db_session.expunge_all()

    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=100, offset=0)

    by_id = {row.reservation.id: row for row in rows}
    b1 = by_id[platform["ids"]["b1"]]
    assert (b1.status, b1.reservation.status) == (EXPIRED, PENDING)
    assert b1.reservation.user.cedula == platform["bea"].cedula
    assert b1.reservation.user.deleted_at is not None
    assert by_id[platform["ids"]["a1"]].reservation.user.deleted_at is None


async def test_each_row_comes_with_its_own_package(reservation_service, platform, db_session):
    """Edge case (E1): each reservation comes with its package loaded, and not another's."""
    db_session.expunge_all()

    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=100, offset=0)

    shown = {row.reservation.id: row.reservation.service.name for row in rows}
    ids = platform["ids"]
    assert shown == {
        ids["a1"]: FIRST_NAME,
        ids["a2"]: SECOND_NAME,
        ids["b1"]: FIRST_NAME,
        ids["b2"]: SECOND_NAME,
        ids["b3"]: FIRST_NAME,
    }


@pytest.mark.parametrize(
    ("bounds", "names"),
    [
        pytest.param({"date_from": date(2027, 1, 7)}, ["b3", "b1", "a2"], id="only-from"),
        pytest.param({"date_to": date(2027, 1, 7)}, ["b2", "a2", "a1"], id="only-to"),
        pytest.param(
            {"date_from": date(2027, 1, 7), "date_to": date(2027, 1, 8)}, ["b1", "a2"], id="both"
        ),
    ],
)
async def test_the_range_of_service_days_includes_its_ends(
    reservation_service, platform, bounds: dict[str, date], names: list[str]
):
    """Happy path and edges (B15): either end alone is a range; both ends count."""
    assert await _names(reservation_service, platform, **bounds) == names


@pytest.mark.parametrize(
    ("bounds", "names"),
    [
        pytest.param({"created_from": date(2026, 12, 13)}, ["b3", "b2", "a2"], id="from-the-13th"),
        pytest.param({"created_to": date(2026, 12, 12)}, ["b1", "a1"], id="up-to-the-12th"),
        pytest.param(
            {"created_from": date(2026, 12, 13), "created_to": date(2026, 12, 13)},
            ["b3", "b2"],
            id="only-the-13th",
        ),
    ],
)
async def test_a_day_of_creation_is_a_day_in_colombia(
    reservation_service, platform, bounds: dict[str, date], names: list[str]
):
    """Edge case (B15): 04:59 UTC of the 13th is still the 12th in Bogotá; 05:00 is the 13th."""
    assert await _names(reservation_service, platform, **bounds) == names


async def test_the_filters_combine(reservation_service, platform):
    """Happy path: every filter given must match."""
    bea, ana = platform["bea"].cedula, platform["ana"].cedula

    assert await _names(
        reservation_service, platform, cedula=bea, status=ReservationStatusFilter.expired
    ) == ["b3", "b1"]
    assert await _names(
        reservation_service, platform, cedula=ana, service_id=platform["first"].id
    ) == ["a1"]


async def test_a_page_is_a_slice_of_the_same_order(reservation_service, platform):
    """Happy path: limit and offset cut the newest-first order."""
    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=2, offset=1)

    assert [row.reservation.id for row in rows] == [platform["ids"]["b2"], platform["ids"]["b1"]]


# --- GET /reservas/ ---

ANSWER_KEYS = {
    "id",
    "service_id",
    "service_name",
    "reservation_date",
    "status",
    "total_amount",
    "party_size_snapshot",
    "expires_at",
    "created_at",
    "cedula",
    "first_name",
    "last_name",
    "email",
    "tourist_deleted_at",
    "refund_amount",
    "refunded_at",
    "refund_receipt",
}


@pytest.mark.parametrize("role", [UserRole.admin, UserRole.superadmin])
async def test_an_admin_or_a_superadmin_lists_every_reservation(
    client, platform, persist_user, make_auth_headers, role: UserRole
):
    """Happy path: the cedula and never the id, the real status, and the recycle bin (B13)."""
    reader = await persist_user(role=role)

    response = await client.get("/reservas/", headers=make_auth_headers(reader))

    assert response.status_code == 200
    answer = response.json()
    assert all(set(item) == ANSWER_KEYS for item in answer)
    ids = platform["ids"]
    assert [item["id"] for item in answer] == [ids[n] for n in ("b3", "b2", "b1", "a2", "a1")]
    b1, a1 = answer[2], answer[4]
    assert (b1["status"], b1["cedula"]) == ("expired", platform["bea"].cedula)
    assert b1["tourist_deleted_at"] is not None
    assert (a1["status"], a1["cedula"], a1["tourist_deleted_at"]) == (
        "confirmed",
        platform["ana"].cedula,
        None,
    )


async def test_each_row_shows_the_refund_of_its_own_reservation(
    client, platform, db_session, persist_reservation, persist_user, make_auth_headers
):
    """Happy path and edges (BE-72): one owed, one paid back, and null where there is none."""
    reader = await persist_user(role=UserRole.admin)
    refunds = []
    for day, refunded_at, receipt in [
        (date(2027, 1, 11), None, None),
        (date(2027, 1, 12), NOW, "Transfer 000123"),
    ]:
        row = await persist_reservation(
            platform["first"], platform["ana"], day=day, status=CANCELLED, expires_at=PAST_WINDOW
        )
        row.refund_amount = Decimal("40000.00")
        row.refunded_at, row.refund_receipt = refunded_at, receipt
        refunds.append(row.id)
    await db_session.commit()
    owed, paid_back = refunds

    response = await client.get("/reservas/", headers=make_auth_headers(reader))

    assert response.status_code == 200
    shown = {
        item["id"]: (item["refund_amount"], item["refunded_at"], item["refund_receipt"])
        for item in response.json()
    }
    amount, refunded_at, receipt = shown.pop(paid_back)
    assert (amount, receipt) == ("40000.00", "Transfer 000123")
    assert datetime.fromisoformat(refunded_at).replace(tzinfo=UTC) == NOW
    assert shown.pop(owed) == ("40000.00", None, None)
    assert shown == dict.fromkeys(platform["ids"].values(), (None, None, None))


async def test_each_row_shows_the_name_of_its_own_package(
    client, platform, persist_user, make_auth_headers
):
    """Happy path (E1): two packages with two names; each row shows its own."""
    reader = await persist_user(role=UserRole.admin)

    response = await client.get("/reservas/", headers=make_auth_headers(reader))

    assert response.status_code == 200
    shown = {item["id"]: (item["service_id"], item["service_name"]) for item in response.json()}
    ids, first, second = platform["ids"], platform["first"].id, platform["second"].id
    assert shown == {
        ids["a1"]: (first, FIRST_NAME),
        ids["a2"]: (second, SECOND_NAME),
        ids["b1"]: (first, FIRST_NAME),
        ids["b2"]: (second, SECOND_NAME),
        ids["b3"]: (first, FIRST_NAME),
    }


async def test_an_inactive_package_or_one_in_the_recycle_bin_still_gives_its_name(
    client, persist_package, persist_reservation, persist_user, make_auth_headers
):
    """Edge case (E1): the name is the package's current one, whatever the package's state."""
    tourist, reader = await persist_user(), await persist_user(role=UserRole.admin)
    inactive = await persist_package(name=FIRST_NAME, is_available=False)
    binned = await persist_package(name=SECOND_NAME, deleted_at=NOW - timedelta(days=1))
    for package, day in ((inactive, date(2027, 1, 6)), (binned, date(2027, 1, 7))):
        await persist_reservation(
            package, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW
        )

    response = await client.get("/reservas/", headers=make_auth_headers(reader))

    assert response.status_code == 200
    assert [item["service_name"] for item in response.json()] == [SECOND_NAME, FIRST_NAME]


async def test_the_query_string_carries_the_filters(
    client, platform, persist_user, make_auth_headers
):
    """Happy path: cedula, status and creation day combine, as the service does."""
    reader = await persist_user(role=UserRole.admin)

    response = await client.get(
        "/reservas/",
        params={
            "cedula": platform["bea"].cedula,
            "status": "expired",
            "created_from": "2026-12-13",
        },
        headers=make_auth_headers(reader),
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [platform["ids"]["b3"]]


@pytest.mark.parametrize(
    ("params", "raw_field"),
    [
        pytest.param(
            {"date_from": "2027-01-10", "date_to": "2027-01-05"}, "query", id="days-inverted"
        ),
        pytest.param(
            {"created_from": "2026-12-13", "created_to": "2026-12-12"},
            "query",
            id="creation-inverted",
        ),
        pytest.param({"status": "vivas"}, "status", id="unknown-status"),
        pytest.param({"service_id": 0}, "service_id", id="service-id-zero"),
        pytest.param({"limit": 101}, "limit", id="limit-over-100"),
        pytest.param({"search": "a" * 151}, "search", id="search-over-150"),
        pytest.param({"search": "ana\x00"}, "search", id="search-with-a-null-character"),
        pytest.param({"sort": "oldest"}, "sort", id="unknown-sort"),
    ],
)
async def test_a_malformed_filter_answers_422(
    client, persist_user, make_auth_headers, params: dict, raw_field: str
):
    """Unhappy path (B15): the form of each filter is the DTO's to judge."""
    reader = await persist_user(role=UserRole.admin)

    response = await client.get("/reservas/", params=params, headers=make_auth_headers(reader))

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]


# --- GET /reservas/: the tourist, the search and the order (BE-95) ---


@pytest.fixture
async def people(
    db_session, persist_package, persist_reservation, persist_user, make_auth_headers
) -> dict[str, Any]:
    """Four people who booked, one in the recycle bin and one who is an admin now.

    Ids grow in the order of the table: maria < maria-cancelled < maria-february < carlos <
    binned < promoted.
    """
    package = await persist_package()
    maria = await persist_user(
        first_name="María Lucía",
        last_name="Peña Gómez",
        email="malu@correo.test",
        phone="3001234567",
    )
    carlos = await persist_user(first_name="Carlos", last_name="Ruiz", email="ruiz%7@otro.test")
    binned = await persist_user(
        first_name="Nubia",
        last_name="Vega",
        email="nubia@otro.test",
        deleted_at=NOW - timedelta(days=1),
        is_active=False,
    )
    promoted = await persist_user(first_name="Oscar", last_name="Lara", email="oscar@otro.test")
    rows = {}
    for name, tourist, day, status in [
        ("maria", maria, date(2027, 1, 10), CONFIRMED),
        ("maria-cancelled", maria, date(2027, 1, 11), CANCELLED),
        ("maria-february", maria, date(2027, 2, 20), CONFIRMED),
        ("carlos", carlos, date(2027, 1, 12), CONFIRMED),
        ("binned", binned, date(2027, 1, 13), CONFIRMED),
        ("promoted", promoted, date(2027, 1, 14), CONFIRMED),
    ]:
        rows[name] = await persist_reservation(
            package, tourist, day=day, status=status, expires_at=PAST_WINDOW
        )
    promoted.role = UserRole.admin
    await db_session.commit()
    reader = await persist_user(role=UserRole.admin)
    return {
        "maria": maria,
        "carlos": carlos,
        "names": {row.id: name for name, row in rows.items()},
        "headers": make_auth_headers(reader),
    }


MARIA = ["maria-february", "maria-cancelled", "maria"]
EVERYONE = ["promoted", "binned", "carlos", *MARIA]


async def _found(client, people: dict[str, Any], **params: Any) -> list[str]:
    """Asks the route with the parameters given and names what came back, in order."""
    response = await client.get("/reservas/", params=params, headers=people["headers"])

    assert response.status_code == 200
    return [people["names"][item["id"]] for item in response.json()]


async def test_each_row_shows_the_name_and_the_email_of_its_own_tourist(client, people):
    """Happy path (BE-95): three data more, also of who is in the bin or is an admin now.

    The exact keys leave out the phone, which this tourist has, and the id of the account.
    """
    response = await client.get("/reservas/", headers=people["headers"])

    assert response.status_code == 200
    answer = response.json()
    assert all(set(item) == ANSWER_KEYS for item in answer)
    shown = {
        people["names"][item["id"]]: (item["first_name"], item["last_name"], item["email"])
        for item in answer
    }
    maria = ("María Lucía", "Peña Gómez", "malu@correo.test")
    assert shown == {
        "maria": maria,
        "maria-cancelled": maria,
        "maria-february": maria,
        "carlos": ("Carlos", "Ruiz", "ruiz%7@otro.test"),
        "binned": ("Nubia", "Vega", "nubia@otro.test"),
        "promoted": ("Oscar", "Lara", "oscar@otro.test"),
    }


@pytest.mark.parametrize(
    ("search", "names"),
    [
        pytest.param("ucí", MARIA, id="part-of-the-first-name"),
        pytest.param("ómez", MARIA, id="part-of-the-last-name"),
        pytest.param("malu@", MARIA, id="part-of-the-email"),
        pytest.param("LUCIA PENA", MARIA, id="no-case-and-no-accents"),
        pytest.param("%", ["carlos"], id="a-percent-sign-is-text"),
        pytest.param("nubia", ["binned"], id="an-account-in-the-recycle-bin"),
        pytest.param("oscar", ["promoted"], id="an-account-that-is-an-admin-now"),
        pytest.param("nobody", [], id="nobody"),
        pytest.param("", EVERYONE, id="empty"),
        pytest.param("   ", EVERYONE, id="only-spaces"),
        pytest.param("a" * 150, [], id="the-longest-one-allowed"),
    ],
)
async def test_the_search_finds_the_reservations_of_whoever_matches(
    client, people, search: str, names: list[str]
):
    """Happy path and edges (BE-95): every account is searched, by the rule of ADR-0039."""
    assert await _found(client, people, search=search) == names


async def test_the_search_combines_with_the_other_filters(client, people):
    """Happy path and edge: every filter must match, so another tourist's cedula finds none."""
    filters = {
        "search": "lucia",
        "status": "confirmed",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
    }

    assert await _found(client, people, **filters, cedula=people["maria"].cedula) == ["maria"]
    assert await _found(client, people, **filters, cedula=people["carlos"].cedula) == []


@pytest.mark.parametrize(
    ("params", "names"),
    [
        pytest.param({}, ["same-day", "b3", "b2", "b1", "a2", "a1"], id="without-sort"),
        pytest.param({"sort": "newest"}, ["same-day", "b3", "b2", "b1", "a2", "a1"], id="newest"),
        pytest.param(
            {"sort": "service_day"},
            ["b2", "a1", "a2", "b1", "same-day", "b3"],
            id="service-day",
        ),
    ],
)
async def test_the_order_is_the_one_asked_for_page_after_page(
    client,
    platform,
    persist_reservation,
    persist_user,
    make_auth_headers,
    params: dict[str, str],
    names: list[str],
):
    """Happy path and edge (BE-95): b1 and same-day share a day, so the id decides.

    The first page of four ends between those two, and the second neither repeats nor skips.
    """
    same_day = await persist_reservation(
        platform["second"],
        platform["ana"],
        day=date(2027, 1, 8),
        status=CONFIRMED,
        expires_at=PAST_WINDOW,
    )
    by_id = {row_id: name for name, row_id in platform["ids"].items()} | {same_day.id: "same-day"}
    headers = make_auth_headers(await persist_user(role=UserRole.admin))

    pages = []
    for offset in (0, 4):
        response = await client.get(
            "/reservas/", params={**params, "limit": 4, "offset": offset}, headers=headers
        )
        assert response.status_code == 200
        pages.append([by_id[item["id"]] for item in response.json()])

    assert pages == [names[:4], names[4:]]


def test_the_contract_publishes_the_optional_filters_and_live() -> None:
    """The OpenAPI: eleven optional query parameters; live and refund_pending as statuses."""
    operation = app.openapi()["paths"]["/reservas/"]["get"]

    query = {p["name"]: p["required"] for p in operation["parameters"] if p["in"] == "query"}
    assert query == dict.fromkeys(
        [
            "limit",
            "offset",
            "cedula",
            "service_id",
            "status",
            "date_from",
            "date_to",
            "created_from",
            "created_to",
            "search",
            "sort",
        ],
        False,
    )
    schemas = app.openapi()["components"]["schemas"]
    assert schemas["ReservationStatusFilter"]["enum"] == [
        "pending",
        "confirmed",
        "cancelled",
        "expired",
        "live",
        "refund_pending",
    ]
    assert schemas["ReservationSort"]["enum"] == ["newest", "service_day"]
