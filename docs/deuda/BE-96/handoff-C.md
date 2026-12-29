# Handoff BE-96 · Fase C

Commit: `f817224` `feat(services): take the notice of a package view on a public route`

`current_target` queda en `Fase_D`.

## Archivos tocados
```
 app/api/dependencies.py     |  16 ++++
 app/api/routers/service.py  |  31 +++++++-
 app/main.py                 |   2 +
 tests/test_package_views.py | 187 ++++++++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py  |   9 ++-
 5 files changed, 241 insertions(+), 4 deletions(-)
```

- `app/main.py`: `PackageNotActiveError` en `_DOMAIN_ERROR_STATUS`, 409.
- `app/api/dependencies.py`: `get_package_view_service`, sobre la sesión de la petición.
- `app/api/routers/service.py`: `record_package_view`, `POST /{service_id}/vistas` en `public_router`, 204; el id, de 1 a 2**31 - 1
  (`_ViewedPackageId`).
- `tests/test_route_guards.py`: la ruta en `PUBLIC_ROUTES` y, con 422, en `_ANONYMOUS_ON_PUBLIC_ROUTE`; el comentario de esa tabla nombra el
  parámetro de ruta.
- `tests/test_package_views.py`: ocho tests, trece casos.

## Evidencia
Arranque: árbol limpio en `57f94cc`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1005c53`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1903 passed, 0 failed | 1925 passed, 0 failed | 1939 passed, 0 failed |
| Cobertura | 99.54 % | 99.54 % | 99.54 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 134 archivos | 0 errores en 137 archivos | 0 errores en 138 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, los dos módulos sin el código: `15 failed, 99 passed` (los trece casos nuevos y dos del inventario). Con el código: `114 passed`.
En la primera corrida los dos tests de 404 pasaban sin la ruta (`13 failed, 101 passed`), porque el framework también responde 404 con
`{"detail"}` cuando ninguna ruta coincide. Ahora comprueban además que el cuerpo no es ese.

| Caso del plan | Test |
|---|---|
| Activo: 204, vacía, 1; otra vez, 2 | `test_each_notice_of_an_active_package_adds_one_and_answers_nothing` |
| Sin token, ilegible, de turista y de admin | `test_the_token_of_a_notice_is_ignored` (4 casos) |
| Inactivo, 409 | `test_a_notice_of_an_inactive_package_answers_409` |
| En la papelera y sin paquete, 404 con el mismo cuerpo | `test_a_deleted_package_answers_404_like_one_that_does_not_exist` |
| El id en 0, `abc` y 2**31: 422 que nombra `service_id` | `test_an_id_outside_its_column_answers_422` (3 casos) |
| En 2**31 - 1: 404 | `test_the_largest_id_of_the_column_answers_404` |
| Ninguna fila de auditoría | `test_a_notice_leaves_no_audit_row` |
| OpenAPI sin seguridad ni cuerpo | `test_the_openapi_declares_no_security_and_no_body` |

Seis errores puestos a propósito en el código, uno por uno y deshechos antes del commit (sumas SHA-1 iguales al terminar), sobre los
mismos dos módulos:

| Error | Resultado |
|---|---|
| El 409 sin registrar | 1 failed, 113 passed |
| El id sin tope superior | 1 failed, 113 passed |
| El id sin tope inferior | 1 failed, 113 passed |
| La ruta en `admin_router` | 13 failed, 101 passed |
| Sin el 204 (responde 200) | 7 failed, 107 passed |
| La ruta no llama al servicio | 9 failed, 105 passed |

Compuerta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
143 files already formatted
All checks passed!
Success: no issues found in 138 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2277      8    346      4  99.54%
Required test coverage of 92.0% reached. Total coverage: 99.54%
1939 passed, 129 warnings in 86.63s (0:01:26)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los cinco archivos tocados: sin errores. Los avisos de pytest pasan de 125 a 129. No se listaron los cuatro
nuevos; coinciden en número con los cuatro casos nuevos que responden 422, y el handler de 422, que esta fase no toca, usa una constante
que Starlette declara obsoleta (`HTTP_422_UNPROCESSABLE_ENTITY`).

De la "Verificación final", lo que ya aplica: comando 2, 7 rutas, dos de ellas `public_router`; comando 5, el límite de peticiones en 0 y
las dos últimas cuentas en 1 y 3; comando 6, sin salida (`tests/test_domain_error_handler.py` no cambia).

## Residuales
- **Sin comprobar en PostgreSQL:** los avisos simultáneos por la ruta los prueba la ronda, después de E.
- **Context7 no conectó en esta sesión:** no se consultó. El 204 sin contenido de FastAPI, que el plan dejó sin medir, lo fija el primer test.
- **Lectura repetida en tests:** `stored_views` (este módulo) hace lo mismo que `_stored_views` de `tests/test_package_view_service.py`.
  Unificarlas pediría tocar `tests/conftest.py`, que es de la fase D.

## Dudas
Ninguna.
