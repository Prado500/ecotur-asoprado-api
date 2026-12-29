# Handoff BE-102 · Fase B

Commit: `61f2780` `fix(users): free the loop and the connection when creating accounts`

**Parada de David:** la fase C no empieza hasta que él corra su ronda y `ronda-postgres.md` esté en el repositorio.

## Archivos tocados
```
 app/services/user_service.py      |  20 +++++++-
 tests/test_auth.py                |  86 ++++++++++++++++++++++++++++++++
 tests/test_user_service.py        | 102 +++++++++++++++++++++++++++++++++++++-
 tests/test_verification_resend.py |  38 ++++++++++++++
 4 files changed, 243 insertions(+), 3 deletions(-)
```

- `register_tourist`: comprueba las dos versiones, calcula la clave en otro hilo, consulta el duplicado, guarda, audita y suelta la conexión.
- `create_administrative_account`: suelta la conexión que abrió el guard, calcula en otro hilo y después consulta el duplicado.
- `resend_verification_link`: suelta la conexión después de guardar la hora del envío. Si no toca enviar enlace, no sale correo y no se suelta antes.
- Los tres docstrings dicen el porqué del orden y citan ADR-0045.
- Tests: siete nuevos, diez casos. Ninguna aserción anterior cambió.

## Evidencia
Arranque: árbol limpio en `1f1a6a6`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `63d153f`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1954 passed, 0 failed | 1965 passed, 0 failed | 1975 passed, 0 failed |
| Cobertura | 99.54 % | 99.55 % | 99.55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores | 0 errores | 0 errores |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests nuevos y `app/` sin tocar, sobre los tres archivos de tests: fallan 6 casos, los seis que no congelan. Con el código, los
tres archivos dan `131 passed`.

| Caso del plan | Test | Rojo |
|---|---|---|
| El bucle atiende mientras se calcula, en cada alta | `test_the_loop_attends_while_creating_an_account_computes_the_password` (2 casos) | `[False] == [True]` |
| Sin transacción abierta y antes de consultar, en cada alta | `test_creating_an_account_computes_before_its_first_query_with_no_transaction_open` (2 casos) | primero `('look up', True)`, y el cálculo con `True` |
| El correo del registro sale sin transacción; quedan cuenta y fila | `test_the_registration_email_leaves_with_no_transaction_open` | `[True] == [False]` |
| El correo del reenvío sale sin transacción; queda la hora, sin fila | `test_the_new_link_leaves_with_no_transaction_open` | `[True] == [False]` |
| Una versión vencida, de cada texto, no calcula ninguna clave | `test_an_outdated_version_is_refused_without_computing_a_password` (2 casos) | congela: ya pasaba |
| Registro repetido: 400, sin cuenta ni fila nuevas | `test_a_repeated_registration_leaves_no_account_nor_audit_row` | congela: ya pasaba |
| Alta repetida por un superadmin: 400, sin cuenta ni fila nuevas | `test_a_superadmin_repeating_an_account_leaves_no_account_nor_audit_row` | congela: ya pasaba |

Compuerta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`):
```
Contracts: 4 kept, 0 broken.
TOTAL                                       2299      8    350      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
1975 passed, 129 warnings in 94.59s (0:01:34)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los cuatro archivos tocados: `All checks passed!` y `Success: no issues found in 4 source files`.

Conteos de la "Verificación final" tras esta fase: salidas al hilo, 3; llamadas directas a las funciones de clave, 1
(`superadmin_bootstrap.py:59`); sitios que sueltan la conexión, 4; confirmaciones en repositorios, 9; construcciones de `UserService`, 3; lo que
no se toca, sin salida.

## Residuales
- **Nada se midió ni se ejecutó contra PostgreSQL.** La suite usa una sola conexión y no ve agotarse el fondo: lo prueba la ronda.
- **Una clave con un sustituto suelto (`"\ud800"`), el hallazgo opcional de la auditoría de A, alcanza también a las altas:** `get_password_hash`
  la pasa a UTF-8 antes de consultar, así que un alta repetida con ella pasaría de 400 a 500, como con más de 72 bytes. Leído en el código, no
  ejecutado. Es de la familia de `(backlog BE-99)`; si ADR-0045 lo nombra, lo decide David antes de la C.
- **La fixture `request_sessions` está repetida** en `tests/test_auth.py` y `tests/test_verification_resend.py`: su sitio natural es
  `tests/conftest.py`, que el plan no deja tocar (verificación final, punto 6).
- **El código cita ADR-0045, que no existe todavía:** lo crea la fase C.
- **Context7 no conectó en esta sesión.** `asyncio.to_thread` y `Session.commit` se leyeron en la librería instalada en `venv/`.

## Dudas
Ninguna.
