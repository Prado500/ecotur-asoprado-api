# Handoff BE-97 · Fase B

Commit: `cfd8d03` `feat(users): keep a normalized search text on every account`

**Sigue una parada de David:** la auditoría de la B y, después, su ronda contra PostgreSQL ("Pasos de David" del plan), antes de la C.

## Archivos tocados
```
 alembic/versions/b97e2c5a1d40_users_search_text.py |  73 +++++++++
 app/models/user.py                                 |  45 +++++-
 tests/test_migration_search_text.py                | 154 +++++++++++++++++++
 tests/test_models_schema.py                        |   1 +
 tests/test_user_search_text.py                     | 171 +++++++++++++++++++++
 5 files changed, 442 insertions(+), 2 deletions(-)
```

- `app/models/user.py`: `normalize_search_text`, la columna `search_text` (`Text`, obligatoria, sin índice ni valor por defecto) y
  `fill_search_text`, el evento `before_insert` / `before_update` que la llena. Ningún archivo de `app/services/` cambia.
- Migración `b97e2c5a1d40`, después de `b74c5e1d8a30`: añade la columna vacía, la rellena fila por fila con su copia de la regla y la
  deja obligatoria. `downgrade` la quita.
- `test_user_search_text.py` (16 casos): la regla; el registro, el alta de un admin y `bootstrap_superadmin`; los tres `PATCH` del plan.
- `test_migration_search_text.py` (4): los del plan, más que la base rechaza `NULL` después de migrar.
- **Añadido sobre la lista del plan:** `test_be97_refused_update_leaves_the_search_text` (un 403 y un 422 no mueven la columna), por
  los casos de fallo que pide AGENTS §5.

## Evidencia
Arranque: árbol limpio en `af16d4f`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `767b47b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1600 passed, 0 failed | 1600 passed, 0 failed | 1620 passed, 0 failed |
| Cobertura | 99.39 % | 99.39 % | 99.40 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 120 archivos | 0 errores en 122 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin el modelo ni la migración (`--no-cov`), en dos corridas. La primera, con los tres archivos:
```
E   ImportError: cannot import name 'normalize_search_text' from 'app.models.user' (C:\projects\ecotur-asoprado\app\models\user.py)
ERROR tests/test_user_search_text.py
1 error in 0.60s
```
La segunda, sin ese archivo:
```
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[users]
ERROR tests/test_migration_search_text.py::test_migration_fills_the_text_of_every_account
ERROR tests/test_migration_search_text.py::test_migration_leaves_a_column_that_refuses_null
ERROR tests/test_migration_search_text.py::test_migration_upgrades_a_table_without_rows
ERROR tests/test_migration_search_text.py::test_migration_downgrade_drops_only_its_column
1 failed, 23 passed, 4 errors in 1.16s
```
**Alcance de ese RED:** los 16 casos de `test_user_search_text.py` fallaron juntos, al importar, y los 4 de la migración, en su
fixture, porque el archivo no existía. No se vio fallar cada aserción por separado.

Los cinco archivos, sin errores: `ruff check`, `All checks passed!`; `mypy`, `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
127 files already formatted
All checks passed!
Success: no issues found in 122 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.40%
1620 passed, 76 warnings in 68.39s (0:01:08)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Una sola cabeza: lo comprueba `tests/test_migration_chain.py`, en verde con la migración nueva.

Dos sondas fuera del repositorio, sin tocar ninguna base de David:
- El DDL que Alembic escribe para PostgreSQL, sin conexión y con la lectura de filas sustituida por una lista vacía:
```
ALTER TABLE users ADD COLUMN search_text TEXT;
ALTER TABLE users ALTER COLUMN search_text SET NOT NULL;
ALTER TABLE users DROP COLUMN search_text;
```
- El evento, en SQLite, con una sesión que olvida los objetos al confirmar: cambiar solo el apellido recalcula el texto entero, y cambiar
  solo el teléfono da `UPDATE users SET phone=? WHERE users.id = ?`, sin la columna.

## Residuales
- **No comprobado: la migración contra PostgreSQL.** Es la ronda de David; aquí solo corrió en SQLite. El criterio de aceptación "la
  ronda de David sale como está escrita" sigue abierto.
- Desde este commit el modelo exige la columna: hasta que David migre su base local, la aplicación de esta rama no puede leer ni crear
  cuentas en ella.
- La migración sigue el formato de `ruff` (comillas dobles, `str | None`) y no el de las anteriores: el ritual de salida exige `ruff`
  sin errores en lo tocado. La compuerta no revisa `alembic/`.
- Los docstrings nuevos citan ADR-0039, que se escribe en la fase E (previsto en el plan).

## Dudas
Ninguna.
