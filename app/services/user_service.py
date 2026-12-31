import hmac
from datetime import UTC, datetime, timedelta
from typing import Any, NamedTuple

import jwt

from app.core.config import get_settings
from app.core.exceptions import (
    AccountNotActiveError,
    AlreadyExistsError,
    InvalidCredentialsError,
    InvalidPasswordResetTokenError,
    InvalidVerificationTokenError,
    NotFoundError,
    PrivacyPolicyVersionNotCurrentError,
    TermsVersionNotCurrentError,
)
from app.core.password_thread import run_in_password_thread
from app.core.privacy_policy import CURRENT_PRIVACY_POLICY
from app.core.security import (
    EMAIL_VERIFICATION_SCOPE,
    PASSWORD_MARK_CLAIM,
    PASSWORD_RESET_SCOPE,
    create_access_token,
    create_password_reset_token,
    create_verification_token,
    get_password_hash,
    password_mark,
    verify_password,
)
from app.core.terms import CURRENT_TERMS
from app.models.audit import AuditAction
from app.models.user import User, UserRole
from app.repositories.unit_of_work import UnitOfWork
from app.repositories.user_repository import UserRepository
from app.schemas.token import TokenResponse
from app.schemas.user import (
    TouristRegistration,
    UserCreateByAdmin,
    UserDirectoryQuery,
    UserLogin,
    UserUpdate,
)
from app.services.audit_service import AuditService, changed_fields
from app.services.user_access_policy import UserAccessPolicy

# What the login compares against when the email has no account, so that it takes as long as with
# one (ADR-0045). It is not a secret: it is the hash of a random text nobody kept, and the login
# fails without an account whatever the comparison says. Its cost has to be the one
# get_password_hash uses, and a test fails if they stop matching.
ABSENT_ACCOUNT_HASH = "$2b$12$4/4etyrDlDjdevFpph6Ri.ddz/sOoRsmLdJDGDV6xrDs72GnGgYY."

# One text for an expired, a used and a false link, so it does not tell whether the account exists
# (ADR-0048).
_INVALID_PASSWORD_RESET_LINK = (
    "Este enlace para cambiar la contraseña no sirve: venció, ya se usó o no es válido. "
    "Pida uno nuevo."
)


class RegistrationResult(NamedTuple):
    """Outcome of the tourist registration pipeline.

    Bundles the persisted account with its email-verification token so
    the transport layer decides when and how to dispatch the activation email,
    while the service keeps owning the token generation business rule.

    Attributes:
        user (User): The newly persisted, still-inactive account.
        verification_token (str): The signed email-verification JWT.
    """

    user: User
    verification_token: str


class VerificationResend(NamedTuple):
    """A new email-verification link for an account that still waits for one (BE-64).

    The service picks the account and signs the token; the transport layer schedules the
    email, as it does after a registration.

    Attributes:
        user (User): The tourist the link is for.
        verification_token (str): The signed email-verification JWT.
    """

    user: User
    verification_token: str


class PasswordResetLink(NamedTuple):
    """A link to replace a forgotten password, for an account that may receive one (BE-110).

    The service picks the account and signs the token; the transport layer schedules the
    email, as it does with the verification link.

    Attributes:
        user (User): The account the link is for.
        reset_token (str): The signed password-reset JWT.
    """

    user: User
    reset_token: str


class AccountUpdate(NamedTuple):
    """An updated account and, when its new email has to be verified, the link for it (BE-108).

    The service decides whether a link is due and signs the token; the transport layer
    schedules the email, as it does after a registration.

    Attributes:
        user (User): The account as it was stored.
        verification_token (str | None): The signed email-verification JWT for the new email,
            or None when no link is due.
    """

    user: User
    verification_token: str | None


class UserService:
    """Encapsulates the business rules, validations and operational logic of the User entity."""

    def __init__(
        self,
        user_repo: UserRepository,
        audit_service: AuditService,
        user_access_policy: UserAccessPolicy,
        unit_of_work: UnitOfWork,
    ):
        self.user_repo = user_repo
        self.audit_service = audit_service
        self.user_access_policy = user_access_policy
        self.unit_of_work = unit_of_work

    async def register_tourist(self, user_data: TouristRegistration) -> RegistrationResult:
        """Registers a new tourist account and produces its verification token.

        The email dispatch is deliberately excluded: scheduling work belongs
        to the transport layer (the router's BackgroundTasks), while the
        service decides what to send (the token) and persists the account.
        Registration counts as the first link sent: it stamps verification_sent_at, so a
        resend waits the configured interval (ADR-0023).
        The accepted versions of the terms and of the personal data policy have to be the
        current ones, and each is stored with the server's time in the same INSERT as the
        account. Sending the policy version is the consent, so data_consent is stored true.
        The CREATE audit row carries the two versions and nothing else of the account
        (ADR-0037, ADR-0040).
        The order matters (ADR-0045). The password is computed in the thread reserved for
        passwords, because bcrypt would hold the event loop, and before the first query, so no
        connection is taken meanwhile. The connection is given back after the last write, so it
        is not held while the email goes out: a new write goes before that.

        Args:
            user_data (TouristRegistration): Validated payload describing the new account.

        Returns:
            RegistrationResult: The persisted inactive account plus its
                email-verification token.

        Raises:
            TermsVersionNotCurrentError: When the accepted version of the terms is not the
                current one, also if the one of the policy is not either.
            PrivacyPolicyVersionNotCurrentError: When only the accepted version of the policy
                is not the current one.
            AlreadyExistsError: When the email or cedula is already registered.
        """
        if user_data.accepted_terms_version != CURRENT_TERMS.version:
            raise TermsVersionNotCurrentError(
                "Los términos y condiciones que aceptó no son los vigentes. "
                "Léalos de nuevo y acéptelos para crear su cuenta."
            )
        if user_data.accepted_privacy_policy_version != CURRENT_PRIVACY_POLICY.version:
            raise PrivacyPolicyVersionNotCurrentError(
                "La política de tratamiento de datos personales que aceptó no es la vigente. "
                "Léala de nuevo y acéptela para crear su cuenta."
            )

        password_hash = await run_in_password_thread(get_password_hash, user_data.password)

        existing_user = await self.user_repo.get_user_by_email_or_cedula(
            email=user_data.email, cedula=user_data.cedula
        )
        if existing_user:
            raise AlreadyExistsError("Este usuario ya se encuentra registrado.")

        now = datetime.now(UTC)
        new_user = User(
            cedula=user_data.cedula,
            email=user_data.email,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone=user_data.phone,
            password_hash=password_hash,
            role=UserRole.tourist,
            data_consent=True,
            is_active=False,
            verification_sent_at=now,
            terms_accepted_at=now,
            accepted_terms_version=user_data.accepted_terms_version,
            privacy_policy_accepted_at=now,
            accepted_privacy_policy_version=user_data.accepted_privacy_policy_version,
        )

        # 1. Persist the inactive user
        saved_user = await self.user_repo.create_user(new_user)

        # 2.  Log Registry (registration)
        await self.audit_service.log_transaction(
            entity_name="User",
            entity_id=saved_user.cedula,
            action=AuditAction.CREATE,
            performed_by=saved_user.cedula,
            changes={
                "accepted_terms_version": saved_user.accepted_terms_version,
                "accepted_privacy_policy_version": saved_user.accepted_privacy_policy_version,
            },
        )
        await self.unit_of_work.release_connection()

        # 3. Generate the verification token (the transport decides when it is emailed)
        token = create_verification_token(saved_user.email)

        return RegistrationResult(user=saved_user, verification_token=token)

    async def verify_email_account(self, token: str) -> bool:
        """Decodes the verification token and verifies the account's email, once.

        The link has one effect per account, not per token: the token is never stored and
        the email_verified_at mark decides. With the mark empty, the link fills it and
        activates the account if it is inactive, whatever happened in between: an account
        that never used its link finishes its registration, also after a recovery. With
        the mark filled, the link changes nothing, so it never undoes a deactivation by an
        admin (ADR-0022). An admin who changes the email of a tourist empties the mark, so the
        link sent to the new address has its effect (ADR-0048).
        The activation is audited as the same UPDATE of is_active an admin would write,
        with the account as its own author. The mark is not audited, so filling it on an
        account already active writes no row; a soft-deleted account is never reached
        (ADR-0021).

        Args:
            token (str): Email-verification JWT issued during registration.

        Returns:
            bool: True when this link verified the email; False when it was already
                verified and nothing changed. The router words each case (ADR-0024).

        Raises:
            InvalidVerificationTokenError: Token corrupted, expired or
                carrying an unexpected scope.
            NotFoundError: No non-deleted account matches the token subject.
        """
        settings = get_settings()
        try:
            payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.algorithm])
        except jwt.ExpiredSignatureError as err:
            raise InvalidVerificationTokenError(
                "El enlace de verificación ha expirado. Por favor solicite uno nuevo."
            ) from err
        except jwt.InvalidTokenError as err:
            raise InvalidVerificationTokenError(
                "Token de verificación inválido o corrupto."
            ) from err

        email: str | None = payload.get("sub")
        scope: str | None = payload.get("scope")

        if email is None or scope != EMAIL_VERIFICATION_SCOPE:
            raise InvalidVerificationTokenError("Token de verificación inválido.")

        user = await self.user_repo.get_non_deleted_user_by_email(email)

        if user is None:
            raise NotFoundError("Usuario no encontrado.")

        if user.email_verified_at is not None:
            return False

        changes = changed_fields(user, {"is_active": True})
        user.email_verified_at = datetime.now(UTC)
        user.is_active = True
        await self.user_repo.save_user(user)
        if changes:
            await self.audit_service.log_transaction(
                entity_name="User",
                entity_id=user.cedula,
                action=AuditAction.UPDATE,
                performed_by=user.cedula,
                changes=changes,
            )

        return True

    async def resend_verification_link(self, email: str) -> VerificationResend | None:
        """Issues a new email-verification link when the account may receive one now.

        Only a non-deleted tourist whose email is not verified yet receives it, active or
        inactive, and only once the resend interval has passed since its last link: the one of
        the registration and the one of an email an admin changed count too (ADR-0048). Any
        other address gets None, and the caller answers the same either way, so the answer does
        not tell whether an account exists (ADR-0023). The send time is operational data:
        stamping it writes no audit row.
        The connection is given back after that write, so it is not held while the email goes
        out (ADR-0045): a new write goes before that.

        Args:
            email (str): Lowercased address the link is asked for.

        Returns:
            VerificationResend | None: The account and its new token, or None when no link
                is due.
        """
        now = datetime.now(UTC)
        interval = timedelta(seconds=get_settings().verification_resend_interval_seconds)
        user = await self.user_repo.get_tourist_due_a_verification_link(
            email, sent_before=now - interval
        )
        if user is None:
            return None

        user.verification_sent_at = now
        await self.user_repo.save_user(user)
        await self.unit_of_work.release_connection()
        return VerificationResend(
            user=user, verification_token=create_verification_token(user.email)
        )

    async def authenticate_user(self, credentials: UserLogin) -> TokenResponse:
        """Authenticates credentials and issues an access token.

        The order matters (ADR-0045). It reads the account, gives the connection back and only
        then compares the password, in the thread reserved for passwords: bcrypt takes about
        0.25 s, and inside the event loop nobody else would be answered meanwhile. The thread
        alone would move that wait to the connection pool.
        An email with no account, or with one in the recycle bin, goes through the same
        comparison against ABSENT_ACCOUNT_HASH, so the time does not tell which emails exist,
        and it always fails. That an account is inactive is told only to whoever knows its
        password.
        The token carries the mark of the hash it compared, not of one read again: if the password
        changes meanwhile, the token does not work (ADR-0048).

        Args:
            credentials (UserLogin): Validated email/password payload.

        Returns:
            TokenResponse: Signed bearer token granting access.

        Raises:
            InvalidCredentialsError: Unknown email or password mismatch.
            AccountNotActiveError: Account pending email verification.
        """
        user = await self.user_repo.get_non_deleted_user_by_email(credentials.email)
        password_hash = user.password_hash if user else ABSENT_ACCOUNT_HASH

        await self.unit_of_work.release_connection()
        password_matches = await run_in_password_thread(
            verify_password, credentials.password, password_hash
        )

        if not user or not password_matches:
            raise InvalidCredentialsError("Revise su correo y contraseña")

        if not user.is_active:
            raise AccountNotActiveError("Debe verificar su cuenta. Revise su correo electrónico.")

        token_payload = {
            "sub": user.email,
            "role": user.role.value,
            PASSWORD_MARK_CLAIM: password_mark(password_hash, get_settings().jwt_secret_key),
        }

        generated_token = create_access_token(data=token_payload)
        return TokenResponse(access_token=generated_token, token_type="bearer")

    async def request_password_reset(self, email: str) -> PasswordResetLink | None:
        """Issues a link to replace a forgotten password when the account may receive one now.

        Any account that is not soft-deleted receives it, whatever its role and active or not,
        once the interval has passed since its last link. Any other address gets None, and the
        caller answers the same either way, so the answer does not tell whether an account
        exists (ADR-0048). The send time is operational data: stamping it writes no audit row.
        The connection is given back after that write, so it is not held while the email goes
        out (ADR-0045): a new write goes before that.

        Args:
            email (str): Lowercased address the link is asked for.

        Returns:
            PasswordResetLink | None: The account and its token, or None when no link is due.
        """
        now = datetime.now(UTC)
        interval = timedelta(seconds=get_settings().password_reset_interval_seconds)
        user = await self.user_repo.get_user_due_a_password_reset_link(
            email, sent_before=now - interval
        )
        if user is None:
            return None

        user.password_reset_sent_at = now
        await self.user_repo.save_user(user)
        await self.unit_of_work.release_connection()
        return PasswordResetLink(
            user=user, reset_token=create_password_reset_token(user.email, user.password_hash)
        )

    async def reset_password(self, token: str, new_password: str) -> User:
        """Replaces the password of the account a link was issued for, once.

        It changes the password and nothing else: an inactive account stays inactive, and no
        session is opened. The new hash changes the mark, so this link, any other pending one and
        every open session stop working (ADR-0048).
        The order matters (ADR-0045). The link is checked before computing anything, so a false
        one costs no computation. The connection is given back while the password is computed, and
        the account may change meanwhile: the UPDATE asks again for the hash and the email that
        were read, and that the account is not soft-deleted.
        The audit row is stored with the password or not at all. It says that the password
        changed, with the account as its own author, and never carries the password, a hash or
        the token.

        Args:
            token (str): Password-reset JWT, as the link carries it.
            new_password (str): The new password, already validated by the caller.

        Returns:
            User: The account whose password changed, for the caller to send the notice to.

        Raises:
            InvalidPasswordResetTokenError: The link is expired, used, corrupt or of another
                kind, or the account changed or was deleted since it was issued.
        """
        settings = get_settings()
        try:
            payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.algorithm])
        except jwt.InvalidTokenError as err:
            raise InvalidPasswordResetTokenError(_INVALID_PASSWORD_RESET_LINK) from err

        email: str | None = payload.get("sub")
        mark: str = payload.get(PASSWORD_MARK_CLAIM, "")
        if email is None or payload.get("scope") != PASSWORD_RESET_SCOPE:
            raise InvalidPasswordResetTokenError(_INVALID_PASSWORD_RESET_LINK)

        user = await self.user_repo.get_non_deleted_user_by_email(email)
        if user is None or not hmac.compare_digest(
            mark, password_mark(user.password_hash, settings.jwt_secret_key)
        ):
            raise InvalidPasswordResetTokenError(_INVALID_PASSWORD_RESET_LINK)

        await self.unit_of_work.release_connection()
        password_hash = await run_in_password_thread(get_password_hash, new_password)

        if not await self.user_repo.replace_password(user, password_hash):
            raise InvalidPasswordResetTokenError(_INVALID_PASSWORD_RESET_LINK)

        self.audit_service.stage_transaction(
            entity_name="User",
            entity_id=user.cedula,
            action=AuditAction.UPDATE,
            performed_by=user.cedula,
            changes={"password_changed": {"old": False, "new": True}},
        )
        await self.unit_of_work.commit()
        return user

    async def delete_user_account(self, target_cedula: str, current_user: User) -> User:
        """Orchestrates the soft deletion of a user account enforcing hierarchical ABAC.

        Authorization follows a pure hierarchical invariant: the action is
        allowed when the actor deletes their own account or when the actor's
        role rank is strictly greater than the target's role rank. No actor
        other than a tourist deletes their own account (ADR-0017, ADR-0019).

        Args:
            target_cedula (str): The primary identifier of the account to delete.
            current_user (User): The authenticated user attempting the deletion.

        Returns:
            User: The account just soft-deleted; the router words the confirmation (ADR-0024).

        Raises:
            NotFoundError: 404 Not Found if the target doesn't exist.
            AuthorizationError: 403 Forbidden if the hierarchical invariant fails
                or an actor other than a tourist deletes their own account.
        """
        soft_deleted_user = await self.user_repo.get_user_by_cedula(target_cedula)

        # 1. Handle specific 404 before any role evaluation to prevent AttributeError on None
        if not soft_deleted_user:
            raise NotFoundError(
                "El usuario especificado no existe o ya ha sido eliminado del sistema."
            )

        # 2. ABAC Hierarchical Invariant: higher rank OR a tourist's own account; ADR-0019
        self.user_access_policy.assert_can_delete(current_user, soft_deleted_user)

        # 3. Soft-deletion delegated to repository layer
        await self.user_repo.soft_delete_user(target_cedula)

        # 4. Log Registry (soft-deletion)
        await self.audit_service.log_transaction(
            entity_name="User",
            entity_id=target_cedula,
            action=AuditAction.SOFT_DELETE,
            performed_by=current_user.cedula,
        )

        return soft_deleted_user

    async def get_all_registered_users(
        self, current_user: User, query: UserDirectoryQuery
    ) -> list[User]:
        """Retrieves a page of the user directory enforcing hierarchical visibility rules.

        Authorization is enforced at the routing boundary (admin-tier
        dependency); this method only applies data-scoping rules: superadmins
        retrieve every account that is not deleted, while standard admins
        receive tourist accounts only, without their own (ADR-0039).

        Args:
            current_user (User): The authenticated administrator executing the
                query. Used to derive visibility scoping, not for authorization.
            query (UserDirectoryQuery): The search, the role and the page.

        Returns:
            list[User]: The page of non-deleted User ORM entities, newest first.
        """
        return await self._list_accounts(current_user, query, deleted=False)

    async def update_user_account(
        self, target_cedula: str, update_data: UserUpdate, current_user: User
    ) -> AccountUpdate:
        """Executes a partial update on a user entity enforcing hierarchical ABAC.

        Authorization follows the same mathematical dominance rule used by
        account deletion: an actor may edit their own account, while third-party
        updates require the actor's role rank to be strictly greater than the
        target's role rank. Fail-safe invariants additionally block the role key
        for non-superadmins and on any self-update, is_active for tourists,
        is_active set to false on their own account by any other actor
        (ADR-0017, ADR-0019), and another email on their own account by anyone
        but a superadmin (ADR-0048).
        One exception to the rank rule: a superadmin may reactivate another
        superadmin outside the recycle bin, sending is_active true and nothing
        else (ADR-0018).
        Only the fields whose value changes are audited, as old and new values;
        a request that changes nothing writes no audit row (ADR-0021).
        When the email of a tourist changes, the account may have to wait inactive until
        the new one is verified: _must_verify_new_email says when (ADR-0048). Its mark is
        then emptied and the link counts as sent now, whatever is_active the request
        brought; the audit row says what the account ends with, not what was sent. The
        connection is given back after saving, so it is not held while the email goes out
        (ADR-0045).

        Args:
            target_cedula (str): The primary identifier of the account to update.
            update_data (UserUpdate): Pydantic DTO containing the fields to modify.
            current_user (User): The authenticated user attempting the mutation.

        Returns:
            AccountUpdate: The refreshed account, and the token of the link to its new email
                when it has to be verified.

        Raises:
            NotFoundError: 404 Not Found if target doesn't exist.
            AuthorizationError: 403 Forbidden if the hierarchical ABAC invariant or
                any fail-safe field invariant is violated.
        """
        target_user = await self.user_repo.get_user_by_cedula(target_cedula, include_deleted=True)

        if not target_user:
            raise NotFoundError("El usuario especificado no existe en la base de datos.")

        # 1. Compute the mutation set (scalar fields explicitly provided)
        update_dict = update_data.model_dump(mode="json", exclude_unset=True)

        # 2. ABAC Hierarchical + Fail-Safe Invariants delegated to the access policy
        self.user_access_policy.assert_can_update(current_user, target_user, update_dict)

        # 3. What the account ends with: one that waits for its new email is inactive
        new_values = update_data.model_dump(exclude_unset=True)
        must_verify = self._must_verify_new_email(target_user, update_dict)
        if must_verify:
            update_dict["is_active"] = new_values["is_active"] = False

        # 4. What actually changes, compared with the stored values before any setattr
        changes = changed_fields(target_user, new_values)

        # 5. Apply Scalar Mutations
        for key, value in update_dict.items():
            setattr(target_user, key, value)
        if must_verify:
            target_user.email_verified_at = None
            target_user.verification_sent_at = datetime.now(UTC)

        # 6. Log Registry
        if changes:
            await self.audit_service.log_transaction(
                entity_name="User",
                entity_id=target_cedula,
                action=AuditAction.UPDATE,
                performed_by=current_user.cedula,
                changes=changes,
            )

        saved_user = await self.user_repo.save_user(target_user)
        if not must_verify:
            return AccountUpdate(user=saved_user, verification_token=None)

        await self.unit_of_work.release_connection()
        return AccountUpdate(
            user=saved_user, verification_token=create_verification_token(saved_user.email)
        )

    @staticmethod
    def _must_verify_new_email(target: User, update_dict: dict[str, Any]) -> bool:
        """Says whether an update leaves the account waiting for its new email (ADR-0048).

        Only an email of another value counts, on an account outside the recycle bin that ends
        as a tourist: the role it ends with decides. The access policy has already refused a
        tourist their own email, so whoever changes it here is an administrator.
        Two accounts do not wait, because an administrator decided they stay out: one this same
        request deactivates, and one deactivated before, unless the request asks to activate
        it. Their mark stays as it was: with it empty, the tourist could ask for a link and
        reactivate the account alone (ADR-0022).

        Args:
            target (User): The account as it is stored, before any change.
            update_dict (dict[str, Any]): The fields sent, already accepted by the policy.

        Returns:
            bool: True when the account has to end inactive, with its mark empty and a link.
        """
        if (
            update_dict.get("email", target.email) == target.email
            or update_dict.get("role", target.role) != UserRole.tourist
            or target.deleted_at is not None
        ):
            return False

        sent_is_active = update_dict.get("is_active")
        if target.is_active:
            return sent_is_active is not False
        return target.email_verified_at is None or sent_is_active is True

    async def get_deleted_users(self, current_user: User, query: UserDirectoryQuery) -> list[User]:
        """Retrieves a page of the logically deleted users (Recycle Bin).

        Authorization is enforced at the routing boundary (admin-tier
        dependency); this method only applies data-scoping rules: standard
        admins receive deleted tourist accounts only, while superadmins
        have unrestricted visibility (ADR-0039).

        Args:
            current_user (User): The authenticated administrator executing the
                query. Used to derive visibility scoping, not for authorization.
            query (UserDirectoryQuery): The search, the role and the page.

        Returns:
            list[User]: The page of logically deleted User ORM entities, newest first.
        """
        return await self._list_accounts(current_user, query, deleted=True)

    async def _list_accounts(
        self, viewer: User, query: UserDirectoryQuery, *, deleted: bool
    ) -> list[User]:
        """Reads a page of either listing, with only the roles the viewer may see.

        A role the viewer may not see leaves no role to ask for, so the answer is an empty
        list and not an error (ADR-0039).

        Args:
            viewer (User): The administrator who reads the listing.
            query (UserDirectoryQuery): The search, the role and the page.
            deleted (bool): True for the recycle bin, False for the directory.

        Returns:
            list[User]: The matching accounts, newest first.
        """
        roles = self.user_access_policy.visible_roles(viewer.role)
        if query.role is not None:
            # The schema has its own UserRole; the two match by value (backlog D2).
            roles &= {UserRole(query.role.value)}

        return await self.user_repo.list_users(
            roles=roles,
            deleted=deleted,
            search=query.search,
            limit=query.limit,
            offset=query.offset,
        )

    async def recover_user_account(self, target_cedula: str, current_user: User) -> User:
        """Restores a soft-deleted user account enforcing RBAC precedence.

        Recovered accounts are structurally restored but forced into an inactive
        state (is_active=False) by default, requiring explicit administrative
        approval before network access is granted.
        For a recovered superadmin, that approval is another superadmin sending
        is_active true (ADR-0018).
        One exception: an account that never used its email-verification link
        finishes its registration with it while the link is valid (ADR-0022).

        Args:
            target_cedula (str): The primary identifier of the account to recover.
            current_user (User): The authenticated administrator.

        Returns:
            User: The recovered account, inactive; the router builds the answer (ADR-0024).

        Raises:
            NotFoundError: 404 Not Found if the user is not in the recycle bin.
            AuthorizationError: 403 Forbidden if a standard admin attempts to recover a
                higher-tier account.
        """
        target_user = await self.user_repo.get_user_by_cedula(target_cedula, include_deleted=True)

        if not target_user or target_user.deleted_at is None:
            raise NotFoundError("El usuario no existe o no se encuentra en la papelera.")

        # Evaluate Hierarchical Precedence
        self.user_access_policy.assert_can_recover(current_user, target_user)

        # State Mutation
        target_user.deleted_at = None
        target_user.is_active = False
        await self.user_repo.save_user(target_user)

        await self.audit_service.log_transaction(
            entity_name="User",
            entity_id=target_cedula,
            action=AuditAction.RECOVER,
            performed_by=current_user.cedula,
        )

        return target_user

    async def create_administrative_account(
        self, user_data: UserCreateByAdmin, current_user: User
    ) -> User:
        """Provisions a new administrative account bypassing the public pipeline.

        The caller is a superadmin: the route's guard decided it (ADR-0012,
        point 1), so the service checks no role. The account is created
        instantly without requiring email verification. It is created before its
        audit entry, so a failed insert leaves no CREATE row (ADR-0021).
        The order matters (ADR-0045). It gives back the connection the guard took, computes the
        password in the thread reserved for passwords, because bcrypt would hold the event loop,
        and only then looks for a duplicate: that check stays next to the insert, with no 0.25 s
        in between.

        Args:
            user_data (UserCreateByAdmin): DTO containing profile and explicit role definitions.
            current_user (User): The authenticated superadmin executing the creation;
                recorded as the author of the audit entry.

        Returns:
            User: The newly persisted administrative ORM entity.

        Raises:
            AlreadyExistsError: 400 Bad Request if the cedula or email already exists.
        """
        await self.unit_of_work.release_connection()
        password_hash = await run_in_password_thread(get_password_hash, user_data.password)

        existing_user = await self.user_repo.get_user_by_email_or_cedula(
            email=user_data.email, cedula=user_data.cedula
        )

        if existing_user:
            raise AlreadyExistsError(
                "El correo electrónico o la cédula ya se encuentran registrados en el sistema."
            )

        # Instantiation leveraging the specific admin DTO
        new_user = User(
            cedula=user_data.cedula,
            email=user_data.email,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone=user_data.phone,
            password_hash=password_hash,
            role=user_data.role,
            data_consent=user_data.data_consent,
            is_active=user_data.is_active,
        )

        saved_user = await self.user_repo.create_user(new_user)

        await self.audit_service.log_transaction(
            entity_name="User",
            entity_id=saved_user.cedula,
            action=AuditAction.CREATE,
            performed_by=current_user.cedula,
            changes={"role": user_data.role.value},
        )

        return saved_user
