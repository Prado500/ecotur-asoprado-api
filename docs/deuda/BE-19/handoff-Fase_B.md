# Handoff BE-19 · Fase B

Commit: `2e9eb0f` `refactor(services): rename the max_capacity column to party_size` (mensaje exacto del bloque
"Fase B" del plan: `sed -n '374,393p' plan.md | sed 's/^  //'` pasado a `git commit -F`).

Plan de registro: encabezado de `plan.md` ("aprobado por David el 1 dic 2026, 15:12, con E0 y E1") y "Enmiendas
aprobadas" (E0, E1; ninguna cambia la fase B). Precondición M0 de David: registrada en `docs/bitacora/2026-12-03.md`
(`alembic current` → `a64d0c2e7f15 (head)`, `alembic check` → `No new upgrade operations detected.`, 6 paquetes).

## Ritual de arranque
- `git status --short`: limpio. HEAD `32269b5` en `item/be-19`. `current_target` = `Fase_B`. `gaps.md` de la fase A:
  PASS, 0 bloqueantes.
- `git fetch origin`: correcto. `Base develop` de `verificacion.md` = `aa60d86`; `git rev-parse --short origin/develop`
  = `aa60d86`; `git rev-parse --short $(git merge-base HEAD origin/develop)` = `aa60d86`. Línea base vigente.
- Compuerta completa antes de tocar nada, **exit 0** a la primera (sin bloqueo de Application Control en mypy ni en
  import-linter): `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` ·
  `Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` ·
  `TOTAL 1114 10 160 6 98.74%` · `866 passed, 29 warnings in 34.81s` · `Compuerta superada.` Igual que la verificación.

## Cómo se aplicó el Anexo B
- `sed -n '877,1094p' docs/deuda/BE-19/plan.md` (el contenido de la valla ```` ```diff ```` de las líneas 876 y 1095)
  a un archivo del scratchpad; `git apply --check` en verde para los 5 archivos.
- RED: `git apply --include='tests/*'` (solo los tres archivos de tests). GREEN: `git apply --exclude='tests/*'`
  (modelo y migración). Nada se escribió con Edit/Write, así que el hook de formato no tocó la migración
  `(backlog AF-18)`: `cmp` del blob de `HEAD` contra las líneas 882–915 del plan sin el `+` → igual.
- Finales de línea: `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los 5 archivos. `git diff --check`: sin
  salida.

## RED (solo tests, `./venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`)
```
FAILED tests/test_migration_party_size.py::test_postgresql_gets_a_rename_and_never_a_drop
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]
FAILED tests/test_service_repository.py::test_save_service_commits_pending_changes_and_returns_the_row
FAILED tests/test_service_repository.py::test_save_service_raises_when_the_row_never_existed
FAILED tests/test_service_repository.py::test_save_service_raises_when_the_row_was_physically_deleted
FAILED tests/test_service_repository.py::test_save_service_returns_a_soft_deleted_row
FAILED tests/test_service_repository.py::test_save_service_returns_the_row_with_its_images_loaded
ERROR tests/test_migration_party_size.py::test_rename_keeps_every_value_under_the_new_name
ERROR tests/test_migration_party_size.py::test_rename_keeps_each_image_on_its_package
ERROR tests/test_migration_party_size.py::test_downgrade_puts_the_old_name_back_with_the_same_values
7 failed, 860 passed, 29 warnings, 3 errors in 34.09s
```
Causas (sobre los tres archivos): 8 × `TypeError: 'party_size' is an invalid keyword argument for TouristService`,
1 × `AssertionError` del esquema congelado, 1 × `FileNotFoundError: … b19a1c0f3e21_tourist_services_party_size.py`.
Coincide con la tabla de mediciones del plan (`7 failed, 860 passed, 3 errors`).

## Archivos tocados (`git show --stat 2e9eb0f`)
```
 .../b19a1c0f3e21_tourist_services_party_size.py    |  34 ++++++
 app/models/service.py                              |   7 +-
 tests/test_migration_party_size.py                 | 134 +++++++++++++++++++++
 tests/test_models_schema.py                        |   2 +-
 tests/test_service_repository.py                   |   2 +-
 5 files changed, 175 insertions(+), 4 deletions(-)
```

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, completa) · exit 0
```
76 files already formatted
All checks passed!
Success: no issues found in 71 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1115     10    160      6  98.75%
Required test coverage of 92.0% reached. Total coverage: 98.75%
870 passed, 29 warnings in 34.55s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Ratchet: 866 → 870 passed, 0 failed; cobertura 98,74 % → 98,75 %; `4 kept` → `4 kept`; ruff 0 → 0 (75 → 76 archivos);
mypy 0 → 0 (70 → 71 archivos). E0 punto 4 no aplicó (import-linter evaluó contratos sin `--soft`).

Archivos tocados, uno a uno: `python -m mypy <los 5>` → `Success: no issues found in 5 source files`;
`python -m ruff check` y `ruff format --check` → limpios en los 4 de `app/` y `tests/` (ver residual 1 para la
migración).

## SQL de PostgreSQL fuera de línea (Git Bash, sin base)
`DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x ./venv/Scripts/python.exe -m alembic upgrade a64d0c2e7f15:b19a1c0f3e21 --sql` · exit 0
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Generating static SQL
INFO  [alembic.runtime.migration] Will assume transactional DDL.
BEGIN;

INFO  [alembic.runtime.migration] Running upgrade a64d0c2e7f15 -> b19a1c0f3e21, tourist_services: max_capacity renamed to party_size, every value kept (BE-19)
-- Running upgrade a64d0c2e7f15 -> b19a1c0f3e21

ALTER TABLE tourist_services RENAME max_capacity TO party_size;

UPDATE alembic_version SET version_num='b19a1c0f3e21' WHERE alembic_version.version_num = 'a64d0c2e7f15';

COMMIT;
```
Contiene `ALTER TABLE tourist_services RENAME max_capacity TO party_size;` y ningún `DROP COLUMN`.

## Mutantes (copias `git archive HEAD` + Anexo B con `git apply` en el scratchpad; el árbol de trabajo no se tocó)
Comprobado en cada copia: `import app; app.__file__` → `…\scratchpad\MB1\app\__init__.py` (y `MB2`). Suite completa
`pytest -q -p no:cacheprovider` con cwd = la copia.

| Mutante | Cambio | Resultado | Veredicto |
|---|---|---|---|
| MB1 | `upgrade()` hace `add_column('party_size', Integer, nullable=False)` + `drop_column('max_capacity')` (lo que propone autogenerate); `downgrade()` intacto | `4 failed, 866 passed`: `test_rename_keeps_every_value_under_the_new_name`, `test_rename_keeps_each_image_on_its_package`, `test_downgrade_puts_the_old_name_back_with_the_same_values` (los tres con `IntegrityError: NOT NULL constraint failed: _alembic_tmp_tourist_services.party_size`) y `test_postgresql_gets_a_rename_and_never_a_drop` | muerto (igual que el plan) |
| MB1 (variante) | drop + add también en `downgrade()` | `1 failed, 866 passed, 3 errors` (el fixture, que corre `downgrade`, falla con `NOT NULL constraint failed: _alembic_tmp_tourist_services.max_capacity`; falla el test del SQL) | muerto |
| MB2 | `downgrade()` vacío (`pass`) | `4 failed, 866 passed`: los tres de SQLite y `test_postgresql_gets_a_rename_and_never_a_drop` | muerto (igual que el plan) |

## test-sanitizer (solo checklist)
Sin mocks; los paquetes del test de migración se construyen con una fábrica local (P9 lo permite, como
`_persist_package`); aserciones sobre columnas, nulabilidad, valores y SQL, ninguna sobre texto humano en español (los
nombres de `STORED` son datos que se comparan consigo mismos). Camino feliz + borde (imagen, downgrade, SQL). No se
reescribió ninguna prueba.

## Residuales
1. `python -m ruff check alembic/versions/b19a1c0f3e21_tourist_services_party_size.py` con la ruta explícita da 5
   errores (UP035, I001, 3 × UP007) y `ruff format --check` la reformatearía (comillas simples, línea vacía). Es el
   texto literal del Anexo B, en el estilo de la plantilla de Alembic; `alembic/versions` está en `extend-exclude`
   (`pyproject.toml:61`) y la migración previa `a64d0c2e7f15` da los mismos 5 errores con ruta explícita. Con
   `--force-exclude`: `All checks passed!`. La compuerta no la mide. No se corrigió (el plan manda el texto byte a
   byte; `(backlog AF-18)`).
2. M1 de David (después de este commit, antes de la fase C) está pendiente: `alembic check` → `FAILED: Target database
   is not up to date.`, `upgrade head`, mismas 6 filas y valores que en M0 bajo `party_size`, solo `party_size` en
   `information_schema`, `alembic check` limpio, `alembic current` → `b19a1c0f3e21 (head)`.

## Dudas
Ninguna. Sin desviaciones respecto al plan.
