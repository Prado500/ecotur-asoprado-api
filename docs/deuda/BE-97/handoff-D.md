# Handoff BE-97 · Fase D

Commit: `e686d2f` `feat(users)!: search, filter and page the account listings`

## Archivos tocados
```
 app/api/routers/user.py      |  19 +++-
 app/main.py                  |   2 +
 app/schemas/user.py          |  17 ++++
 app/services/user_service.py |  57 ++++++++---
 tests/test_user_directory.py | 229 +++++++++++++++++++++++++++++++++++++++++++
 5 files changed, 308 insertions(+), 16 deletions(-)
```

- `schemas/user.py`: `UserDirectoryQuery(PageQuery)`, con `search` (150 caracteres como mucho, E1) y `role`.
- `routers/user.py`: las dos rutas reciben `query` y la pasan a su método del servicio.
- `user_service.py`: los dos métodos reciben `query` y comparten `_list_accounts`, un método privado nuevo. Con `role`, pide la
  intersección con `visible_roles`; el rol del schema pasa al del modelo por su valor.
- `main.py`: las etiquetas "búsqueda" y "rol" del 422.
- `test_user_directory.py`: 64 casos, 32 por ruta.
- **Añadido sobre la lista del plan:** `test_be97_admin_filters_by_tourist` (un admin que filtra por el rol que sí ve).

## Evidencia
Arranque: árbol limpio en `7894f2d`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `767b47b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1600 passed, 0 failed | 1633 passed, 0 failed | 1697 passed, 0 failed |
| Cobertura | 99.39 % | 99.40 % | 99.48 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 122 archivos | 0 errores en 123 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin el código (`pytest tests/test_user_directory.py --no-cov`):
```
54 failed, 10 passed in 2.65s
```
Los 54 fallan en su aserción: llegan cuentas de más, o 200 donde se espera 422. **Los 10 que pasaron antes del código** fijan algo
que la fase no debía cambiar, y con los parámetros ignorados ya se cumplía: la búsqueda en blanco (4), el admin que filtra por
turista (2) y que cada listado se quede con sus cuentas (4). Después del código, `64 passed`.

Los cinco archivos, sin errores: `ruff check`, `All checks passed!`; `mypy`, `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
128 files already formatted
All checks passed!
Success: no issues found in 123 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.48%
1697 passed, 88 warnings in 65.99s (0:01:05)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación: cada caso de 200 compara el código y la lista exacta de cédulas, en orden; cada 422, el código y
`raw_field`. `tests/test_route_guards.py` no cambia. Comandos 4 y 5 de la "Verificación final": `2` y `2`.

## Residuales
- **Los docstrings de las dos rutas** solo ganan la línea de `query`. La frase sobre lo que un admin no recibe (el opcional de la
  fase A en `gaps.md`) queda como estaba: la resuelven David y la sesión Mentor al final (E1).
- **No comprobado:** las dos rutas contra PostgreSQL. La suite corre en SQLite `(backlog BE-31)`.

## Dudas
- **Un carácter nulo en `search` (`?search=%00`).** Pasa el DTO, y PostgreSQL no admite ese carácter en un texto, así que
  probablemente la ruta responda 500 y no 422. Es una lectura del código: no se probó. El plan no lo contempla y aquí no se añade
  nada. El filtro `cedula` de `GET /reservas/` (`app/schemas/reservation.py:167`) tampoco lo descarta.
