"""HTTP tests for the two routes that recover a forgotten password (BE-110, ADR-0048).

What the service decides is in tests/test_password_reset_service.py. Here: what each route
answers, which email leaves and what the body accepts. The doubles of the two emails are the
ones the router schedules, so an email left when, and only when, its double was called.
"""

import json
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import ANY, patch

import jwt
import pytest
from httpx import AsyncClient, Response
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import (
    PASSWORD_MARK_CLAIM,
    PASSWORD_RESET_SCOPE,
    create_password_reset_token,
    get_password_hash,
    password_mark,
    verify_password,
)
from app.db.database import get_db
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository

ASK_URL = "/usuarios/recuperar-contrasena"
RESET_URL = "/usuarios/restablecer-contrasena"
LOGIN_URL = "/usuarios/login"
PROFILE_URL = "/usuarios/mi-perfil"
FRONTEND_URL = "http://localhost:3000"  # root conftest.py
LONG_AGO = datetime(2026, 11, 1, tzinfo=UTC)
OLD_PASSWORD = "OldPassword1"
NEW_PASSWORD = "NewPassword2"
# Half of a surrogate pair: JSON can write it, and no text with it can be encoded to UTF-8.
LONE_SURROGATE = "\ud800"

PersistUser = Callable[..., Awaitable[User]]
MakeToken = Callable[..., str]
SignClaims = Callable[..., str]

# Every account outside the recycle bin receives the link, whatever its role and its state.
DUE: dict[str, dict[str, Any]] = {
    "tourist": {"email_verified_at": LONG_AGO},
    "admin": {"role": UserRole.admin},
    "superadmin": {"role": UserRole.superadmin},
    "deactivated": {"is_active": False, "email_verified_at": LONG_AGO},
}


@pytest.fixture(autouse=True)
def reset_email() -> Iterator[Any]:
    """Doubles the email with the link, where the router schedules it."""
    with patch("app.api.routers.user.send_password_reset_email", autospec=True) as mock:
        yield mock


@pytest.fixture(autouse=True)
def changed_email() -> Iterator[Any]:
    """Doubles the notice of a changed password, where the router schedules it."""
    with patch("app.api.routers.user.send_password_changed_email", autospec=True) as mock:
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


def _bearer(token: str) -> dict[str, str]:
    """Builds the Authorization header of a token."""
    return {"Authorization": f"Bearer {token}"}


def _reset_token(user: User) -> str:
    """Signs the link of an account as it is stored now."""
    return create_password_reset_token(user.email, user.password_hash)


async def _post_escaped(client: AsyncClient, url: str, payload: dict[str, Any]) -> Response:
    """Posts JSON written in ASCII: httpx cannot encode a lone surrogate, and a client can."""
    return await client.post(
        url, content=json.dumps(payload), headers={"Content-Type": "application/json"}
    )


async def _login(client: AsyncClient, user: User, password: str) -> Response:
    """Logs in with the account's email and the given password."""
    return await client.post(LOGIN_URL, json={"email": user.email, "password": password})


def _assert_message(response: Response) -> None:
    """Checks a 200 with the body of MessageResponse and nothing else."""
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"success", "message"}
    assert body["success"] is True
    assert isinstance(body["message"], str)


def _assert_refused_link(response: Response) -> None:
    """Checks the 400 of a link that does not work, without the challenge of a 401."""
    assert response.status_code == 400
    assert "www-authenticate" not in response.headers
    assert set(response.json()) == {"detail"}
    assert isinstance(response.json()["detail"], str)


# ==========================================
# ASKING FOR THE LINK
# ==========================================


@pytest.mark.parametrize("overrides", DUE.values(), ids=DUE.keys())
async def test_a_live_account_gets_its_link(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    reset_email: Any,
    changed_email: Any,
    overrides: dict[str, Any],
) -> None:
    """Happy path: any role, active or not, gets one email with a link of its own."""
    user = await persist_user(**overrides)

    response = await client.post(ASK_URL, json={"email": user.email})

    _assert_message(response)
    reset_email.assert_called_once_with(
        email_to=user.email, first_name=user.first_name, token=ANY, base_url=FRONTEND_URL
    )
    changed_email.assert_not_called()
    token = reset_email.call_args.kwargs["token"]
    assert token not in response.text
    settings = get_settings()
    claims = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.algorithm])
    assert (claims["sub"], claims["scope"]) == (user.email, PASSWORD_RESET_SCOPE)
    await db_session.refresh(user)
    assert user.password_reset_sent_at is not None


async def test_asking_answers_the_same_whatever_the_email_names(
    client: AsyncClient, persist_user: PersistUser, reset_email: Any
) -> None:
    """Unhappy path: the answer never tells whether there is an account, nor its state."""
    live = [await persist_user(**overrides) for overrides in DUE.values()]
    deleted = await persist_user(deleted_at=LONG_AGO)
    waiting = await persist_user(password_reset_sent_at=datetime.now(UTC) - timedelta(seconds=30))
    emails = [*(user.email for user in live), deleted.email, waiting.email, "ghost@test.com"]

    responses = [await client.post(ASK_URL, json={"email": email}) for email in emails]

    _assert_message(responses[0])
    assert {(response.status_code, response.text) for response in responses} == {
        (200, responses[0].text)
    }
    sent_to = [call.kwargs["email_to"] for call in reset_email.call_args_list]
    assert sent_to == [user.email for user in live]


async def test_asking_twice_in_a_row_sends_one_link(
    client: AsyncClient, db_session: AsyncSession, persist_user: PersistUser, reset_email: Any
) -> None:
    """Edge case: the second request answers the same, sends nothing and moves no time."""
    user = await persist_user()

    first = await client.post(ASK_URL, json={"email": user.email})
    await db_session.refresh(user)
    sent_at = user.password_reset_sent_at
    second = await client.post(ASK_URL, json={"email": user.email})

    assert (first.status_code, second.status_code) == (200, 200)
    assert first.json() == second.json()
    reset_email.assert_called_once()
    await db_session.refresh(user)
    assert sent_at is not None
    assert user.password_reset_sent_at == sent_at


async def test_the_email_is_lowered_and_the_link_starts_at_the_injected_address(
    client: AsyncClient, persist_user: PersistUser, reset_email: Any
) -> None:
    """Edge case: any spelling of the email, and frontend_url without its final slash."""
    settings = get_settings().model_copy(update={"frontend_url": "https://front.example/"})
    app.dependency_overrides[get_settings] = lambda: settings
    user = await persist_user(email="turista@example.com")

    response = await client.post(ASK_URL, json={"email": "Turista@EXAMPLE.com"})

    _assert_message(response)
    reset_email.assert_called_once_with(
        email_to=user.email,
        first_name=user.first_name,
        token=ANY,
        base_url="https://front.example",
    )


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email"},
        {"email": f"tourist{LONE_SURROGATE}@example.com"},
        {"email": None},
        {},
    ],
    ids=["malformed", "not-utf-8", "null", "missing"],
)
async def test_asking_without_an_email_is_422_and_sends_nothing(
    client: AsyncClient, persist_user: PersistUser, reset_email: Any, payload: dict[str, Any]
) -> None:
    """Unhappy path: a body that is not one address is refused before any lookup."""
    await persist_user(email="tourist@example.com")

    response = await _post_escaped(client, ASK_URL, payload)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == ["email"]
    reset_email.assert_not_called()


# ==========================================
# THE WHOLE WAY
# ==========================================


async def test_whoever_forgot_the_password_gets_back_in(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    reset_email: Any,
    changed_email: Any,
) -> None:
    """Happy path: ask, set another password, and only the new one opens the account."""
    user = await persist_user(password_hash=get_password_hash(OLD_PASSWORD))
    old_session = _bearer((await _login(client, user, OLD_PASSWORD)).json()["access_token"])
    before = await client.get(PROFILE_URL, headers=old_session)
    await client.post(ASK_URL, json={"email": user.email})
    token = reset_email.call_args.kwargs["token"]

    response = await client.post(RESET_URL, json={"token": token, "new_password": NEW_PASSWORD})

    _assert_message(response)
    assert token not in response.text
    assert NEW_PASSWORD not in response.text
    changed_email.assert_called_once_with(email_to=user.email, first_name=user.first_name)
    reset_email.assert_called_once()
    assert before.status_code == 200
    assert (await client.get(PROFILE_URL, headers=old_session)).status_code == 401
    assert (await _login(client, user, OLD_PASSWORD)).status_code == 401
    login = await _login(client, user, NEW_PASSWORD)
    assert login.status_code == 200
    new_session = _bearer(login.json()["access_token"])
    assert (await client.get(PROFILE_URL, headers=new_session)).json()["cedula"] == user.cedula
    [row] = (await db_session.execute(select(AuditLog))).scalars().all()
    assert (row.action, row.entity_id, row.performed_by) == (
        AuditAction.UPDATE,
        user.cedula,
        user.cedula,
    )


async def test_an_inactive_account_changes_its_password_and_stays_inactive(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    reset_email: Any,
    changed_email: Any,
) -> None:
    """Edge case: the password changes, and the login still answers that it is not active."""
    user = await persist_user(is_active=False, email_verified_at=LONG_AGO)
    await client.post(ASK_URL, json={"email": user.email})
    token = reset_email.call_args.kwargs["token"]

    response = await client.post(RESET_URL, json={"token": token, "new_password": NEW_PASSWORD})

    _assert_message(response)
    changed_email.assert_called_once_with(email_to=user.email, first_name=user.first_name)
    assert (await _login(client, user, NEW_PASSWORD)).status_code == 403
    await db_session.refresh(user)
    assert verify_password(NEW_PASSWORD, user.password_hash)
    assert user.is_active is False


async def test_both_emails_leave_with_no_transaction_open(
    client: AsyncClient,
    request_sessions: list[AsyncSession],
    persist_user: PersistUser,
    reset_email: Any,
    changed_email: Any,
) -> None:
    """The connection is given back before each email goes out (ADR-0045)."""
    user = await persist_user()
    open_transactions: list[bool] = []

    def record(**_: Any) -> None:
        open_transactions.append(request_sessions[-1].in_transaction())

    reset_email.side_effect = record
    changed_email.side_effect = record

    await client.post(ASK_URL, json={"email": user.email})
    token = reset_email.call_args.kwargs["token"]
    response = await client.post(RESET_URL, json={"token": token, "new_password": NEW_PASSWORD})

    assert response.status_code == 200
    assert len(request_sessions) == 2
    assert open_transactions == [False, False]


# ==========================================
# A LINK THAT DOES NOT WORK
# ==========================================


async def test_every_link_that_does_not_work_gets_one_same_400(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    sign_claims: SignClaims,
    changed_email: Any,
) -> None:
    """Unhappy path: used, expired, false, and of an email that is now of another account."""
    user = await persist_user()
    moved = await persist_user(email="shared@test.com")
    link_of_the_old_email = _reset_token(moved)
    moved.email = "moved@test.com"
    await db_session.commit()
    newcomer = await persist_user(email="shared@test.com", password_hash="newcomer-hash")
    expired = sign_claims(
        {
            "sub": user.email,
            "scope": PASSWORD_RESET_SCOPE,
            PASSWORD_MARK_CLAIM: password_mark(user.password_hash, get_settings().jwt_secret_key),
        },
        expires_delta=timedelta(minutes=-1),
    )
    refused = [
        await client.post(RESET_URL, json={"token": token, "new_password": NEW_PASSWORD})
        for token in (expired, "not-a-jwt", link_of_the_old_email)
    ]
    used = _reset_token(user)
    first_use = await client.post(RESET_URL, json={"token": used, "new_password": NEW_PASSWORD})
    changed_email.assert_called_once()  # The first use; every refusal, before and after, adds none.

    refused.append(await client.post(RESET_URL, json={"token": used, "new_password": NEW_PASSWORD}))

    assert first_use.status_code == 200
    for response in refused:
        _assert_refused_link(response)
        assert response.json() == refused[0].json()
        assert NEW_PASSWORD not in response.text
    changed_email.assert_called_once_with(email_to=user.email, first_name=user.first_name)
    await db_session.refresh(moved)
    await db_session.refresh(newcomer)
    assert (moved.password_hash, newcomer.password_hash) == ("test-hash", "newcomer-hash")


async def test_no_notice_leaves_if_the_password_cannot_be_saved(
    client: AsyncClient, db_session: AsyncSession, persist_user: PersistUser, changed_email: Any
) -> None:
    """Unhappy path: the database error surfaces, and nobody is told of a change not made."""
    user = await persist_user()

    with (
        patch.object(
            UserRepository,
            "replace_password",
            autospec=True,
            side_effect=OperationalError("UPDATE users", {}, Exception("db down")),
        ),
        pytest.raises(OperationalError),
    ):
        await client.post(
            RESET_URL, json={"token": _reset_token(user), "new_password": NEW_PASSWORD}
        )

    changed_email.assert_not_called()
    await db_session.refresh(user)
    assert user.password_hash == "test-hash"


@pytest.mark.parametrize("session", ["valid", "expired", "corrupt"])
async def test_a_session_header_changes_no_answer(
    client: AsyncClient,
    persist_user: PersistUser,
    make_token: MakeToken,
    session: str,
) -> None:
    """Edge case: the client sends its session on every request, and leaves the page on a 401."""
    user = await persist_user()
    owner = await persist_user()
    token = {
        "valid": make_token(owner),
        "expired": make_token(owner, expires_delta=timedelta(minutes=-1)),
        "corrupt": "not-a-jwt",
    }[session]
    asking = {"email": "ghost@test.com"}
    false_link = {"token": "not-a-jwt", "new_password": NEW_PASSWORD}
    working_link = {"token": _reset_token(user), "new_password": NEW_PASSWORD}

    asked = await client.post(ASK_URL, json=asking, headers=_bearer(token))
    refused = await client.post(RESET_URL, json=false_link, headers=_bearer(token))
    changed = await client.post(RESET_URL, json=working_link, headers=_bearer(token))

    _assert_message(asked)
    assert asked.json() == (await client.post(ASK_URL, json=asking)).json()
    _assert_refused_link(refused)
    assert refused.json() == (await client.post(RESET_URL, json=false_link)).json()
    _assert_message(changed)


# ==========================================
# THE NEW PASSWORD
# ==========================================

# Each one breaks a single rule.
WEAK_PASSWORDS: dict[str, str] = {
    "seven-characters": "Passwo1",
    "no-uppercase": "newpassword2",
    "no-lowercase": "NEWPASSWORD2",
    "no-digit": "NewPassword",
    "seventy-three-bytes": "Aa1" + "x" * 70,
    "over-seventy-two-bytes-in-fewer-characters": "Aa1" + "ñ" * 40,
    "not-utf-8": NEW_PASSWORD + LONE_SURROGATE,
}


@pytest.mark.parametrize("new_password", WEAK_PASSWORDS.values(), ids=WEAK_PASSWORDS.keys())
async def test_a_password_that_breaks_a_rule_is_422(
    client: AsyncClient,
    db_session: AsyncSession,
    persist_user: PersistUser,
    changed_email: Any,
    new_password: str,
) -> None:
    """Unhappy path: refused by the body, so the link is not spent and nothing is repeated."""
    user = await persist_user()
    token = _reset_token(user)

    response = await _post_escaped(
        client, RESET_URL, {"token": token, "new_password": new_password}
    )

    assert response.status_code == 422
    assert set(response.json()) == {"detalle"}
    [error] = response.json()["detalle"]
    assert set(error) == {"raw_field", "message"}
    assert error["raw_field"] == "new_password"
    assert token not in response.text
    assert new_password not in error["message"]
    changed_email.assert_not_called()
    await db_session.refresh(user)
    assert user.password_hash == "test-hash"


@pytest.mark.parametrize(
    ("payload", "fields"),
    [
        ({}, ["token", "new_password"]),
        ({"new_password": NEW_PASSWORD}, ["token"]),
        ({"token": "not-a-jwt"}, ["new_password"]),
        ({"token": "", "new_password": NEW_PASSWORD}, ["token"]),
        ({"token": None, "new_password": None}, ["token", "new_password"]),
        ({"token": LONE_SURROGATE, "new_password": NEW_PASSWORD}, ["token"]),
    ],
    ids=["empty", "no-token", "no-password", "blank-token", "nulls", "token-not-utf-8"],
)
async def test_an_incomplete_body_is_422(
    client: AsyncClient, changed_email: Any, payload: dict[str, Any], fields: list[str]
) -> None:
    """Unhappy path: each missing or unreadable field is named, and none of them is a 500."""
    response = await _post_escaped(client, RESET_URL, payload)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == fields
    changed_email.assert_not_called()


@pytest.mark.parametrize(
    "new_password",
    ["Aa1" + "x" * 69, "Aa1x" + "ñ" * 34, NEW_PASSWORD + " "],
    ids=["seventy-two-characters", "seventy-two-bytes-with-accents", "final-space"],
)
async def test_the_password_works_exactly_as_it_was_typed(
    client: AsyncClient, persist_user: PersistUser, new_password: str
) -> None:
    """Edge case: 72 bytes fit, and a space at the end is part of the password."""
    user = await persist_user()

    response = await client.post(
        RESET_URL, json={"token": _reset_token(user), "new_password": new_password}
    )

    _assert_message(response)
    assert (await _login(client, user, new_password)).status_code == 200
    assert (await _login(client, user, new_password[:-1])).status_code == 401


# ==========================================
# THE CONTRACT
# ==========================================


@pytest.mark.parametrize(
    ("url", "fields"),
    [(ASK_URL, {"email"}), (RESET_URL, {"token", "new_password"})],
    ids=["ask", "reset"],
)
def test_the_openapi_publishes_each_route_with_no_security(url: str, fields: set[str]) -> None:
    """Edge case: public, with every field of the body required and MessageResponse as answer."""
    spec = app.openapi()

    operation = spec["paths"][url]["post"]

    assert "security" not in operation
    body = operation["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    schema = spec["components"]["schemas"][body.rsplit("/", 1)[-1]]
    assert set(schema["properties"]) == set(schema["required"]) == fields
    answer = operation["responses"]["200"]["content"]["application/json"]["schema"]
    assert answer == {"$ref": "#/components/schemas/MessageResponse"}
