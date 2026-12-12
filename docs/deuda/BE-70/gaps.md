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
