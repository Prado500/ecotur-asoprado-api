"""Application settings, read once from the process environment and the repository .env file.

Every configuration value of the app lives here (ADR-0013). Values are validated when first read,
so a missing or malformed variable stops the app at startup with an error that names the field. The
HTTP layer injects them with ``Depends(get_settings)``; code with no request calls
``get_settings()`` directly.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Repository-root .env, located by this file and not by the working directory. Optional:
# process environment variables take priority over it.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

# How each of Wompi's keys starts; the gap is the environment, "test" or "prod" (ADR-0035).
WOMPI_KEY_PREFIXES = {
    "wompi_public_key": "pub_{}_",
    "wompi_integrity_secret": "{}_integrity_",
    "wompi_events_secret": "{}_events_",
}

# Hosts Wompi refuses to return to: its payment page answers 403 (BE-105, ADR-0046).
LOCAL_HOSTS = ("localhost", "127.0.0.1")


class DatabaseSettings(BaseSettings):
    """Settings the database layer needs, and the only ones database migrations need.

    Kept apart so that ``alembic upgrade`` runs with the database URL alone, as the CD pipeline
    does.

    Attributes:
        database_url: SQLAlchemy async URL. Required, non-empty.
    """

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    database_url: str = Field(min_length=1)


class Settings(DatabaseSettings):
    """Whole application configuration: one field per environment variable, named in upper case.

    Required (no default, non-empty): jwt_secret_key, mail_username, mail_password,
    azure_storage_connection_string, payment_events_secret and the inherited database_url. The
    rest keep the defaults the app had before this module existed. Wompi's three keys are
    required only when payment_gateway is wompi.
    """

    jwt_secret_key: str = Field(min_length=1)
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    verification_token_expire_minutes: int = 15
    # Minimum wait between two verification links to one account (BE-64, ADR-0023).
    verification_resend_interval_seconds: int = 60
    # How long the link that replaces a forgotten password lasts (BE-110, ADR-0048). The email that
    # carries it says "15 minutos": another value here needs another text there.
    password_reset_token_expire_minutes: int = 15
    # Minimum wait between two of those links to one account (BE-110, ADR-0048). The answer to
    # whoever asks for one says "un minuto": another value here needs another text there.
    password_reset_interval_seconds: int = 60
    # How long a pending reservation waits for its payment (BE-70, ADR-0028). Zero or less
    # would give birth to expired reservations, so the app refuses to start.
    reservation_payment_minutes: int = Field(default=30, gt=0)
    # A tourist who let this many reservations expire unpaid within the window creates no
    # other until the oldest of them leaves it (BE-70, ADR-0028).
    unpaid_reservations_limit: int = Field(default=3, gt=0)
    unpaid_reservations_window_hours: int = Field(default=24, gt=0)
    # The payment gateway the app talks to (ADR-0034, ADR-0035): the local fake, or Wompi. Any
    # other value stops the app at startup.
    payment_gateway: Literal["fake", "wompi"] = "fake"
    # Signs the events of the fake gateway: the webhook refuses one this secret did not sign.
    # Required whatever the gateway; Wompi's events have their own secret, below.
    payment_events_secret: str = Field(min_length=1)
    # Wompi's keys (BE-27, ADR-0035), the three of one environment, Sandbox or Production.
    # Empty where the gateway is not Wompi.
    wompi_public_key: str = ""
    wompi_integrity_secret: str = ""
    wompi_events_secret: str = ""
    # Whether Wompi's page brings the tourist back to the client (BE-105, ADR-0046). Turned off
    # only where the client runs on localhost.
    payment_return_enabled: bool = True

    mail_username: str = Field(min_length=1)
    mail_password: str = Field(min_length=1)
    mail_from: str | None = None
    mail_port: int = 465
    mail_server: str = "smtp.gmail.com"

    azure_storage_connection_string: str = Field(min_length=1)
    azure_container_name: str = "ecotur-images"
    azure_temporal_container_name: str = "temp-ecotur-images"

    frontend_url: str = "http://localhost:3000"
    cors_origins: str = "http://localhost:3000"

    @property
    def mail_sender(self) -> str:
        """Sender address: mail_from when set, otherwise the SMTP account (mail_username).

        Returns:
            str: The address the verification email is sent from.
        """
        return self.mail_from or self.mail_username

    @property
    def payment_return_url(self) -> str | None:
        """Address of the client's reservations page, where a tourist returns after paying.

        It follows the rule of the link sent by email: when the client's routes need ``/#``,
        frontend_url brings it and nothing adds it here (BE-105, ADR-0046).

        Returns:
            str | None: The address, with no final slash; None when the return is off.
        """
        if not self.payment_return_enabled:
            return None
        return f"{self.frontend_url.rstrip('/')}/mis-reservas"

    @model_validator(mode="after")
    def _wompi_has_the_keys_of_one_environment(self) -> Self:
        """Refuses to start with Wompi unless its three keys are there and belong together.

        A missing key, one in another's place or one of another environment would otherwise be
        found by the first tourist who pays. The environment is the one most of the keys belong
        to, so the error names the odd ones.

        Returns:
            Self: The same settings.

        Raises:
            ValueError: Naming the wrong variables and never their values.
        """
        if self.payment_gateway != "wompi":
            return self
        wrong_by_environment = [
            [
                name.upper()
                for name, prefix in WOMPI_KEY_PREFIXES.items()
                if not getattr(self, name).startswith(prefix.format(environment))
            ]
            for environment in ("test", "prod")
        ]
        wrong = min(wrong_by_environment, key=len)
        if wrong:
            raise ValueError(
                "PAYMENT_GATEWAY=wompi needs Wompi's three keys, of one environment. "
                f"Missing or with another prefix: {', '.join(wrong)}"
            )
        return self

    @model_validator(mode="after")
    def _wompi_does_not_return_to_a_local_client(self) -> Self:
        """Refuses to start with Wompi when the tourist would return to a client on localhost.

        Wompi answers 403 to a payment page with that return, without saying why, so no tourist
        could pay. It also stops an environment that forgot FRONTEND_URL, whose default is
        localhost (BE-105, ADR-0046).

        Returns:
            Self: The same settings.

        Raises:
            ValueError: Naming the two variables and never their values.
        """
        if self.payment_gateway != "wompi" or not self.payment_return_enabled:
            return self
        if urlsplit(self.frontend_url).hostname in LOCAL_HOSTS:
            raise ValueError(
                "PAYMENT_GATEWAY=wompi cannot return the tourist to a client on this machine. "
                "Set FRONTEND_URL to a public address, or turn PAYMENT_RETURN_ENABLED off"
            )
        return self


class SuperadminBootstrapSettings(DatabaseSettings):
    """Credentials of the first superadmin, read only by the bootstrap command (ADR-0015).

    A sibling of Settings, not a part of it: the web app never asks for nor keeps the
    superadmin password, and the command runs with the database URL and these five variables
    alone, as the migrations do. This class only reads them: the account rules (cedula, names,
    password strength) belong to UserCreateByAdmin and are not repeated here.

    Attributes:
        superadmin_cedula: Cedula of the account to create. Required.
        superadmin_email: Email of the account to create. Required.
        superadmin_first_name: First name(s). Required.
        superadmin_last_name: Last name(s). Required.
        superadmin_password: Initial password; SecretStr keeps it out of repr and logs. Required.
    """

    superadmin_cedula: str
    superadmin_email: str
    superadmin_first_name: str
    superadmin_last_name: str
    superadmin_password: SecretStr


@lru_cache
def get_settings() -> Settings:
    """Builds the application settings once and returns the same instance afterwards.

    Returns:
        Settings: The validated configuration.

    Raises:
        pydantic.ValidationError: When a required variable is missing or a value is malformed.
    """
    return Settings()


@lru_cache
def get_database_settings() -> DatabaseSettings:
    """Builds the database settings once; used by the engine and by Alembic.

    Returns:
        DatabaseSettings: The validated database configuration.

    Raises:
        pydantic.ValidationError: When the database URL is missing or empty.
    """
    return DatabaseSettings()
