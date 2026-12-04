# Handoff BE-19 · Fase G

Commit: `4b6caba` `feat(reservations): add the reservations table, one live booking per date` (mensaje exacto del
bloque "Fase G" del plan: `sed -n '551,574p' plan.md | sed 's/^  //'` pasado a `git commit -F`; `git log -1
--format=%B 4b6caba | sed '$d' | diff - msgG.txt` → sin salida, exit 0).

Plan de registro: encabezado de `plan.md` ("aprobado por David el 1 dic 2026, 15:12, con E0 y E1") y "Enmiendas
aprobadas" (E0, E1). Ninguna de las dos cambia el Anexo G ni las cifras de G. E0 punto 4 (bloqueo de import-linter)
no aplicó, y tampoco la decisión de David del 3 dic sobre mypy `(backlog AF-17)`: ninguna de las cuatro corridas de la
compuerta sufrió un bloqueo de Application Control, y ninguna se corrió con `--soft`.

## Precondición: salida de M2 en la bitácora
`docs/bitacora/2026-12-03.md`, secciones "M2 de David…" (14:18) y "Las dos filas de más del paso 6 de M2, medidas…"
(14:20), commiteadas en `b0295c1`. Contrastadas con `plan.md:611-622`:
- Pasos 1, 2, 3, 4, 5, 7 y 8: coinciden (los dos en negrita, `always | 1 | 6` y `76 | date_ranges | 1`; el `ERROR`
  de la `CHECK` con su nombre; `DELETE 1`; `{always,date_ranges}`; `No new upgrade operations detected.`).
- Paso 6: cinco filas y no tres. Las tres restricciones del proyecto aparecen con su nombre y su condición
  (`ck_service_availability_windows_end_not_before_start | CHECK ((end_date >= start_date))`,
  `ck_tourist_services_min_lead_days_at_least_one | CHECK ((min_lead_days >= 1))`, `ck_users_email_lowercase | …`).
  Las dos de más (`cardinal_number_domain_check`, `yes_or_no_check`) se midieron a las 14:20 con `conrelid` vacío y
  `contypid` en `information_schema.cardinal_number` / `information_schema.yes_or_no`. Son dominios que trae
  PostgreSQL, no de ninguna tabla, y quedó anotado "Sin enmienda".
- Veredicto de esta sesión: **la precondición se cumple.** Lo que el plan esperaba de M2 está en la base; lo único
  distinto lo explica una consulta que no filtra por tabla, y está medido.

## Ritual de arranque
- `git status --short`: limpio. HEAD `b0295c1` en `item/be-19`. `current_target` = `Fase_G`.
- `git fetch origin`: correcto (exit 0). `Base develop` de `verificacion.md` = `aa60d86`; `git rev-parse --short
  origin/develop` = `aa60d86`; `git rev-parse --short $(git merge-base HEAD origin/develop)` = `aa60d86`. La línea
  base sigue vigente.
- Compuerta completa antes de tocar nada, **exit 0** a la primera: `77 files already formatted` · `All checks
  passed!` · `Success: no issues found in 72 source files` · `Analyzed 57 files, 152 dependencies.` · `Contracts: 4
  kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1127 10 160 6 98.76%` · `893 passed, 30 warnings in
  35.58s` · `Compuerta superada.` Es la misma salida de la fase F, y no es peor que la de la verificación (866
  passed, 98,74 %, 4 kept).

## Cómo se aplicó el Anexo G
- `plan.md:2083-2247` (diffs de la migración, `app/models/__init__.py` y `app/models/reservation.py`) y
  `plan.md:2248-2624` (diffs de `tests/test_models_schema.py` y `tests/test_reservations_schema.py`), que van dentro de
  la valla ```` ```diff ```` de las líneas 2082 y 2625, se copiaron a dos archivos del scratchpad. `git apply --check
  -v` de los dos: limpio. Nada se escribió con Edit/Write, así que el hook de formato no tocó la migración
  `(backlog AF-18)`.
- RED: `git apply -v` solo del diff de tests (`Applied patch ... cleanly.` ×2).
- GREEN: `git apply -v` del diff de código (`Applied patch ... cleanly.` ×3).
- Igualdad con el Anexo: `git apply -R --check` de los dos diffs sobre el árbol → exit 0 los dos.
- Finales de línea: `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los archivos nuevos y modificados.
  `git diff --check HEAD~1 HEAD`: sin salida, exit 0.

## Tests
RED (`./venv/Scripts/python.exe -m pytest -q --continue-on-collection-errors -p no:cacheprovider`, con solo el diff de
tests; exit 1):
```
E   ModuleNotFoundError: No module named 'app.models.reservation'
E       AssertionError: assert {'audit_logs'...ces', 'users'} == {'audit_logs'...ces', 'users'}
E         Extra items in the right set:
E         'reservations'
E       KeyError: 'reservations'
E       AssertionError: assert {'audit_actio...', 'tourist']} == {'audit_actio... 'otro'], ...}
E         Right contains 1 more item:
E         {'reservation_status': ['pending', 'confirmed', 'cancelled', 'expired']}
E       KeyError: 'reservations'
E       KeyError: 'reservations'
FAILED tests/test_models_schema.py::test_metadata_holds_exactly_the_frozen_tables
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[reservations]
FAILED tests/test_models_schema.py::test_enum_types_keep_their_postgres_names_and_labels
FAILED tests/test_models_schema.py::test_live_reservation_index_compiles_with_its_where[postgresql]
FAILED tests/test_models_schema.py::test_live_reservation_index_compiles_with_its_where[sqlite]
ERROR tests/test_reservations_schema.py
5 failed, 891 passed, 30 warnings, 1 error in 35.58s
```
Coincide con lo que espera el plan (`5 failed, 891 passed, 1 error`; `test_reservations_schema.py` no se recoge por
el `ModuleNotFoundError`).

GREEN, solo los archivos de la fase y el registro de modelos: `31 passed in 0.67s` (`tests/test_reservations_schema.py
tests/test_models_schema.py tests/test_models_registry.py`).

### Mutantes MG1–MG9, ME1G y MREG
Cada mutante corrió en su propia copia, fuera del árbol. `scratchpad/be19-G-base` = `git archive HEAD` (`b0295c1`)
más los cinco archivos de la fase copiados del árbol. `diff -rq --strip-trailing-cr` de `app`, `tests` y `alembic`
contra el árbol: sin diferencias. La base se copió a `scratchpad/be19-G-<mutante>` y se mutó con un reemplazo exacto:
cada ancla debía aparecer una vez (script `scratchpad/scriptsG/mutate_g.py`). En cada copia, `import app` →
`…\scratchpad\be19-G-<mutante>\app\__init__.py`, y `pytest -q` completo con cwd = la copia; MREG corre solo
`tests/test_models_registry.py`, como dice el plan.

| Mutante | Cambio | Resultado | Tests que fallan |
|---|---|---|---|
| ME1G | sin `cursor.execute("PRAGMA foreign_keys=ON")` en `tests/conftest.py` | `8 failed, 904 passed` | los 3 `test_be19_*` de `test_fixtures_contract.py`, `test_a_reservation_of_a_missing_service_or_user_is_refused`, `test_deleting_the_service_or_the_user_of_a_reservation_is_refused[TouristService]` y `[User]`, `test_a_window_of_a_missing_package_is_refused`, `test_deleting_a_package_row_deletes_its_windows` |
| MG1 | modelo sin `sqlite_where` | `3 failed, 909 passed` | `test_live_reservation_index_compiles_with_its_where[sqlite]`, `test_a_cancelled_or_expired_reservation_frees_its_date[cancelled]`, `[expired]` |
| MG2 | modelo sin `postgresql_where` | `1 failed, 911 passed` | `test_live_reservation_index_compiles_with_its_where[postgresql]` |
| MG3 | migración sin `postgresql_where` | `1 failed, 911 passed` | `test_postgresql_upgrade_creates_the_status_type_and_the_where_of_the_index` |
| MG4 | migración sin `sqlite_where` | `1 failed, 911 passed` | `test_migration_creates_the_table_with_its_partial_index` |
| MG5 | `reservations.service_id` con `CASCADE` (modelo) | `2 failed, 910 passed` | `test_table_columns_match_the_frozen_schema[reservations]`, `test_deleting_the_service_or_the_user_of_a_reservation_is_refused[TouristService]` |
| MG6 | `reservations.user_id` sin `ondelete` (modelo) | `1 failed, 911 passed` | `test_table_columns_match_the_frozen_schema[reservations]` |
| MG7 | índice solo sobre `service_id` (modelo) | `3 failed, 909 passed` | `test_live_reservation_index_compiles_with_its_where[postgresql]`, `[sqlite]`, `test_another_date_or_another_service_is_independent` |
| MG8 | el `downgrade` no borra `reservation_status` | `1 failed, 911 passed` | `test_postgresql_downgrade_drops_the_status_type` |
| MG9 | `user_id` con `CASCADE` en la migración | `1 failed, 911 passed` | `test_postgresql_upgrade_creates_the_status_type_and_the_where_of_the_index` |
| MREG | `"Reservation"` fuera de `__all__` | `2 failed in 0.21s` (solo ese archivo) | `test_models_package_exports_every_model_defined_in_its_modules`, `test_exported_models_cover_every_table_in_metadata` |

**Los once mueren**, con los mismos conteos y los mismos tests que da el plan (Análisis, punto 7).

`test-sanitizer`, aplicada solo como checklist: no hay mocks, porque no hay infraestructura externa. Los usuarios salen
de `persist_user`/`make_user` de `conftest.py`; `_package`, `_reservation`, `_stored_package`, `_count` y `_refused`
son locales del archivo nuevo, como aprueba P9. Nombres, docstrings y comentarios van en inglés. Las aserciones son
sobre el tipo de excepción (`IntegrityError`), conteos de filas, estado y DDL/SQL generado; ninguna mira texto en
español. No hay superficie ABAC. No hay nada que reescribir.

## SQL de PostgreSQL fuera de línea (Git Bash, sin base)
`DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x ./venv/Scripts/python.exe -m alembic upgrade a64d0c2e7f15:head
--sql` (exit 0). Tramo de G (el de B y F es idéntico al de sus handoffs):
```
-- Running upgrade b19b2d4e6a10 -> b19c3f5a7b32

CREATE TYPE reservation_status AS ENUM ('pending', 'confirmed', 'cancelled', 'expired');

CREATE TABLE reservations (
    id SERIAL NOT NULL, 
    service_id INTEGER NOT NULL, 
    user_id INTEGER NOT NULL, 
    reservation_date DATE NOT NULL, 
    status reservation_status NOT NULL, 
    total_amount NUMERIC(10, 2) NOT NULL, 
    party_size_snapshot INTEGER NOT NULL, 
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(service_id) REFERENCES tourist_services (id) ON DELETE RESTRICT, 
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE RESTRICT
);

CREATE INDEX ix_reservations_id ON reservations (id);

CREATE UNIQUE INDEX uq_reservation_active_service_date ON reservations (service_id, reservation_date) WHERE status IN ('pending', 'confirmed');

UPDATE alembic_version SET version_num='b19c3f5a7b32' WHERE alembic_version.version_num = 'b19b2d4e6a10';

COMMIT;
```
`… alembic downgrade head:a64d0c2e7f15 --sql` (exit 0), salida completa:
```
BEGIN;

-- Running downgrade b19c3f5a7b32 -> b19b2d4e6a10

DROP INDEX uq_reservation_active_service_date;

DROP INDEX ix_reservations_id;

DROP TABLE reservations;

DROP TYPE reservation_status;

UPDATE alembic_version SET version_num='b19b2d4e6a10' WHERE alembic_version.version_num = 'b19c3f5a7b32';

-- Running downgrade b19b2d4e6a10 -> b19a1c0f3e21

DROP INDEX ix_service_availability_windows_id;

DROP TABLE service_availability_windows;

ALTER TABLE tourist_services DROP CONSTRAINT ck_tourist_services_min_lead_days_at_least_one;

ALTER TABLE tourist_services DROP COLUMN min_lead_days;

ALTER TABLE tourist_services DROP COLUMN availability_mode;

DROP TYPE availability_mode;

UPDATE alembic_version SET version_num='b19a1c0f3e21' WHERE alembic_version.version_num = 'b19b2d4e6a10';

-- Running downgrade b19a1c0f3e21 -> a64d0c2e7f15

ALTER TABLE tourist_services RENAME party_size TO max_capacity;

UPDATE alembic_version SET version_num='a64d0c2e7f15' WHERE alembic_version.version_num = 'b19a1c0f3e21';

COMMIT;
```
En el `upgrade` completo, el `RENAME` de B y las líneas de F aparecen como en el Análisis, punto 4. Hay un solo `DROP
TYPE reservation_status` (el explícito, MG8). `alembic heads` → `b19c3f5a7b32 (head)`.

## Diff del commit (`git show --stat 4b6caba`)
```
 alembic/versions/b19c3f5a7b32_reservations.py |  70 ++++++
 app/models/__init__.py                        |   2 +
 app/models/reservation.py                     |  70 ++++++
 tests/test_models_schema.py                   |  35 ++-
 tests/test_reservations_schema.py             | 294 ++++++++++++++++++++++++++
 5 files changed, 470 insertions(+), 1 deletion(-)
```

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, exit 0, antes del commit)
```
79 files already formatted
All checks passed!
Success: no issues found in 74 source files
Analyzed 58 files, 158 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1154     10    160      6  98.78%
912 passed, 30 warnings in 38.84s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Archivos tocados, uno por uno: `python -m mypy` de los cinco → `Success: no issues found in 5 source files`.
`python -m ruff check` y `ruff format --check` de los cuatro de `app/` y `tests/` → `All checks passed!` y `4 files
already formatted`. La migración, ver residual 1.

Criterio de aceptación del plan: compuerta completa en 0 con `912 passed`, ≥ 98,74 % (medido 98,78 %), mypy 74, `79
files`, `4 kept`; SQL fuera de línea `a64d0c2e7f15:head` y `head:a64d0c2e7f15` con los fragmentos del Análisis;
MG1–MG9, ME1G y MREG muertos. **Se cumple, cifra por cifra.** Ratchet: 893 → 912 passed, 0 failed; cobertura 98,76 %
→ 98,78 %; `4 kept` → `4 kept`; ruff 0 → 0 (77 → 79 archivos); mypy 0 errores (72 → 74 archivos).

## Verificación final (después del commit, Git Bash, desde la raíz)
| # | Esperado por el plan | Medido |
|---|---|---|
| 1 | 22 · 0 · 0 | `22` · `0` · `0` |
| 2 | 4 | `4` |
| 3 | 6 | `6` |
| 4 | 3 líneas (107, 121, 153) y 11 clases | `3` (`107:`, `121:`, `153:`) · `11` |
| 5 | 3 | `3` |
| 6 | 0 | `0` |
| 7 | 7 | `7` |
| 8 | los seis nombres | `['AuditLog', 'Reservation', 'ServiceAvailabilityWindow', 'ServiceImage', 'TouristService', 'User']` |
| 9 | `b19c3f5a7b32 (head)`; 1 | `b19c3f5a7b32 (head)`; `1` |
| 10 | sin salida | sin salida (exit 0) |
| 11 | 1 | `1` |
| 12 | 6 | `6` |
| 13 | **23** | **`22`** (ver "Desviación") |
| 14 | exit 0; 912 passed; ≥ 98,74 %; ruff 0 en 79; mypy 0 en 74; 4 kept | ver abajo |

Comando 14 (`./venv/Scripts/python.exe scripts/check.py` sobre `4b6caba`, exit 0):
```
79 files already formatted
All checks passed!
Success: no issues found in 74 source files
Analyzed 58 files, 158 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1154     10    160      6  98.78%
Required test coverage of 92.0% reached. Total coverage: 98.78%
912 passed, 30 warnings in 37.51s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Los pasos M0–M2 de David están en la bitácora. M3 y M4 son de David y van después de este commit, antes del PR.

### Desviación: comando 13 da 22, no 23
`git diff --name-status 01f8ca6 HEAD -- app alembic tests README.md README.es.md docs/adr` lista 22 archivos: 19 de
código (`README.md`, `README.es.md`, las tres migraciones `b19*`, `app/main.py`, `app/models/__init__.py`,
`app/models/reservation.py`, `app/models/service.py`, `app/schemas/service.py`, `tests/conftest.py`,
`tests/test_audit.py`, `tests/test_fixtures_contract.py`, `tests/test_migration_party_size.py`,
`tests/test_models_schema.py`, `tests/test_reservations_schema.py`, `tests/test_service_availability_schema.py`,
`tests/test_service_repository.py`, `tests/test_services.py`) y 3 de `docs/adr` (0002, 0009, 0026). El plan suponía
20 de código ("los 20 del diff entre copias") más esos 3.

Medido: (a) la unión de las listas "Archivos" de las fases B–G del propio plan da 19 distintos (5 + 4 nuevos de C +
2 + 2 + 3 nuevos de F + 3 nuevos de G). (b) `git show --name-only` de los seis commits de fase (`2e9eb0f`,
`f0eeb44`, `2ce1e2b`, `7af048a`, `63badab`, `4b6caba`) da exactamente esas listas. (c) `diff -rq -x docs` entre
`git archive 01f8ca6` y `git archive 4b6caba` en el scratchpad da 19 líneas. **No falta ni sobra ningún archivo de
código:** el 20 del plan es un error de conteo del redactor (no sé qué entrada de más contó su `diff -rq`; las copias
de entonces no existen). El alcance coincide con el plan; la cifra esperada, no. No se tocó nada por esto. Lo decide
la auditoría o David.

## Residuales y dudas
1. `python -m ruff check alembic/versions/b19c3f5a7b32_reservations.py`, con la ruta explícita, da 5 errores (UP035,
   I001, 3 × UP007), y `ruff format --check` la reformatearía. Es el texto literal del Anexo G, en el estilo de la
   plantilla de Alembic. `alembic/versions` está en `extend-exclude`, y con `--force-exclude` → `All checks passed!`.
   La compuerta no la mide. No se corrigió: el plan manda el texto byte a byte `(backlog AF-18)`. Es el mismo caso que
   el residual 1 de las fases B y F.
2. Pendientes de David antes del PR: **M3** y **M4** ("Pasos de David"; M3 con el `DELETE` entre `BEGIN` y
   `ROLLBACK`, E0 punto 5), con la salida en la bitácora. R6 (`alembic check` con el `WHERE` contra PostgreSQL) lo
   cubre M3.
3. Residuales del plan para el cierre (no son de esta fase): R1 (fila BE-70), R2 (fila BE-73), R3 (D2 pasa a 6
   `noqa`, medido en el comando 12), R4, R5 (viñeta de AGENTS §3, la commitea David).
4. Las copias `scratchpad/be19-G-base`, `be19-G-ME1G`, `be19-G-MG1` … `be19-G-MG9`, `be19-G-MREG`,
   `be19-01f8ca6` y `be19-G-final` quedan en el scratchpad de la sesión (`rm -rf` denegado); no están en el árbol.
5. Desviación respecto al plan: solo el conteo esperado del comando 13 (sección anterior). El código, los tests y el
   mensaje de commit son los del Anexo G y del bloque "Fase G", sin cambios.
