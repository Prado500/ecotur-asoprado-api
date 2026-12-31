"""HTTP tests for the email an administrator gives a tourist (BE-108, BE-110, ADR-0048).

PATCH /usuarios/{cedula} leaves the account inactive until the new email is verified, and the
link goes to that address. Who may change an email is in tests/test_user_access_policy.py; here,
what happens to the account afterwards. The double is the function the router schedules, so a
link left when, and only when, it was called.
"""

from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from datetime import UTC, datetime, timedelta
from typing import Any, NamedTuple
from unittest.mock import ANY, patch

import jwt
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import EMAIL_VERIFICATION_SCOPE, create_verification_token
from app.db.database import get_db
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.user import User, UserRole
from app.repositories.audit_repository import AuditRepository

RESEND_URL = "/usuarios/reenviar-verificacion"
VERIFY_URL = "/usuarios/verificar-email"
FRONTEND_URL = "http://localhost:3000"  # root conftest.py
LONG_AGO = datetime(2026, 11, 1, tzinfo=UTC)
NEW_EMAIL = "new.address@example.com"
RESPONSE_KEYS = {
    "cedula",
    "email",
    "first_name",
    "last_name",
    "phone",
    "id",
    "role",
    "is_active",
    "created_at",
}

PersistUser = Callable[..., Awaitable[User]]
MakeAuthHeaders = Callable[[User], dict[str, str]]


class Case(NamedTuple):
    """One tourist before the change, what the request adds to the email, and what follows."""

    active: bool
    verified: bool
    sent: dict[str, bool]
    keeps_mark: bool
    link: bool


# The table of phase I of the plan. The account always ends inactive.
CASES: dict[str, Case] = {
    "active-verified": Case(True, True, {}, keeps_mark=False, link=True),
    "active-verified-sent-true": Case(True, True, {"is_active": True}, False, True),
    "active-unverified": Case(True, False, {}, True, True),
    "active-unverified-sent-true": Case(True, False, {"is_active": True}, True, True),
    "active-verified-sent-false": Case(True, True, {"is_active": False}, True, False),
    "active-unverified-sent-false": Case(True, False, {"is_active": False}, True, False),
    "inactive-unverified": Case(False, False, {}, True, True),
    "inactive-unverified-sent-true": Case(False, False, {"is_active": True}, True, True),
    "inactive-unverified-sent-false": Case(False, False, {"is_active": False}, True, True),
    "inactive-verified": Case(False, True, {}, True, False),
    "inactive-verified-sent-false": Case(False, True, {"is_active": False}, True, False),
    "inactive-verified-sent-true": Case(False, True, {"is_active": True}, False, True),
}


@pytest.fixture(autouse=True)
def change_email() -> Iterator[Any]:
    """Doubles the email with the link to the new address, where the router schedules it."""
    with patch("app.api.routers.user.send_email_change_email", autospec=True) as mock:
        yield mock


@pytest.fixture
def request_sessions(client: AsyncClient) -> list[AsyncSession]:
    """Collects the session each request gets, so a test can look at it while the app runs."""
    sessions: list[AsyncSession] = []
    open_session = app.dependency_overrides[get_db]

    async def spy_get_db() -> AsyncIterator[AsyncSession]:
        async for session in open_session():
            sessions.append(session)
            yield session

    app.dependency_overrides[get_db] = spy_get_db
    return sessions


async def _audit_rows(db_session: AsyncSession) -> list[tuple[AuditAction, str, str, Any]]:
    """Returns what every audit row says, oldest first."""
    rows = (await db_session.execute(select(AuditLog).order_by(AuditLog.id))).scalars().all()
    return [(row.action, row.entity_id, row.performed_by, row.changes) for row in rows]


def _state(user: User) -> tuple[Any, ...]:
    """Returns the columns this change can touch, to compare them before and after."""
    return (
        user.email,
        user.first_name,
        user.role,
        user.is_active,
        user.email_verified_at,
        user.verification_sent_at,
    )


# ==========================================
# THE TABLE
# ==========================================


@pytest.mark.parametrize("actor_role", [UserRole.admin, UserRole.superadmin])
@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
async def test_the_account_waits_inactive_and_the_link_leaves_only_when_due(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
    mock_send_email: Any,
    actor_role: UserRole,
    case: Case,
) -> None:
    """Every row of the table: the account, its audit row and the email."""
    actor = await persist_user(role=actor_role)
    tourist = await persist_user(
        is_active=case.active,
        email_verified_at=LONG_AGO if case.verified else None,
        verification_sent_at=LONG_AGO,
    )
    old_email, mark, sent_at = (
        tourist.email,
        tourist.email_verified_at,
        tourist.verification_sent_at,
    )

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"email": NEW_EMAIL, **case.sent},
        headers=make_auth_headers(actor),
    )

    assert response.status_code == 200
    body = response.json()
    assert set(body) == RESPONSE_KEYS
    assert (body["cedula"], body["email"], body["is_active"]) == (tourist.cedula, NEW_EMAIL, False)
    await db_session.refresh(tourist)
    assert (tourist.email, tourist.is_active) == (NEW_EMAIL, False)
    assert tourist.email_verified_at == (mark if case.keeps_mark else None)

    changes: dict[str, Any] = {"email": {"old": old_email, "new": NEW_EMAIL}}
    if case.active:
        changes["is_active"] = {"old": True, "new": False}
    assert await _audit_rows(db_session) == [
        (AuditAction.UPDATE, tourist.cedula, actor.cedula, changes)
    ]

    mock_send_email.assert_not_called()
    if case.link:
        change_email.assert_called_once_with(
            email_to=NEW_EMAIL, first_name=tourist.first_name, token=ANY, base_url=FRONTEND_URL
        )
        token = change_email.call_args.kwargs["token"]
        assert token not in response.text
        settings = get_settings()
        claims = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.algorithm])
        assert (claims["sub"], claims["scope"]) == (NEW_EMAIL, EMAIL_VERIFICATION_SCOPE)
        assert tourist.verification_sent_at is not None
        assert sent_at is not None
        assert tourist.verification_sent_at > sent_at
    else:
        change_email.assert_not_called()
        assert tourist.verification_sent_at == sent_at


# ==========================================
# WHEN THE RULE DOES NOT APPLY
# ==========================================


@pytest.mark.parametrize("sent", [{}, {"is_active": True}, {"is_active": False}], ids=str)
async def test_an_account_in_the_recycle_bin_only_changes_what_was_sent(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
    sent: dict[str, bool],
) -> None:
    """Edge case: a deleted account keeps its mark and gets no link."""
    admin = await persist_user(role=UserRole.admin)
    deleted = await persist_user(
        is_active=False, deleted_at=LONG_AGO, email_verified_at=LONG_AGO, verification_sent_at=None
    )
    mark = deleted.email_verified_at

    response = await client.patch(
        f"/usuarios/{deleted.cedula}",
        json={"email": NEW_EMAIL, **sent},
        headers=make_auth_headers(admin),
    )

    assert response.status_code == 200
    await db_session.refresh(deleted)
    assert (deleted.email, deleted.is_active) == (NEW_EMAIL, sent.get("is_active", False))
    assert (deleted.email_verified_at, deleted.verification_sent_at) == (mark, None)
    change_email.assert_not_called()


@pytest.mark.parametrize("in_capitals", [False, True], ids=["as-stored", "in-capitals"])
async def test_the_same_email_leaves_the_account_as_it_was(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
    in_capitals: bool,
) -> None:
    """Edge case: the admin's form always sends the email, also to correct a name only."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(email_verified_at=LONG_AGO, verification_sent_at=LONG_AGO)
    before = _state(tourist)
    email = tourist.email.upper() if in_capitals else tourist.email

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"first_name": "Jane", "last_name": "Doe", "phone": None, "email": email},
        headers=make_auth_headers(admin),
    )

    assert response.status_code == 200
    await db_session.refresh(tourist)
    assert _state(tourist) == (before[0], "Jane", *before[2:])
    assert await _audit_rows(db_session) == [
        (
            AuditAction.UPDATE,
            tourist.cedula,
            admin.cedula,
            {"first_name": {"old": "John", "new": "Jane"}},
        )
    ]
    change_email.assert_not_called()


@pytest.mark.parametrize("own", [False, True], ids=["of-an-admin", "own-of-a-superadmin"])
async def test_an_administrative_account_stays_active_with_another_email(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
    own: bool,
) -> None:
    """Edge case: only a tourist waits for the new email; nobody else is deactivated."""
    superadmin = await persist_user(role=UserRole.superadmin)
    target = superadmin if own else await persist_user(role=UserRole.admin)
    before = _state(target)

    response = await client.patch(
        f"/usuarios/{target.cedula}",
        json={"email": NEW_EMAIL},
        headers=make_auth_headers(superadmin),
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is True
    await db_session.refresh(target)
    assert _state(target) == (NEW_EMAIL, *before[1:])
    assert await _audit_rows(db_session) == [
        (
            AuditAction.UPDATE,
            target.cedula,
            superadmin.cedula,
            {"email": {"old": before[0], "new": NEW_EMAIL}},
        )
    ]
    change_email.assert_not_called()


# ==========================================
# WITH A CHANGE OF ROLE: THE ROLE IT ENDS WITH DECIDES
# ==========================================


async def test_an_admin_turned_into_a_tourist_waits_for_the_new_email(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
) -> None:
    """Edge case: the account ends as a tourist, so it waits inactive and gets the link."""
    superadmin = await persist_user(role=UserRole.superadmin)
    admin = await persist_user(role=UserRole.admin)
    old_email = admin.email

    response = await client.patch(
        f"/usuarios/{admin.cedula}",
        json={"email": NEW_EMAIL, "role": "tourist"},
        headers=make_auth_headers(superadmin),
    )

    assert response.status_code == 200
    body = response.json()
    assert (body["role"], body["is_active"]) == ("tourist", False)
    await db_session.refresh(admin)
    assert (admin.role, admin.is_active) == (UserRole.tourist, False)
    assert admin.verification_sent_at is not None
    assert await _audit_rows(db_session) == [
        (
            AuditAction.UPDATE,
            admin.cedula,
            superadmin.cedula,
            {
                "email": {"old": old_email, "new": NEW_EMAIL},
                "role": {"old": "admin", "new": "tourist"},
                "is_active": {"old": True, "new": False},
            },
        )
    ]
    change_email.assert_called_once_with(
        email_to=NEW_EMAIL, first_name=admin.first_name, token=ANY, base_url=FRONTEND_URL
    )


async def test_a_tourist_turned_into_an_admin_stays_active(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
) -> None:
    """Edge case: the account ends as an admin, so nothing but what was sent changes."""
    superadmin = await persist_user(role=UserRole.superadmin)
    tourist = await persist_user(email_verified_at=LONG_AGO, verification_sent_at=LONG_AGO)
    before = _state(tourist)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"email": NEW_EMAIL, "role": "admin"},
        headers=make_auth_headers(superadmin),
    )

    assert response.status_code == 200
    await db_session.refresh(tourist)
    assert _state(tourist) == (NEW_EMAIL, before[1], UserRole.admin, *before[3:])
    assert await _audit_rows(db_session) == [
        (
            AuditAction.UPDATE,
            tourist.cedula,
            superadmin.cedula,
            {
                "email": {"old": before[0], "new": NEW_EMAIL},
                "role": {"old": "tourist", "new": "admin"},
            },
        )
    ]
    change_email.assert_not_called()


# ==========================================
# NOTHING IS SAVED, NOTHING IS SENT
# ==========================================


async def test_an_email_already_taken_is_409_and_changes_nothing(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
) -> None:
    """Unhappy path: the account stays active and verified on the email it had."""
    admin = await persist_user(role=UserRole.admin)
    await persist_user(email=NEW_EMAIL)
    tourist = await persist_user(email_verified_at=LONG_AGO, verification_sent_at=LONG_AGO)
    before = _state(tourist)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}", json={"email": NEW_EMAIL}, headers=make_auth_headers(admin)
    )

    assert response.status_code == 409
    assert set(response.json()) == {"detail"}
    await db_session.refresh(tourist)
    assert _state(tourist) == before
    assert await _audit_rows(db_session) == []
    change_email.assert_not_called()


async def test_a_database_failure_changes_nothing_and_sends_nothing(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
) -> None:
    """Unhappy path: the error surfaces, and no link leaves for a change not saved."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(email_verified_at=LONG_AGO, verification_sent_at=LONG_AGO)
    before = _state(tourist)

    with (
        patch.object(
            AuditRepository,
            "create_audit_log",
            autospec=True,
            side_effect=OperationalError("INSERT INTO audit_logs", {}, Exception("db down")),
        ),
        pytest.raises(OperationalError),
    ):
        await client.patch(
            f"/usuarios/{tourist.cedula}",
            json={"email": NEW_EMAIL},
            headers=make_auth_headers(admin),
        )

    await db_session.refresh(tourist)
    assert _state(tourist) == before
    change_email.assert_not_called()


# ==========================================
# THE LINKS, OLD AND NEW
# ==========================================


async def test_the_link_sent_activates_the_account(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
) -> None:
    """Happy path: opening the link fills the mark and lets the tourist in again."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(email_verified_at=LONG_AGO)
    old_mark = tourist.email_verified_at
    await client.patch(
        f"/usuarios/{tourist.cedula}", json={"email": NEW_EMAIL}, headers=make_auth_headers(admin)
    )

    response = await client.get(
        VERIFY_URL, params={"token": change_email.call_args.kwargs["token"]}
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    await db_session.refresh(tourist)
    assert (tourist.email, tourist.is_active) == (NEW_EMAIL, True)
    assert tourist.email_verified_at is not None
    assert old_mark is not None
    assert tourist.email_verified_at > old_mark
    assert (await _audit_rows(db_session))[1:] == [
        (
            AuditAction.UPDATE,
            tourist.cedula,
            tourist.cedula,
            {"is_active": {"old": False, "new": True}},
        )
    ]


async def test_a_link_asked_for_the_old_email_no_longer_works(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
) -> None:
    """Unhappy path: the old address verifies nothing once the account has another one."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(is_active=False)
    old_link = create_verification_token(tourist.email)
    await client.patch(
        f"/usuarios/{tourist.cedula}", json={"email": NEW_EMAIL}, headers=make_auth_headers(admin)
    )

    response = await client.get(VERIFY_URL, params={"token": old_link})

    assert response.status_code == 404
    assert set(response.json()) == {"detail"}
    await db_session.refresh(tourist)
    assert (tourist.is_active, tourist.email_verified_at) == (False, None)


async def test_an_account_an_admin_deactivated_cannot_ask_for_the_link(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
    mock_send_email: Any,
) -> None:
    """Unhappy path: its mark stays filled, so the tourist cannot reactivate it alone."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(is_active=False, email_verified_at=LONG_AGO)
    await client.patch(
        f"/usuarios/{tourist.cedula}", json={"email": NEW_EMAIL}, headers=make_auth_headers(admin)
    )

    response = await client.post(RESEND_URL, json={"email": NEW_EMAIL})

    assert response.status_code == 200
    change_email.assert_not_called()
    mock_send_email.assert_not_called()
    await db_session.refresh(tourist)
    assert (tourist.email, tourist.is_active) == (NEW_EMAIL, False)


@pytest.mark.parametrize(("seconds", "resent"), [(59, False), (61, True)])
async def test_the_link_counts_for_the_wait_of_the_resend(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    mock_send_email: Any,
    seconds: int,
    resent: bool,
) -> None:
    """Edge case (E1): whoever had verified the old email may ask again after the interval."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(email_verified_at=LONG_AGO, verification_sent_at=LONG_AGO)
    await client.patch(
        f"/usuarios/{tourist.cedula}", json={"email": NEW_EMAIL}, headers=make_auth_headers(admin)
    )
    await db_session.refresh(tourist)
    # The time the change wrote, moved back as if those seconds had gone by.
    assert tourist.verification_sent_at is not None
    tourist.verification_sent_at -= timedelta(seconds=seconds)
    await db_session.commit()

    response = await client.post(RESEND_URL, json={"email": NEW_EMAIL})

    assert response.status_code == 200
    sent_to = [call.kwargs["email_to"] for call in mock_send_email.call_args_list]
    assert sent_to == ([NEW_EMAIL] if resent else [])


# ==========================================
# HOW THE EMAIL LEAVES
# ==========================================


async def test_the_link_leaves_with_no_transaction_open(
    client: AsyncClient,
    request_sessions: list[AsyncSession],
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
) -> None:
    """The connection is given back after saving and before the email (ADR-0045)."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(email_verified_at=LONG_AGO)
    open_transactions: list[bool] = []
    change_email.side_effect = lambda **_: open_transactions.append(
        request_sessions[-1].in_transaction()
    )

    response = await client.patch(
        f"/usuarios/{tourist.cedula}", json={"email": NEW_EMAIL}, headers=make_auth_headers(admin)
    )

    assert response.status_code == 200
    assert len(request_sessions) == 1
    assert open_transactions == [False]


async def test_the_link_greets_with_the_new_name_and_starts_at_the_injected_address(
    client: AsyncClient,
    persist_user: PersistUser,
    make_auth_headers: MakeAuthHeaders,
    change_email: Any,
) -> None:
    """Edge case: a name changed in the same request, and frontend_url without its final slash."""
    settings = get_settings().model_copy(update={"frontend_url": "https://front.example/"})
    app.dependency_overrides[get_settings] = lambda: settings
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(email_verified_at=LONG_AGO)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"email": NEW_EMAIL.upper(), "first_name": "Jane"},
        headers=make_auth_headers(admin),
    )

    assert response.status_code == 200
    change_email.assert_called_once_with(
        email_to=NEW_EMAIL, first_name="Jane", token=ANY, base_url="https://front.example"
    )
