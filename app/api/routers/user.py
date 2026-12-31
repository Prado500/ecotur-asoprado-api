from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status

from app.api.dependencies import (
    AdminDep,
    SuperadminDep,
    UserDep,
    get_current_admin_user,
    get_current_superadmin_user,
    get_current_user,
    get_user_service,
)
from app.core.config import Settings, get_settings
from app.core.email import (
    send_email_change_email,
    send_password_changed_email,
    send_password_reset_email,
    send_verification_email,
)
from app.core.privacy_policy import CURRENT_PRIVACY_POLICY, PrivacyPolicy
from app.core.terms import CURRENT_TERMS, Terms
from app.schemas.message import MessageResponse
from app.schemas.privacy_policy import PrivacyPolicyResponse
from app.schemas.terms import TermsResponse
from app.schemas.token import TokenResponse
from app.schemas.user import (
    PasswordRecoveryRequest,
    PasswordResetRequest,
    TouristRegistration,
    UserCreateByAdmin,
    UserDirectoryQuery,
    UserLogin,
    UserRecoveryResponse,
    UserResponse,
    UserUpdate,
    VerificationResendRequest,
)
from app.services.user_service import UserService

# -------------------------------------------------------------------
# ROUTER SEGMENTATION (RBAC at the transport boundary, ADR-0012)
# Each router's guard decides the role, once:
#   - public_router: no auth dependency (terms, data policy, registration, login,
#     verification, password recovery).
#   - self_service_router: requires an authenticated session; handlers inject
#     the user only when the service needs the identity (audit, ABAC).
#   - admin_router: requires admin/superadmin privileges; handlers inject the
#     user only when the service needs the identity.
#   - superadmin_router: requires superadmin privileges (provisioning of
#     administrative accounts).
# Services keep the rules that depend on the data (hierarchical ABAC, data
# scoping) and never check the caller's role again.
# -------------------------------------------------------------------

public_router = APIRouter()

# The resend answers this whether or not a link left, so it never tells whether an account
# exists (BE-64, ADR-0023).
RESEND_VERIFICATION_MESSAGE = (
    "Si su correo tiene una cuenta pendiente de verificación, le acabamos de enviar un nuevo "
    "enlace. Revise su bandeja de entrada y la carpeta de correo no deseado. Si ya pidió uno "
    "hace poco, espere un minuto antes de intentarlo de nuevo."
)
# Asking for a password link answers this whether or not one left, for the same reason (ADR-0048).
# "un minuto" is PASSWORD_RESET_INTERVAL_SECONDS: changing one asks for changing the other.
PASSWORD_RESET_REQUESTED_MESSAGE = (
    "Si su correo tiene una cuenta, le acabamos de enviar un enlace para cambiar su contraseña. "
    "Revise su bandeja de entrada y la carpeta de correo no deseado. Si ya pidió uno hace poco, "
    "espere un minuto antes de intentarlo de nuevo."
)
# It does not say that the account can get in: an inactive one stays inactive (ADR-0048).
PASSWORD_CHANGED_MESSAGE = (
    "Su contraseña cambió y se cerraron las sesiones que estaban abiertas. "
    "Para entrar, use la contraseña nueva."
)
# Texts the end user reads: the service returns what happened and the router words it (ADR-0024).
EMAIL_VERIFIED_MESSAGE = "Cuenta verificada exitosamente. Ya puede iniciar sesión."
EMAIL_ALREADY_VERIFIED_MESSAGE = "Su correo ya fue verificado."
ACCOUNT_DELETED_MESSAGE = (
    "La cuenta vinculada a {email}, con C.C. {cedula} ha sido eliminada exitosamente."
)
ACCOUNT_RECOVERED_MESSAGE = "Usuario recuperado. Se encuentra inactivo por seguridad."
self_service_router = APIRouter(dependencies=[Depends(get_current_user)])
admin_router = APIRouter(dependencies=[Depends(get_current_admin_user)])
superadmin_router = APIRouter(dependencies=[Depends(get_current_superadmin_user)])


# -------------------------------------------------------------------
# PUBLIC ENDPOINTS
# -------------------------------------------------------------------


@public_router.get("/terminos", response_model=TermsResponse, status_code=status.HTTP_200_OK)
async def get_current_terms() -> Terms:
    """Public endpoint: the current terms and conditions, with their version.

    The client shows the text and sends the version back when registering (ADR-0037). It
    reads no database: the text is part of the code, the same in every environment.

    Returns:
        Terms: The version and the text; TermsResponse, the response_model, documents them.
    """
    return CURRENT_TERMS


@public_router.get(
    "/politica-de-datos", response_model=PrivacyPolicyResponse, status_code=status.HTTP_200_OK
)
async def get_current_privacy_policy() -> PrivacyPolicy:
    """Public endpoint: the current personal data policy, with its version.

    A route of its own, so this text can change without the terms (ADR-0040). It reads no
    database: the text is part of the code, the same in every environment.

    Returns:
        PrivacyPolicy: The version and the text; PrivacyPolicyResponse, the response_model,
            documents them.
    """
    return CURRENT_PRIVACY_POLICY


@public_router.post("/registro", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def registrar_turista(
    usuario: TouristRegistration,
    background_tasks: BackgroundTasks,
    user_service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
):
    """Public endpoint: Registers a new tourist account.

    Delegates the registration pipeline to UserService, which returns the
    persisted account plus its verification token. The activation email is
    scheduled here as a background task: the transport layer decides WHEN
    the email is dispatched, the service decides WHAT it carries.

    Args:
        usuario (TouristRegistration): Validated payload describing the new tourist account,
            with the versions of the terms and of the personal data policy its owner accepted.
        background_tasks (BackgroundTasks): Starlette task queue for email dispatch.
        user_service (UserService): Injected business-logic service.
        settings (Settings): Injected configuration; frontend_url is the base of the emailed link.

    Returns:
        UserResponse: JSON representation of the newly persisted inactive user.
    """
    frontend_url = settings.frontend_url.rstrip("/")

    result = await user_service.register_tourist(user_data=usuario)

    background_tasks.add_task(
        send_verification_email,
        email_to=result.user.email,
        first_name=result.user.first_name,
        token=result.verification_token,
        base_url=frontend_url,
    )

    return result.user


@public_router.get(
    "/verificar-email", response_model=MessageResponse, status_code=status.HTTP_200_OK
)
async def verificar_cuenta(
    token: str, user_service: UserService = Depends(get_user_service)
) -> dict[str, bool | str]:
    """Public endpoint: verifies the account's email with the emailed token.

    The first use fills the account's verification mark and activates the account if it
    is inactive; a later use changes nothing and answers with another message (ADR-0022).

    Args:
        token (str): Email-verification JWT issued during registration.
        user_service (UserService): Injected business-logic service.

    Returns:
        dict: Success flag and the message to show, another one once the email was verified.
    """
    verified_now = await user_service.verify_email_account(token)
    message = EMAIL_VERIFIED_MESSAGE if verified_now else EMAIL_ALREADY_VERIFIED_MESSAGE
    return {"success": True, "message": message}


@public_router.post(
    "/reenviar-verificacion", response_model=MessageResponse, status_code=status.HTTP_200_OK
)
async def resend_verification_email(
    body: VerificationResendRequest,
    background_tasks: BackgroundTasks,
    user_service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
) -> dict[str, bool | str]:
    """Public endpoint: emails a new verification link to an account still waiting for one.

    The service decides whether a link is due (a non-deleted, unverified tourist past the
    resend interval) and signs it; the email leaves as a background task, as after a
    registration. The answer is the same in every case (ADR-0023); MessageResponse, the
    response_model, documents it and lets no other key out.

    Args:
        body (VerificationResendRequest): The address the link is asked for.
        background_tasks (BackgroundTasks): Starlette task queue for email dispatch.
        user_service (UserService): Injected business-logic service.
        settings (Settings): Injected configuration; frontend_url is the base of the emailed link.

    Returns:
        dict: Success flag and the message to show, identical whether or not a link left.
    """
    resend = await user_service.resend_verification_link(body.email)
    if resend is not None:
        background_tasks.add_task(
            send_verification_email,
            email_to=resend.user.email,
            first_name=resend.user.first_name,
            token=resend.verification_token,
            base_url=settings.frontend_url.rstrip("/"),
        )

    return {"success": True, "message": RESEND_VERIFICATION_MESSAGE}


@public_router.post(
    "/recuperar-contrasena", response_model=MessageResponse, status_code=status.HTTP_200_OK
)
async def request_password_reset(
    body: PasswordRecoveryRequest,
    background_tasks: BackgroundTasks,
    user_service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
) -> dict[str, bool | str]:
    """Public endpoint: emails a link to replace a forgotten password.

    The service decides whether a link is due (an account that is not deleted, past its wait)
    and signs it; the email leaves as a background task. The answer is the same in every case,
    so it never tells whether an account exists (ADR-0048).

    Args:
        body (PasswordRecoveryRequest): The address the link is asked for.
        background_tasks (BackgroundTasks): Starlette task queue for email dispatch.
        user_service (UserService): Injected business-logic service.
        settings (Settings): Injected configuration; frontend_url is the base of the emailed link.

    Returns:
        dict: Success flag and the message to show, identical whether or not a link left.
    """
    reset_link = await user_service.request_password_reset(body.email)
    if reset_link is not None:
        background_tasks.add_task(
            send_password_reset_email,
            email_to=reset_link.user.email,
            first_name=reset_link.user.first_name,
            token=reset_link.reset_token,
            base_url=settings.frontend_url.rstrip("/"),
        )

    return {"success": True, "message": PASSWORD_RESET_REQUESTED_MESSAGE}


@public_router.post(
    "/restablecer-contrasena", response_model=MessageResponse, status_code=status.HTTP_200_OK
)
async def reset_password(
    body: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    user_service: UserService = Depends(get_user_service),
) -> dict[str, bool | str]:
    """Public endpoint: sets another password with the emailed link, once.

    It opens no session: the person logs in afterwards. The token and the password travel in
    the body, never in the address. A link that does not work is a 400 and never a 401: the
    client ends its session on a 401 and would lose the page of the link (ADR-0048). The notice
    to the owner leaves as a background task, only if the password changed.

    Args:
        body (PasswordResetRequest): The token of the link and the new password.
        background_tasks (BackgroundTasks): Starlette task queue for email dispatch.
        user_service (UserService): Injected business-logic service.

    Returns:
        dict: Success flag and the message to show.
    """
    user = await user_service.reset_password(body.token, body.new_password)
    background_tasks.add_task(
        send_password_changed_email, email_to=user.email, first_name=user.first_name
    )

    return {"success": True, "message": PASSWORD_CHANGED_MESSAGE}


@public_router.post("/login", response_model=TokenResponse)
async def login(credenciales: UserLogin, user_service: UserService = Depends(get_user_service)):
    """Public endpoint: Authenticates credentials and issues an access JWT.

    Args:
        credenciales (UserLogin): Validated credentials payload (email + password).
        user_service (UserService): Injected business-logic service.

    Returns:
        TokenResponse: Signed bearer token granting access to protected resources.
    """
    return await user_service.authenticate_user(credenciales)


# -------------------------------------------------------------------
# SELF-SERVICE ENDPOINTS (any authenticated user)
# -------------------------------------------------------------------


@self_service_router.get("/mi-perfil", response_model=UserResponse)
async def ver_mi_perfil(usuario_actual: UserDep):
    """Protected endpoint: Returns the authenticated user's own profile.

    Args:
        usuario_actual (User): User extracted from the active JWT session.

    Returns:
        UserResponse: JSON representation of the requesting user's generic data.
    """
    return usuario_actual


@self_service_router.delete(
    "/{cedula}", response_model=MessageResponse, status_code=status.HTTP_200_OK
)
async def eliminar_usuario(
    cedula: str, usuario_actual: UserDep, user_service: UserService = Depends(get_user_service)
) -> dict[str, bool | str]:
    """Protected endpoint: Performs a soft-delete on a target user account.

    Hierarchical ABAC is delegated to UserService: the action is allowed only
    when the actor's role strictly outranks the target's, or on a tourist's
    own account; no other account deletes itself (ADR-0017, ADR-0019).

    Args:
        cedula (str): Primary identifier of the account to soft-delete.
        usuario_actual (User): Authenticated user executing the operation.
        user_service (UserService): Injected business-logic service.

    Returns:
        dict: Success flag and the message to show, with the account's email and cedula.
    """
    deleted = await user_service.delete_user_account(
        target_cedula=cedula, current_user=usuario_actual
    )
    return {
        "success": True,
        "message": ACCOUNT_DELETED_MESSAGE.format(email=deleted.email, cedula=cedula),
    }


@self_service_router.patch("/{cedula}", response_model=UserResponse)
async def actualizar_usuario(
    cedula: str,
    update_data: UserUpdate,
    usuario_actual: UserDep,
    background_tasks: BackgroundTasks,
    user_service: UserService = Depends(get_user_service),
    settings: Settings = Depends(get_settings),
):
    """Protected endpoint: Updates a specific user's profile information.

    Tourist users may self-update certain fields. Strict RBAC precedence and
    self-service rules are delegated to UserService.
    When an administrator changes the email of a tourist, the service says whether the new
    address has to be verified, and the link leaves as a background task (ADR-0048). The answer
    has the same fields either way: is_active tells that the account waits.

    Args:
        cedula (str): Primary identifier of the account to update.
        update_data (UserUpdate): Partial JSON payload (PATCH behavior).
        usuario_actual (User): Authenticated user executing the update.
        background_tasks (BackgroundTasks): Starlette task queue for email dispatch.
        user_service (UserService): Injected business-logic service.
        settings (Settings): Injected configuration; frontend_url is the base of the emailed link.

    Returns:
        UserResponse: JSON representation of the refreshed user.
    """
    update = await user_service.update_user_account(
        target_cedula=cedula, update_data=update_data, current_user=usuario_actual
    )
    if update.verification_token is not None:
        background_tasks.add_task(
            send_email_change_email,
            email_to=update.user.email,
            first_name=update.user.first_name,
            token=update.verification_token,
            base_url=settings.frontend_url.rstrip("/"),
        )

    return update.user


# -------------------------------------------------------------------
# ADMIN ENDPOINTS (admin + superadmin)
# -------------------------------------------------------------------


@admin_router.get("/", response_model=list[UserResponse])
async def listar_usuarios(
    usuario_actual: AdminDep,
    query: Annotated[UserDirectoryQuery, Query()],
    user_service: UserService = Depends(get_user_service),
):
    """Protected endpoint: Retrieves the user directory.

    Delegates hierarchical visibility rules to UserService: a standard admin
    retrieves tourist accounts only, and a superadmin every role (ADR-0039).

    Args:
        usuario_actual (User): Authenticated administrator executing the query.
        query (UserDirectoryQuery): The search, the role and the page.
        user_service (UserService): Injected business-logic service.

    Returns:
        list[UserResponse]: Scoped JSON list of the registered user directory.
    """
    return await user_service.get_all_registered_users(usuario_actual, query)


@admin_router.get("/admin/eliminados", response_model=list[UserResponse])
async def listar_usuarios_eliminados(
    usuario_actual: AdminDep,
    query: Annotated[UserDirectoryQuery, Query()],
    user_service: UserService = Depends(get_user_service),
):
    """Protected endpoint: Retrieves the collection of logically deleted users.

    Delegates hierarchical visibility rules to UserService: a standard admin
    retrieves soft-deleted tourist accounts only, and a superadmin every role
    (ADR-0039).

    Args:
        usuario_actual (User): Authenticated administrator executing the query.
        query (UserDirectoryQuery): The search, the role and the page.
        user_service (UserService): Injected business-logic service.

    Returns:
        list[UserResponse]: Scoped JSON list of the recycle-bin directory.
    """
    return await user_service.get_deleted_users(usuario_actual, query)


@admin_router.patch("/{cedula}/recuperar", response_model=UserRecoveryResponse)
async def recuperar_usuario(
    cedula: str, usuario_actual: AdminDep, user_service: UserService = Depends(get_user_service)
) -> dict[str, bool | str]:
    """Protected endpoint: Recovers a soft-deleted user account.

    Delegates RBAC precedence rules to UserService to prevent standard admins
    from recovering equal or higher-tier accounts.

    Args:
        cedula (str): Primary identifier of the account to recover.
        usuario_actual (User): Authenticated administrator executing the operation.
        user_service (UserService): Injected business-logic service.

    Returns:
        dict: Success flag, the recovered account's cedula, email and names, and the message.
    """
    recovered = await user_service.recover_user_account(
        target_cedula=cedula, current_user=usuario_actual
    )
    return {
        "success": True,
        "cc": recovered.cedula,
        "correo": recovered.email,
        "nombre": recovered.first_name,
        "apellido": recovered.last_name,
        "message": ACCOUNT_RECOVERED_MESSAGE,
    }


# -------------------------------------------------------------------
# SUPERADMIN ENDPOINTS (superadmin only)
# -------------------------------------------------------------------


@superadmin_router.post("/admin", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def crear_administrador(
    usuario: UserCreateByAdmin,
    usuario_actual: SuperadminDep,
    user_service: UserService = Depends(get_user_service),
):
    """Protected endpoint: Provisions a new administrative account.

    Only a superadmin reaches this handler: the superadmin_router guard decides
    the role before the body is validated, so an admin gets 403 whatever the
    body (ADR-0012, Consequences).

    Args:
        usuario (UserCreateByAdmin): Validated DTO with explicit role definition.
        usuario_actual (User): Authenticated superadmin executing the operation.
        user_service (UserService): Injected business-logic service.

    Returns:
        UserResponse: JSON representation of the newly provisioned account.
    """
    return await user_service.create_administrative_account(
        user_data=usuario, current_user=usuario_actual
    )


router = APIRouter()
router.include_router(public_router)
router.include_router(self_service_router)
router.include_router(admin_router)
router.include_router(superadmin_router)
