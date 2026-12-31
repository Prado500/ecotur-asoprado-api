from collections.abc import Collection
from datetime import UTC, datetime

from sqlalchemy import func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql.operators import or_

from app.models.user import User, UserRole, normalize_search_text


class UserRepository:
    """Handles data access (SQL transactions) regarding User entity."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_email_or_cedula(self, email: str, cedula: str) -> User | None:
        stmt = select(User).where(or_(User.cedula == cedula, User.email == email))
        result = await self.db.execute(stmt)

        return result.scalars().first()

    async def count_active_superadmins(self) -> int:
        """Counts the superadmins that can still sign in: active and not soft-deleted.

        The bootstrap command (BE-34) creates a superadmin only when this count is zero.

        Returns:
            int: Number of rows with role superadmin, is_active true and no deleted_at.
        """
        stmt = (
            select(func.count())
            .select_from(User)
            .where(
                User.role == UserRole.superadmin,
                User.is_active.is_(True),
                User.deleted_at.is_(None),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_non_deleted_user_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email, User.deleted_at.is_(None))
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_tourist_due_a_verification_link(
        self, email: str, sent_before: datetime
    ) -> User | None:
        """Finds the account that may receive a new email-verification link (ADR-0023).

        A tourist, not soft-deleted, whose email is not verified yet, active or not, and whose
        last link was issued at or before sent_before, or is not on record. Administrative
        accounts never match: their sign-up and their retirement belong to a superadmin
        (ADR-0019).

        Args:
            email (str): Lowercased address of the account.
            sent_before (datetime): Latest issue time of the previous link that still allows a
                new one: now minus the resend interval.

        Returns:
            User | None: The matching account, or None.
        """
        stmt = select(User).where(
            User.email == email,
            User.role == UserRole.tourist,
            User.deleted_at.is_(None),
            User.email_verified_at.is_(None),
            or_(User.verification_sent_at.is_(None), User.verification_sent_at <= sent_before),
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_user_due_a_password_reset_link(
        self, email: str, sent_before: datetime
    ) -> User | None:
        """Finds the account that may receive a new link to replace its password (ADR-0048).

        Any role, active or not, not soft-deleted, whose last link was issued at or before
        sent_before, or is not on record.

        Args:
            email (str): Lowercased address of the account.
            sent_before (datetime): Latest issue time of the previous link that still allows a
                new one: now minus the interval between two links.

        Returns:
            User | None: The matching account, or None.
        """
        stmt = select(User).where(
            User.email == email,
            User.deleted_at.is_(None),
            or_(User.password_reset_sent_at.is_(None), User.password_reset_sent_at <= sent_before),
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def replace_password(self, user: User, password_hash: str) -> bool:
        """Stores another password hash if the account is still the one that was read.

        One UPDATE with RETURNING that asks again for the id, the email and the hash the caller
        read, and that the account is not soft-deleted: on PostgreSQL the WHERE is checked again
        once a concurrent write lets go of the row, so of two at once only one changes it
        (ADR-0048). It does not commit: the service ends the transaction.

        Args:
            user (User): The account, with the email and the hash it was read with.
            password_hash (str): The hash to store.

        Returns:
            bool: True if it changed the account; False if the account is another by now.
        """
        result = await self.db.execute(
            update(User)
            .where(
                User.id == user.id,
                User.email == user.email,
                User.password_hash == user.password_hash,
                User.deleted_at.is_(None),
            )
            .values(password_hash=password_hash)
            .returning(User.id)
        )
        return result.scalar_one_or_none() is not None

    async def create_user(self, user: User) -> User:
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def soft_delete_user(self, cedula: str) -> User | None:
        """Applies logical deletion by stamping the current UTC time on deleted_at.

        It also deactivates the user defensively, which revokes access instantly.
        """
        stmt = select(User).where(
            User.cedula == cedula,
            User.deleted_at.is_(None),  # Ensure we don't re-delete
        )
        result = await self.db.execute(stmt)
        user = result.scalars().first()

        if not user:
            return None

        # State Mutation
        user.deleted_at = datetime.now(UTC)
        user.is_active = False

        await self.db.commit()
        return user

    async def list_users(
        self,
        *,
        roles: Collection[UserRole],
        deleted: bool,
        search: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[User]:
        """Returns the accounts of a listing, the newest first, with every filter in the query.

        A page is cut after the filters, so it comes out complete. Which roles a viewer may see
        is a rule of the access policy; here they are only a filter (ADR-0012, ADR-0039).

        Args:
            roles (Collection[UserRole]): The roles to bring; none brings no account.
            deleted (bool): True for the recycle bin only, False for the other accounts only.
            search (str | None): A fragment of the full name or the email, whatever its case
                and accents; % and _ are plain characters. None or blank filters nothing.
            limit (int | None): The most accounts to return; None returns them all.
            offset (int): How many to skip.

        Returns:
            list[User]: The matching accounts, by id descending.
        """
        deleted_state = User.deleted_at.is_not(None) if deleted else User.deleted_at.is_(None)
        stmt = select(User).where(User.role.in_(roles), deleted_state)

        fragment = normalize_search_text(search or "")
        if fragment:
            stmt = stmt.where(User.search_text.contains(fragment, autoescape=True))

        stmt = stmt.order_by(User.id.desc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_user_by_cedula(self, cedula: str, include_deleted: bool = False) -> User | None:
        """Retrieves a single user utilizing the primary business identifier (cedula)."""
        stmt = select(User).where(User.cedula == cedula)
        if not include_deleted:
            stmt = stmt.where(User.deleted_at.is_(None))

        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def save_user(self, user: User) -> User:
        """Commits any pending state mutations of an existing User entity to the database."""
        await self.db.commit()
        await self.db.refresh(user)
        return user
