# Handoff — BE-70 · Fase D (una reserva sin pagar por turista: índice, relación y migración)

- **Commit de la fase:** `ada54e7` — `feat(reservations): let a tourist hold one pending reservation at a time`
  (el mensaje exacto del plan, `plan.md:562-580`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico salvo el salto de línea final que añade `git log --format=%B`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `d2d33ae` (bitácora de A, B, C y el P0 de David).
- `current_target` = `Fase_D`.
- **Precondición de la fase ("Antes de empezar", `plan.md:545`):** el paso P0 de David está en
  `docs/bitacora/2026-12-12.md`, tramo "Paso P0 de David: las tres salidas coinciden" (commit `d2d33ae`): `localhost
  5432 ecotur_db`, `b19c3f5a7b32 (head)` y `(0 rows)`; las tres coinciden con lo esperado. No lo corrí yo: lo leí.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1001 passed, 40 warnings in 40.31s` · `TOTAL 1250 10 192 6 98.89%` ·
  `Compuerta superada.` Igual que la salida de la fase C (`handoff-Fase_C.md`); respecto de la línea base de
  `verificacion.md` (992 passed, 98,89 %) solo suma los 9 tests de C.

## Archivos tocados

- `app/models/reservation.py`: `_UNPAID = "status = 'pending'"`; índice `uq_reservation_one_pending_per_user`
  (`user_id`, `unique=True`, `postgresql_where` y `sqlite_where` con el mismo texto); relación
  `user: Mapped[User] = relationship()` (sin `back_populates`, sin cascada propia); docstring de la clase.
- `alembic/versions/b70a4c1e2d93_reservations_one_pending_per_user.py` (nuevo): `down_revision = 'b19c3f5a7b32'`;
  `upgrade()` crea solo el índice, `downgrade()` borra solo el índice.
- `tests/test_models_schema.py`: el índice compilado en PostgreSQL y SQLite, los tres índices de la tabla, la relación.
- `tests/test_reservations_schema.py`: segunda `pending` del mismo turista rechazada; una `pending` con cinco en otros
  estados; la migración en un SQLite propio (rechaza, baja y deja los otros dos índices); su SQL de PostgreSQL; los dos
  tests que guardaban varias `pending` de un usuario pasan a usuarios distintos.

Método: el bloque `~~~~diff` del Anexo D (`plan.md:1682-2085`, 404 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Ningún cambio fuera del Anexo.

## TDD

- RED, solo los dos archivos de tests aplicados, `pytest -q`: `6 failed, 1002 passed, 40 warnings, 2 errors in
  38.30s` (lo que espera el plan). Los 6: `test_unpaid_reservation_index_compiles_with_its_where[postgresql]` y
  `[sqlite]`, `test_reservations_have_exactly_their_three_indexes`,
  `test_reservation_reads_its_tourist_without_cascading_to_it`,
  `test_a_second_pending_reservation_of_the_same_tourist_is_refused`,
  `test_postgresql_one_pending_migration_writes_the_where_and_drops_only_the_index`. Los 2 errores (la migración aún no
  existía): `test_one_pending_migration_refuses_a_second_pending_of_a_tourist` y
  `test_one_pending_migration_downgrade_drops_only_its_index`.
- GREEN: la compuerta de abajo.
- **Paridad modelo ↔ migraciones en SQLite** (criterio de aceptación), en una copia `git archive HEAD` del scratchpad
  (sin `.env`; `app.__file__` → `…\scratchpad\parity\app\__init__.py`), con
  `DATABASE_URL=sqlite+aiosqlite:///./parity.db`: tablas creadas con los modelos de antes de D,
  `alembic stamp b19c3f5a7b32`, Anexo D aplicado, y después:
  ```
  INFO  [alembic.runtime.migration] Running upgrade b19c3f5a7b32 -> b70a4c1e2d93, reservations: one unpaid reservation per tourist (BE-70)
  b70a4c1e2d93 (head)
  No new upgrade operations detected.
  INFO  [alembic.runtime.migration] Running downgrade b70a4c1e2d93 -> b19c3f5a7b32, reservations: one unpaid reservation per tourist (BE-70)
  INFO  [alembic.runtime.migration] Running upgrade b19c3f5a7b32 -> b70a4c1e2d93, reservations: one unpaid reservation per tourist (BE-70)
  No new upgrade operations detected.
  b70a4c1e2d93 (head)
  ```
  (en orden: `upgrade head`, `current`, `check`, `downgrade -1`, `upgrade head`, `check`, `heads`).
- **Mutantes del criterio**, cada uno en su copia del scratchpad (la de paridad, con el Anexo D), suite completa
  (`pytest -q`, uno a uno, `timeout 600`, `--basetemp` propio), nunca en el árbol de trabajo:
  - **MD1** (modelo: índice del turista con `status IN ('pending', 'confirmed')`): muerto, `3 failed, 1007 passed`:
    `test_unpaid_reservation_index_compiles_with_its_where[postgresql]`, `[sqlite]`,
    `test_a_tourist_keeps_one_pending_and_any_number_in_other_states`. Coincide con la tabla del plan (`3 failed`).
  - **MD2** (migración: la misma condición): muerto, `2 failed, 1008 passed`:
    `test_one_pending_migration_refuses_a_second_pending_of_a_tourist`,
    `test_postgresql_one_pending_migration_writes_the_where_and_drops_only_the_index`. Coincide (`2 failed`).
  - **MD3** (`downgrade` no borra el índice, `pass`): muerto, `3 failed, 1007 passed`:
    `test_one_pending_migration_refuses_a_second_pending_of_a_tourist`,
    `test_one_pending_migration_downgrade_drops_only_its_index`,
    `test_postgresql_one_pending_migration_writes_the_where_and_drops_only_the_index`. Coincide (`3 failed`).
  - **MD4** (sin la relación `user`): muerto, `1 failed, 1009 passed`:
    `test_reservation_reads_its_tourist_without_cascading_to_it`. Coincide (`1 failed`).
- `test-sanitizer`, solo como checklist (sección "Ecotur Enterprise Test Standards"): ningún mock; los usuarios salen
  de `persist_user`/`make_user`; nombres y aserciones en inglés; ninguna aserción sobre texto en español; la fase no
  toca HTTP ni ABAC. No se reescribió ninguna prueba.

## Diff del commit (`git show --stat ada54e7`)

```
 ...0a4c1e2d93_reservations_one_pending_per_user.py |  43 ++++++
 app/models/reservation.py                          |  24 +++-
 tests/test_models_schema.py                        |  37 +++++-
 tests/test_reservations_schema.py                  | 146 ++++++++++++++++++---
 4 files changed, 224 insertions(+), 26 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0. Bloque RESUMEN literal:

```
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Cifras literales: `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source files`
· `Analyzed 60 files, 166 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` · `1010 passed, 40 warnings in 41.17s` ·
`TOTAL 1253 10 192 6 98.89%`.

Contra el criterio de aceptación del plan (`1010 passed`, 98,89 %, mypy 77): coincide. Ratchet: cobertura 98,89 % =
98,89 %; contratos 4 kept = 4; ruff 0 y mypy 0 en los totales.

Sobre los archivos tocados: `python -m ruff check` → los tres de `app/` y `tests/` sin errores; `python -m mypy` sobre
los cuatro → `Success: no issues found in 4 source files`.

## Residuales

- **La migración no pasa `ruff` si se le pasa por ruta explícita** (`ruff check` → 5 errores, UP035, I001, UP007 ×3;
  `ruff format --check` → la reformatearía: comillas simples). No es deuda nueva ni la compuerta la ve:
  `pyproject.toml:61` tiene `extend-exclude = ["alembic/versions", …]` (con `--force-exclude`, `No Python files
  found`), y la migración anterior `b19c3f5a7b32_reservations.py` lleva el mismo estilo de la plantilla de Alembic
  (`from typing import Sequence, Union`, comillas simples). El archivo es el del Anexo D byte a byte; no lo toqué.
- Nada más fuera de alcance.

## Dudas y siguiente paso

- **Paso P1 de David** contra PostgreSQL (`plan.md:887-908`: `alembic upgrade head`, `current`, `check` y el
  `indexdef` de `pg_indexes`), antes de `/auditar BE-70 D`. Su salida literal, a la bitácora.
- Siguiente fase: `Fase_E` (`current_target`).
