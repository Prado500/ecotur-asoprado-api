"""
Tests for the application settings (app/core/config.py, ADR-0013).

Each test builds its environment with monkeypatch only and reads it with
``Settings(_env_file=None)``, so no developer .env file takes part unless the test
passes its own file.
"""

import runpy
from collections.abc import Callable
from pathlib import Path

import pytest
from dotenv import dotenv_values
from pydantic import ValidationError

from app.core.config import (
    ENV_FILE,
    DatabaseSettings,
    Settings,
    SuperadminBootstrapSettings,
    get_database_settings,
    get_settings,
)
from app.schemas.user import UserCreateByAdmin, UserRole

REQUIRED = (
    "database_url",
    "jwt_secret_key",
    "mail_username",
    "mail_password",
    "azure_storage_connection_string",
    "payment_events_secret",
)

OPTIONAL_DEFAULTS = {
    "algorithm": "HS256",
    "access_token_expire_minutes": 30,
    "verification_token_expire_minutes": 15,
    "verification_resend_interval_seconds": 60,
    "password_reset_token_expire_minutes": 15,
    "password_reset_interval_seconds": 60,
    "reservation_payment_minutes": 30,
    "unpaid_reservations_limit": 3,
    "unpaid_reservations_window_hours": 24,
    "payment_gateway": "fake",
    "wompi_public_key": "",
    "wompi_integrity_secret": "",
    "wompi_events_secret": "",
    "payment_return_enabled": True,
    "mail_from": None,
    "mail_port": 465,
    "mail_server": "smtp.gmail.com",
    "azure_container_name": "ecotur-images",
    "azure_temporal_container_name": "temp-ecotur-images",
    "frontend_url": "http://localhost:3000",
    "cors_origins": "http://localhost:3000",
}

ALL_FIELDS = (*REQUIRED, *OPTIONAL_DEFAULTS)

ENV_EXAMPLE = Path(__file__).resolve().parents[1] / ".env.example"
ROOT_CONFTEST = Path(__file__).resolve().parents[1] / "conftest.py"

VALID_REQUIRED = {
    "database_url": "sqlite+aiosqlite:///:memory:",
    "jwt_secret_key": "config-test-jwt-key",
    "mail_username": "smtp-account@test.com",
    "mail_password": "config-test-mail-password",
    "azure_storage_connection_string": "UseDevelopmentStorage=true",
    "payment_events_secret": "config-test-payment-events-secret",
}

# Invented keys of one Wompi environment: only their prefixes are Wompi's (BE-27, ADR-0035).
WOMPI_KEYS = {
    "wompi_public_key": "pub_test_invented",
    "wompi_integrity_secret": "test_integrity_invented",
    "wompi_events_secret": "test_events_invented",
}

BOOTSTRAP_VALUES = {
    "database_url": "sqlite+aiosqlite:///:memory:",
    "superadmin_cedula": "900000001",
    "superadmin_email": "root@test.com",
    "superadmin_first_name": "Ana",
    "superadmin_last_name": "Diaz",
    "superadmin_password": "Bootstrap-sentinel-1",
}


def _set_required(monkeypatch: pytest.MonkeyPatch) -> None:
    """Gives every required setting a valid value in the process environment."""
    for name, value in VALID_REQUIRED.items():
        monkeypatch.setenv(name.upper(), value)


def _set_wompi_keys(monkeypatch: pytest.MonkeyPatch, **changes: str) -> None:
    """Gives Wompi's three keys an invented value of one environment, except the given ones."""
    for name, value in {**WOMPI_KEYS, **changes}.items():
        monkeypatch.setenv(name.upper(), value)


def _set_bootstrap(monkeypatch: pytest.MonkeyPatch) -> None:
    """Gives every bootstrap credential, and the database URL, a valid value."""
    for name, value in BOOTSTRAP_VALUES.items():
        monkeypatch.setenv(name.upper(), value)


def _clear(monkeypatch: pytest.MonkeyPatch, names: tuple[str, ...]) -> None:
    """Removes the given settings from the process environment."""
    for name in names:
        monkeypatch.delenv(name.upper(), raising=False)


@pytest.mark.parametrize("field", REQUIRED)
def test_missing_required_variable_fails_naming_it(
    monkeypatch: pytest.MonkeyPatch, field: str
) -> None:
    """Unhappy path: a missing required variable fails with one error that names its field."""
    _set_required(monkeypatch)
    monkeypatch.delenv(field.upper())

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [("missing", (field,))]


@pytest.mark.parametrize("field", REQUIRED)
def test_empty_required_variable_is_rejected(monkeypatch: pytest.MonkeyPatch, field: str) -> None:
    """Edge case: an empty required variable is rejected instead of passing as a value."""
    _set_required(monkeypatch)
    monkeypatch.setenv(field.upper(), "")

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [
        ("string_too_short", (field,))
    ]


def test_optional_variables_keep_their_current_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """Happy path: without the optional variables, each field keeps the app's former default."""
    _set_required(monkeypatch)
    _clear(monkeypatch, tuple(OPTIONAL_DEFAULTS))

    settings = Settings(_env_file=None)

    assert set(Settings.model_fields) == set(REQUIRED) | set(OPTIONAL_DEFAULTS)
    assert {n: getattr(settings, n) for n in OPTIONAL_DEFAULTS} == OPTIONAL_DEFAULTS


def test_verification_resend_interval_is_read_in_seconds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Edge case: the minimum wait between two verification links comes from the environment."""
    _set_required(monkeypatch)
    monkeypatch.setenv("VERIFICATION_RESEND_INTERVAL_SECONDS", "90")

    assert Settings(_env_file=None).verification_resend_interval_seconds == 90


def test_verification_resend_interval_rejects_a_non_integer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Unhappy path: a wait that is not a whole number of seconds stops the app, naming it."""
    _set_required(monkeypatch)
    monkeypatch.setenv("VERIFICATION_RESEND_INTERVAL_SECONDS", "1m")

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [
        ("int_parsing", ("verification_resend_interval_seconds",))
    ]


# The two settings of the password link (BE-110, ADR-0048): the variable and the field it fills.
PASSWORD_RESET_SETTINGS = [
    ("PASSWORD_RESET_TOKEN_EXPIRE_MINUTES", "password_reset_token_expire_minutes"),
    ("PASSWORD_RESET_INTERVAL_SECONDS", "password_reset_interval_seconds"),
]


@pytest.mark.parametrize(("variable", "field"), PASSWORD_RESET_SETTINGS)
def test_password_reset_settings_are_read_from_the_environment(
    monkeypatch: pytest.MonkeyPatch, variable: str, field: str
) -> None:
    """Happy path: each setting of the password link comes from its own variable."""
    _set_required(monkeypatch)
    monkeypatch.setenv(variable, "7")

    assert getattr(Settings(_env_file=None), field) == 7


@pytest.mark.parametrize("value", ["1m", "1.5", ""])
@pytest.mark.parametrize(("variable", "field"), PASSWORD_RESET_SETTINGS)
def test_password_reset_settings_reject_a_non_integer(
    monkeypatch: pytest.MonkeyPatch, variable: str, field: str, value: str
) -> None:
    """Unhappy path: a value that is not a whole number stops the app, naming the field."""
    _set_required(monkeypatch)
    monkeypatch.setenv(variable, value)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [("int_parsing", (field,))]


# The three reservation settings (BE-70, ADR-0028): the variable and the field it fills.
RESERVATION_SETTINGS = [
    ("RESERVATION_PAYMENT_MINUTES", "reservation_payment_minutes"),
    ("UNPAID_RESERVATIONS_LIMIT", "unpaid_reservations_limit"),
    ("UNPAID_RESERVATIONS_WINDOW_HOURS", "unpaid_reservations_window_hours"),
]


@pytest.mark.parametrize(("variable", "field"), RESERVATION_SETTINGS)
def test_reservation_settings_are_read_from_the_environment(
    monkeypatch: pytest.MonkeyPatch, variable: str, field: str
) -> None:
    """Happy path: each reservation setting comes from its own variable."""
    _set_required(monkeypatch)
    monkeypatch.setenv(variable, "7")

    assert getattr(Settings(_env_file=None), field) == 7


@pytest.mark.parametrize("value", ["0", "-5"])
@pytest.mark.parametrize(("variable", "field"), RESERVATION_SETTINGS)
def test_reservation_settings_reject_zero_and_negatives(
    monkeypatch: pytest.MonkeyPatch, variable: str, field: str, value: str
) -> None:
    """Unhappy path: zero or a negative stops the app at startup, naming the field."""
    _set_required(monkeypatch)
    monkeypatch.setenv(variable, value)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [("greater_than", (field,))]


@pytest.mark.parametrize("value", ["WOMPI", "FAKE", ""])
def test_payment_gateway_refuses_one_the_app_does_not_have(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """Unhappy path: the gateways are fake and wompi, in lower case; any other stops the app."""
    _set_required(monkeypatch)
    monkeypatch.setenv("PAYMENT_GATEWAY", value)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [
        ("literal_error", ("payment_gateway",))
    ]


def test_payment_settings_are_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Happy path: the gateway and the secret that signs its events come from their variables."""
    _set_required(monkeypatch)
    monkeypatch.setenv("PAYMENT_GATEWAY", "fake")
    monkeypatch.setenv("PAYMENT_EVENTS_SECRET", "another-events-secret")

    settings = Settings(_env_file=None)

    assert (settings.payment_gateway, settings.payment_events_secret) == (
        "fake",
        "another-events-secret",
    )


def test_wompi_keys_are_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Happy path: each of Wompi's keys comes from its own variable."""
    _set_required(monkeypatch)
    _set_wompi_keys(monkeypatch)

    settings = Settings(_env_file=None)

    assert {name: getattr(settings, name) for name in WOMPI_KEYS} == WOMPI_KEYS


@pytest.mark.parametrize("environment", ["test", "prod"])
def test_wompi_starts_with_the_three_keys_of_one_environment(
    monkeypatch: pytest.MonkeyPatch, environment: str
) -> None:
    """Happy path: the three keys of Sandbox, or the three of Production."""
    _set_required(monkeypatch)
    _set_wompi_keys(
        monkeypatch,
        **{name: value.replace("test", environment) for name, value in WOMPI_KEYS.items()},
    )
    monkeypatch.setenv("PAYMENT_GATEWAY", "wompi")

    assert Settings(_env_file=None).payment_gateway == "wompi"


def test_the_fake_gateway_needs_no_wompi_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Edge case (B1): an environment that has not changed its gateway starts without the keys,
    as develop does after the merge."""
    _set_required(monkeypatch)
    _clear(monkeypatch, ("payment_gateway", *WOMPI_KEYS))

    assert Settings(_env_file=None).payment_gateway == "fake"


@pytest.mark.parametrize(
    ("changes", "named"),
    [
        ({"wompi_public_key": ""}, {"WOMPI_PUBLIC_KEY"}),
        ({"wompi_integrity_secret": ""}, {"WOMPI_INTEGRITY_SECRET"}),
        ({"wompi_events_secret": ""}, {"WOMPI_EVENTS_SECRET"}),
        ({"wompi_public_key": "prv_test_sentinel"}, {"WOMPI_PUBLIC_KEY"}),
        ({"wompi_events_secret": "prod_events_sentinel"}, {"WOMPI_EVENTS_SECRET"}),
        (
            {
                "wompi_integrity_secret": "test_events_sentinel",
                "wompi_events_secret": "test_integrity_sentinel",
            },
            {"WOMPI_INTEGRITY_SECRET", "WOMPI_EVENTS_SECRET"},
        ),
    ],
    ids=[
        "no-public-key",
        "no-integrity-secret",
        "no-events-secret",
        "private-key-instead-of-public",
        "secret-of-another-environment",
        "secrets-swapped",
    ],
)
def test_wompi_does_not_start_with_a_wrong_key(
    monkeypatch: pytest.MonkeyPatch, changes: dict[str, str], named: set[str]
) -> None:
    """Unhappy path: one error that names the wrong variables, only them, and no value."""
    _set_required(monkeypatch)
    _set_wompi_keys(monkeypatch, **changes)
    monkeypatch.setenv("PAYMENT_GATEWAY", "wompi")

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    [error] = exc_info.value.errors()
    assert (error["type"], error["loc"]) == ("value_error", ())
    assert {name.upper() for name in WOMPI_KEYS if name.upper() in error["msg"]} == named
    assert "sentinel" not in str(exc_info.value)


def test_wompi_does_not_start_without_any_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Unhappy path: only the gateway was changed; the error names the three variables."""
    _set_required(monkeypatch)
    _clear(monkeypatch, tuple(WOMPI_KEYS))
    monkeypatch.setenv("PAYMENT_GATEWAY", "wompi")

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert all(name.upper() in str(exc_info.value) for name in WOMPI_KEYS)


@pytest.mark.parametrize(
    ("frontend_url", "expected"),
    [
        ("https://front.example/#", "https://front.example/#/mis-reservas"),
        ("https://front.example/#/", "https://front.example/#/mis-reservas"),
        ("https://front.example", "https://front.example/mis-reservas"),
    ],
    ids=["hash", "hash-and-slash", "no-hash"],
)
def test_payment_return_url_is_the_reservations_page_of_the_client(
    monkeypatch: pytest.MonkeyPatch, frontend_url: str, expected: str
) -> None:
    """Happy path: the return is built on FRONTEND_URL, which is the one that brings the /#."""
    _set_required(monkeypatch)
    monkeypatch.setenv("PAYMENT_RETURN_ENABLED", "true")
    monkeypatch.setenv("FRONTEND_URL", frontend_url)

    assert Settings(_env_file=None).payment_return_url == expected


def test_there_is_no_payment_return_url_with_the_return_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Edge case: with the return off there is no address, whatever FRONTEND_URL says."""
    _set_required(monkeypatch)
    monkeypatch.setenv("PAYMENT_RETURN_ENABLED", "false")
    monkeypatch.setenv("FRONTEND_URL", "https://front.example/#")

    assert Settings(_env_file=None).payment_return_url is None


@pytest.mark.parametrize("value", ["local", ""])
def test_payment_return_rejects_a_value_that_is_not_a_boolean(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """Unhappy path: a switch that is neither on nor off stops the app, naming the field."""
    _set_required(monkeypatch)
    monkeypatch.setenv("PAYMENT_RETURN_ENABLED", value)

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [
        ("bool_parsing", ("payment_return_enabled",))
    ]


@pytest.mark.parametrize("path", ["", "/#"], ids=["no-hash", "hash"])
@pytest.mark.parametrize("host", ["localhost", "127.0.0.1"])
def test_wompi_does_not_start_with_a_return_to_a_local_client(
    monkeypatch: pytest.MonkeyPatch, host: str, path: str
) -> None:
    """Unhappy path (BE-105): Wompi refuses a page that returns to this machine, so the app does
    not start: one error that names the two variables and not the address."""
    _set_required(monkeypatch)
    _set_wompi_keys(monkeypatch)
    monkeypatch.setenv("PAYMENT_GATEWAY", "wompi")
    monkeypatch.setenv("PAYMENT_RETURN_ENABLED", "true")
    monkeypatch.setenv("FRONTEND_URL", f"http://{host}:3000{path}")

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    [error] = exc_info.value.errors()
    assert (error["type"], error["loc"]) == ("value_error", ())
    assert "PAYMENT_RETURN_ENABLED" in error["msg"]
    assert "FRONTEND_URL" in error["msg"]
    assert host not in str(exc_info.value)


@pytest.mark.parametrize(
    ("gateway", "return_enabled", "frontend_url"),
    [
        ("fake", "true", "http://localhost:3000/#"),
        ("wompi", "false", "http://localhost:3000/#"),
        ("wompi", "true", "https://front.example/#"),
    ],
    ids=["fake-gateway", "return-off", "public-client"],
)
def test_the_app_starts_when_wompi_gets_no_local_return(
    monkeypatch: pytest.MonkeyPatch, gateway: str, return_enabled: str, frontend_url: str
) -> None:
    """Edge case: only Wompi, with the return on and a local client, stops the app."""
    _set_required(monkeypatch)
    _set_wompi_keys(monkeypatch)
    monkeypatch.setenv("PAYMENT_GATEWAY", gateway)
    monkeypatch.setenv("PAYMENT_RETURN_ENABLED", return_enabled)
    monkeypatch.setenv("FRONTEND_URL", frontend_url)

    settings = Settings(_env_file=None)

    assert (settings.payment_gateway, settings.payment_return_enabled, settings.frontend_url) == (
        gateway,
        return_enabled == "true",
        frontend_url,
    )


def test_mail_sender_defaults_to_mail_username(monkeypatch: pytest.MonkeyPatch) -> None:
    """Edge case: with no mail_from, the sender is the SMTP account."""
    _set_required(monkeypatch)
    monkeypatch.setenv("MAIL_USERNAME", "account@test.com")
    monkeypatch.delenv("MAIL_FROM", raising=False)

    assert Settings(_env_file=None).mail_sender == "account@test.com"


def test_mail_sender_is_mail_from_when_set(monkeypatch: pytest.MonkeyPatch) -> None:
    """Happy path: mail_from, when set, is the sender."""
    _set_required(monkeypatch)
    monkeypatch.setenv("MAIL_USERNAME", "account@test.com")
    monkeypatch.setenv("MAIL_FROM", "sender@test.com")

    assert Settings(_env_file=None).mail_sender == "sender@test.com"


def test_env_file_ignores_unknown_keys_and_expands_references(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Edge case: the repository .env shape (extra keys, ${VAR} references) is read as is."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        "POSTGRES_USER=u\n"
        "POSTGRES_PASSWORD=p\n"
        "POSTGRES_HOST=h\n"
        "POSTGRES_PORT=5432\n"
        "POSTGRES_DB=d\n"
        "DATABASE_URL=postgresql+asyncpg://${POSTGRES_USER}:${POSTGRES_PASSWORD}"
        "@${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB}\n",
        encoding="utf-8",
    )
    _set_required(monkeypatch)
    monkeypatch.delenv("DATABASE_URL")

    settings = Settings(_env_file=env_file)

    assert settings.database_url == "postgresql+asyncpg://u:p@h:5432/d"


def test_process_environment_beats_env_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Edge case: a process environment variable takes priority over the same key in the file."""
    env_file = tmp_path / ".env"
    env_file.write_text("JWT_SECRET_KEY=from-file-key\n", encoding="utf-8")
    _set_required(monkeypatch)
    monkeypatch.setenv("JWT_SECRET_KEY", "from-process-key")

    assert Settings(_env_file=env_file).jwt_secret_key == "from-process-key"


def test_database_settings_need_only_the_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    """Happy path: migrations read the database URL alone; the whole Settings needs more."""
    others = tuple(name for name in REQUIRED if name != "database_url")
    _clear(monkeypatch, others)
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://u:p@localhost:5432/db")

    assert (
        DatabaseSettings(_env_file=None).database_url
        == "postgresql+asyncpg://u:p@localhost:5432/db"
    )
    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)
    assert {e["loc"] for e in exc_info.value.errors()} == {(name,) for name in others}


@pytest.mark.parametrize("getter", [get_settings, get_database_settings])
def test_settings_getters_are_cached(getter: Callable[[], DatabaseSettings]) -> None:
    """Happy path: each getter builds its settings once and then returns the same instance."""
    assert getter() is getter()


def test_env_file_is_the_repository_root_dotenv() -> None:
    """Edge case: the .env path depends on the module location, not on the working directory."""
    assert Path(__file__).resolve().parents[1] / ".env" == ENV_FILE


def test_suite_settings_come_from_the_test_environment_not_from_dotenv() -> None:
    """Edge case: the root conftest.py fixes every setting, so no local .env value gets in."""
    assert get_settings() == Settings(_env_file=None)


def test_validation_errors_do_not_echo_values(monkeypatch: pytest.MonkeyPatch) -> None:
    """Unhappy path: a startup failure names fields but never prints the values already read."""
    _clear(monkeypatch, ALL_FIELDS)
    monkeypatch.setenv("JWT_SECRET_KEY", "leak-sentinel-value")

    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)

    assert "leak-sentinel-value" not in str(exc_info.value)


def test_env_example_is_a_valid_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    """Happy path: .env.example, copied as is to .env, is a configuration the app loads."""
    _clear(monkeypatch, ALL_FIELDS)

    settings = Settings(_env_file=ENV_EXAMPLE)

    assert (
        settings.algorithm,
        settings.access_token_expire_minutes,
        settings.verification_token_expire_minutes,
        settings.verification_resend_interval_seconds,
        settings.password_reset_token_expire_minutes,
        settings.password_reset_interval_seconds,
    ) == ("HS256", 30, 15, 60, 15, 60)


def test_env_example_documents_every_setting() -> None:
    """Edge case: every Settings field has its upper-case key in .env.example."""
    assert {n.upper() for n in Settings.model_fields} <= set(dotenv_values(ENV_EXAMPLE))


def test_test_environment_fixes_every_setting() -> None:
    """Edge case: the root conftest.py gives every Settings field a test value (ADR-0013, 6)."""
    test_environment = runpy.run_path(str(ROOT_CONFTEST))["TEST_ENVIRONMENT"]

    assert {n.upper() for n in Settings.model_fields} <= set(test_environment)


@pytest.mark.parametrize("field", tuple(BOOTSTRAP_VALUES))
def test_missing_bootstrap_variable_fails_naming_it(
    monkeypatch: pytest.MonkeyPatch, field: str
) -> None:
    """Unhappy path: the bootstrap command needs every credential; a missing one is named."""
    _set_bootstrap(monkeypatch)
    monkeypatch.delenv(field.upper())

    with pytest.raises(ValidationError) as exc_info:
        SuperadminBootstrapSettings(_env_file=None)

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [("missing", (field,))]


def test_bootstrap_settings_need_no_web_app_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    """Happy path: the command runs without the JWT, mail and storage secrets of the web app."""
    _clear(monkeypatch, REQUIRED)
    _set_bootstrap(monkeypatch)

    settings = SuperadminBootstrapSettings(_env_file=None)

    assert set(SuperadminBootstrapSettings.model_fields) == set(BOOTSTRAP_VALUES)
    assert settings.superadmin_cedula == "900000001"
    assert settings.superadmin_password.get_secret_value() == "Bootstrap-sentinel-1"


def test_bootstrap_password_never_shows_in_repr(monkeypatch: pytest.MonkeyPatch) -> None:
    """Edge case: printing or logging the settings object never reveals the password."""
    _set_bootstrap(monkeypatch)

    settings = SuperadminBootstrapSettings(_env_file=None)

    assert "Bootstrap-sentinel-1" not in repr(settings)
    assert "Bootstrap-sentinel-1" not in str(settings.model_dump())


def test_bootstrap_validation_errors_do_not_echo_values(monkeypatch: pytest.MonkeyPatch) -> None:
    """Unhappy path: a missing credential fails without printing the password already read."""
    _set_bootstrap(monkeypatch)
    monkeypatch.delenv("SUPERADMIN_EMAIL")

    with pytest.raises(ValidationError) as exc_info:
        SuperadminBootstrapSettings(_env_file=None)

    assert "Bootstrap-sentinel-1" not in str(exc_info.value)


def test_env_example_documents_every_bootstrap_variable() -> None:
    """Edge case: every SuperadminBootstrapSettings field has its upper-case key in .env.example."""
    assert {n.upper() for n in SuperadminBootstrapSettings.model_fields} <= set(
        dotenv_values(ENV_EXAMPLE)
    )


def test_env_example_password_is_not_a_usable_credential(monkeypatch: pytest.MonkeyPatch) -> None:
    """Edge case: the example password, copied as is, fails the account rules (ADR-0015)."""
    _clear(monkeypatch, tuple(BOOTSTRAP_VALUES))
    settings = SuperadminBootstrapSettings(_env_file=ENV_EXAMPLE)

    with pytest.raises(ValidationError) as exc_info:
        UserCreateByAdmin(
            cedula=settings.superadmin_cedula,
            email=settings.superadmin_email,
            first_name=settings.superadmin_first_name,
            last_name=settings.superadmin_last_name,
            password=settings.superadmin_password.get_secret_value(),
            data_consent=True,
            role=UserRole.superadmin,
            is_active=True,
        )

    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [
        ("value_error", ("password",))
    ]
