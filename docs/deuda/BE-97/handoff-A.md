# Handoff BE-97 · Fase A

Commit: `facee76` `feat(users)!: show admins only tourist accounts in the listings`

## Archivos tocados
```
 app/services/user_access_policy.py | 19 +++++++++++++------
 app/services/user_service.py       | 22 ++++++++++------------
 tests/test_auth.py                 | 38 +++++++++++++++++++++++++++-----------
 tests/test_user_access_policy.py   | 26 +++++++++++++-------------
 tests/test_user_response.py        |  1 -
 5 files changed, 63 insertions(+), 43 deletions(-)
```

- `user_access_policy.py`: `visible_roles` sustituye a `can_see`. `grep -rn "\bcan_see\b" app tests --include=*.py`: sin salida.
- `user_service.py`: los dos listados filtran con ella, todavía en memoria; docstrings corregidos.
- `test_user_access_policy.py`: `TestVisibleRoles` (3 casos) en lugar de `TestCanSee` (4).
- `test_auth.py`: tres tests `test_be97_*` en lugar de los dos que fijaban la regla vieja (`test_admin_directory_hides_superadmins`
  y `test_admin_deleted_directory_hides_deleted_superadmins`). El total de la suite queda igual: seis salen y seis entran.
- `test_user_response.py`: `test_user_directory_survives_one_off_rule_record` deja de esperar la cédula del admin.

## Evidencia
Arranque: árbol limpio en `e04c197`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `767b47b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1600 passed, 0 failed | 1600 passed, 0 failed | 1600 passed, 0 failed |
| Cobertura | 99.39 % | 99.39 % | 99.39 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 120 archivos | 0 errores en 120 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y `app/` sin tocar (los tres archivos de test, `--no-cov`):
```
FAILED tests/test_user_access_policy.py::TestVisibleRoles::test_be97_visible_roles_per_viewer[superadmin]
FAILED tests/test_user_access_policy.py::TestVisibleRoles::test_be97_visible_roles_per_viewer[admin]
FAILED tests/test_user_access_policy.py::TestVisibleRoles::test_be97_visible_roles_per_viewer[tourist]
FAILED tests/test_auth.py::test_be97_admin_directory_lists_only_tourists - As...
FAILED tests/test_auth.py::test_be97_admin_deleted_directory_lists_only_tourists
FAILED tests/test_user_response.py::test_user_directory_survives_one_off_rule_record
6 failed, 161 passed, 9 warnings in 12.30s
```
**Un test nuevo no falló antes:** `test_be97_superadmin_directory_lists_every_role`. Fija lo que esta fase no cambia (un superadmin
ya veía los tres roles), así que el criterio "los tests nuevos fallaron antes" no se cumple para él.

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.39%
1600 passed, 75 warnings in 64.85s (0:01:04)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

## Residuales
- `app/api/routers/user.py`, docstrings de `listar_usuarios` y `listar_usuarios_eliminados`: dicen que un admin no recibe
  superadmins. Sigue siendo cierto, pero se queda corto. El archivo es de la fase D; no lo toqué.
- Los docstrings nuevos citan ADR-0039, que se escribe en la fase E (previsto en el plan).

## Dudas
Ninguna.
