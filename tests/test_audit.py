import ast
from collections.abc import Awaitable, Callable
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from unittest.mock import create_autospec

import pytest
import pytest_asyncio
from httpx import Response
from sqlalchemy.exc import SQLAlchemyError

from app.models.audit import AuditAction, AuditedEntity, AuditLog
from app.models.user import UserRole
from app.repositories.audit_repository import AuditRepository
from app.schemas.audit import AuditHistoryQuery
from app.services.audit_service import AuditService


async def test_audit_trail_creation_and_retrieval(client, persist_user, make_auth_headers):
    """
    Validates that operations across the system successfully emit silent snapshots
    to the Audit Trail via Dependency Injection.
    """
    superadmin = await persist_user(role=UserRole.superadmin)
    headers = make_auth_headers(superadmin)

    # 1. Create a package with a plain JSON payload that satisfies ServiceCreate
    json_payload = {
        "name": "Paquete De Auditoria Test",
        "category": "otro",
        "description": "Prueba con JSON puro sin multipart",
        "base_price": 50000,
        "party_size": 10,
        "is_available": True,
        "availability_mode": "always",
        "image_urls": [
            "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/test.jpg"
        ],
    }

    post_response = await client.post("/servicios/", json=json_payload, headers=headers)

    assert post_response.status_code == 201

    # 2. Retrieve Audit History
    response = await client.get("/auditoria/", headers=headers)

    assert response.status_code == 200
    logs = response.json()

    assert len(logs) > 0
    assert logs[0]["entity_name"] == "TouristService"
    assert logs[0]["action"] == "CREATE"


# ==========================================
# CLOSED LIST OF AUDITED TYPES
# ==========================================

APP_DIR = Path(__file__).resolve().parent.parent / "app"
AUDIT_WRITERS = {"log_transaction", "stage_transaction"}


def test_be94_audited_entities_are_the_types_the_code_writes():
    """A type the code writes and the list lacks could not be filtered (ADR-0041).

    Every call that writes a row names its type with a literal: anything else would hide a
    type from this comparison, so it fails too.
    """
    written = set()
    not_literal = []
    for path in sorted(APP_DIR.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in AUDIT_WRITERS
            ):
                continue
            name = next((k.value for k in node.keywords if k.arg == "entity_name"), None)
            if isinstance(name, ast.Constant):
                written.add(name.value)
            else:
                not_literal.append(f"{path.relative_to(APP_DIR)}:{node.lineno}")

    assert not_literal == []
    assert written == {entity.value for entity in AuditedEntity}


# ==========================================
# UNIT TESTS (pure service delegation contract)
# ==========================================


class TestAuditServiceHistory:
    """Freezes the history read: it turns days into instants and delegates, with no role rule."""

    @pytest.fixture
    def audit_repo(self) -> Any:
        """Provides a strict autospec'd AuditRepository so signature drift fails tests."""
        return create_autospec(AuditRepository, instance=True)

    async def test_forwards_page_and_filters_to_repository_once(self, audit_repo):
        expected_logs = [
            AuditLog(entity_name="User", entity_id="1", action=AuditAction.CREATE, performed_by="1")
        ]
        audit_repo.get_all_audit_logs.return_value = expected_logs
        service = AuditService(audit_repo)

        result = await service.retrieve_audit_history(
            AuditHistoryQuery(
                limit=5,
                offset=10,
                entity_name="User",
                entity_id="1",
                performed_by="1",
                action=AuditAction.CREATE,
                date_from=date(2026, 12, 5),
                date_to=date(2026, 12, 6),
            )
        )

        audit_repo.get_all_audit_logs.assert_called_once_with(
            limit=5,
            offset=10,
            entity_name="User",
            entity_id="1",
            performed_by="1",
            action=AuditAction.CREATE,
            since=datetime(2026, 12, 5, 5, 0, tzinfo=UTC),
            before=datetime(2026, 12, 7, 5, 0, tzinfo=UTC),
        )
        assert result == expected_logs

    async def test_uses_first_page_of_twenty_without_filters_by_default(self, audit_repo):
        audit_repo.get_all_audit_logs.return_value = []
        service = AuditService(audit_repo)

        await service.retrieve_audit_history(AuditHistoryQuery())

        audit_repo.get_all_audit_logs.assert_called_once_with(
            limit=20,
            offset=0,
            entity_name=None,
            entity_id=None,
            performed_by=None,
            action=None,
            since=None,
            before=None,
        )

    async def test_returns_empty_list_when_repository_has_no_rows(self, audit_repo):
        audit_repo.get_all_audit_logs.return_value = []
        service = AuditService(audit_repo)

        result = await service.retrieve_audit_history(AuditHistoryQuery(entity_name="Ghost"))

        assert result == []
        audit_repo.get_all_audit_logs.assert_called_once_with(
            limit=20,
            offset=0,
            entity_name="Ghost",
            entity_id=None,
            performed_by=None,
            action=None,
            since=None,
            before=None,
        )

    async def test_propagates_repository_failure(self, audit_repo):
        audit_repo.get_all_audit_logs.side_effect = SQLAlchemyError("database unavailable")
        service = AuditService(audit_repo)

        with pytest.raises(SQLAlchemyError):
            await service.retrieve_audit_history(AuditHistoryQuery())

        audit_repo.get_all_audit_logs.assert_called_once_with(
            limit=20,
            offset=0,
            entity_name=None,
            entity_id=None,
            performed_by=None,
            action=None,
            since=None,
            before=None,
        )


# ==========================================
# INTEGRATION TESTS (router-level gate)
# ==========================================


async def test_audit_trail_accessible_for_admin(
    client, db_session, persist_user, make_auth_headers
):
    """Admin role passes the router gate and receives the serialized log collection."""
    admin = await persist_user(role=UserRole.admin)
    await AuditRepository(db_session).create_audit_log(
        AuditLog(
            entity_name="User", entity_id="1", action=AuditAction.CREATE, performed_by=admin.cedula
        )
    )

    response = await client.get("/auditoria/", headers=make_auth_headers(admin))

    assert response.status_code == 200
    logs = response.json()
    assert len(logs) == 1
    assert logs[0]["entity_name"] == "User"
    assert logs[0]["entity_id"] == "1"
    assert logs[0]["action"] == "CREATE"


async def test_audit_history_filters_by_entity_name_and_id(
    client, db_session, persist_user, make_auth_headers
):
    """Both query filters reach the query: only the log matching name and id comes back."""
    admin = await persist_user(role=UserRole.admin)
    audit_repo = AuditRepository(db_session)
    for entity_name, entity_id in (("User", "1"), ("User", "2"), ("TouristService", "2")):
        await audit_repo.create_audit_log(
            AuditLog(
                entity_name=entity_name,
                entity_id=entity_id,
                action=AuditAction.CREATE,
                performed_by=admin.cedula,
            )
        )

    response = await client.get(
        "/auditoria/",
        params={"entity_name": "User", "entity_id": "2"},
        headers=make_auth_headers(admin),
    )

    assert response.status_code == 200
    logs = response.json()
    assert len(logs) == 1
    assert logs[0]["entity_name"] == "User"
    assert logs[0]["entity_id"] == "2"


# ==========================================
# FILTERS, PAGE AND ORDER (BE-94, ADR-0041)
# Every case reads as a superadmin, who sees every row.
# ==========================================

LARGEST_OFFSET = 2**63 - 1

type ReadTrail = Callable[..., Awaitable[Response]]
type StoreRows = Callable[..., Awaitable[list[int]]]


def _row(**overrides: Any) -> AuditLog:
    """Builds an audit row with a fixed instant, in UTC.

    SQLite compares instants as text, and the column's default is stored without
    microseconds: at the exact edge of a day it would give a false result.
    """
    values: dict[str, Any] = {
        "entity_name": "User",
        "entity_id": "10",
        "action": AuditAction.UPDATE,
        "performed_by": "30",
        "timestamp": datetime(2026, 12, 10, 17, 0, tzinfo=UTC),
    }
    return AuditLog(**(values | overrides))


@pytest_asyncio.fixture
async def store_rows(db_session) -> StoreRows:
    """Factory that commits audit rows and returns their ids, in the order given."""

    async def _store(*rows: AuditLog) -> list[int]:
        ids = []
        for row in rows:
            db_session.add(row)
            await db_session.flush()
            ids.append(row.id)
        await db_session.commit()
        return ids

    return _store


@pytest_asyncio.fixture
async def read_trail(client, persist_user, make_auth_headers) -> ReadTrail:
    """Asks for the audit trail as a superadmin, with the given query parameters."""
    headers = make_auth_headers(await persist_user(role=UserRole.superadmin))

    async def _read(**params: Any) -> Response:
        response: Response = await client.get("/auditoria/", params=params, headers=headers)
        return response

    return _read


def _assert_brings(response: Response, ids: list[int]) -> None:
    """Checks a 200 with exactly these rows, in this order."""
    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == ids


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        pytest.param({}, [3, 2, 1, 0], id="none"),
        pytest.param({"performed_by": "10"}, [1, 0], id="author"),
        pytest.param({"performed_by": "system"}, [3], id="system-author"),
        pytest.param({"performed_by": "1"}, [], id="part-of-an-author"),
        pytest.param({"action": "UPDATE"}, [3, 2, 1], id="action"),
        pytest.param({"entity_name": "User"}, [1, 0], id="entity-name"),
        pytest.param({"entity_id": "10"}, [2, 0], id="entity-id"),
        pytest.param({"date_from": "2026-12-03"}, [3, 2], id="date-from"),
        pytest.param({"date_to": "2026-12-02"}, [1, 0], id="date-to"),
        pytest.param({"entity_id": ""}, [3, 2, 1, 0], id="empty-entity-id"),
        pytest.param({"performed_by": ""}, [3, 2, 1, 0], id="empty-author"),
    ],
)
async def test_be94_each_filter_alone(
    read_trail, store_rows, params: dict[str, str], expected: list[int]
):
    """Happy path: each filter brings its rows, the newest first; an empty text filters nothing."""
    ids = await store_rows(
        _row(
            action=AuditAction.CREATE,
            performed_by="10",
            timestamp=datetime(2026, 12, 1, 17, 0, tzinfo=UTC),
        ),
        _row(
            entity_id="20",
            performed_by="10",
            timestamp=datetime(2026, 12, 2, 17, 0, tzinfo=UTC),
        ),
        _row(
            entity_name="TouristService",
            timestamp=datetime(2026, 12, 3, 17, 0, tzinfo=UTC),
        ),
        _row(
            entity_name="Reservation",
            entity_id="7",
            performed_by="system",
            timestamp=datetime(2026, 12, 4, 17, 0, tzinfo=UTC),
        ),
    )

    response = await read_trail(**params)

    _assert_brings(response, [ids[position] for position in expected])


async def test_be94_the_filters_combine(read_trail, store_rows):
    """Happy path: with every filter, only the row that meets them all; the rest miss one."""
    target, *_ = await store_rows(
        _row(),
        _row(entity_name="TouristService"),
        _row(entity_id="20"),
        _row(action=AuditAction.CREATE),
        _row(performed_by="system"),
        _row(timestamp=datetime(2026, 12, 9, 17, 0, tzinfo=UTC)),
        _row(timestamp=datetime(2026, 12, 11, 17, 0, tzinfo=UTC)),
    )

    response = await read_trail(
        entity_name="User",
        entity_id="10",
        action="UPDATE",
        performed_by="30",
        date_from="2026-12-10",
        date_to="2026-12-10",
    )

    _assert_brings(response, [target])


@pytest.mark.parametrize(
    ("params", "raw_field"),
    [
        pytest.param({"action": "NOPE"}, "action", id="unknown-action"),
        pytest.param({"entity_name": "Us\x00er"}, "entity_name", id="null-in-entity-name"),
        pytest.param({"entity_id": "1\x000"}, "entity_id", id="null-in-entity-id"),
        pytest.param({"performed_by": "3\x000"}, "performed_by", id="null-in-author"),
        pytest.param({"performed_by": "3" * 51}, "performed_by", id="long-author"),
        pytest.param({"offset": LARGEST_OFFSET + 1}, "offset", id="offset-over-the-largest"),
        pytest.param({"date_from": "x"}, "date_from", id="date-from-not-a-date"),
        pytest.param({"date_to": "2026-02-30"}, "date_to", id="date-to-not-a-date"),
        pytest.param(
            {"date_from": "2026-12-11", "date_to": "2026-12-10"}, "query", id="backwards-range"
        ),
    ],
)
async def test_be94_malformed_parameter_is_a_422_that_names_it(
    read_trail, params: dict[str, Any], raw_field: str
):
    """Unhappy path: what the DTO refuses never reaches the query."""
    response = await read_trail(**params)

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]


async def test_be94_author_as_long_as_its_column_is_searched(read_trail, store_rows):
    """Edge case: 50 characters, the length of the column, are not too many."""
    author = "3" * 50
    _, wanted = await store_rows(_row(), _row(performed_by=author))

    _assert_brings(await read_trail(performed_by=author), [wanted])


async def test_be94_largest_offset_is_an_empty_page(read_trail, store_rows):
    """Edge case: the largest offset skips the row that the first page brings."""
    ids = await store_rows(_row())
    _assert_brings(await read_trail(), ids)

    _assert_brings(await read_trail(offset=LARGEST_OFFSET), [])


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        pytest.param({"date_from": "2026-12-05", "date_to": "2026-12-05"}, [2, 1], id="one-day"),
        pytest.param({"date_from": "2026-12-05"}, [3, 2, 1], id="from-alone"),
        pytest.param({"date_to": "2026-12-05"}, [2, 1, 0], id="to-alone"),
    ],
)
async def test_be94_a_day_is_a_day_in_colombia(
    read_trail, store_rows, params: dict[str, str], expected: list[int]
):
    """Edge case: the 5th in Bogotá runs from 05:00:00 UTC to 04:59:59 UTC of the 6th."""
    ids = await store_rows(
        _row(timestamp=datetime(2026, 12, 5, 4, 59, 59, tzinfo=UTC)),
        _row(timestamp=datetime(2026, 12, 5, 5, 0, 0, tzinfo=UTC)),
        _row(timestamp=datetime(2026, 12, 6, 4, 59, 59, tzinfo=UTC)),
        _row(timestamp=datetime(2026, 12, 6, 5, 0, 0, tzinfo=UTC)),
    )

    _assert_brings(await read_trail(**params), [ids[position] for position in expected])


async def test_be94_the_last_date_overflows_at_neither_end(read_trail, store_rows):
    """Edge case: no day follows 9999-12-31, so as the last day it sets no upper bound."""
    ids = await store_rows(_row())

    _assert_brings(await read_trail(date_from="9999-12-31"), [])
    _assert_brings(await read_trail(date_to="9999-12-31"), ids)


@pytest.mark.parametrize("params", [{}, {"entity_name": "User"}], ids=["all", "filtered"])
async def test_be94_rows_of_the_same_instant_go_by_id_across_pages(
    read_trail, store_rows, params: dict[str, str]
):
    """Edge case: rows of one transaction share their instant; no page repeats or skips one."""
    older, newer = await store_rows(_row(), _row())

    _assert_brings(await read_trail(**params), [newer, older])
    _assert_brings(await read_trail(**params, limit=1), [newer])
    _assert_brings(await read_trail(**params, limit=1, offset=1), [older])
