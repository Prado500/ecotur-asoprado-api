# Handoff BE-102 · Fase A

Commit: `4d28c33` `fix(auth): compute the login password off the event loop`

## Archivos tocados
```
 app/api/dependencies.py           |  17 +++-
 app/repositories/unit_of_work.py  |  12 +++
 app/services/user_service.py      |  27 ++++-
 tests/test_token_failure_paths.py |   2 +
 tests/test_user_service.py        | 204 +++++++++++++++++++++++++++++++++++++-
 5 files changed, 256 insertions(+), 6 deletions(-)
```

- `app/repositories/unit_of_work.py`: `UnitOfWork.release_connection`, que confirma por dentro.
- `app/services/user_service.py`: `UserService` recibe `unit_of_work`, obligatoria; `ABSENT_ACCOUNT_HASH`; y `authenticate_user` lee, suelta y
  compara en otro hilo.
- `app/api/dependencies.py`: `get_user_service` construye la `UnitOfWork` sobre la sesión de la petición.
- `tests/test_user_service.py`: ocho tests nuevos, once casos. La construcción de `UserService` pasa a `_build_service`, que usan `user_service`
  y la fixture nueva `session_service` (sesión real). `LoopProbe` es el doble que la fase B reutiliza. Ninguna aserción anterior cambió.
- `tests/test_token_failure_paths.py`: su construcción de `UserService` pasa la `UnitOfWork`, con `create_autospec`.

## Evidencia
Arranque: árbol limpio en `836fd1e`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `63d153f`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1954 passed, 0 failed | 1954 passed, 0 failed | 1965 passed, 0 failed |
| Cobertura | 99.54 % | 99.54 % | 99.55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 138 archivos | 0 errores en 138 archivos | 0 errores en 138 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, sobre los dos archivos de tests:
1. Sin tocar `app/`: `ImportError: cannot import name 'ABSENT_ACCOUNT_HASH'`, y no se recoge ningún test.
2. Con solo el andamiaje (el constructor, `release_connection` y la constante vacía) y `authenticate_user` como estaba: `6 failed, 60 passed`.

| Caso del plan | Test | Rojo del paso 2 |
|---|---|---|
| El bucle atiende mientras se compara | `test_the_loop_attends_while_the_login_compares_the_password` | `[False] == [True]` |
| Sin transacción abierta, con cuenta y sin ella | `test_the_login_compares_with_no_transaction_open` (2 casos) | `[True] == [False]`; `[] == [False]` |
| Correo que no existe y cuenta en la papelera | `test_a_login_without_an_account_compares_against_the_absent_hash` (2 casos) | `Called 0 times` |
| Mismo algoritmo y costo que un hash nuevo | `test_the_absent_hash_costs_as_much_as_a_new_one` | `[] == ['2b', '12']` |
| Sin cuenta nadie entra | `test_without_an_account_nobody_enters_even_if_the_comparison_matches` | congela: ya pasaba |
| Clave errada y correo que no existe, misma respuesta | `test_a_wrong_password_and_an_unknown_email_get_the_same_answer` | congela: ya pasaba |
| Cuenta inactiva: 401 y 403 | `test_an_inactive_account_is_told_so_only_with_its_password` (2 casos) | congela: ya pasaba |
| El token abre `GET /usuarios/mi-perfil` | `test_the_token_of_a_login_opens_the_profile` | congela: ya pasaba |

Compuerta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
143 files already formatted
All checks passed!
Success: no issues found in 138 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2294      8    350      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
1965 passed, 129 warnings in 92.43s (0:01:32)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los cinco archivos tocados: sin errores. `app/core/security.py` no cambia.

Conteos de la "Verificación final" tras esta fase: salidas al hilo, 1; llamadas directas a las funciones de clave, 3 (las dos altas y
`superadmin_bootstrap.py:59`); sitios que sueltan la conexión, 1; confirmaciones en repositorios, 9; construcciones de `UserService`, 3.

## Residuales
- **Las dos altas siguen calculando dentro del bucle, y el correo sigue saliendo con la conexión tomada:** son de la fase B.
- **La suite no ve agotarse el fondo de conexiones** (una sola conexión): lo prueba la ronda, después de B. En esta fase no se midió ningún
  tiempo ni se ejecutó nada contra PostgreSQL.
- **El código cita ADR-0045, que no existe todavía:** lo crea la fase C.
- **Context7 no conectó en esta sesión:** no se consultó. No hizo falta ninguna API fuera de las que el plan ya leyó en `venv/`.

## Dudas
Ninguna.
