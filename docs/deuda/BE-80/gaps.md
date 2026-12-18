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

## Auditoría Fase C — 2026-12-17
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo C sin cambios. La compuerta, el RED, los siete mutantes del criterio y la
Verificación final en el corte dan lo que el plan dice. C es el punto de corte (B2).

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `1375423`):

- Árbol: `git status --short` vacío al empezar, después de la compuerta y al terminar. Las copias de esta auditoría
  están fuera del repositorio, en
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80C`, sin `.env`
  (`ls -a | grep -c '^\.env$'` → `0` en la copia base y en la RED); en la copia RED, `import app` imprime
  `…\audit_be80C\red\app\__init__.py`.
- Commit de la fase: `git show --stat c3489c1` → `…rop_the_indexes_that_repeat_the_primary_keys.py | 44 +++++++`,
  `tests/test_migration_primary_key_indexes.py | 127 +++…`, `2 files changed, 171 insertions(+)`. Son los dos de
  "Archivos (2)", los dos nuevos (`git diff --name-status e8dfc8a c3489c1` → dos `A`). Padre `e8dfc8a`
  (`git cat-file -p c3489c1`), la auditoría de B; `c3489c1` es ancestro de HEAD. `git diff --name-status c3489c1
  1375423` → solo `handoff-Fase_C.md` (A) y `progress.json` (M).
- Contenido: el bloque del Anexo C (`plan.md:976-1158`, 183 líneas) frente a `git show c3489c1 --format=` (183 líneas)
  con `diff` → idéntico, líneas `index` incluidas (blobs `57dfd44` y `8c3ab63`). Están los "Cambios exactos":
  `upgrade()` con seis `op.drop_index`, `downgrade()` con seis `op.create_index(…, ['id'], unique=False)`,
  `down_revision` `b70a4c1e2d93`, y nada más. El orden es el de las migraciones de origen (`a0f621304d75`, `users` y
  `tourist_services`; `c48e057bd4cd`; `2cc4b57c136c`; `b19b2d4e6a10`; `b19c3f5a7b32`), y las cinco crearon cada índice
  sobre `id` y no único (`grep create_index` en `alembic/versions`): el `downgrade()` los devuelve como eran.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p c3489c1`, tras la cabecera) comparado con `diff` contra
  `plan.md:372-388` sin la sangría de dos espacios → idéntico, con el trailer. Sin `!` (B7).
- `progress.json` (`1375423`): JSON válido (`json.load`); `Fase_C` `completed` con commit `c3489c1`, que es real;
  `current_target` `Fase_D`, el orden del plan si BE-81 sigue (si David corta aquí, E1 nota 3 pone G después de C);
  `last_handoff` presente y remite a `handoff-Fase_C.md`; `edit_rules`, `allowed_statuses` y la descripción de `Fase_C`
  iguales; A y B siguen con `0cc6e71` y `5747658`; D a G, `pending` con `commit: null`. El diff `e8dfc8a..1375423` del
  archivo solo toca `current_target`, `status` y `commit` de `Fase_C`, y `last_handoff`.
- Compuerta, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`) → exit 0:
  `100 files already formatted` · `All checks passed!` · `Success: no issues found in 95 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1254 passed, 60 warnings in 50.55s` · `TOTAL 1626 10 250 6 99.15%` ·
  `Compuerta superada.` Las diez líneas sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88,
  `user_repository.py` 95, `schemas/user.py` 112 y 126, `tourist_services_service.py` 76 y 352. Contra la línea base
  (`verificacion.md:320-346`): tests 1247 → 1254 (+1 de B, +6 de C); cobertura 99,15 %, igual; formato 99 → 100 y mypy
  94 → 95 archivos (el test nuevo), los dos sin errores; contratos iguales. Es el criterio de aceptación y lo que dice
  el handoff. Ninguna cifra baja.
- Archivos tocados (los dos): `mypy` → `Success: no issues found in 2 source files`; `ruff check --force-exclude` →
  `All checks passed!`; `ruff format --check --force-exclude` → `1 file already formatted` (la migración queda fuera por
  `extend-exclude`, `pyproject.toml:66`). Con la ruta explícita y sin `--force-exclude`, la migración da 5 hallazgos
  (UP035, I001, UP007 ×3), los mismos 5 que `b70a4c1e2d93` (medido): el estilo de la plantilla de Alembic, que el plan
  deja fuera de alcance y que ya es `(backlog BE-84)`, cuya fila pide no repetirlo como opcional. No es hallazgo.
- RED, repetido: copia `git archive e8dfc8a` con solo `--include="tests/*"` del Anexo C y la suite completa →
  `FAILED …test_postgresql_upgrade_drops_the_six_by_name_and_nothing_else`,
  `FAILED …test_postgresql_downgrade_creates_them_on_id` y cuatro `ERROR` (los otros cuatro tests, en la fixture), los
  seis por `FileNotFoundError` de la migración; `2 failed, 1248 passed, 60 warnings, 4 errors`. Es el esperado del plan.
  En la copia de `c3489c1`, los seis tests pasan (`24 passed` junto con `tests/test_models_schema.py`).
- Mutantes del criterio, repetidos sobre copias de `c3489c1` (script
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80C_tools\mutate.py`; cada reemplazo exige
  una sola aparición y se confirmó con `diff -r` contra la copia sin mutar), con
  `tests/test_migration_primary_key_indexes.py` y `tests/test_models_schema.py`:
  MC1 (el `upgrade()` olvida `ix_reservations_id`) → `…_keeps_the_rest`, `…_and_not_unique`,
  `…_upgrade_drops_the_six_by_name_and_nothing_else`, `3 failed, 21 passed`;
  MC2 (borra también `ix_users_email`) → `…_keeps_the_rest`, `…_upgrade_drops_the_six_by_name_and_nothing_else`,
  `2 failed, 22 passed`;
  MC3 (`ix_users_id` único al bajar) → `…_keeps_the_rest`, `…_and_not_unique`, `…_downgrade_creates_them_on_id`,
  `3 failed, 21 passed`;
  MC4 (el `downgrade()` olvida `ix_reservations_id`) → `…_keeps_the_rest`, `…_and_not_unique`,
  `…_upgrade_fails_on_a_database_that_lacks_them`, `…_downgrade_creates_them_on_id`, `4 failed, 20 passed`;
  MC5 (`if_exists=True` en un índice) → `…_upgrade_drops_the_six_by_name_and_nothing_else`, `1 failed, 23 passed`;
  MC7 (`Index("ix_users_primary_key", "id")` en `User`) → `test_no_index_repeats_a_primary_key`, `1 failed, 23 passed`.
  Los seis, muertos, con los mismos tests que la tabla de mutantes del plan y el handoff. MC6 (`down_revision` →
  `b19c3f5a7b32`), suite completa → `1254 passed, 60 warnings`, y `alembic heads` en esa copia → `b70a4c1e2d93 (head)`
  y `b80a1d4c7e29 (head)`: vivo, como declara el plan; lo cierra la fase G (E1, nota 3).
- `alembic heads`, en el repositorio y en la copia de `c3489c1` → `b80a1d4c7e29 (head)`: una sola cabeza.
- Verificación final, lo que vale en el corte (sobre HEAD): 1 → `0`; 2 → `0`; 3 → `30` (app 0, tests 6, alembic 24);
  4 → `5` y `3`; 5 → `6` (A2); 6 → `1`; 7 → `14` y `b80a1d4c7e29 (head)`; 8 → `0`; 9 → `0` y `0`; 10 → `1` y `1`
  (BE-81 sin tocar); 15 → `0`; 16 → `9` (app 4, alembic 1, tests 4). Son los valores "en el corte" del plan. No es la
  última fase: la Verificación final completa queda para la última.
- AGENTS: el código nuevo es una migración y su test. El test no usa mocks ni construye usuarios o tokens; sus funciones
  llevan anotaciones y docstring en inglés; afirma sobre nombres de índice, columnas, unicidad, tipo de excepción y SQL,
  nunca sobre texto en español; un camino feliz, dos de fallo y tres de borde. Sin rutas, excepciones de dominio ni
  capas nuevas. Cada clave primaria conserva el índice de su restricción, que la migración no toca. Con C, el modelo y
  una base migrada vuelven a coincidir en los seis `ix_<tabla>_id`; la prueba contra PostgreSQL es la ronda de David
  (PG0, PG-80 y PG-fin si corta aquí), fuera de la fase.

## Auditoría Fase D — 2026-12-17
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo D, después el parche de E1 (nota 2) y después `<fecha>` = `17 dic 2026` (E1, nota
1), sin nada más. La compuerta da lo de C, que es lo que el plan espera de una fase de documentación.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `1f6e97d`):

- Árbol: `git status --short` vacío al empezar, después de las dos compuertas y antes de escribir este bloque. La copia
  de esta auditoría está fuera del repositorio, en
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80D`.
- Commit de la fase: `git show --stat ac0c27e` → `...ace-sin-fechas-y-borrar-nunca-borra-reservas.md | 2 +`,
  `...-modo-y-ninguna-peticion-abre-fechas-pasadas.md | 4 +-`, `...-base-rechaza-un-paquete-que-no-dice-su-modo.md | 72
  +++…`, `3 files changed, 77 insertions(+), 1 deletion(-)`. `git diff --name-status cbe48c6 ac0c27e` → `M` ADR-0026,
  `M` ADR-0027 y `A` ADR-0033: los tres de "Archivos (3)"; fuera de `docs/adr`, `0`. Padre `cbe48c6`
  (`git cat-file -p ac0c27e`), la auditoría de C; `ac0c27e` es ancestro de HEAD. `git diff --name-status ac0c27e
  1f6e97d` → solo `handoff-Fase_D.md` (A) y `progress.json` (M).
- Contenido, reconstruido por mí sobre una copia `git archive cbe48c6 docs/adr`: el bloque del Anexo D
  (`plan.md:1164-1268`, 105 líneas) con `git -c core.autocrlf=false apply`, sin error → blobs `23fd07c` (ADR-0033),
  `5db6e59` (ADR-0026) y `26109b7` (ADR-0027), los de destino del Anexo; después el parche de E1, nota 2
  (`plan.md:1768-1791`) → ADR-0033 `dafdf5a`, el de destino; después `<fecha>` → `17 dic 2026`, una línea en cada
  archivo → `cae7d9a`, `abe70ca` y `d7b6a5b`. Son exactamente los blobs de `ac0c27e`, de HEAD y del árbol
  (`git rev-parse ac0c27e:<archivo>`, `git hash-object`). En ADR-0026 y ADR-0027 el diff del commit solo toca la línea
  de estado (`@@ -2,6 +2,8 @@` y `@@ -1,6 +1,8 @@`), como pide el plan (Análisis, punto 5). Las tres frases que
  ADR-0033 dice superseder están, literales, en ADR-0027 (punto 1 y su línea "Supersede parcialmente") y en ADR-0026
  (punto 1), comparadas con los saltos de línea normalizados.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p ac0c27e`, tras la cabecera) comparado con `diff` contra
  `plan.md:403-417` sin la sangría de dos espacios → idéntico, con el trailer. Sin `!` (B7).
- `progress.json` (`1f6e97d`): JSON válido (`json.load`, UTF-8); `Fase_D` `completed` con commit `ac0c27e`, que es
  real; `current_target` `Fase_E`, el orden del plan; `last_handoff` presente y remite a `handoff-Fase_D.md`;
  `plan_file`, `edit_rules`, `allowed_statuses`, la descripción de `Fase_D` y las otras seis fases, iguales que en
  `cbe48c6` (comparado clave a clave). El diff `cbe48c6..1f6e97d` del archivo solo toca `current_target`, `status` y
  `commit` de `Fase_D`, y `last_handoff`.
- Comprobación del plan para D: `grep -c "<fecha>"` en los tres → `0`, `0` y `0`;
  `./venv/Scripts/python.exe scripts/check.py --no-tests` → exit 0: `100 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 95 source files` · `Contracts: 4 kept, 0 broken.` ·
  `Documentación coherente (…)` · `Compuerta superada.` Es la fila D de "Qué medí". Además, en los tres archivos:
  ninguna línea pasa de 120 caracteres (contados en caracteres, no en bytes), ningún `\r`, salto de línea final.
- Compuerta completa, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3) → exit 0:
  `100 files already formatted` · `All checks passed!` · `Success: no issues found in 95 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1254 passed, 60 warnings in 55.65s` · `TOTAL 1626 10 250 6 99.15%` ·
  `Compuerta superada.` Las diez líneas sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88,
  `user_repository.py` 95, `schemas/user.py` 112 y 126, `tourist_services_service.py` 76 y 352. Contra la línea base
  (`verificacion.md:320-346`): tests 1247 → 1254 (+7 de B y C; D no añade); cobertura 99,15 %, igual; formato 99 → 100
  y mypy 94 → 95 archivos (el test de C), sin errores; contratos 4 kept, igual. Lo mismo que dice el handoff. Ninguna
  cifra baja.
- Archivos tocados: ninguno es Python; `ruff` y `mypy` por archivo no aplican. Tests: la fase no tiene (plan: "no
  aplica (documentación)"); no hay RED ni mutantes que repetir.
- Verificación final, lo que mueve D (sobre HEAD): 14 → `1`; `1` y `1`; `0`, `0` y `0` (ya los valores finales del
  plan); 15 → `0`; 16 → `12` (los 9 del corte más los 3 de `docs/adr`). No es la última fase: la Verificación final
  completa queda para G.
- AGENTS: sin código. ADR-0033 lleva las secciones Nygard de §7 (Contexto, Decisión, Consecuencias, Alternativas
  consideradas, Evidencia). Los dos ADR aceptados no cambian en su cuerpo: solo su línea de estado nombra a quien los
  supersede, como ADR-0026 ya hacía con ADR-0027. `AGENTS.md`, `docs/CONTEXT.md` y el backlog, sin tocar (fuera de
  alcance; R1 y R5). ADR-0033 describe la migración `b81a3e6f0c52` y lo medido para F, que aún no existen en el árbol:
  es lo que el plan dicta (D no depende de nada; F la escribe; Análisis, punto 2, si se corta), no hallazgo.

## Auditoría Fase E — 2026-12-17
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo E sin cambios. La compuerta, las dos medidas del RED con el modelo de F aplicado solo
y las dos sondas de P5 dan lo que el plan dice.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `ed6565e`):

- Árbol: `git status --short` vacío al empezar, después de la compuerta, después de las copias y antes de escribir este
  bloque. Las copias de esta auditoría están fuera del repositorio, en
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80E`, sin `.env`
  (`ls -a | grep -c '^\.env$'` → `0` en `redD` y en `redE`); en `redD`, la traza de `import app.models.service` sale de
  `…\audit_be80E\redD\app\models\__init__.py`.
- Commit de la fase: `git show --stat 52f94e3` → `tests/test_fixtures_contract.py | 7 +++++--`,
  `tests/test_migration_party_size.py | 9 +++++++--`, `tests/test_reservations_schema.py | 7 +++++--`,
  `tests/test_service_availability_schema.py | 23 +++++++++++++++++++----`, `tests/test_service_repository.py | 2 ++`,
  `5 files changed, 38 insertions(+), 10 deletions(-)`. `git diff --name-status 3ebf8e8 52f94e3` → cinco `M`, los cinco
  de "Archivos (5)"; en `docs`, `AGENTS.md`, `CLAUDE.md`, `app` y `alembic`, `0`. Padre `3ebf8e8`
  (`git cat-file -p 52f94e3`), la auditoría de D; `52f94e3` es ancestro de HEAD. `git diff --name-status 52f94e3
  ed6565e` → solo `handoff-Fase_E.md` (A) y `progress.json` (M).
- Contenido: el bloque del Anexo E (`plan.md:1274-1431`, 158 líneas) frente a `git show 52f94e3 --format=` (158 líneas)
  con `diff` → idéntico, líneas `index` incluidas (`baafe1b..4921113`, `a98fe3c..6b21e4b`, `9616e67..558ff9e`,
  `2240e33..888696e`, `f7907c5..2343a84`). Están los "Cambios exactos": los cuatro `_package()` y el constructor de la
  fixture de `tests/test_migration_party_size.py` dan `availability_mode=AvailabilityMode.date_ranges` (P4 (a)); el
  docstring de `_stored_package` ("with no lead time given"); `_broken_constraint`, que lee `sqlite_errorname`; y
  `assert _broken_constraint(refused) == "SQLITE_CONSTRAINT_CHECK"` en `test_a_lead_time_below_one_day_is_refused`
  (P5 (c)). Los siete constructores que ya daban el modo (`verificacion.md:67`) no están en el diff.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p 52f94e3`, tras la cabecera) comparado con `diff` contra
  `plan.md:436-448` sin la sangría de dos espacios → idéntico, con el trailer. Sin `!` (B7).
- `progress.json` (`ed6565e`): JSON válido (`json.load`, UTF-8); `Fase_E` `completed` con commit `52f94e3`, que es
  real; `current_target` `Fase_F`, el orden del plan; `last_handoff` presente y remite a `handoff-Fase_E.md`;
  `plan_file`, `edit_rules`, `allowed_statuses`, la descripción de `Fase_E` y las otras seis fases, iguales que en
  `3ebf8e8` (comparado clave a clave). El diff `3ebf8e8..ed6565e` del archivo solo toca `current_target`, `status` y
  `commit` de `Fase_E`, y `last_handoff`.
- Compuerta, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3) → exit 0:
  `100 files already formatted` · `All checks passed!` · `Success: no issues found in 95 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1254 passed, 60 warnings in 49.04s` · `TOTAL 1626 10 250 6 99.15%` ·
  `Compuerta superada.` Las diez líneas sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88,
  `user_repository.py` 95, `schemas/user.py` 112 y 126, `tourist_services_service.py` 76 y 352. Contra la línea base
  (`verificacion.md:320-346`): tests 1247 → 1254 (+7 de B y C; E no añade); cobertura 99,15 %, igual; formato 99 → 100
  y mypy 94 → 95 archivos (el test de C), sin errores; contratos 4 kept, igual. Es el criterio de aceptación y lo que
  dice el handoff. Ninguna cifra baja.
- Archivos tocados (los cinco): `ruff check` → `All checks passed!`; `ruff format --check` → `5 files already
  formatted`; `mypy` → `Success: no issues found in 5 source files`.
- RED, repetido con el modelo de F aplicado solo: copias `git archive 3ebf8e8` (`redD`) y `git archive 52f94e3`
  (`redE`); en cada una, borrada solo la línea `server_default=AvailabilityMode.date_ranges.value,`
  (`app/models/service.py:69`; `diff` contra `git show 3ebf8e8:app/models/service.py` → `69d68` y nada más;
  `diff -rq redD redE` → solo los cinco archivos de E). Suite completa (`-B -p no:cacheprovider --no-cov`, cwd = la
  copia): sobre D → `33 failed, 1208 passed, 60 warnings, 13 errors` (`test_service_repository.py` 13 failed,
  `test_reservations_schema.py` 13 failed y 5 errores, `test_service_availability_schema.py` 4 failed y 5 errores,
  `test_migration_party_size.py` 3 errores, `test_fixtures_contract.py` 2 failed, `test_models_schema.py` 1 failed);
  sobre E → `1 failed, 1253 passed, 60 warnings`, el único
  `FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]`, la línea que
  cambia en F. Son las dos medidas del plan y del handoff.
- P5 (c), las dos sondas de la tabla de alternativas, repetidas sobre `redE` (E más el modelo de F) con solo
  `test_a_lead_time_below_one_day_is_refused`: el paquete rechazado construido sin modo (`probe1`) → `2 failed`,
  `assert 'SQLITE_CONSTRAINT_NOTNULL' == 'SQLITE_CONSTRAINT_CHECK'`; `_package()` sin su modo (`probe2`) → `2 failed`,
  la misma aserción; el control, sin sonda → `2 passed`. La aserción nueva distingue el `CHECK` del `NOT NULL`, que es
  lo que la fase promete.
- Verificación final, lo que mueve E (sobre HEAD): 10 → `1` y `1` (el valor por defecto lo quita F); 12 → `1` en cada
  uno de los cinco archivos (su valor final); 13 → `1` (F añade el `NOTNULL` y lo lleva a 2); 7 →
  `b80a1d4c7e29 (head)`; 8 → `0`; 15 → `0`; 16 → `15` (alembic 1, app 4, docs/adr 3, tests 7). Lo que dice el handoff.
  No es la última fase: la Verificación final completa queda para G.
- AGENTS: el código nuevo es un ayudante de test, `_broken_constraint`, con anotaciones y docstring en inglés; sin
  mocks, rutas, excepciones de dominio ni capas. La aserción compara `sqlite_errorname`, un código de resultado de
  SQLite, no texto en español (§5); ata el test a SQLite, como declara P5 (en PostgreSQL, `23514`; BE-31). Entre E y F,
  el docstring de `test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead` ("with no value given, the database
  fills date_ranges") ya no describe lo que recibe el paquete, que ahora nombra su modo; el test sigue en verde porque
  el valor por defecto aún existe y coincide. El Anexo F reescribe ese test y su docstring (P5, rincón 2), y si el PR
  sale en el corte, E queda en `item/be-80` con BE-81 (plan, Análisis 2). Es lo que el plan dicta, no hallazgo.

## Auditoría Fase F — 2026-12-17
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo F sin cambios. La compuerta, el RED, los cinco mutantes del criterio y
`alembic heads` dan lo que el plan dice. Queda pendiente la ronda de David contra PostgreSQL (PG0 a PG-fin), que el plan
pone después de este commit y que esta auditoría no corre.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `df5b7af`):

- Árbol: `git status --short` vacío al empezar, después de la compuerta, después de las copias y antes de escribir este
  bloque. Las copias de esta auditoría están fuera del repositorio, en
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80F`, sin `.env`
  (`ls -a | grep -c '^\.env$'` → `0` en `red1` y en `base1`); en `red1`, `import app` imprime
  `…\audit_be80F\red1\app\__init__.py`. Ninguna corrida tocó una base que no fuera SQLite en memoria; no se leyó `.env`.
- Commit de la fase: `git show --stat 20c995f` → la migración `b81a3e6f0c52_…without_a_default.py | 36 +++++`,
  `app/models/service.py | 7 +-`, `tests/test_migration_availability_mode_default.py | 152 +++…`,
  `tests/test_models_schema.py | 2 +-`, `tests/test_service_availability_schema.py | 19 ++-`,
  `5 files changed, 209 insertions(+), 7 deletions(-)`. `git diff --name-status 13f404a 20c995f` → dos `A` (la
  migración y su test) y tres `M`: los cinco de "Archivos (5)"; en `docs`, `AGENTS.md` y `CLAUDE.md`, `0`. Padre
  `13f404a`, la auditoría de E; `20c995f` es ancestro de HEAD. `git diff --name-status 20c995f df5b7af` → solo
  `handoff-Fase_F.md` (A) y `progress.json` (M).
- Contenido: el bloque del Anexo F (`plan.md:1437-1711`, 275 líneas) frente a `git show 20c995f --format=` (275 líneas)
  con `diff` → idéntico, líneas `index` incluidas (`97404b7..46666f0`, `0f80361..ab354b9`, `888696e..ab22ba1`, y los
  nuevos `51e4102` y `c1c573a`). Además, el Anexo entero aplicado con `git -c core.autocrlf=false apply` sobre una copia
  `git archive 13f404a` deja la copia igual a `git archive 20c995f` (`diff -rq` vacío). Están los "Cambios exactos":
  `availability_mode` sin `server_default` y el docstring de `TouristService` al día; la migración con
  `batch_alter_table` y `alter_column('availability_mode', server_default=None)`, y al bajar
  `server_default='date_ranges'`, `down_revision` `b80a1d4c7e29`; la línea del esquema congelado
  `FrozenColumn("availability_mode")`; el test del
  rincón 2 partido en `test_a_new_package_is_born_with_a_one_day_lead_and_no_window` y
  `test_a_package_that_names_no_mode_is_refused` (P5), este con `SQLITE_CONSTRAINT_NOTNULL` y `0` filas.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p 20c995f`, tras la cabecera) comparado con `diff` contra
  `plan.md:471-490` sin la sangría de dos espacios → idéntico, con el trailer. Sin `!` (B7;
  `git log --format=%s 30ad787..HEAD | grep -c '!:'` → `0`).
- `progress.json` (`df5b7af`): JSON válido (`json.load`, UTF-8); `Fase_F` `completed` con commit `20c995f`, que es
  real; `current_target` `Fase_G` (E1, nota 3: G va después de F); `last_handoff` presente y remite a
  `handoff-Fase_F.md`; todos los `status` dentro de `allowed_statuses`. Comparado clave a clave con `13f404a`: solo
  cambian `current_target`, `last_handoff` y `status` y `commit` de `Fase_F`; `plan_file`, `edit_rules`,
  `allowed_statuses`, la descripción de `Fase_F` y las otras seis fases, iguales.
- Compuerta, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3) → exit 0:
  `101 files already formatted` · `All checks passed!` · `Success: no issues found in 96 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1262 passed, 60 warnings in 51.78s` · `TOTAL 1626 10 250 6 99.15%` ·
  `Compuerta superada.` Las diez líneas sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88,
  `user_repository.py` 95, `schemas/user.py` 112 y 126, `tourist_services_service.py` 76 y 352. Contra la línea base
  (`verificacion.md:320-346`): tests 1247 → 1262 (+1 de B, +6 de C, +8 de F); cobertura 99,15 %, igual; formato 99 →
  101 y mypy 94 → 96 archivos (los dos tests de migración), sin errores; contratos 4 kept, igual. Es el criterio de
  aceptación y lo que dice el handoff. Ninguna cifra baja.
- Archivos tocados (los cinco): `ruff check --force-exclude` → `All checks passed!`; `ruff format --check
  --force-exclude` → `4 files already formatted` (la migración queda fuera por `extend-exclude`, `pyproject.toml:66`);
  `mypy` → `Success: no issues found in 5 source files`. Con la ruta explícita y sin `--force-exclude`, la migración da
  `Found 5 errors.`, los mismos 5 que `b80a1d4c7e29` (medido): el estilo de la plantilla de Alembic, fuera de alcance
  por el plan y ya `(backlog BE-84)`, cuya fila pide no repetirlo como opcional. No es hallazgo.
- `./venv/Scripts/python.exe -m alembic heads` → `b81a3e6f0c52 (head)`: una sola cabeza;
  `ls alembic/versions/*.py | wc -l` → `15`.
- RED, repetido: copia `git archive 13f404a` con solo `--include="tests/*"` del Anexo F y la suite completa
  (`-B -p no:cacheprovider --no-cov`) → `FAILED …test_postgresql_upgrade_only_drops_the_default`,
  `FAILED …test_postgresql_downgrade_sets_date_ranges_again`,
  `FAILED …test_table_columns_match_the_frozen_schema[tourist_services]`,
  `FAILED …test_a_package_that_names_no_mode_is_refused` y cinco `ERROR` (los otros cinco de la migración, en la
  fixture); `4 failed, 1253 passed, 60 warnings, 5 errors`. Motivos: siete `FileNotFoundError` de la migración,
  `server_default='date_ranges' != None` en el esquema congelado y `DID NOT RAISE <class
  'sqlalchemy.exc.IntegrityError'>`. Es el esperado del plan.
- Mutantes del criterio, repetidos sobre copias de `20c995f` (script
  `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80F_tools\mutate.py`; cada reemplazo exige
  una sola aparición y se confirmó con `diff -r` contra la copia sin mutar), suite completa en cada una:
  MF1 (`server_default=AvailabilityMode.date_ranges.value,` vuelve al modelo) → `[tourist_services]` y
  `…test_a_package_that_names_no_mode_is_refused`, `2 failed, 1260 passed, 60 warnings`;
  MF2 (el `upgrade()` hace `pass`) → `…_drops_the_default_and_keeps_the_column_not_null`,
  `…_refuses_a_package_that_names_no_mode`, `…test_postgresql_upgrade_only_drops_the_default`,
  `3 failed, 1259 passed, 60 warnings`;
  MF3 (el `downgrade()` hace `pass`) → `…_drops_the_default_and_keeps_the_column_not_null`,
  `…test_downgrade_gives_a_package_without_a_mode_date_ranges`, `…test_postgresql_downgrade_sets_date_ranges_again`,
  `3 failed, 1259 passed, 60 warnings`;
  MF4 (el `upgrade()` además `nullable=True`) y MF5 (el `upgrade()` pone `server_default='always'`) → los mismos tres
  que MF2, `3 failed, 1259 passed, 60 warnings` cada uno. Los cinco, muertos, con las cifras de la tabla de mutantes del
  plan y los tests que da el handoff.
- Verificación final, lo que vale tras F (sobre HEAD): 1 → `0`; 2 → `0`; 3 → `30`; 4 → `5` y `3`; 5 → `6`; 6 → `1`;
  7 → `15` y `b81a3e6f0c52 (head)`; 8 → `0`; 9 → `0` y `0`; 10 → `0` y `0`; 11 → `0`; 12 → `1` en cada uno de los cinco
  archivos; 13 → `2`; 14 → `1`; `1` y `1`; `0`, `0` y `0`; 15 → `0`; 16 → `17` (alembic 2, app 4, docs/adr 3, tests 8);
  17 → la compuerta de arriba. Son los valores finales del plan antes de G; E1 (nota 4) mueve el 16 a 18 y el 17 a
  `1263 passed`, 102 archivos y mypy 97, y añade el 18. No es la última fase: la Verificación final completa queda para
  G.
- AGENTS: el código nuevo es una migración, su test y un test del esquema. Sin mocks, rutas, excepciones de dominio ni
  capas nuevas; los ayudantes del test nuevo llevan anotaciones y docstring en inglés. Las aserciones comparan
  `sqlite_errorname`, valores de columna, el SQL que escribe Alembic y datos guardados (nombres de paquete), nunca
  texto que lee el usuario (§5). El test de la migración tiene un camino feliz, dos de fallo y cuatro de borde. El
  modelo sigue en estilo 2.0 (S1): la nulabilidad sale de `Mapped[AvailabilityMode]` y el tipo SQL es explícito. La
  invariante que promete ADR-0033 (punto 1) queda en la base: `NOT NULL` sin valor por defecto, comprobado en la suite
  (`SQLITE_CONSTRAINT_NOTNULL`) y en el SQL de PostgreSQL (`ALTER COLUMN availability_mode DROP DEFAULT`). En
  PostgreSQL real lo prueba la ronda de David, fuera de la fase.

## Auditoría Fase G — 2026-12-17
**Veredicto Fase G: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo G sin cambios. La compuerta, el RED (MC6) y la Verificación final completa (1 a 18,
con E1, nota 4) dan lo que el plan dice. Es la última fase del plan. Quedan, fuera de esta auditoría y a cargo de David,
su ronda contra PostgreSQL (PG0 a PG-fin) y los dos textos de AGENTS §3 (R1).

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `3a4ad5f`):

- Árbol: `git status --short` vacío al empezar, después de la compuerta, después de las copias y antes de escribir este
  bloque. Las copias de esta auditoría están fuera del repositorio, en
  `C:\Users\dalde\AppData\Local\Temp\be80-auditG`: `head`, `mc6` y `mf6` (`git archive HEAD`); `c0` y `cmc6`
  (`git archive c3489c1` más `tests/test_migration_chain.py`). Ninguna tiene `.env` (`ls -a | grep -c '^\.env$'` → `0`
  en las cinco). Ninguna corrida tocó una base que no fuera SQLite en memoria; no se leyó `.env`.
- Commit de la fase: `git show --stat 8506b85` → `tests/test_migration_chain.py | 18 ++++++++++++++++++`,
  `1 file changed, 18 insertions(+)`: el único archivo de E1, nota 3. Padre `cf8756c`, la auditoría de F; `8506b85` es
  ancestro de HEAD. `git diff --name-status cf8756c..HEAD` → `A tests/test_migration_chain.py`,
  `A docs/deuda/BE-80/handoff-Fase_G.md` y `M docs/deuda/BE-80/progress.json`; `3a4ad5f` solo toca los dos últimos.
- Contenido: el bloque del Anexo G (`plan.md:1827-1850`, 24 líneas) frente a `git show 8506b85 --format=` con `diff` →
  idéntico, línea `index 0000000..3f3c155` incluida; `git rev-parse --short 8506b85:tests/test_migration_chain.py` →
  `3f3c155`, el blob de destino del Anexo.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p 8506b85`, tras la cabecera) comparado con `diff` contra
  `plan.md:1811-1821` sin la sangría de cinco espacios → idéntico, con el trailer. Sin `!` (B7).
- `progress.json` (`3a4ad5f`): JSON válido (`json.load`, UTF-8); `Fase_G` `completed` con commit `8506b85`, que es real;
  las siete fases `completed`, todas dentro de `allowed_statuses`; `current_target` `null`, porque no quedan fases;
  `last_handoff` presente y remite a `handoff-Fase_G.md`. El diff de `3a4ad5f` solo cambia `current_target`,
  `last_handoff` y `status` y `commit` de `Fase_G`. `edit_rules` es el mismo texto en las ocho versiones del archivo
  (`git log -p -- docs/deuda/BE-80/progress.json`).
- Compuerta, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3) → exit 0:
  `102 files already formatted` · `All checks passed!` · `Success: no issues found in 97 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1263 passed, 60 warnings in 123.04s` · `TOTAL 1626 10 250 6 99.15%` ·
  `Compuerta superada.` Las diez líneas sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88,
  `user_repository.py` 95, `schemas/user.py` 112 y 126, `tourist_services_service.py` 76 y 352. Contra la línea base
  (`verificacion.md:320-346`): tests 1247 → 1263 (+1 de B, +6 de C, +8 de F, +1 de G); cobertura 99,15 %, igual;
  formato 99 → 102 y mypy 94 → 97 archivos, sin errores; contratos 4 kept, igual. Es el criterio de aceptación de E1 y
  lo que dice el handoff. Ninguna cifra baja.
- Archivo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `1 file already formatted`; `mypy` →
  `Success: no issues found in 1 source file`.
- RED (MC6, como lo define E1): el `down_revision` de `b80a1d4c7e29` pasa de `'b70a4c1e2d93'` a `'b19c3f5a7b32'` con un
  `sed` sobre una línea que aparece una vez (`grep -c` → `1`); `diff -r` contra la copia sin mutar: solo la línea 15 de
  la migración. Solo el test (`-B -p no:cacheprovider --no-cov`): `head` → `1 passed`; `mc6` →
  `AssertionError: assert 2 == 1`, `where 2 = len(['b70a4c1e2d93', 'b81a3e6f0c52'])`, `1 failed`; `c0` → `1 passed`;
  `cmc6` → `assert 2 == 1`, `len(['b70a4c1e2d93', 'b80a1d4c7e29'])`, `1 failed`. Las cabezas cambian con la copia: el
  test lee el `alembic/` de su propia raíz. Suite completa sobre `mc6` →
  `FAILED tests/test_migration_chain.py::test_the_migrations_have_a_single_head`, `1 failed, 1262 passed, 60 warnings`.
  **MC6 muerto.** Sonda mía, fuera del plan: el `down_revision` de `b81a3e6f0c52` a `'b70a4c1e2d93'` (`mf6`) →
  `assert 2 == 1`, `len(['b80a1d4c7e29', 'b81a3e6f0c52'])`, `1 failed`.
- El test y la CLI leen el mismo directorio: `alembic.ini:8` dice `script_location = %(here)s/alembic` y
  `version_locations` está comentado, así que `ScriptDirectory(str(ALEMBIC))` lee `alembic/versions`;
  `./venv/Scripts/python.exe -m alembic heads` → `b81a3e6f0c52 (head)`.
- Punto de corte con G (E1 lo daba deducido de C más uno): `scripts/check.py` sobre `c0`
  (`Raíz del repo: C:\Users\dalde\AppData\Local\Temp\be80-auditG\c0`) → exit 0 · `101 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 96 source files` · `Contracts: 4 kept, 0 broken.` ·
  `Documentación coherente (…)` · `1255 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` · `Compuerta superada.`
  Coincide con lo deducido y con el handoff.
- Verificación final, por ser la última fase (sobre HEAD, en Git Bash): 1 → `0`; 2 → `0`; 3 → `30` (alembic 24: 12 en
  las cinco migraciones de origen y 12 en `b80a1d4c7e29`; tests 6: 4 en `test_reservations_schema.py` y 2 en
  `test_service_availability_schema.py`); 4 → `5` y `3`; 5 → `6`; 6 → `1`; 7 → `15` y `b81a3e6f0c52 (head)`; 8 → `0`;
  9 → `0` y `0`; 10 → `0` y `0`; 11 → `0`; 12 → `1` en cada uno de los cinco archivos; 13 → `2`; 14 → `1`; `1` y `1`;
  `0`, `0` y `0`; 15 → `0`; 16 → `18` (alembic 2, app 4, docs/adr 3, tests 9); 17 → la compuerta de arriba; 18 → `1`.
  Son los valores del plan con E1, nota 4. Fuera de las rutas del comando 16, `git diff --name-status 30ad787..HEAD`
  solo añade `docs/deuda/BE-80/` y tres archivos (`docs/CONTEXT.md`, `docs/backlog.md` y
  `docs/bitacora/2026-12-17.md`) que vienen del commit del plan, `9ef1cc3`, y de ninguna fase; `AGENTS.md`,
  `alembic/env.py` y las migraciones aplicadas no cambian. La deuda no asoma: ninguna clave primaria lleva `index=True`
  en `app/` ni `indexed=True` en el esquema congelado, `availability_mode` no tiene valor por defecto en el modelo ni en
  el esquema congelado, y los seis nombres `ix_<tabla>_id` solo quedan donde el plan los explica.
- AGENTS: un test de esquema sin mocks, rutas, excepciones de dominio ni capas nuevas; nombre, constante, docstrings y
  aserción en inglés; la aserción compara un número de cabezas, ningún texto (§5). Un solo caso, como lo define E1
  ("cualquier otra comprobación de la cadena", fuera de alcance). El residual R2 del plan queda hecho por G (E1, nota
  4).
- Pendiente después de esta auditoría (del plan, no hallazgos): la ronda PG0 a PG-fin de David contra PostgreSQL, con
  su salida en la bitácora; R1, los dos textos de AGENTS §3, que commitea David.
