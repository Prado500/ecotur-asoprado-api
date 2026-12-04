import itertools
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import create_autospec, patch

import jwt
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_storage_client
from app.core.config import get_settings
from app.core.security import create_access_token
from app.core.storage import AzureStorageClient
from app.db.database import Base, get_db
from app.main import app
from app.models.user import User, UserRole

DATABASE_URL_TEST = "sqlite+aiosqlite:///:memory:"

# StaticPool allows for the in-memory database to exist until the test session is over.
engine_test = create_async_engine(
    DATABASE_URL_TEST, poolclass=StaticPool, connect_args={"check_same_thread": False}
)


@event.listens_for(engine_test.sync_engine, "connect")
def enforce_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
    """Turns on foreign-key enforcement on each connection of the suite's SQLite engine.

    SQLite ignores FOREIGN KEY clauses unless the connection asks for them; PostgreSQL always
    enforces them. With this, a key that points at no row and an ON DELETE rule behave in the
    suite as they do in production (BE-19).

    Args:
        dbapi_connection: The driver connection SQLAlchemy has just opened.
        _connection_record: SQLAlchemy's pool record for that connection; unused.
    """
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


TestingSessionLocal = async_sessionmaker(
    bind=engine_test,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """
    This function is executed before each test (as it creates the database tables)
    and after each test (to perform database table deletion).

    It guarantees each test counts on a clean database.

    Yields:
        None: control passes to the test while the tables exist.
    """
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session():
    """
    Yields the test's own database session, for arranging data and reading state.

    The app never receives this session: each request gets its own (see client).

    Yields:
        AsyncSession: the test's own session; it closes when the test ends.
    """
    async with TestingSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def client():
    """
    Runs an async HTTP client (httpx) against the app, with one session per request.

    The get_db override opens a fresh TestingSessionLocal session for each request
    and closes it afterwards, apart from db_session, as get_db does in production
    (ADR-0011). Every test follows two rules:

    1. Commit before the request: data the test arranges is committed before the
       client is called (persist_user already does it).
    2. Refresh after: any object the test already holds is re-read with
       `await db_session.refresh(obj)` after the request.

    Yields:
        AsyncClient: the client bound to the app; the overrides are cleared on exit.
    """

    async def override_get_db():
        async with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(autouse=True)
def override_azure_storage_client():
    """
    Overwrites the AzureStorageClient dependency globally for all tests.

    No test instantiates the real cloud client, so there is no real HTTP egress.
    The double is autospecced on the adapter: it is an AzureStorageClient instance,
    it has no attribute the adapter lacks, and a call off a method's signature
    raises TypeError, so renaming or re-signing an adapter method breaks the tests.

    Yields:
        None: the double stays installed until the test ends.
    """
    mock_client = create_autospec(AzureStorageClient, instance=True)

    # I/O coroutines
    mock_client.upload_image.return_value = (
        "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/fake_image.jpg"
    )
    mock_client.delete_image.return_value = None

    # Simulating Azure's Copy & Delete promotion behavior dynamically
    async def mock_promote(url: str) -> str:
        return url.replace("temp-ecotur-images", "ecotur-images")

    mock_client.promote_to_permanent.side_effect = mock_promote

    # URL classification by prefix, mirroring the real adapter
    cdn_prefix = "https://ecoturasopradocdn2026.blob.core.windows.net/"
    mock_client.is_temporal_url.side_effect = lambda url: url.startswith(
        f"{cdn_prefix}temp-ecotur-images/"
    )
    mock_client.is_permanent_url.side_effect = lambda url: url.startswith(
        f"{cdn_prefix}ecotur-images/"
    )

    app.dependency_overrides[get_storage_client] = lambda: mock_client

    yield

    app.dependency_overrides.pop(get_storage_client, None)


@pytest.fixture(autouse=True)
def mock_send_email():
    """
    Replaces the verification email dispatch in the user router for every test.

    No test opens an SMTP connection. The double is autospecced on
    send_verification_email, so a call off its signature raises TypeError when
    awaited. Tests that check the dispatch request this fixture by name.

    Yields:
        The autospecced stand-in for send_verification_email.
    """
    with patch("app.api.routers.user.send_verification_email", autospec=True) as mock:
        yield mock


# ==========================================
# CENTRALIZED USER/TEST-DATA FACTORIES
# (Authorization refactor suite)
# ==========================================

_USER_FACTORY_COUNTER = itertools.count()


@pytest.fixture
def make_user():
    """
    Centralized factory that builds non-persisted User ORM entities.

    Generates unique cedula/email identifiers per invocation so the same
    factory can be reused across pure unit tests (no DB) and integration
    tests (persisted through the session) without collisions.

    Returns:
        Callable[..., User]: Factory producing a User with English-safe
        defaults; keyword overrides customize role, is_active, deleted_at
        or any other scalar column.
    """

    def _make_user(
        *,
        role: UserRole = UserRole.tourist,
        is_active: bool = True,
        deleted_at=None,
        **overrides,
    ) -> User:
        sequence = next(_USER_FACTORY_COUNTER)
        return User(
            cedula=overrides.pop("cedula", f"{1000000000 + sequence}"),
            email=overrides.pop("email", f"user{sequence}@test.com"),
            first_name=overrides.pop("first_name", "John"),
            last_name=overrides.pop("last_name", "Doe"),
            phone=overrides.pop("phone", None),
            password_hash=overrides.pop("password_hash", "test-hash"),
            role=role,
            data_consent=overrides.pop("data_consent", True),
            is_active=is_active,
            deleted_at=deleted_at,
            **overrides,
        )

    return _make_user


@pytest.fixture
def make_token():
    """
    Centralized factory that signs a real JWT access token for a given User.

    Returns:
        Callable[..., str]: Factory producing a signed bearer token with
        the user's email and role as claims, plus the access scope that
        create_access_token always sets; expires_delta overrides the
        default lifespan, and a negative one yields an already expired token.
        A token with another scope, or with none, comes from sign_claims.
    """

    def _make_token(user: User, *, expires_delta: timedelta | None = None) -> str:
        claims: dict[str, Any] = {"sub": user.email, "role": user.role.value}
        return create_access_token(data=claims, expires_delta=expires_delta)

    return _make_token


@pytest.fixture
def sign_claims():
    """
    Centralized factory that signs the given claims as they are, with the app's key.

    For the tokens the producers of app/core/security.py never sign: an access
    token with no scope, as they were signed before BE-42, or an expired
    verification token. Only exp is added; every other claim is the caller's.

    Returns:
        Callable[..., str]: Factory taking the claims and a keyword-only
        expires_delta (negative for an already expired token) and producing
        a JWT signed with the settings' key and algorithm.
    """

    def _sign_claims(claims: dict[str, Any], *, expires_delta: timedelta) -> str:
        settings = get_settings()
        payload = {**claims, "exp": datetime.now(UTC) + expires_delta}
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.algorithm)

    return _sign_claims


@pytest.fixture
def make_auth_headers(make_token):
    """
    Centralized factory that builds Authorization headers for a given User.

    Returns:
        Callable[[User], dict]: Factory producing a ready-to-use header dict
        embedding a freshly signed bearer token.
    """

    def _make_auth_headers(user: User) -> dict:
        return {"Authorization": f"Bearer {make_token(user)}"}

    return _make_auth_headers


@pytest_asyncio.fixture
async def persist_user(db_session, make_user):
    """
    Centralized factory that builds and persists a User in the test database.

    Returns:
        Callable[..., User]: Async factory producing a refreshed, persisted
        User entity; keyword overrides are forwarded to make_user.
    """

    async def _persist(**overrides) -> User:
        user: User = make_user(**overrides)
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        return user

    return _persist
