"""Tests of the two account listings: search, role and page (BE-97, ADR-0039).

GET /usuarios/ and its recycle bin take the same query, so every case runs on both routes; in
the bin, the accounts it lists are deleted ones.
"""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import pytest
from httpx import AsyncClient, Response

from app.models.user import User, UserRole

DELETED_AT = datetime(2026, 12, 1, tzinfo=UTC)


@dataclass(frozen=True)
class Listing:
    """One of the two routes, with what a test needs to fill it and to read it.

    Attributes:
        path: The path of the route.
        in_bin: Whether it lists the deleted accounts.
        client: The client bound to the app.
        persist_user: The factory of stored accounts.
        make_auth_headers: The factory of bearer headers.
    """

    path: str
    in_bin: bool
    client: AsyncClient
    persist_user: Callable[..., Awaitable[User]]
    make_auth_headers: Callable[[User], dict[str, str]]

    async def add(self, **overrides: Any) -> User:
        """Stores an account this route lists."""
        return await self._store(deleted=self.in_bin, **overrides)

    async def add_to_the_other(self, **overrides: Any) -> User:
        """Stores an account that only the other route lists."""
        return await self._store(deleted=not self.in_bin, **overrides)

    async def _store(self, *, deleted: bool, **overrides: Any) -> User:
        if deleted:
            overrides |= {"deleted_at": DELETED_AT, "is_active": False}
        return await self.persist_user(**overrides)

    async def get(self, viewer: User, **params: Any) -> Response:
        """Asks for the listing as the viewer, with the given query parameters."""
        return await self.client.get(
            self.path, params=params, headers=self.make_auth_headers(viewer)
        )


@pytest.fixture(
    params=[("/usuarios/", False), ("/usuarios/admin/eliminados", True)],
    ids=["directory", "recycle-bin"],
)
def listing(request, client, persist_user, make_auth_headers) -> Listing:
    """Each of the two routes in turn."""
    path, in_bin = request.param
    return Listing(path, in_bin, client, persist_user, make_auth_headers)


@pytest.fixture
async def admin(persist_user: Callable[..., Awaitable[User]]) -> User:
    """The admin who reads the listing; never in it, because an admin finds only tourists."""
    return await persist_user(role=UserRole.admin)


def assert_lists(response: Response, accounts: list[User]) -> None:
    """Checks a 200 whose body is exactly these accounts, in this order."""
    assert response.status_code == 200
    assert [row["cedula"] for row in response.json()] == [user.cedula for user in accounts]


@pytest.mark.parametrize(
    "search",
    [
        "jos",
        "JOse",
        "José",
        "nunez",
        "nuñez",
        "NÚÑEZ",
        "jose nunez",
        "  jose   nunez ",
        "ose.nu",
    ],
)
async def test_be97_search_finds_a_fragment_whatever_its_case_and_accents(listing, admin, search):
    """Happy path: the name, the full name or the email, and nobody else."""
    jose = await listing.add(
        first_name="José", last_name="Núñez Pérez", email="jose.nunez@correo.com"
    )
    await listing.add(first_name="Ana", last_name="Gómez", email="ana.gomez@correo.com")

    assert_lists(await listing.get(admin, search=search), [jose])


async def test_be97_search_that_matches_nobody_is_an_empty_list(listing, admin):
    """Unhappy path: letters that are not together in any account find none."""
    await listing.add(first_name="José", last_name="Núñez Pérez", email="jose.nunez@correo.com")

    assert_lists(await listing.get(admin, search="arep"), [])


@pytest.mark.parametrize("search", ["", "   "], ids=["empty", "only-spaces"])
async def test_be97_blank_search_filters_nothing(listing, admin, search):
    """Edge case: a blank search answers what no search answers."""
    older, newer = await listing.add(), await listing.add()

    assert_lists(await listing.get(admin, search=search), [newer, older])


async def test_be97_search_reads_wildcards_as_letters(listing, admin):
    """Edge case: LIKE takes _ for any letter and % for any text; the search does not."""
    underscore = await listing.add(email="ana_p@correo.com")
    await listing.add(email="anaxp@correo.com")

    assert_lists(await listing.get(admin, search="ana_p"), [underscore])
    assert_lists(await listing.get(admin, search="%"), [])


async def test_be97_search_and_role_combine(listing, persist_user):
    """Happy path: an account has to match both parameters."""
    viewer = await persist_user(role=UserRole.superadmin)
    match = await listing.add(first_name="José", role=UserRole.admin)
    await listing.add(first_name="José", role=UserRole.tourist)
    await listing.add(first_name="Ana", role=UserRole.admin)

    assert_lists(await listing.get(viewer, search="jose", role="admin"), [match])


@pytest.mark.parametrize("role", list(UserRole), ids=lambda role: role.value)
async def test_be97_superadmin_filters_by_any_role(listing, persist_user, role):
    """Happy path: each role brings its accounts only.

    The viewer is a superadmin outside the bin, so the directory lists that account too.
    """
    viewer = await persist_user(role=UserRole.superadmin)
    accounts = {each: await listing.add(role=each) for each in UserRole}
    expected = [accounts[role]]
    if role is UserRole.superadmin and not listing.in_bin:
        expected.append(viewer)

    assert_lists(await listing.get(viewer, role=role.value), expected)


async def test_be97_admin_filters_by_tourist(listing, admin):
    """Happy path: the one role an admin sees answers its accounts."""
    tourist = await listing.add()

    assert_lists(await listing.get(admin, role="tourist"), [tourist])


@pytest.mark.parametrize("role", ["admin", "superadmin"])
async def test_be97_admin_filtering_by_a_hidden_role_gets_an_empty_list(listing, admin, role):
    """Unhappy path: a role the admin does not see is a valid request with nothing to show."""
    for each in UserRole:
        await listing.add(role=each)

    assert_lists(await listing.get(admin, role=role), [])


@pytest.mark.parametrize(
    ("params", "raw_field"),
    [
        ({"role": "nope"}, "role"),
        ({"role": ""}, "role"),
        ({"limit": 0}, "limit"),
        ({"limit": 101}, "limit"),
        ({"offset": -1}, "offset"),
        ({"search": "jose".ljust(151)}, "search"),
    ],
    ids=["unknown-role", "empty-role", "limit-0", "limit-101", "offset-below-0", "search-151"],
)
async def test_be97_invalid_parameter_is_a_422_that_names_it(listing, admin, params, raw_field):
    """Unhappy path: the search counts as it was sent, before its spare spaces are dropped."""
    response = await listing.get(admin, **params)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]


async def test_be97_search_of_150_characters_is_admitted(listing, admin):
    """Edge case: the longest search still finds the account."""
    jose = await listing.add(first_name="José")
    await listing.add(first_name="Ana")

    assert_lists(await listing.get(admin, search="jose".ljust(150)), [jose])


async def test_be97_without_parameters_the_20_newest_accounts_come(listing, admin):
    """Edge case: with 21 tourists, the oldest one is left for the next page."""
    tourists = [await listing.add() for _ in range(21)]

    assert_lists(await listing.get(admin), tourists[:0:-1])


async def test_be97_pages_cover_the_listing_once(listing, admin):
    """Happy path: consecutive pages give every account, none twice; the last one is short."""
    first, second, third, fourth, fifth = [await listing.add() for _ in range(5)]

    assert_lists(await listing.get(admin, limit=2), [fifth, fourth])
    assert_lists(await listing.get(admin, limit=2, offset=2), [third, second])
    assert_lists(await listing.get(admin, limit=2, offset=4), [first])
    assert_lists(await listing.get(admin, limit=2, offset=6), [])


async def test_be97_page_of_an_admin_is_full_despite_newer_hidden_accounts(listing, admin):
    """Edge case: hidden accounts are left out before the page is cut, so they take no place."""
    _, second, third = [await listing.add() for _ in range(3)]
    for role in (UserRole.admin, UserRole.superadmin, UserRole.admin):
        await listing.add(role=role)

    assert_lists(await listing.get(admin, limit=2), [third, second])


@pytest.mark.parametrize("params", [{}, {"search": "jose"}], ids=["no-search", "search"])
async def test_be97_each_listing_keeps_to_its_own_accounts(listing, admin, params):
    """Unhappy path: the directory never brings a deleted account; the bin, only deleted ones."""
    listed = await listing.add(first_name="José")
    await listing.add_to_the_other(first_name="José")

    assert_lists(await listing.get(admin, **params), [listed])
