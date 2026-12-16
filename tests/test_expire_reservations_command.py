"""Tests of the command that expires unpaid reservations, expire-reservations (BE-82, ADR-0032).

The command opens its own engine from DATABASE_URL, so each test points it at a file database of
its own. This module's db_session is a session over that file, so the factories of conftest.py
(persist_user, persist_package, persist_reservation) write where the command reads. The command
runs with the real clock: a window ended an hour ago, or ends in an hour.
"""

import asyncio
import os
import re
import runpy
import subprocess
import sys
import tomllib
from collections.abc import AsyncIterator
from datetime import UTC, date, datetime, timedelta
from importlib.metadata import EntryPoint
from pathlib import Path

import pytest
import pytest_asyncio
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.cli.expire_reservations import main
from app.db.database import Base
from app.models.audit import AuditLog
from app.models.reservation import Reservation, ReservationStatus
from app.services.audit_service import SYSTEM_ACTOR

DAY = date(2027, 1, 20)
PENDING, CONFIRMED, EXPIRED = (
    ReservationStatus.pending,
    ReservationStatus.confirmed,
    ReservationStatus.expired,
)

# The required secrets of Settings: the web app needs them, the job never receives them.
WEB_APP_SECRETS = (
    "JWT_SECRET_KEY",
    "MAIL_USERNAME",
    "MAIL_PASSWORD",
    "AZURE_STORAGE_CONNECTION_STRING",
)

REPO_ROOT = Path(__file__).resolve().parents[1]


async def _create_schema(url: str) -> None:
    """Creates every table in the database at url."""
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()


@pytest.fixture
def database_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """A file database with the schema created, and DATABASE_URL pointing at it."""
    url = f"sqlite+aiosqlite:///{tmp_path / 'expiry.db'}"
    asyncio.run(_create_schema(url))
    monkeypatch.setenv("DATABASE_URL", url)
    return url


@pytest_asyncio.fixture
async def db_session(database_url: str) -> AsyncIterator[AsyncSession]:
    """Replaces the suite's session, so conftest's factories write to the command's database."""
    engine = create_async_engine(database_url)
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session
    await engine.dispose()


@pytest_asyncio.fixture
async def seeded(persist_user, persist_package, persist_reservation) -> dict[str, int]:
    """Two reservations whose window ended, one still payable and one paid; their ids, by name."""
    now = datetime.now(UTC)
    ago, ahead = now - timedelta(hours=1), now + timedelta(hours=1)
    package = await persist_package()
    ids = {}
    for n, (name, status, expires_at) in enumerate(
        [
            ("ended", PENDING, ago),
            ("also_ended", PENDING, ago),
            ("payable", PENDING, ahead),
            ("paid", CONFIRMED, ago),
        ]
    ):
        reservation = await persist_reservation(
            package,
            await persist_user(),
            day=DAY + timedelta(days=n),
            expires_at=expires_at,
            status=status,
        )
        ids[name] = reservation.id
    return ids


async def _statuses(db_session) -> dict[int, ReservationStatus]:
    """Returns the status of every stored reservation, by id."""
    rows = await db_session.execute(select(Reservation.id, Reservation.status))
    return dict(rows.tuples().all())


async def _audited(db_session) -> list[tuple[str, str]]:
    """Returns every audit row as (reservation id, author), by id."""
    rows = await db_session.execute(
        select(AuditLog.entity_id, AuditLog.performed_by).order_by(AuditLog.id)
    )
    return list(rows.tuples().all())


def _run(**variables: str) -> subprocess.CompletedProcess[str]:
    """Runs the command as a child process, as the job does, with variables on top of ours."""
    return subprocess.run(
        [sys.executable, "-m", "app.cli.expire_reservations"],
        cwd=REPO_ROOT,
        env=os.environ | variables,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


async def test_the_command_expires_what_is_overdue_and_prints_how_many(db_session, seeded, capsys):
    """Happy path: exit 0; only the two ended windows expire, each with its row by the system."""
    assert await asyncio.to_thread(main) == 0

    assert await _statuses(db_session) == {
        seeded["ended"]: EXPIRED,
        seeded["also_ended"]: EXPIRED,
        seeded["payable"]: PENDING,
        seeded["paid"]: CONFIRMED,
    }
    assert await _audited(db_session) == [
        (str(seeded["ended"]), SYSTEM_ACTOR),
        (str(seeded["also_ended"]), SYSTEM_ACTOR),
    ]
    output = capsys.readouterr()
    assert re.findall(r"\d+", output.out) == ["2"]
    assert output.err == ""


async def test_a_second_run_finds_nothing_and_still_exits_zero(db_session, seeded, capsys):
    """Edge case: the run ten minutes later expires nothing, audits nothing and is no failure."""
    assert await asyncio.to_thread(main) == 0
    capsys.readouterr()

    assert await asyncio.to_thread(main) == 0

    assert len(await _audited(db_session)) == 2
    assert re.findall(r"\d+", capsys.readouterr().out) == ["0"]


async def test_the_job_needs_the_database_url_alone_and_prints_one_line(db_session, seeded):
    """Edge case (condition 2 of David): with every web app secret empty, the job does its work.

    The suite's environment carries every secret (root conftest.py), so only a child process
    shows an import or a call that builds Settings: an empty secret fails its validation. Its
    output is one line with the count: no statement is echoed.
    """
    completed = await asyncio.to_thread(_run, **dict.fromkeys(WEB_APP_SECRETS, ""))

    assert completed.returncode == 0, completed.stderr
    assert re.fullmatch(r"[^\d\n]*2\n", completed.stdout)
    assert completed.stderr == ""
    assert len(await _audited(db_session)) == 2


async def test_a_run_that_fails_exits_with_one_and_stores_nothing(db_session, seeded):
    """Unhappy path: the audit table is gone; the job sees a failure and nothing has expired."""
    before = await _statuses(db_session)
    await db_session.execute(text("DROP TABLE audit_logs"))
    await db_session.commit()

    completed = await asyncio.to_thread(_run)

    assert completed.returncode == 1
    assert completed.stdout == ""
    assert "OperationalError" in completed.stderr
    assert await _statuses(db_session) == before


def test_a_run_without_a_database_url_exits_with_one() -> None:
    """Unhappy path: the job was created without its variable; the error names the field."""
    completed = _run(DATABASE_URL="")

    assert completed.returncode == 1
    assert completed.stdout == ""
    assert "database_url" in completed.stderr


def test_the_module_exits_with_the_code_of_main(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Edge case: python -m app.cli.expire_reservations, on a database with no reservation."""
    monkeypatch.delitem(sys.modules, "app.cli.expire_reservations")

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module("app.cli.expire_reservations", run_name="__main__")

    assert exc_info.value.code == 0


def test_the_name_the_job_runs_is_the_command() -> None:
    """Edge case: pyproject.toml declares expire-reservations, and it resolves to main.

    Read from the file and not from the installed metadata, which an editable install keeps as
    it was on the day it was made.
    """
    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    target = EntryPoint("expire-reservations", project["scripts"]["expire-reservations"], "")

    assert target.load() is main
