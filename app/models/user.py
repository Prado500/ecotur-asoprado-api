import enum
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db.database import Base


class UserRole(str, enum.Enum):  # noqa: UP042 (backlog D2)
    """Enumeration of system user roles.

    Defines the hierarchical Access Control levels within the platform,
    ensuring coherence across the persistence layer.

    Attributes:
        superadmin: Highest privilege level. Can create admins and tourists.
        admin: Mid privilege level. Can manage tourist accounts.
        tourist: Base privilege level. Standard consumer of the platform.
    """

    superadmin = "superadmin"
    admin = "admin"
    tourist = "tourist"


class User(Base):
    """SQLAlchemy domain model for the User entity.

    Represents the 'users' table in the database, handling authentication
    credentials, personal identification, and Role-Based Access Control (RBAC).
    """

    __tablename__ = "users"
    # Every stored email is lowercase (BE-51, ADR-0016): the schemas lower what comes in, and
    # the database refuses any other spelling, whatever path writes it.
    # An acceptance of the terms has its time and its version, or neither (BE-74, ADR-0037).
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
        CheckConstraint(
            "(terms_accepted_at IS NULL) = (accepted_terms_version IS NULL)",
            name="ck_users_terms_accepted_with_version",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cedula: Mapped[str] = mapped_column(String(13), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"), default=UserRole.tourist
    )
    data_consent: Mapped[bool] = mapped_column(default=False)
    is_active: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Filled once, only by the email-verification link; no admin action writes or clears it
    # (BE-50, ADR-0022). Empty means the link was never used, not that the account is inactive.
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # When the last verification link was issued: registration and every resend write it, so
    # a new link waits the configured interval (BE-64, ADR-0023). Empty: no link on record.
    verification_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # When the account accepted the terms, and which version: only registration writes them.
    # They are not data_consent, which is the Ley 1581 one (BE-74, ADR-0037). Empty: no
    # acceptance on record, as in older accounts and in those a superadmin creates.
    terms_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    accepted_terms_version: Mapped[str | None] = mapped_column(String(40))
