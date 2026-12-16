"""Marks expired every reservation whose payment window ended unpaid (BE-82, ADR-0032).

A scheduler runs it every 10 minutes, outside the web app, with the image the CD deploys:

    docker run --rm -e DATABASE_URL=... <image> expire-reservations

Locally: ./venv/Scripts/python.exe -m app.cli.expire_reservations, with DATABASE_URL in .env or
in the environment, the only variable it reads. It prints how many reservations it expired and
nothing else. Exit code 0: it finished, also when none was overdue. Exit code 1: it failed, with
the error on stderr and nothing written; the next run does what this one could not. How the job
of each environment is created and watched: README, "Scheduled task".
"""

import asyncio
import sys

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import DatabaseSettings
from app.repositories.audit_repository import AuditRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.unit_of_work import UnitOfWork
from app.services.audit_service import AuditService
from app.services.reservation_expiry import expire_overdue_reservations


async def _expire(database_url: str) -> int:
    """Runs the sweep in one session over an engine of its own, disposed at the end.

    The engine is not the web app's (app/db/database.py, echo=True), which would write every
    statement to the output, run after run.

    Args:
        database_url: SQLAlchemy async URL of the target database.

    Returns:
        How many reservations it expired.
    """
    engine = create_async_engine(database_url)
    try:
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        async with session_factory() as session:
            return await expire_overdue_reservations(
                ReservationRepository(session),
                AuditService(AuditRepository(session)),
                UnitOfWork(session),
            )
    finally:
        await engine.dispose()


def main() -> int:
    """Expires the overdue reservations and prints how many there were.

    Any failure is raised as it is: Python writes it to stderr and exits with 1, which is how
    the scheduler learns that the run failed.

    Returns:
        The exit code: 0, whether or not there was anything to expire.
    """
    expired = asyncio.run(_expire(DatabaseSettings().database_url))
    print(f"Reservas vencidas: {expired}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
