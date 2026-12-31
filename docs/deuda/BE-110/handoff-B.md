# Handoff BE-110 · Fase B

Commit: `786d7d3` `feat(auth)!: close every session when the password changes`

Siguiente: `Fase_C`. La fase B no lleva parada de David.

## Archivos tocados
```
 app/api/dependencies.py           |  16 ++++-
 app/core/security.py              |  28 ++++++++
 app/services/user_service.py      |  10 ++-
 tests/conftest.py                 |  21 ++++--
 tests/test_token_failure_paths.py | 145 ++++++++++++++++++++++++++++++++++++--
 5 files changed, 206 insertions(+), 14 deletions(-)
```

- `app/core/security.py`: `password_mark(password_hash, secret_key)`, HMAC-SHA256 con un prefijo fijo, y `PASSWORD_MARK_CLAIM` (`pwd`).
- `app/services/user_service.py`: `authenticate_user` pone la marca, calculada del hash que comparó.
- `app/api/dependencies.py`: `get_current_user` la compara con `hmac.compare_digest`, con la clave de los `settings` inyectados. Sin marca, o si no
  coincide, la misma respuesta que un token corrupto.
- `tests/conftest.py`: `make_token` la pone. `sign_claims` solo cambia su docstring.
- `tests/test_token_failure_paths.py`: siete casos nuevos (seis funciones), y la marca en `test_access_token_without_scope_returns_401`.

El guard compara la marca después de buscar la cuenta, porque necesita su hash. Un token sin marca pasa también por esa búsqueda, y así los tests de "cuenta que no
existe", que firman sin marca, siguen probando lo suyo sin tocarlos.

## Evidencia
Arranque: árbol limpio en `6b44dea`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2083 passed, 0 failed | 2090 passed, 0 failed |
| Cobertura | 99,57 % | 99,57 % | 99,57 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores en 142 archivos | 0 errores en 142 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED (`pytest tests/test_token_failure_paths.py`), con `password_mark` como función vacía que devolvía `""`, para que cada test fallara por lo suyo y no por el import:
```
FAILED tests/test_token_failure_paths.py::test_access_token_without_password_mark_gets_the_same_detail_as_a_corrupt_token
FAILED tests/test_token_failure_paths.py::test_login_token_stops_working_when_the_stored_password_changes
FAILED tests/test_token_failure_paths.py::test_token_does_not_open_the_account_that_took_its_old_email
FAILED tests/test_token_failure_paths.py::test_login_token_carries_the_mark_and_never_the_hash
FAILED tests/test_token_failure_paths.py::test_password_mark_depends_on_the_hash_and_on_the_application_key
FAILED tests/test_token_failure_paths.py::test_protected_route_checks_the_mark_with_the_injected_settings[mark-of-the-cached-key]
6 failed, 21 passed in 3.00s
```
Cuatro de los seis fallaron con `assert 200 == 401`: la sesión seguía abierta. El séptimo caso nuevo, `[mark-of-the-injected-key]`, ya pasaba: es el camino que
responde 200. GREEN: `27 passed in 4.09s`.

El caso de la clave inyectada no está en la lista de tests del plan; prueba una frase de sus "Cambios exactos".

`ruff check` y `mypy` sobre los cinco archivos tocados: `All checks passed!` y `Success: no issues found in 5 source files`.

`test-sanitizer`, como checklist: sin mocks nuevos; cuentas y tokens salen de las fábricas; nombres en inglés; ninguna aserción sobre texto en español. Ninguna
aserción que ya existía cambia, y ningún otro archivo de tests se toca (criterio de aceptación).

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0). Una corrida anterior salió en rojo solo en `ruff check`, por una línea larga en un
docstring de `tests/conftest.py`; se partió y se corrió entera otra vez:
```
147 files already formatted
All checks passed!
Success: no issues found in 142 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2423      8    378      4  99.57%
Required test coverage of 92.0% reached. Total coverage: 99.57%
2090 passed, 143 warnings in 105.37s (0:01:45)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan, con el commit hecho: la 3, dos líneas (`app/core/security.py` y el adaptador falso); la 8, sin salida; la 10, 1 (falta el de H).

## Residuales
Ninguno nuevo. Los docstrings citan ADR-0048, que se escribe en la fase J, como dice el plan.

## Dudas
Ninguna.
