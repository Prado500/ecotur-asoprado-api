# Handoff BE-19 · Fase F

Commit: `63badab` `feat(services): add availability mode, lead time and availability windows` (mensaje exacto del
bloque "Fase F" del plan: `sed -n '507,530p' plan.md | sed 's/^  //'` pasado a `git commit -F`; `git log -1
--format=%B 63badab | sed '$d' | diff - msgF.txt` → sin salida, exit 0).

Plan de registro: encabezado de `plan.md` ("aprobado por David el 1 dic 2026, 15:12, con E0 y E1") y "Enmiendas
aprobadas" (E0, E1). E0 punto 2 cambia en el Anexo F solo el docstring de `upgrade()` ("(ADR-0026)"), ya escrito en
el propio Anexo; E0 punto 4 (bloqueo de import-linter) no aplicó: no hubo bloqueo. La fase F no tiene paso previo de
David; M2 va después de este commit.

## Ritual de arranque
- `git status --short`: limpio. HEAD `191014d` en `item/be-19`. `current_target` = `Fase_F`. `gaps.md`: fase E en
  PASS, 0 bloqueantes.
- `git fetch origin`: correcto (exit 0). `Base develop` de `verificacion.md` = `aa60d86`; `git rev-parse --short
  origin/develop` = `aa60d86`; `git rev-parse --short $(git merge-base HEAD origin/develop)` = `aa60d86`. Línea base
  vigente.
- Compuerta completa antes de tocar nada, **exit 0** a la primera (sin bloqueo de Application Control en mypy ni en
  import-linter): `76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` ·
  `Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` ·
  `TOTAL 1114 10 160 6 98.74%` · `877 passed, 30 warnings in 34.89s` · `Compuerta superada.` Igual que la salida de
  la fase E; no peor que la verificación (866 passed, 98,74 %, 4 kept).

## Cómo se aplicó el Anexo F
- Las líneas 1536–1718 de `plan.md` (diffs de la migración, `app/models/__init__.py` y `app/models/service.py`) y
  1719–2077 (diffs de `tests/test_models_schema.py` y `tests/test_service_availability_schema.py`), dentro de la valla
  ```` ```diff ```` de las líneas 1535 y 2078, a dos archivos del scratchpad. `git apply --check -v` de los dos:
  limpio. Nada se escribió con Edit/Write (el hook de formato no tocó la migración, `(backlog AF-18)`).
- RED: `git apply -v` solo del diff de tests (`Applied patch ... cleanly.` ×2).
- GREEN: `git apply -v` del diff de código (`Applied patch ... cleanly.` ×3).
- Igualdad con el Anexo: `git apply -R --check` de los dos diffs sobre el árbol commiteado → exit 0 los dos.
- Finales de línea: `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los cinco archivos.
  `git diff --check HEAD~1 HEAD`: sin salida, exit 0.

## Tests
RED (`./venv/Scripts/python.exe -m pytest -q --continue-on-collection-errors -p no:cacheprovider`, con solo el diff de
tests; exit 1):
```
E   ImportError: cannot import name 'AvailabilityMode' from 'app.models.service' (C:\projects\ecotur-asoprado\app\models\service.py)
E       AssertionError: assert {'audit_logs'...ces', 'users'} == {'audit_logs'...ces', 'users'}
E       AssertionError: assert {'base_price'...ey=None), ...} == {'availabilit...ey=None), ...}
E       AssertionError: assert {'audit_actio...', 'tourist']} == {'audit_actio...', 'tourist']}
E       AssertionError: assert {'users': {'c...ower(email)'}} == {'service_ava...ower(email)'}}
FAILED tests/test_models_schema.py::test_metadata_holds_exactly_the_frozen_tables
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[service_availability_windows]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]
FAILED tests/test_models_schema.py::test_enum_types_keep_their_postgres_names_and_labels
FAILED tests/test_models_schema.py::test_check_constraints_keep_their_names_and_conditions
ERROR tests/test_service_availability_schema.py
5 failed, 874 passed, 30 warnings, 1 error in 33.66s
```
Coincide con lo esperado por el plan (`5 failed, 874 passed, 1 error`; `test_service_availability_schema.py` sin
recoger por el `ImportError`).

GREEN, solo los archivos de la fase y el registro de modelos: `26 passed in 0.71s` (`tests/test_service_availability_schema.py
tests/test_models_schema.py tests/test_models_registry.py`).

### Mutantes MF1–MF9
Una copia por mutante, fuera del árbol: `scratchpad/be19-F-base` = `git archive HEAD` (`191014d`) + los dos diffs del
Anexo con `git apply` (igual a los cinco archivos del árbol salvo CRLF de `git archive` con `core.autocrlf=true`:
`diff -q --strip-trailing-cr` sin diferencias), copiada a `scratchpad/be19-F-MFn` y mutada con un reemplazo exacto
(cada ancla debía aparecer una vez; script `scratchpad/scriptsF/mutate_f.py`). En cada copia, `import app` →
`…\scratchpad\be19-F-MFn\app\__init__.py`; `pytest -q` completo con cwd = la copia.

| Mutante | Cambio | Resultado | Tests que fallan |
|---|---|---|---|
| MF1 | sin el `UPDATE` a `always` | `3 failed, 890 passed` | `test_migration_leaves_the_packages_it_finds_in_always`, `test_migration_gives_a_package_inserted_later_date_ranges`, `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` |
| MF2 | `server_default='always'` y `batch_op.alter_column('availability_mode', server_default='date_ranges')` en el mismo `batch_alter_table`, sin `UPDATE` | `3 failed, 890 passed` | los mismos tres que MF1 |
| MF3 | el modelo nace en `always` | `2 failed, 891 passed` | `test_table_columns_match_the_frozen_schema[tourist_services]`, `test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead` |
| MF4 | sin la `CHECK` de `min_lead_days` en el modelo | `3 failed, 885 passed, 5 errors` | `test_check_constraints_keep_their_names_and_conditions`, `test_a_lead_time_below_one_day_is_refused[0]`, `[-1]`; 5 errores de preparación en los tests de migración (el `downgrade` no encuentra la `CHECK`) |
| MF5 | sin la `CHECK` en la migración | `3 failed, 890 passed` | `test_migration_refuses_a_lead_time_below_one_day`, `test_migration_downgrade_drops_what_it_added_and_keeps_the_packages`, `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` |
| MF6 | `end_date > start_date` (estricto) en el modelo | `2 failed, 891 passed` | `test_check_constraints_keep_their_names_and_conditions`, `test_single_dates_and_overlapping_windows_are_stored` |
| MF7 | franjas sin `ondelete="CASCADE"` en el modelo | `2 failed, 891 passed` | `test_table_columns_match_the_frozen_schema[service_availability_windows]`, `test_deleting_a_package_row_deletes_its_windows` |
| MF8 | el `downgrade` no borra el tipo | `1 failed, 892 passed` | `test_postgresql_downgrade_drops_the_availability_mode_type` |
| MF9 | la migración no crea el tipo | `1 failed, 892 passed` | `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` |

**Los nueve muertos**, con los mismos conteos y los mismos tests que el plan (Análisis, punto 7).

`test-sanitizer` como checklist: sin mocks (no hay infraestructura externa); no se construyen usuarios ni tokens; los
helpers `_package`, `_stored_package` y `_count` son locales del archivo nuevo, como aprueba P9; nombres, docstrings y
comentarios en inglés; aserciones sobre tipo de excepción (`IntegrityError`), valores y conteos en la base y líneas del
SQL generado; ninguna sobre texto en español (los nombres de paquete son datos de entrada). Sin superficie ABAC. Nada
que reescribir.

## SQL de PostgreSQL fuera de línea (Git Bash, sin base)
`DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x ./venv/Scripts/python.exe -m alembic upgrade
b19a1c0f3e21:b19b2d4e6a10 --sql` (exit 0):
```
BEGIN;

-- Running upgrade b19a1c0f3e21 -> b19b2d4e6a10

CREATE TYPE availability_mode AS ENUM ('always', 'date_ranges');

ALTER TABLE tourist_services ADD COLUMN availability_mode availability_mode DEFAULT 'date_ranges' NOT NULL;

ALTER TABLE tourist_services ADD COLUMN min_lead_days INTEGER DEFAULT '1' NOT NULL;

ALTER TABLE tourist_services ADD CONSTRAINT ck_tourist_services_min_lead_days_at_least_one CHECK (min_lead_days >= 1);

UPDATE tourist_services SET availability_mode = 'always';

CREATE TABLE service_availability_windows (
    id SERIAL NOT NULL, 
    service_id INTEGER NOT NULL, 
    start_date DATE NOT NULL, 
    end_date DATE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_service_availability_windows_end_not_before_start CHECK (end_date >= start_date), 
    FOREIGN KEY(service_id) REFERENCES tourist_services (id) ON DELETE CASCADE
);

CREATE INDEX ix_service_availability_windows_id ON service_availability_windows (id);

UPDATE alembic_version SET version_num='b19b2d4e6a10' WHERE alembic_version.version_num = 'b19a1c0f3e21';

COMMIT;
```
`… alembic downgrade b19b2d4e6a10:b19a1c0f3e21 --sql` (exit 0):
```
BEGIN;

-- Running downgrade b19b2d4e6a10 -> b19a1c0f3e21

DROP INDEX ix_service_availability_windows_id;

DROP TABLE service_availability_windows;

ALTER TABLE tourist_services DROP CONSTRAINT ck_tourist_services_min_lead_days_at_least_one;

ALTER TABLE tourist_services DROP COLUMN min_lead_days;

ALTER TABLE tourist_services DROP COLUMN availability_mode;

DROP TYPE availability_mode;

UPDATE alembic_version SET version_num='b19a1c0f3e21' WHERE alembic_version.version_num = 'b19b2d4e6a10';

COMMIT;
```
Las líneas de F del Análisis, punto 4, aparecen todas y en ese orden (el `UPDATE` después del `ADD COLUMN`).
`alembic heads` → `b19b2d4e6a10 (head)`.

## Diff del commit (`git show --stat 63badab`)
```
 .../b19b2d4e6a10_tourist_services_availability.py  |  76 ++++++
 app/models/__init__.py                             |  10 +-
 app/models/service.py                              |  54 +++-
 tests/test_models_schema.py                        |  33 ++-
 tests/test_service_availability_schema.py          | 290 +++++++++++++++++++++
 5 files changed, 457 insertions(+), 6 deletions(-)
```

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, exit 0)
```
77 files already formatted
All checks passed!
Success: no issues found in 72 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1127     10    160      6  98.76%
893 passed, 30 warnings in 36.12s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Archivos tocados, por separado: `python -m mypy` de los cinco → `Success: no issues found in 5 source files`;
`python -m ruff check` y `ruff format --check` → limpios en los 4 de `app/` y `tests/` (ver residual 1 para la
migración).

Criterio de aceptación del plan (compuerta en 0 con `893 passed`, ≥ 98,74 % (medido 98,76 %), mypy 72, `77 files`;
SQL fuera de línea con las líneas del Análisis, punto 4; MF1–MF9 muertos): **cumplido**, cifra por cifra. Ratchet:
877 → 893 passed, 0 failed; cobertura 98,74 % → 98,76 %; `4 kept` → `4 kept`; ruff 0 → 0 (76 → 77 archivos); mypy 0
errores (71 → 72 archivos).

## Residuales y dudas
1. `python -m ruff check alembic/versions/b19b2d4e6a10_tourist_services_availability.py` con la ruta explícita da 5
   errores (UP035, I001, 3 × UP007) y `ruff format --check` la reformatearía (comillas simples). Es el texto literal
   del Anexo F, en el estilo de la plantilla de Alembic; `alembic/versions` está en `extend-exclude`
   (`pyproject.toml:61`) y con `--force-exclude` → `All checks passed!`. La compuerta no la mide. No se corrigió (el
   plan manda el texto byte a byte; `(backlog AF-18)`). Mismo caso que el residual 1 de la fase B.
2. Pendiente de David antes de la fase G: **M2** ("Pasos de David", después de F) contra su PostgreSQL local, con la
   salida en la bitácora.
3. Las copias `scratchpad/be19-F-base` y `be19-F-MF1` … `be19-F-MF9` quedan en el scratchpad de la sesión (`rm -rf`
   denegado); no están en el árbol.
4. Sin desviaciones respecto al plan.
