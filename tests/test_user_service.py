"""Unit and integration tests for the transport-agnostic UserService contract."""

import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import create_autospec, patch

import jwt
import pytest
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from app.core.config import get_settings
from app.core.exceptions import (
    AccountNotActiveError,
    AlreadyExistsError,
    InvalidCredentialsError,
    InvalidVerificationTokenError,
    NotFoundError,
    PrivacyPolicyVersionNotCurrentError,
    TermsVersionNotCurrentError,
)
from app.core.privacy_policy import CURRENT_PRIVACY_POLICY, PrivacyPolicy
from app.core.security import (
    EMAIL_VERIFICATION_SCOPE,
    create_access_token,
    create_verification_token,
    get_password_hash,
    verify_password,
)
from app.core.terms import CURRENT_TERMS, Terms
from app.models.audit import AuditAction
from app.models.user import User, UserRole
from app.repositories.audit_repository import AuditRepository
from app.repositories.unit_of_work import UnitOfWork
from app.repositories.user_repository import UserRepository
from app.schemas.user import (
    TouristRegistration,
    UserCreateByAdmin,
    UserLogin,
    UserUpdate,
)
from app.schemas.user import UserRole as SchemaUserRole
from app.services.audit_service import AuditService
from app.services.user_access_policy import UserAccessPolicy
from app.services.user_service import ABSENT_ACCOUNT_HASH, RegistrationResult, UserService


def _tourist_payload(**overrides) -> TouristRegistration:
    defaults = dict(
        cedula="1005911792",
        email="turista@example.com",
        first_name="Juan",
        last_name="Perez",
        phone="3001234567",
        password="passwordSegura123",
        accepted_terms_version=CURRENT_TERMS.version,
        accepted_privacy_policy_version=CURRENT_PRIVACY_POLICY.version,
    )
    defaults.update(overrides)
    return TouristRegistration(**defaults)


def _admin_payload(**overrides) -> UserCreateByAdmin:
    defaults = dict(
        cedula="5555555555",
        email="newadmin@test.com",
        first_name="New",
        last_name="Admin",
        phone="3000000000",
        password="Password123",
        role=SchemaUserRole.admin,
        data_consent=True,
        is_active=True,
    )
    defaults.update(overrides)
    return UserCreateByAdmin(**defaults)


@pytest.fixture
def user_repo() -> Any:
    """Provides a strict autospec'd UserRepository so signature drift fails tests."""
    return create_autospec(UserRepository, instance=True)


@pytest.fixture
def audit_service() -> Any:
    """Provides a strict autospec'd AuditService so signature drift fails tests."""
    return create_autospec(AuditService, instance=True)


@pytest.fixture
def unit_of_work() -> Any:
    """Provides a strict autospec'd UnitOfWork so signature drift fails tests."""
    return create_autospec(UnitOfWork, instance=True)


def _build_service(user_repo: Any, audit_service: Any, unit_of_work: Any) -> UserService:
    """Builds the real service and the real policy over the given collaborators."""
    return UserService(
        user_repo=user_repo,
        audit_service=audit_service,
        user_access_policy=UserAccessPolicy(),
        unit_of_work=unit_of_work,
    )


@pytest.fixture
def user_service(user_repo, audit_service, unit_of_work) -> UserService:
    """Builds the real service over autospec'd repositories and the real policy."""
    return _build_service(user_repo, audit_service, unit_of_work)


@pytest.fixture
def session_service(db_session) -> UserService:
    """Builds the service over the test's own session, as get_user_service does with a request's."""
    return _build_service(
        UserRepository(db_session),
        AuditService(AuditRepository(db_session)),
        UnitOfWork(db_session),
    )


class LoopProbe:
    """Stands in for a password computation and tells whether the loop attends meanwhile.

    The computation says it started and then waits for a signal that only the event loop can
    give after that. Off the loop it gets the signal at once; inside the loop nobody can give it
    and the wait ends at its limit. So the outcome does not depend on how fast the machine is.

    Attributes:
        attended: One entry per computation: whether the signal arrived.
    """

    _LIMIT_SECONDS = 3

    def __init__(self, result: Any) -> None:
        self.attended: list[bool] = []
        self._result = result
        self._loop = asyncio.get_running_loop()
        self._started = asyncio.Event()
        self._signal = threading.Event()

    def compute(self, *_args: Any) -> Any:
        """Replaces the computation: announces itself, waits for the loop, gives the result."""
        self._loop.call_soon_threadsafe(self._started.set)
        self.attended.append(self._signal.wait(timeout=self._LIMIT_SECONDS))
        return self._result

    async def attend(self) -> None:
        """Gives the signal from the loop, once the computation has announced itself."""
        async with asyncio.timeout(self._LIMIT_SECONDS * 2):
            await self._started.wait()
        self._signal.set()


class MeetingProbe:
    """Stands in for the password computations and tells whether two of them ever overlap.

    Each computation waits a moment, once inside, for another one to come in. When two overlap,
    at least the last to arrive finds the other there; when they go one by one, nobody ever comes.

    Attributes:
        met: One entry per computation: whether it found another one inside.
    """

    _LIMIT_SECONDS = 0.3

    def __init__(self) -> None:
        self.met: list[bool] = []
        self._inside = 0
        self._changed = threading.Condition()

    def compute(self, result: Any) -> Any:
        """Goes in, waits for company up to the limit, notes whether it came and goes out."""
        with self._changed:
            self._inside += 1
            self._changed.notify_all()
            self.met.append(
                self._changed.wait_for(lambda: self._inside > 1, timeout=self._LIMIT_SECONDS)
            )
            self._inside -= 1
        return result


# ==========================================
# REGISTRATION PIPELINE
# ==========================================


async def test_register_tourist_returns_registration_result(user_repo, audit_service, user_service):
    """Happy path: persists an inactive tourist and returns its verification token."""
    user_repo.get_user_by_email_or_cedula.return_value = None
    user_repo.create_user.side_effect = lambda user: user

    result = await user_service.register_tourist(_tourist_payload())

    assert isinstance(result, RegistrationResult)
    assert isinstance(result.verification_token, str)
    assert result.user is user_repo.create_user.call_args.args[0]
    assert result.user.role == UserRole.tourist
    assert result.user.is_active is False
    assert result.user.password_hash != "passwordSegura123"

    settings = get_settings()
    claims = jwt.decode(
        result.verification_token, settings.jwt_secret_key, algorithms=[settings.algorithm]
    )
    assert claims["sub"] == result.user.email
    assert claims["scope"] == "email_verification"

    user_repo.get_user_by_email_or_cedula.assert_awaited_once_with(
        email="turista@example.com", cedula="1005911792"
    )
    user_repo.create_user.assert_awaited_once_with(result.user)
    audit_service.log_transaction.assert_awaited_once_with(
        entity_name="User",
        entity_id="1005911792",
        action=AuditAction.CREATE,
        performed_by="1005911792",
        changes={
            "accepted_terms_version": CURRENT_TERMS.version,
            "accepted_privacy_policy_version": CURRENT_PRIVACY_POLICY.version,
        },
    )


async def test_register_tourist_duplicate_raises_already_exists(user_repo, user_service, make_user):
    """Unhappy path: an existing email/cedula aborts registration before persistence."""
    user_repo.get_user_by_email_or_cedula.return_value = make_user()

    with pytest.raises(AlreadyExistsError):
        await user_service.register_tourist(_tourist_payload())

    user_repo.get_user_by_email_or_cedula.assert_awaited_once_with(
        email="turista@example.com", cedula="1005911792"
    )
    user_repo.create_user.assert_not_called()


async def test_register_tourist_refuses_the_version_that_was_current_before(
    monkeypatch, user_repo, audit_service, user_service
):
    """Edge case: the text changed after the client showed it; nothing is read or written."""
    registration = _tourist_payload()
    monkeypatch.setattr(
        "app.services.user_service.CURRENT_TERMS", Terms(version="next", text="Another text.")
    )

    with pytest.raises(TermsVersionNotCurrentError):
        await user_service.register_tourist(registration)

    user_repo.get_user_by_email_or_cedula.assert_not_called()
    user_repo.create_user.assert_not_called()
    audit_service.log_transaction.assert_not_called()


async def test_register_tourist_refuses_the_policy_version_that_was_current_before(
    monkeypatch, user_repo, audit_service, user_service
):
    """Edge case: the policy changed after the client showed it; nothing is read or written."""
    registration = _tourist_payload()
    monkeypatch.setattr(
        "app.services.user_service.CURRENT_PRIVACY_POLICY",
        PrivacyPolicy(version="next", text="Another text."),
    )

    with pytest.raises(PrivacyPolicyVersionNotCurrentError):
        await user_service.register_tourist(registration)

    user_repo.get_user_by_email_or_cedula.assert_not_called()
    user_repo.create_user.assert_not_called()
    audit_service.log_transaction.assert_not_called()


async def test_register_tourist_with_both_versions_outdated_answers_for_the_terms(
    user_repo, audit_service, user_service
):
    """Edge case: the terms are compared first, so their error is the one that comes out."""
    registration = _tourist_payload(
        accepted_terms_version="old", accepted_privacy_policy_version="old"
    )

    with pytest.raises(TermsVersionNotCurrentError):
        await user_service.register_tourist(registration)

    user_repo.get_user_by_email_or_cedula.assert_not_called()
    user_repo.create_user.assert_not_called()
    audit_service.log_transaction.assert_not_called()


async def test_register_tourist_counts_as_the_first_link_sent(user_repo, user_service):
    """Edge case: registration stamps the send time, so a resend waits (ADR-0023)."""
    user_repo.get_user_by_email_or_cedula.return_value = None
    user_repo.create_user.side_effect = lambda user: user
    before = datetime.now(UTC)

    result = await user_service.register_tourist(_tourist_payload())

    sent_at = result.user.verification_sent_at
    assert sent_at is not None
    assert before <= sent_at <= datetime.now(UTC)


# ==========================================
# ORDER INVARIANT: 404 EXISTENCE BEFORE 403 HIERARCHY
# ==========================================


async def test_delete_missing_target_raises_not_found_before_authorization(
    user_repo, user_service, make_user
):
    """Order invariant: existence (404) dominates hierarchy (403) on deletion."""
    user_repo.get_user_by_cedula.return_value = None
    actor = make_user(role=UserRole.tourist)

    with pytest.raises(NotFoundError):
        await user_service.delete_user_account(target_cedula="0000000000", current_user=actor)

    user_repo.soft_delete_user.assert_not_awaited()


async def test_update_missing_target_raises_not_found_before_authorization(
    user_repo, user_service, make_user
):
    """Order invariant: existence (404) dominates hierarchy (403) on updates."""
    user_repo.get_user_by_cedula.return_value = None
    actor = make_user(role=UserRole.tourist)

    with pytest.raises(NotFoundError):
        await user_service.update_user_account(
            target_cedula="0000000000",
            update_data=UserUpdate(first_name="Hacked"),
            current_user=actor,
        )

    user_repo.save_user.assert_not_awaited()


async def test_recover_missing_target_raises_not_found(user_repo, user_service, make_user):
    """Order invariant: existence (404) dominates hierarchy on recovery."""
    user_repo.get_user_by_cedula.return_value = None

    with pytest.raises(NotFoundError):
        await user_service.recover_user_account(
            target_cedula="0000000000",
            current_user=make_user(role=UserRole.superadmin),
        )


async def test_recover_active_target_raises_not_found(user_repo, user_service, make_user):
    """Edge case: an account outside the recycle bin is indistinguishable from a missing one."""
    user_repo.get_user_by_cedula.return_value = make_user(deleted_at=None)

    with pytest.raises(NotFoundError):
        await user_service.recover_user_account(
            target_cedula="0000000000",
            current_user=make_user(role=UserRole.superadmin),
        )


async def test_delete_returns_the_soft_deleted_account(user_repo, user_service, make_user):
    """Happy path: the service returns the deleted account, whose email the router words."""
    target = make_user(role=UserRole.tourist)
    user_repo.get_user_by_cedula.return_value = target
    actor = make_user(role=UserRole.admin)

    result = await user_service.delete_user_account(target_cedula=target.cedula, current_user=actor)

    assert result is target
    user_repo.soft_delete_user.assert_awaited_once_with(target.cedula)


async def test_recover_returns_the_recovered_account(user_repo, user_service, make_user):
    """Happy path: the service returns the recovered account, inactive and out of the bin."""
    target = make_user(role=UserRole.tourist, is_active=True, deleted_at=datetime.now(UTC))
    user_repo.get_user_by_cedula.return_value = target

    result = await user_service.recover_user_account(
        target_cedula=target.cedula, current_user=make_user(role=UserRole.admin)
    )

    assert result is target
    assert target.deleted_at is None
    assert target.is_active is False
    user_repo.save_user.assert_awaited_once_with(target)


# ==========================================
# AUTHENTICATION
# ==========================================


async def test_authenticate_active_user_returns_bearer_token(user_repo, user_service, make_user):
    """Happy path: valid credentials issue a signed bearer token with the user claims."""
    user = make_user(password_hash=get_password_hash("correctPassword1"), is_active=True)
    user_repo.get_non_deleted_user_by_email.return_value = user

    result = await user_service.authenticate_user(
        UserLogin(email=user.email, password="correctPassword1")
    )

    assert result.token_type == "bearer"
    settings = get_settings()
    claims = jwt.decode(
        result.access_token, settings.jwt_secret_key, algorithms=[settings.algorithm]
    )
    assert claims["sub"] == user.email
    assert claims["role"] == user.role.value
    assert claims["scope"] == "access"


async def test_authenticate_unknown_email_raises_invalid_credentials(user_repo, user_service):
    """Unhappy path: an unknown email raises the 401 domain error."""
    user_repo.get_non_deleted_user_by_email.return_value = None

    with pytest.raises(InvalidCredentialsError):
        await user_service.authenticate_user(
            UserLogin(email="ghost@example.com", password="wrongPassword1")
        )


async def test_authenticate_wrong_password_raises_invalid_credentials(
    user_repo, user_service, make_user
):
    """Unhappy path: an existing user with a mismatched password maps to the same error."""
    user = make_user(password_hash=get_password_hash("correctPassword1"), is_active=True)
    user_repo.get_non_deleted_user_by_email.return_value = user

    with pytest.raises(InvalidCredentialsError):
        await user_service.authenticate_user(UserLogin(email=user.email, password="wrongPassword1"))


async def test_authenticate_inactive_account_raises_account_not_active(
    user_repo, user_service, make_user
):
    """Unhappy path: correct credentials on a pending-verification account yield 403 semantics."""
    user = make_user(password_hash=get_password_hash("correctPassword1"), is_active=False)
    user_repo.get_non_deleted_user_by_email.return_value = user

    with pytest.raises(AccountNotActiveError):
        await user_service.authenticate_user(
            UserLogin(email=user.email, password="correctPassword1")
        )


async def test_the_loop_attends_while_the_login_compares_the_password(
    user_repo, user_service, make_user
):
    """The comparison runs off the event loop, so the server keeps answering (ADR-0045)."""
    user = make_user()
    user_repo.get_non_deleted_user_by_email.return_value = user
    probe = LoopProbe(result=True)

    with patch(
        "app.services.user_service.verify_password", autospec=True, side_effect=probe.compute
    ):
        result, _ = await asyncio.gather(
            user_service.authenticate_user(UserLogin(email=user.email, password="anyPassword1")),
            probe.attend(),
        )

    assert probe.attended == [True]
    assert result.token_type == "bearer"


@pytest.mark.parametrize("account_exists", [True, False])
async def test_the_login_compares_with_no_transaction_open(
    db_session, session_service, persist_user, account_exists
):
    """The login gives its connection back before comparing, with an account or without one."""
    user = await persist_user()
    email = user.email if account_exists else "ghost@example.com"
    open_transactions: list[bool] = []

    def compare(_plain_password: str, _hashed_password: str) -> bool:
        open_transactions.append(db_session.in_transaction())
        return False

    with (
        patch("app.services.user_service.verify_password", autospec=True, side_effect=compare),
        pytest.raises(InvalidCredentialsError),
    ):
        await session_service.authenticate_user(UserLogin(email=email, password="anyPassword1"))

    assert open_transactions == [False]


@pytest.mark.parametrize("in_recycle_bin", [False, True])
async def test_a_login_without_an_account_compares_against_the_absent_hash(
    session_service, persist_user, in_recycle_bin
):
    """An unknown email and an account in the recycle bin cost one comparison, as a real one."""
    email = "ghost@example.com"
    if in_recycle_bin:
        email = (await persist_user(deleted_at=datetime.now(UTC))).email

    with (
        patch(
            "app.services.user_service.verify_password", autospec=True, return_value=False
        ) as compare,
        pytest.raises(InvalidCredentialsError),
    ):
        await session_service.authenticate_user(UserLogin(email=email, password="sentPassword1"))

    compare.assert_called_once_with("sentPassword1", ABSENT_ACCOUNT_HASH)


def test_the_absent_hash_costs_as_much_as_a_new_one():
    """Same algorithm and cost as get_password_hash today: if the cost changes, this fails."""
    _, algorithm, cost, _ = get_password_hash("anyPassword1").split("$")

    assert ABSENT_ACCOUNT_HASH.split("$")[1:3] == [algorithm, cost]
    assert verify_password("anyPassword1", ABSENT_ACCOUNT_HASH) is False


async def test_without_an_account_nobody_enters_even_if_the_comparison_matches(
    user_repo, user_service
):
    """The absent hash never lets anyone in, whatever the comparison says."""
    user_repo.get_non_deleted_user_by_email.return_value = None

    with (
        patch("app.services.user_service.verify_password", autospec=True, return_value=True),
        pytest.raises(InvalidCredentialsError),
    ):
        await user_service.authenticate_user(
            UserLogin(email="ghost@example.com", password="anyPassword1")
        )


async def test_a_wrong_password_and_an_unknown_email_get_the_same_answer(client, persist_user):
    """Over HTTP nothing in the answer tells which emails have an account (HU-02)."""
    user = await persist_user(password_hash=get_password_hash("correctPassword1"))

    wrong_password = await client.post(
        "/usuarios/login", json={"email": user.email, "password": "wrongPassword1"}
    )
    unknown_email = await client.post(
        "/usuarios/login", json={"email": "ghost@example.com", "password": "wrongPassword1"}
    )

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert set(wrong_password.json()) == {"detail"}
    assert wrong_password.json() == unknown_email.json()
    assert wrong_password.headers["www-authenticate"] == "Bearer"
    assert unknown_email.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    ("password", "expected_status"), [("wrongPassword1", 401), ("correctPassword1", 403)]
)
async def test_an_inactive_account_is_told_so_only_with_its_password(
    client, persist_user, password, expected_status
):
    """Whoever does not know the password never learns that the account is inactive."""
    user = await persist_user(password_hash=get_password_hash("correctPassword1"), is_active=False)

    response = await client.post(
        "/usuarios/login", json={"email": user.email, "password": password}
    )

    assert response.status_code == expected_status
    assert set(response.json()) == {"detail"}


async def test_the_token_of_a_login_opens_the_profile(client, persist_user):
    """The whole path works: the token a login returns identifies its account."""
    user = await persist_user(password_hash=get_password_hash("correctPassword1"))

    login = await client.post(
        "/usuarios/login", json={"email": user.email, "password": "correctPassword1"}
    )
    assert login.status_code == 200
    profile = await client.get(
        "/usuarios/mi-perfil", headers={"Authorization": f"Bearer {login.json()['access_token']}"}
    )

    assert profile.status_code == 200
    assert profile.json()["cedula"] == user.cedula


# ==========================================
# EMAIL VERIFICATION
# ==========================================

VERIFIED_AT = datetime(2026, 11, 19, 12, 0, tzinfo=UTC)


async def test_verify_email_activates_account(user_repo, audit_service, user_service, make_user):
    """Happy path: a first use fills the mark, activates the account and audits only is_active."""
    user = make_user(email="turista@example.com", is_active=False)
    user_repo.get_non_deleted_user_by_email.return_value = user
    before = datetime.now(UTC)

    result = await user_service.verify_email_account(
        create_verification_token("turista@example.com")
    )

    assert result is True
    assert user.is_active is True
    verified_at = user.email_verified_at
    assert verified_at is not None
    assert before <= verified_at <= datetime.now(UTC)
    user_repo.get_non_deleted_user_by_email.assert_awaited_once_with("turista@example.com")
    user_repo.save_user.assert_awaited_once_with(user)
    audit_service.log_transaction.assert_awaited_once_with(
        entity_name="User",
        entity_id=user.cedula,
        action=AuditAction.UPDATE,
        performed_by=user.cedula,
        changes={"is_active": {"old": False, "new": True}},
    )


async def test_verify_email_on_active_account_fills_the_mark_without_audit(
    user_repo, audit_service, user_service, make_user
):
    """Edge case: an account an admin activated gets its mark and no audit row (ADR-0022)."""
    user = make_user(email="turista@example.com", is_active=True)
    user_repo.get_non_deleted_user_by_email.return_value = user

    result = await user_service.verify_email_account(
        create_verification_token("turista@example.com")
    )

    assert result is True
    assert user.is_active is True
    assert user.email_verified_at is not None
    user_repo.get_non_deleted_user_by_email.assert_awaited_once_with("turista@example.com")
    user_repo.save_user.assert_awaited_once_with(user)
    audit_service.log_transaction.assert_not_awaited()


async def test_verify_email_with_the_mark_filled_changes_nothing(
    user_repo, audit_service, user_service, make_user
):
    """Unhappy path: a used link does not undo a deactivation by an admin (ADR-0022)."""
    user = make_user(email="turista@example.com", is_active=False, email_verified_at=VERIFIED_AT)
    user_repo.get_non_deleted_user_by_email.return_value = user

    result = await user_service.verify_email_account(
        create_verification_token("turista@example.com")
    )

    assert result is False
    assert user.is_active is False
    assert user.email_verified_at == VERIFIED_AT
    user_repo.save_user.assert_not_awaited()
    audit_service.log_transaction.assert_not_awaited()


async def test_verify_email_second_use_reports_the_email_as_already_verified(
    user_repo, audit_service, user_service, make_user
):
    """Edge case: a second use succeeds, writes nothing more and reports no new verification."""
    user = make_user(email="turista@example.com", is_active=False)
    user_repo.get_non_deleted_user_by_email.return_value = user
    token = create_verification_token("turista@example.com")

    first = await user_service.verify_email_account(token)
    second = await user_service.verify_email_account(token)

    assert first is True
    assert second is False
    user_repo.save_user.assert_awaited_once_with(user)
    audit_service.log_transaction.assert_awaited_once()


async def test_verify_email_corrupt_token_raises_invalid_verification_token(
    user_repo, user_service
):
    """Unhappy path: a corrupt token is rejected before any activation attempt."""
    with pytest.raises(InvalidVerificationTokenError):
        await user_service.verify_email_account("not-a-jwt")

    user_repo.get_non_deleted_user_by_email.assert_not_awaited()


async def test_verify_email_expired_token_raises_invalid_verification_token(
    user_repo, user_service, sign_claims
):
    """Unhappy path: an expired verification token is rejected before any activation attempt."""
    expired_token = sign_claims(
        {"sub": "turista@example.com", "scope": EMAIL_VERIFICATION_SCOPE},
        expires_delta=timedelta(minutes=-1),
    )

    with pytest.raises(InvalidVerificationTokenError) as exc_info:
        await user_service.verify_email_account(expired_token)

    assert type(exc_info.value.__cause__) is jwt.ExpiredSignatureError
    user_repo.get_non_deleted_user_by_email.assert_not_awaited()


async def test_verify_email_wrong_scope_raises_invalid_verification_token(
    user_repo, user_service, make_user, make_token
):
    """Edge case: an access token, valid in every other way, is not a verification link."""
    wrong_scope_token = make_token(make_user(email="turista@example.com"))

    with pytest.raises(InvalidVerificationTokenError):
        await user_service.verify_email_account(wrong_scope_token)

    user_repo.get_non_deleted_user_by_email.assert_not_awaited()


async def test_verify_email_rejects_access_token_whose_data_names_the_verification_scope(
    user_repo, user_service
):
    """Edge case: create_access_token replaces a scope in its data, so no caller forges a link."""
    forged_token = create_access_token(
        data={"sub": "turista@example.com", "scope": EMAIL_VERIFICATION_SCOPE}
    )

    with pytest.raises(InvalidVerificationTokenError):
        await user_service.verify_email_account(forged_token)

    user_repo.get_non_deleted_user_by_email.assert_not_awaited()


async def test_verify_email_missing_user_raises_not_found(user_repo, audit_service, user_service):
    """Unhappy path: a valid token with no non-deleted account behind it is the 404 error."""
    user_repo.get_non_deleted_user_by_email.return_value = None

    with pytest.raises(NotFoundError):
        await user_service.verify_email_account(create_verification_token("ghost@example.com"))

    user_repo.get_non_deleted_user_by_email.assert_awaited_once_with("ghost@example.com")
    user_repo.save_user.assert_not_awaited()
    audit_service.log_transaction.assert_not_awaited()


# ==========================================
# VERIFICATION LINK RESEND (BE-64)
# ==========================================

RESEND_INTERVAL = timedelta(seconds=60)  # root conftest.py


async def test_resend_issues_a_link_to_the_account_due_one(
    user_repo, audit_service, user_service, make_user
):
    """Happy path: the account the query finds gets a new token and its send is stamped."""
    user = make_user(email="turista@example.com", is_active=False)
    user_repo.get_tourist_due_a_verification_link.return_value = user
    before = datetime.now(UTC)

    result = await user_service.resend_verification_link("turista@example.com")

    assert result is not None
    assert result.user is user
    settings = get_settings()
    claims = jwt.decode(
        result.verification_token, settings.jwt_secret_key, algorithms=[settings.algorithm]
    )
    assert (claims["sub"], claims["scope"]) == ("turista@example.com", EMAIL_VERIFICATION_SCOPE)
    sent_at = user.verification_sent_at
    assert sent_at is not None
    assert before <= sent_at <= datetime.now(UTC)
    assert user.is_active is False
    user_repo.get_tourist_due_a_verification_link.assert_awaited_once_with(
        "turista@example.com", sent_before=sent_at - RESEND_INTERVAL
    )
    user_repo.save_user.assert_awaited_once_with(user)
    audit_service.log_transaction.assert_not_awaited()


async def test_resend_with_no_account_due_writes_nothing(user_repo, audit_service, user_service):
    """Unhappy path: no account due a link, so no token, no write and no audit row."""
    user_repo.get_tourist_due_a_verification_link.return_value = None

    result = await user_service.resend_verification_link("nadie@example.com")

    assert result is None
    user_repo.get_tourist_due_a_verification_link.assert_awaited_once()
    assert user_repo.get_tourist_due_a_verification_link.call_args.args == ("nadie@example.com",)
    user_repo.save_user.assert_not_awaited()
    audit_service.log_transaction.assert_not_awaited()


async def test_resend_interval_comes_from_the_settings(
    user_repo, user_service, monkeypatch: pytest.MonkeyPatch
):
    """Edge case: the cutoff is now minus the configured interval, not a fixed minute."""
    monkeypatch.setattr(get_settings(), "verification_resend_interval_seconds", 300)
    user_repo.get_tourist_due_a_verification_link.return_value = None
    before = datetime.now(UTC)

    await user_service.resend_verification_link("turista@example.com")

    sent_before = user_repo.get_tourist_due_a_verification_link.call_args.kwargs["sent_before"]
    interval = timedelta(seconds=300)
    assert before - interval <= sent_before <= datetime.now(UTC) - interval


async def test_resend_save_failure_propagates_without_a_link(
    user_repo, audit_service, user_service, make_user
):
    """Unhappy path: if the send time cannot be saved, the error surfaces and no link leaves."""
    user_repo.get_tourist_due_a_verification_link.return_value = make_user(is_active=False)
    user_repo.save_user.side_effect = OperationalError("UPDATE users", {}, Exception("db down"))

    with pytest.raises(OperationalError):
        await user_service.resend_verification_link("turista@example.com")

    audit_service.log_transaction.assert_not_awaited()


# ==========================================
# ADMINISTRATIVE PROVISIONING
# ==========================================


async def test_create_administrative_account_provisions_admin(
    user_repo, audit_service, user_service, make_user
):
    """Happy path: a superadmin provisions an admin account in a single persistence call."""
    user_repo.get_user_by_email_or_cedula.return_value = None
    user_repo.create_user.side_effect = lambda user: user
    actor = make_user(role=UserRole.superadmin)

    result = await user_service.create_administrative_account(_admin_payload(), actor)

    created_user = user_repo.create_user.call_args.args[0]
    assert result is created_user
    assert created_user.role == UserRole.admin
    assert created_user.cedula == "5555555555"
    assert created_user.is_active is True
    user_repo.get_user_by_email_or_cedula.assert_awaited_once_with(
        email="newadmin@test.com", cedula="5555555555"
    )
    user_repo.create_user.assert_awaited_once_with(created_user)
    audit_service.log_transaction.assert_awaited_once_with(
        entity_name="User",
        entity_id="5555555555",
        action=AuditAction.CREATE,
        performed_by=actor.cedula,
        changes={"role": "admin"},
    )


async def test_create_administrative_account_duplicate_raises_already_exists(
    user_repo, user_service, make_user
):
    """Unhappy path: an existing email/cedula aborts provisioning before persistence."""
    user_repo.get_user_by_email_or_cedula.return_value = make_user()

    with pytest.raises(AlreadyExistsError):
        await user_service.create_administrative_account(
            _admin_payload(), make_user(role=UserRole.superadmin)
        )

    user_repo.get_user_by_email_or_cedula.assert_awaited_once_with(
        email="newadmin@test.com", cedula="5555555555"
    )
    user_repo.create_user.assert_not_awaited()


async def test_create_administrative_account_lookup_failure_writes_nothing(
    user_repo, audit_service, user_service, make_user
):
    """Unhappy path: a failing duplicate lookup aborts before the audit entry and the insert."""
    user_repo.get_user_by_email_or_cedula.side_effect = SQLAlchemyError("database unavailable")

    with pytest.raises(SQLAlchemyError):
        await user_service.create_administrative_account(
            _admin_payload(), make_user(role=UserRole.superadmin)
        )

    user_repo.get_user_by_email_or_cedula.assert_awaited_once_with(
        email="newadmin@test.com", cedula="5555555555"
    )
    audit_service.log_transaction.assert_not_awaited()
    user_repo.create_user.assert_not_awaited()


@pytest.mark.parametrize(
    "error",
    [
        pytest.param(
            IntegrityError("INSERT INTO users", {}, Exception("UNIQUE constraint failed")),
            id="race-on-unique-index",
        ),
        pytest.param(
            OperationalError("INSERT INTO users", {}, Exception("database is locked")),
            id="database-failure",
        ),
    ],
)
async def test_create_administrative_account_insert_failure_writes_no_audit_row(
    user_repo, audit_service, user_service, make_user, error
):
    """Unhappy path: a failed insert leaves no CREATE row behind (ADR-0021).

    The race on the unique indexes (409) and a database failure (500) are not reproducible
    over HTTP without replacing the repository, so the double raises them here.
    """
    user_repo.get_user_by_email_or_cedula.return_value = None
    user_repo.create_user.side_effect = error

    with pytest.raises(type(error)):
        await user_service.create_administrative_account(
            _admin_payload(), make_user(role=UserRole.superadmin)
        )

    created_user = user_repo.create_user.call_args.args[0]
    assert created_user.cedula == "5555555555"
    user_repo.create_user.assert_awaited_once_with(created_user)
    audit_service.log_transaction.assert_not_awaited()


# ==========================================
# CREATING AN ACCOUNT: OFF THE LOOP AND WITH NO CONNECTION TAKEN (BE-102, ADR-0045)
# ==========================================


async def _register(service: UserService, _actor: User) -> User:
    """Creates an account as the public registration does."""
    return (await service.register_tourist(_tourist_payload())).user


async def _provision(service: UserService, actor: User) -> User:
    """Creates an account as a superadmin does."""
    return await service.create_administrative_account(_admin_payload(), actor)


BOTH_WAYS = pytest.mark.parametrize(
    "create_account", [_register, _provision], ids=["registration", "by-a-superadmin"]
)


@BOTH_WAYS
async def test_the_loop_attends_while_creating_an_account_computes_the_password(
    user_repo, user_service, make_user, create_account
):
    """The hash is computed off the event loop, so the server keeps answering."""
    user_repo.get_user_by_email_or_cedula.return_value = None
    user_repo.create_user.side_effect = lambda user: user
    probe = LoopProbe(result="computed-hash")

    with patch(
        "app.services.user_service.get_password_hash", autospec=True, side_effect=probe.compute
    ) as compute:
        created, _ = await asyncio.gather(
            create_account(user_service, make_user(role=UserRole.superadmin)), probe.attend()
        )

    assert probe.attended == [True]
    compute.assert_called_once()
    assert created.password_hash == "computed-hash"


@BOTH_WAYS
async def test_creating_an_account_computes_before_its_first_query_with_no_transaction_open(
    db_session, session_service, persist_user, create_account
):
    """No connection is held while computing, and the duplicate is looked up only afterwards.

    The superadmin's guard reads their account on the same session, so that way starts with a
    transaction open; the registration is public and starts with none.
    """
    superadmin = await persist_user(role=UserRole.superadmin)
    await db_session.commit()
    if create_account is _provision:
        await UserRepository(db_session).get_non_deleted_user_by_email(superadmin.email)
    assert db_session.in_transaction() is (create_account is _provision)
    steps: list[tuple[str, bool]] = []
    look_up = UserRepository.get_user_by_email_or_cedula

    def compute(_password: str) -> str:
        steps.append(("compute", db_session.in_transaction()))
        return "computed-hash"

    async def spy_look_up(repo: UserRepository, email: str, cedula: str) -> User | None:
        found = await look_up(repo, email=email, cedula=cedula)
        steps.append(("look up", db_session.in_transaction()))
        return found

    with (
        patch("app.services.user_service.get_password_hash", autospec=True, side_effect=compute),
        patch.object(
            UserRepository, "get_user_by_email_or_cedula", autospec=True, side_effect=spy_look_up
        ),
    ):
        created = await create_account(session_service, superadmin)

    assert steps == [("compute", False), ("look up", True)]
    await db_session.refresh(created)
    assert created.password_hash == "computed-hash"


@pytest.mark.parametrize(
    ("outdated", "error"),
    [
        ("accepted_terms_version", TermsVersionNotCurrentError),
        ("accepted_privacy_policy_version", PrivacyPolicyVersionNotCurrentError),
    ],
)
async def test_an_outdated_version_is_refused_without_computing_a_password(
    user_service, outdated, error
):
    """An acceptance that is not the current one costs no computation."""
    with (
        patch("app.services.user_service.get_password_hash", autospec=True) as compute,
        pytest.raises(error),
    ):
        await user_service.register_tourist(_tourist_payload(**{outdated: "old"}))

    compute.assert_not_called()


# ==========================================
# THE THREAD RESERVED FOR PASSWORDS (BE-102, ADR-0045)
# ==========================================


async def test_passwords_asked_for_at_once_are_never_computed_at_once(
    user_repo, user_service, make_user
):
    """A login and both ways of creating an account share one thread, and all of them finish."""
    user = make_user()
    user_repo.get_non_deleted_user_by_email.return_value = user
    user_repo.get_user_by_email_or_cedula.return_value = None
    user_repo.create_user.side_effect = lambda new_user: new_user
    probe = MeetingProbe()

    with (
        patch(
            "app.services.user_service.verify_password",
            autospec=True,
            side_effect=lambda *_args: probe.compute(True),
        ),
        patch(
            "app.services.user_service.get_password_hash",
            autospec=True,
            side_effect=lambda *_args: probe.compute("computed-hash"),
        ),
    ):
        token, registered, provisioned = await asyncio.gather(
            user_service.authenticate_user(UserLogin(email=user.email, password="anyPassword1")),
            _register(user_service, user),
            _provision(user_service, make_user(role=UserRole.superadmin)),
        )

    assert probe.met == [False, False, False]
    assert token.token_type == "bearer"
    assert registered.password_hash == provisioned.password_hash == "computed-hash"


async def test_a_login_does_not_wait_behind_the_default_executor(
    user_repo, user_service, make_user
):
    """The password is computed even if the loop's own threads are all taken."""
    user = make_user()
    user_repo.get_non_deleted_user_by_email.return_value = user
    loop = asyncio.get_running_loop()
    loop.set_default_executor(ThreadPoolExecutor(max_workers=1))
    release = threading.Event()
    occupant = loop.run_in_executor(None, release.wait)

    try:
        with patch("app.services.user_service.verify_password", autospec=True, return_value=True):
            async with asyncio.timeout(3):
                result = await user_service.authenticate_user(
                    UserLogin(email=user.email, password="anyPassword1")
                )
        assert not occupant.done()
    finally:
        release.set()
        await occupant

    assert result.token_type == "bearer"


# ==========================================
# INTEGRATION (real HTTP stack)
# ==========================================


async def test_login_invalid_credentials_returns_401_with_bearer_challenge(client):
    """The 401 domain error surfaces through the HTTP stack with the Bearer challenge."""
    response = await client.post(
        "/usuarios/login",
        json={"email": "ghost@example.com", "password": "wrongPassword1"},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert "detail" in response.json()
