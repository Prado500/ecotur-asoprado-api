import hmac
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.fake_payment_gateway import FakePaymentGateway
from app.adapters.wompi_payment_gateway import WompiPaymentGateway
from app.core.config import Settings, get_settings
from app.core.security import ACCESS_TOKEN_SCOPE, PASSWORD_MARK_CLAIM, password_mark
from app.core.storage import AzureStorageClient
from app.db.database import get_db
from app.models.user import User, UserRole
from app.repositories.audit_repository import AuditRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.read_snapshot import ReadSnapshot
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.service_repository import ServiceRepository
from app.repositories.unit_of_work import UnitOfWork
from app.repositories.user_repository import UserRepository
from app.schemas.token import TokenData
from app.services.audit_service import AuditService
from app.services.package_view_service import PackageViewService
from app.services.payment_gateway import PaymentGateway
from app.services.payment_service import PaymentService
from app.services.reservation_detail_service import ReservationDetailService
from app.services.reservation_service import ReservationService
from app.services.tourist_services_service import TouristServicesService
from app.services.user_access_policy import UserAccessPolicy
from app.services.user_service import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="usuarios/login")

# --- DEPENDENCY FACTORY (Inversion of Control) ---


def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_tourist_services_repository(db: AsyncSession = Depends(get_db)) -> ServiceRepository:
    return ServiceRepository(db)


def get_audit_repository(db: AsyncSession = Depends(get_db)) -> AuditRepository:
    return AuditRepository(db)


def get_user_access_policy() -> UserAccessPolicy:
    return UserAccessPolicy()


def get_audit_service(
    audit_repo: AuditRepository = Depends(get_audit_repository),
    user_access_policy: UserAccessPolicy = Depends(get_user_access_policy),
) -> AuditService:
    return AuditService(audit_repo, user_access_policy)


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
    audit_service: AuditService = Depends(get_audit_service),
    user_access_policy: UserAccessPolicy = Depends(get_user_access_policy),
    db: AsyncSession = Depends(get_db),
) -> UserService:
    """Builds the user service over the request's session.

    The unit of work wraps the same session its repositories use, because FastAPI resolves
    get_db once per request: releasing its connection releases theirs (ADR-0030, ADR-0045).

    Args:
        user_repo (UserRepository): Accounts, over the request's session.
        audit_service (AuditService): Audit trail, over the same session.
        user_access_policy (UserAccessPolicy): Rules that depend on the account.
        db (AsyncSession): The request's session.

    Returns:
        UserService: The service, ready for one request.
    """
    return UserService(user_repo, audit_service, user_access_policy, UnitOfWork(db))


# --- AZURE BLOB STORAGE DEPENDENCY HANDLING --- #


def get_storage_client(settings: Settings = Depends(get_settings)) -> AzureStorageClient:
    """Builds the Azure Blob Storage adapter from the injected settings.

    The adapter reads no configuration of its own (ADR-0013): the connection string and both
    container names come from Settings, so overriding get_settings changes them.

    Args:
        settings (Settings): Application settings; supplies the connection string and the
            permanent and temporal container names.

    Returns:
        AzureStorageClient: Adapter bound to the configured account and containers.
    """
    return AzureStorageClient(
        connection_string=settings.azure_storage_connection_string,
        container_name=settings.azure_container_name,
        temporal_container_name=settings.azure_temporal_container_name,
    )


def get_service_service(
    service_repo: ServiceRepository = Depends(get_tourist_services_repository),
    audit_service: AuditService = Depends(get_audit_service),
    storage_client: AzureStorageClient = Depends(get_storage_client),
) -> TouristServicesService:
    return TouristServicesService(service_repo, audit_service, storage_client)


def get_package_view_service(db: AsyncSession = Depends(get_db)) -> PackageViewService:
    """Builds the service that counts the views of a package over the request's session.

    The repository and the unit of work share that one session, so the commit stores the view
    the repository added (ADR-0030). It needs no image storage, unlike get_service_service.

    Args:
        db (AsyncSession): The request's session.

    Returns:
        PackageViewService: The service, ready for one request.
    """
    return PackageViewService(ServiceRepository(db), UnitOfWork(db))


def get_reservation_service(
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ReservationService:
    """Builds the reservation service over the request's session.

    Every repository and the unit of work share that one session, so the service stores its
    writes together or not at all (ADR-0030). The payment window and the wait after unpaid
    reservations come from the injected settings (ADR-0013).

    Args:
        db (AsyncSession): The request's session.
        settings (Settings): Application settings.

    Returns:
        ReservationService: The service, ready for one request.
    """
    return ReservationService(
        ReservationRepository(db),
        ServiceRepository(db),
        AuditService(AuditRepository(db)),
        UnitOfWork(db),
        settings,
    )


def get_reservation_detail_service(
    db: AsyncSession = Depends(get_db),
    audit_service: AuditService = Depends(get_audit_service),
) -> ReservationDetailService:
    """Builds the service of the detail of a reservation over the request's session.

    The snapshot, the repositories and the audit service share the session the guard read the
    account with: the snapshot has to end that session's transaction before it asks for its
    mode (ADR-0042). The audit service is the injected one, which carries the access policy.

    Args:
        db (AsyncSession): The request's session.
        audit_service (AuditService): The audit service over that same session.

    Returns:
        ReservationDetailService: The service, ready for one request.
    """
    return ReservationDetailService(
        ReadSnapshot(db),
        ReservationRepository(db),
        PaymentRepository(db),
        audit_service,
    )


def get_payment_gateway(settings: Settings = Depends(get_settings)) -> PaymentGateway:
    """Builds the payment gateway that Settings.payment_gateway names (ADR-0034, ADR-0035).

    Settings has already refused, at startup, any other value and a Wompi without its keys. The
    secrets come from the injected settings, so overriding get_settings changes them (ADR-0013),
    and each gateway has its own: with Wompi, an event of the fake one is refused. Wompi also gets
    the address its page brings the tourist back to, or none if the settings turn it off (ADR-0046).

    Args:
        settings (Settings): Application settings; supplies the name, the secrets and that address.

    Returns:
        PaymentGateway: The adapter, behind the port the payment service knows.
    """
    if settings.payment_gateway == "wompi":
        return WompiPaymentGateway(
            public_key=settings.wompi_public_key,
            integrity_secret=settings.wompi_integrity_secret,
            events_secret=settings.wompi_events_secret,
            return_url=settings.payment_return_url,
        )
    return FakePaymentGateway(settings.payment_events_secret)


def get_payment_service(
    db: AsyncSession = Depends(get_db),
    gateway: PaymentGateway = Depends(get_payment_gateway),
) -> PaymentService:
    """Builds the payment service over the request's session.

    Every repository and the unit of work share that one session, so the service stores its
    writes together or not at all (ADR-0030).

    Args:
        db (AsyncSession): The request's session.
        gateway (PaymentGateway): The payment gateway the settings name.

    Returns:
        PaymentService: The service, ready for one request.
    """
    return PaymentService(
        PaymentRepository(db),
        ReservationRepository(db),
        AuditService(AuditRepository(db)),
        UnitOfWork(db),
        gateway,
    )


# --- ENDPOINT ACCESS CONTROL ---


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    user_repo: UserRepository = Depends(get_user_repository),
    settings: Settings = Depends(get_settings),
) -> User:
    """Decodes the given JWT token and resolves the active user it identifies.

    Verifies signature, payload consistency, lifespan status (unexpired or expired) and user
    enabling (only active users are allowed). The signature is checked with the injected
    settings, so a test or a key rotation that overrides get_settings is honoured.

    Only an access token is a bearer: the scope claim must be ACCESS_TOKEN_SCOPE. An email
    verification token, signed with the same key, or a token with no scope gets the same 401
    as a corrupt one, as verify_email_account refuses an access token.

    The token also carries the mark of the password it was issued with, and it has to be the one
    of the account (ADR-0048). So changing the password closes every session, and a token whose
    email belongs to another account by now does not open it. A token with no mark gets that same
    401.

    Args:
        token (str): Bearer token extracted by the OAuth2 scheme.
        user_repo (UserRepository): Repository used to consult the user state.
        settings (Settings): Application settings; supplies the JWT key and algorithm.

    Returns:
        User: The active, non-deleted user named by the token subject.

    Raises:
        HTTPException: 401 when the token is expired, corrupt, wrongly signed, has no
            subject, is not an access token, names no active user, or does not carry the mark
            of that user's current password.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar la autenticidad de sus credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.algorithm])
        email: str | None = payload.get("sub")
        scope: str | None = payload.get("scope")
        mark: str = payload.get(PASSWORD_MARK_CLAIM, "")
        if email is None or scope != ACCESS_TOKEN_SCOPE:
            raise credentials_exception

        token_data = TokenData(email=email)
    except jwt.ExpiredSignatureError as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Su sesión ha expirado. Por favor, inicie sesión nuevamente.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from err
    except jwt.InvalidTokenError as err:
        raise credentials_exception from err

    # UserRepository is delegated to run the query
    user = await user_repo.get_non_deleted_user_by_email(token_data.email)

    if user is None or not user.is_active:
        raise credentials_exception

    current_mark = password_mark(user.password_hash, settings.jwt_secret_key)
    if not hmac.compare_digest(mark, current_mark):
        raise credentials_exception

    return user


async def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """Validates if the provided user possesses administrative privileges.

    This method acts as a Role-Based Access Control (RBAC) gatekeeper
    to prevent unauthorized access to resources that should only be available for admin or
    superadmin users.

    Args:
    current_user (User): The user entity extracted from the current JWT session.

    Raises:
    HTTPException: 403 Forbidden if the user's role is not 'admin' or 'superadmin' .
    """
    if current_user.role not in [UserRole.admin, UserRole.superadmin]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Privilegios insuficientes."
        )
    return current_user


async def get_current_superadmin_user(current_user: User = Depends(get_current_user)) -> User:
    """Lets only superadmins through: the role guard of superadmin-only routes.

    Built on get_current_user, not on the admin guard, so the superadmin rule is checked
    once and on its own (ADR-0012, points 1 and 3). As a route dependency it runs before
    body validation: any other role gets 403 whatever the body.

    Args:
        current_user (User): The active user resolved from the JWT session.

    Returns:
        User: The same user, once known to be a superadmin.

    Raises:
        HTTPException: 403 Forbidden if the user's role is not 'superadmin'.
    """
    if current_user.role != UserRole.superadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Privilegios insuficientes."
        )
    return current_user


async def get_current_tourist_user(current_user: User = Depends(get_current_user)) -> User:
    """Lets only tourists through: the role guard of the routes where a tourist books.

    An admin or a superadmin does not book with an administrative account (ADR-0028). Built
    on get_current_user, so an active tourist passes whether or not they verified their email
    (ADR-0028). As a route dependency it runs before body validation: any other role gets 403
    whatever the body.

    Args:
        current_user (User): The active user resolved from the JWT session.

    Returns:
        User: The same user, once known to be a tourist.

    Raises:
        HTTPException: 403 Forbidden if the user's role is not 'tourist'.
    """
    if current_user.role != UserRole.tourist:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo una cuenta de turista puede hacer esta acción.",
        )
    return current_user


# --- IDENTITY ALIASES (ADR-0012, point 5) ---
# The single way a handler receives the caller under a guard: the alias names the guard, so
# the signature says with which right the route acts.

UserDep = Annotated[User, Depends(get_current_user)]
AdminDep = Annotated[User, Depends(get_current_admin_user)]
SuperadminDep = Annotated[User, Depends(get_current_superadmin_user)]
TouristDep = Annotated[User, Depends(get_current_tourist_user)]
