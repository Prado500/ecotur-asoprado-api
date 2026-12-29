"""Tests of the reservations of each package, their value, their rate and its views (BE-75, BE-96).

GET /reservas/por-paquete (ADR-0043, ADR-0044): a row for every package, the totals of the
platform and how many packages are active. A reservation counts in the period it was created, in
days of Colombia, which start at 05:00 UTC, and is worth the price it froze; a view counts on its
own day. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá. Who may not read it is in
tests/test_route_guards.py.
"""

import itertools
from collections.abc import Awaitable, Callable
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any, NamedTuple

import pytest
from sqlalchemy import select

from app.main import app
from app.models.audit import AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.models.service import TouristService
from app.models.user import UserRole
from app.services import availability_rules

ROUTE = "/reservas/por-paquete"
NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
PAST_WINDOW = NOW - timedelta(days=30)
IN_NOVEMBER = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
IN_DECEMBER = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
TRASHED_AT = datetime(2026, 12, 12, 15, 0, tzinfo=UTC)
PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
COUNTS = ("pending", "confirmed", "cancelled", "expired")
NO_RESERVATIONS = {
    "pending": 0,
    "confirmed": 0,
    "cancelled": 0,
    "expired": 0,
    "initiated": 0,
    "confirmed_amount": "0.00",
    "conversion_rate": None,
}

Book = Callable[..., Awaitable[list[Reservation]]]
Read = Callable[..., Awaitable[Any]]


class Portfolio(NamedTuple):
    """Four packages, one of each kind, with the reservations of three of them."""

    active: TouristService
    inactive: TouristService
    trashed: TouristService
    unbooked: TouristService


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one the reservation service reads."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def book(persist_user, persist_reservation) -> Book:
    """Factory that seeds reservations of a package, each by its own tourist on its own day."""
    days = (date(2027, 1, 1) + timedelta(days=offset) for offset in itertools.count())

    async def _book(
        package: TouristService,
        status: ReservationStatus,
        *,
        times: int = 1,
        expires_at: datetime = PAST_WINDOW,
        created_at: datetime = IN_DECEMBER,
    ) -> list[Reservation]:
        return [
            await persist_reservation(
                package,
                await persist_user(),
                day=next(days),
                status=status,
                expires_at=expires_at,
                created_at=created_at,
            )
            for _ in range(times)
        ]

    return _book


@pytest.fixture
def read(client, persist_user, make_auth_headers) -> Read:
    """Factory that asks a route as a new admin, or another role, and returns its 200 body."""

    async def _read(path: str = ROUTE, *, role: UserRole = UserRole.admin, **params: str) -> Any:
        reader = await persist_user(role=role)
        response = await client.get(path, params=params, headers=make_auth_headers(reader))
        assert response.status_code == 200
        return response.json()

    return _read


@pytest.fixture
async def portfolio(persist_package, persist_views, book) -> Portfolio:
    """Seeds the four packages: twelve reservations, two and two, in November and December.

    The three that have reservations have views too, 308 in November and 130 in December.
    """
    active = await persist_package(name="Cabalgata Por La Ribera", base_price=Decimal("85000.00"))
    inactive = await persist_package(
        name="Taller De Metalmecánica", base_price=Decimal("60000.00"), is_available=False
    )
    trashed = await persist_package(
        name="Ruta Del Cacao",
        base_price=Decimal("40000.00"),
        is_available=False,
        deleted_at=TRASHED_AT,
    )
    unbooked = await persist_package(name="Avistamiento De Aves")

    await book(active, PENDING, expires_at=NOW + timedelta(minutes=10))
    await book(active, PENDING, expires_at=NOW - timedelta(minutes=1))
    await book(active, CONFIRMED, times=3)
    await book(active, CONFIRMED, created_at=IN_NOVEMBER)
    await book(active, EXPIRED, times=6, created_at=IN_NOVEMBER)
    await book(inactive, CONFIRMED)
    await book(inactive, CANCELLED, created_at=IN_NOVEMBER)
    await book(trashed, CONFIRMED, created_at=IN_NOVEMBER)
    await book(trashed, PENDING, expires_at=NOW - timedelta(hours=1))

    await persist_views(active, IN_NOVEMBER.date(), 300)
    await persist_views(active, IN_DECEMBER.date(), 100)
    await persist_views(inactive, IN_DECEMBER.date(), 30)
    await persist_views(trashed, IN_NOVEMBER.date(), 8)
    return Portfolio(active, inactive, trashed, unbooked)


@pytest.mark.parametrize("role", [UserRole.admin, UserRole.superadmin])
async def test_an_admin_or_a_superadmin_reads_every_package_and_the_totals(
    portfolio, read, role: UserRole
):
    """Happy path: the whole answer, each package with its own numbers, by id."""
    body = await read(role=role)

    assert body == {
        "active_packages": 2,
        "total_views": 438,
        "totals": {
            "pending": 1,
            "confirmed": 6,
            "cancelled": 1,
            "expired": 8,
            "initiated": 16,
            "confirmed_amount": "440000.00",
            "conversion_rate": 0.375,
        },
        "packages": [
            {
                "id": portfolio.active.id,
                "name": "Cabalgata Por La Ribera",
                "base_price": "85000.00",
                "party_size": 4,
                "is_available": True,
                "deleted_at": None,
                "views": 400,
                "reservations": {
                    "pending": 1,
                    "confirmed": 4,
                    "cancelled": 0,
                    "expired": 7,
                    "initiated": 12,
                    "confirmed_amount": "340000.00",
                    "conversion_rate": 0.3333,
                },
            },
            {
                "id": portfolio.inactive.id,
                "name": "Taller De Metalmecánica",
                "base_price": "60000.00",
                "party_size": 4,
                "is_available": False,
                "deleted_at": None,
                "views": 30,
                "reservations": {
                    "pending": 0,
                    "confirmed": 1,
                    "cancelled": 1,
                    "expired": 0,
                    "initiated": 2,
                    "confirmed_amount": "60000.00",
                    "conversion_rate": 0.5,
                },
            },
            {
                "id": portfolio.trashed.id,
                "name": "Ruta Del Cacao",
                "base_price": "40000.00",
                "party_size": 4,
                "is_available": False,
                "deleted_at": "2026-12-12T15:00:00",  # SQLite drops the zone
                "views": 8,
                "reservations": {
                    "pending": 0,
                    "confirmed": 1,
                    "cancelled": 0,
                    "expired": 1,
                    "initiated": 2,
                    "confirmed_amount": "40000.00",
                    "conversion_rate": 0.5,
                },
            },
            {
                "id": portfolio.unbooked.id,
                "name": "Avistamiento De Aves",
                "base_price": "50000.00",
                "party_size": 4,
                "is_available": True,
                "deleted_at": None,
                "views": 0,
                "reservations": NO_RESERVATIONS,
            },
        ],
    }


@pytest.mark.parametrize(
    ("period", "initiated", "views"),
    [
        pytest.param({}, 16, 438, id="no-period"),
        pytest.param(
            {"created_from": "2026-11-01", "created_to": "2026-11-30"}, 9, 308, id="only-november"
        ),
        pytest.param({"created_from": "2027-01-01"}, 0, 0, id="a-period-with-none"),
    ],
)
async def test_the_totals_are_the_sum_of_the_rows_and_the_counts_of_the_platform(
    portfolio, read, period: dict[str, str], initiated: int, views: int
):
    """Happy path: both routes agree for one period, and no package goes missing in it."""
    body = await read(**period)
    platform = await read("/reservas/por-estado", **period)

    totals = body["totals"]
    rows = [package["reservations"] for package in body["packages"]]
    assert totals["initiated"] == initiated
    assert {name: totals[name] for name in COUNTS} == platform
    for name in (*COUNTS, "initiated"):
        assert totals[name] == sum(row[name] for row in rows)
    assert Decimal(totals["confirmed_amount"]) == sum(
        Decimal(row["confirmed_amount"]) for row in rows
    )
    assert body["total_views"] == views
    assert body["total_views"] == sum(package["views"] for package in body["packages"])
    assert [package["id"] for package in body["packages"]] == [p.id for p in portfolio]
    # The period cuts the reservations and the views, and not the packages.
    assert body["active_packages"] == 2


@pytest.mark.parametrize(
    ("confirmed", "expired", "rate"),
    [
        pytest.param(4, 8, 0.3333, id="four-of-twelve"),
        pytest.param(1, 0, 1, id="one-of-one"),
        pytest.param(1, 31, 0.0313, id="an-exact-half-goes-up"),
        pytest.param(0, 3, 0, id="none-confirmed"),
        pytest.param(0, 0, None, id="none-initiated"),
    ],
)
async def test_the_rate_is_confirmed_over_initiated_with_four_decimals(
    persist_package, book, read, confirmed: int, expired: int, rate: float | None
):
    """Edge cases of the rate: 1 of 32 is 0.03125, and null is not the 0 of "nobody paid"."""
    package = await persist_package()
    await book(package, CONFIRMED, times=confirmed)
    await book(package, EXPIRED, times=expired)

    body = await read()

    assert body["packages"][0]["reservations"]["conversion_rate"] == rate
    assert body["totals"]["conversion_rate"] == rate


async def test_the_rate_of_the_totals_is_not_the_average_of_the_rows(persist_package, book, read):
    """Edge case: 1 of 1 and 0 of 3 are 1 of 4, and not the half their rates average."""
    await book(await persist_package(), CONFIRMED)
    await book(await persist_package(), EXPIRED, times=3)

    body = await read()

    rates = [package["reservations"]["conversion_rate"] for package in body["packages"]]
    assert rates == [1, 0]
    assert body["totals"]["conversion_rate"] == 0.25


@pytest.mark.parametrize(
    ("period", "amount"),
    [
        pytest.param({"created_from": "2026-12-13"}, "110.00", id="from-the-13th"),
        pytest.param({"created_to": "2026-12-13"}, "11.00", id="up-to-the-13th"),
        pytest.param(
            {"created_from": "2026-12-13", "created_to": "2026-12-13"}, "10.00", id="only-the-13th"
        ),
    ],
)
async def test_the_period_is_a_range_of_creation_days_in_colombia(
    persist_package, book, read, period: dict[str, str], amount: str
):
    """Edge case: 04:59 UTC of the 13th is the 12th in Bogotá; 05:00 is the 13th.

    Each package has one reservation and a price of its own, so the sum says which ones count.
    """
    for price, created_at in [
        ("1.00", datetime(2026, 12, 13, 4, 59, tzinfo=UTC)),
        ("10.00", datetime(2026, 12, 13, 5, 0, tzinfo=UTC)),
        ("100.00", datetime(2026, 12, 14, 5, 0, tzinfo=UTC)),
    ]:
        package = await persist_package(base_price=Decimal(price))
        await book(package, CONFIRMED, created_at=created_at)

    body = await read(**period)

    assert body["totals"]["confirmed_amount"] == amount


@pytest.mark.parametrize(
    ("period", "views"),
    [
        pytest.param({"created_from": "2026-12-13"}, [110, 0], id="from-the-13th"),
        pytest.param({"created_to": "2026-12-13"}, [11, 5], id="up-to-the-13th"),
        pytest.param(
            {"created_from": "2026-12-13", "created_to": "2026-12-13"}, [10, 0], id="only-the-13th"
        ),
    ],
)
async def test_the_period_cuts_the_views_by_their_day_with_both_ends_included(
    persist_package, persist_views, read, period: dict[str, str], views: list[int]
):
    """Edge case: each day has a count of its own, so the sum says which days count."""
    package = await persist_package()
    await persist_views(package, date(2026, 12, 12), 1)
    await persist_views(package, date(2026, 12, 13), 10)
    await persist_views(package, date(2026, 12, 14), 100)
    await persist_views(await persist_package(), date(2026, 12, 12), 5)

    body = await read(**period)

    assert [row["views"] for row in body["packages"]] == views
    assert body["total_views"] == sum(views)


async def test_a_notice_adds_one_to_the_views_of_its_package_and_to_the_total(
    portfolio, client, read
):
    """Happy path: what the public route counts is what an admin reads, today included."""
    today = {"created_from": "2026-12-15", "created_to": "2026-12-15"}
    before = await read()

    notice = await client.post(f"/servicios/{portfolio.active.id}/vistas")

    assert notice.status_code == 204
    after = await read()
    assert [row["views"] for row in before["packages"]] == [400, 30, 8, 0]
    assert [row["views"] for row in after["packages"]] == [401, 30, 8, 0]
    assert (before["total_views"], after["total_views"]) == (438, 439)
    assert (await read(**today))["total_views"] == 1
    # A view is not a reservation: no figure moves.
    assert after["totals"] == before["totals"]


@pytest.mark.parametrize(
    ("params", "raw_field"),
    [
        pytest.param(
            {"created_from": "2026-12-13", "created_to": "2026-12-12"}, "query", id="inverted"
        ),
        pytest.param({"created_to": "diciembre"}, "created_to", id="no-date"),
    ],
)
async def test_a_malformed_period_answers_422(
    client, persist_user, make_auth_headers, params: dict[str, str], raw_field: str
):
    """Unhappy path: the period's form is the DTO's to judge, as in the counts by status."""
    reader = await persist_user(role=UserRole.admin)

    response = await client.get(ROUTE, params=params, headers=make_auth_headers(reader))

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]


async def test_a_trashed_package_is_not_active_whatever_its_flag(client, persist_package, read):
    """Edge case: active is what the public catalog shows, which looks at both columns."""
    shown = await persist_package()
    await persist_package(is_available=True, deleted_at=TRASHED_AT)

    body = await read()
    catalog = await client.get("/servicios/")

    assert body["active_packages"] == 1
    assert [package["id"] for package in catalog.json()] == [shown.id]


async def test_with_no_package_the_answer_is_empty_and_in_zeros(read):
    """Edge case: the totals are there without a single row to add."""
    assert await read() == {
        "active_packages": 0,
        "total_views": 0,
        "totals": NO_RESERVATIONS,
        "packages": [],
    }


async def test_reading_the_metrics_writes_nothing(persist_package, book, read, db_session):
    """Edge case: a pending reservation past its window counts as expired and stays as stored."""
    [stale] = await book(await persist_package(), PENDING, expires_at=NOW - timedelta(hours=1))

    body = await read()

    assert body["totals"]["expired"] == 1
    await db_session.refresh(stale)
    assert stale.status is PENDING
    assert (await db_session.scalars(select(AuditLog))).all() == []


def test_the_contract_publishes_an_optional_period_and_the_figures() -> None:
    """The OpenAPI: two optional dates in, the figures and the views out, the rate nullable."""
    contract = app.openapi()

    operation = contract["paths"][ROUTE]["get"]
    query = {p["name"]: p["required"] for p in operation["parameters"] if p["in"] == "query"}
    assert query == {"created_from": False, "created_to": False}
    schemas = contract["components"]["schemas"]
    for schema, field in [
        (schemas["PackageMetricsResponse"], "views"),
        (schemas["PlatformMetricsResponse"], "total_views"),
    ]:
        assert schema["properties"][field]["type"] == "integer"
        assert field in schema["required"]
    figures = schemas["ReservationFiguresResponse"]
    assert set(figures["required"]) == set(NO_RESERVATIONS)
    rate = figures["properties"]["conversion_rate"]
    assert [option["type"] for option in rate["anyOf"]] == ["number", "null"]


async def test_the_package_listings_carry_no_figures(portfolio, client, read):
    """Guard: the public catalog and the two admin listings keep their exact keys."""
    listed = {
        "id",
        "name",
        "description",
        "category",
        "base_price",
        "party_size",
        "is_available",
        "availability_mode",
        "availability_windows",
        "min_lead_days",
        "images",
    }

    catalog = await client.get("/servicios/")
    inactive = await read("/servicios/admin/inactivos")
    trashed = await read("/servicios/admin/eliminados")

    assert catalog.status_code == 200
    assert [set(package) for package in catalog.json()] == [listed, listed]
    assert [set(package) for package in inactive] == [listed]
    assert [set(package) for package in trashed] == [listed | {"created_at", "deleted_at"}]
