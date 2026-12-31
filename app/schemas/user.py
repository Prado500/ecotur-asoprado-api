from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.schemas.partial_update import NoExplicitNull
from app.schemas.reservation import PageQuery


class UserRole(str, Enum):  # noqa: UP042 (backlog D2)
    """Pydantic enumeration for user roles validation.

    Mirrors the SQLAlchemy UserRole enum to strictly validate incoming
    and outgoing payload data representing user privileges at the API boundary.
    """

    superadmin = "superadmin"
    admin = "admin"
    tourist = "tourist"


# Every email enters lowercased, local part included (BE-51, ADR-0016). EmailStr lowers only
# the domain; the database refuses any other spelling (CHECK ck_users_email_lowercase).
LowercaseEmail = Annotated[EmailStr, AfterValidator(str.lower)]

# The most bcrypt takes; a longer password is a ValueError when it is computed.
MAX_PASSWORD_BYTES = 72


def _check_password_strength(v: str) -> str:
    """Validates password strength without regex lookaheads.

    Avoids Rust-side issues (Pydantic V2) and enables specific, granular error messages
    for better UX.

    Args:
        v: The password, already checked for its minimum length.

    Returns:
        The same password, untouched.

    Raises:
        ValueError: If an uppercase letter, a lowercase letter or a number is missing; the 422
            handler shows its message.
    """
    if not any(c.isupper() for c in v):
        raise ValueError("La contraseña debe contener al menos una letra mayúscula.")

    if not any(c.islower() for c in v):
        raise ValueError("La contraseña debe contener al menos una letra minúscula.")

    if not any(c.isdigit() for c in v):
        raise ValueError("La contraseña debe contener al menos un número.")

    return v


def _check_password_size(v: str) -> str:
    """Refuses a password bcrypt cannot take, counted in bytes: an accented letter is two.

    Args:
        v: The password, which can be encoded to UTF-8: its minimum length already refused one
            that cannot.

    Returns:
        The same password, untouched.

    Raises:
        ValueError: If it is longer than MAX_PASSWORD_BYTES; the 422 handler shows its message.
    """
    if len(v.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise ValueError(
            "La contraseña es demasiado larga. Use 72 caracteres como máximo; "
            "si lleva tildes, eñes o emojis, menos."
        )
    return v


# The rules of every password an account chooses, written once (ADR-0048, point 12).
StrongPassword = Annotated[str, Field(min_length=8), AfterValidator(_check_password_strength)]


class UserBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    cedula: str = Field(
        ...,
        min_length=6,
        max_length=10,
        pattern=r"^\d{6,10}$",
        description=(
            "Cédula de ciudadanía. Solo puede contener números del 0 al 9, "
            "y su longitud debe ser entre 6 y 10 dígitos"
        ),
    )

    email: LowercaseEmail = Field(..., description="Correo electrónico debe ser válido")

    first_name: str = Field(
        ...,
        min_length=2,
        max_length=65,
        pattern=r"^[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+(?:\s[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+)*$",
        description=(
            "Nombres. Máximo 65 caracteres incluyendo un espacio en blanco entre nombres. "
            "(solo puede digitar letras, tíldes y un espacio entre palabras; "
            "todo nombre debe empezar con una letra)"
        ),
    )
    last_name: str = Field(
        ...,
        min_length=2,
        max_length=65,
        pattern=r"^[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+(?:\s[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+)*$",
        description=(
            "Apellidos. Máximo 65 caracteres incluyendo un espacio en blanco entre apellidos. "
            "(solo puede digitar letras, tíldes y un espacio entre palabras; "
            "todo apellido debe empezar con una letra)"
        ),
    )
    phone: str | None = Field(
        None,
        pattern=r"^3\d{9}$",
        description="Número de celular (debe tener 10 dígitos y comenzar por el número tres (3) )",
    )

    # === DATA HYGIENE ===
    @field_validator("first_name", "last_name")
    @classmethod
    def format_title_case(cls, v: str) -> str:
        """Applies Postel's Law to names before they are persisted.

        Silently transforms inputs like 'joSE MaNuEL' into 'Jose Manuel' before they are
        persisted to the database.
        """
        # .title() converts the first char of each word into CAPS;
        # the rest of the chars are left in lowercase.
        return v.title()


class UserCreate(UserBase):
    password: StrongPassword = Field(
        ...,
        description=(
            "Contraseña segura (debe tener al menos 8 carácteres, al menos una mayúscula, "
            "al menos una minúscula y al menos un número. )"
        ),
    )


class TouristRegistration(UserCreate):
    """Body of POST /usuarios/registro: an account whose owner accepts both texts (BE-74, BE-98).

    One field per acceptance: sending the version is accepting it (ADR-0037, ADR-0040). They
    are here and not in UserCreate, so UserCreateByAdmin does not inherit them: only the
    owner of an account accepts a version.

    Attributes:
        accepted_terms_version: The version of the terms the client showed and the tourist
            accepted. The service refuses one that is not the current one.
        accepted_privacy_policy_version: The same, for the personal data policy.
    """

    accepted_terms_version: str = Field(
        ...,
        min_length=1,
        description=(
            "Versión de los términos y condiciones que el turista leyó y aceptó, tal como la "
            "entrega GET /usuarios/terminos"
        ),
    )
    accepted_privacy_policy_version: str = Field(
        ...,
        min_length=1,
        description=(
            "Versión de la política de tratamiento de datos personales que el turista leyó y "
            "aceptó, tal como la entrega GET /usuarios/politica-de-datos"
        ),
    )


class UserCreateByAdmin(UserCreate):
    role: UserRole
    is_active: bool = False
    data_consent: bool = Field(..., description="Aceptación de la Ley 1581 de protección de datos")

    # ===  CONSENT LOGIC VALIDATION ===
    @field_validator("data_consent")
    @classmethod
    def check_consent(cls, v: bool) -> bool:
        """Rejects registration when the data protection consent is not accepted.

        Logical validator: the system must not allow registration if the data protection law
        consent is not accepted.
        """
        if not v:
            raise ValueError("Debe aceptar la política de tratamiento de datos para registrarse.")
        return v


class UserLogin(BaseModel):
    email: LowercaseEmail
    password: str


class VerificationResendRequest(BaseModel):
    """Body of the request for a new email-verification link (BE-64).

    Only the address: the answer is the same whether or not it names an account (ADR-0023).
    """

    email: LowercaseEmail


class PasswordRecoveryRequest(BaseModel):
    """Body of the request for a link that replaces a forgotten password (BE-110).

    Only the address: the answer is the same whether or not it names an account (ADR-0048).
    """

    email: LowercaseEmail


class PasswordResetRequest(BaseModel):
    """Body of the request that sets another password with the emailed link (BE-110, ADR-0048).

    Nothing is trimmed: the login compares what the person types, spaces included.

    Attributes:
        token: The token the link carries. Its minimum length also refuses, with a 422, a text
            that cannot be encoded to UTF-8, which the JWT library answers with an error of its
            own.
        new_password: The password to store. It follows the rules of the registration and fits
            in MAX_PASSWORD_BYTES.
    """

    token: str = Field(..., min_length=1, description="Token que trae el enlace del correo")
    new_password: Annotated[StrongPassword, AfterValidator(_check_password_size)] = Field(
        ...,
        description=(
            "Contraseña nueva (debe tener al menos 8 caracteres, al menos una mayúscula, "
            "al menos una minúscula y al menos un número, y no pasar de 72 bytes)"
        ),
    )


class UserResponse(BaseModel):
    """Serialized view of a stored user account.

    Declared on BaseModel on purpose: an output DTO describes what is stored and never
    re-applies the input rules of UserBase (patterns, lengths, EmailStr, title-case),
    so a row that predates or bypasses them is still readable (backlog A9).
    """

    cedula: str
    email: str
    first_name: str
    last_name: str
    phone: str | None = None
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    """Data Transfer Object (DTO) for updating existing user records.

    Enforces partial updates (PATCH/PUT behavior) by making all fields optional.
    Sensitive immutable fields such as 'cedula' and 'password' are fundamentally
    excluded to prevent unauthorized architectural mutations. An explicit null is
    accepted only on phone, whose column admits empty; on any other field it is a
    422 (ADR-0020).
    """

    email: Annotated[LowercaseEmail | None, NoExplicitNull] = Field(
        None, description="Correo electrónico válido"
    )
    first_name: Annotated[str | None, NoExplicitNull] = Field(
        None,
        min_length=2,
        max_length=65,
        pattern=r"^[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+(?:\s[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+)*$",
    )
    last_name: Annotated[str | None, NoExplicitNull] = Field(
        None,
        min_length=2,
        max_length=65,
        pattern=r"^[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+(?:\s[A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+)*$",
    )
    phone: str | None = Field(None, pattern=r"^3\d{9}$")
    role: Annotated[UserRole | None, NoExplicitNull] = None
    is_active: Annotated[bool | None, NoExplicitNull] = None

    @field_validator("first_name", "last_name")
    @classmethod
    def format_title_case(cls, v: str) -> str:
        """Silently applies title casing if the field is present in the payload."""
        clean = " ".join(v.split())
        return clean.title()


class UserDirectoryQuery(PageQuery):
    """What an admin sends to read an account listing: a search, a role and a page (BE-97).

    The directory and its recycle bin take the same parameters, all optional (ADR-0039).

    Attributes:
        search: A fragment of the full name or the email, whatever its case and accents;
            blank filters nothing. Its length counts as sent; 150 is that of the longest
            column searched, the email. It takes no null character, which PostgreSQL
            refuses.
        role: The only role to bring; every role the viewer sees when it is not sent.
    """

    search: str | None = Field(None, max_length=150, pattern=r"^[^\x00]*$")
    role: UserRole | None = None


class UserRecoveryResponse(BaseModel):
    """Body of PATCH /usuarios/{cedula}/recuperar (BE-65).

    Declared on BaseModel with no validators, never on an input DTO (backlog A9): the email
    and names come from the database and are not checked again. The keys keep their current
    names and order, message last, so the body the client reads does not change; the Spanish
    keys are renamed only by backlog P2.

    Attributes:
        success: Whether the request was handled.
        cc: Cedula of the recovered account.
        correo: Its email.
        nombre: Its first name.
        apellido: Its last name.
        message: Text for the end user.
    """

    success: bool
    cc: str
    correo: str
    nombre: str
    apellido: str
    message: str
