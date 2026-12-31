"""Tests for BE-97: every account keeps the text the account search reads (ADR-0039).

users.search_text holds the name, the surname and the email without case or accents. The User
model fills it on every insert and update, so these tests go through the real writers of
accounts: registration, provisioning, the bootstrap of the first superadmin and the PATCH.
"""

import pytest
from sqlalchemy import select

from app.core.privacy_policy import CURRENT_PRIVACY_POLICY
from app.core.terms import CURRENT_TERMS
from app.models.audit import AuditAction, AuditLog
from app.models.user import User, UserRole, normalize_search_text
from app.repositories.audit_repository import AuditRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreateByAdmin
from app.schemas.user import UserRole as SchemaUserRole
from app.services.audit_service import AuditService
from app.services.superadmin_bootstrap import bootstrap_superadmin

CEDULA = "1005911792"
ACCOUNT = {
    "cedula": CEDULA,
    "email": "Jose.Nunez@correo.com",
    "first_name": "José",
    "last_name": "Núñez Pérez",
    "password": "passwordSegura123",
    "data_consent": True,
}
SEARCH_TEXT = "jose nunez perez jose.nunez@correo.com"


async def _stored(db_session, cedula: str) -> User:
    """Reads the account from the database, over whatever the session already holds."""
    statement = select(User).where(User.cedula == cedula).execution_options(populate_existing=True)
    user: User = (await db_session.execute(statement)).scalar_one()
    return user


# === THE RULE ===


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("José Núñez Pérez jose.nunez@correo.com", SEARCH_TEXT, id="accents"),
        pytest.param("JOSÉ NÚÑEZ", "jose nunez", id="uppercase"),
        pytest.param("Jose\u0301 Nu\u0301n\u0303ez", "jose nunez", id="combining-marks"),
        pytest.param("Agüero", "aguero", id="diaeresis"),
        pytest.param("  jose \t  nunez ", "jose nunez", id="extra-spaces"),
        pytest.param("ana_p 100%", "ana_p 100%", id="like-wildcards-stay"),
        pytest.param("", "", id="empty"),
        pytest.param(" \t ", "", id="only-spaces"),
    ],
)
def test_be97_normalize_search_text(text: str, expected: str) -> None:
    """The rule of ADR-0039, case by case: no case, no accents, one space between words."""
    assert normalize_search_text(text) == expected


# === THE WRITERS OF ACCOUNTS ===


async def test_be97_registration_fills_the_search_text(client, db_session):
    """Happy path: a new tourist gets its text, and the response does not carry it."""
    response = await client.post(
        "/usuarios/registro",
        json={
            **ACCOUNT,
            "accepted_terms_version": CURRENT_TERMS.version,
            "accepted_privacy_policy_version": CURRENT_PRIVACY_POLICY.version,
        },
    )

    assert response.status_code == 201
    assert "search_text" not in response.json()
    assert (await _stored(db_session, CEDULA)).search_text == SEARCH_TEXT


async def test_be97_provisioning_an_admin_fills_the_search_text(
    client, db_session, persist_user, make_auth_headers
):
    """Happy path: the account a superadmin creates gets its text too."""
    superadmin = await persist_user(role=UserRole.superadmin)

    response = await client.post(
        "/usuarios/admin",
        json={**ACCOUNT, "role": "admin", "is_active": True},
        headers=make_auth_headers(superadmin),
    )

    assert response.status_code == 201
    assert "search_text" not in response.json()
    assert (await _stored(db_session, CEDULA)).search_text == SEARCH_TEXT


async def test_be97_bootstrap_fills_the_search_text(db_session):
    """Happy path: the first superadmin, created outside the web, gets its text."""
    credentials = UserCreateByAdmin.model_validate(
        {**ACCOUNT, "role": SchemaUserRole.superadmin, "is_active": True}
    )

    created = await bootstrap_superadmin(
        credentials, UserRepository(db_session), AuditService(AuditRepository(db_session))
    )

    assert created is not None
    assert (await _stored(db_session, CEDULA)).search_text == SEARCH_TEXT


@pytest.mark.parametrize(
    ("role", "payload", "changes", "expected"),
    [
        pytest.param(
            UserRole.tourist,
            {"first_name": "Ángela"},
            {"first_name": {"old": "José", "new": "Ángela"}},
            "angela nunez perez jose.nunez@correo.com",
            id="first-name",
        ),
        pytest.param(
            UserRole.superadmin,  # the only role that changes its own email (BE-108)
            {"email": "Otro@correo.com"},
            {"email": {"old": "jose.nunez@correo.com", "new": "otro@correo.com"}},
            "jose nunez perez otro@correo.com",
            id="email",
        ),
        pytest.param(
            UserRole.tourist,
            {"phone": "3001234567"},
            {"phone": {"old": None, "new": "3001234567"}},
            SEARCH_TEXT,
            id="phone-leaves-it-alone",
        ),
    ],
)
async def test_be97_update_keeps_the_search_text_current(
    client, db_session, persist_user, make_auth_headers, role, payload, changes, expected
):
    """An edit rewrites the text from the whole account; response and audit never carry it."""
    user = await persist_user(
        role=role, first_name="José", last_name="Núñez Pérez", email="jose.nunez@correo.com"
    )

    response = await client.patch(
        f"/usuarios/{user.cedula}", json=payload, headers=make_auth_headers(user)
    )

    assert response.status_code == 200
    assert "search_text" not in response.json()
    assert (await _stored(db_session, user.cedula)).search_text == expected
    audits = (await db_session.execute(select(AuditLog))).scalars().all()
    assert [(audit.action, audit.changes) for audit in audits] == [(AuditAction.UPDATE, changes)]


@pytest.mark.parametrize(
    ("actor_role", "payload", "status_code"),
    [
        pytest.param(UserRole.tourist, {"first_name": "Ángela"}, 403, id="not-allowed"),
        pytest.param(UserRole.admin, {"first_name": "R2-D2"}, 422, id="invalid-name"),
    ],
)
async def test_be97_refused_update_leaves_the_search_text(
    client, db_session, persist_user, make_auth_headers, actor_role, payload, status_code
):
    """Unhappy path: an edit the policy or the schema refuses does not move the text."""
    actor = await persist_user(role=actor_role)
    target = await persist_user(
        first_name="José", last_name="Núñez Pérez", email="jose.nunez@correo.com"
    )

    response = await client.patch(
        f"/usuarios/{target.cedula}", json=payload, headers=make_auth_headers(actor)
    )

    assert response.status_code == status_code
    stored = await _stored(db_session, target.cedula)
    assert (stored.first_name, stored.search_text) == ("José", SEARCH_TEXT)
