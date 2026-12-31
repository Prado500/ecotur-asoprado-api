from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.api.routers import audit, payment, reservation, service, user
from app.core.config import get_settings
from app.core.exceptions import (
    AccountNotActiveError,
    AlreadyExistsError,
    AuthorizationError,
    BusinessRuleViolationError,
    CancellationConflictError,
    DateAlreadyReservedError,
    DomainError,
    InvalidCredentialsError,
    InvalidImageUrlError,
    InvalidPasswordResetTokenError,
    InvalidPaymentEventError,
    InvalidVerificationTokenError,
    NoBookableDayLeftError,
    NotFoundError,
    PackageNotActiveError,
    PackageNotBookableError,
    PendingReservationExistsError,
    PrivacyPolicyVersionNotCurrentError,
    ReservationNotPayableError,
    StorageUnavailableError,
    TermsVersionNotCurrentError,
    UnpaidReservationsCooldownError,
    UnsupportedMediaTypeError,
)

app = FastAPI(
    title="Ecotur-ASOPRADO API",
    description="API RESTful asíncrona para la gestión de paquetes turísticos",
    version="0.4.0.dev0",
)


# ===  GLOBAL PYDANTIC EXCEPTION HANDLER (UX FRIENDLY/ UserCreate) ===
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Translates Pydantic validation errors to a user-friendly Spanish format.

    Field names are rendered in Spanish for the client.
    """
    formated_errors = []

    field_dict = {
        "first_name": "nombres",
        "last_name": "apellidos",
        "cedula": "documento",
        "phone": "teléfono",
        "email": "correo electrónico",
        "password": "contraseña",
        "new_password": "contraseña nueva",
        "token": "enlace",
        "data_consent": "tratamiento de datos personales",
        "accepted_terms_version": "términos y condiciones",
        "accepted_privacy_policy_version": "política de tratamiento de datos personales",
        "name": "nombre del paquete",
        "base_price": "precio base",
        "party_size": "tamaño del grupo",
        "availability_mode": "modo de disponibilidad",
        "availability_windows": "franjas de fechas",
        "min_lead_days": "antelación mínima",
        "start_date": "fecha de inicio",
        "end_date": "fecha final",
        "service_id": "paquete",
        "reservation_id": "reserva",
        "reservation_date": "fecha de la reserva",
        "expected_refund": "valor de la devolución",
        "refund_receipt": "comprobante",
        "date_from": "fecha desde",
        "date_to": "fecha hasta",
        "group": "grupo",
        "status": "estado",
        "created_from": "creada desde",
        "created_to": "creada hasta",
        "search": "búsqueda",
        "sort": "orden",
        "role": "rol",
        "entity_name": "tipo de elemento",
        "entity_id": "identificador del elemento",
        "performed_by": "autor del cambio",
        "action": "acción",
    }

    for error in exc.errors():
        raw_filed = error.get("loc")[-1] if error.get("loc") else "desconocido"
        error_type = error.get("type")

        raw_err_msg = error.get("msg", "")

        translated_field = field_dict.get(raw_filed, raw_filed)

        if "Value error, " in raw_err_msg:
            raw_err_msg = raw_err_msg.replace("Value error, ", "")

        # === ERROR TRANSLATION DICTIONARY ===
        if error_type == "string_pattern_mismatch":
            message = (
                f"El campo '{translated_field}' contiene caracteres no permitidos "
                "o formato inválido."
            )
        elif error_type == "string_too_short":
            message = f"El campo '{translated_field}' es demasiado corto."
        elif error_type == "string_too_long":
            message = (
                f"El campo '{translated_field}' excede el número máximo de caracteres permitidos."
            )
        elif error_type == "missing":
            message = f"El campo '{translated_field}' es obligatorio."
        elif raw_filed == "email" and error_type == "value_error":
            # catches errors in english languages thrown by email-validator library.
            message = f"El {translated_field} ingresado no tiene un formato válido."
        elif error_type == "value_error":
            # Catches clean (@Field_validator) exceptions.
            message = raw_err_msg
        else:
            message = f"Error en '{translated_field}': Revisar el formato ingresado."

        formated_errors.append(
            {
                "raw_field": raw_filed,  # For the client to understand what to paint red
                "message": message,  # For the human eye to read.
            }
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detalle": formated_errors},
    )


# === GLOBAL DATABASE EXCEPTION HANDLER ===
@app.exception_handler(IntegrityError)
async def sqlalchemy_integrity_error_handler(request: Request, exc: IntegrityError):
    """Translates persistence integrity violations into a 409 Conflict response.

    Catches e.g. a race condition on a UNIQUE constraint and prevents a 500.
    """
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "detail": (
                "Conflicto de datos: El registro que intenta procesar ya existe "
                "o la acción no está permitida."
            )
        },
    )


# === GLOBAL DOMAIN EXCEPTION HANDLER ===
# Single DRY handler translating every service-layer DomainError into its
# documented HTTP response. The HTTP status codes live exclusively here,
# keeping app/services/ free of transport semantics.
_DOMAIN_ERROR_STATUS: dict[type[DomainError], int] = {
    AuthorizationError: status.HTTP_403_FORBIDDEN,
    NotFoundError: status.HTTP_404_NOT_FOUND,
    AlreadyExistsError: status.HTTP_400_BAD_REQUEST,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    AccountNotActiveError: status.HTTP_403_FORBIDDEN,
    InvalidVerificationTokenError: status.HTTP_400_BAD_REQUEST,
    # Never a 401: the client ends its session on one and loses the page of the link (ADR-0048)
    InvalidPasswordResetTokenError: status.HTTP_400_BAD_REQUEST,
    BusinessRuleViolationError: status.HTTP_400_BAD_REQUEST,
    StorageUnavailableError: status.HTTP_503_SERVICE_UNAVAILABLE,
    UnsupportedMediaTypeError: status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
    InvalidImageUrlError: status.HTTP_400_BAD_REQUEST,
    # An event the gateway did not sign, or that cannot be read: it depends on what was sent
    InvalidPaymentEventError: status.HTTP_400_BAD_REQUEST,
    # Rejections that depend on the state of the system, not on what was sent (ADR-0029)
    PackageNotBookableError: status.HTTP_409_CONFLICT,
    PackageNotActiveError: status.HTTP_409_CONFLICT,
    DateAlreadyReservedError: status.HTTP_409_CONFLICT,
    PendingReservationExistsError: status.HTTP_409_CONFLICT,
    UnpaidReservationsCooldownError: status.HTTP_409_CONFLICT,
    ReservationNotPayableError: status.HTTP_409_CONFLICT,
    CancellationConflictError: status.HTTP_409_CONFLICT,
    TermsVersionNotCurrentError: status.HTTP_409_CONFLICT,
    PrivacyPolicyVersionNotCurrentError: status.HTTP_409_CONFLICT,
    NoBookableDayLeftError: status.HTTP_409_CONFLICT,
}


@app.exception_handler(DomainError)
async def domain_error_handler(request: Request, exc: DomainError):
    """Maps every domain-level failure to its documented HTTP response.

    Keeps transport semantics out of the service layer.

    Two documented special behaviors:
    - 401 responses advertise the Bearer scheme via WWW-Authenticate.
    - DomainError subtypes absent from the mapping table degrade to 500
      instead of leaking unhandled stack traces.

    Args:
        request (Request): The incoming HTTP request that raised the failure.
        exc (DomainError): The domain exception carrying the detail.

    Returns:
        JSONResponse: Serialized {"detail": ...} payload with the mapped status.
    """
    status_code = _DOMAIN_ERROR_STATUS.get(type(exc), status.HTTP_500_INTERNAL_SERVER_ERROR)
    headers = (
        {"WWW-Authenticate": "Bearer"} if status_code == status.HTTP_401_UNAUTHORIZED else None
    )
    return JSONResponse(
        status_code=status_code,
        content={"detail": exc.detail},
        headers=headers,
    )


# === CORS ===


def parse_cors_origins(raw: str) -> list[str]:
    """Parse the comma-separated ``CORS_ORIGINS`` value into an explicit allow-list.

    Pure on purpose so the startup contract can be unit tested without reloading
    the module: entries are trimmed, empty entries are dropped and any wildcard is
    rejected, because Starlette would either reflect every origin (``"*"``) or
    never match it (``"https://*.example"``).

    Args:
        raw: The raw environment value, e.g. ``"https://a.example, https://b.example"``.

    Returns:
        The list of allowed origins, in the order given, possibly empty.

    Raises:
        ValueError: If any entry contains ``"*"``.
    """
    origins = [entry.strip() for entry in raw.split(",")]
    origins = [origin for origin in origins if origin]
    if any("*" in origin for origin in origins):
        raise ValueError("CORS_ORIGINS must list explicit origins; wildcards are not allowed")
    return origins


# Allowed origins come from Settings.cors_origins (ADR-0013); wildcards are rejected at startup.
app.add_middleware(
    CORSMiddleware,
    allow_origins=parse_cors_origins(get_settings().cors_origins),
    allow_credentials=False,  # Bearer tokens are not CORS credentials; this API sets none.
    allow_methods=["*"],  # Open on purpose: only trusted origins get this far (backlog SEC1).
    allow_headers=["*"],
)

app.include_router(user.router, prefix="/usuarios", tags=["Usuarios"])
app.include_router(service.router, prefix="/servicios", tags=["Servicios Turísticos"])
app.include_router(audit.router, prefix="/auditoria", tags=["Auditoría"])
app.include_router(reservation.router, prefix="/reservas", tags=["Reservas"])
app.include_router(payment.router, prefix="/pagos", tags=["Pagos"])


@app.get("/", tags=["Health Check"])
async def root():
    return {"status": "ok", "message": "Ecotur-ASOPRADO API (v0.4.0.dev0) está en línea"}
