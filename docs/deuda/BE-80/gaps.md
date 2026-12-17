# Gaps — BE-80

## Auditoría Fase A — 2026-12-17
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo A sin cambios, y la compuerta y el RED dan lo que el plan dice.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `adcc224`):

- Árbol: `git status --short` vacío al empezar y después de la compuerta. Las copias de esta auditoría están fuera del
  repositorio, en `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80A`, sin `.env`.
- Commit de la fase: `git show --stat 0cc6e71` → `app/models/audit.py | 2 +-`, `app/models/user.py | 2 +-`,
  `tests/test_models_schema.py | 4 ++--`, `3 files changed, 4 insertions(+), 4 deletions(-)`. Son los tres de
  "Archivos (3)". Padre `9ef1cc3` (`git cat-file -p 0cc6e71`), el commit del plan aprobado con E1. `0cc6e71` es
  ancestro de HEAD. `git diff --name-only 9ef1cc3 0cc6e71 -- docs AGENTS.md CLAUDE.md` → `0`. `git diff --name-status
  0cc6e71 adcc224` → solo `handoff-Fase_A.md` (A) y `progress.json` (M).
- Contenido: el bloque del Anexo A (`plan.md:741-788`, 48 líneas) frente a `git show 0cc6e71 --format=` con `diff` →
  idéntico, líneas `index` incluidas (`c3ac6e3..2ec9f5c`, `48cd9d8..cc49d23`, `c153c08..df41a86`). Están todos los
  "Cambios exactos": `id` sin `index=True` en `User` y `AuditLog`, y sin `indexed=True` en `users` y `audit_logs` del
  esquema congelado. Los otros `index=True` de los dos modelos (A2) no cambian: `app/models/user.py:41-42` y
  `app/models/audit.py:36`, `:39`, `:49` y `:52`.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p 0cc6e71`, tras la cabecera) comparado con `diff` contra
  `plan.md:303-318` sin la sangría de dos espacios → idéntico, con el trailer. Sin `!` (B7).
- `progress.json` (`adcc224`): JSON válido (`json.load`); `Fase_A` `completed` con commit `0cc6e71`, que es real;
  `current_target` `Fase_B`; `last_handoff` presente y remite a `handoff-Fase_A.md`; `edit_rules` y `allowed_statuses`
  iguales; las fases B a G siguen `pending` con `commit: null`. El diff de `adcc224` solo toca esas tres claves.
- Compuerta, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3) → exit 0:
  `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1247 passed, 60 warnings in 51.68s` · `TOTAL 1626 10 250 6 99.15%`. Las diez líneas
  sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88, `user_repository.py` 95, `schemas/user.py`
  112 y 126, `tourist_services_service.py` 76 y 352. La línea base (`verificacion.md:320-346`) da las mismas cifras y lo
  mismo dice el handoff. Ninguna baja.
- Archivos tocados: `ruff check` → `All checks passed!`; `ruff format --check` → `3 files already formatted`; `mypy` →
  `Success: no issues found in 3 source files`.
- RED, repetido: copia `git archive 9ef1cc3` con solo `--include="tests/*"` del diff de la fase, y la suite completa →
  `FAILED …test_table_columns_match_the_frozen_schema[audit_logs]`, `FAILED …[users]`,
  `2 failed, 1245 passed, 60 warnings`. Es el esperado del plan.
- Mutantes del criterio, repetidos sobre copias de `0cc6e71` con `tests/test_models_schema.py`: MA1 (`index=True`
  vuelve a `users.id`) → `FAILED …[users]`, `1 failed, 16 passed`, muerto; MA2 (`audit_logs.id`) →
  `FAILED …[audit_logs]`, `1 failed, 16 passed`, muerto.
- Verificación final, lo que mueve A (sobre HEAD): 1 → `4` (eran 6); 2 → `4` (eran 6); 3 → `15` (sin cambios hasta C);
  5 → `10` (eran 12); 8 → `0`; 9 → `0` (`alembic/env.py`); 15 → `0`; 16 → `app/models/audit.py`, `app/models/user.py`,
  `tests/test_models_schema.py`. No es la última fase: la Verificación final completa queda para G.
- AGENTS: la fase solo quita argumentos. No trae código nuevo, excepciones, rutas, mocks ni aserciones sobre texto.
  Entre A y C el modelo ya no declara `ix_users_id` ni `ix_audit_logs_id` y las bases migradas siguen teniéndolos. Es
  lo previsto (plan, Análisis 1), y lo cierra la migración de C.

## Auditoría Fase B — 2026-12-17
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo B sin cambios, y la compuerta, el RED y los cinco mutantes dan lo que el plan dice.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `154c12b`):

- Árbol: `git status --short` vacío al empezar, después de la compuerta y después de los tests sueltos. Las copias de
  esta auditoría están fuera del repositorio, en
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80B`, sin `.env` (`ls -a | grep -c
  '^\.env$'` → `0` en las dos copias base); en la copia RED, `import app` imprime `…\audit_be80B\red1\app\__init__.py`.
- Commit de la fase: `git show --stat 5747658` → `app/models/reservation.py | 2 +-`, `app/models/service.py | 6 +++---`,
  `tests/test_models_schema.py | 25 +++++++++++++++++++------`, `tests/test_reservations_schema.py | 11 +++++++++++`,
  `tests/test_service_availability_schema.py | 12 ++++++++++++`, `5 files changed, 46 insertions(+), 10 deletions(-)`.
  Son los cinco de "Archivos (5)". Padre `7dfd194` (`git cat-file -p 5747658`), la auditoría de A. `5747658` es
  ancestro de HEAD. `git diff --name-only 7dfd194 5747658 -- docs AGENTS.md CLAUDE.md` → `0`. `git diff --name-status
  5747658 154c12b` → solo `handoff-Fase_B.md` (A) y `progress.json` (M).
- Contenido: el bloque del Anexo B (`plan.md:794-970`, 177 líneas) frente a `git show 5747658 --format=` (177 líneas)
  con `diff` → idéntico, líneas `index` incluidas. Están todos los "Cambios exactos": las cuatro `id` sin `index=True`
  (`TouristService`, `ServiceImage`, `ServiceAvailabilityWindow`, `Reservation`); sus cuatro líneas del esquema
  congelado; `test_reservations_have_exactly_their_two_indexes` sin `"ix_reservations_id",`; la guarda
  `test_no_index_repeats_a_primary_key`; `_add_the_index_on_id` en los dos archivos, llamada tras `create_all` en los
  dos `pre_migration_db` y en `before_one_pending_db`. Las aserciones que el criterio pide intactas
  (`tests/test_reservations_schema.py:336` y `:346` en `7dfd194`) son ahora `:347` y `:357`, con el mismo contenido
  (`"ix_reservations_id",`) y fuera del diff.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p 5747658`, tras la cabecera) comparado con `diff` contra
  `plan.md:336-354` sin la sangría de dos espacios → idéntico, con el trailer. Sin `!` (B7).
- `progress.json` (`154c12b`): JSON válido (`json.load`); `Fase_B` `completed` con commit `5747658`, que es real;
  `current_target` `Fase_C`; `last_handoff` presente y remite a `handoff-Fase_B.md`; `edit_rules`, `allowed_statuses`
  y la descripción de `Fase_B` iguales; `Fase_A` sigue con `0cc6e71`; C a G siguen `pending` con `commit: null`. El
  diff `7dfd194..154c12b` del archivo solo toca `current_target`, `status` y `commit` de `Fase_B`, y `last_handoff`.
- Compuerta, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`) → exit 0:
  `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1248 passed, 60 warnings in 50.14s` · `TOTAL 1626 10 250 6 99.15%` ·
  `Compuerta superada.` Las diez líneas sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88,
  `user_repository.py` 95, `schemas/user.py` 112 y 126, `tourist_services_service.py` 76 y 352. Contra la línea base
  (`verificacion.md:320-346`): tests 1247 → 1248 (+1, la guarda), cobertura, formato, mypy y contratos iguales. Es el
  criterio de aceptación y lo mismo que dice el handoff. Ninguna cifra baja.
- Archivos tocados (los cinco): `ruff check` → `All checks passed!`; `ruff format --check` → `5 files already
  formatted`; `mypy` → `Success: no issues found in 5 source files`.
- RED, repetido: copia `git archive 7dfd194` con solo `--include="tests/*"` del diff de la fase y la suite completa →
  los cuatro `FAILED …test_table_columns_match_the_frozen_schema[…]` (`reservations`,
  `service_availability_windows`, `service_images`, `tourist_services`), `FAILED …_two_indexes`,
  `FAILED …test_no_index_repeats_a_primary_key`, cinco `ERROR` en `tests/test_reservations_schema.py` y cinco en
  `tests/test_service_availability_schema.py` (`index ix_reservations_id already exists` e
  `index ix_service_availability_windows_id already exists`), `6 failed, 1232 passed, 60 warnings, 10 errors`. Es el
  esperado del plan.
- Mutantes del criterio, repetidos sobre copias de `5747658` (script
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80B_mutate.py`; cada mutación confirmada
  con `diff --strip-trailing-cr` contra la copia sin mutar), con los tres archivos de tests de la fase:
  MB1 (`Index("ix_users_id", "id")` en `User`) → `FAILED …test_no_index_repeats_a_primary_key`, `1 failed, 52 passed`;
  MB2 (`reservations.id`) → `[reservations]`, `…_two_indexes`, la guarda y 5 `ERROR`, `3 failed, 45 passed, 5 errors`;
  MB3 (`service_availability_windows.id`) → `[service_availability_windows]`, la guarda y 5 `ERROR`,
  `2 failed, 46 passed, 5 errors`; MB4 (`tourist_services.id`) → `[tourist_services]` y la guarda, `2 failed, 51
  passed`; MB5 (`service_images.id`) → `[service_images]` y la guarda, `2 failed, 51 passed`. Los cinco, muertos, con
  los mismos tests que la tabla de mutantes del plan.
- Verificación final, lo que mueve B (sobre HEAD): 1 → `0` (eran 6); 2 → `0` (eran 6); 3 → `18` (app 0, tests 6,
  alembic 12; C suma los 12 de `b80a1d4c7e29`); 4 → `5` y `3` (los del plan); 5 → `6`, los de A2
  (`app/models/audit.py:36`, `:39`, `:49`, `:52`; `app/models/user.py:41`, `:42`); 6 → `1`; 7 → `13` (sin cambios
  hasta C); 8 → `0`; 9 → `0` y `0`; 15 → `0`; 16 → 7 archivos (`app/models/` 4, `tests/` 3). No es la última fase: la
  Verificación final completa queda para G.
- AGENTS: la fase solo quita argumentos de modelo y añade tests. Las dos funciones nuevas llevan anotaciones y
  docstring en inglés; sin mocks, rutas, excepciones de dominio ni aserciones sobre texto; las fixtures siguen con
  `make_user`. Entre B y C el modelo ya no declara ningún `ix_<tabla>_id` y las bases migradas siguen teniendo los
  seis. Es lo previsto (plan, Análisis 1), y lo cierra la migración de C.
