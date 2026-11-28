# Gaps — BE-65

## Auditoría Fase A — 2026-11-28
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado:

- Árbol de trabajo: `git status --short` sin salida antes y después de correr la compuerta. HEAD `2cd6b39`.
- Commit de la fase `4f64dc4` (`git show --stat`): un archivo,
  `docs/adr/0024-el-servicio-devuelve-datos-y-el-router-arma-la-respuesta.md`, `100 insertions(+)`. Mensaje: `diff`
  entre el bloque **Commit** de la Fase A (`plan.md:170-182`) y `git log -1 --format=%B 4f64dc4` sin la línea
  `Co-Authored-By` → sin diferencias (exit 0).
- Cambios exactos: `diff` entre `plan.md:370-469` (Anexo A, con la alternativa 6 de E0, punto 6) y el ADR → una sola
  diferencia, línea 3: `<FECHA DE APROBACIÓN>` → `28 nov 2026` (E0, punto 1). `grep -c "<FECHA DE APROBACIÓN>"` → `0`;
  100 líneas, UTF-8, LF (0 `\r`), termina en salto de línea. Formato Nygard completo (Contexto, Decisión,
  Consecuencias, Alternativas consideradas, Evidencia; AGENTS §7).
- Fuera de alcance respetado: `git diff 459c5b7..HEAD --stat` → solo el ADR, `docs/deuda/BE-65/handoff-Fase_A.md` y
  `docs/deuda/BE-65/progress.json`; ni código, ni tests, ni `AGENTS.md` (Anexo D queda para David).
- Commit de registro `2cd6b39`: `handoff-Fase_A.md` (nuevo) y `progress.json`. `progress.json`: `Fase_A` →
  `completed` con `commit: "4f64dc4"` (hash real), `current_target` → `Fase_B`, `last_handoff` presente, `edit_rules`
  intacto; `allowed_statuses` solo se reformateó (mismo contenido). JSON válido.
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, sin `--soft`): exit 0 ·
  `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` ·
  `Analyzed 57 files, 150 dependencies.` · `Contracts: 4 kept, 0 broken.` · `TOTAL 1098 10 160 6 98.73%` ·
  `845 passed, 29 warnings in 31.45s` · `Compuerta superada.` Igual a la línea base (`verificacion.md:140-145`) y a la
  salida que pegó el ejecutor. Criterio de aceptación (`845 passed`, `98.73%`) cumplido. E0, punto 4, no aplicó
  (import-linter evaluó contratos).
- Tests RED: no aplica (fase solo de documentación, plan Fase A). No es la última fase: la Verificación final queda
  para la auditoría de la Fase C.

## Auditoría Fase B — 2026-11-28
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado:

- Árbol de trabajo: `git status --short` sin salida antes y después de correr la compuerta. HEAD `a64087b`.
- Commit de la fase `14dfe06` (`git show --stat`): exactamente los 4 archivos de la fase (`app/api/routers/service.py`,
  `app/schemas/service.py`, `app/services/tourist_services_service.py`, `tests/test_services.py`), `147 insertions(+),
  43 deletions(-)`. Mensaje: `diff` entre el bloque **Commit** de la Fase B (`plan.md:211-231`) y
  `git log -1 --format=%B 14dfe06` sin la línea `Co-Authored-By` → sin diferencias (exit 0).
- Cambios exactos: el Anexo B (`plan.md:477-833`) aplicado con `git apply` (`--check` limpio) sobre una copia
  `git archive fd210fe` de los 4 archivos da archivos idénticos a `git show 14dfe06:<archivo>` en los 4
  (`diff --strip-trailing-cr -q` sin salida). Los 4 en LF (`git ls-files --eol` → `i/lf w/lf`).
- Tests (RED primero): reproducido en una copia `git archive fd210fe` con solo `git apply --include='tests/*'` del
  Anexo B (`import app` → la copia): `11 failed, 845 passed, 29 warnings`, igual al plan y al handoff. En el árbol:
  `pytest tests/test_services.py -k be65` → `11 passed` (los cinco tests exigidos, 11 casos).
- Criterio de aceptación: compuerta (abajo) con `856 passed`, `98.74%`, mypy `70 source files`, `4 kept`;
  `grep … app/api/routers/service.py | grep -c response_model` → `10` de `10` decoradores;
  `grep -nE "\) -> dict:" app/services/tourist_services_service.py` → solo `207: … image_uploader …`;
  `grep -cE '"success": True' app/services/tourist_services_service.py` → `0`; comando 6 de la Verificación final
  para los cuatro textos de B → cuatro líneas `1 1 0 0`. Mutantes re-medidos por el auditor en copias de `14dfe06`
  (`tests/test_services.py`): MB1 `2 failed` (`[activate-inactive]`, `[activate-active]`), MB3 `1 failed`
  (`…_declares_its_response_schema[delete]`), MB5 `1 failed` (`…_documents_three_required_keys_in_order`), MB7
  `3 failed` (los tres del plan); coinciden con la tabla del plan y del handoff. MB2, MB4 y MB6 no se re-midieron
  (el handoff los da muertos con la suite completa).
- Fuera de alcance respetado: `git diff 9e1cfe7..HEAD --stat -- app/main.py app/schemas/message.py app/models alembic
  app/repositories tests/test_route_guards.py tests/conftest.py` → sin salida; `git diff fd210fe 14dfe06 --
  tests/test_services.py | grep -c "^-[^-]"` → `0` (ningún test existente editado); `image_uploader` intacto.
- Commit de registro `a64087b`: `handoff-Fase_B.md` (nuevo) y `progress.json`. `progress.json`: `Fase_B` →
  `completed` con `commit: "14dfe06"` (hash real), `current_target` → `Fase_C`, `last_handoff` actualizado,
  `edit_rules` intacto, `Fase_A` sin cambios. JSON válido.
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, sin `--soft`): exit 0 ·
  `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` ·
  `Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `TOTAL 1105 10 160 6 98.74%` ·
  `856 passed, 29 warnings in 32.08s` · `Compuerta superada.` Igual a la fila "B GREEN" del plan y a la salida del
  handoff; frente a la línea base (845 · 98.73 % · 4 kept · ruff 0 · mypy 0) ningún indicador empeora. Sobre lo
  tocado: `ruff check` de los 4 → `All checks passed!`; `ruff format --check` → `4 files already formatted`; `mypy` de
  los 3 de `app/` → `Success: no issues found in 3 source files`. E0, punto 4, no aplicó (import-linter evaluó
  contratos).
- AGENTS: `ServiceMessageResponse` hereda de `MessageResponse` (DTO de salida, sin validadores; A9); sin excepciones de
  dominio nuevas; los tests nuevos no usan mocks y afirman el texto a través de las constantes del router, nunca un
  literal en español (§5); docstrings Google Style en la clase nueva. No es la última fase: la Verificación final
  completa queda para la auditoría de la Fase C.

## Auditoría Fase C — 2026-11-28
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado:

- Árbol de trabajo: `git status --short` sin salida antes y después de correr la compuerta. HEAD `e0df33c`.
- Commit de la fase `4dd274e` (`git show --stat`): exactamente los 5 archivos de la fase (`app/api/routers/user.py`,
  `app/schemas/user.py`, `app/services/user_service.py`, `tests/test_auth.py`, `tests/test_user_service.py`),
  `229 insertions(+), 49 deletions(-)`. Mensaje: `diff` entre el bloque **Commit** de la Fase C (`plan.md:258-281`) y
  `git log -1 --format=%B 4dd274e` sin la línea `Co-Authored-By` → sin diferencias.
- Cambios exactos: el Anexo C (`plan.md:841-1323`) aplicado con `git apply` (`--check` limpio) sobre
  `git show 4dd274e~1:<archivo>` de los 5 archivos da archivos idénticos a `git show 4dd274e:<archivo>`
  (`diff -r --strip-trailing-cr` sin salida). Los 5 en LF (`git ls-files --eol` → `i/lf w/lf`).
- Tests (RED primero): reproducido en una copia `git archive c05eb9c` con solo `git apply --include='tests/*'` del
  Anexo C (`import app` → la copia): `14 failed, 852 passed, 29 warnings`, igual al plan y al handoff; los 14 son los
  8 casos `test_be65_*` de `tests/test_auth.py`, los 4 unitarios reescritos de la verificación y los 2 nuevos
  (`test_delete_returns_the_soft_deleted_account`, `test_recover_returns_the_recovered_account`). En el árbol, todos
  dentro de los `866 passed` de la compuerta.
- Criterio de aceptación: compuerta (abajo) con `866 passed`, `98.74%`, mypy `70 source files`, `4 kept`. Mutantes
  re-medidos por el auditor en copias `git archive HEAD` (archivos de tests de usuario, auth, tokens, reenvío y
  política): MC2 → los 6 tests del plan; MC11 → los 2 del plan; MC15 → los 5 del plan. En las tres copias falló además
  `test_access_token_signed_with_the_env_example_key_returns_401`, por un artefacto de la copia (sin `.env.example`;
  con él, `20 passed`), no por el mutante. El resto de MC1–MC15 no se re-midió (el handoff los da con la suite
  completa y coinciden con la tabla del plan).
- Verificación final (última fase; comandos de `plan.md:289-334`, Git Bash, HEAD `e0df33c`, rama entera desde
  `9e1cfe7`): 1 → `22` y `22`; 2 → 4 líneas (`service.py:58`, `user.py:105`, `user.py:128`, `user.py:198`);
  3 → `205:@app.get("/", tags=["Health Check"])`; 4 → solo
  `app/services/tourist_services_service.py:207: … image_uploader … -> dict:` y `0`; 5 → `6`, `6`, `0`, `16`;
  6 → ocho líneas `1 1 0 0`; 7 → sin salida; 8 → `0` (`tests/test_auth.py`) y `0` (`tests/test_services.py`), y `10`
  en `tests/test_user_service.py`, como anota el plan; 9 → la compuerta de abajo; 10 → 10 archivos (los 9 de los
  Anexos B y C y `docs/adr/0024-…`), `476 insertions(+), 92 deletions(-)`. Todos con los valores del plan.
  Fuera de `app/`, `tests/` y `docs/adr/`, la rama solo toca `docs/` en commits de planificación y cierre previos a las
  fases (`e48d0b1`, `459c5b7`) y en los de registro y auditoría del ítem.
- Commit de registro `e0df33c`: `handoff-Fase_C.md` (nuevo) y `progress.json`. `progress.json`: `Fase_C` →
  `completed` con `commit: "4dd274e"` (hash real), `current_target` → `null` (última fase), `last_handoff`
  actualizado, `edit_rules` intacto, `Fase_A` y `Fase_B` sin cambios. JSON válido (`python -m json.tool`).
- Compuerta re-ejecutada por el auditor (`./venv/Scripts/python.exe scripts/check.py`, sin `--soft`): exit 0 ·
  `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` ·
  `Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `TOTAL 1114 10 160 6 98.74%` ·
  `866 passed, 29 warnings in 33.29s` · `Compuerta superada.` Igual a la fila "C GREEN = estado final" del plan y a la
  salida del handoff; frente a la línea base (845 · 98.73 % · 4 kept · ruff 0 · mypy 0) ningún indicador empeora. Sobre
  lo tocado: `ruff check` de los 5 → `All checks passed!`; `ruff format --check` → `5 files already formatted`; `mypy`
  de los 3 de `app/` → `Success: no issues found in 3 source files`. E0, punto 4, no aplicó (import-linter evaluó
  contratos).
- AGENTS: `UserRecoveryResponse` sobre `BaseModel`, sin validadores ni herencia de un DTO de entrada (A9), con
  docstring Google Style; los tres handlers devuelven un `dict` bajo `response_model`, nunca el modelo ORM; sin
  excepciones de dominio nuevas; los unitarios usan los fixtures `create_autospec` del archivo y los tests HTTP las
  fábricas de `conftest.py`; el texto se afirma a través de las constantes del router, nunca un literal en español
  (§5). Pendiente de David según el plan, fuera del alcance de la fase: la viñeta del Anexo D en AGENTS §3 y la nota
  R3 en la fila P2 del backlog.
