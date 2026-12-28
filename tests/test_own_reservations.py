"""Tests of a tourist's own reservations, by group (BE-17; ADR-0028, point 7).

Four groups and each reservation in one: upcoming and past are the live ones by their day,
cancelled and expired the ones that did not happen (decision B11). A fifth group, all, has every
one of them (BE-95). The rules' clock is fixed at
15 Dec 2026, noon in Bogotá. A tourist holds one pending reservation at a time (ADR-0028), so
the live ones seeded here are confirmed unless a test is about a pending one.
"""

from datetime import UTC, date, datetime, timedelta

import pytest

from app.main import app
from app.models.reservation import ReservationGroup, ReservationStatus
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TODAY = date(2026, 12, 15)
PAST_WINDOW = NOW - timedelta(days=30)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
UPCOMING, PAST = ReservationGroup.upcoming, ReservationGroup.past
NAMES = ("Ruta Del Cafe", "Ruta Del Cacao", "Ruta Del Rio")


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
async def one_of_each(persist_package, persist_reservation, persist_user) -> dict:
    """A tourist with a reservation in every situation, by name, and a second tourist's."""
    tourist, other = await persist_user(), await persist_user()
    package = await persist_package()

    async def seed(day: date, status: ReservationStatus, expires_at: datetime = PAST_WINDOW):
        return await persist_reservation(
            package, tourist, day=day, status=status, expires_at=expires_at
        )

    seeded = {
        "today": await seed(TODAY, CONFIRMED),
        "january": await seed(date(2027, 1, 6), CONFIRMED),
        "yesterday": await seed(date(2026, 12, 14), CONFIRMED),
        "cancelled-ahead": await seed(date(2027, 1, 7), CANCELLED),
        "cancelled-behind": await seed(date(2026, 12, 1), CANCELLED),
        "expired": await seed(date(2027, 1, 8), EXPIRED),
        "pending-ended-now": await seed(date(2027, 1, 9), PENDING, NOW),
    }
    await persist_reservation(
        package, other, day=date(2027, 1, 10), status=CONFIRMED, expires_at=PAST_WINDOW
    )
    return {"tourist": tourist, "ids": {name: row.id for name, row in seeded.items()}}


@pytest.mark.parametrize(
    ("group", "names"),
    [
        pytest.param(UPCOMING, ["today", "january"], id="upcoming"),
        pytest.param(PAST, ["yesterday"], id="past"),
        pytest.param(
            ReservationGroup.cancelled, ["cancelled-ahead", "cancelled-behind"], id="cancelled"
        ),
        pytest.param(ReservationGroup.expired, ["pending-ended-now", "expired"], id="expired"),
    ],
)
async def test_each_reservation_is_in_one_group_and_only_one(
    reservation_service, one_of_each, group: ReservationGroup, names: list[str]
):
    """Happy path and edges: today is upcoming, yesterday past, and the clock decides expiry."""
    ids = one_of_each["ids"]

    rows = await reservation_service.own_reservations(
        one_of_each["tourist"], group, limit=100, offset=0
    )

    assert [row.reservation.id for row in rows] == [ids[name] for name in names]


async def test_an_ended_pending_reservation_shows_as_expired_and_stays_pending(
    reservation_service, one_of_each
):
    """Edge case (A8): the status shown is the real one; the column is not touched."""
    rows = await reservation_service.own_reservations(
        one_of_each["tourist"], ReservationGroup.expired, limit=100, offset=0
    )

    assert [(row.status, row.reservation.status) for row in rows] == [
        (EXPIRED, PENDING),
        (EXPIRED, EXPIRED),
    ]


@pytest.mark.parametrize(
    ("expires_at", "group", "status"),
    [
        pytest.param(NOW + timedelta(seconds=1), UPCOMING, PENDING, id="a-second-left"),
        pytest.param(NOW, ReservationGroup.expired, EXPIRED, id="ended-now"),
    ],
)
async def test_a_pending_reservation_is_upcoming_while_payable(
    reservation_service,
    persist_package,
    persist_reservation,
    persist_user,
    expires_at: datetime,
    group: ReservationGroup,
    status: ReservationStatus,
):
    """Edge case: the window ends at expires_at; from then on it is expired, not upcoming."""
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=date(2027, 1, 6), expires_at=expires_at
    )

    rows = await reservation_service.own_reservations(tourist, group, limit=100, offset=0)

    assert [(row.reservation.id, row.status) for row in rows] == [(reservation.id, status)]


async def test_a_tourist_never_reads_another_tourist_reservations(
    reservation_service, one_of_each, persist_user
):
    """Unhappy path (D3): a tourist with no reservation reads none, in any group."""
    stranger = await persist_user()

    for group in ReservationGroup:
        assert (
            await reservation_service.own_reservations(stranger, group, limit=100, offset=0) == []
        )


async def test_upcoming_come_soonest_first_and_the_rest_latest_first(
    reservation_service, persist_package, persist_reservation, persist_user
):
    """Edge case: two on the same day go by id, so the order is total."""
    tourist = await persist_user()
    first, second = await persist_package(), await persist_package()
    seeded = [
        await persist_reservation(first, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW)
        for day in (date(2027, 2, 1), date(2027, 1, 6), date(2026, 12, 1), date(2026, 11, 1))
    ]
    same_day = await persist_reservation(
        second, tourist, day=date(2027, 1, 6), status=CONFIRMED, expires_at=PAST_WINDOW
    )

    upcoming = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)
    past = await reservation_service.own_reservations(tourist, PAST, limit=100, offset=0)

    assert [row.reservation.id for row in upcoming] == [seeded[1].id, same_day.id, seeded[0].id]
    assert [row.reservation.id for row in past] == [seeded[2].id, seeded[3].id]


async def test_pages_follow_the_order_without_repeating_or_skipping(
    reservation_service, persist_package, persist_reservation, persist_user
):
    """Happy path: limit and offset cut the same order into consecutive pages."""
    tourist = await persist_user()
    package = await persist_package()
    ids = [
        (
            await persist_reservation(
                package,
                tourist,
                day=TODAY + timedelta(days=n),
                status=CONFIRMED,
                expires_at=PAST_WINDOW,
            )
        ).id
        for n in range(5)
    ]

    pages = [
        await reservation_service.own_reservations(tourist, UPCOMING, limit=2, offset=offset)
        for offset in (0, 2, 4, 6)
    ]

    assert [[row.reservation.id for row in page] for page in pages] == [
        ids[0:2],
        ids[2:4],
        ids[4:5],
        [],
    ]


async def test_today_is_the_date_in_colombia(
    reservation_service, persist_package, persist_reservation, persist_user, monkeypatch
):
    """Edge case: at 23:30 of the 15th in Bogotá a reservation of the 15th is still upcoming."""
    monkeypatch.setattr(
        availability_rules, "utc_now", lambda: datetime(2026, 12, 16, 4, 30, tzinfo=UTC)
    )
    tourist = await persist_user()
    reservation = await persist_reservation(
        await persist_package(), tourist, day=TODAY, status=CONFIRMED, expires_at=PAST_WINDOW
    )

    upcoming = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)

    assert [row.reservation.id for row in upcoming] == [reservation.id]


async def test_each_row_comes_with_its_own_package_loaded(
    reservation_service, persist_package, persist_reservation, persist_user, db_session
):
    """Edge case (E1): each row comes with its own package, inactive or in the bin too."""
    tourist = await persist_user()
    packages = [
        await persist_package(name=NAMES[0]),
        await persist_package(name=NAMES[1], is_available=False),
        await persist_package(name=NAMES[2], deleted_at=NOW - timedelta(days=1)),
    ]
    for n, package in enumerate(packages):
        await persist_reservation(
            package, tourist, day=date(2027, 1, 6 + n), status=CONFIRMED, expires_at=PAST_WINDOW
        )
    db_session.expunge_all()

    rows = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)

    assert [row.reservation.service.name for row in rows] == list(NAMES)


# --- GET /reservas/mias ---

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
}
CREATED = datetime(2026, 12, 10, 15, 30, tzinfo=UTC)


def _instant(text: str) -> datetime:
    """Reads an instant of the JSON; SQLite gives it back without a zone, and it is UTC (BE-31)."""
    moment = datetime.fromisoformat(text)
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)


async def test_a_tourist_reads_an_upcoming_reservation_with_its_creation(
    client, persist_package, persist_reservation, persist_user, make_auth_headers
):
    """Happy path: 200 with the reservation, its real status and created_at (B5); no cedula."""
    tourist = await persist_user()
    package = await persist_package()
    reservation = await persist_reservation(
        package,
        tourist,
        day=date(2027, 1, 6),
        status=CONFIRMED,
        expires_at=PAST_WINDOW,
        created_at=CREATED,
    )

    response = await client.get("/reservas/mias", headers=make_auth_headers(tourist))

    assert response.status_code == 200
    [answer] = response.json()
    assert set(answer) == ANSWER_KEYS
    assert {key: answer[key] for key in ANSWER_KEYS - {"expires_at", "created_at"}} == {
        "id": reservation.id,
        "service_id": package.id,
        "service_name": package.name,
        "reservation_date": "2027-01-06",
        "status": "confirmed",
        "total_amount": "50000.00",
        "party_size_snapshot": 4,
    }
    assert (_instant(answer["expires_at"]), _instant(answer["created_at"])) == (
        PAST_WINDOW,
        CREATED,
    )
    assert tourist.cedula not in response.text


async def test_each_row_shows_the_name_of_its_own_package(
    client, persist_package, persist_reservation, persist_user, make_auth_headers
):
    """Happy path (E1): two packages with two names; each row shows its own."""
    tourist = await persist_user()
    first = await persist_package(name=NAMES[0])
    second = await persist_package(name=NAMES[1])
    in_first, in_second = [
        await persist_reservation(
            package, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW
        )
        for package, day in ((first, date(2027, 1, 6)), (second, date(2027, 1, 7)))
    ]

    response = await client.get("/reservas/mias", headers=make_auth_headers(tourist))

    assert response.status_code == 200
    shown = [(item["id"], item["service_id"], item["service_name"]) for item in response.json()]
    assert shown == [(in_first.id, first.id, NAMES[0]), (in_second.id, second.id, NAMES[1])]


async def test_an_inactive_package_or_one_in_the_recycle_bin_still_gives_its_name(
    client, persist_package, persist_reservation, persist_user, make_auth_headers
):
    """Edge case (E1): the name is the package's current one, whatever the package's state."""
    tourist = await persist_user()
    inactive = await persist_package(name=NAMES[1], is_available=False)
    binned = await persist_package(name=NAMES[2], deleted_at=NOW - timedelta(days=1))
    for package, day in ((inactive, date(2027, 1, 6)), (binned, date(2027, 1, 7))):
        await persist_reservation(
            package, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW
        )

    response = await client.get("/reservas/mias", headers=make_auth_headers(tourist))

    assert response.status_code == 200
    assert [item["service_name"] for item in response.json()] == [NAMES[1], NAMES[2]]


async def test_the_expired_group_shows_the_real_status(
    client, persist_package, persist_reservation, persist_user, make_auth_headers, db_session
):
    """Edge case (A8): an ended pending reservation answers expired; its row stays pending."""
    tourist = await persist_user()
    ended = await persist_reservation(
        await persist_package(), tourist, day=date(2027, 1, 6), expires_at=NOW
    )

    response = await client.get(
        "/reservas/mias", params={"group": "expired"}, headers=make_auth_headers(tourist)
    )

    assert response.status_code == 200
    assert [(item["id"], item["status"]) for item in response.json()] == [(ended.id, "expired")]
    await db_session.refresh(ended)
    assert ended.status is PENDING


async def test_without_a_group_the_upcoming_ones_answer(client, one_of_each, make_auth_headers):
    """Edge case (C12): the group defaults to upcoming, as the sources put them first."""
    headers = make_auth_headers(one_of_each["tourist"])

    default = await client.get("/reservas/mias", headers=headers)
    upcoming = await client.get("/reservas/mias", params={"group": "upcoming"}, headers=headers)

    assert default.status_code == upcoming.status_code == 200
    assert default.json() == upcoming.json()
    ids = one_of_each["ids"]
    assert [item["id"] for item in default.json()] == [ids["today"], ids["january"]]


async def test_the_group_all_has_every_reservation_latest_day_first(
    client, one_of_each, make_auth_headers
):
    """Happy path (BE-95): the seven, with their real status, and none of another tourist."""
    response = await client.get(
        "/reservas/mias",
        params={"group": "all"},
        headers=make_auth_headers(one_of_each["tourist"]),
    )

    assert response.status_code == 200
    ids = one_of_each["ids"]
    assert [(item["id"], item["status"]) for item in response.json()] == [
        (ids["pending-ended-now"], "expired"),
        (ids["expired"], "expired"),
        (ids["cancelled-ahead"], "cancelled"),
        (ids["january"], "confirmed"),
        (ids["today"], "confirmed"),
        (ids["yesterday"], "confirmed"),
        (ids["cancelled-behind"], "cancelled"),
    ]


async def test_in_the_group_all_two_of_the_same_day_go_by_id_descending(
    client, persist_package, persist_reservation, persist_user, make_auth_headers
):
    """Edge case (BE-95): the id breaks the tie of the day, so the order is total."""
    tourist = await persist_user()
    first, second = [
        await persist_reservation(
            await persist_package(), tourist, day=TODAY, status=CONFIRMED, expires_at=PAST_WINDOW
        )
        for _ in range(2)
    ]

    response = await client.get(
        "/reservas/mias", params={"group": "all"}, headers=make_auth_headers(tourist)
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [second.id, first.id]


async def test_the_pages_of_the_group_all_neither_repeat_nor_skip(
    client, one_of_each, make_auth_headers
):
    """Edge case (BE-95): two consecutive pages hold the seven, in the order of the listing."""
    headers = make_auth_headers(one_of_each["tourist"])

    pages = [
        await client.get(
            "/reservas/mias", params={"group": "all", "limit": 4, "offset": offset}, headers=headers
        )
        for offset in (0, 4)
    ]

    assert [page.status_code for page in pages] == [200, 200]
    ids = one_of_each["ids"]
    assert [[item["id"] for item in page.json()] for page in pages] == [
        [ids["pending-ended-now"], ids["expired"], ids["cancelled-ahead"], ids["january"]],
        [ids["today"], ids["yesterday"], ids["cancelled-behind"]],
    ]


@pytest.mark.parametrize(
    ("days", "names"),
    [
        pytest.param(
            {"date_from": "2027-01-07"},
            ["pending-ended-now", "expired", "cancelled-ahead"],
            id="from-only",
        ),
        pytest.param({"date_to": "2026-12-14"}, ["yesterday", "cancelled-behind"], id="to-only"),
        pytest.param(
            {"date_from": "2026-12-14", "date_to": "2027-01-06"},
            ["january", "today", "yesterday"],
            id="both",
        ),
        pytest.param(
            {"date_from": "2027-01-06", "date_to": "2027-01-06"}, ["january"], id="a-single-day"
        ),
    ],
)
async def test_the_days_of_the_service_filter_with_both_ends_included(
    client, one_of_each, make_auth_headers, days: dict, names: list[str]
):
    """Happy path (BE-95): either end alone or both; a reservation on an end is in."""
    response = await client.get(
        "/reservas/mias",
        params={"group": "all", **days},
        headers=make_auth_headers(one_of_each["tourist"]),
    )

    assert response.status_code == 200
    ids = one_of_each["ids"]
    assert [item["id"] for item in response.json()] == [ids[name] for name in names]


@pytest.mark.parametrize(
    ("status", "names"),
    [
        pytest.param(PENDING, [], id="pending"),
        pytest.param(CONFIRMED, ["january", "today", "yesterday"], id="confirmed"),
        pytest.param(CANCELLED, ["cancelled-ahead", "cancelled-behind"], id="cancelled"),
        pytest.param(EXPIRED, ["pending-ended-now", "expired"], id="expired"),
    ],
)
async def test_each_status_filters_by_the_real_one(
    client, one_of_each, make_auth_headers, status: ReservationStatus, names: list[str]
):
    """Happy path and edge (BE-95): a pending one whose window ended is expired, not pending."""
    response = await client.get(
        "/reservas/mias",
        params={"group": "all", "status": status.value},
        headers=make_auth_headers(one_of_each["tourist"]),
    )

    assert response.status_code == 200
    ids = one_of_each["ids"]
    assert [(item["id"], item["status"]) for item in response.json()] == [
        (ids[name], status.value) for name in names
    ]


async def test_status_days_and_group_combine(
    client, persist_package, persist_reservation, persist_user, make_auth_headers
):
    """Happy path (BE-95): each of the three leaves out a reservation the other two let in."""
    tourist = await persist_user()
    package = await persist_package()
    today, payable = [
        await persist_reservation(package, tourist, day=day, status=status, expires_at=expires_at)
        for day, status, expires_at in (
            (TODAY, CONFIRMED, PAST_WINDOW),
            (date(2026, 12, 20), PENDING, NOW + timedelta(minutes=10)),
            (date(2026, 12, 14), CONFIRMED, PAST_WINDOW),
            (date(2027, 1, 6), CONFIRMED, PAST_WINDOW),
        )
    ][:2]
    headers = make_auth_headers(tourist)

    answers = {
        status: await client.get(
            "/reservas/mias",
            params={"group": "upcoming", "status": status, "date_to": "2026-12-31"},
            headers=headers,
        )
        for status in ("confirmed", "pending")
    }

    assert [answer.status_code for answer in answers.values()] == [200, 200]
    shown = {status: [item["id"] for item in answer.json()] for status, answer in answers.items()}
    assert shown == {"confirmed": [today.id], "pending": [payable.id]}


@pytest.mark.parametrize(
    "params",
    [
        pytest.param({"date_to": "2026-12-14"}, id="past-days-without-a-group"),
        pytest.param({"group": "cancelled", "status": "confirmed"}, id="group-against-status"),
    ],
)
async def test_filters_that_exclude_each_other_answer_an_empty_page(
    client, one_of_each, make_auth_headers, params: dict
):
    """Edge case (BE-95): without a group the upcoming ones rule, so past days match nothing."""
    response = await client.get(
        "/reservas/mias", params=params, headers=make_auth_headers(one_of_each["tourist"])
    )

    assert (response.status_code, response.json()) == (200, [])


@pytest.mark.parametrize(
    "params",
    [
        *(pytest.param({"status": status.value}, id=status.value) for status in ReservationStatus),
        pytest.param({"date_from": "2026-01-01"}, id="from"),
        pytest.param({"date_to": "2027-12-31"}, id="to"),
        pytest.param(
            {"status": "confirmed", "date_from": "2026-01-01", "date_to": "2027-12-31"}, id="all"
        ),
    ],
)
async def test_no_filter_shows_another_tourist_reservations(
    client, one_of_each, persist_user, make_auth_headers, params: dict
):
    """Unhappy path (D3): filters that match others' reservations give a stranger none."""
    response = await client.get(
        "/reservas/mias",
        params={"group": "all", **params},
        headers=make_auth_headers(await persist_user()),
    )

    assert (response.status_code, response.json()) == (200, [])


async def test_a_tourist_reads_only_their_own_whatever_the_query(
    client, one_of_each, persist_user, make_auth_headers
):
    """Unhappy path (D3): another tourist gets an empty page in every group."""
    stranger = await persist_user()

    for group in ReservationGroup:
        response = await client.get(
            "/reservas/mias",
            params={"group": group.value, "limit": 100},
            headers=make_auth_headers(stranger),
        )
        assert (response.status_code, response.json()) == (200, [])


async def test_limit_and_offset_cut_the_page(client, one_of_each, make_auth_headers):
    """Happy path: the second page of one holds the second upcoming reservation."""
    response = await client.get(
        "/reservas/mias",
        params={"limit": 1, "offset": 1},
        headers=make_auth_headers(one_of_each["tourist"]),
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [one_of_each["ids"]["january"]]


@pytest.mark.parametrize(
    ("params", "raw_field"),
    [
        pytest.param({"group": "proximas"}, "group", id="unknown-group"),
        pytest.param({"limit": 0}, "limit", id="limit-zero"),
        pytest.param({"limit": 101}, "limit", id="limit-over-100"),
        pytest.param({"offset": -1}, "offset", id="negative-offset"),
        pytest.param({"status": "live"}, "status", id="live-is-the-admins"),
        pytest.param({"date_from": "x"}, "date_from", id="malformed-day"),
        pytest.param(
            {"date_from": "2027-01-10", "date_to": "2027-01-05"}, "query", id="days-inverted"
        ),
    ],
)
async def test_a_malformed_query_answers_422(
    client, persist_user, make_auth_headers, params: dict, raw_field: str
):
    """Unhappy path: the group, the filters and the page are the DTO's to judge."""
    response = await client.get(
        "/reservas/mias", params=params, headers=make_auth_headers(await persist_user())
    )

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]


def test_the_contract_publishes_an_optional_group_and_page() -> None:
    """The OpenAPI of the route: six optional query parameters and the five groups."""
    operation = app.openapi()["paths"]["/reservas/mias"]["get"]

    query = {p["name"]: p["required"] for p in operation["parameters"] if p["in"] == "query"}
    assert query == {
        "group": False,
        "status": False,
        "date_from": False,
        "date_to": False,
        "limit": False,
        "offset": False,
    }
    schemas = app.openapi()["components"]["schemas"]
    assert schemas["ReservationGroup"]["enum"] == [
        "upcoming",
        "past",
        "cancelled",
        "expired",
        "all",
    ]
    assert set(schemas["OwnReservationResponse"]["properties"]) == ANSWER_KEYS
