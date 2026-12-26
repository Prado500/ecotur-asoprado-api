# Handoff BE-97 · Fase F

Commit: `e1d18d7` `fix(schemas): answer 422 to a query value PostgreSQL refuses`

## Archivos tocados
```
 app/api/routers/user.py              |   9 +--
 app/schemas/reservation.py           |   4 +-
 app/schemas/user.py                  |   5 +-
 tests/test_query_parameter_limits.py | 129 +++++++++++++++++++++++++++++++++++
 4 files changed, 139 insertions(+), 8 deletions(-)
```

- `schemas/reservation.py`: las dos líneas del plan y nada más: el máximo de `offset` en `PageQuery` y el `pattern` de `cedula`.
- `schemas/user.py`: el `pattern` de `UserDirectoryQuery.search` y su frase en el docstring.
- `routers/user.py`: los dos textos de E2 (O1) en los docstrings; ningún código.
- `test_query_parameter_limits.py`: los 16 casos del plan. Ningún test existente cambia.

## Evidencia
Arranque: árbol limpio en `aecad25`; `current_target` = `Fase_F`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `767b47b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1600 passed, 0 failed | 1697 passed, 0 failed | 1713 passed, 0 failed |
| Cobertura | 99.39 % | 99.48 % | 99.48 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 123 archivos | 0 errores en 124 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin el código (`pytest tests/test_query_parameter_limits.py --no-cov`):
```
10 failed, 6 passed in 3.02s
```
Es lo que anunciaba la sonda del plan. Los seis del carácter nulo fallan en su aserción (`assert 200 == 422`); los cuatro de
`offset`, con `OverflowError: Python int too large to convert to SQLite INTEGER`. Los seis que pasan son los de 200, que fijan lo
que no debía cambiar. Después del código, `16 passed`.

Los cuatro archivos, sin errores: `ruff check`, `All checks passed!`; `mypy`, `Success: no issues found in 4 source files`.

Compuerta, con los cuatro archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
129 files already formatted
All checks passed!
Success: no issues found in 124 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.48%
1713 passed, 98 warnings in 73.25s (0:01:13)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

"Verificación final" del plan, los 14 comandos, todos con lo esperado (del 1 al 9 y del 11 al 14, con el commit ya hecho):

| # | Salida |
|---|---|
| 1 | vacía |
| 2 | `app/models/user.py`, `app/repositories/user_repository.py` |
| 3 | una línea, `app/repositories/user_repository.py:135` |
| 4 | `2` |
| 5 | `2` |
| 6 | `alembic/versions/b97e2c5a1d40_users_search_text.py` |
| 7 | vacía |
| 8 | el archivo del ADR; ningún `<fecha>` |
| 9 | `README.md:2`, `README.es.md:2`; ninguna frase vieja |
| 10 | exit 0, 99.48 % (la compuerta de arriba) |
| 11 | dos líneas: `app/schemas/reservation.py:167` (`cedula`) y `app/schemas/user.py:241` (`search`) |
| 12 | una línea, `app/schemas/reservation.py:103` |
| 13 | `2	2	app/schemas/reservation.py` |
| 14 | `2`; ninguna frase vieja |

## Residuales
- **No comprobado:** estas peticiones contra PostgreSQL con el código nuevo. La suite corre en SQLite `(backlog BE-31)`; los tests
  comprueban que el 422 sale del DTO, antes de la consulta.
- **`GET /auditoria/`** conserva los dos huecos `(backlog BE-94)`, y el carácter nulo en los cuerpos JSON queda fuera (E2).
- **Para el cierre (sesión Mentor), según el plan:** las filas de BE-97 y de A8, PLAN §2b, y si `AGENTS.md` §3 lleva una línea para
  ADR-0039.

## Dudas
Ninguna.
