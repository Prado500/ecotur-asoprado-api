# Gaps — BE-16

## Auditoría Fase A — 2026-12-19
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío; HEAD `120e153` (progress) sobre `2791930` (fase A).
- `progress.json`: JSON válido; `Fase_A` `completed` con `commit` `2791930`, que `git show --stat` confirma (2 archivos,
  226+/1-); `current_target` `Fase_B`; `last_handoff` presente; `edit_rules` igual al de `53522ec`.
- Mensaje de commit: idéntico byte a byte al bloque "Commit" de la fase A (extraído de `plan.md`, comparado con
  `git log -1 --format=%B 2791930`).
- Archivos: `git show --name-status 2791930` → `M docs/adr/0002-modelo-de-reservas.md`,
  `A docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md`; nada más (el commit `120e153` toca
  solo `handoff-A.md` y `progress.json`).
- Cambios exactos: sobre una copia `git archive 53522ec`, el Anexo A y los parches de E2 (nota 3), E3 (nota 2) y E4
  (nota 3), extraídos de `plan.md`, aplican en ese orden con `git -c core.autocrlf=false apply`; RED `grep -c "<fecha>"`
  → 1 y 1; tras sustituir por `18 dic 2026` (E2, nota 1) → 0 y 0, y los dos archivos son idénticos (`cmp`) al blob de
  `2791930` y al árbol de trabajo. ADR-0034 con 223 líneas (E4, nota 4), sin `\r`.
- Criterio de aceptación: el diff de ADR-0002 entre `53522ec` y `2791930` es solo su línea de estado (1 línea por 3),
  que nombra a ADR-0034; ADR-0034 es el texto del Anexo con los tres parches y la fecha; compuerta completa en 0
  (implica `--no-tests` en 0).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `102 files already formatted`,
  `All checks passed!`, `Success: no issues found in 97 source files`, `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1263 passed, 60 warnings`, `99.15%`. Igual a la línea base de `verificacion.md`
  (1263 passed · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept) y a lo pegado en `handoff-A.md`.
- Tests: la fase no exige tests de código (documental); ningún `.py` tocado.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase B — 2026-12-19
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío; HEAD `bd47f89` (progress) sobre `099b061` (fase B).
- `progress.json`: JSON válido; `Fase_B` `completed` con `commit` `099b061`, que `git show --stat` confirma (4 archivos,
  51+/2-); `current_target` `Fase_C`; `last_handoff` presente; `edit_rules` sin cambios (`git diff bd47f89~1 bd47f89`
  toca solo `current_target`, el `status` y el `commit` de `Fase_B` y `last_handoff`).
- Mensaje de commit: idéntico byte a byte al bloque "Commit" de la fase B (extraído de `plan.md`, comparado con
  `git log -1 --format=%B 099b061`).
- Archivos: `git show --name-only 099b061` → `.env.example`, `app/core/config.py`, `conftest.py`,
  `tests/test_config.py`: los cuatro de la fase y nada más (`bd47f89` toca solo `handoff-B.md` y `progress.json`).
- Cambios exactos: el Anexo B (líneas 1769-1900 de `plan.md`) se aplica en reversa sobre HEAD
  (`git apply --reverse --check` OK) y sus líneas `+`/`-` son idénticas a las de `git diff 099b061~1 099b061`; 0 `\r`.
  Las enmiendas E1-E4 no cambian el Anexo B (solo piden `PAYMENT_EVENTS_SECRET` en el `.env` de David antes de B: ver nota).
- Tests exigidos: `payment_events_secret` en `REQUIRED` y en `VALID_REQUIRED`, `payment_gateway: "fake"` en
  `OPTIONAL_DEFAULTS`, `test_payment_gateway_refuses_one_the_app_does_not_have` (`wompi`, `FAKE`, `""`) y
  `test_payment_settings_are_read_from_the_environment` existen; `pytest -q tests/test_config.py` → `52 passed`.
  Aserciones sobre `type`/`loc` de Pydantic, sin texto en español, sin mocks.
- Mutantes (suite entera, cada uno en una copia `git archive HEAD` del scratchpad, sin `.env`), iguales al plan:
  MB1 `payment_gateway: str = "fake"` → `3 failed, 1266 passed, 60 warnings` (los tres de
  `test_payment_gateway_refuses_one_the_app_does_not_have`); MB2 `payment_events_secret: str = "change-me"` →
  `3 failed, 1266 passed, 60 warnings` (`missing`, `empty` y `test_database_settings_need_only_the_database_url`);
  MB3 sin `PAYMENT_EVENTS_SECRET=` en `.env.example` → `2 failed, 1267 passed, 60 warnings`
  (`test_env_example_is_a_valid_configuration`, `test_env_example_documents_every_setting`). Los tres, muertos.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `102 files already formatted`,
  `All checks passed!`, `Success: no issues found in 97 source files`, `Analyzed 67 files, 225 dependencies.`,
  `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `1269 passed, 60 warnings`,
  `TOTAL 1629 10 250 6 99.15%`, `Compuerta superada.` Igual a "B GREEN" del plan y a `handoff-B.md`; frente a la
  línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept) ninguna cifra baja.
- Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `3 files already formatted`;
  `mypy app/core/config.py conftest.py tests/test_config.py` → `Success: no issues found in 3 source files`.
- AGENTS §3 (ADR-0013): los dos campos viven en `Settings`, con su línea en `.env.example` y su valor en
  `TEST_ENVIRONMENT`; ningún `os.getenv` nuevo.
- No es la última fase: la "Verificación final" no aplica todavía.

Nota (no es hallazgo de la fase): el plan (E2 nota 9, E3 nota 6) pide `PAYMENT_EVENTS_SECRET` en el `.env` de David
antes de B. Ningún agente puede comprobarlo (AGENTS §2); desde `099b061` la app local no arranca sin esa variable
(Residual R2). Lo confirma David.
