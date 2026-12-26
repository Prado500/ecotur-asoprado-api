"""Tests of the query values PostgreSQL refuses: they answer 422 and not 500 (BE-97, E2).

PostgreSQL takes no null character in a text and no integer over 2**63 - 1. The suite runs on
SQLite, which takes the first and overflows on the second, so what these cases fix is that
neither value gets past the DTO of the parameters.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest
from httpx import AsyncClient, Response

from app.models.reservation import ReservationStatus
from app.models.user import UserRole
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
LARGEST_OFFSET = 9223372036854775807
DIRECTORY, RECYCLE_BIN = "/usuarios/", "/usuarios/admin/eliminados"
RESERVATIONS, OWN_RESERVATIONS = "/reservas/", "/reservas/mias"


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, which decides that the seeded reservation is upcoming."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@dataclass(frozen=True)
class PagedListing:
    """One of the four routes that take a page, with a viewer who may read it.

    Attributes:
        path: The path of the route.
        client: The client bound to the app.
        headers: The bearer headers of the viewer.
    """

    path: str
    client: AsyncClient
    headers: dict[str, str]

    async def get(self, **params: Any) -> Response:
        """Asks for the listing with the given query parameters."""
        return await self.client.get(self.path, params=params, headers=self.headers)


@pytest.fixture(
    params=[DIRECTORY, RECYCLE_BIN, RESERVATIONS, OWN_RESERVATIONS],
    ids=["directory", "recycle-bin", "reservations", "own-reservations"],
)
async def listing_with_a_row(
    request, client, persist_user, persist_package, persist_reservation, make_auth_headers
) -> PagedListing:
    """Each of the four routes in turn, over data that gives every one of them a row."""
    tourist = await persist_user()
    await persist_user(deleted_at=NOW, is_active=False)
    await persist_reservation(
        await persist_package(),
        tourist,
        day=date(2027, 1, 6),
        status=ReservationStatus.confirmed,
        expires_at=NOW - timedelta(days=30),
    )
    admin = await persist_user(role=UserRole.admin)
    viewer = tourist if request.param == OWN_RESERVATIONS else admin
    return PagedListing(request.param, client, make_auth_headers(viewer))


def assert_rejects(response: Response, raw_field: str) -> None:
    """Checks a 422 whose only error names this parameter."""
    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]


@pytest.mark.parametrize("value", ["\x00", "a\x00b"], ids=["alone", "in-the-middle"])
@pytest.mark.parametrize(
    ("path", "raw_field"),
    [(DIRECTORY, "search"), (RECYCLE_BIN, "search"), (RESERVATIONS, "cedula")],
    ids=["directory", "recycle-bin", "reservations"],
)
async def test_be97_null_character_is_a_422_that_names_the_parameter(
    client, persist_user, make_auth_headers, path, raw_field, value
):
    """Unhappy path: PostgreSQL would refuse the text, so the DTO refuses it first."""
    admin = await persist_user(role=UserRole.admin)

    response = await client.get(path, params={raw_field: value}, headers=make_auth_headers(admin))

    assert_rejects(response, raw_field)


async def test_be97_offset_over_the_largest_integer_is_a_422(listing_with_a_row):
    """Unhappy path: one more than PostgreSQL takes."""
    assert_rejects(await listing_with_a_row.get(offset=LARGEST_OFFSET + 1), "offset")


async def test_be97_largest_offset_is_an_empty_page(listing_with_a_row):
    """Edge case: the largest offset skips the row that the first page brings."""
    first_page = await listing_with_a_row.get()
    assert first_page.status_code == 200
    assert len(first_page.json()) == 1

    response = await listing_with_a_row.get(offset=LARGEST_OFFSET)

    assert (response.status_code, response.json()) == (200, [])


@pytest.mark.parametrize(
    ("path", "state"),
    [(DIRECTORY, {}), (RECYCLE_BIN, {"deleted_at": NOW, "is_active": False})],
    ids=["directory", "recycle-bin"],
)
async def test_be97_search_with_a_line_break_still_finds_the_account(
    client, persist_user, make_auth_headers, path, state
):
    """Edge case: only the null character is refused; a line break counts as a space."""
    admin = await persist_user(role=UserRole.admin)
    jose = await persist_user(first_name="José", last_name="Núñez", **state)
    await persist_user(first_name="Ana", last_name="Gómez", **state)

    response = await client.get(
        path, params={"search": "jose\nnunez"}, headers=make_auth_headers(admin)
    )

    assert response.status_code == 200
    assert [row["cedula"] for row in response.json()] == [jose.cedula]
