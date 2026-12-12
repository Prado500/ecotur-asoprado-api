# Gaps — BE-70

## Auditoría Fase A — 2026-12-12
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-70`, HEAD `77303b4`):

- Árbol: `git status --short` vacío antes de la auditoría.
- Commit de la fase: `git show --stat 80037c8` → un solo archivo,
  `docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md`, `100 insertions(+)`. Coincide con
  "Archivos (1)" de la Fase A; ADR-0027, AGENTS.md, CONTEXT, PLAN y backlog sin tocar (`git diff --stat 9a2a8b7 80037c8`:
  1 archivo).
- Contenido: las líneas `+` del Anexo A (`plan.md:1224-1329`), con `<fecha>` → `11 dic 2026` (E2, punto 1), comparadas
  con `git show 80037c8:docs/adr/0029-…md` mediante `diff` → idénticas (100 y 100 líneas). `grep -c "<fecha>"
  docs/adr/0029-*.md` → `0`. Línea 3: `- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70)`.
  Las correcciones de dictado 1 y 2 de las Enmiendas (alternativa 3; "addendum de ADR-0002, punto 3") están en el texto.
- Mensaje de commit: comparado con `plan.md:461-481` mediante `diff` → idéntico, trailer incluido.
- `progress.json` (commit `77303b4`): JSON válido; `Fase_A` `completed` con commit `80037c8` (real); `current_target`
  `Fase_B`; `last_handoff` presente; `allowed_statuses` y `edit_rules` sin cambios en el diff.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `992 passed, 40 warnings` ·
  `TOTAL 1247 10 192 6 98.89%`. Igual que la línea base de `verificacion.md:209-216` (992 passed, 98,89 %, ruff 0 en
  82, mypy 0 en 77, 4 kept), que la fila "A (ADR-0029)" de "Qué medí" (`plan.md:46`) y que lo que pegó el handoff.
- Tests: la fase no los exige (documentación fuera de `check_docs`); no toca ningún `.py`, así que `ruff`/`mypy` sobre
  archivos tocados no aplican. No es la última fase: la "Verificación final" no se ejecuta aún.

## Auditoría Fase B — 2026-12-12
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-70`, HEAD `b42a1c3`):

- Árbol: `git status --short` vacío antes y después de la compuerta.
- Commit de la fase: `git show --stat d0bc041` → tres archivos, los de "Archivos (3)" de la Fase B:
  `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md` (133 +),
  `docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md` (70 +) y `docs/adr/0002-modelo-de-reservas.md`
  (`4 +-`: 3 añadidas, 1 quitada, solo la línea de estado). `git diff --stat 791d45d b42a1c3`: esos tres más
  `handoff-Fase_B.md` y `progress.json`; addendum de ADR-0002, AGENTS.md, CONTEXT, PLAN y backlog sin tocar.
- Contenido: el bloque del Anexo B (`plan.md:1335-1563`, 229 líneas) aplicado con `git -c core.autocrlf=false apply`
  sobre `git archive 791d45d docs/adr` en el scratchpad (sin error), `grep -c "<fecha>"` → `1`, `1`, `1`; tras
  `<fecha>` → `11 dic 2026` (E2, punto 1), `diff` contra `git show d0bc041:<archivo>` → idénticos los tres.
  En el repo, `grep -c "<fecha>"` en 0028, 0030 y 0002 → `0`, `0`, `0`. Lo que E1 mueve en ADR-0028 está en el texto:
  punto 3 (papelera → 404, línea 42), punto 8 (el vencimiento se deshace con `rollback()`, línea 65) y alternativa 4
  (`(backlog BE-82)`, línea 120). Finales de línea LF (`grep -c $'\r'` → 0 en los tres).
- Mensaje de commit: comparado con `plan.md:496-513` (sangría quitada) mediante `diff` → idéntico, trailer incluido.
- `progress.json` (commit `b42a1c3`): JSON válido; `Fase_B` `completed` con commit `d0bc041` (real, `git show --stat`);
  `current_target` `Fase_C`; `last_handoff` actualizado; `allowed_statuses` y `edit_rules` sin cambios en el diff.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `992 passed, 40 warnings` ·
  `TOTAL 1247 10 192 6 98.89%`. Igual que la línea base de `verificacion.md`, que la fila "B (ADR-0028, ADR-0030,
  ADR-0002)" de "Qué medí" (`plan.md:47`) y que lo que pegó el handoff.
- Tests: la fase no los exige; no toca ningún `.py`, así que `ruff`/`mypy` sobre archivos tocados no aplican. No es la
  última fase: la "Verificación final" no se ejecuta aún.

## Auditoría Fase C — 2026-12-12
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia:

- Árbol: `git status --short` vacío antes de la auditoría. `git log --oneline -15`: `ce7fdf6` (fase) y `a3a947c`
  (handoff y `progress.json`) encima de `96c52fc` (auditoría de B).
- Commit `ce7fdf6` (`git show --stat`): `.env.example` (10 +), `app/core/config.py` (7 +), `conftest.py` (3 +),
  `tests/test_config.py` (37 +); `4 files changed, 57 insertions(+)`. Son los 4 archivos de la fase (`plan.md:517`),
  ninguno de otra fase.
- Contenido: el bloque `~~~~diff` del Anexo C (`plan.md:1566-1678`) extraído al scratchpad y comparado con
  `git diff ce7fdf6^ ce7fdf6`, solo las líneas `+`/`-` → idénticas. Los tres campos llevan `Field(default=…, gt=0)`
  (`app/core/config.py:56,59,60`); sus líneas, en `.env.example:59,62,63` y en `conftest.py:17-19` (ADR-0013, punto 6).
  `grep -rn` de los tres nombres en `app/`, `alembic/`, `tests/`: solo `config.py` y `tests/test_config.py`; nadie
  los lee aún (fuera de alcance: I y J).
- Mensaje de commit: `git log -1 --format=%B ce7fdf6` comparado con `plan.md:527-541` → idéntico, trailer incluido.
- `progress.json` (diff de `a3a947c`): JSON válido; `Fase_C` `completed` con commit `ce7fdf6` (real, `git show --stat`);
  `current_target` `Fase_D`; `last_handoff` actualizado; `allowed_statuses` y `edit_rules` sin cambios.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1001 passed, 40 warnings` · `TOTAL 1250 10 192 6 98.89%` ·
  `Compuerta superada.` Igual que la fila "C GREEN" de "Qué medí" (`plan.md:49`) y que lo que pegó el handoff. Frente a
  la línea base de `verificacion.md` (992 passed, 98,89 %, ruff 0 en 82, mypy 0 en 77, 4 kept): tests 992 → 1001,
  cobertura igual, contratos iguales, ruff y mypy sin errores.
- Archivos tocados: `ruff check app/core/config.py conftest.py tests/test_config.py` → `All checks passed!`;
  `mypy` sobre los mismos → `Success: no issues found in 3 source files`. `pytest tests/test_config.py` → `46 passed`.
- Tests exigidos: `OPTIONAL_DEFAULTS` tiene los tres; `test_reservation_settings_are_read_from_the_environment`
  (3 casos) y `test_reservation_settings_reject_zero_and_negatives` (6 casos, afirma `("greater_than", (field,))`).
  9 nuevos + 992 = 1001. RED `10 failed, 991 passed` (handoff) cuadra: los 9 nuevos más
  `test_optional_variables_keep_their_current_defaults`, que compara `set(Settings.model_fields)`.
- MC1 y MC2: la corrida de mutantes en una copia del scratchpad no se repitió (el permiso de esta sesión la negó).
  Se comprobaron leyendo el código: sin `gt=0`, "0" y "-5" se validan sin error y los dos casos
  `RESERVATION_PAYMENT_MINUTES` de `test_reservation_settings_reject_zero_and_negatives` fallan; sin la línea
  `UNPAID_RESERVATIONS_LIMIT`, `test_env_example_documents_every_setting` (`tests/test_config.py:300-302`) falla. Esto
  coincide con la tabla del plan (`plan.md:379-380`) y con el handoff.
- AGENTS: cada variable nueva es un campo de `Settings`, con su línea en `.env.example` y su valor en el `conftest.py`
  de la raíz (§3, ADR-0013). Los tests no usan mocks ni afirman texto en español (§5). No es la última fase, así que la
  "Verificación final" todavía no se ejecuta. Fase D exige antes el P0 de David en la bitácora (E2, punto 3).

## Auditoría Fase D — 2026-12-12
**Veredicto Fase D: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase D — `ruff check` con la ruta explícita de la migración nueva da 5 errores (UP035, I001, UP007 ×3);
no lo trato como bloqueante porque la configuración del repo excluye esa carpeta y el archivo es el del Anexo D aprobado,
idéntico byte a byte. `pyproject.toml:61` `extend-exclude = ["alembic/versions", …]`; `ruff check --force-exclude` sobre
el archivo → `No Python files found`; la migración anterior `b19c3f5a7b32_reservations.py` da los mismos 5 errores
(estilo de la plantilla de Alembic). El handoff ya lo anota en Residuales. Si se quiere lint en las migraciones, va en
una fila propia del backlog, no en BE-70.

Evidencia:

- Árbol: `git status --short` vacío antes y después de la auditoría. `git log --oneline -15`: `ada54e7` (fase) y
  `4598a9d` (handoff y `progress.json`) encima de `d2d33ae` (bitácora de A, B y C, con el P0 de David).
- Precondición (`plan.md:545`; E2, punto 3): P0 de David en `docs/bitacora/2026-12-12.md:98` (tramo "Paso P0 de David:
  las tres salidas coinciden", commit `d2d33ae`), anterior al commit de la fase (10:20 frente a 10:30:26).
- Commit `ada54e7` (`git show --stat`): la migración nueva (43 +), `app/models/reservation.py` (24 +/−),
  `tests/test_models_schema.py` (37 +/−), `tests/test_reservations_schema.py` (146 +/−); `4 files changed, 224
  insertions(+), 26 deletions(-)`. Son los 4 archivos de la fase (`plan.md:546-547`), ninguno de otra fase.
- Contenido: el bloque `~~~~diff` del Anexo D (`plan.md:1682-2085`) extraído al scratchpad y comparado con
  `git diff ada54e7~1 ada54e7` → idénticos, líneas `index` incluidas (los blobs `8061c47`, `e1eeadb`, `c153c08`,
  `883bde9` coinciden). Cambios exactos presentes: `_UNPAID = "status = 'pending'"` (`app/models/reservation.py:17`);
  índice `uq_reservation_one_pending_per_user` sobre `user_id`, `unique=True`, con `postgresql_where` y `sqlite_where`
  iguales (`:62-68`); `user: Mapped[User] = relationship()` sin `back_populates` ni `cascade` (`:86`). La migración
  (`down_revision = 'b19c3f5a7b32'`) crea solo el índice (`:31`) y borra solo el índice (`:43`).
- Mensaje de commit: `git log -1 --format=%B ada54e7` comparado con `plan.md:562-580` → idéntico, trailer incluido (solo
  difiere el salto de línea final que añade `git log`).
- `progress.json` (diff de `4598a9d`): JSON válido; `Fase_D` `completed` con commit `ada54e7` (real, `git show --stat`);
  `current_target` `Fase_E`; `last_handoff` actualizado; `allowed_statuses` y `edit_rules` sin cambios.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 166 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1010 passed, 40 warnings in 43.27s` · `TOTAL 1253 10 192 6 98.89%` ·
  `Compuerta superada.` Coincide con el criterio de aceptación (`plan.md:557`: `1010 passed`, 98,89 %, mypy 77) y con
  el handoff. Frente a la línea base de `verificacion.md` (992 passed, 98,89 %, ruff 0 en 82, mypy 0 en 77, 4 kept):
  tests 992 → 1010, cobertura igual, contratos iguales, ruff y mypy sin errores.
- Archivos tocados: `ruff check` sobre los tres de `app/` y `tests/` → `All checks passed!`; `ruff format --check` →
  `3 files already formatted`; `mypy` sobre los cuatro → `Success: no issues found in 4 source files`. La migración,
  en el hallazgo opcional de arriba. `alembic heads` → `b70a4c1e2d93 (head)`, una sola cabeza.
- RED re-ejecutado: `git archive ada54e7` en el scratchpad, con `app/models/reservation.py` de `ada54e7~1` y sin la
  migración nueva → `6 failed, 1002 passed, 40 warnings, 2 errors` (lo esperado en `plan.md:555-556`). Los 6 fallos y
  los 2 errores son los tests nuevos que nombra el handoff. Los tests de `plan.md:552-555` existen y pasan en la
  compuerta: `test_unpaid_reservation_index_compiles_with_its_where[postgresql|sqlite]`,
  `test_reservations_have_exactly_their_three_indexes`, `test_reservation_reads_its_tourist_without_cascading_to_it`,
  `test_a_second_pending_reservation_of_the_same_tourist_is_refused`,
  `test_a_tourist_keeps_one_pending_and_any_number_in_other_states`,
  `test_one_pending_migration_refuses_a_second_pending_of_a_tourist`,
  `test_one_pending_migration_downgrade_drops_only_its_index`,
  `test_postgresql_one_pending_migration_writes_the_where_and_drops_only_the_index`. Los dos tests del índice de
  fecha pasan a usuarios distintos (`test_a_second_live_reservation_of_the_same_service_and_date_is_refused`,
  `test_another_date_or_another_service_is_independent`).
- Paridad en SQLite (criterio de aceptación), en una copia `git archive ada54e7` del scratchpad con
  `DATABASE_URL=sqlite+aiosqlite:///./parity.db`. Desde cero, `upgrade head` no llega: una migración antigua usa `::text`,
  sintaxis de PostgreSQL. Por eso las tablas se crearon con los modelos de antes de D, después `stamp b19c3f5a7b32` y
  modelos de D → `Running upgrade b19c3f5a7b32 -> b70a4c1e2d93` · `b70a4c1e2d93 (head)` ·
  `No new upgrade operations detected.` · `downgrade -1` · `upgrade head` · `No new upgrade operations detected.` ·
  `b70a4c1e2d93 (head)`.
- MD1–MD4 re-ejecutados en esa copia sobre `tests/test_models_schema.py` y `tests/test_reservations_schema.py`
  (38 tests; sin mutante, `38 passed`): MD1 (índice del modelo con `IN ('pending', 'confirmed')`) → `3 failed`;
  MD2 (la misma condición en la migración) → `2 failed`; MD3 (`downgrade` con `pass`) → `3 failed`; MD4 (sin la
  relación `user`) → `1 failed`. Los cuatro muertos, con los mismos números de fallos que el handoff.
- AGENTS: modelo en estilo 2.0, con la relación anotada (§3, ADR-0010); el índice parcial lleva `postgresql_where` y
  `sqlite_where` con la misma condición (§3, Reservas); el esquema se cambia por Alembic. Ninguna excepción de dominio
  nueva. Los tests no usan mocks, los usuarios salen de `persist_user`, y no hay texto en español en el código ni en
  las aserciones (§5). No es la última fase, así que la "Verificación final" todavía no se ejecuta.
- Pendiente, y no es trabajo del ejecutor: el paso P1 de David contra PostgreSQL (`plan.md:887-908`; "Después del
  commit", `plan.md:559`) no está corrido ni anotado en la bitácora en el momento de esta auditoría. El plan no lo
  pone como condición de esta auditoría ni de la fase E. Su salida, literal, a la bitácora del día en que se corra.

## Auditoría Fase E — 2026-12-12
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Las enmiendas E1 y E2 no tocan la fase E (P8 (a): las reglas se quedan en `availability_rules`, sin
mover el reloj), así que rige el cuerpo del plan (`plan.md:583-610`) y el Anexo E (`plan.md:2088-2243`).

Evidencia:

- Árbol: `git status --short` vacío antes y después de la auditoría. `git log --oneline -15`: `74d355f` (fase) y
  `14e7bc0` (handoff y `progress.json`) encima de `c300a22` (bitácora de D, su auditoría y el P1 de David).
- `progress.json`: `Fase_E` `completed` con `commit` `74d355f` (`git show --stat` lo confirma); `current_target`
  `Fase_F`; `last_handoff` presente; `edit_rules` y `allowed_statuses` sin cambios. `git diff 4598a9d 14e7bc0 --
  docs/deuda/BE-70/progress.json`: solo cambian `current_target`, el `status` y el `commit` de E y `last_handoff`.
- Commit `74d355f` (`git show --stat`): `app/services/availability_rules.py` (49 +/−) y
  `tests/test_availability_rules.py` (69 +/−); `2 files changed, 115 insertions(+), 3 deletions(-)`. Son los 2 archivos
  de la fase (`plan.md:584`), ninguno de otra fase.
- Contenido: el bloque `~~~~diff` del Anexo E (`plan.md:2091-2242`) extraído al scratchpad y comparado con
  `git diff 74d355f~1 74d355f` → 118 líneas `+`/`−` idénticas, y las líneas `index` coinciden (`9e931f5..2fc84b5`,
  `c2b8308..8929249`). Presentes: `offers_day(mode, windows, day)` (`always` → `not windows`; `date_ranges` → algún
  `start <= day <= end`) y `check_reservation_day(day, today, min_lead_days)` con `BusinessRuleViolationError` antes de
  `today + min_lead_days` y después de `today + OFFER_HORIZON_DAYS`. B2: `grep -rn "365" app --include=*.py | wc -l`
  → `2`, los de antes.
- Mensaje de commit: `git log -1 --format=%B 74d355f` comparado con `plan.md:595-609` (sin la sangría) → idéntico,
  trailer incluido.
- Tests (RED primero): reproducido en una copia `git archive 74d355f~1` con solo el archivo de tests de `74d355f` →
  `ImportError: cannot import name 'check_reservation_day'` · `Interrupted: 1 error during collection`; con
  `--continue-on-collection-errors` → `988 passed, 40 warnings, 1 error`. Lo que espera el plan. Los 14 casos están
  (`--collect-only` → 14: 8 de `offers_day`, 2 que entran, 3 que no y el de la antelación) y pasan:
  `tests/test_availability_rules.py` → `36 passed`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Contracts: 4 kept, 0 broken.` ·
  `Documentación coherente (…)` · `1024 passed, 40 warnings in 45.51s` · `TOTAL 1262 10 198 6 98.90%` ·
  `Compuerta superada.` Criterio de aceptación (`1024 passed`, 98,90 %, mypy 77) cumplido; frente a la línea base de
  `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0): la cobertura no baja, contratos iguales,
  totales de ruff y mypy en 0. Sobre los dos archivos tocados: `ruff check` → `All checks passed!`; `mypy` →
  `Success: no issues found in 2 source files`.
- ME1–ME5 re-ejecutados en una copia `git archive 74d355f` del scratchpad sobre `tests/test_availability_rules.py`:
  ME1 (`always` → `return True`) → `1 failed` `[always-with-windows]`; ME2 (`start < day`) → `1 failed` `[first]`;
  ME3 (antelación con `<=`) → `2 failed` `[tomorrow]` y `test_the_lead_time_is_the_package_own`; ME4 (horizonte con
  `>=`) → `1 failed` `[up-to-the-horizon]`; ME5 (`timedelta(days=1)` fijo) → `1 failed`
  `test_the_lead_time_is_the_package_own`. Los cinco muertos, como la tabla del plan (`plan.md:385-389`).
- AGENTS: funciones puras en la capa de servicios, sin FastAPI ni Starlette (§3); el rechazo es una excepción de
  dominio que ya existe y ya está registrada (`BusinessRuleViolationError`), ninguna nueva; docstrings Google Style
  en inglés; el texto en español solo está en el `detail` que lee el usuario final (§4, excepción (c)). Los tests no
  usan mocks ni afirman sobre texto en español: solo `pytest.raises` del tipo y `is expected` (§5). No es la última
  fase, así que la "Verificación final" todavía no se ejecuta.

## Auditoría Fase F — 2026-12-12
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` → vacío. `git log --oneline -15`: `b5e1084` (fase) y `a992bee` (handoff y
  `progress.json`) encima de `abae85e` (auditoría de la fase E).
- `progress.json`: `Fase_F` → `completed`, `commit: "b5e1084"` (`git show --stat b5e1084` lo confirma: el commit de la
  fase, 3 archivos, `96 insertions(+)`); `current_target` → `Fase_G`; `last_handoff` presente y remite a
  `handoff-Fase_F.md`; `edit_rules` idéntico al de `abae85e`. El diff `14e7bc0..a992bee` de `progress.json` toca solo
  esos tres campos y el estado de la fase F.
- Archivos: `git show --stat b5e1084` → `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`;
  los tres de la fase (`plan.md:613`), ninguno de otra. `a992bee` toca solo `docs/deuda/BE-70/`.
- Cambios exactos: el bloque `~~~~diff` del Anexo F (`plan.md:2248-2402`, 155 líneas) extraído al scratchpad y
  comparado línea a línea (solo `+`/`-`) con `git diff b5e1084~1 b5e1084` → idéntico. Las cuatro clases son subclases
  de `DomainError` y las cuatro están en `_DOMAIN_ERROR_STATUS` → `status.HTTP_409_CONFLICT` en el mismo commit
  (ADR-0003, ADR-0029); el docstring de `PackageNotBookableError` dice que un paquete en la papelera es `NotFoundError`
  (P3 b de E1).
- Mensaje de commit: `git log -1 --format=%B b5e1084` comparado con `plan.md:624-634` (sin la sangría ni las cercas)
  → idéntico, trailer incluido.
- Tests (RED primero): reproducido en una copia `git archive b5e1084` con `app/core/exceptions.py` y `app/main.py` de
  `b5e1084~1` → `ERROR tests/test_domain_error_handler.py` · `Interrupted: 1 error during collection`; con
  `--continue-on-collection-errors` → `1011 passed, 40 warnings, 1 error`. Lo que espera el plan (`plan.md:617-618`).
  Las cuatro filas nuevas están en la tabla parametrizada y pasan: `tests/test_domain_error_handler.py` → `17 passed`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Contracts: 4 kept, 0 broken.` ·
  `Documentación coherente (…)` · `1028 passed, 40 warnings in 43.13s` · `TOTAL 1274 10 198 6 98.91%` ·
  `Compuerta superada.` Criterio de aceptación (`1028 passed`, 98,91 %, mypy 77) cumplido; frente a la línea base de
  `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0): la cobertura no baja, contratos iguales,
  totales de ruff y mypy en 0. Sobre los tres archivos tocados: `ruff check` → `All checks passed!`; `mypy` →
  `Success: no issues found in 3 source files`. Coincide con lo que pegó el ejecutor.
- MF1 y MF2 re-ejecutados en la copia `git archive b5e1084` del scratchpad sobre `tests/test_domain_error_handler.py`:
  MF1 (`PackageNotBookableError` → `HTTP_400_BAD_REQUEST`) → `1 failed`
  `test_known_domain_errors_map_to_documented_status[exc10-409]`; MF2 (línea de `UnpaidReservationsCooldownError`
  borrada, cae a 500) → `1 failed` `[exc13-409]`. Los dos muertos, como la tabla del plan (`plan.md:390-391`).
- AGENTS: excepciones de dominio nuevas registradas en `_DOMAIN_ERROR_STATUS` en el mismo commit (§3); docstrings
  Google Style en inglés (§4); el test no usa mocks y afirma código HTTP y cuerpo JSON exacto (`{"detail": exc.detail}`)
  con centinelas en inglés, sin texto en español (§5); el fallback a 500 ya tiene su caso de borde
  (`test_unmapped_subtype_falls_back_to_internal_server_error`). No es la última fase, así que la "Verificación final"
  todavía no se ejecuta.

## Auditoría Fase G — 2026-12-12
**Veredicto Fase G: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia:
- Árbol: `git status --short` vacío al empezar y al terminar la auditoría (antes de escribir este bloque).
  `git log --oneline -2`: `55329dd docs(progress): record BE-70 Fase_G completion` ·
  `092e1f1 feat(audit): store an audit row with the writes it describes`.
- `progress.json`: JSON válido (`json.load` sin error); `Fase_G` `completed` con `092e1f1`, que existe
  (`git show --stat 092e1f1`); `current_target` pasa de `Fase_G` a `Fase_H`; `last_handoff` presente; `edit_rules`
  sin cambios (`git diff a992bee 55329dd -- docs/deuda/BE-70/progress.json`: solo esas tres claves).
- Mensaje del commit: `git show -s --format=%B 092e1f1` comparado con `diff` contra `plan.md:650-666` (sin la sangría):
  idéntico salvo la línea vacía final que añade `%B`.
- Archivos: `git show --stat 092e1f1` → los cinco de la fase (`app/models/audit.py`,
  `app/repositories/audit_repository.py`, `app/repositories/unit_of_work.py`, `app/services/audit_service.py`,
  `tests/test_unit_of_work.py`), `5 files changed, 171 insertions(+), 1 deletion(-)`; `55329dd` solo toca
  `handoff-Fase_G.md` y `progress.json`.
- Cambios exactos: el bloque del Anexo G (`plan.md:2408-2631`) y `git diff 092e1f1~1 092e1f1`, ambos sin las líneas
  `index`, son idénticos (`diff` sin salida); `git apply --reverse --check` del Anexo sobre HEAD, sin error. Están
  `UnitOfWork.commit()`/`rollback()`, `add_audit_log` sin `commit()`, `stage_transaction`, `SYSTEM_ACTOR = "system"` y
  el comentario de `performed_by` sin "administrator" (`app/models/audit.py:46-48`); `log_transaction` y
  `create_audit_log` sin cambios (B1).
- Tests (RED primero): reproducido en una copia `git archive 092e1f1` con los cuatro archivos de `app/` de
  `092e1f1~1` (sin `unit_of_work.py`) → `ERROR tests/test_unit_of_work.py` · `Interrupted: 1 error during collection`;
  con `--continue-on-collection-errors` → `1028 passed, 40 warnings, 1 error`. Lo que espera el plan
  (`plan.md:643-644`). Los cuatro tests existen y pasan: `tests/test_unit_of_work.py` → `4 passed in 0.09s`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `84 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 79 source files` · `Analyzed 61 files, 167 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente (…)` · `1032 passed, 40 warnings in 44.08s` ·
  `TOTAL 1290 10 198 6 98.92%` · `Compuerta superada.` Criterio de aceptación (`1032 passed`, 98,92 %, mypy 79)
  cumplido; frente a la línea base de `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0): la
  cobertura no baja, contratos iguales, totales de ruff y mypy en 0. Sobre los cinco archivos tocados: `ruff check` →
  `All checks passed!`; `mypy` → `Success: no issues found in 5 source files`. Coincide con lo que pegó el ejecutor.
- `grep -rn "\.commit(" app/repositories | wc -l` → `7`, como exige el criterio.
- MG1–MG3 re-ejecutados en la copia `git archive 092e1f1`, uno a uno y restaurando: MG1 (`audit_repository.py:29`,
  `self.db.add(audit_log)` → `pass`) → `1 failed, 1031 passed`, `test_a_staged_audit_row_is_stored_by_the_commit`;
  MG2 (`unit_of_work.py:30`, `rollback` → `pass`) → `1 failed, 1031 passed`,
  `test_a_staged_audit_row_is_gone_after_a_rollback`; MG3 (`unit_of_work.py:22`, `commit` → `pass`) → `1 failed,
  1031 passed`, `test_a_staged_audit_row_is_stored_by_the_commit`. Los tres muertos, como la tabla del plan
  (`plan.md:392-394`).
- AGENTS: `UnitOfWork` vive en `app/repositories` y no importa nada de capas superiores (import-linter 4 kept); los
  repositorios nuevos no deciden la transacción, la decide el servicio con la unidad de trabajo (ADR-0030, §3);
  docstrings Google Style en inglés (§4); los tests no usan mocks (sesión real de la suite), afirman filas completas,
  conteo y la `loc` del error de validación, sin texto en español (§5). No es la última fase, así que la
  "Verificación final" todavía no se ejecuta.

## Auditoría Fase H — 2026-12-12
**Veredicto Fase H: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia:
- Árbol: `git status --short` vacío al empezar y al terminar la auditoría (antes de escribir este bloque).
  `git log --oneline -2`: `e4b4986 docs(progress): record BE-70 Fase_H completion` ·
  `9ef117d feat(reservations): add the reservation repository, without commit`.
- `progress.json`: JSON válido (`json.load` sin error); `Fase_H` `completed` con `9ef117d`, que existe
  (`git show --stat 9ef117d`); `current_target` pasa de `Fase_H` a `Fase_I`; `last_handoff` presente; `edit_rules`
  sin cambios (`git show e4b4986 -- docs/deuda/BE-70/progress.json`: solo esas tres claves).
- Mensaje del commit: `git log -1 --format=%B 9ef117d` comparado con `diff` contra `plan.md:683-697` (sin la
  sangría): idéntico salvo la línea vacía final que añade `%B`.
- Archivos: `git show --stat 9ef117d` → solo `app/repositories/reservation_repository.py` (157) y
  `tests/test_reservation_repository.py` (277), `2 files changed, 434 insertions(+)`, los dos que nombra la fase;
  `e4b4986` solo toca `handoff-Fase_H.md` y `progress.json`.
- Cambios exactos: los blobs del commit (`git ls-tree 9ef117d`) son `e0bd775…` y `5128aad…`, los mismos hashes que
  las líneas `index 0000000..e0bd775` y `index 0000000..5128aad` del Anexo H (`plan.md:2636-3083`); además, el Anexo
  aplicado con `git apply` en un directorio aparte da ficheros iguales a los del commit (`diff --strip-trailing-cr`
  sin salida). Están `_holds_its_date(now)`, `add` (`flush`, sin `commit`), `expire_overdue` (`UPDATE … RETURNING`),
  `has_unpaid`, `holds_date`, `count_expired_unpaid` y `live_from` (con `selectinload(Reservation.user)`).
- Tests (RED primero): reproducido en un worktree temporal de `9ef117d` (fuera del repo, ya retirado) borrando
  `reservation_repository.py` → `tests/test_reservation_repository.py`: `1 error in 0.20s` (error de colección). Las
  `1032 passed` con `--continue-on-collection-errors` son la suite de la fase G (su compuerta: `1032 passed`), como
  espera el plan (`plan.md:676-677`). Los 16 tests existen y pasan: `16 passed in 0.36s`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `86 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 81 source files` · `Analyzed 62 files, 170 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1048 passed, 40 warnings in 45.27s` · `TOTAL 1320 10 198 6 98.95%` ·
  `Compuerta superada.` Criterio de aceptación (`1048 passed`, 98,95 %, mypy 81) cumplido; frente a la línea base de
  `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0) y a la fase G (98,92 %): la cobertura no
  baja, contratos iguales, totales de ruff y mypy en 0. Sobre los dos archivos tocados: `ruff check` →
  `All checks passed!`; `ruff format --check` → `2 files already formatted`; `mypy` → `Success: no issues found in 2
  source files`. Coincide con lo que pegó el ejecutor.
- `grep -rn "\.commit(" app/repositories | wc -l` → `7` (los de la fase G); `reservation_repository.py` → `0`.
- MH1–MH8 re-ejecutados en el worktree temporal, uno a uno y restaurando (reemplazo de texto único), con
  `pytest tests/test_reservation_repository.py`: MH1 (`_holds_its_date`, `>` → `>=`) → `2 failed`,
  `test_holds_date_sees_only_live_reservations[pending-ended-now]` y `test_live_from_…_with_their_tourist`; MH2
  (`expire_overdue`, `<=` → `<`) → `2 failed`, los dos tests de `expire_overdue`; MH3 (el barrido incluye
  `confirmed`) → `1 failed`, `test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else`; MH4
  (`has_unpaid` sin la hora) → `1 failed`, `test_has_unpaid_sees_only_a_payable_pending[pending-ended-now]`; MH5
  (`> since` → `>= since`) y MH6 (cuenta `confirmed`) → `1 failed` cada uno,
  `test_count_expired_unpaid_counts_the_ended_windows_of_the_last_hours`; MH7 (sin `selectinload`) y MH8
  (`>= first_day` → `>`) → `1 failed` cada uno, `test_live_from_…_with_their_tourist`. Los ocho muertos, con los
  tests y conteos de la tabla del plan (`plan.md:395-402`).
- AGENTS: el repositorio vive en `app/repositories`, solo importa SQLAlchemy y los modelos (import-linter 4 kept) y
  no decide la transacción: `add()`/`flush()`, nunca `commit()` (§3, A3, ADR-0030); no crea excepciones de dominio
  (el `IntegrityError` lo traduce el servicio de la fase I); docstrings Google Style en inglés (§4); los tests no usan
  mocks (sesión real de la suite), los usuarios salen de `persist_user`, afirman ids, estados, conteos, booleanos con
  `is` y la cédula del turista cargado tras `expunge_all()`, sin texto en español (§5). No es la última fase, así que
  la "Verificación final" todavía no se ejecuta.

## Auditoría Fase I — 2026-12-12
**Veredicto Fase I: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia:
- Árbol: `git status --short` vacío al empezar y al terminar la auditoría (antes de escribir este bloque).
  `git log --oneline -2`: `9d6e830 docs(progress): record BE-70 Fase_I completion` ·
  `c96c213 feat(reservations): book a package for a tourist in one transaction`.
- `progress.json`: JSON válido (`json.load` sin error); `Fase_I` `completed` con `c96c213`, que existe
  (`git show --stat c96c213`); `current_target` pasa de `Fase_I` a `Fase_J`; `last_handoff` presente; `edit_rules`
  sin cambios (`git show 9d6e830 -- docs/deuda/BE-70/progress.json`: solo esas tres claves).
- Mensaje del commit: `git log -1 --format=%B c96c213` comparado con `diff` contra el bloque de `plan.md:720-745`
  (sin la sangría): idéntico salvo la línea vacía final que añade `%B`.
- Archivos: `git show --stat c96c213` → solo `app/schemas/reservation.py` (52), `app/services/reservation_service.py`
  (164) y `tests/test_reservation_service.py` (506), `3 files changed, 722 insertions(+)`, los tres que nombra la
  fase; `9d6e830` solo toca `handoff-Fase_I.md` y `progress.json`.
- Cambios exactos: los blobs del commit (`git ls-tree -r c96c213`) son `18f3c8a…`, `c0e078c…` y `048288e…`, los
  mismos que las líneas `index 0000000..` del Anexo I (`plan.md:3090`, `3148`, `3318`); además, el Anexo
  (`plan.md:3088-3827`) pasa `git apply -R --check` contra el árbol y es idéntico a `git diff c96c213^ c96c213`
  (sin las líneas `index`). Están `ReservationCreate` (`service_id` con `gt=0`, `reservation_date`) y
  `ReservationResponse` sobre `BaseModel`, sin heredar de la entrada (A9), con `cedula` por
  `AliasPath("user", "cedula")` (P5); el orden de P4 (404 → 400 → 409 del paquete → 409 de la espera → barrido e
  inserción → su reserva sin pagar antes que la fecha); la transacción de P2 (`UnitOfWork`, `stage_transaction`,
  `rollback()` en el `except IntegrityError` y `raise` de lo que ningún índice explica); y P3 (b) de E1:
  `get_service_by_id(data.service_id)` sin `include_deleted` (`grep include_deleted` → 0), con el texto
  "Paquete no encontrado." del inexistente (`reservation_service.py:100-102`).
- Tests (RED primero): reproducido en un worktree temporal de `c96c213` (fuera del repo, ya retirado) borrando los
  dos archivos de `app/` → `tests/test_reservation_service.py`: `Interrupted: 1 error during collection`; con
  `--continue-on-collection-errors`: `1048 passed, 40 warnings, 1 error in 42.51s`, lo que espera el plan. Los 29
  tests existen y pasan (`29 passed` en la fase; 16 funciones).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `89 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 84 source files` · `Analyzed 64 files, 188 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1077 passed, 40 warnings in 35.87s` · `TOTAL 1387 10 212 6 99.00%` ·
  `Compuerta superada.` Criterio de aceptación (`1077 passed`, 99,00 %, mypy 84) cumplido; frente a la línea base de
  `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0) y a la fase H (98,95 %): la cobertura no
  baja, contratos iguales, totales de ruff y mypy en 0. Sobre los tres archivos tocados: `ruff check` →
  `All checks passed!`; `ruff format --check` → `3 files already formatted`; `mypy` → `Success: no issues found in 3
  source files`. Coincide con lo que pegó el ejecutor.
- Mutantes re-ejecutados en el worktree temporal, uno a uno y restaurando (reemplazo de texto único), con
  `pytest tests/test_reservation_service.py`: MI3 → `2 failed`, MI5 → `5 failed`, MI6 → `1 failed`, MI9 →
  `1 failed`, MI14 → `1 failed`, MI16 → `1 failed`, MI17 → `3 failed`, MI18 → `1 failed`; los ocho muertos, con los
  conteos de la tabla del plan y del handoff. El resto (MI1, MI2, MI4, MI7, MI8, MI10–MI13, MI15) no se re-ejecutó.
- `rollback(` en `app/` → 3 líneas (punto 14 de la Verificación final); las cuatro excepciones que lanza el servicio
  están registradas como 409 en `_DOMAIN_ERROR_STATUS` (`app/main.py:141-144`, fase F).
- AGENTS: el servicio no importa FastAPI ni Starlette (import-linter 4 kept); devuelve la entidad, no un `dict` de
  respuesta (ADR-0024); los textos en español solo van en el `detail` de las excepciones de dominio (ADR-0003); el
  `commit()` lo decide la unidad de trabajo del servicio, no un repositorio (ADR-0030); docstrings Google Style en
  inglés (§4). Los tests no usan mocks: sesión real de la suite, usuarios de `persist_user`, el reloj fijado con
  `monkeypatch` de `availability_rules.utc_now`, la auditoría que falla con `DROP TABLE audit_logs` y un disparador
  de SQLite para el rechazo sin índice; afirman tipos de excepción, estados, filas de auditoría y el JSON del DTO, sin
  texto en español (§5). No es la última fase, así que la "Verificación final" todavía no se ejecuta.

## Auditoría Fase J — 2026-12-12
**Veredicto Fase J: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia:
- Árbol: `git status --short` vacío al empezar y al terminar la auditoría (antes de escribir este bloque).
  `git log --oneline -2`: `d7b7dfb docs(progress): record BE-70 Fase_J completion` ·
  `77e8337 feat(reservations): add POST /reservas/ for tourist accounts only`.
- `progress.json`: JSON válido (`json.load` sin error); `Fase_J` `completed` con `77e8337`, que existe
  (`git show --stat 77e8337`); `current_target` pasa de `Fase_J` a `Fase_K`; `last_handoff` presente; `edit_rules`
  sin cambios (`git show d7b7dfb -- docs/deuda/BE-70/progress.json`: solo esas tres claves).
- Mensaje del commit: `git log -1 --format=%B 77e8337` comparado con `diff` contra el bloque de `plan.md:766-786`
  (sin la sangría): idéntico salvo la línea vacía final que añade `%B`.
- Archivos: `git show --stat 77e8337` → `app/api/dependencies.py` (55), `app/api/routers/reservation.py` (32, nuevo),
  `app/main.py` (5), `tests/test_reservations.py` (291, nuevo), `tests/test_route_guards.py` (54);
  `5 files changed, 432 insertions(+), 5 deletions(-)`, los cinco que nombra la fase; `d7b7dfb` solo toca
  `handoff-Fase_J.md` y `progress.json`.
- Cambios exactos: las líneas `+`/`-` del bloque `~~~~diff` del Anexo J (`plan.md:3833-4390`) y las de
  `git diff 77e8337^ 77e8337`, extraídas y comparadas con `diff`: idénticas (437 y 437). Presentes
  `get_current_tourist_user` y `TouristDep`, `get_reservation_service` (una sesión para los tres repositorios y la
  `UnitOfWork`, `Settings` por `Depends(get_settings)`), el router, `include_router(..., prefix="/reservas")` y
  `service_id` y `reservation_date` en `field_dict`.
- Tests (RED primero): reproducido en un worktree temporal de `77e8337` (fuera del repo, ya retirado) con
  `app/api/dependencies.py` y `app/main.py` devueltos a `77e8337^` y sin `app/api/routers/reservation.py` →
  `25 failed, 1078 passed, 40 warnings in 47.71s`, lo que espera el plan; fallan los 19 casos de
  `test_reservations.py` que no esperan 404 y los 6 de `test_route_guards.py` que lista el handoff. Los tests
  exigidos existen (inventario con `"tourist"`, `TOURIST_ROUTES`, `_TOURIST_PAST_TOURIST_GUARD`, admin y
  superadmin → 403, turista → 422 con cuerpo vacío; HTTP: 201 exacto, plazo desde `Settings`, verificado y sin
  verificar, 11 rechazos, papelera frente a id inexistente, 4 casos 422 y el OpenAPI) y pasan en la compuerta.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `91 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 86 source files` · `Analyzed 65 files, 197 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1103 passed, 45 warnings in 49.17s` · `TOTAL 1407 10 214 6 99.01%` ·
  `Compuerta superada.` Criterio de aceptación (`1103 passed`, 99,01 %, mypy 86, `45 warnings`) cumplido; frente a la
  línea base de `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0) y a la fase I (99,00 %): la
  cobertura no baja, contratos iguales, totales de ruff y mypy en 0. Sobre los cinco archivos tocados: `ruff check` →
  `All checks passed!`; `mypy` → `Success: no issues found in 5 source files`. Coincide con lo que pegó el ejecutor.
- Mutantes re-ejecutados en el worktree temporal, uno a uno y restaurando (reemplazo de texto único), con
  `pytest tests/test_route_guards.py tests/test_reservations.py`: MJ1 (`if False:` en el guard) → `2 failed`;
  MJ3 (`get_settings()` en vez de los `Settings` inyectados) → `1 failed`; MJ6 (`include_deleted=True` y un
  `NotFoundError` con otro texto para la papelera) → `1 failed`,
  `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist`. Los tres muertos, con los conteos del
  handoff. MJ2 no se re-ejecutó; MJ5 vivo está declarado en el criterio de aceptación.
- Verificación final, puntos que esta fase completa: `grep -c "include_router" app/main.py` → 4 (punto 4);
  `grep -c "^async def get_current\|Dep = Annotated" app/api/dependencies.py` → 8 (punto 6);
  `grep -c "Literal\[\|_TOURIST_PAST" tests/test_route_guards.py` → 5 (punto 7). No es la última fase, así que la
  "Verificación final" completa todavía no se ejecuta.
- AGENTS: el router solo orquesta y declara `response_model=ReservationResponse` (§3, ADR-0024); la regla de rol vive
  en un guard de `app/api/dependencies.py`, no en el servicio (ADR-0012), y su 403 llega antes de validar el cuerpo
  (lo prueba el caso admin/superadmin con cuerpo vacío); la ruta nueva está en `PROTECTED_ROUTES` con su código en
  `_TOURIST_PAST_TOURIST_GUARD` (ADR-0012, punto 4); ninguna excepción de dominio nueva en esta fase; la configuración
  llega por `Depends(get_settings)` (ADR-0013). Los tests no usan mocks; usuarios y tokens de `persist_user` y
  `make_auth_headers`; afirman códigos, claves y tipos, sin texto en español (§5).
- Paso P2 de David (después del commit de J): no corrido ni anotado en la bitácora a la fecha de esta auditoría; no
  es trabajo del ejecutor ni condición de esta fase.

## Auditoría Fase K — 2026-12-12
**Veredicto Fase K: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia:

- Árbol y git: `git status --short` vacío; `git log --oneline -15` muestra `b4ae22f` (fase) y `e1c7794` (handoff y
  `progress.json`) sobre `ea9a5cf`; `git log -1 --format=%P b4ae22f` → `ea9a5cf`. `e1c7794` toca solo
  `docs/deuda/BE-70/handoff-Fase_K.md` y `docs/deuda/BE-70/progress.json`.
- `progress.json`: `Fase_K` `completed` con `commit: "b4ae22f"` (`git show --stat b4ae22f` lo confirma: 5 archivos,
  261+/31-); `current_target` = `Fase_L`; `last_handoff` presente y apunta a `handoff-Fase_K.md`; `edit_rules` y
  `allowed_statuses` intactos; las fases A a J conservan sus hashes.
- Mensaje de commit: `git show -s --format=%B b4ae22f` es literal el de `plan.md:805-821`, trailer incluido; sin `!`,
  como decide E1 (P6 a).
- Archivos: los cinco que nombra la fase (`app/api/routers/service.py`, `app/schemas/service.py`,
  `app/services/reservation_service.py`, `tests/test_package_availability.py`, `tests/test_services.py`); ninguno más.
- Cambios exactos: el Anexo K (`plan.md:4396-4825`, 430 líneas) aplicado con `git apply --cached` sobre un índice
  temporal leído de `ea9a5cf` da el árbol `03bcdc8`; `git diff 03bcdc8 b4ae22f` → vacío. El commit es el Anexo, byte
  a byte, sin retoques.
- RED re-ejecutado en una copia exportada de `ea9a5cf` (`git archive`, fuera del repo) con
  `git apply --include="tests/*"`: `10 failed, 1101 passed, 45 warnings` (esperado `10 failed, 1101 passed`). Caen
  los 8 casos nuevos más el reescrito de `test_package_availability.py` (A10) y
  `test_services.py::test_be19_update_with_only_the_old_key_changes_nothing` (`UPDATE_RESPONSE_KEYS`). GREEN en la
  misma copia: `1111 passed, 45 warnings`.
- Mutantes re-ejecutados en esa copia, uno a uno y restaurando: MK1 (`if True or not availability_rules.offers_day(`)
  → `2 failed, 1109 passed` (`test_shortening_a_window_tells_which_reservations_it_left_outside`,
  `test_switching_to_always_leaves_no_reservation_outside`); MK2 (`colombia_today().replace(year=2000)` en
  `live_from`) → `1 failed, 1110 passed`
  (`test_a_reservation_that_holds_no_date_ahead_of_this_package_is_not_listed[a-day-before-today]`). Los dos muertos,
  con los tests que nombra `plan.md:426-427`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `91 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `TOTAL 1422 10 214 6 99.02%` · `1111 passed, 45 warnings in 48.59s` ·
  `Compuerta superada.` Criterio de aceptación (`1111 passed`, 99,02 %, mypy 86) cumplido; frente a la línea base de
  `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0) y a la fase J (99,01 %): la cobertura sube,
  contratos iguales, totales de ruff y mypy en 0. Sobre los archivos tocados: `ruff check` de los cinco →
  `All checks passed!`; `mypy` de los tres de `app/` → `Success: no issues found in 3 source files`. Coincide con lo
  que pegó el ejecutor.
- AGENTS: el router arma la respuesta y declara `response_model=ServiceUpdateResponse` (ADR-0024); el servicio
  devuelve entidades (`list[Reservation]`), no escribe y no importa FastAPI; `ServiceUpdateResponse` hereda de
  `ServiceDetailResponse`, otro DTO de salida, no de uno de entrada (A9); `ReservationLeftOutside` es de solo salida.
  Ninguna excepción de dominio ni ruta nueva en esta fase (la ruta `PUT /servicios/{id}` ya está en el inventario).
  Los tests no usan mocks, siembran usuarios con `persist_user` y afirman códigos, claves exactas, la lista y el estado
  de las reservas, sin texto en español (§5).
- Fuera de alcance respetado: `desactivar`, la papelera (B7) y lo que hace ASOPRADO con las reservas (BE-71) no se
  tocan.
- No es la última fase (queda L), así que la "Verificación final" completa no se ejecuta todavía.
- Paso P3 de David (después del commit de K): no corrido ni anotado a la fecha de esta auditoría; no es trabajo del
  ejecutor ni condición de esta fase. P2 está anotado en `docs/bitacora/2026-12-12.md` (`ea9a5cf`).

## Auditoría Fase L — 2026-12-12
**Veredicto Fase L: PASS (0 bloqueantes, 0 opcionales).**

Ningún hallazgo. Evidencia de lo comprobado (contexto fresco; el relato del handoff no cuenta como evidencia):

- Árbol: `git status --short` vacío al empezar y al terminar la auditoría (antes de escribir este bloque). HEAD
  `06a93d4`; `git diff --name-only e64b52e..HEAD` → `README.es.md`, `README.md`, `docs/deuda/BE-70/handoff-Fase_L.md`,
  `docs/deuda/BE-70/progress.json`.
- `progress.json`: JSON válido; `Fase_L` `completed` con commit `1c69b94` (`git show --stat 1c69b94` lo confirma:
  `README.es.md | 13`, `README.md | 13`, `2 files changed, 26 insertions(+)`); `current_target` pasa de `"Fase_L"` a
  `null` (última fase); `last_handoff` presente y apunta a `handoff-Fase_L.md`; `edit_rules` y `allowed_statuses`
  sin cambios (`git show 06a93d4 -- docs/deuda/BE-70/progress.json`: solo cambian `current_target`, `Fase_L` y
  `last_handoff`).
- Commit `1c69b94` contra la fase L (`plan.md:824-843`): el mensaje es idéntico byte a byte al del plan (diff del
  bloque del plan contra `git log -1 --format=%B 1c69b94` → sin diferencias, trailer `Co-Authored-By` incluido).
  Archivos tocados = los dos de la fase. El diff es el Anexo L (`plan.md:4828-4879`) sin retoques: las líneas
  añadidas coinciden una a una y los hashes de blob del commit son los que dicta el Anexo (`index 8106da7..a00499c`
  en `README.es.md`, `index 1e826d0..63935ab` en `README.md`).
- Cambios exactos presentes: en cada README, la viñeta de `POST /reservas/` (solo turistas, admin y superadmin →
  403), el cuerpo de ejemplo (`service_id`, `reservation_date`) y el párrafo con la respuesta 201, el 400 de la
  fecha, el 404 de la papelera (E1, P3 b) y los 409 (ADR-0029), y la clave `reservations_left_outside` del `PUT`.
  Contrastado con el código: `status_code=status.HTTP_201_CREATED` y `TouristDep` en
  `app/api/routers/reservation.py:13-16`; `NotFoundError(detail="Paquete no encontrado.")` en
  `app/services/reservation_service.py:103`; los cuatro errores de reserva a `HTTP_409_CONFLICT` en
  `_DOMAIN_ERROR_STATUS` (`app/main.py`); los tres ajustes en `.env.example:59-63` y `app/core/config.py:56-60`;
  `service_id`/`reservation_date` en `app/schemas/reservation.py:22-23`; `reservations_left_outside` en
  `app/schemas/service.py:225`; "antelación (1 día)": `min_lead_days` con `server_default="1"`
  (`app/models/service.py:71`) y ningún schema la expone, así que todo paquete creado por la API tiene 1 día.
  Ningún texto dice la duración del plazo (B3): el README nombra el ajuste, no los 30 minutos.
- Tests: la fase dice "no aplica". Comprobación exigida: `grep -c "/reservas/" README.md README.es.md` →
  `README.md:2`, `README.es.md:2`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `91 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `TOTAL 1422 10 214 6 99.02%` ·
  `1111 passed, 45 warnings in 44.06s` · `Compuerta superada.` Criterio de aceptación (`1111 passed`, sin cambios)
  cumplido. Frente a la línea base de `verificacion.md:209-216` (992 passed, 98,89 %, 4 kept, ruff 0, mypy 0): la
  cobertura sube, contratos iguales, totales de ruff y mypy en 0. La fase no toca ningún `.py`: no hay `ruff`/`mypy`
  por archivo. Coincide con lo que pegó el ejecutor.
- Verificación final (`plan.md:1085-1142`), ejecutada en Git Bash desde la raíz, por ser L la última fase:
  `1 217` · `2 6` · `3` → `app/models/reservation.py:38:class Reservation(Base):` y
  `app/services/reservation_service.py:129:        reservation = Reservation(` · `4 4` · `5 16 5` · `6 8` · `7 5` ·
  `8 9` · `9 16` · `10 14 14 5` · `11 13` · `12 2` · `13 7 1` · `14 3` · `15 25` · `16 0` · `17 2` · `18 2 3 0` ·
  `19 13` y cabeza `['b70a4c1e2d93']` · `20 9` · `21 3` y `<fecha>` 0 en `0002`, `0028`, `0029` y `0030` ·
  `22 README.md:2 README.es.md:2` · `23 37` · `24` la compuerta de arriba · `25 0`. Las 25 coinciden con lo esperado.
  La cabeza del 19 se midió con `ScriptDirectory.from_config(Config('alembic.ini')).get_heads()` (no ejecuta
  `env.py` ni lee `.env`), equivalente a `alembic heads`.
- AGENTS: la fase solo toca documentación; no añade rutas, excepciones, modelos ni tests. Fuera de alcance respetado:
  sin notas de versión (PR `chore(release)`, ADR-0025).
- Pasos de David contra PostgreSQL: P0, P1, P2 y P3 corridos con su salida literal en `docs/bitacora/2026-12-12.md`
  (P3 en `e64b52e`); la fase L no tiene paso propio. Queda el cierre del ítem (R7) para la sesión de cierre y la
  viñeta de AGENTS §3 (R1), que commitea David.
