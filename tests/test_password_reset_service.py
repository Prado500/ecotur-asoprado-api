"""Service tests for replacing a forgotten password with a link (BE-110, ADR-0048).

The service runs over a session of its own, as in a request, and the test reads what was stored
with db_session. Two requests with the same link at once need PostgreSQL to be seen (SQLite has
one connection here); what the suite does show is a change made while the password is computed.
"""

import asyncio
import threading
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import patch

import jwt
import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy import event, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import InvalidPasswordResetTokenError
from app.core.password_thread import run_in_password_thread
from app.core.security import (
    EMAIL_VERIFICATION_SCOPE,
    PASSWORD_MARK_CLAIM,
    PASSWORD_RESET_SCOPE,
    create_password_reset_token,
    create_verification_token,
    get_password_hash,
    password_mark,
    verify_password,
)
from app.models.audit import AuditAction, AuditLog
from app.models.user import User, UserRole
from app.repositories.audit_repository import AuditRepository
from app.repositories.unit_of_work import UnitOfWork
from app.repositories.user_repository import UserRepository
from app.services.audit_service import AuditService
from app.services.user_access_policy import UserAccessPolicy
from app.services.user_service import UserService

LONG_AGO = datetime(2026, 11, 1, tzinfo=UTC)
OLD_PASSWORD = "OldPassword1"
NEW_PASSWORD = "NewPassword2"
FOREIGN_KEY = "foreign-signing-key-known-only-to-these-tests"

PersistUser = Callable[..., Awaitable[User]]
SignClaims = Callable[..., str]
MakeToken = Callable[..., str]

# Every state of an account outside the recycle bin: all of them may recover their password.
LIVE_ACCOUNTS: dict[str, dict[str, Any]] = {
    "tourist": {"email_verified_at": LONG_AGO},
    "admin": {"role": UserRole.admin},
    "superadmin": {"role": UserRole.superadmin},
    "deactivated": {"is_active": False, "email_verified_at": LONG_AGO},
    "never-verified": {"is_active": False, "verification_sent_at": LONG_AGO},
}
live_accounts = pytest.mark.parametrize(
    "overrides", LIVE_ACCOUNTS.values(), ids=LIVE_ACCOUNTS.keys()
)


@pytest_asyncio.fixture
async def service_session(db_session: AsyncSession) -> AsyncIterator[AsyncSession]:
    """The session of the service, apart from the test's, as a request has its own (ADR-0011)."""
    async with AsyncSession(db_session.bind, expire_on_commit=False, autoflush=False) as session:
        yield session


@pytest.fixture
def service(service_session: AsyncSession) -> UserService:
    """Builds the service over its own session, as get_user_service does with a request's."""
    return UserService(
        UserRepository(service_session),
        AuditService(AuditRepository(service_session)),
        UserAccessPolicy(),
        UnitOfWork(service_session),
    )


@pytest.fixture
def compute() -> Iterator[Any]:
    """Doubles the password computation, to tell whether it ran and to save its time."""
    with patch(
        "app.services.user_service.get_password_hash", autospec=True, return_value="computed-hash"
    ) as mock:
        yield mock


def _reset_token(user: User) -> str:
    """Signs the link of an account as it is stored now."""
    return create_password_reset_token(user.email, user.password_hash)


def _reset_claims(user: User) -> dict[str, Any]:
    """The claims of a link that would work, for the tests that break one of them."""
    return {
        "sub": user.email,
        "scope": PASSWORD_RESET_SCOPE,
        PASSWORD_MARK_CLAIM: password_mark(user.password_hash, get_settings().jwt_secret_key),
    }


def _decode(token: str) -> dict[str, Any]:
    """Decodes a token with the app's key."""
    settings = get_settings()
    claims: dict[str, Any] = jwt.decode(
        token, settings.jwt_secret_key, algorithms=[settings.algorithm]
    )
    return claims


def _untouched(user: User) -> tuple[Any, ...]:
    """What no step of a recovery changes in an account (ADR-0048, point 3)."""
    return (
        user.email,
        user.role,
        user.is_active,
        user.email_verified_at,
        user.verification_sent_at,
        user.deleted_at,
    )


async def _audit_rows(db_session: AsyncSession) -> list[AuditLog]:
    """Reads the whole audit trail."""
    return list((await db_session.execute(select(AuditLog))).scalars().all())


# ==========================================
# ASKING FOR THE LINK
# ==========================================


@live_accounts
async def test_every_live_account_gets_a_link(
    db_session: AsyncSession,
    service_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    overrides: dict[str, Any],
) -> None:
    """Happy path: any role, active or not; only the send time is written, with no audit row."""
    user = await persist_user(**overrides)
    before = _untouched(user)
    asked_at = datetime.now(UTC)

    link = await service.request_password_reset(user.email)

    assert link is not None
    assert link.user.id == user.id
    assert not service_session.in_transaction()
    claims = _decode(link.reset_token)
    lifespan = datetime.fromtimestamp(claims.pop("exp"), UTC) - asked_at
    assert claims == _reset_claims(user)
    assert timedelta(minutes=14, seconds=58) < lifespan < timedelta(minutes=15, seconds=30)
    await db_session.refresh(user)
    assert user.password_reset_sent_at is not None
    assert _untouched(user) == before
    assert user.password_hash == "test-hash"
    assert await _audit_rows(db_session) == []


async def test_the_link_carries_neither_the_hash_nor_its_digest(persist_user: PersistUser) -> None:
    """Edge case: whoever holds the link can read it, so the stored password never travels."""
    user = await persist_user(password_hash=get_password_hash(OLD_PASSWORD))

    claims = str(_decode(_reset_token(user)))

    # A bcrypt hash ends in its 31-character digest; before it go the cost and the salt.
    assert user.password_hash not in claims
    assert user.password_hash[-31:] not in claims


async def test_a_deleted_account_gets_no_link(
    db_session: AsyncSession, service: UserService, persist_user: PersistUser
) -> None:
    """Unhappy path: an account in the recycle bin counts as one that does not exist."""
    user = await persist_user(deleted_at=LONG_AGO)

    assert await service.request_password_reset(user.email) is None

    await db_session.refresh(user)
    assert user.password_reset_sent_at is None


async def test_an_unknown_email_gets_no_link(
    db_session: AsyncSession, service: UserService, persist_user: PersistUser
) -> None:
    """Unhappy path: an address with no account; the account of somebody else stays as it was."""
    other = await persist_user()

    assert await service.request_password_reset("ghost@test.com") is None

    await db_session.refresh(other)
    assert other.password_reset_sent_at is None


@pytest.mark.parametrize(("seconds_ago", "due"), [(59, False), (61, True)])
async def test_two_links_wait_a_minute(
    db_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    seconds_ago: int,
    due: bool,
) -> None:
    """Edge case: 59 seconds after the last link nothing leaves; after 61, another one does."""
    user = await persist_user(
        password_reset_sent_at=datetime.now(UTC) - timedelta(seconds=seconds_ago)
    )
    previous = user.password_reset_sent_at
    assert previous is not None

    link = await service.request_password_reset(user.email)

    assert (link is not None) is due
    await db_session.refresh(user)
    assert user.password_reset_sent_at is not None
    assert (user.password_reset_sent_at > previous) is due


async def test_a_verification_link_does_not_hold_back_the_password_one(
    service: UserService, persist_user: PersistUser
) -> None:
    """Edge case: each link has its own wait."""
    user = await persist_user(is_active=False, verification_sent_at=datetime.now(UTC))

    assert await service.request_password_reset(user.email) is not None


async def test_the_wait_and_the_lifespan_come_from_the_settings(
    service: UserService, persist_user: PersistUser, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Edge case: neither the minute nor the fifteen minutes are written in the code."""
    monkeypatch.setattr(get_settings(), "password_reset_interval_seconds", 300)
    monkeypatch.setattr(get_settings(), "password_reset_token_expire_minutes", 120)
    now = datetime.now(UTC)
    waiting = await persist_user(password_reset_sent_at=now - timedelta(seconds=290))
    due = await persist_user(password_reset_sent_at=now - timedelta(seconds=310))

    assert await service.request_password_reset(waiting.email) is None
    link = await service.request_password_reset(due.email)

    assert link is not None
    expires_at = datetime.fromtimestamp(_decode(link.reset_token)["exp"], UTC)
    assert timedelta(minutes=119) < expires_at - now < timedelta(minutes=121)


async def test_no_link_leaves_if_its_time_cannot_be_saved(
    service: UserService, persist_user: PersistUser
) -> None:
    """Unhappy path: the database error surfaces, and there is no link without its send time."""
    user = await persist_user()

    with (
        patch.object(
            UserRepository,
            "save_user",
            autospec=True,
            side_effect=OperationalError("UPDATE users", {}, Exception("db down")),
        ),
        pytest.raises(OperationalError),
    ):
        await service.request_password_reset(user.email)


# ==========================================
# USING THE LINK
# ==========================================


@live_accounts
async def test_the_link_replaces_the_password_and_nothing_else(
    db_session: AsyncSession,
    service_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    overrides: dict[str, Any],
) -> None:
    """Happy path: the new password works, the old one does not, and one audit row says so."""
    old_hash = get_password_hash(OLD_PASSWORD)
    user = await persist_user(password_hash=old_hash, password_reset_sent_at=LONG_AGO, **overrides)
    before = (*_untouched(user), user.password_reset_sent_at)
    token = _reset_token(user)

    changed = await service.reset_password(token, NEW_PASSWORD)

    assert changed.id == user.id
    assert not service_session.in_transaction()
    await db_session.refresh(user)
    assert verify_password(NEW_PASSWORD, user.password_hash)
    assert not verify_password(OLD_PASSWORD, user.password_hash)
    assert (*_untouched(user), user.password_reset_sent_at) == before
    [row] = await _audit_rows(db_session)
    assert (row.entity_name, row.entity_id, row.action, row.performed_by) == (
        "User",
        user.cedula,
        AuditAction.UPDATE,
        user.cedula,
    )
    assert row.changes == {"password_changed": {"old": False, "new": True}}
    stored = str({column.name: getattr(row, column.name) for column in AuditLog.__table__.columns})
    for secret in (OLD_PASSWORD, NEW_PASSWORD, old_hash, user.password_hash, token):
        assert secret not in stored


async def test_only_the_account_of_the_link_changes(
    db_session: AsyncSession, service: UserService, persist_user: PersistUser, compute: Any
) -> None:
    """Edge case: the UPDATE reaches one row, also when another account has the same hash."""
    user, other = await persist_user(), await persist_user()

    await service.reset_password(_reset_token(user), NEW_PASSWORD)

    compute.assert_called_once_with(NEW_PASSWORD)
    await db_session.refresh(user)
    await db_session.refresh(other)
    assert (user.password_hash, other.password_hash) == ("computed-hash", "test-hash")


@pytest.mark.parametrize("new_password", [NEW_PASSWORD, OLD_PASSWORD], ids=["another", "the-same"])
async def test_one_use_ends_that_link_and_every_other_pending_one(
    db_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    sign_claims: SignClaims,
    new_password: str,
) -> None:
    """Edge case: single use without storing the token, also if the password stays the same."""
    user = await persist_user(password_hash=get_password_hash(OLD_PASSWORD))
    used = _reset_token(user)
    pending = sign_claims(_reset_claims(user), expires_delta=timedelta(minutes=10))
    assert pending != used
    await service.reset_password(used, new_password)
    await db_session.refresh(user)
    stored = user.password_hash

    with patch("app.services.user_service.get_password_hash", autospec=True) as compute:
        for token in (used, pending):
            with pytest.raises(InvalidPasswordResetTokenError):
                await service.reset_password(token, "ThirdPassword3")

    compute.assert_not_called()
    await db_session.refresh(user)
    assert user.password_hash == stored
    assert len(await _audit_rows(db_session)) == 1


def _without(claim: str) -> Callable[[User], dict[str, Any]]:
    """Builds the claims of a working link with one of them missing."""
    return lambda user: {key: value for key, value in _reset_claims(user).items() if key != claim}


# Each one differs from a working link in a single thing.
BROKEN_CLAIMS: dict[str, Callable[[User], dict[str, Any]]] = {
    "no-mark": _without(PASSWORD_MARK_CLAIM),
    "no-subject": _without("sub"),
    "no-scope": _without("scope"),
    "verification-scope": lambda user: {**_reset_claims(user), "scope": EMAIL_VERIFICATION_SCOPE},
    "mark-of-another-hash": lambda user: {
        **_reset_claims(user),
        PASSWORD_MARK_CLAIM: password_mark("another-hash", get_settings().jwt_secret_key),
    },
    "email-with-no-account": lambda user: {**_reset_claims(user), "sub": "ghost@test.com"},
}


async def _assert_refused(
    service: UserService, db_session: AsyncSession, user: User, token: str, compute: Any
) -> None:
    """Checks that a link changes nothing, costs no computation and is refused as any other."""
    with pytest.raises(InvalidPasswordResetTokenError) as corrupt:
        await service.reset_password("not-a-jwt", NEW_PASSWORD)
    with pytest.raises(InvalidPasswordResetTokenError) as refused:
        await service.reset_password(token, NEW_PASSWORD)

    assert refused.value.detail == corrupt.value.detail
    compute.assert_not_called()
    await db_session.refresh(user)
    assert user.password_hash == "test-hash"
    assert await _audit_rows(db_session) == []


@pytest.mark.parametrize("claims_of", BROKEN_CLAIMS.values(), ids=BROKEN_CLAIMS.keys())
async def test_a_link_with_a_wrong_claim_is_refused(
    db_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    sign_claims: SignClaims,
    compute: Any,
    claims_of: Callable[[User], dict[str, Any]],
) -> None:
    """Unhappy path: signed with the app's key, but not a link for this password."""
    user = await persist_user()
    token = sign_claims(claims_of(user), expires_delta=timedelta(minutes=15))

    await _assert_refused(service, db_session, user, token, compute)


async def test_an_expired_link_is_refused(
    db_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    sign_claims: SignClaims,
    compute: Any,
) -> None:
    """Unhappy path: a link that would work, one minute after its end."""
    user = await persist_user()
    token = sign_claims(_reset_claims(user), expires_delta=timedelta(minutes=-1))

    await _assert_refused(service, db_session, user, token, compute)


async def test_a_link_signed_with_another_key_is_refused(
    db_session: AsyncSession, service: UserService, persist_user: PersistUser, compute: Any
) -> None:
    """Unhappy path: the right claims do not serve without the signature of the application."""
    user = await persist_user()
    claims = {**_reset_claims(user), "exp": datetime.now(UTC) + timedelta(minutes=15)}
    token = jwt.encode(claims, FOREIGN_KEY, algorithm=get_settings().algorithm)

    await _assert_refused(service, db_session, user, token, compute)


async def test_a_session_and_a_verification_link_change_no_password(
    db_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    make_token: MakeToken,
    compute: Any,
) -> None:
    """Edge case: a session carries the right mark, and its scope alone refuses it."""
    user = await persist_user()

    await _assert_refused(service, db_session, user, make_token(user), compute)
    await _assert_refused(service, db_session, user, create_verification_token(user.email), compute)


async def test_the_link_of_a_deleted_account_is_refused(
    db_session: AsyncSession, service: UserService, persist_user: PersistUser, compute: Any
) -> None:
    """Unhappy path: the account went to the recycle bin after asking for the link."""
    user = await persist_user()
    token = _reset_token(user)
    user.deleted_at = LONG_AGO
    await db_session.commit()

    await _assert_refused(service, db_session, user, token, compute)


async def test_a_link_does_not_open_the_account_that_took_its_old_email(
    db_session: AsyncSession, service: UserService, persist_user: PersistUser, compute: Any
) -> None:
    """Edge case: the link names an email, and that email may belong to someone else by now."""
    first = await persist_user(email="shared@test.com")
    token = _reset_token(first)
    first.email = "moved@test.com"
    await db_session.commit()
    second = await persist_user(email="shared@test.com", password_hash="second-hash")

    await _assert_refused(service, db_session, first, token, compute)

    await db_session.refresh(second)
    assert second.password_hash == "second-hash"


# ==========================================
# WHILE THE PASSWORD IS COMPUTED
# ==========================================


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("password_hash", "set-by-the-other-request"),
        ("email", "moved@test.com"),
        ("deleted_at", LONG_AGO.replace(tzinfo=None)),
    ],
    ids=["password", "email", "deletion"],
)
async def test_a_change_made_while_computing_refuses_the_link(
    db_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    compute: Any,
    field: str,
    value: Any,
) -> None:
    """Edge case: the UPDATE asks again for the account the link was read for.

    The computation changes the account from the test's session, which needs the loop free and
    no transaction open in the service's.
    """
    user = await persist_user()
    loop = asyncio.get_running_loop()

    async def change_the_account() -> None:
        setattr(user, field, value)
        await db_session.commit()

    def compute_meanwhile(_password: str) -> str:
        asyncio.run_coroutine_threadsafe(change_the_account(), loop).result(timeout=3)
        return "computed-hash"

    compute.side_effect = compute_meanwhile

    with pytest.raises(InvalidPasswordResetTokenError):
        await service.reset_password(_reset_token(user), NEW_PASSWORD)

    compute.assert_called_once_with(NEW_PASSWORD)
    await db_session.refresh(user)
    assert getattr(user, field) == value
    assert user.password_hash != "computed-hash"
    assert await _audit_rows(db_session) == []


async def test_the_password_is_computed_in_its_thread_with_no_transaction_open(
    service_session: AsyncSession, service: UserService, persist_user: PersistUser, compute: Any
) -> None:
    """The connection is given back first, and the thread is the one of every password."""
    user = await persist_user()
    seen: list[tuple[int, bool]] = []

    def record(_password: str) -> str:
        seen.append((threading.get_ident(), service_session.in_transaction()))
        return "computed-hash"

    compute.side_effect = record

    await service.reset_password(_reset_token(user), NEW_PASSWORD)

    assert seen == [(await run_in_password_thread(threading.get_ident), False)]


async def test_if_saving_fails_neither_the_password_nor_its_row_stay(
    db_session: AsyncSession,
    service_session: AsyncSession,
    service: UserService,
    persist_user: PersistUser,
    compute: Any,
) -> None:
    """Unhappy path: the audit row cannot be stored, so the password already written goes back."""
    user = await persist_user()
    token = _reset_token(user)

    def refuse(*_args: Any) -> None:
        raise OperationalError("INSERT INTO audit_logs", {}, Exception("db down"))

    event.listen(AuditLog, "before_insert", refuse)
    try:
        with pytest.raises(OperationalError):
            await service.reset_password(token, NEW_PASSWORD)
    finally:
        event.remove(AuditLog, "before_insert", refuse)
    # What get_db does at the end of a request that failed.
    await service_session.close()

    compute.assert_called_once_with(NEW_PASSWORD)
    await db_session.refresh(user)
    assert user.password_hash == "test-hash"
    assert await _audit_rows(db_session) == []
    # The link was not spent: the same one works once the database does.
    await service.reset_password(token, NEW_PASSWORD)
    await db_session.refresh(user)
    assert user.password_hash == "computed-hash"


# ==========================================
# THE LINK SERVES FOR NOTHING ELSE
# ==========================================


async def test_the_link_opens_no_session_and_verifies_no_email(
    client: AsyncClient, db_session: AsyncSession, persist_user: PersistUser
) -> None:
    """Edge case: the other two readers of a token refuse this one by its scope."""
    active = await persist_user()
    pending = await persist_user(is_active=False)

    profile = await client.get(
        "/usuarios/mi-perfil", headers={"Authorization": f"Bearer {_reset_token(active)}"}
    )
    verification = await client.get(
        "/usuarios/verificar-email", params={"token": _reset_token(pending)}
    )

    assert (profile.status_code, verification.status_code) == (401, 400)
    assert set(profile.json()) == set(verification.json()) == {"detail"}
    await db_session.refresh(pending)
    assert pending.is_active is False
    assert pending.email_verified_at is None
