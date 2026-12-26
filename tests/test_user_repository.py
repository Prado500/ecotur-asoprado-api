"""Tests for the UserRepository queries that decide who counts: which superadmins can sign in,
which account may receive a new verification link (ADR-0023) and which accounts a listing
brings (BE-97, ADR-0039)."""

from datetime import UTC, datetime, timedelta

import pytest

from app.models.user import UserRole
from app.repositories.user_repository import UserRepository


async def test_count_active_superadmins_counts_each_active_one(db_session, persist_user):
    """Happy path: every active, non-deleted superadmin is counted, and only those."""
    await persist_user(role=UserRole.superadmin)
    await persist_user(role=UserRole.superadmin)
    await persist_user(role=UserRole.admin)
    await persist_user(role=UserRole.tourist)

    assert await UserRepository(db_session).count_active_superadmins() == 2


async def test_count_active_superadmins_on_empty_database_is_zero(db_session):
    """Edge case: with no users at all, the count is zero, not None."""
    assert await UserRepository(db_session).count_active_superadmins() == 0


@pytest.mark.parametrize(
    "overrides",
    [
        {"is_active": False},
        {"is_active": False, "deleted_at": datetime(2026, 1, 1, tzinfo=UTC)},
        {"is_active": True, "deleted_at": datetime(2026, 1, 1, tzinfo=UTC)},
    ],
    ids=["inactive", "soft-deleted", "deleted-but-active-flag"],
)
async def test_count_active_superadmins_skips_those_who_cannot_sign_in(
    db_session, persist_user, overrides
):
    """Unhappy path: an inactive or soft-deleted superadmin does not count."""
    await persist_user(role=UserRole.superadmin, **overrides)

    assert await UserRepository(db_session).count_active_superadmins() == 0


# The cutoff a resend passes: now minus the interval, fixed here so the boundary is exact.
SENT_BEFORE = datetime(2026, 11, 19, 12, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    "overrides",
    [
        {"is_active": False},
        {"is_active": True},
        {"is_active": False, "verification_sent_at": SENT_BEFORE - timedelta(minutes=5)},
        {"is_active": False, "verification_sent_at": SENT_BEFORE},
    ],
    ids=[
        "inactive-never-sent",
        "active-unverified",
        "sent-before-the-cutoff",
        "sent-at-the-cutoff",
    ],
)
async def test_tourist_due_a_verification_link_is_found(db_session, persist_user, overrides):
    """Happy path: a non-deleted, unverified tourist, active or not, past the interval."""
    tourist = await persist_user(role=UserRole.tourist, **overrides)

    found = await UserRepository(db_session).get_tourist_due_a_verification_link(
        tourist.email, sent_before=SENT_BEFORE
    )

    assert found is tourist


@pytest.mark.parametrize(
    "overrides",
    [
        {"role": UserRole.admin, "is_active": False},
        {"role": UserRole.superadmin, "is_active": False},
        {"is_active": False, "deleted_at": SENT_BEFORE},
        {"is_active": False, "email_verified_at": SENT_BEFORE},
        {"is_active": False, "verification_sent_at": SENT_BEFORE + timedelta(microseconds=1)},
    ],
    ids=["admin", "superadmin", "soft-deleted", "verified", "sent-after-the-cutoff"],
)
async def test_account_not_due_a_verification_link_is_not_found(
    db_session, persist_user, overrides
):
    """Unhappy path: administrative, deleted or verified accounts, or a link still too recent."""
    account = await persist_user(**overrides)

    found = await UserRepository(db_session).get_tourist_due_a_verification_link(
        account.email, sent_before=SENT_BEFORE
    )

    assert found is None


async def test_due_verification_link_lookup_matches_only_its_email(db_session, persist_user):
    """Edge case: a tourist due a link is not returned for another address."""
    await persist_user(role=UserRole.tourist, is_active=False)

    found = await UserRepository(db_session).get_tourist_due_a_verification_link(
        "otra@test.com", sent_before=SENT_BEFORE
    )

    assert found is None


# === THE ACCOUNT LISTINGS (BE-97) ===

DELETED_AT = datetime(2026, 12, 1, tzinfo=UTC)
EVERY_ROLE = frozenset(UserRole)


@pytest.mark.parametrize("deleted", [False, True], ids=["listing", "recycle-bin"])
async def test_be97_list_users_brings_only_the_deleted_state_asked_for(
    db_session, persist_user, deleted
):
    """Happy path: the accounts in the recycle bin or the others, never both; the newest first.

    An inactive account that is not deleted belongs to the listing.
    """
    older = await persist_user()
    older_deleted = await persist_user(is_active=False, deleted_at=DELETED_AT)
    newer = await persist_user(is_active=False)
    newer_deleted = await persist_user(is_active=False, deleted_at=DELETED_AT)

    found = await UserRepository(db_session).list_users(roles=EVERY_ROLE, deleted=deleted)

    assert found == ([newer_deleted, older_deleted] if deleted else [newer, older])


@pytest.mark.parametrize(
    "roles",
    [
        {UserRole.tourist},
        {UserRole.admin, UserRole.superadmin},
        EVERY_ROLE,
    ],
    ids=["one-role", "two-roles", "every-role"],
)
async def test_be97_list_users_brings_only_the_roles_asked_for(db_session, persist_user, roles):
    """Happy path: one account of each role, and only those of the given roles come back."""
    for role in UserRole:
        await persist_user(role=role)

    found = await UserRepository(db_session).list_users(roles=roles, deleted=False)

    assert len(found) == len(roles)
    assert {user.role for user in found} == roles


async def test_be97_list_users_without_roles_is_empty(db_session, persist_user):
    """Edge case: no role to ask for means no account, not every account."""
    for role in UserRole:
        await persist_user(role=role)

    assert await UserRepository(db_session).list_users(roles=frozenset(), deleted=False) == []


async def test_be97_list_users_reads_an_underscore_as_a_letter(db_session, persist_user):
    """Edge case: LIKE takes _ for any letter; here ana_p finds itself and not anaxp."""
    underscore = await persist_user(email="ana_p@test.com")
    await persist_user(email="anaxp@test.com")

    found = await UserRepository(db_session).list_users(
        roles=EVERY_ROLE, deleted=False, search="ana_p"
    )

    assert found == [underscore]


async def test_be97_list_users_reads_a_percent_sign_as_a_letter(db_session, persist_user):
    """Unhappy path: LIKE takes % for any text; here no account has one, so none is found."""
    await persist_user()

    found = await UserRepository(db_session).list_users(roles=EVERY_ROLE, deleted=False, search="%")

    assert found == []


@pytest.mark.parametrize("search", [None, "", "   "], ids=["none", "empty", "only-spaces"])
async def test_be97_list_users_ignores_a_blank_search(db_session, persist_user, search):
    """Edge case: a search with nothing left after the rule filters nothing."""
    older, newer = await persist_user(), await persist_user()

    found = await UserRepository(db_session).list_users(
        roles=EVERY_ROLE, deleted=False, search=search
    )

    assert found == [newer, older]


async def test_be97_list_users_combines_the_search_and_the_roles(db_session, persist_user):
    """Happy path: an account has to match both; the search goes through the model's rule."""
    match = await persist_user(first_name="José", last_name="Núñez")
    await persist_user(first_name="José", last_name="Núñez", role=UserRole.admin)
    await persist_user(first_name="Ana", last_name="Pérez")

    found = await UserRepository(db_session).list_users(
        roles={UserRole.tourist}, deleted=False, search="  JOSE   nuñez "
    )

    assert found == [match]


async def test_be97_list_users_pages_cover_the_list_once(db_session, persist_user):
    """Happy path: consecutive pages give every account, the newest first, none twice.

    The last page is short, and the one after it is empty.
    """
    accounts = [await persist_user() for _ in range(5)]
    repository = UserRepository(db_session)

    pages = [
        await repository.list_users(roles=EVERY_ROLE, deleted=False, limit=2, offset=offset)
        for offset in (0, 2, 4, 6)
    ]

    assert pages == [
        [accounts[4], accounts[3]],
        [accounts[2], accounts[1]],
        [accounts[0]],
        [],
    ]
