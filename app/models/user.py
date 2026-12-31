import enum
import unicodedata
from datetime import datetime

from sqlalchemy import CheckConstraint, Connection, DateTime, Enum, String, Text, event
from sqlalchemy.orm import Mapped, Mapper, mapped_column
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


def normalize_search_text(text: str) -> str:
    """Reduces a text to what the account search compares: no case, no accents, single spaces.

    What an account stores and what somebody looks for go through this same rule, so SQLite and
    PostgreSQL compare two plain texts and neither needs an extension (ADR-0039). NFD splits a
    letter from its accent, and the accent (category Mn) is dropped: "ñ" becomes "n". Changing
    the rule requires a migration that fills users.search_text again.

    Args:
        text (str): Any text, as a person writes it.

    Returns:
        str: The normalized text; empty when there is nothing but spaces.
    """
    decomposed = unicodedata.normalize("NFD", text.casefold())
    without_accents = "".join(char for char in decomposed if unicodedata.category(char) != "Mn")
    return " ".join(without_accents.split())


class User(Base):
    """SQLAlchemy domain model for the User entity.

    Represents the 'users' table in the database, handling authentication
    credentials, personal identification, and Role-Based Access Control (RBAC).
    """

    __tablename__ = "users"
    # Every stored email is lowercase (BE-51, ADR-0016): the schemas lower what comes in, and
    # the database refuses any other spelling, whatever path writes it.
    # An acceptance of the terms has its time and its version, or neither (BE-74, ADR-0037),
    # and so does one of the personal data policy (BE-98, ADR-0040).
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
        CheckConstraint(
            "(terms_accepted_at IS NULL) = (accepted_terms_version IS NULL)",
            name="ck_users_terms_accepted_with_version",
        ),
        CheckConstraint(
            "(privacy_policy_accepted_at IS NULL) = (accepted_privacy_policy_version IS NULL)",
            name="ck_users_privacy_policy_accepted_with_version",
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
    # Filled only by the email-verification link (BE-50, ADR-0022), and emptied only when an
    # admin changes the email of a tourist, who has to verify the new one (BE-108, ADR-0048).
    # Empty means the current email was not verified, not that the account is inactive.
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # When the last verification link was issued: registration, every resend and the email an
    # admin changes to a tourist write it, so a new link waits the configured interval (BE-64,
    # ADR-0023, ADR-0048). Empty: no link on record.
    verification_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # When the last password recovery link was issued, so a new one waits its own interval
    # (BE-110, ADR-0048). Apart from verification_sent_at: sharing it would make one link hold
    # back the other. Empty: no recovery link on record.
    password_reset_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # When the account accepted the terms, and which version: only registration writes them.
    # They are not data_consent, which is the Ley 1581 one (BE-74, ADR-0037). Empty: no
    # acceptance on record, as in older accounts and in those a superadmin creates.
    terms_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    accepted_terms_version: Mapped[str | None] = mapped_column(String(40))
    # When the account accepted the personal data policy, and which version: only registration
    # writes them (BE-98, ADR-0040). Empty: no acceptance on record, as in older accounts and in
    # those a superadmin or the bootstrap command creates; data_consent says neither thing.
    privacy_policy_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    accepted_privacy_policy_version: Mapped[str | None] = mapped_column(String(40))
    # The name, the surname and the email as the account search compares them. fill_search_text
    # writes it on every insert and update: no service names it, and it goes in no response and
    # no audit row (BE-97, ADR-0039). Text, because the rule can lengthen what it receives.
    search_text: Mapped[str] = mapped_column(Text)


@event.listens_for(User, "before_insert")
@event.listens_for(User, "before_update")
def fill_search_text(_mapper: Mapper[User], _connection: Connection, user: User) -> None:
    """Writes the search text of an account just before SQLAlchemy saves it (ADR-0039).

    An event sees the whole account; an onupdate default would see only the columns that change.
    When the text comes out the same, SQLAlchemy leaves the column out of the UPDATE. A write
    in SQL, outside the model, does not pass through here.

    Args:
        _mapper (Mapper[User]): SQLAlchemy's mapper of the class; unused.
        _connection (Connection): The connection of the flush; unused.
        user (User): The account about to be saved.
    """
    user.search_text = normalize_search_text(f"{user.first_name} {user.last_name} {user.email}")
