from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any
from unittest.mock import ANY

import jwt
import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routers import user as user_router
from app.core.config import get_settings
from app.core.privacy_policy import CURRENT_PRIVACY_POLICY
from app.core.security import (
    create_verification_token,
    get_password_hash,
)
from app.core.terms import CURRENT_TERMS
from app.db.database import get_db
from app.main import app
from app.models.audit import AuditAction, AuditLog
from app.models.user import User, UserRole

USER_PAYLOAD: dict[str, Any] = {
    "cedula": "1005911792",
    "email": "turista@example.com",
    "first_name": "Juan",
    "last_name": "Perez",
    "phone": "3001234567",
    "password": "passwordSegura123",
    "accepted_terms_version": CURRENT_TERMS.version,
    "accepted_privacy_policy_version": CURRENT_PRIVACY_POLICY.version,
}
PASSWORD = USER_PAYLOAD["password"]


async def test_register_tourist_returns_201_and_schedules_verification_email(
    client, db_session, mock_send_email
):
    """Registration creates an inactive tourist and schedules the verification email."""
    response = await client.post("/usuarios/registro", json=USER_PAYLOAD)

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == USER_PAYLOAD["email"]
    assert data["first_name"] == USER_PAYLOAD["first_name"]
    assert "id" in data
    assert "password" not in data
    assert data["cedula"] == USER_PAYLOAD["cedula"]
    assert data["is_active"] is False

    mock_send_email.assert_called_once_with(
        email_to=USER_PAYLOAD["email"], first_name="Juan", token=ANY, base_url=ANY
    )

    stmt = select(User).where(User.cedula == USER_PAYLOAD["cedula"])
    user = (await db_session.execute(stmt)).scalar_one()
    assert user.is_active is False
    assert user.role == UserRole.tourist


async def test_register_duplicate_returns_400_without_second_row(
    client, db_session, mock_send_email
):
    """A second registration with the same data yields 400 and persists nothing new."""
    first = await client.post("/usuarios/registro", json=USER_PAYLOAD)
    assert first.status_code == 201

    response = await client.post("/usuarios/registro", json=USER_PAYLOAD)

    assert response.status_code == 400
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)

    count = await db_session.execute(select(func.count()).select_from(User))
    assert count.scalar_one() == 1

    mock_send_email.assert_called_once_with(
        email_to=USER_PAYLOAD["email"], first_name="Juan", token=ANY, base_url=ANY
    )


async def test_register_builds_the_verification_link_from_frontend_url(client, mock_send_email):
    """Edge case: the link base is the injected frontend_url, without its trailing slash."""
    settings = get_settings().model_copy(update={"frontend_url": "https://front.example/"})
    app.dependency_overrides[get_settings] = lambda: settings

    response = await client.post("/usuarios/registro", json=USER_PAYLOAD)

    assert response.status_code == 201
    mock_send_email.assert_called_once_with(
        email_to=USER_PAYLOAD["email"],
        first_name="Juan",
        token=ANY,
        base_url="https://front.example",
    )


# ==========================================
# BE-102: CREATING AN ACCOUNT WITHOUT HOLDING THE CONNECTION (ADR-0045)
# ==========================================


@pytest.fixture
def request_sessions(client) -> list[AsyncSession]:
    """Collects the session each request gets, so a test can look at it while the app runs."""
    sessions: list[AsyncSession] = []
    open_session = app.dependency_overrides[get_db]

    async def spy_get_db() -> AsyncIterator[AsyncSession]:
        async for session in open_session():
            sessions.append(session)
            yield session

    app.dependency_overrides[get_db] = spy_get_db
    return sessions


async def test_the_registration_email_leaves_with_no_transaction_open(
    client, request_sessions, db_session, mock_send_email
):
    """The connection is given back before the email, and what was written stays (ADR-0045)."""
    open_transactions: list[bool] = []
    mock_send_email.side_effect = lambda **_: open_transactions.append(
        request_sessions[-1].in_transaction()
    )

    response = await client.post("/usuarios/registro", json=USER_PAYLOAD)

    assert response.status_code == 201
    assert len(request_sessions) == 1
    assert open_transactions == [False]
    user = (await db_session.execute(select(User))).scalar_one()
    assert (user.cedula, user.is_active) == (USER_PAYLOAD["cedula"], False)
    audit = (await db_session.execute(select(AuditLog))).scalar_one()
    assert (audit.action, audit.entity_name, audit.entity_id) == (
        AuditAction.CREATE,
        "User",
        user.cedula,
    )


async def test_a_repeated_registration_leaves_no_account_nor_audit_row(client, db_session):
    """Unhappy path: the second registration is 400, and only the first one is on record."""
    first = await client.post("/usuarios/registro", json=USER_PAYLOAD)
    assert first.status_code == 201

    response = await client.post("/usuarios/registro", json=USER_PAYLOAD)

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}
    assert (await db_session.execute(select(User.cedula))).scalars().all() == [
        USER_PAYLOAD["cedula"]
    ]
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert [(a.action, a.entity_id) for a in audits] == [
        (AuditAction.CREATE, USER_PAYLOAD["cedula"])
    ]


async def test_a_superadmin_repeating_an_account_leaves_no_account_nor_audit_row(
    client, db_session, persist_user, make_auth_headers
):
    """Unhappy path: an email already taken is 400 for a superadmin too, and writes nothing."""
    superadmin = await persist_user(role=UserRole.superadmin)
    existing = await persist_user(email=USER_PAYLOAD["email"])
    payload = {k: v for k, v in USER_PAYLOAD.items() if not k.startswith("accepted_")}

    response = await client.post(
        "/usuarios/admin",
        json={**payload, "data_consent": True, "role": "admin", "is_active": True},
        headers=make_auth_headers(superadmin),
    )

    assert response.status_code == 400
    assert set(response.json()) == {"detail"}
    cedulas = (await db_session.execute(select(User.cedula))).scalars().all()
    assert sorted(cedulas) == sorted([superadmin.cedula, existing.cedula])
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


# ==========================================
# BE-74, BE-98: REGISTERING ACCEPTS THE CURRENT TERMS AND DATA POLICY (ADR-0037, ADR-0040)
# ==========================================


async def test_be74_registering_with_the_served_version_stores_its_time_and_version(
    client, db_session
):
    """Happy path: the version the public route serves is accepted, and stored with the time."""
    terms = (await client.get("/usuarios/terminos")).json()
    before = datetime.now(UTC)

    response = await client.post(
        "/usuarios/registro", json={**USER_PAYLOAD, "accepted_terms_version": terms["version"]}
    )

    assert response.status_code == 201
    assert not {"terms_accepted_at", "accepted_terms_version"} & set(response.json())
    user = (await db_session.execute(select(User))).scalar_one()
    assert user.accepted_terms_version == terms["version"]
    # SQLite gives the time back without its zone; the app wrote it in UTC.
    assert before <= user.terms_accepted_at.replace(tzinfo=UTC) <= datetime.now(UTC)


@pytest.mark.parametrize(
    "extra",
    [{}, {"data_consent": True}, {"data_consent": False}],
    ids=["no-boolean", "boolean-true", "boolean-false"],
)
async def test_be98_registering_with_the_served_policy_version_stores_and_audits_it(
    client, db_session, extra
):
    """Happy path: the served version is the acceptance; the old boolean is dropped, if sent."""
    policy = (await client.get("/usuarios/politica-de-datos")).json()
    before = datetime.now(UTC)

    response = await client.post(
        "/usuarios/registro",
        json={**USER_PAYLOAD, "accepted_privacy_policy_version": policy["version"], **extra},
    )

    assert response.status_code == 201
    assert not {"privacy_policy_accepted_at", "accepted_privacy_policy_version"} & set(
        response.json()
    )
    user = (await db_session.execute(select(User))).scalar_one()
    assert user.accepted_privacy_policy_version == policy["version"]
    assert before <= user.privacy_policy_accepted_at.replace(tzinfo=UTC) <= datetime.now(UTC)
    assert user.privacy_policy_accepted_at == user.terms_accepted_at
    assert user.data_consent is True
    audit = (await db_session.execute(select(AuditLog))).scalar_one()
    assert (audit.action, audit.entity_id, audit.performed_by, audit.changes) == (
        AuditAction.CREATE,
        user.cedula,
        user.cedula,
        {
            "accepted_terms_version": CURRENT_TERMS.version,
            "accepted_privacy_policy_version": policy["version"],
        },
    )


@pytest.mark.parametrize("field", ["accepted_terms_version", "accepted_privacy_policy_version"])
@pytest.mark.parametrize(
    "sent", [{}, {"value": None}, {"value": False}], ids=["absent", "null", "false"]
)
async def test_be74_registering_without_an_acceptance_returns_422_and_names_it(
    client, db_session, mock_send_email, field, sent
):
    """Unhappy path: each acceptance is required on its own, and the 422 names the missing one."""
    payload = {key: value for key, value in USER_PAYLOAD.items() if key != field}
    if sent:
        payload[field] = sent["value"]

    response = await client.post("/usuarios/registro", json=payload)

    assert response.status_code == 422
    [error] = response.json()["detalle"]
    assert error["raw_field"] == field
    assert field not in error["message"]
    assert (await db_session.execute(select(User))).scalars().all() == []
    mock_send_email.assert_not_called()


@pytest.mark.parametrize("field", ["accepted_terms_version", "accepted_privacy_policy_version"])
async def test_be74_an_empty_version_returns_422(client, db_session, field):
    """Edge case: an empty version, or one of blanks only, is no acceptance."""
    for blank in ("", "  "):
        response = await client.post("/usuarios/registro", json={**USER_PAYLOAD, field: blank})

        assert response.status_code == 422
        assert [e["raw_field"] for e in response.json()["detalle"]] == [field]
    assert (await db_session.execute(select(User))).scalars().all() == []


@pytest.mark.parametrize("field", ["accepted_terms_version", "accepted_privacy_policy_version"])
async def test_be74_a_version_that_is_not_the_current_one_returns_409_without_account(
    client, db_session, mock_send_email, field
):
    """Unhappy path: 409 with the domain error's body; no account, no audit row and no email."""
    response = await client.post("/usuarios/registro", json={**USER_PAYLOAD, field: "otra-version"})

    assert response.status_code == 409
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)
    assert (await db_session.execute(select(User))).scalars().all() == []
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []
    mock_send_email.assert_not_called()


@pytest.mark.parametrize(
    "extra",
    [
        {},
        {
            "accepted_terms_version": CURRENT_TERMS.version,
            "accepted_privacy_policy_version": CURRENT_PRIVACY_POLICY.version,
        },
    ],
    ids=["not-sent", "sent-anyway"],
)
async def test_be74_a_tourist_a_superadmin_creates_has_no_acceptance(
    client, db_session, persist_user, make_auth_headers, extra
):
    """Edge case: POST /usuarios/admin asks for no version, nor accepts one for another."""
    superadmin = await persist_user(role=UserRole.superadmin)
    payload = {k: v for k, v in USER_PAYLOAD.items() if not k.startswith("accepted_")}

    response = await client.post(
        "/usuarios/admin",
        json={**payload, "data_consent": True, "role": "tourist", "is_active": True, **extra},
        headers=make_auth_headers(superadmin),
    )

    assert response.status_code == 201
    stmt = select(User).where(User.cedula == USER_PAYLOAD["cedula"])
    created = (await db_session.execute(stmt)).scalar_one()
    assert created.role == UserRole.tourist
    assert (created.terms_accepted_at, created.accepted_terms_version) == (None, None)
    assert created.privacy_policy_accepted_at is None
    assert created.accepted_privacy_policy_version is None


@pytest.mark.parametrize(
    "sent",
    [{}, {"data_consent": None}, {"data_consent": False}],
    ids=["absent", "null", "false"],
)
async def test_be98_a_superadmin_creating_an_account_without_the_boolean_gets_422(
    client, db_session, persist_user, make_auth_headers, sent
):
    """Unhappy path: POST /usuarios/admin still requires data_consent, and nothing replaces it."""
    superadmin = await persist_user(role=UserRole.superadmin)

    response = await client.post(
        "/usuarios/admin",
        json={**USER_PAYLOAD, "role": "tourist", "is_active": True, **sent},
        headers=make_auth_headers(superadmin),
    )

    assert response.status_code == 422
    assert [e["raw_field"] for e in response.json()["detalle"]] == ["data_consent"]
    assert (await db_session.execute(select(User.cedula))).scalars().all() == [superadmin.cedula]


async def test_verify_email_endpoint_activates_account(client, db_session, persist_user):
    """A valid verification token activates the account behind it."""
    user = await persist_user(is_active=False)
    token = create_verification_token(user.email)

    response = await client.get(f"/usuarios/verificar-email?token={token}")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"success", "message"}
    assert body["success"] is True

    await db_session.refresh(user)
    assert user.is_active is True
    assert user.email_verified_at is not None
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert [(a.action, a.entity_id, a.performed_by, a.changes) for a in audits] == [
        (AuditAction.UPDATE, user.cedula, user.cedula, {"is_active": {"old": False, "new": True}})
    ]


async def test_verify_email_on_account_an_admin_activated_fills_the_mark_without_audit_row(
    client, db_session, persist_user
):
    """Edge case: on an account already active the link fills the mark and writes no row."""
    user = await persist_user(is_active=True)
    token = create_verification_token(user.email)

    response = await client.get(f"/usuarios/verificar-email?token={token}")

    assert response.status_code == 200
    assert response.json()["success"] is True
    await db_session.refresh(user)
    assert user.is_active is True
    assert user.email_verified_at is not None
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


async def test_be38_verify_email_on_deleted_account_returns_404_without_mutation(
    client, db_session, persist_user
):
    """Unhappy path: a soft-deleted account answers like an email without account (ADR-0021)."""
    user = await persist_user(is_active=False, deleted_at=datetime.now(UTC))
    token = create_verification_token(user.email)

    response = await client.get(f"/usuarios/verificar-email?token={token}")

    assert response.status_code == 404
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)
    await db_session.refresh(user)
    assert user.is_active is False
    assert user.deleted_at is not None
    assert (await db_session.execute(select(AuditLog))).scalars().all() == []


async def test_verify_email_after_admin_deactivation_of_an_unverified_account_activates_it(
    client, db_session, persist_user, make_auth_headers
):
    """Edge case: an account that never used its link finishes its registration with it.

    An admin activated it by hand and deactivated it; its mark is still empty, so the link
    activates it, and the activation is the account's own row (ADR-0022).
    """
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(is_active=False)
    token = create_verification_token(tourist.email)
    headers = make_auth_headers(admin)

    activated = await client.patch(
        f"/usuarios/{tourist.cedula}", json={"is_active": True}, headers=headers
    )
    deactivated = await client.patch(
        f"/usuarios/{tourist.cedula}", json={"is_active": False}, headers=headers
    )
    verified = await client.get(f"/usuarios/verificar-email?token={token}")

    assert activated.status_code == deactivated.status_code == verified.status_code == 200
    await db_session.refresh(tourist)
    assert tourist.is_active is True
    assert tourist.email_verified_at is not None
    audits = (await db_session.execute(select(AuditLog).order_by(AuditLog.id))).scalars().all()
    assert [(a.entity_id, a.performed_by, a.changes) for a in audits] == [
        (tourist.cedula, admin.cedula, {"is_active": {"old": False, "new": True}}),
        (tourist.cedula, admin.cedula, {"is_active": {"old": True, "new": False}}),
        (tourist.cedula, tourist.cedula, {"is_active": {"old": False, "new": True}}),
    ]


async def test_link_used_again_after_admin_deactivation_keeps_the_account_inactive(
    client, db_session, persist_user, make_auth_headers
):
    """Unhappy path: once the link verified the email, only an admin moves is_active."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(is_active=False)
    url = f"/usuarios/verificar-email?token={create_verification_token(tourist.email)}"

    first = await client.get(url)
    deactivated = await client.patch(
        f"/usuarios/{tourist.cedula}", json={"is_active": False}, headers=make_auth_headers(admin)
    )
    second = await client.get(url)

    assert first.status_code == deactivated.status_code == second.status_code == 200
    assert second.json()["success"] is True
    assert second.json()["message"] != first.json()["message"]
    await db_session.refresh(tourist)
    assert tourist.is_active is False
    assert tourist.email_verified_at is not None
    audits = (await db_session.execute(select(AuditLog).order_by(AuditLog.id))).scalars().all()
    assert [(a.entity_id, a.performed_by, a.changes) for a in audits] == [
        (tourist.cedula, tourist.cedula, {"is_active": {"old": False, "new": True}}),
        (tourist.cedula, admin.cedula, {"is_active": {"old": True, "new": False}}),
    ]


async def test_second_click_on_the_link_changes_nothing_and_answers_another_message(
    client, db_session, persist_user
):
    """Edge case: the second click succeeds without writing, and its message is another one."""
    user = await persist_user(is_active=False)
    url = f"/usuarios/verificar-email?token={create_verification_token(user.email)}"

    first = await client.get(url)
    await db_session.refresh(user)
    verified_at = user.email_verified_at
    second = await client.get(url)

    assert first.status_code == second.status_code == 200
    assert set(first.json()) == set(second.json()) == {"success", "message"}
    assert second.json()["success"] is True
    assert second.json()["message"] != first.json()["message"]
    await db_session.refresh(user)
    assert user.is_active is True
    assert verified_at is not None
    assert user.email_verified_at == verified_at
    assert len((await db_session.execute(select(AuditLog))).scalars().all()) == 1


async def test_link_finishes_the_registration_of_a_recovered_account(
    client, db_session, persist_user, make_auth_headers
):
    """Edge case: an account that never used its link, deleted and recovered, ends its sign-up.

    The declared exception to "a recovered account waits for an admin" (ADR-0022).
    """
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(is_active=False, deleted_at=datetime.now(UTC))
    token = create_verification_token(tourist.email)

    recovered = await client.patch(
        f"/usuarios/{tourist.cedula}/recuperar", headers=make_auth_headers(admin)
    )
    verified = await client.get(f"/usuarios/verificar-email?token={token}")

    assert recovered.status_code == verified.status_code == 200
    assert verified.json()["success"] is True
    await db_session.refresh(tourist)
    assert tourist.deleted_at is None
    assert tourist.is_active is True
    assert tourist.email_verified_at is not None
    audits = (await db_session.execute(select(AuditLog).order_by(AuditLog.id))).scalars().all()
    assert [(a.action, a.performed_by) for a in audits] == [
        (AuditAction.RECOVER, admin.cedula),
        (AuditAction.UPDATE, tourist.cedula),
    ]


async def test_link_does_not_activate_a_recovered_account_that_was_verified(
    client, db_session, persist_user, make_auth_headers
):
    """Unhappy path: a verified account, deleted and recovered, still waits for an admin."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(
        is_active=False, deleted_at=datetime.now(UTC), email_verified_at=datetime.now(UTC)
    )
    token = create_verification_token(tourist.email)

    recovered = await client.patch(
        f"/usuarios/{tourist.cedula}/recuperar", headers=make_auth_headers(admin)
    )
    verified = await client.get(f"/usuarios/verificar-email?token={token}")

    assert recovered.status_code == verified.status_code == 200
    assert verified.json()["success"] is True
    await db_session.refresh(tourist)
    assert tourist.deleted_at is None
    assert tourist.is_active is False
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert [a.action for a in audits] == [AuditAction.RECOVER]


async def test_admin_patch_cannot_fill_the_verification_mark(
    client, db_session, persist_user, make_auth_headers
):
    """Edge case: no admin action writes the mark, and no response shows it (ADR-0022)."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(is_active=False)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"is_active": True, "email_verified_at": "2026-11-19T12:00:00Z"},
        headers=make_auth_headers(admin),
    )

    assert response.status_code == 200
    assert "email_verified_at" not in response.json()
    await db_session.refresh(tourist)
    assert tourist.is_active is True
    assert tourist.email_verified_at is None


async def test_verify_email_invalid_token_returns_400(client):
    """A malformed verification token yields 400 with the error shape."""
    response = await client.get("/usuarios/verificar-email?token=tokenFalso123")

    assert response.status_code == 400
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


async def test_login_active_user_returns_bearer_token(client, persist_user):
    """An active account with the right password receives a bearer token with its claims."""
    user = await persist_user(password_hash=get_password_hash(PASSWORD), is_active=True)

    response = await client.post(
        "/usuarios/login", json={"email": user.email, "password": PASSWORD}
    )

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"access_token", "token_type"}
    assert body["token_type"] == "bearer"

    settings = get_settings()
    claims = jwt.decode(
        body["access_token"], settings.jwt_secret_key, algorithms=[settings.algorithm]
    )
    assert claims["sub"] == user.email
    assert claims["role"] == "tourist"
    assert claims["scope"] == "access"


async def test_login_inactive_user_returns_403_without_token(client, persist_user):
    """An inactive account with the right password yields 403 and no token."""
    user = await persist_user(password_hash=get_password_hash(PASSWORD), is_active=False)

    response = await client.post(
        "/usuarios/login", json={"email": user.email, "password": PASSWORD}
    )

    assert response.status_code == 403
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


async def test_login_wrong_password_returns_401_with_bearer_challenge(client, persist_user):
    """A wrong password on an active account yields 401 with the Bearer challenge."""
    user = await persist_user(password_hash=get_password_hash(PASSWORD), is_active=True)

    response = await client.post(
        "/usuarios/login", json={"email": user.email, "password": "wrongPassword1"}
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


async def test_self_soft_delete_keeps_row_and_blocks_login(
    client, db_session, persist_user, make_auth_headers
):
    """Self-deletion keeps the row, stamps deleted_at, deactivates it and blocks login."""
    user = await persist_user(password_hash=get_password_hash(PASSWORD), is_active=True)

    response = await client.delete(f"/usuarios/{user.cedula}", headers=make_auth_headers(user))

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"success", "message"}
    assert body["success"] is True
    assert isinstance(body["message"], str)

    await db_session.refresh(user)
    assert user.deleted_at is not None
    assert user.is_active is False

    login = await client.post("/usuarios/login", json={"email": user.email, "password": PASSWORD})
    assert login.status_code == 401


# ==========================================
# RBAC AND USER MANAGEMENT (U+D) TESTS
# ==========================================


async def test_tourist_self_update_persists_profile_change(
    client, db_session, persist_user, make_auth_headers
):
    """A tourist can update their own basic profile data, and the change is persisted."""
    tourist = await persist_user(role=UserRole.tourist)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"first_name": "Nombre Modificado"},
        headers=make_auth_headers(tourist),
    )

    assert response.status_code == 200
    data = response.json()
    assert data["first_name"] == "Nombre Modificado"
    assert data["role"] == "tourist"
    assert data["is_active"] is True

    await db_session.refresh(tourist)
    assert tourist.first_name == "Nombre Modificado"
    assert tourist.role == UserRole.tourist
    assert tourist.is_active is True


async def test_tourist_self_role_escalation_returns_403_without_mutation(
    client, db_session, persist_user, make_auth_headers
):
    """A tourist sending a role change on their own account gets 403; the role stays."""
    tourist = await persist_user(role=UserRole.tourist)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"role": "superadmin"},
        headers=make_auth_headers(tourist),
    )

    assert response.status_code == 403
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)

    await db_session.refresh(tourist)
    assert tourist.role == UserRole.tourist


async def test_tourist_self_is_active_change_returns_403_without_mutation(
    client, db_session, persist_user, make_auth_headers
):
    """A tourist sending an is_active change on their own account gets 403; the state stays."""
    tourist = await persist_user(role=UserRole.tourist)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"is_active": False},
        headers=make_auth_headers(tourist),
    )

    assert response.status_code == 403
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)

    await db_session.refresh(tourist)
    assert tourist.is_active is True


async def test_admin_updates_tourist_email_and_persists_it(
    client, db_session, persist_user, make_auth_headers
):
    """An admin can correct a tourist's email (helpdesk), and the change is persisted."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(role=UserRole.tourist)

    response = await client.patch(
        f"/usuarios/{tourist.cedula}",
        json={"email": "correo_corregido@asoprado.com"},
        headers=make_auth_headers(admin),
    )

    assert response.status_code == 200
    assert response.json()["email"] == "correo_corregido@asoprado.com"

    await db_session.refresh(tourist)
    assert tourist.email == "correo_corregido@asoprado.com"


async def test_admin_patching_superadmin_returns_403_without_mutation(
    client, db_session, persist_user, make_auth_headers
):
    """An admin cannot modify a superadmin's account: 403 and no change in the database."""
    admin = await persist_user(role=UserRole.admin)
    superadmin = await persist_user(role=UserRole.superadmin)
    original_first_name = superadmin.first_name

    response = await client.patch(
        f"/usuarios/{superadmin.cedula}",
        json={"first_name": "Hacked"},
        headers=make_auth_headers(admin),
    )

    assert response.status_code == 403
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)

    await db_session.refresh(superadmin)
    assert superadmin.first_name == original_first_name


async def test_be97_admin_directory_lists_only_tourists(client, persist_user, make_auth_headers):
    """An admin's directory lists tourists: no other admin, no superadmin, not the admin itself."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(role=UserRole.tourist)
    await persist_user(role=UserRole.admin)
    await persist_user(role=UserRole.superadmin)

    response = await client.get("/usuarios/", headers=make_auth_headers(admin))

    assert response.status_code == 200
    assert [u["cedula"] for u in response.json()] == [tourist.cedula]


async def test_be97_superadmin_directory_lists_every_role(client, persist_user, make_auth_headers):
    """A superadmin's directory lists the three roles, their own account included."""
    viewer = await persist_user(role=UserRole.superadmin)
    tourist = await persist_user(role=UserRole.tourist)
    admin = await persist_user(role=UserRole.admin)
    peer = await persist_user(role=UserRole.superadmin)

    response = await client.get("/usuarios/", headers=make_auth_headers(viewer))

    assert response.status_code == 200
    assert sorted(u["cedula"] for u in response.json()) == sorted(
        [viewer.cedula, tourist.cedula, admin.cedula, peer.cedula]
    )


async def test_be97_admin_deleted_directory_lists_only_tourists(
    client, persist_user, make_auth_headers
):
    """An admin's recycle bin lists deleted tourists: no deleted admin and no superadmin."""
    admin = await persist_user(role=UserRole.admin)
    deleted_at = datetime.now(UTC)
    deleted_tourist = await persist_user(
        role=UserRole.tourist, is_active=False, deleted_at=deleted_at
    )
    await persist_user(role=UserRole.admin, is_active=False, deleted_at=deleted_at)
    await persist_user(role=UserRole.superadmin, is_active=False, deleted_at=deleted_at)

    response = await client.get("/usuarios/admin/eliminados", headers=make_auth_headers(admin))

    assert response.status_code == 200
    assert [u["cedula"] for u in response.json()] == [deleted_tourist.cedula]


async def test_admin_recovers_tourist_as_inactive(
    client, db_session, persist_user, make_auth_headers
):
    """An admin can recover a deleted tourist; the account comes back inactive."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(
        role=UserRole.tourist, is_active=False, deleted_at=datetime.now(UTC)
    )

    response = await client.patch(
        f"/usuarios/{tourist.cedula}/recuperar", headers=make_auth_headers(admin)
    )

    assert response.status_code == 200
    body = response.json()
    assert {"success", "message"} <= set(body)
    assert body["success"] is True
    assert isinstance(body["message"], str)

    await db_session.refresh(tourist)
    assert tourist.deleted_at is None
    assert tourist.is_active is False


async def test_admin_recovering_superadmin_returns_403_without_mutation(
    client, db_session, persist_user, make_auth_headers
):
    """An admin cannot recover a deleted superadmin: 403 and the account stays deleted."""
    admin = await persist_user(role=UserRole.admin)
    superadmin = await persist_user(
        role=UserRole.superadmin, is_active=False, deleted_at=datetime.now(UTC)
    )

    response = await client.patch(
        f"/usuarios/{superadmin.cedula}/recuperar", headers=make_auth_headers(admin)
    )

    assert response.status_code == 403
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)

    await db_session.refresh(superadmin)
    assert superadmin.deleted_at is not None


async def test_admin_provisioning_admin_returns_403_without_row(
    client, db_session, persist_user, make_auth_headers
):
    """A standard admin cannot provision an admin account: 403 and no new row."""
    admin = await persist_user(role=UserRole.admin)

    new_admin_payload = {
        "cedula": "222222",
        "email": "newadmin@test.com",
        "first_name": "Federico",
        "last_name": "Murcia",
        "phone": "3000000000",
        "password": "Password123",
        "role": "admin",
        "data_consent": True,
        "is_active": True,
    }

    response = await client.post(
        "/usuarios/admin", json=new_admin_payload, headers=make_auth_headers(admin)
    )

    assert response.status_code == 403
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)

    users = (await db_session.execute(select(User))).scalars().all()
    assert len(users) == 1
    assert users[0].cedula == admin.cedula


async def test_superadmin_provisions_admin_account(
    client, db_session, persist_user, make_auth_headers
):
    """A superadmin can provision a new, active admin account."""
    superadmin = await persist_user(role=UserRole.superadmin)

    new_admin_payload = {
        "cedula": "555555",
        "email": "newadmin502@test.com",
        "first_name": "New",
        "last_name": "Admin",
        "phone": "3000000000",
        "password": "Password123",
        "role": "admin",
        "data_consent": True,
        "is_active": True,
    }

    response = await client.post(
        "/usuarios/admin", json=new_admin_payload, headers=make_auth_headers(superadmin)
    )

    assert response.status_code == 201
    data = response.json()
    assert data["role"] == "admin"
    assert data["cedula"] == "555555"
    assert data["is_active"] is True

    result = await db_session.execute(select(User).where(User.cedula == "555555"))
    created = result.scalar_one()
    await db_session.refresh(created)
    assert created.role == UserRole.admin
    assert created.is_active is True
    assert created.deleted_at is None


# ==========================================
# BE-65: EACH USER ROUTE ANSWERS ITS SCHEMA, BUILT BY THE ROUTER (ADR-0024)
# ==========================================


@pytest.mark.parametrize(
    "is_active",
    [
        pytest.param(False, id="registered-tourist"),
        pytest.param(True, id="activated-by-an-admin"),
    ],
)
async def test_be65_verify_link_answers_one_message_per_case(client, persist_user, is_active):
    """Happy path and edge case: the first click verifies and says so; the second says done."""
    user = await persist_user(is_active=is_active)
    url = f"/usuarios/verificar-email?token={create_verification_token(user.email)}"

    first = await client.get(url)
    second = await client.get(url)

    assert first.status_code == second.status_code == 200
    assert list(first.json().items()) == [
        ("success", True),
        ("message", user_router.EMAIL_VERIFIED_MESSAGE),
    ]
    assert list(second.json().items()) == [
        ("success", True),
        ("message", user_router.EMAIL_ALREADY_VERIFIED_MESSAGE),
    ]


async def test_be65_delete_answers_with_the_deleted_account_in_the_message(
    client, persist_user, make_auth_headers
):
    """Happy path: an admin deletes a tourist; the message names the tourist, not the admin."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(role=UserRole.tourist, is_active=True)
    expected = user_router.ACCOUNT_DELETED_MESSAGE.format(
        email=tourist.email, cedula=tourist.cedula
    )

    response = await client.delete(f"/usuarios/{tourist.cedula}", headers=make_auth_headers(admin))

    assert response.status_code == 200
    assert list(response.json().items()) == [("success", True), ("message", expected)]


async def test_be65_recover_answers_the_account_keys_in_their_order(
    client, persist_user, make_auth_headers
):
    """Happy path: the body keeps cc, correo, nombre and apellido of the recovered account."""
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user(
        role=UserRole.tourist,
        first_name="Ana",
        last_name="Gómez",
        is_active=False,
        deleted_at=datetime.now(UTC),
    )
    expected = [
        ("success", True),
        ("cc", tourist.cedula),
        ("correo", tourist.email),
        ("nombre", "Ana"),
        ("apellido", "Gómez"),
        ("message", user_router.ACCOUNT_RECOVERED_MESSAGE),
    ]

    response = await client.patch(
        f"/usuarios/{tourist.cedula}/recuperar", headers=make_auth_headers(admin)
    )

    assert response.status_code == 200
    assert list(response.json().items()) == expected


@pytest.mark.parametrize(
    ("method", "path", "schema_name"),
    [
        pytest.param("get", "/usuarios/verificar-email", "MessageResponse", id="verify"),
        pytest.param("delete", "/usuarios/{cedula}", "MessageResponse", id="delete"),
        pytest.param("patch", "/usuarios/{cedula}/recuperar", "UserRecoveryResponse", id="recover"),
    ],
)
async def test_be65_user_route_declares_its_response_schema(client, method, path, schema_name):
    """Edge case: the 200 answer of each route points to its schema in the OpenAPI."""
    spec = (await client.get("/openapi.json")).json()

    answer = spec["paths"][path][method]["responses"]["200"]["content"]["application/json"]
    assert answer["schema"] == {"$ref": f"#/components/schemas/{schema_name}"}


async def test_be65_user_recovery_response_documents_six_required_keys_in_order(client):
    """Edge case: the schema lists the six keys in the body's order, all required strings."""
    spec = (await client.get("/openapi.json")).json()

    schema = spec["components"]["schemas"]["UserRecoveryResponse"]
    assert [(name, field.get("type")) for name, field in schema["properties"].items()] == [
        ("success", "boolean"),
        ("cc", "string"),
        ("correo", "string"),
        ("nombre", "string"),
        ("apellido", "string"),
        ("message", "string"),
    ]
    assert sorted(schema["required"]) == [
        "apellido",
        "cc",
        "correo",
        "message",
        "nombre",
        "success",
    ]
