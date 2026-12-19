# Handoff BE-16 · Fase C

Commit: `f99a486` `feat(payments): add the payment_attempts table, one row per attempt`

## Archivos tocados
`app/models/payment.py` (nuevo), `app/models/__init__.py`, `alembic/versions/b16d2a7c4e91_payment_attempts.py`
(nuevo), `tests/test_models_schema.py`, `tests/test_migration_payment_attempts.py` (nuevo): los cinco de la fase.

```
 alembic/versions/b16d2a7c4e91_payment_attempts.py |  94 ++++++++
 app/models/__init__.py                            |   2 +
 app/models/payment.py                             |  96 ++++++++
 tests/test_migration_payment_attempts.py          | 278 ++++++++++++++++++++++
 tests/test_models_schema.py                       |  63 +++++
 5 files changed, 533 insertions(+)
```

## Cómo se aplicó
El bloque `diff` del Anexo C (líneas 1906-2512 de `plan.md`, sin las cercas) se extrajo con `sed -n` a un archivo del
scratchpad, fuera del repo. `git apply --check` lo aceptó entero. RED: `git apply --include='tests/*'`; GREEN:
`git apply --exclude='tests/*'`. Ninguna otra edición. Byte a byte: `git apply --reverse --check` del Anexo sobre
`HEAD` pasa, y el commit y el Anexo tienen las mismas 533 líneas `+`/`-`. Los blobs commiteados no llevan `\r`
(`git cat-file -p` → 0).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_C`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a la salida de la fase B): 1269 passed, 60 warnings, 99.15 %, ruff format
102 files, ruff check 0, mypy 0 en 97, import-linter 4 kept / 0 broken.

RED (solo los tests, `pytest -q`), igual al esperado por el plan:
```
FAILED tests/test_migration_payment_attempts.py::test_postgresql_upgrade_creates_the_type_the_checks_and_the_partial_indexes
FAILED tests/test_migration_payment_attempts.py::test_postgresql_downgrade_drops_the_indexes_the_table_and_the_type
FAILED tests/test_models_schema.py::test_metadata_holds_exactly_the_frozen_tables
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[payment_attempts]
FAILED tests/test_models_schema.py::test_enum_types_keep_their_postgres_names_and_labels
FAILED tests/test_models_schema.py::test_kept_approval_index_compiles_with_its_where[postgresql]
FAILED tests/test_models_schema.py::test_kept_approval_index_compiles_with_its_where[sqlite]
FAILED tests/test_models_schema.py::test_one_pending_index_compiles_with_its_where[postgresql]
FAILED tests/test_models_schema.py::test_one_pending_index_compiles_with_its_where[sqlite]
FAILED tests/test_models_schema.py::test_payment_attempts_have_exactly_their_four_indexes
FAILED tests/test_models_schema.py::test_check_constraints_keep_their_names_and_conditions
ERROR (x12) tests/test_migration_payment_attempts.py::test_upgrade_* y test_downgrade_drops_the_table (la fixture no encuentra la migración)
11 failed, 1266 passed, 60 warnings, 12 errors in 48.30s
```

`./venv/Scripts/python.exe -m alembic heads` → `b16d2a7c4e91 (head)`.

Mutantes (suite entera, uno por uno con un script del scratchpad que reemplaza una cadena única y restaura el
archivo; `sha1sum -c` de los dos archivos después → OK):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MC1 | la migración crea `uq_payment_attempt_one_kept_approval` sin `WHERE` | `4 failed, 1285 passed, 60 warnings` | igual |
| MC2 | la migración sin el CHECK de `refund_due` | `2 failed, 1287 passed, 60 warnings` | igual |
| MC3 | la clave foránea de la migración en `CASCADE` | `2 failed, 1287 passed, 60 warnings` | igual |
| MC4 | `down_revision = 'b80a1d4c7e29'` | `1 failed, 1288 passed, 60 warnings` (`test_the_migrations_have_a_single_head`) | igual |
| MC5 | el modelo declara la aprobación conservada sin `WHERE` | `2 failed, 1287 passed, 60 warnings` | igual |
| MC6 | la migración crea `uq_payment_attempt_one_pending` sin `WHERE` | `4 failed, 1285 passed, 60 warnings` | igual |
| MC7 | el modelo declara el intento abierto sin `WHERE` | `2 failed, 1287 passed, 60 warnings` | igual |

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
104 files already formatted
All checks passed!
Success: no issues found in 99 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1658     10    250      6  99.16%
Required test coverage of 92.0% reached. Total coverage: 99.16%
1289 passed, 60 warnings in 51.82s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Sobre lo tocado: `mypy` de los cinco → `Success: no issues found in 5 source files`. `ruff check --force-exclude` de
los cinco → `All checks passed!`; `ruff format --check --force-exclude` → `4 files already formatted` (la migración
queda fuera por `extend-exclude = ["alembic/versions", ...]` de `pyproject.toml`). Ratchet: 1269 → 1289 passed,
99.15 % → 99.16 %, 4 kept → 4 kept, ruff y mypy 0 → 0. Criterio de aceptación de la fase (1289 passed, 99,16 %,
104 archivos, mypy 99, cabeza `b16d2a7c4e91`, MC1-MC7 muertos): cumplido.

`test-sanitizer`, como checklist sobre los tests de la fase: sin mocks; la base es un SQLite propio de la fixture,
creado con los modelos (no a mano por test); nombres en inglés; las aserciones son sobre nombres de índices, filas,
conteos, `IntegrityError` y SQL generado, nunca sobre texto en español (los nombres del paquete y de la turista son
datos de la fixture, no se afirma sobre ellos). Cada camino feliz tiene sus casos de fallo y de borde. Nada que
reescribir.

## Residuales
- `ruff check`/`ruff format --check` con la ruta de la migración pasada explícitamente y **sin** `--force-exclude`
  dan 5 errores (UP035, I001, UP007 x3) y "would be reformatted" (comillas simples). Es el estilo que Alembic genera y
  el de las migraciones anteriores (`b81a3e6f0c52` da los mismos 5); `alembic/versions` está excluido del lint por
  `pyproject.toml` y el Anexo exige el archivo byte a byte. No se tocó.

## Dudas
Ninguna.
