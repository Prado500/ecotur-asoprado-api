"""The transaction of one request or command run, ended by the service that writes (ADR-0030)."""

from sqlalchemy.ext.asyncio import AsyncSession


class UnitOfWork:
    """Commits or rolls back, as one, every write a service made through its repositories.

    The repositories born under ADR-0030 add and flush, and never commit: the service that
    writes decides when its writes end, so several of them (expire, insert, audit) are stored
    together or not at all. It wraps the session those repositories share: the request's
    (get_db), or the one a command opens for its run (ADR-0032).

    Attributes:
        db: The session of the request, or of the command run.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def commit(self) -> None:
        """Stores every write made in the session since its last commit or rollback."""
        await self.db.commit()

    async def release_connection(self) -> None:
        """Gives the session's connection back to the pool before a wait that needs no database.

        It ends, with a commit, a transaction that only read (ADR-0045): nothing is being
        stored. The rows already loaded stay readable, which a rollback would not allow: it
        expires them. The session takes a connection again on its next query.

        Never call it between two writes that have to be stored together: it would store the
        first one alone.
        """
        await self.db.commit()

    async def rollback(self) -> None:
        """Discards every write made since the last commit, and expires every loaded row.

        A row the caller still holds reloads on its next access, which an async session cannot
        do implicitly: read the values you need before calling it.
        """
        await self.db.rollback()
