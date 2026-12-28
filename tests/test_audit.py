import ast
from collections.abc import Awaitable, Callable
from datetime import UTC, date, datetime
from functools import partial
from pathlib import Path
from typing import Any
from unittest.mock import create_autospec

import pytest
import pytest_asyncio
from httpx import Response
from sqlalchemy.exc import SQLAlchemyError

from app.api.dependencies import get_user_access_policy
from app.main import app
from app.models.audit import AuditAction, AuditedEntity, AuditLog
from app.models.user import User, UserRole
from app.repositories.audit_repository import AuditRepository
from app.schemas.audit import AuditHistoryQuery
from app.services.audit_service import AuditService
from app.services.user_access_policy import UserAccessPolicy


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
    """Freezes the history read: days become instants, and the policy says what the viewer sees."""

    @pytest.fixture
    def audit_repo(self) -> Any:
        """Provides a strict autospec'd AuditRepository so signature drift fails tests."""
        return create_autospec(AuditRepository, instance=True)

    async def test_forwards_page_and_filters_to_repository_once(self, audit_repo, make_user):
        expected_logs = [
            AuditLog(entity_name="User", entity_id="1", action=AuditAction.CREATE, performed_by="1")
        ]
        audit_repo.get_all_audit_logs.return_value = expected_logs
        service = AuditService(audit_repo)

        result = await service.retrieve_audit_history(
            make_user(role=UserRole.admin),
            AuditHistoryQuery(
                limit=5,
                offset=10,
                entity_name=AuditedEntity.USER,
                entity_id="1",
                performed_by="1",
                action=AuditAction.CREATE,
                date_from=date(2026, 12, 5),
                date_to=date(2026, 12, 6),
            ),
        )

        audit_repo.get_all_audit_logs.assert_called_once_with(
            account_roles=frozenset({UserRole.tourist}),
            limit=5,
            offset=10,
            entity_name=AuditedEntity.USER,
            entity_id="1",
            performed_by="1",
            action=AuditAction.CREATE,
            since=datetime(2026, 12, 5, 5, 0, tzinfo=UTC),
            before=datetime(2026, 12, 7, 5, 0, tzinfo=UTC),
        )
        assert result == expected_logs

    async def test_uses_first_page_of_twenty_without_filters_by_default(
        self, audit_repo, make_user
    ):
        audit_repo.get_all_audit_logs.return_value = []
        service = AuditService(audit_repo)

        await service.retrieve_audit_history(
            make_user(role=UserRole.superadmin), AuditHistoryQuery()
        )

        audit_repo.get_all_audit_logs.assert_called_once_with(
            account_roles=None,
            limit=20,
            offset=0,
            entity_name=None,
            entity_id=None,
            performed_by=None,
            action=None,
            since=None,
            before=None,
        )

    async def test_returns_empty_list_when_repository_has_no_rows(self, audit_repo, make_user):
        audit_repo.get_all_audit_logs.return_value = []
        service = AuditService(audit_repo)

        result = await service.retrieve_audit_history(
            make_user(role=UserRole.superadmin),
            AuditHistoryQuery(entity_name=AuditedEntity.PAYMENT_ATTEMPT),
        )

        assert result == []
        audit_repo.get_all_audit_logs.assert_called_once_with(
            account_roles=None,
            limit=20,
            offset=0,
            entity_name=AuditedEntity.PAYMENT_ATTEMPT,
            entity_id=None,
            performed_by=None,
            action=None,
            since=None,
            before=None,
        )

    async def test_propagates_repository_failure(self, audit_repo, make_user):
        audit_repo.get_all_audit_logs.side_effect = SQLAlchemyError("database unavailable")
        service = AuditService(audit_repo)

        with pytest.raises(SQLAlchemyError):
            await service.retrieve_audit_history(
                make_user(role=UserRole.superadmin), AuditHistoryQuery()
            )

        audit_repo.get_all_audit_logs.assert_called_once_with(
            account_roles=None,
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
    await persist_user(cedula="1")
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
    await persist_user(cedula="1")
    await persist_user(cedula="2")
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


@pytest.fixture
def read_trail_as(client, make_auth_headers) -> ReadTrail:
    """Asks for the audit trail as the given account, with the given query parameters."""

    async def _read(viewer: User, **params: Any) -> Response:
        response: Response = await client.get(
            "/auditoria/", params=params, headers=make_auth_headers(viewer)
        )
        return response

    return _read


@pytest_asyncio.fixture
async def read_trail(read_trail_as, persist_user) -> ReadTrail:
    """Asks for the audit trail as a superadmin, with the given query parameters."""
    return partial(read_trail_as, await persist_user(role=UserRole.superadmin))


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
        pytest.param({"entity_name": "Nope"}, "entity_name", id="unknown-entity-name"),
        pytest.param({"entity_name": ""}, "entity_name", id="empty-entity-name"),
        pytest.param({"entity_name": "user"}, "entity_name", id="lowercase-entity-name"),
        pytest.param({"entity_name": "Us\x00er"}, "entity_name", id="null-in-entity-name"),
        pytest.param({"entity_id": "1" * 51}, "entity_id", id="long-entity-id"),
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


async def test_be94_entity_id_as_long_as_its_column_is_searched(read_trail, store_rows):
    """Edge case: 50 characters, the length of the column, are not too many."""
    entity_id = "1" * 50
    _, wanted = await store_rows(_row(), _row(entity_id=entity_id))

    _assert_brings(await read_trail(entity_id=entity_id), [wanted])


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


# ==========================================
# WHO SEES WHAT (BE-94, ADR-0041)
# ==========================================

NO_ACCOUNT = "999"


async def test_be94_a_superadmin_sees_every_row(read_trail_as, persist_user, store_rows):
    """Happy path: also the rows of other administrative accounts, and of no account at all."""
    viewer = await persist_user(role=UserRole.superadmin)
    peer = await persist_user(role=UserRole.superadmin)
    admin = await persist_user(role=UserRole.admin)
    tourist = await persist_user()
    ids = await store_rows(
        _row(entity_id=viewer.cedula),
        _row(entity_id=peer.cedula),
        _row(entity_id=admin.cedula),
        _row(entity_id=tourist.cedula),
        _row(entity_id=NO_ACCOUNT),
        _row(entity_name="TouristService"),
        _row(entity_name="Reservation", performed_by="system"),
        _row(entity_name="PaymentAttempt", performed_by="system"),
    )

    _assert_brings(await read_trail_as(viewer), ids[::-1])


async def test_be94_an_admin_sees_everything_but_administrative_accounts(
    read_trail_as, persist_user, store_rows
):
    """Happy path: what counts is the element changed, not who changed it."""
    viewer = await persist_user(role=UserRole.admin)
    superadmin = await persist_user(role=UserRole.superadmin)
    tourist = await persist_user()
    deleted = await persist_user(deleted_at=datetime(2026, 12, 1, tzinfo=UTC))
    visible = await store_rows(
        _row(entity_name="TouristService", performed_by=superadmin.cedula),
        _row(entity_name="Reservation", performed_by="system"),
        _row(entity_name="PaymentAttempt", performed_by="system"),
        _row(entity_id=deleted.cedula, performed_by=viewer.cedula),
        _row(entity_id=tourist.cedula, performed_by=superadmin.cedula),
    )

    response = await read_trail_as(viewer)

    _assert_brings(response, visible[::-1])
    assert [row["performed_by"] for row in response.json()] == [
        superadmin.cedula,
        viewer.cedula,
        "system",
        "system",
        superadmin.cedula,
    ]


async def test_be94_an_admin_sees_no_administrative_account_nor_a_missing_one(
    read_trail_as, persist_user, store_rows
):
    """Unhappy path: their own account is hidden too, whoever made the change."""
    viewer = await persist_user(role=UserRole.admin)
    other_admin = await persist_user(role=UserRole.admin)
    superadmin = await persist_user(role=UserRole.superadmin)
    tourist = await persist_user()
    _, _, _, _, visible = await store_rows(
        _row(entity_id=viewer.cedula, performed_by=viewer.cedula),
        _row(entity_id=other_admin.cedula, performed_by=viewer.cedula),
        _row(entity_id=superadmin.cedula, performed_by=superadmin.cedula),
        _row(entity_id=NO_ACCOUNT, performed_by=viewer.cedula),
        _row(entity_id=tourist.cedula),
    )

    _assert_brings(await read_trail_as(viewer), [visible])


async def test_be94_a_package_whose_id_is_the_cedula_of_an_admin_is_seen(
    read_trail_as, persist_user, store_rows
):
    """Edge case: entity_id is looked up among the accounts only for the rows of an account."""
    viewer = await persist_user(role=UserRole.admin)
    other_admin = await persist_user(role=UserRole.admin)
    package, _ = await store_rows(
        _row(entity_name="TouristService", entity_id=other_admin.cedula),
        _row(entity_id=other_admin.cedula),
    )

    _assert_brings(await read_trail_as(viewer), [package])


async def test_be94_filtering_by_a_hidden_account_is_an_empty_list(
    read_trail_as, persist_user, store_rows
):
    """Unhappy path: an admin is not told that the rows exist; a superadmin reads them."""
    viewer = await persist_user(role=UserRole.admin)
    superadmin = await persist_user(role=UserRole.superadmin)
    other_admin = await persist_user(role=UserRole.admin)
    ids = await store_rows(_row(entity_id=other_admin.cedula))
    params = {"entity_name": "User", "entity_id": other_admin.cedula}

    _assert_brings(await read_trail_as(viewer, **params), [])
    _assert_brings(await read_trail_as(superadmin, **params), ids)


async def test_be94_the_page_of_an_admin_is_cut_after_hiding_rows(
    read_trail_as, persist_user, store_rows
):
    """Edge case: hidden rows newer than the visible ones take no place in the page."""
    viewer = await persist_user(role=UserRole.admin)
    tourist = await persist_user()
    oldest, middle, newest, *_ = await store_rows(
        *(_row(entity_id=tourist.cedula) for _ in range(3)),
        *(_row(entity_id=viewer.cedula) for _ in range(3)),
    )

    _assert_brings(await read_trail_as(viewer, limit=2), [newest, middle])
    _assert_brings(await read_trail_as(viewer, limit=2, offset=2), [oldest])


async def test_be94_what_an_admin_sees_follows_the_current_role(
    db_session, read_trail_as, persist_user, store_rows
):
    """Edge case: the rows of an account are hidden while it is an admin, also the old ones."""
    viewer = await persist_user(role=UserRole.admin)
    account = await persist_user()
    ids = await store_rows(_row(entity_id=account.cedula))
    _assert_brings(await read_trail_as(viewer), ids)

    account.role = UserRole.admin
    await db_session.commit()
    _assert_brings(await read_trail_as(viewer), [])

    account.role = UserRole.tourist
    await db_session.commit()
    _assert_brings(await read_trail_as(viewer), ids)


class _UnlimitedPolicy(UserAccessPolicy):
    """A policy under which whoever reads the trail sees the rows of every account."""

    def roles_visible_in_audit(self, viewer_role: UserRole) -> None:
        """Sets no limit, whatever the role."""


async def test_be94_the_route_uses_the_injected_policy(read_trail_as, persist_user, store_rows):
    """The service of the route decides with what get_user_access_policy gives it (E1)."""
    viewer = await persist_user(role=UserRole.admin)
    ids = await store_rows(_row(entity_id=viewer.cedula))
    _assert_brings(await read_trail_as(viewer), [])

    app.dependency_overrides[get_user_access_policy] = _UnlimitedPolicy

    _assert_brings(await read_trail_as(viewer), ids)


async def test_be94_a_service_built_without_a_policy_applies_the_usual_rule(
    db_session, persist_user, store_rows
):
    """The sites that build the service with the repository alone leave no hole in the rule."""
    viewer = await persist_user(role=UserRole.admin)
    tourist = await persist_user()
    _, visible = await store_rows(
        _row(entity_id=viewer.cedula),
        _row(entity_id=tourist.cedula),
    )
    service = AuditService(AuditRepository(db_session))

    rows = await service.retrieve_audit_history(viewer, AuditHistoryQuery())

    assert [row.id for row in rows] == [visible]


# ==========================================
# THE TRAIL OF A SET OF ELEMENTS (BE-95)
# ==========================================


@pytest.fixture
def audit_service(db_session) -> AuditService:
    """The service over the test database, with the usual policy."""
    return AuditService(AuditRepository(db_session), UserAccessPolicy())


async def test_be95_a_trail_matches_the_type_and_the_id_together(
    audit_service, persist_user, store_rows
):
    """Happy path: the same id in another type, or of another pair, is another element."""
    viewer = await persist_user(role=UserRole.superadmin)
    ids = {
        (entity, entity_id): (await store_rows(_row(entity_name=entity.value, entity_id=entity_id)))
        for entity_id in ("31", "8", "9")
        for entity in AuditedEntity
    }

    rows = await audit_service.trail_of(
        viewer,
        {AuditedEntity.RESERVATION: ["31"], AuditedEntity.PAYMENT_ATTEMPT: ["8", "9"]},
    )

    assert [row.id for row in rows] == [
        *ids[AuditedEntity.RESERVATION, "31"],
        *ids[AuditedEntity.PAYMENT_ATTEMPT, "8"],
        *ids[AuditedEntity.PAYMENT_ATTEMPT, "9"],
    ]


async def test_be95_a_trail_goes_from_the_oldest_and_then_by_id(
    audit_service, persist_user, store_rows
):
    """Edge case: rows stored out of order, and two of one transaction, which share their hour."""
    viewer = await persist_user(role=UserRole.superadmin)
    reservation = partial(_row, entity_name="Reservation", entity_id="31")
    payment = partial(_row, entity_name="PaymentAttempt", entity_id="8")
    last, first, tied_payment, tied_reservation = await store_rows(
        reservation(timestamp=datetime(2026, 12, 12, 9, 0, tzinfo=UTC)),
        reservation(timestamp=datetime(2026, 12, 10, 9, 0, tzinfo=UTC)),
        payment(timestamp=datetime(2026, 12, 11, 9, 0, tzinfo=UTC)),
        reservation(timestamp=datetime(2026, 12, 11, 9, 0, tzinfo=UTC)),
    )

    rows = await audit_service.trail_of(
        viewer, {AuditedEntity.RESERVATION: ["31"], AuditedEntity.PAYMENT_ATTEMPT: ["8"]}
    )

    assert [row.id for row in rows] == [first, tied_payment, tied_reservation, last]


async def test_be95_a_type_without_ids_brings_nothing_of_that_type(
    audit_service, persist_user, store_rows
):
    """Edge case: a reservation nobody tried to pay asks for no payment, not for all of them."""
    viewer = await persist_user(role=UserRole.superadmin)
    reservation, _ = await store_rows(
        _row(entity_name="Reservation", entity_id="31"),
        _row(entity_name="PaymentAttempt", entity_id="8"),
    )

    rows = await audit_service.trail_of(
        viewer, {AuditedEntity.RESERVATION: ["31"], AuditedEntity.PAYMENT_ATTEMPT: []}
    )

    assert [row.id for row in rows] == [reservation]


@pytest.mark.parametrize(
    "elements",
    [{AuditedEntity.RESERVATION: ["32"]}, {AuditedEntity.RESERVATION: []}, {}],
    ids=["element_without_rows", "only_a_type_without_ids", "no_elements"],
)
async def test_be95_nothing_that_matches_is_an_empty_list(
    audit_service, persist_user, store_rows, elements: dict[AuditedEntity, list[str]]
):
    """Edge case: with nothing to look for, the answer is no row, never the whole trail."""
    viewer = await persist_user(role=UserRole.superadmin)
    await store_rows(_row(entity_name="Reservation", entity_id="31"))

    assert await audit_service.trail_of(viewer, elements) == []


async def test_be95_the_policy_says_what_a_viewer_sees_in_a_trail(
    db_session, audit_service, persist_user, store_rows
):
    """Unhappy path: an admin does not read the changes of an administrative account (ADR-0041)."""
    superadmin = await persist_user(role=UserRole.superadmin)
    viewer = await persist_user(role=UserRole.admin)
    other_admin = await persist_user(role=UserRole.admin)
    ids = await store_rows(_row(entity_id=other_admin.cedula))
    elements = {AuditedEntity.USER: [other_admin.cedula]}
    unlimited = AuditService(AuditRepository(db_session), _UnlimitedPolicy())

    assert [row.id for row in await audit_service.trail_of(superadmin, elements)] == ids
    assert await audit_service.trail_of(viewer, elements) == []
    assert [row.id for row in await unlimited.trail_of(viewer, elements)] == ids


async def test_be95_a_trail_propagates_a_repository_failure(make_user):
    """Unhappy path: a database failure is not an empty trail."""
    audit_repo = create_autospec(AuditRepository, instance=True)
    audit_repo.list_of_elements.side_effect = SQLAlchemyError("db down")
    elements = {AuditedEntity.RESERVATION: ["31"]}

    with pytest.raises(SQLAlchemyError):
        await AuditService(audit_repo).trail_of(make_user(role=UserRole.admin), elements)

    audit_repo.list_of_elements.assert_called_once_with(
        elements, account_roles=frozenset({UserRole.tourist})
    )
