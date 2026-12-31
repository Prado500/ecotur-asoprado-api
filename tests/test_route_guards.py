"""Route guard tests (ADR-0012, decision 4; BE-39).

PROTECTED_ROUTES lists every protected route as app.routes declares it (method and path template),
with the guard that protects it; PUBLIC_ROUTES lists every other route. The inventory test keeps
both tables equal to app.routes, so a route added without an entry, or an entry whose route is
gone, fails the suite.
"""

from typing import Any, Literal, NamedTuple

import pytest
from starlette.routing import Route

from app.core.security import create_verification_token
from app.main import app
from app.models.user import UserRole


class ProtectedRoute(NamedTuple):
    """A protected route, keyed as app.routes declares it, with the guard that protects it.

    Attributes:
        method: HTTP method, upper case.
        path: Path template as declared in app.routes (e.g. "/servicios/{service_id}").
        guard: "superadmin" for get_current_superadmin_user, "admin" for
            get_current_admin_user, "user" for get_current_user, "tourist" for
            get_current_tourist_user.
        body: JSON body sent with the request; None sends no body.
    """

    method: str
    path: str
    guard: Literal["superadmin", "admin", "user", "tourist"]
    body: dict[str, Any] | None = None


# Empty on purpose: past a guard, body validation would answer 422 instead of the guard's 403.
_EMPTY_BODY: dict[str, Any] = {}

PROTECTED_ROUTES: tuple[ProtectedRoute, ...] = (
    ProtectedRoute("GET", "/usuarios/", "admin"),
    ProtectedRoute("GET", "/usuarios/admin/eliminados", "admin"),
    ProtectedRoute("PATCH", "/usuarios/{cedula}/recuperar", "admin"),
    ProtectedRoute("POST", "/usuarios/admin", "superadmin", _EMPTY_BODY),
    ProtectedRoute("POST", "/servicios/upload-images/", "admin", _EMPTY_BODY),
    ProtectedRoute("POST", "/servicios/", "admin", _EMPTY_BODY),
    ProtectedRoute("GET", "/servicios/admin/inactivos", "admin"),
    ProtectedRoute("GET", "/servicios/admin/eliminados", "admin"),
    ProtectedRoute("PUT", "/servicios/{service_id}", "admin", _EMPTY_BODY),
    ProtectedRoute("PATCH", "/servicios/{service_id}/activar", "admin"),
    ProtectedRoute("PATCH", "/servicios/{service_id}/desactivar", "admin"),
    ProtectedRoute("DELETE", "/servicios/{service_id}", "admin"),
    ProtectedRoute("PATCH", "/servicios/{service_id}/recuperar", "admin"),
    ProtectedRoute("GET", "/auditoria/", "admin"),
    ProtectedRoute("GET", "/reservas/", "admin"),
    ProtectedRoute("GET", "/reservas/por-estado", "admin"),
    ProtectedRoute("GET", "/reservas/por-paquete", "admin"),
    ProtectedRoute("GET", "/reservas/{reservation_id}", "admin"),
    ProtectedRoute("PATCH", "/reservas/{reservation_id}/devolucion", "admin", _EMPTY_BODY),
    ProtectedRoute("GET", "/usuarios/mi-perfil", "user"),
    ProtectedRoute("DELETE", "/usuarios/{cedula}", "user"),
    ProtectedRoute("PATCH", "/usuarios/{cedula}", "user", _EMPTY_BODY),
    ProtectedRoute("POST", "/reservas/", "tourist", _EMPTY_BODY),
    ProtectedRoute("GET", "/reservas/mias", "tourist"),
    ProtectedRoute("GET", "/reservas/mias/{reservation_id}", "tourist"),
    ProtectedRoute("POST", "/reservas/{reservation_id}/pagos", "tourist"),
    ProtectedRoute("PATCH", "/reservas/{reservation_id}/cancelar", "tourist", _EMPTY_BODY),
)

# Every route a tourist may not enter: the admin ones and the superadmin ones.
ADMIN_ROUTES: tuple[ProtectedRoute, ...] = tuple(
    r for r in PROTECTED_ROUTES if r.guard in ("admin", "superadmin")
)

SUPERADMIN_ROUTES: tuple[ProtectedRoute, ...] = tuple(
    r for r in PROTECTED_ROUTES if r.guard == "superadmin"
)

USER_ROUTES: tuple[ProtectedRoute, ...] = tuple(r for r in PROTECTED_ROUTES if r.guard == "user")

# Every route only a tourist may enter (ADR-0028): an admin and a superadmin get 403.
TOURIST_ROUTES: tuple[ProtectedRoute, ...] = tuple(
    r for r in PROTECTED_ROUTES if r.guard == "tourist"
)

# What each user route answers a tourist once its guard lets them through, with _PATH_PARAMS and
# the table's body: the tourist's own profile, and 404 for a cedula that names no account.
_TOURIST_PAST_USER_GUARD: dict[tuple[str, str], int] = {
    ("GET", "/usuarios/mi-perfil"): 200,
    ("DELETE", "/usuarios/{cedula}"): 404,
    ("PATCH", "/usuarios/{cedula}"): 404,
}

# What each tourist route answers a tourist once its guard lets them through, with the table's
# body: validation's 422 for an empty body, the tourist's own (empty) listing, and 404 for a
# reservation that does not exist.
_TOURIST_PAST_TOURIST_GUARD: dict[tuple[str, str], int] = {
    ("POST", "/reservas/"): 422,
    ("GET", "/reservas/mias"): 200,
    ("GET", "/reservas/mias/{reservation_id}"): 404,
    ("POST", "/reservas/{reservation_id}/pagos"): 404,
    ("PATCH", "/reservas/{reservation_id}/cancelar"): 422,
}

PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
    {
        ("POST", "/usuarios/registro"),
        ("GET", "/usuarios/terminos"),
        ("GET", "/usuarios/politica-de-datos"),
        ("GET", "/usuarios/verificar-email"),
        ("POST", "/usuarios/reenviar-verificacion"),
        ("POST", "/usuarios/recuperar-contrasena"),
        ("POST", "/usuarios/restablecer-contrasena"),
        ("POST", "/usuarios/login"),
        ("GET", "/servicios/"),
        ("GET", "/servicios/{service_id}/disponibilidad"),
        ("POST", "/servicios/{service_id}/vistas"),
        ("POST", "/pagos/eventos"),
        ("GET", "/"),
        ("GET", "/openapi.json"),
        ("GET", "/docs"),
        ("GET", "/docs/oauth2-redirect"),
        ("GET", "/redoc"),
    }
)

# What each public route answers a request with no token and no body, sent to its path template as
# it is: validation's 422 where the route needs a body, a query parameter or a path parameter that
# the unfilled template is not, the webhook's 400 for an event nobody signed, 200 everywhere else.
# A guard would answer 401 first.
_ANONYMOUS_ON_PUBLIC_ROUTE: dict[tuple[str, str], int] = {
    ("POST", "/usuarios/registro"): 422,
    ("GET", "/usuarios/terminos"): 200,
    ("GET", "/usuarios/politica-de-datos"): 200,
    ("GET", "/usuarios/verificar-email"): 422,
    ("POST", "/usuarios/reenviar-verificacion"): 422,
    ("POST", "/usuarios/recuperar-contrasena"): 422,
    ("POST", "/usuarios/restablecer-contrasena"): 422,
    ("POST", "/usuarios/login"): 422,
    ("GET", "/servicios/"): 200,
    ("GET", "/servicios/{service_id}/disponibilidad"): 422,
    ("POST", "/servicios/{service_id}/vistas"): 422,
    ("POST", "/pagos/eventos"): 400,
    ("GET", "/"): 200,
    ("GET", "/openapi.json"): 200,
    ("GET", "/docs"): 200,
    ("GET", "/docs/oauth2-redirect"): 200,
    ("GET", "/redoc"): 200,
}

# Path parameters that name no stored row: the guard must answer before any lookup could.
_PATH_PARAMS: dict[str, str] = {
    "cedula": "0000000000",
    "service_id": "999",
    "reservation_id": "999",
}


def _url(route: ProtectedRoute) -> str:
    """Fill the route's path template with _PATH_PARAMS."""
    return route.path.format(**_PATH_PARAMS)


def _route_id(route: ProtectedRoute) -> str:
    """Name a parametrized case after its route, e.g. "PUT /servicios/{service_id}"."""
    return f"{route.method} {route.path}"


def _declared_routes() -> set[tuple[str, str]]:
    """Collect (method, path template) for every route of the app.

    HEAD is left out: Starlette adds it to every GET route, it is not a route of its own.

    Returns:
        The set of (method, path) pairs declared in app.routes.
    """
    declared: set[tuple[str, str]] = set()
    for route in app.routes:
        assert isinstance(route, Route), f"unexpected route type: {route!r}"
        declared |= {(method, route.path) for method in (route.methods or set()) - {"HEAD"}}
    return declared


def test_every_route_is_listed_as_protected_or_public() -> None:
    """A route in neither table, or an entry with no route behind it, fails here."""
    protected = {(route.method, route.path) for route in PROTECTED_ROUTES}

    assert _declared_routes() == protected | PUBLIC_ROUTES


@pytest.mark.parametrize("route", PROTECTED_ROUTES, ids=_route_id)
async def test_protected_route_rejects_request_without_token(client, route: ProtectedRoute) -> None:
    """Without a token, every protected route answers 401 with the Bearer challenge."""
    response = await client.request(route.method, _url(route), json=route.body)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


@pytest.mark.parametrize("route", PROTECTED_ROUTES, ids=_route_id)
async def test_protected_route_rejects_verification_token_as_bearer(
    client, persist_user, route: ProtectedRoute
) -> None:
    """An email verification token gets 401 from every protected route, Bearer challenge included.

    It belongs to an active superadmin, who passes every role guard but the tourist's, and the
    scope is read before any role: only the token's scope can stop the request (BE-42).
    """
    superadmin = await persist_user(role=UserRole.superadmin)
    token = create_verification_token(superadmin.email)

    response = await client.request(
        route.method, _url(route), json=route.body, headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


@pytest.mark.parametrize("route", ADMIN_ROUTES, ids=_route_id)
async def test_admin_route_rejects_tourist(
    client, persist_user, make_auth_headers, route: ProtectedRoute
) -> None:
    """A tourist's valid token gets 403 from every admin route, without a Bearer challenge."""
    tourist = await persist_user(role=UserRole.tourist)

    response = await client.request(
        route.method, _url(route), json=route.body, headers=make_auth_headers(tourist)
    )

    assert response.status_code == 403
    assert "www-authenticate" not in response.headers
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


@pytest.mark.parametrize("route", SUPERADMIN_ROUTES, ids=_route_id)
async def test_superadmin_route_rejects_admin(
    client, persist_user, make_auth_headers, route: ProtectedRoute
) -> None:
    """An admin's valid token gets 403 from every superadmin route, before body validation."""
    admin = await persist_user(role=UserRole.admin)

    response = await client.request(
        route.method, _url(route), json=route.body, headers=make_auth_headers(admin)
    )

    assert response.status_code == 403
    assert "www-authenticate" not in response.headers
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


@pytest.mark.parametrize("route", USER_ROUTES, ids=_route_id)
async def test_user_route_lets_tourist_through(
    client, persist_user, make_auth_headers, route: ProtectedRoute
) -> None:
    """A tourist's valid token passes the guard of every user route, so the handler answers.

    An admin route labeled "user" by mistake answers 403 here, not its handler's code.
    """
    tourist = await persist_user(role=UserRole.tourist)

    response = await client.request(
        route.method, _url(route), json=route.body, headers=make_auth_headers(tourist)
    )

    assert response.status_code == _TOURIST_PAST_USER_GUARD.get((route.method, route.path))


@pytest.mark.parametrize("role", [UserRole.admin, UserRole.superadmin])
@pytest.mark.parametrize("route", TOURIST_ROUTES, ids=_route_id)
async def test_tourist_route_rejects_admin_and_superadmin(
    client, persist_user, make_auth_headers, route: ProtectedRoute, role: UserRole
) -> None:
    """An administrative account gets 403 from every tourist route, before body validation."""
    account = await persist_user(role=role)

    response = await client.request(
        route.method, _url(route), json=route.body, headers=make_auth_headers(account)
    )

    assert response.status_code == 403
    assert "www-authenticate" not in response.headers
    body = response.json()
    assert set(body) == {"detail"}
    assert isinstance(body["detail"], str)


@pytest.mark.parametrize("route", TOURIST_ROUTES, ids=_route_id)
async def test_tourist_route_lets_tourist_through(
    client, persist_user, make_auth_headers, route: ProtectedRoute
) -> None:
    """A tourist's valid token passes the guard of every tourist route, so the handler answers."""
    tourist = await persist_user(role=UserRole.tourist)

    response = await client.request(
        route.method, _url(route), json=route.body, headers=make_auth_headers(tourist)
    )

    assert response.status_code == _TOURIST_PAST_TOURIST_GUARD.get((route.method, route.path))


def test_route_tables_have_no_repeated_or_shared_entries() -> None:
    """Each protected (method, path) is listed once, and never in PUBLIC_ROUTES as well.

    The inventory test compares sets, so it cannot see either mistake on its own.
    """
    protected = [(route.method, route.path) for route in PROTECTED_ROUTES]

    assert len(protected) == len(set(protected))
    assert not set(protected) & PUBLIC_ROUTES


@pytest.mark.parametrize("route", sorted(PUBLIC_ROUTES), ids=" ".join)
async def test_public_route_answers_without_token(client, route: tuple[str, str]) -> None:
    """Without a token, every public route answers its own code, never the guard's 401.

    A protected route listed in PUBLIC_ROUTES by mistake answers 401 here and fails.
    """
    method, path = route

    response = await client.request(method, path)

    assert response.status_code == _ANONYMOUS_ON_PUBLIC_ROUTE.get(route)
