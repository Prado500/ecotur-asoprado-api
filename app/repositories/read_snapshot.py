"""The snapshot in which several reads see one instant of the database (BE-95, ADR-0042)."""

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

# Keyed by the name of the dialect. SQLite is the suite's database, and SERIALIZABLE the mode it
# already has. Its entry is not empty on purpose: with no option, SQLAlchemy does not even warn
# when the mode is asked for too late, and no test could see it.
SNAPSHOT_OPTIONS: dict[str, dict[str, Any]] = {
    "postgresql": {"isolation_level": "REPEATABLE READ", "postgresql_readonly": True},
    "sqlite": {"isolation_level": "SERIALIZABLE"},
}


class ReadSnapshot:
    """Makes the reads that follow see one instant of the database, and write nothing.

    A service that answers with several reads calls begin() before the first one, so a change
    that lands between two of them cannot mix the before and the after. It is apart from
    UnitOfWork, which belongs to the services that write (ADR-0030): one that only reads gets no
    commit() and no rollback(). Nobody ends the snapshot: the request's session does when it
    closes, and the mode does not stay in the connection.

    Attributes:
        db: The session of the request, shared with the repositories that read.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def begin(self) -> None:
        """Ends the open transaction and opens the one the next reads share.

        On PostgreSQL it is REPEATABLE READ and read only: the database refuses a write in it.

        The guard has already read the account, so a transaction is open. The mode must be asked
        for after ending it: with one open, SQLAlchemy ignores the options and only warns, and
        the reads could mix two instants again. It ends with commit() and not with rollback(),
        which would expire the account the guard loaded: an async session cannot reload it when
        the service reads its role. There is nothing to store: whoever calls this only reads.

        Raises:
            KeyError: If the database has no options here; better than reading with no snapshot.
        """
        options = SNAPSHOT_OPTIONS[self.db.get_bind().dialect.name]
        await self.db.commit()
        await self.db.connection(execution_options=options)
