"""Suite-wide test configuration, loaded by pytest before tests/conftest.py imports the app.

The app reads its settings once (app/core/config.py, ADR-0013). Every setting is fixed here, before
anything imports the app, so the suite never depends on a developer's .env file or on CI variables:
process environment variables take priority over the .env file.
"""

import os

TEST_ENVIRONMENT = {
    "DATABASE_URL": "sqlite+aiosqlite:///:memory:",
    "JWT_SECRET_KEY": "test-only-jwt-secret-key-not-for-production",
    "ALGORITHM": "HS256",
    "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
    "VERIFICATION_TOKEN_EXPIRE_MINUTES": "15",
    "VERIFICATION_RESEND_INTERVAL_SECONDS": "60",
    "PASSWORD_RESET_TOKEN_EXPIRE_MINUTES": "15",
    "PASSWORD_RESET_INTERVAL_SECONDS": "60",
    "RESERVATION_PAYMENT_MINUTES": "30",
    "UNPAID_RESERVATIONS_LIMIT": "3",
    "UNPAID_RESERVATIONS_WINDOW_HOURS": "24",
    "PAYMENT_GATEWAY": "fake",
    "PAYMENT_EVENTS_SECRET": "test-only-payment-events-secret",
    # Invented: only their prefixes are Wompi's (ADR-0035).
    "WOMPI_PUBLIC_KEY": "pub_test_invented-for-the-suite",
    "WOMPI_INTEGRITY_SECRET": "test_integrity_invented-for-the-suite",
    "WOMPI_EVENTS_SECRET": "test_events_invented-for-the-suite",
    # Off because FRONTEND_URL is localhost here: with Wompi, the app would not start (ADR-0046).
    "PAYMENT_RETURN_ENABLED": "false",
    "MAIL_USERNAME": "smtp-account@test.com",
    "MAIL_PASSWORD": "test-mail-password",
    "MAIL_FROM": "sender@test.com",
    "MAIL_PORT": "465",
    "MAIL_SERVER": "smtp.test.com",
    "AZURE_STORAGE_CONNECTION_STRING": "UseDevelopmentStorage=true",
    "AZURE_CONTAINER_NAME": "ecotur-images",
    "AZURE_TEMPORAL_CONTAINER_NAME": "temp-ecotur-images",
    "FRONTEND_URL": "http://localhost:3000",
    "CORS_ORIGINS": "http://localhost:3000",
}

os.environ.update(TEST_ENVIRONMENT)
