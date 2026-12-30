# Handoff BE-102 · Fase C

Commit: `2d35f2c` `fix(auth): compute passwords in one thread of their own`

**Parada de David:** la fase D no empieza hasta que él corra su ronda y `ronda-postgres.md` esté en el repositorio.

## Archivos tocados
```
 app/core/password_thread.py  | 39 +++++++++++++++++++
 app/services/user_service.py | 27 ++++++-------
 tests/test_user_service.py   | 93 ++++++++++++++++++++++++++++++++++++++++++++
 3 files changed, 146 insertions(+), 13 deletions(-)
```

- `password_thread.py` (nuevo): `PASSWORD_THREADS = 1` con su porqué, un `ThreadPoolExecutor` creado al cargar el módulo (hilos con prefijo
  `password`) y `run_in_password_thread`, asíncrona y tipada.
- `user_service.py`: el login y las dos altas la usan con las mismas funciones y argumentos; sale `import asyncio`. El orden no cambia. En el
  resto del diff solo cambian sus tres docstrings.
- Tests: dos nuevos y un doble, `MeetingProbe`. El diff de `tests/test_user_service.py` no borra ni cambia ninguna línea: solo añade.

## Evidencia
Arranque: árbol limpio en `d2e3b9a`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `63d153f`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1954 passed, 0 failed | 1975 passed, 0 failed | 1977 passed, 0 failed |
| Cobertura | 99.54 % | 99.55 % | 99.55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores | 0 errores | 0 errores |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests nuevos y `app/` sin tocar, sobre `tests/test_user_service.py`: `2 failed, 52 passed`.

| Caso del plan | Test | Rojo |
|---|---|---|
| Un login, un registro y un alta por un superadmin no calculan nunca a la vez | `test_passwords_asked_for_at_once_are_never_computed_at_once` | `[True, True, False] == [False, False, False]` |
| Un login termina con el ejecutor por defecto ocupado | `test_a_login_does_not_wait_behind_the_default_executor` | `TimeoutError` a los 3 s |

Con el código, `test_user_service.py`, `test_auth.py`, `test_verification_resend.py` y `test_token_failure_paths.py` dan `153 passed`.

Compuerta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
Contracts: 4 kept, 0 broken.
TOTAL                                       2306      8    350      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
1977 passed, 129 warnings in 98.63s (0:01:38)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los tres archivos tocados: `All checks passed!` y `Success: no issues found in 3 source files`.

"Verificación final" del plan, tras esta fase: 1, sin salida; 2, tres líneas, todas en `user_service.py`; 3, dos, las dos en
`password_thread.py`; 4, una (`superadmin_bootstrap.py:59`); 5, cuatro; 6, 9; 7, 3 y 0; 8 y 9, sin salida; 11, 8 archivos (el noveno es el
ADR, de la D). La 10 es de la D.

## Residuales
- **Nada se midió ni se ejecutó contra PostgreSQL.** La suite comprueba que no se calculan dos claves a la vez, no cuánto procesador le queda al
  bucle: lo prueba la ronda.
- **Lo que pasa con las claves en cola al apagar el servidor** está en el docstring del módulo como lo dice el plan. No se ejecutó en esta fase.
- **`asyncio.to_thread` copia las variables de contexto al hilo, y `run_in_password_thread` no.** Hoy no afecta: `app/` no usa ninguna.
- **El código cita ADR-0045, que no existe todavía:** lo crea la fase D.
- **`progress.json`, descripción de la fase B:** todavía dice "Lleva parada de David", que E1 pasó a la C. No se tocó: es de otra fase.
- **Context7 no conectó en esta sesión.** `asyncio.to_thread` y `ThreadPoolExecutor` se leyeron en la biblioteca estándar de Python 3.14.3, y la
  firma de `run_in_executor`, en los tipos que trae `mypy`.

## Dudas
Ninguna.
