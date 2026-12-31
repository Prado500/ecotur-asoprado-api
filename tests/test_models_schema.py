"""Characterization test: freezes the database schema declared by ``app.models``.

The expected values below are literals on purpose. Deriving them from ``Base.metadata`` or from
the Alembic migrations at run time would make the test agree with itself. Every column type is
compiled for the PostgreSQL dialect, so ENUM names, JSONB and NUMERIC(10, 2) are compared as
PostgreSQL sees them and not as SQLite does.
"""

from typing import Any, NamedTuple

import pytest
from sqlalchemy import CheckConstraint, Column, ColumnDefault, DefaultClause, Enum, inspect
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.schema import CreateIndex

import app.models  # noqa: F401  # registers every table on Base.metadata
from app.db.database import Base
from app.models.reservation import Reservation
from app.models.service import ServiceCategory, ServiceImage, TouristService
from app.models.user import User, UserRole

PG = postgresql.dialect()

TZ = "TIMESTAMP WITH TIME ZONE"


class FrozenColumn(NamedTuple):
    """Normalized, comparable description of one declared column."""

    sql_type: str
    nullable: bool = False
    primary_key: bool = False
    indexed: bool = False
    unique: bool = False
    server_default: str | None = None
    default: object = None
    foreign_key: tuple[str, str | None] | None = None
    onupdate: str | None = None


def _describe(column: Column[Any]) -> FrozenColumn:
    """Reduce a declared column to the schema facts that must not drift.

    Args:
        column: Column taken from ``Base.metadata``.

    Returns:
        The frozen description, with the type compiled for PostgreSQL.
    """
    server_default = column.server_default
    default = column.default
    foreign_key = next(iter(column.foreign_keys), None)
    onupdate = column.onupdate
    return FrozenColumn(
        sql_type=column.type.compile(dialect=PG),
        nullable=bool(column.nullable),
        primary_key=column.primary_key,
        indexed=bool(column.index),
        unique=bool(column.unique),
        server_default=(
            str(server_default.arg) if isinstance(server_default, DefaultClause) else None
        ),
        default=default.arg if isinstance(default, ColumnDefault) else None,
        foreign_key=(
            (foreign_key.target_fullname, foreign_key.ondelete) if foreign_key is not None else None
        ),
        onupdate=str(onupdate.arg) if isinstance(onupdate, ColumnDefault) else None,
    )


EXPECTED: dict[str, dict[str, FrozenColumn]] = {
    "users": {
        "id": FrozenColumn("INTEGER", primary_key=True),
        "cedula": FrozenColumn("VARCHAR(13)", indexed=True, unique=True),
        "email": FrozenColumn("VARCHAR(150)", indexed=True, unique=True),
        "password_hash": FrozenColumn("VARCHAR(255)"),
        "first_name": FrozenColumn("VARCHAR(100)"),
        "last_name": FrozenColumn("VARCHAR(100)"),
        "phone": FrozenColumn("VARCHAR(20)", nullable=True),
        "role": FrozenColumn("user_role", default=UserRole.tourist),
        "data_consent": FrozenColumn("BOOLEAN", default=False),
        "is_active": FrozenColumn("BOOLEAN", default=False),
        "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
        "deleted_at": FrozenColumn(TZ, nullable=True),
        "email_verified_at": FrozenColumn(TZ, nullable=True),
        "verification_sent_at": FrozenColumn(TZ, nullable=True),
        "password_reset_sent_at": FrozenColumn(TZ, nullable=True),
        "terms_accepted_at": FrozenColumn(TZ, nullable=True),
        "accepted_terms_version": FrozenColumn("VARCHAR(40)", nullable=True),
        "privacy_policy_accepted_at": FrozenColumn(TZ, nullable=True),
        "accepted_privacy_policy_version": FrozenColumn("VARCHAR(40)", nullable=True),
        "search_text": FrozenColumn("TEXT"),
    },
    "tourist_services": {
        "id": FrozenColumn("INTEGER", primary_key=True),
        "name": FrozenColumn("VARCHAR(150)"),
        "description": FrozenColumn("TEXT", nullable=True),
        "category": FrozenColumn("servicecategory", default=ServiceCategory.otro),
        "base_price": FrozenColumn("NUMERIC(10, 2)"),
        "party_size": FrozenColumn("INTEGER"),
        "availability_mode": FrozenColumn("availability_mode"),
        "min_lead_days": FrozenColumn("INTEGER", server_default="1"),
        "is_available": FrozenColumn("BOOLEAN", default=False),
        "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
        "deleted_at": FrozenColumn(TZ, nullable=True),
    },
    "service_images": {
        "id": FrozenColumn("INTEGER", primary_key=True),
        "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "CASCADE")),
        "image_url": FrozenColumn("TEXT"),
        "is_primary": FrozenColumn("BOOLEAN", nullable=True, default=False),
        "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
    },
    "service_availability_windows": {
        "id": FrozenColumn("INTEGER", primary_key=True),
        "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "CASCADE")),
        "start_date": FrozenColumn("DATE"),
        "end_date": FrozenColumn("DATE"),
    },
    "service_daily_views": {
        "service_id": FrozenColumn(
            "INTEGER", primary_key=True, foreign_key=("tourist_services.id", "RESTRICT")
        ),
        "view_date": FrozenColumn("DATE", primary_key=True),
        "views": FrozenColumn("INTEGER"),
    },
    "reservations": {
        "id": FrozenColumn("INTEGER", primary_key=True),
        "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "RESTRICT")),
        "user_id": FrozenColumn("INTEGER", foreign_key=("users.id", "RESTRICT")),
        "reservation_date": FrozenColumn("DATE"),
        "status": FrozenColumn("reservation_status"),
        "total_amount": FrozenColumn("NUMERIC(10, 2)"),
        "party_size_snapshot": FrozenColumn("INTEGER"),
        "expires_at": FrozenColumn(TZ),
        "created_at": FrozenColumn(TZ, server_default="now()"),
        "updated_at": FrozenColumn(TZ, server_default="now()", onupdate="now()"),
        "refund_amount": FrozenColumn("NUMERIC(10, 2)", nullable=True),
        "refunded_at": FrozenColumn(TZ, nullable=True),
        "refund_receipt": FrozenColumn("VARCHAR(100)", nullable=True),
    },
    "payment_attempts": {
        "id": FrozenColumn("INTEGER", primary_key=True),
        "reservation_id": FrozenColumn("INTEGER", foreign_key=("reservations.id", "RESTRICT")),
        "reference": FrozenColumn("VARCHAR(64)", indexed=True),
        "status": FrozenColumn("payment_status"),
        "amount": FrozenColumn("NUMERIC(10, 2)"),
        "gateway_transaction_id": FrozenColumn(
            "VARCHAR(64)", nullable=True, indexed=True, unique=True
        ),
        "payment_method": FrozenColumn("VARCHAR(50)", nullable=True),
        "refund_due": FrozenColumn("BOOLEAN", default=False),
        "created_at": FrozenColumn(TZ, server_default="now()"),
        "settled_at": FrozenColumn(TZ, nullable=True),
    },
    "audit_logs": {
        "id": FrozenColumn("INTEGER", primary_key=True),
        "entity_name": FrozenColumn("VARCHAR(50)", indexed=True),
        "entity_id": FrozenColumn("VARCHAR(50)", indexed=True),
        "action": FrozenColumn("audit_action_enum"),
        "changes": FrozenColumn("JSONB", nullable=True),
        "performed_by": FrozenColumn("VARCHAR(50)", indexed=True),
        "timestamp": FrozenColumn(TZ, nullable=True, server_default="now()", indexed=True),
    },
}

EXPECTED_ENUMS: dict[str, list[str]] = {
    "user_role": ["superadmin", "admin", "tourist"],
    "servicecategory": ["agroturismo", "recreacional", "metalmecanico", "otro"],
    "availability_mode": ["always", "date_ranges"],
    "reservation_status": ["pending", "confirmed", "cancelled", "expired"],
    "payment_status": ["pending", "approved", "declined", "voided", "error"],
    "audit_action_enum": ["CREATE", "UPDATE", "SOFT_DELETE", "RECOVER", "ACTIVATE", "DEACTIVATE"],
}

# The CHECK constraints, by table: alembic check does not compare them (ADR-0016), so this test
# and pg_constraint on PostgreSQL are what notice one that goes missing.
EXPECTED_CHECKS: dict[str, dict[str, str]] = {
    "users": {
        "ck_users_email_lowercase": "email = lower(email)",
        "ck_users_terms_accepted_with_version": (
            "(terms_accepted_at IS NULL) = (accepted_terms_version IS NULL)"
        ),
        "ck_users_privacy_policy_accepted_with_version": (
            "(privacy_policy_accepted_at IS NULL) = (accepted_privacy_policy_version IS NULL)"
        ),
    },
    "tourist_services": {"ck_tourist_services_min_lead_days_at_least_one": "min_lead_days >= 1"},
    "service_availability_windows": {
        "ck_service_availability_windows_end_not_before_start": "end_date >= start_date"
    },
    "reservations": {
        "ck_reservations_refund_amount_positive": "refund_amount > 0",
        "ck_reservations_refund_only_if_cancelled": (
            "refund_amount IS NULL OR status = 'cancelled'"
        ),
        "ck_reservations_refunded_with_receipt": (
            "(refunded_at IS NULL) = (refund_receipt IS NULL)"
        ),
        "ck_reservations_refunded_only_if_due": (
            "refunded_at IS NULL OR refund_amount IS NOT NULL"
        ),
    },
    "payment_attempts": {
        "ck_payment_attempts_amount_positive": "amount > 0",
        "ck_payment_attempts_refund_only_if_approved": "status = 'approved' OR NOT refund_due",
    },
}

# ADR-0002: one live reservation per service and date. Both dialects get the same WHERE, so the
# suite on SQLite enforces the index PostgreSQL has (BE-31).
EXPECTED_LIVE_RESERVATION_INDEX = (
    "CREATE UNIQUE INDEX uq_reservation_active_service_date ON reservations "
    "(service_id, reservation_date) WHERE status IN ('pending', 'confirmed')"
)

# ADR-0028: one unpaid reservation per tourist, with the same WHERE on both dialects.
EXPECTED_UNPAID_RESERVATION_INDEX = (
    "CREATE UNIQUE INDEX uq_reservation_one_pending_per_user ON reservations (user_id) "
    "WHERE status = 'pending'"
)


# ADR-0034: a reservation keeps one approved payment; another approval waits to be refunded.
EXPECTED_KEPT_APPROVAL_INDEX = (
    "CREATE UNIQUE INDEX uq_payment_attempt_one_kept_approval ON payment_attempts "
    "(reservation_id) WHERE status = 'approved' AND NOT refund_due"
)

# ADR-0034: a reservation has one attempt without a result at most; the open one is given back.
EXPECTED_ONE_PENDING_INDEX = (
    "CREATE UNIQUE INDEX uq_payment_attempt_one_pending ON payment_attempts "
    "(reservation_id) WHERE status = 'pending'"
)


def test_metadata_holds_exactly_the_frozen_tables() -> None:
    assert set(Base.metadata.tables) == set(EXPECTED)


@pytest.mark.parametrize("table_name", sorted(EXPECTED))
def test_table_columns_match_the_frozen_schema(table_name: str) -> None:
    table = Base.metadata.tables[table_name]

    described = {column.name: _describe(column) for column in table.columns}

    assert described == EXPECTED[table_name]


def test_enum_types_keep_their_postgres_names_and_labels() -> None:
    found: dict[str, list[str]] = {}
    for table in Base.metadata.tables.values():
        for column in table.columns:
            if isinstance(column.type, Enum) and column.type.name is not None:
                found[column.type.name] = list(column.type.enums)

    assert found == EXPECTED_ENUMS


@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
def test_live_reservation_index_compiles_with_its_where(dialect: Any) -> None:
    indexes = {str(index.name): index for index in Base.metadata.tables["reservations"].indexes}

    ddl = CreateIndex(indexes["uq_reservation_active_service_date"]).compile(dialect=dialect)

    assert str(ddl) == EXPECTED_LIVE_RESERVATION_INDEX


@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
def test_unpaid_reservation_index_compiles_with_its_where(dialect: Any) -> None:
    indexes = {str(index.name): index for index in Base.metadata.tables["reservations"].indexes}

    ddl = CreateIndex(indexes["uq_reservation_one_pending_per_user"]).compile(dialect=dialect)

    assert str(ddl) == EXPECTED_UNPAID_RESERVATION_INDEX


def test_reservations_have_exactly_their_two_indexes() -> None:
    """Both partial unique indexes, and none on id: the primary key has its own (BE-80)."""
    indexes = Base.metadata.tables["reservations"].indexes

    assert sorted(str(index.name) for index in indexes) == [
        "uq_reservation_active_service_date",
        "uq_reservation_one_pending_per_user",
    ]


@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
def test_kept_approval_index_compiles_with_its_where(dialect: Any) -> None:
    indexes = {str(index.name): index for index in Base.metadata.tables["payment_attempts"].indexes}

    ddl = CreateIndex(indexes["uq_payment_attempt_one_kept_approval"]).compile(dialect=dialect)

    assert str(ddl) == EXPECTED_KEPT_APPROVAL_INDEX


@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
def test_one_pending_index_compiles_with_its_where(dialect: Any) -> None:
    indexes = {str(index.name): index for index in Base.metadata.tables["payment_attempts"].indexes}

    ddl = CreateIndex(indexes["uq_payment_attempt_one_pending"]).compile(dialect=dialect)

    assert str(ddl) == EXPECTED_ONE_PENDING_INDEX


def test_payment_attempts_have_exactly_their_four_indexes() -> None:
    """The gateway's transaction once, one kept approval and one attempt without a result
    (BE-16); the reference indexed, not unique: it may have several rows (BE-91)."""
    indexes = Base.metadata.tables["payment_attempts"].indexes

    assert sorted((str(index.name), bool(index.unique)) for index in indexes) == [
        ("ix_payment_attempts_gateway_transaction_id", True),
        ("ix_payment_attempts_reference", False),
        ("uq_payment_attempt_one_kept_approval", True),
        ("uq_payment_attempt_one_pending", True),
    ]


def test_no_index_repeats_a_primary_key() -> None:
    """A primary key is indexed by its own constraint; one more index on it is a copy (BE-80)."""
    repeated = [
        str(index.name)
        for table in Base.metadata.tables.values()
        for index in table.indexes
        if [column.name for column in index.columns]
        == [column.name for column in table.primary_key.columns]
    ]

    assert repeated == []


def test_check_constraints_keep_their_names_and_conditions() -> None:
    found: dict[str, dict[str, str]] = {}
    for table in Base.metadata.tables.values():
        for constraint in table.constraints:
            if isinstance(constraint, CheckConstraint):
                found.setdefault(table.name, {})[str(constraint.name)] = str(constraint.sqltext)

    assert found == EXPECTED_CHECKS


def test_service_relationships_keep_target_direction_and_cascade() -> None:
    images = inspect(TouristService).relationships["images"]
    service = inspect(ServiceImage).relationships["service"]

    assert images.mapper.class_ is ServiceImage
    assert images.uselist is True
    assert images.back_populates == "service"
    assert set(images.cascade) == {
        "save-update",
        "merge",
        "refresh-expire",
        "expunge",
        "delete",
        "delete-orphan",
    }
    assert service.mapper.class_ is TouristService
    assert service.uselist is False
    assert service.back_populates == "images"
    assert set(service.cascade) == {"save-update", "merge"}


def test_reservation_reads_its_tourist_without_cascading_to_it() -> None:
    user = inspect(Reservation).relationships["user"]

    assert user.mapper.class_ is User
    assert user.uselist is False
    assert user.back_populates is None
    assert set(user.cascade) == {"save-update", "merge"}


def test_service_images_load_in_stored_order() -> None:
    """The images load by id, so a package lists them as stored on any database (BE-38, R1)."""
    order_by = inspect(TouristService).relationships["images"].order_by

    assert order_by is not False
    assert [str(column) for column in order_by] == ["service_images.id"]
