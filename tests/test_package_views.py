"""Integration tests of POST /servicios/{service_id}/vistas, the notice of a view (BE-96, ADR-0044).

The client says that someone opened a package. The route is public, takes no body, ignores any
token and answers 204 with nothing in it. The rule itself is tested in
tests/test_package_view_service.py. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá.
"""

from collections.abc import Callable
from datetime import UTC, date, datetime
from http import HTTPStatus

import pytest
from sqlalchemy import func, select

from app.main import app
from app.models.audit import AuditLog
from app.models.service import ServiceDailyViews
from app.models.user import UserRole
from app.services import availability_rules

NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
TODAY = date(2026, 12, 15)
LARGEST_ID = 2**31 - 1
# What the framework answers when no route matches: a 404 of this route never carries it.
NO_SUCH_ROUTE = {"detail": HTTPStatus.NOT_FOUND.phrase}


@pytest.fixture(autouse=True)
def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixes the rules' clock, the one that says which day a view belongs to."""
    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)


@pytest.fixture
def stored_views(db_session) -> Callable:
    """Reads every stored count as (package, day, views), by package and day."""

    async def _read() -> list[tuple[int, date, int]]:
        rows = await db_session.execute(
            select(
                ServiceDailyViews.service_id, ServiceDailyViews.view_date, ServiceDailyViews.views
            ).order_by(ServiceDailyViews.service_id, ServiceDailyViews.view_date)
        )
        return [(service_id, day, views) for service_id, day, views in rows]

    return _read


def _route(service_id: int | str) -> str:
    """Returns the route of the notice for a package."""
    return f"/servicios/{service_id}/vistas"


# ==========================================
# A NOTICE THAT COUNTS
# ==========================================


async def test_each_notice_of_an_active_package_adds_one_and_answers_nothing(
    client, persist_package, stored_views
):
    """Happy path: 204 with no content, one row for today, and the second notice adds to it."""
    package_id = (await persist_package()).id

    for expected in (1, 2):
        response = await client.post(_route(package_id))

        assert response.status_code == 204
        assert response.content == b""
        assert await stored_views() == [(package_id, TODAY, expected)]


@pytest.mark.parametrize(
    "bearer",
    [
        pytest.param(None, id="no-token"),
        pytest.param("not-a-token", id="unreadable-token"),
        pytest.param(UserRole.tourist, id="tourist"),
        pytest.param(UserRole.admin, id="admin"),
    ],
)
async def test_the_token_of_a_notice_is_ignored(
    client, persist_package, persist_user, make_auth_headers, stored_views, bearer
):
    """Edge case: whoever sends it, the notice counts; leaving admins out is the client's job."""
    package_id = (await persist_package()).id
    headers: dict[str, str] = {}
    if isinstance(bearer, UserRole):
        headers = make_auth_headers(await persist_user(role=bearer))
    elif bearer is not None:
        headers = {"Authorization": f"Bearer {bearer}"}

    response = await client.post(_route(package_id), headers=headers)

    assert response.status_code == 204
    assert response.content == b""
    assert await stored_views() == [(package_id, TODAY, 1)]


async def test_a_notice_leaves_no_audit_row(client, db_session, persist_package, stored_views):
    """Edge case: opening a package changes no element, so the history says nothing of it."""
    package_id = (await persist_package()).id

    response = await client.post(_route(package_id))

    assert response.status_code == 204
    assert await stored_views() == [(package_id, TODAY, 1)]
    audited = await db_session.execute(select(func.count()).select_from(AuditLog))
    assert audited.scalar_one() == 0


# ==========================================
# A NOTICE THAT DOES NOT COUNT
# ==========================================


async def test_a_notice_of_an_inactive_package_answers_409(client, persist_package, stored_views):
    """Unhappy path: it depends on the package's state, not on what was sent (ADR-0029)."""
    package_id = (await persist_package(is_available=False)).id

    response = await client.post(_route(package_id))

    assert response.status_code == 409
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)
    assert await stored_views() == []


async def test_a_deleted_package_answers_404_like_one_that_does_not_exist(
    client, persist_package, stored_views
):
    """Unhappy path: the same body for both, so nobody learns what is in the recycle bin."""
    deleted_id = (await persist_package(deleted_at=NOW)).id

    deleted = await client.post(_route(deleted_id))
    unknown = await client.post(_route(deleted_id + 1))

    assert (deleted.status_code, unknown.status_code) == (404, 404)
    body = deleted.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)
    assert body != NO_SUCH_ROUTE
    assert unknown.json() == body
    assert await stored_views() == []


@pytest.mark.parametrize("malformed", [0, "abc", LARGEST_ID + 1])
async def test_an_id_outside_its_column_answers_422(
    client, persist_package, stored_views, malformed
):
    """Unhappy path: the answer names the parameter, and no package gains the view."""
    await persist_package()

    response = await client.post(_route(malformed))

    assert response.status_code == 422
    assert [error["raw_field"] for error in response.json()["detalle"]] == ["service_id"]
    assert await stored_views() == []


async def test_the_largest_id_of_the_column_answers_404(client, persist_package, stored_views):
    """Edge case: the largest id is well formed, and no package has it."""
    await persist_package()

    response = await client.post(_route(LARGEST_ID))

    assert response.status_code == 404
    assert set(response.json()) == {"detail"}
    assert response.json() != NO_SUCH_ROUTE
    assert await stored_views() == []


# ==========================================
# THE CONTRACT
# ==========================================


def test_the_openapi_declares_no_security_and_no_body():
    """The route says it needs neither a session nor a body, and that 204 brings no content."""
    operation = app.openapi()["paths"]["/servicios/{service_id}/vistas"]["post"]

    assert "security" not in operation
    assert "requestBody" not in operation
    [parameter] = operation["parameters"]
    assert (parameter["name"], parameter["in"]) == ("service_id", "path")
    assert "content" not in operation["responses"]["204"]
