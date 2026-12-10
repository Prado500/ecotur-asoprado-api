# Gaps — BE-73

## Auditoría Fase A — 2026-12-07
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío; HEAD `16889a3` (progress + handoff) sobre `d557df5` (fase) sobre `9361693`
  (aprobación con E0).
- `progress.json`: `Fase_A` `completed` con `d557df5` (`git show --stat d557df5` lo confirma: 2 archivos, 153+/1-);
  `current_target` `Fase_B`; `last_handoff` presente; `edit_rules` y `allowed_statuses` iguales que en `9361693`
  (`git show 9361693:docs/deuda/BE-73/progress.json | diff - …` solo difiere en `current_target`, `Fase_A` y
  `last_handoff`).
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una corrida, sin
  `DLL load failed`): `79 files already formatted` · `All checks passed!` · `Success: no issues found in 74 source
  files` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `TOTAL 1154 10 160 6 98.78%` ·
  `912 passed, 30 warnings in 39.10s`. Igual que la línea base de `verificacion.md` (líneas 139–144) y que el handoff.
  La fase no toca `.py`: ruff/mypy por archivo no aplica.
- Mensaje de commit: `git log -1 --format=%B d557df5` idéntico a `plan.md:394-410` (diff vacío).
- Archivos: `git diff 9361693 d557df5 --name-only` → solo los dos ADR de "Archivos (2)" de la fase.
- Cambios exactos: `sed -n '908,1058p' plan.md | sed 's/<fecha>/7 dic 2026/'` contra ADR-0027 → diff vacío (Anexo A
  literal, fecha de E0.1). ADR-0026: un solo hunk, la línea 3 sustituida por `plan.md:1070-1071` con `7 dic 2026`
  (diff vacío); nada más cambia.
- Criterio de aceptación: `grep -c "<fecha>" docs/adr/0027-*.md docs/adr/0026-*.md` → `0` y `0`.
- Tests: la fase no los exige (documentación). Verificación final: no aplica (no es la última fase).
- Fuera de alcance respetado: AGENTS.md, CONTEXT, PLAN y backlog sin tocar (R2 sigue en Residuales del plan).

## Auditoría Fase B — 2026-12-07
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío; HEAD `d7572cf` (progress + handoff) sobre `baa0f7f` (fase) sobre `9c0e4bf`
  (auditoría de A). `git diff baa0f7f d7572cf --name-only` → solo `handoff-Fase_B.md` y `progress.json`.
- `progress.json`: `Fase_B` `completed` con `baa0f7f` (`git show --stat baa0f7f` lo confirma: 4 archivos, 205+/28-);
  `current_target` `Fase_C`; `last_handoff` presente; `edit_rules` y `allowed_statuses` intactos
  (`git show 9c0e4bf:docs/deuda/BE-73/progress.json | diff - …` solo difiere en `current_target`, `Fase_B` y
  `last_handoff`).
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una corrida, sin
  `DLL load failed`): `79 files already formatted` · `All checks passed!` · `Success: no issues found in 74 source
  files` · `Analyzed 58 files, 158 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `TOTAL 1155 10 160 6 98.78%` · `921 passed, 30 warnings in 37.71s` · `Compuerta superada.` Frente a la línea base
  (`verificacion.md:139-142`: 912 passed, 98.78 %, 4 kept, ruff 0, mypy 0): cobertura igual, contratos iguales, +9
  tests; coincide con el criterio de aceptación (`plan.md:424`: 921 passed, ≥ 98,78 %, mypy 74) y con el handoff.
- Archivos tocados: `ruff check` → `All checks passed!`; `ruff format --check` → `4 files already formatted`;
  `mypy` → `Success: no issues found in 4 source files`.
- Mensaje de commit: `git log -1 --format=%B baa0f7f` idéntico a `plan.md:428-449` (diff vacío).
- Archivos: `git diff 9c0e4bf baa0f7f --name-only` → los cuatro de "Archivos (4)" de la fase, ninguno más.
- Cambios exactos: el diff del commit es el Anexo B literal (`diff` de `plan.md:1082-1440` contra
  `git diff baa0f7f~1 baa0f7f`, sin las líneas `index`, vacío; `git apply --check -R` del Anexo sobre HEAD pasa).
  Relación con `cascade="all, delete-orphan"`, `order_by` por `start_date`, sin `back_populates`, anotada
  `Mapped[list[ServiceAvailabilityWindow]]`; `selectinload` en los seis métodos de la Regla de alcance.
- Tests: los 9 nuevos existen (`tests/test_service_repository.py:143-243`) y pasan (`pytest -q` de los dos archivos de
  la fase → `28 passed`); sin dobles ni texto en español.
- Mutantes MB1–MB8, repetidos por el auditor con `pytest -q` **completo** (el ejecutor usó solo los dos archivos de la
  fase), cada uno en su copia `git archive baa0f7f` del scratchpad (sonda sin mutar: `921 passed`): MB1, MB2, MB4,
  MB5, MB7, MB8 → `1 failed, 920 passed`; MB3 → `3 failed, 918 passed`; MB6 → `2 failed, 919 passed`. Todos muertos,
  con las cifras del Análisis, punto 8.
- "Antes de empezar": P0 en `docs/bitacora/2026-12-07.md:370-384` (las cuatro salidas coinciden), como dice E0.3.
  P1 (después de B, antes de C) es un paso de David, pendiente; el handoff lo deja dicho. No es de la fase.
- AGENTS §3/§4: estilo 2.0 sin `nullable=`, docstrings en inglés, repositorio sin decidir transacciones nuevas
  (los `commit()` existentes son A3, fuera de alcance). Sin excepción nueva, sin ruta nueva, sin migración.
- Verificación final: no aplica (no es la última fase).

## Auditoría Fase C — 2026-12-10
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío; HEAD `e1ca28b` (progress + handoff) sobre `0747547` (fase) sobre `d1aca42`
  (bitácora del 10 dic con el paso P1 de David). `git diff 0747547 e1ca28b --name-only` → solo `handoff-Fase_C.md` y
  `progress.json`.
- `progress.json`: `Fase_C` `completed` con `0747547` (`git show --stat 0747547` lo confirma: 2 archivos, 258+);
  `current_target` `Fase_D`; `last_handoff` presente; `edit_rules` y `allowed_statuses` intactos
  (`git show d1aca42:docs/deuda/BE-73/progress.json | diff - …` solo difiere en `current_target`, `Fase_C` y
  `last_handoff`).
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una corrida, sin
  `DLL load failed`): `81 files already formatted` · `All checks passed!` · `Success: no issues found in 76 source
  files` · `Analyzed 59 files, 162 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `TOTAL 1196 10 180 6 98.84%` · `943 passed, 30 warnings in 36.76s` · `Compuerta superada.` Frente a la línea base
  (`verificacion.md:139-144`: 912 passed, 98.78 %, 4 kept, ruff 0, mypy 0): cobertura sube, contratos iguales;
  coincide con el criterio de aceptación (`plan.md:459-460`: 943 passed, ≥ 98,78 % (medido 98,84 %), mypy 76,
  `4 kept`) y con el handoff.
- Archivos tocados: `ruff check` → `All checks passed!`; `ruff format --check` → `2 files already formatted`;
  `mypy` → `Success: no issues found in 2 source files`. `pytest --cov=app.services.availability_rules --cov-branch`
  → `availability_rules.py 41 0 20 0 100.00%`, `22 passed`.
- Mensaje de commit: `git log -1 --format=%B 0747547` idéntico al bloque de `plan.md:469-481` (diff solo en el salto
  de línea final que añade `%B`).
- Archivos: `git diff d1aca42 0747547 --name-only` → los dos de "Archivos (2)" de la fase, ninguno más.
- Cambios exactos: el diff del commit es el Anexo C byte a byte, líneas `index` incluidas (`diff` de
  `plan.md:1446-1715` contra `git diff 0747547~1 0747547`, vacío; `git apply --check -R` del Anexo sobre HEAD pasa).
  Contiene `COLOMBIA_TZ`, `OFFER_HORIZON_DAYS = 365`, `type Span`, `utc_now`, `colombia_today`, `check_availability`,
  `_merged` y `_opens_a_day_outside`.
- Tests: los 22 existen (`pytest --collect-only` → `22 tests collected`) y pasan. RED reproducido por el auditor en una
  copia `git archive 0747547` sin el módulo: `ImportError: cannot import name 'availability_rules'` ·
  `Interrupted: 1 error during collection`, como dice el plan. Sin dobles (el reloj se fija con `monkeypatch` en
  `availability_rules.utc_now`), sin `match=` ni aserciones sobre texto en español.
- Mutantes MC1–MC12, repetidos por el auditor, cada uno sobre la copia `git archive 0747547` del scratchpad (sonda sin
  mutar: `22 passed`), con `pytest -q tests/test_availability_rules.py` (`grep -rln availability_rules app tests
  scripts` → solo ese test lo importa): MC1 `2 failed`; MC2, MC3, MC4, MC6, MC7, MC8, MC10, MC11, MC12 `1 failed`;
  MC5 `6 failed`; MC9 `3 failed`. Todos muertos, con las cifras y los tests de la tabla del Análisis
  (`plan.md:310-321`).
- AGENTS §3/§4: módulo de servicio sin FastAPI ni Starlette; lanza `BusinessRuleViolationError`, ya registrada en
  `_DOMAIN_ERROR_STATUS` (`app/main.py:128`, 400); sin excepción, ruta, modelo ni variable de entorno nuevos; docstrings
  Google Style en inglés; los textos en español son solo `detail` para el usuario final.
- "Antes de empezar": el paso P1 de David (después de B, antes de C) está en `docs/bitacora/2026-12-10.md:41`
  (commit `d1aca42`).
- Fuera de alcance respetado: nada llama todavía al módulo (D, E); `colombia_today` no se movió (R4).
- Verificación final: no aplica (no es la última fase).

## Auditoría Fase D — 2026-12-10
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío; HEAD `8095f4f` (progress + handoff) sobre `c575ec3` (fase) sobre `d5d3ee2`
  (auditoría de C). `git diff c575ec3 8095f4f --name-only` → solo `handoff-Fase_D.md` y `progress.json`.
- `progress.json`: `Fase_D` `completed` con `c575ec3` (`git show --stat c575ec3` lo confirma: 5 archivos, 432+/14-);
  `current_target` `Fase_E`; `last_handoff` presente; `edit_rules` y `allowed_statuses` intactos
  (`git show d5d3ee2:docs/deuda/BE-73/progress.json | diff - …` solo difiere en `current_target`, `Fase_D` y
  `last_handoff`).
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una corrida, sin
  `DLL load failed`): `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source
  files` · `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `TOTAL 1227 10 184 6 98.87%` · `962 passed, 37 warnings in 37.94s` · `Compuerta superada.` Frente a la línea base
  (`verificacion.md:139-146`: 912 passed, 98.78 %, 4 kept, ruff 0, mypy 0): cobertura sube, contratos iguales;
  coincide con el criterio de aceptación (`plan.md:493`: 962 passed, ≥ 98,84 % (medido 98,87 %), mypy 77) y con el
  handoff. Los 7 avisos nuevos son los `StarletteDeprecationWarning` de los 422 nuevos `(backlog S5)`, como dice
  `plan.md:49`.
- Archivos tocados: `ruff check` → `All checks passed!`; `ruff format --check` → `5 files already formatted`;
  `mypy` → `Success: no issues found in 5 source files`.
- Mensaje de commit: `git log -1 --format=%B c575ec3` idéntico al bloque de `plan.md:498-525` (diff solo en el salto
  de línea final que añade `%B`); lleva `!` y `BREAKING CHANGE` (ADR-0025).
- Archivos: `git diff d5d3ee2 c575ec3 --name-only` → los cinco de "Archivos (5)" de la fase, ninguno más.
- Cambios exactos: el diff del commit es el Anexo D byte a byte, líneas `index` incluidas (`diff` de
  `plan.md:1721-2330` contra `git diff c575ec3~1 c575ec3`, vacío; `git apply --check -R` del Anexo sobre HEAD pasa).
  Contiene `MAX_AVAILABILITY_WINDOWS = 366`, `AvailabilityWindow` sin validadores, `_sorted_without_overlap`, los dos
  campos de `ServiceCreate` (modo con `Field(...)`), las dos claves en `ServiceListResponse` y `ServiceDetailResponse`,
  y en el servicio `_spans`, `_window_rows`, `_audited_windows`, la comprobación antes del CDN, la exclusión en
  `model_dump` y la fila `CREATE` con las franjas.
- Tests: `tests/test_package_availability.py` → `19 tests collected`, todos pasan. RED reproducido por el auditor en
  una copia `git archive c575ec3` con `app/schemas/service.py` y `app/services/tourist_services_service.py` de
  `c575ec3~1`: `28 failed, 934 passed, 30 warnings`, como `plan.md:492`.
- Mutantes MD1–MD14, repetidos por el auditor con `pytest -q` **completo**, cada uno en su copia `git archive c575ec3`
  del scratchpad (control sin mutar: `962 passed, 37 warnings`): MD1 `5 failed`, MD2 `3`, MD3 `3`, MD4 `1`, MD5 `2`,
  MD6 `1`, MD7 `7`, MD8 `5`, MD9 `5`, MD10 `1`, MD11 `5`, MD12 `1`, MD13 `8`, MD14 `8`. Todos muertos, con las cifras
  y los tests de la tabla del Análisis (`plan.md:322-335`).
- AGENTS §3/§5: los DTO de salida heredan de `BaseModel`, no de los de entrada (A9); `AvailabilityWindow` sin
  validadores. Sin excepción nueva (`BusinessRuleViolationError` ya registrada); `app/main.py` y
  `app/core/exceptions.py` sin cambios en el commit. El único doble es `create_autospec(AzureStorageClient,
  instance=True)`; el reloj se fija con `monkeypatch` en `availability_rules.utc_now`; usuarios con `persist_user` y
  `make_auth_headers`; ninguna aserción sobre texto en español. Servicio sin FastAPI ni Starlette (contratos KEPT).
- Fuera de alcance respetado: `field_dict` y la edición quedan para E; README para F; versión sin tocar.
- Verificación final: no aplica (no es la última fase).

## Auditoría Fase E — 2026-12-10
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío; HEAD `11040e3` (progress + handoff) sobre `79c4a29` (fase) sobre `58e6532`
  (auditoría de D). `git diff 58e6532 11040e3 --name-only` → los cinco archivos de la fase, `handoff-Fase_E.md` y
  `progress.json`, nada más.
- `progress.json`: JSON válido; `Fase_E` `completed` con `79c4a29` (`git show --stat 79c4a29` lo confirma: 5 archivos,
  536+/8-); `current_target` `Fase_F`; `last_handoff` presente (anota el paso P2 de David pendiente antes de F, como
  `plan.md:547`); `edit_rules` y `allowed_statuses` intactos (`git show 11040e3` solo cambia `current_target`, `Fase_E`
  y `last_handoff`).
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una corrida, sin
  `DLL load failed`): `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source
  files` · `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `TOTAL 1247 10 192 6 98.89%` · `992 passed, 40 warnings in 39.24s` · `Compuerta superada.` Frente a la línea base
  (`verificacion.md:139-146`: 912 passed, 98.78 %, 4 kept, ruff 0, mypy 0): cobertura sube, contratos iguales;
  coincide con el criterio de aceptación (`plan.md:543`: 992 passed, ≥ 98,87 % (medido 98,89 %), mypy 77) y con el
  handoff. Sin cubrir en el servicio: líneas 76 y 352, los dos `raise` de más de 10 imágenes, ya fuera en la base. Los
  3 avisos nuevos son `StarletteDeprecationWarning` de los 422 nuevos `(backlog S5)`.
- Archivos tocados: `ruff check` (los 5) → `All checks passed!`; `ruff format --check` → `5 files already formatted`;
  `mypy` (los 3 de `app/`) → `Success: no issues found in 3 source files`.
- Mensaje de commit: `git log -1 --format=%B 79c4a29` idéntico al bloque de `plan.md:550-589`; lleva `!` y
  `BREAKING CHANGE` (ADR-0025).
- Archivos: `git show --stat 79c4a29` → los cinco de "Archivos (5)" de la fase (`plan.md:529-530`), ninguno más.
- Cambios exactos: el commit es el Anexo E byte a byte. El auditor aplicó `plan.md:2336-3043` con `git apply --cached`
  sobre un índice temporal con el árbol de `79c4a29^`: `git write-tree` → `2d11789`, igual a
  `git rev-parse 79c4a29^{tree}`; `git diff --stat` entre los dos, vacío. Contiene los dos campos de `ServiceUpdate`
  con `NoExplicitNull` y `sort_windows`; en `update_package_details`, el modo y las franjas finales (solo nombrar
  `always` vacía la lista, P12 b), `check_availability` antes de `setattr` y del CDN en toda petición (P6 b), la
  exclusión en `model_dump`, el reemplazo y la auditoría `old`/`new` solo si la lista cambia; en
  `toggle_package_status`, la comprobación al activar antes de cambiar nada y ninguna al desactivar (P11 b); las cuatro
  entradas de `field_dict`; las dos semillas de `tests/test_services.py` en `always`.
- Tests: `tests/test_package_availability.py` → `49 tests collected` (19 de D + 30 nuevos; 962 → 992 en total), todos
  pasan (`133 passed` con `tests/test_services.py`). RED reproducido por el auditor en una copia `git archive 58e6532`
  del scratchpad con `git apply --include="tests/*"` del Anexo: `25 failed, 967 passed, 37 warnings`, como
  `plan.md:539-541`.
- Mutantes ME1–ME20, repetidos por el auditor con `pytest -q` **completo**, cada uno en su copia `git archive HEAD` del
  scratchpad: ME1 `6 failed`, ME2 `2`, ME3 `4`, ME4 `18`, ME5 `1`, ME6 `2`, ME7 `2`, ME8 `8`, ME9 `7`, ME10 `6`,
  ME11 `8`, ME12 `7`, ME14 `1`, ME15 `3`, ME16 `2`, ME17 `1`, ME18 `3`, ME19 `1`, ME20 `2`: muertos, con las cifras y
  los tests de la tabla del Análisis (`plan.md:336-355`). ME13 vivo (`992 passed`), declarado en el plan: solo cambia
  un texto en español del 422. El ejecutor no los repitió (lo dice su handoff); el auditor sí.
- AGENTS §3/§5: sin excepción nueva (`BusinessRuleViolationError` ya registrada; `app/core/exceptions.py` sin cambios);
  sin ruta nueva ni cambio de router; el servicio no importa FastAPI ni Starlette (contratos KEPT); `ServiceUpdate`
  sigue sin herencia de un DTO de salida. Los tests nuevos no crean dobles propios (el de almacenamiento es el
  `create_autospec` de D), usan `persist_user` y `make_auth_headers` y afirman sobre códigos y claves (`{"detail"}`,
  `raw_field`), nunca sobre texto en español.
- Fuera de alcance respetado: README para F; `desactivar`, papelera y `recuperar` sin comprobación; versión sin tocar.
- Verificación final: no aplica (no es la última fase; `Fase_F` pendiente). Antes de F, el paso P2 de David contra
  PostgreSQL (`plan.md:547`).

## Auditoría Fase F — 2026-12-10
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío; HEAD `bcadc06` (progress + handoff) sobre `a430eff` (fase) sobre `417dfd5`
  (bitácora del 10 dic con C, D, E y el paso P2 de David, solo `docs/bitacora/2026-12-10.md`) sobre `196a088`
  (auditoría de E). `git show --stat bcadc06` → `handoff-Fase_F.md` y `progress.json`, nada más.
- `progress.json`: JSON válido; `Fase_F` `completed` con `a430eff` (`git show --stat a430eff` lo confirma: 2 archivos,
  14+); `current_target` pasa de `Fase_F` a `null` (era la última fase); `last_handoff` presente; `edit_rules` y
  `allowed_statuses` intactos (`git show bcadc06 -- docs/deuda/BE-73/progress.json` solo cambia `current_target`,
  `Fase_F` y `last_handoff`). Las seis fases A–F en `completed` con su hash.
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una corrida, sin
  `DLL load failed`): `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source
  files` · `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `TOTAL 1247 10 192 6 98.89%` · `992 passed, 40 warnings in 33.60s` · `Compuerta superada.` Frente a la línea base
  (`verificacion.md:125-146`: 912 passed, 98.78 %, 4 kept, ruff 0, mypy 0): cobertura sube, contratos iguales; igual
  que el GREEN de E y que el handoff. La fase no toca `.py` (ruff/mypy por archivo no aplica).
- Mensaje de commit: `git log -1 --format=%B a430eff` idéntico al bloque de `plan.md:600-609`.
- Archivos: `git show --stat a430eff` → `README.md` y `README.es.md`, los dos de "Archivos (2)" (`plan.md:593`).
- Cambios exactos: el commit es el Anexo F byte a byte. El auditor extrajo `plan.md` (Anexo F, entre `~~~~diff` y
  `~~~~`, 50 líneas) y lo aplicó con `git apply --cached` sobre un índice temporal con el árbol de `a430eff^`:
  `git write-tree` → `fc1c236`, igual a `git rev-parse a430eff^{tree}`. Blobs `8106da7` (`README.es.md`) y `1e826d0`
  (`README.md`), los de la línea `index` del Anexo; los dos en LF (`git ls-files --eol`). Las claves del ejemplo
  (`availability_mode`, `availability_windows`, `start_date`, `end_date`) son las de `app/schemas/service.py:38-39,127,133`;
  las fechas del ejemplo caen dentro del horizonte de 365 días (`availability_rules.py:18`).
- Tests: no aplica (plan). Comprobación del plan: `grep -c "availability_mode" README.md README.es.md` → `2` y `2`.
- Criterio de aceptación: compuerta en 0 y sin cambios respecto de E (`992 passed`). Nota, no hallazgo: `plan.md:597`
  dice `980 passed`, cifra de una versión anterior del plan; la fila "F = estado final" (`plan.md:52`) y el comando 16
  (`plan.md:844`) dicen `992`, que es lo medido. El ejecutor lo declaró en su handoff.
- Fuera de alcance respetado: las notas de versión del README no cambian (el diff son 7 líneas añadidas por archivo,
  todas del Anexo); versión sin tocar.
- Verificación final (es la última fase), comandos 1–16 de `plan.md:813-845` re-ejecutados por el auditor en Git Bash:
  1 → `23`; 2 → `34`; 3 → `61`; 4 → `service.py:78` `images`, `:83` `availability_windows`, `:102` `service`; 5 → `0`;
  6 → líneas `83` `model_dump(`, `86` `TouristService(**`, `103` `getattr(saved`, `333` `model_dump(`; 7 → `15`;
  8 → `63`; 9 → `6`; 10 → `10` y `10`; 11 → `12` y `b19c3f5a7b32 (head)`; 12 → solo
  `app/services/availability_rules.py:6` (el docstring); 13 → `18` y `0`; 14 → `0`; 15 → `16` (app 6, tests 6,
  README 2, docs/adr 2, alembic 0); 16 → la compuerta de arriba. Todos coinciden con lo esperado.
- Pendiente, fuera de esta auditoría: R7 (cierre del ítem: CONTEXT, PLAN §2b, backlog BE-73 → Hecho, notas en BE-17,
  BE-70 y FE-21) en la sesión de cierre, antes de mezclar el PR.
