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

## Auditoría Fase C — 2026-12-19
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío; HEAD `c7a5f8d` (progress) sobre `f99a486` (fase C).
- `progress.json`: JSON válido; `Fase_C` `completed` con `commit` `f99a486`, que `git show --stat` confirma (5 archivos,
  533+); `current_target` `Fase_D`; `last_handoff` presente; `edit_rules` sin cambios (`git diff c7a5f8d~1 c7a5f8d`
  toca solo `current_target`, el `status`/`commit` de `Fase_C` y `last_handoff`). `check_docs.py --estado` →
  `BE-16: … en ejecución (objetivo: Fase_D) → handoffs: A, B, C`.
- Mensaje de commit: idéntico al bloque "Commit" de la fase C (líneas 700-721 de `plan.md`, sin la sangría, contra
  `git log -1 --format=%B f99a486`: `diff` vacío).
- Archivos: `alembic/versions/b16d2a7c4e91_payment_attempts.py` (nuevo), `app/models/__init__.py`,
  `app/models/payment.py` (nuevo), `tests/test_migration_payment_attempts.py` (nuevo), `tests/test_models_schema.py`:
  los cinco de la fase y nada más (`c7a5f8d` toca solo `handoff-C.md` y `progress.json`).
- Cambios exactos: el Anexo C (líneas 1906-2512 de `plan.md`) se aplica en reversa sobre HEAD
  (`git -c core.autocrlf=false apply --reverse --check` OK); sus líneas `+`/`-` son idénticas a las de
  `git diff f99a486~1 f99a486`, 0 `\r`; los cinco blobs de `f99a486` tienen los hashes de las líneas `index` del Anexo
  (`7d90b1f`, `2c2b77d`, `b152f00`, `f7eb002`, `b3b81a0`). Las enmiendas E1-E4 no cambian el Anexo C.
- Tests (RED primero): reproducido en una copia `git archive f99a486~1` más los dos archivos de tests de `f99a486`:
  `11 failed, 1266 passed, 60 warnings, 12 errors` (las 12, en la fixture de la migración), igual al esperado del plan.
  Los tests exigidos existen (son el Anexo byte a byte) y pasan en la compuerta.
- Mutantes (suite entera, cada uno en una copia `git archive HEAD` del scratchpad, sin `.env`; `import app` desde la
  copia; la copia sin mutar → `1289 passed, 60 warnings`), iguales al plan (líneas 114-120):
  MC1 → `4 failed, 1285 passed` (los tres `test_upgrade_keeps/admits_*` y el SQL de PostgreSQL de subida);
  MC2 → `2 failed, 1287 passed` (`[refund-of-a-refusal]` y el SQL de subida);
  MC3 → `2 failed, 1287 passed` (`test_upgrade_refuses_to_delete_a_reservation_with_attempts` y el SQL de subida);
  MC4 → `1 failed, 1288 passed` (`test_migration_chain.py::test_the_migrations_have_a_single_head`);
  MC5 → `2 failed, 1287 passed` (`test_kept_approval_index_compiles_with_its_where[postgresql|sqlite]`);
  MC6 → `4 failed, 1285 passed` (los mismos cuatro de MC1);
  MC7 → `2 failed, 1287 passed` (`test_one_pending_index_compiles_with_its_where[postgresql|sqlite]`); todos con
  `60 warnings`. Los siete, muertos.
- Criterio de aceptación: `./venv/Scripts/python.exe -m alembic heads` → `b16d2a7c4e91 (head)`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `104 files already formatted`,
  `All checks passed!`, `Success: no issues found in 99 source files`, `Analyzed 68 files, 231 dependencies.`,
  `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `1289 passed, 60 warnings`,
  `TOTAL 1658 10 250 6 99.16%`, `Compuerta superada.` Igual a "C GREEN" del plan (línea 85) y a `handoff-C.md`; frente
  a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept) ninguna cifra baja;
  las 10 sentencias sin cubrir son las de la línea base (ninguna de `app/models/payment.py`).
- Sobre lo tocado: `ruff check --force-exclude` de los cinco → `All checks passed!`; `ruff format --check
  --force-exclude` → `4 files already formatted` (la migración, excluida por `pyproject.toml`, como las anteriores);
  `mypy` de los cinco → `Success: no issues found in 5 source files`.
- AGENTS §3: el modelo nuevo está en `__all__` de `app/models/__init__.py`; nulabilidad solo por la anotación; tipo
  SQL explícito en cada columna salvo la PK y la FK, como en `reservation.py:114-116`; la PK sin índice propio; los dos
  índices parciales llevan `postgresql_where` y `sqlite_where` con el mismo texto (ADR-0002); la FK es
  `ON DELETE RESTRICT` (ADR-0026) y la suite la comprueba con `PRAGMA foreign_keys=ON`. Tests sin mocks y sin
  aserciones sobre texto en español.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase D — 2026-12-19
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío; HEAD `4f15629` (progress) sobre `f9e42b6` (fase D).
- `progress.json`: JSON válido; `Fase_D` `completed` con `commit` `f9e42b6`, que `git show --stat` confirma (3 archivos,
  52+); `current_target` `Fase_E`; `last_handoff` presente; `edit_rules` sin cambios (`git show 4f15629` toca solo
  `current_target`, el `status`/`commit` de `Fase_D` y `last_handoff`). `check_docs.py --estado` →
  `BE-16: … en ejecución (objetivo: Fase_E) → handoffs: A, B, C, D`.
- Mensaje de commit: idéntico al bloque "Commit" de la fase D (líneas 734-746 de `plan.md`, sin la sangría, contra
  `git log -1 --format=%B f9e42b6`: `diff` vacío).
- Archivos: `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`: los tres de la fase y nada
  más (`4f15629` toca solo `handoff-D.md` y `progress.json`; `git diff f9e42b6 HEAD -- app tests` vacío).
- Cambios exactos: el Anexo D (líneas 2518-2629 de `plan.md`) contra `git diff f9e42b6^ f9e42b6`: idénticos línea a
  línea, incluidas las líneas `index` (`b434a83..302a244`, `4a3b971..1e6b8b6`, `08caaa9..f9d3e65`): los blobs del commit
  son byte a byte los del Anexo. `git apply --reverse --check` del Anexo sobre HEAD, OK. Las enmiendas E1 a E4 no
  tocan la fase D.
- Tests (RED primero): los dos casos nuevos de `test_known_domain_errors_map_to_documented_status`
  (`tests/test_domain_error_handler.py:54-55`) existen y pasan. RED reproducido en una copia `git archive f9e42b6^`
  con el test de `f9e42b6`: `ERROR tests/test_domain_error_handler.py` · `1 error in 1.66s`, el esperado por el plan.
- Mutantes, re-ejecutados por esta auditoría (suite entera, cada uno en su copia `git archive HEAD` fuera del repo,
  con el Python del `venv`; `app` importado desde la copia):
  MD1 (`ReservationNotPayableError` fuera de `_DOMAIN_ERROR_STATUS`) → `1 failed, 1290 passed, 60 warnings`
  (`…[exc14-409]`); MD2 (`InvalidPaymentEventError` → `HTTP_401_UNAUTHORIZED`) → `1 failed, 1290 passed, 60 warnings`
  (`…[exc15-400]`). Los dos, muertos con las cifras de la tabla de mutantes del plan (líneas 121-122).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `104 files already formatted`,
  `All checks passed!`, `Success: no issues found in 99 source files`, `Analyzed 68 files, 231 dependencies.`,
  `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `1291 passed, 60 warnings`,
  `TOTAL 1664 10 250 6 99.16%`, `Compuerta superada.` Igual a "D GREEN" del plan (línea 87) y a `handoff-D.md`; frente
  a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept) ninguna cifra baja.
- Sobre lo tocado: `ruff check` de los tres → `All checks passed!`; `mypy` de los tres →
  `Success: no issues found in 3 source files`.
- AGENTS §3: las dos excepciones son subclases de `DomainError` y están en `_DOMAIN_ERROR_STATUS` en el mismo commit
  (`app/main.py:151` y `:157`); ninguna subclase queda sin registrar (16 de 16, por introspección); Verificación final
  11 (`grep -cE "Error: status\.HTTP_" app/main.py`) → 16, su valor final. 409 por estado y 400 por lo enviado, como
  ADR-0029. Docstrings Google Style en inglés; el test afirma solo códigos, sin texto en español ni mocks.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase E — 2026-12-19
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío; HEAD `f426829` (progress) sobre `95a1615` (fase E).
- `progress.json`: JSON válido; `Fase_E` `completed` con `commit` `95a1615`, que `git show --stat` confirma (5 archivos,
  429+ 4-); `current_target` `Fase_F`; `last_handoff` presente; `edit_rules` sin cambios (`git show f426829` toca solo
  `current_target`, el `status`/`commit` de `Fase_E` y `last_handoff`). `check_docs.py --estado` →
  `BE-16: … en ejecución (objetivo: Fase_F) → handoffs: A, B, C, D, E`.
- Mensaje de commit: idéntico al bloque "Commit" de la fase E (líneas 765-785 de `plan.md`, sin la sangría, contra
  `git show -s --format=%B 95a1615`: la única diferencia es la línea vacía final que añade `%B`).
- Archivos: `app/services/payment_gateway.py`, `app/adapters/__init__.py`, `app/adapters/fake_payment_gateway.py`,
  `pyproject.toml`, `tests/test_fake_payment_gateway.py`: los cinco de la fase y nada más (`f426829` toca solo
  `handoff-E.md` y `progress.json`).
- Cambios exactos: el Anexo E (líneas 2635-3113 de `plan.md`) extraído a un archivo del scratchpad y aplicado con
  `git -c core.autocrlf=false apply` sobre una copia `git archive 95a1615^`; `diff -rq` contra `git archive 95a1615` →
  vacío (exit 0): el commit es byte a byte el Anexo. Ningún `\r` en el commit (`git show 95a1615 | grep -c $'\r'` → 0).
  Las enmiendas E1 a E4 no tocan la fase E (solo ADR-0034 y la fase A).
- Tests (RED primero): `tests/test_fake_payment_gateway.py` es el del Anexo (27 casos con los parametrizados: puerto,
  página, cinco estados, forma de Wompi, cabecera en cualquier caja, centavos a pesos, otro secreto, cuerpo cambiado,
  tres cabeceras inválidas, once cuerpos ilegibles y uno que no es JSON) y pasa en la compuerta. RED del handoff
  (`ModuleNotFoundError: No module named 'app.adapters'`, `1 error`) coincide con "E RED" del plan (línea 88).
- Mutantes, re-ejecutados por esta auditoría (cada uno en su copia `git archive 95a1615` fuera del repo, con el Python
  del `venv`; `app` importado desde la copia):
  ME1 (`if False and not hmac.compare_digest(...)`) → `5 failed, 1313 passed, 60 warnings`;
  ME2 (`amount=Decimal(transaction.amount_in_cents)`, sin `scaleb(-2)`) → `7 failed, 1311 passed, 60 warnings`;
  ME3 (`amount_in_cents: int = Field(gt=0)`) → `2 failed, 1316 passed, 60 warnings`;
  ME4 (`import app.adapters.fake_payment_gateway` en `app/services/audit_service.py`, otro servicio que el del
  ejecutor; `scripts/check.py --no-tests`) → `Capas: api | cli -> adapters -> services -> repositories -> models BROKEN`
  · `Contracts: 3 kept, 1 broken.` · `Compuerta NO superada: import-linter` (exit 1; ruff, mypy y docs en verde);
  ME5 (`import starlette` en el adaptador, `--no-tests`) → `Los servicios y los adaptadores no conocen el transporte
  HTTP BROKEN` · `Contracts: 3 kept, 1 broken.` · `Compuerta NO superada: import-linter` (exit 1).
  Los cinco, muertos con las cifras de la tabla de mutantes del plan (líneas 123-127).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `108 files already formatted`,
  `All checks passed!`, `Success: no issues found in 103 source files`, `Analyzed 74 files, 246 dependencies.`,
  los cuatro contratos `KEPT` (dos con el nombre nuevo del Anexo), `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1318 passed, 60 warnings`, `TOTAL 1720 10 252 6 99.19%`, `Compuerta superada.` Igual a
  "E GREEN" del plan (línea 89), al criterio de aceptación (línea 760) y a `handoff-E.md`; frente a la línea base de
  `verificacion.md` (1263 · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept) ninguna cifra baja.
- Sobre lo tocado: `ruff check app/adapters app/services/payment_gateway.py tests/test_fake_payment_gateway.py` →
  `All checks passed!`; `mypy` de los mismos → `Success: no issues found in 4 source files`.
- AGENTS §3: `app.adapters` es capa entre `app.api | app.cli` y `app.services` y fuente del contrato sin HTTP
  (`pyproject.toml:113-126`; Verificación final 10, `grep -c "app.adapters" pyproject.toml` → 2, su valor final);
  ningún módulo fuera de `app/adapters/` importa un adaptador (`grep` en `app/`: solo una mención en un docstring).
  El adaptador lanza `InvalidPaymentEventError`, registrada en la fase D; su texto en español es un `detail` para el
  usuario (excepción (c) de AGENTS §4). Docstrings Google Style en inglés; los tests afirman tipos e igualdades
  estrictas, sin texto en español ni mocks.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase F — 2026-12-19
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío; HEAD `dbbd073` (progress) sobre `a9962e2` (fase F).
- `progress.json`: JSON válido; `Fase_F` `completed` con `commit` `a9962e2`, que `git show --stat` confirma (4 archivos,
  309 inserciones, 1 borrado); `current_target` `Fase_G`; `last_handoff` presente y de la fase F; `edit_rules` sin
  cambios (`git show dbbd073 -- progress.json` toca solo `current_target`, `Fase_F` y `last_handoff`). `dbbd073` toca
  solo `handoff-F.md` y `progress.json`.
- Mensaje de commit: idéntico al bloque "Commit" de la fase F (líneas 805-825 de `plan.md`, sin la sangría, contra
  `git show -s --format=%B a9962e2`: la única diferencia es la línea vacía final que añade `%B`).
- Archivos: `app/repositories/payment_repository.py` (nuevo), `app/repositories/reservation_repository.py`,
  `tests/test_payment_repository.py` (nuevo), `tests/test_reservation_repository.py`: los cuatro de la fase y nada más.
- Cambios exactos: el Anexo F (bloque `diff` desde la línea 3118 de `plan.md`, 367 líneas) extraído a un archivo del
  scratchpad y aplicado con `git -c core.autocrlf=false apply` sobre una copia `git archive a9962e2^`; `diff -rq` contra
  `git archive a9962e2` → vacío (exit 0): el commit es byte a byte el Anexo. Ningún `\r` en el commit
  (`git show a9962e2 | grep -c $'\r'` → 0). Las enmiendas E1 a E4 no mencionan la fase F (el giro de E1 sobre los tests
  de F, el primer intento guardado como rechazado, ya está en el Anexo: `tests/test_payment_repository.py`, casos de la
  referencia repetida y de `pending_attempt`).
- Tests (RED primero): los once casos de "Tests (RED primero)" (línea 795) están en el Anexo y pasan en la compuerta:
  `add` (id, `refund_due` por defecto, `rollback` sin fila), referencia repetida, reserva inexistente, segundo intento
  abierto, `pending_attempt` (el que espera y no el que tiene resultado; `None`, también con el de otra reserva), `lock`
  en cinco casos parametrizados, paquete y franjas cargados, `None` para id desconocido, `FOR UPDATE` en la sentencia
  compilada para PostgreSQL, copia vieja reemplazada. RED re-ejecutado por esta auditoría (copia `git archive a9962e2^`
  más solo `tests/*` del Anexo): `pytest -q` → `ERROR tests/test_payment_repository.py` · `1 error in 1.75s`; solo
  `tests/test_reservation_repository.py` → `9 failed, 16 passed`. Igual a "F RED" del plan (línea 90) y al handoff.
- Mutantes, re-ejecutados por esta auditoría (cada uno en su copia `git archive a9962e2` fuera del repo, `pytest -q`
  completo con el Python del `venv`; `app` importado desde la copia):
  MF1 (sin `.with_for_update()`) → `1 failed, 1332 passed, 60 warnings`
  (`test_lock_reads_the_row_for_update_on_postgresql`);
  MF2 (sin `.execution_options(populate_existing=True)`) → `1 failed, 1332 passed, 60 warnings`
  (`test_lock_replaces_a_stale_copy_the_session_holds`);
  MF3 (`Reservation.status.in_([pending, confirmed])` en lugar de `_holds_its_date(now)`) → `1 failed, 1332 passed,
  60 warnings` (`[ended-pending]`);
  MF4 (`pending_attempt` sin el filtro de estado) → `2 failed, 1331 passed, 60 warnings` (los dos de `pending_attempt`);
  MF5 (`pending_attempt` sin el filtro de reserva) → `1 failed, 1332 passed, 60 warnings`
  (`test_pending_attempt_returns_none_when_the_reservation_has_none`).
  Los cinco, muertos con las cifras de la tabla de mutantes del plan (líneas 128-132).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `110 files already formatted`,
  `All checks passed!`, `Success: no issues found in 105 source files`, `Analyzed 75 files, 249 dependencies.`,
  los cuatro contratos `KEPT`, `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `1333 passed, 60 warnings`,
  `TOTAL 1742 10 254 6 99.20%`, `Compuerta superada.` Igual a "F GREEN" del plan (línea 91), al criterio de aceptación
  (línea 802) y a `handoff-F.md`; frente a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 en 102 · mypy 0
  en 97 · 4 kept) ninguna cifra baja, y las 10 sentencias sin cubrir son las mismas: el código nuevo queda cubierto.
- Sobre lo tocado: ruff y mypy en 0 sobre todo el árbol en la compuerta, que incluye los cuatro archivos.
- AGENTS §3 y §5: `PaymentRepository.add` hace `add` y `flush`, sin `commit` (ADR-0030); `pending_attempt` sin bloqueo,
  como pide el orden de bloqueos de ADR-0034; `lock` decide la vida por `_holds_its_date` en SQL (ADR-0028, punto 7;
  ADR-0031). Sin excepciones de dominio nuevas. Docstrings Google Style en inglés; tests sin mocks, con fábricas de
  `tests/conftest.py`, aserciones sobre id, estado, `live`, identidad de instancia y la sentencia compilada; ninguna
  sobre texto en español.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase G — 2026-12-19
**Veredicto Fase G: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase G — El texto de "Tests (RED primero)" dice "Cada rechazo: nada escrito y el puerto sin llamar", pero
el Anexo G, aplicado byte a byte, solo afirma el puerto en los rechazos de B4 (`assert_not_called`) y en los del intento
abierto (`assert_called_once`); `test_an_unknown_reservation_is_not_found`, `test_another_tourists_reservation_is_not_found`
y `test_a_reservation_whose_package_no_longer_offers_its_date_is_refused` comprueban "nada escrito" y no el puerto. Es una
diferencia interna del plan (el Anexo rige como "Cambios exactos"), no una omisión del ejecutor. La rama del paquete queda
cubierta de todos modos: una sonda que llama al puerto antes del 409 del paquete muere
(`test_an_open_attempt_is_not_given_back_once_the_reservation_cannot_be_paid[package-inactive]`, `1 failed, 20 passed`);
la del 404 no: una sonda que llama al puerto antes de `raise NotFoundError` sobrevive (`tests/test_payment_service.py`
solo: `21 passed in 0.68s`). Impacto hoy nulo (el adaptador falso no tiene efectos); a valorar en la fase H o en BE-27
— evidencia: `tests/test_payment_service.py` (Anexo G, `plan.md` líneas 3877-3885, 3888-3917, 3956-3987); `plan.md:840`.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío; HEAD `3383dff` (progress) sobre `24ecda5` (fase G).
- `progress.json`: JSON válido; `Fase_G` `completed` con `commit` `24ecda5`, que `git show --stat` confirma (2 archivos,
  499 inserciones); `current_target` `Fase_H`; `last_handoff` presente y de la fase G; `edit_rules` sin cambios
  (`git show 3383dff -- progress.json` toca solo `current_target`, `Fase_G` y `last_handoff`). `3383dff` toca solo
  `handoff-G.md` y `progress.json`.
- Mensaje de commit: idéntico al bloque "Commit" de la fase G (líneas 845-864 de `plan.md`, sin la sangría, contra
  `git log -1 --format=%B 24ecda5` sin las líneas vacías finales: `diff` vacío).
- Archivos: `app/services/payment_service.py` (nuevo) y `tests/test_payment_service.py` (nuevo): los dos de la fase y
  nada más.
- Cambios exactos: el bloque `diff` del Anexo G (`plan.md` líneas 3491-4001) contra `git show 24ecda5 --format=` →
  `diff` vacío, con los mismos índices de blob (`bd2fd1f`, `ef6fbb1`): el commit es byte a byte el Anexo. Ningún `\r`
  (`git show 24ecda5 | grep -c $'\r'` → 0). Enmiendas: E1, punto 5 (un solo intento abierto por reserva) está en el
  Anexo: `pending_attempt` después de las cuatro comprobaciones de P7, devuelto con `created=False` sin `stage_transaction`
  ni `commit`; E2 a E4 no tocan la fase G.
- Tests (RED primero): los 21 del plan (1 + 1 + 4 + 2 + 1 + 2 + 5 + 4 + 1) están en el archivo y pasan. RED re-ejecutado
  por esta auditoría (copia `git archive 24ecda5^` más solo `tests/test_payment_service.py`): `ModuleNotFoundError: No
  module named 'app.services.payment_service'` · `1 error in 1.63s`, igual a "G RED" (`plan.md:92`) y al esperado (`1 error`).
- Mutantes, re-ejecutados por esta auditoría (cada uno en su copia `git archive 24ecda5` en el scratchpad, `pytest -q`
  completo con el Python del `venv`, uno a la vez; `app` importado desde la copia, comprobado por la ruta del traceback):
  MG1 (`if locked is None:`) → `2 failed, 1352 passed, 60 warnings` (`test_another_tourists_reservation_is_not_found[payable]`, `[expired]`);
  MG2 (`reservation.status is not ReservationStatus.pending` en lugar de `not locked.live`) → `3 failed, 1351 passed, 60 warnings`;
  MG3 (`if False:` en lugar de `not _still_offered(...)`) → `5 failed, 1349 passed, 60 warnings`;
  MG4 (`_still_offered` sin `deleted_at is None`) → `1 failed, 1353 passed, 60 warnings` (`[in-the-recycle-bin]`);
  MG5 (`PaymentRequest(..., availability_rules.utc_now())`) → `2 failed, 1352 passed, 60 warnings` (camino feliz y segunda llamada);
  MG6 (`if False:` en lugar de `if waiting is not None:`) → `1 failed, 1353 passed, 60 warnings`, con
  `UNIQUE constraint failed: payment_attempts.reservation_id` (el índice de C es la red, como dice P13 (a));
  MG7 (el bloque del intento abierto antes de la comprobación de `confirmed`) → `2 failed, 1352 passed, 60 warnings`
  (`[window-ended]`, `[package-inactive]`);
  MG8 (`stage_transaction` y `commit()` en la rama del intento abierto) → `1 failed, 1353 passed, 60 warnings`.
  Los ocho, muertos con las cifras de la tabla de mutantes del plan (`plan.md` líneas 133-140) y del criterio (`plan.md:841`).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `112 files already formatted`,
  `All checks passed!`, `Success: no issues found in 107 source files`, `Analyzed 76 files, 264 dependencies.`,
  los cuatro contratos `KEPT`, `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `1354 passed, 60 warnings`,
  `TOTAL 1792 10 264 6 99.22%`, `Compuerta superada.` Igual a "G GREEN" (`plan.md:93`), al criterio de aceptación
  (`1354 passed`, 99,22 %) y a `handoff-G.md`; frente a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 en 102
  · mypy 0 en 97 · 4 kept) ninguna cifra baja; las 10 sentencias sin cubrir son las mismas y `payment_service.py` queda
  entre los archivos con cobertura completa.
- Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `2 files already formatted`; `mypy` →
  `Success: no issues found in 2 source files`.
- AGENTS §3 y §5: el servicio no importa FastAPI ni Starlette, devuelve un `NamedTuple` (`StartedPayment`, ADR-0024),
  lanza `NotFoundError` y `ReservationNotPayableError` (registrada en `_DOMAIN_ERROR_STATUS` desde D, `app/main.py:157`),
  cierra su transacción con `UnitOfWork` (ADR-0030) y audita el `CREATE` con lo guardado (ADR-0021). Tests con el doble
  `create_autospec(FakePaymentGateway, instance=True)` y las fábricas de `tests/conftest.py`; ninguna aserción sobre texto
  en español (`grep -n "detail\|match=" tests/test_payment_service.py` → nada). Sin excepciones de dominio nuevas ni
  cambios de esquema.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase H — 2026-12-19
**Veredicto Fase H: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. El opcional de la auditoría de la fase G (tres rechazos que no afirmaban el puerto) quedó atendido fuera de
las fases por la enmienda E5: RESUELTO (`f3af857`), con el texto 1 de E5 aplicado tal cual (ver abajo).

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes y después de la auditoría; HEAD `a7b18c3` (progress) sobre `4518d7d` (fase H).
- `progress.json`: JSON válido; `Fase_H` `completed` con `commit` `4518d7d`, que `git show --stat` confirma (5 archivos,
  343 inserciones, 5 borrados); `current_target` `Fase_I`; `last_handoff` presente y de la fase H; `edit_rules` sin
  cambios (`git diff 4518d7d~1 a7b18c3 -- progress.json` toca solo `current_target`, `Fase_H` y `last_handoff`).
  `a7b18c3` toca solo `handoff-H.md` y `progress.json`. `check_docs.py --estado` → `BE-16: verificado → planeado → en
  ejecución (objetivo: Fase_I) → handoffs: A, B, C, D, E, F, G, H → última auditoría: PASS`.
- Commits entre la auditoría de G (`272e16d`) y la fase H (E5, nota 6): `f3af857`, `21e9fee` y `7fef46a`, ninguno de
  fase. `f3af857` (solo `tests/test_payment_service.py`) y `21e9fee` (solo `app/services/payment_gateway.py`) son
  idénticos, línea a línea, a los textos 1 y 2 de E5 (`plan.md` 6247-6300 y 6308-6320 contra `git show --format=`:
  `diff` vacío en los dos). `7fef46a` toca solo `docs/` (CONTEXT, backlog, bitácora y `plan.md`); en `plan.md` cambia la
  línea de estado de la cabecera y añade E5 al final: ningún Anexo ni el cuerpo cambian. Ninguno toca un archivo de H.
- Mensaje de commit: idéntico al bloque "Commit" de la fase H (`plan.md` 887-904, sin la sangría, contra
  `git log -1 --format=%B 4518d7d` sin las líneas vacías finales: `diff` vacío).
- Archivos: `app/schemas/payment.py` (nuevo), `app/api/dependencies.py`, `app/api/routers/reservation.py`,
  `tests/test_route_guards.py`, `tests/test_payment_start_route.py` (nuevo): los cinco de la fase y nada más.
- Cambios exactos: el bloque `diff` del Anexo H (`plan.md` 4007-4452) contra `git diff 4518d7d~1 4518d7d` → `diff`
  vacío, y las cinco líneas `index` coinciden (`793dc09`, `14402c3`, `e0cc07f`, `630bf63`, `479f010`): el commit es byte
  a byte el Anexo. Ningún `\r` en el diff ni en los cinco blobs. Están `PaymentStartResponse`, `get_payment_gateway`
  (con `Depends(get_settings)`) y `get_payment_service`; la ruta con `TouristDep`, 201 en el decorador, 200 por el
  `Response` inyectado cuando `started.created` es falso, y el 200 en `responses`; en el inventario, la ruta de turista,
  su 404 en `_TOURIST_PAST_TOURIST_GUARD` y `reservation_id` en `_PATH_PARAMS` (P3, P13 c; E1 punto 5).
- Tests (RED primero): los 11 de la ruta (1 + 1 + 1 + 1 + 1 + 4 + 1 + 1) están en el archivo y pasan; las 5 entradas del
  inventario también. RED re-ejecutado por esta auditoría (copia `git archive 4518d7d^` más los dos archivos de tests de
  `4518d7d`, `pytest -q` completo; `app` importado desde la copia): `15 failed, 1355 passed, 60 warnings in 132.74s`, los
  mismos quince que el plan (`plan.md:94`, `plan.md:879`): 10 de la ruta y 5 del inventario; el de la reserva de otro
  turista pasa sin la ruta, como el plan declara.
- Mutantes, re-ejecutados por esta auditoría (copia `git archive HEAD`, `pytest -q` completo, uno a la vez, archivo
  restaurado y comprobado con `cmp` entre uno y otro):
  MH1 (`tourist: UserDep`, importado) → `2 failed, 1368 passed, 61 warnings` (`test_tourist_route_rejects_admin_and_superadmin[POST /reservas/{reservation_id}/pagos-admin]`, `[...-superadmin]`);
  MH2 (`status_code=status.HTTP_200_OK` en el decorador) → `5 failed, 1365 passed, 61 warnings` (camino feliz, segunda
  llamada, nuevo intento tras un resultado, OpenAPI y precio congelado);
  MH3 (`if False:` en lugar de `if not started.created:`, 201 siempre) → `1 failed, 1369 passed, 61 warnings`
  (`test_a_second_call_answers_200_with_the_attempt_that_waits`).
  Los tres, muertos con las cifras de la tabla de mutantes (`plan.md` 141-143) y de P13 (c2) (`plan.md:539`).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `114 files already formatted`,
  `All checks passed!`, `Success: no issues found in 109 source files`, `Analyzed 77 files, 274 dependencies.`, los
  cuatro contratos `KEPT`, `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `1370 passed, 61 warnings`,
  `TOTAL 1813 10 266 6 99.23%`, `Compuerta superada.` Igual a "H GREEN = punto de corte" (`plan.md:95`), a la columna del
  corte de "Qué medí" (`plan.md` 61-69), al criterio de aceptación (`plan.md:880`) y a `handoff-H.md`. Frente a la línea
  base de `verificacion.md` (1263 · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept) ninguna cifra baja. Las 10
  sentencias sin cubrir están en `database.py`, `main.py:90`, `user_repository.py:95`, `schemas/user.py` y
  `tourist_services_service.py`: ninguna en un archivo de H, cuyos tres archivos de `app` quedan con cobertura completa.
  El aviso de más (60 → 61) es el `StarletteDeprecationWarning` del 422 (S5), como anticipa el plan.
- Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `5 files already formatted`; `mypy` →
  `Success: no issues found in 5 source files`.
- Verificación final en el corte (comandos de `plan.md` 1398-1447, sobre el árbol en `a7b18c3`; para el 1 rige E5, nota 5):
  1 → 535 (E5: 535; el cuerpo dice 530) · 2 → 7 · 3 → 2 líneas (`reservation_repository.py:257` expired,
  `reservation_service.py:162` pending) · 4 → 1 (`reservation_service.py:162`) · 5 → 3 · 6 → 51 · 7 → 20 ·
  8 → `alembic/versions/b16d2a7c4e91_payment_attempts.py` y 0 · 9 → 0 · 10 → 2 · 11 → 16 · 12 → 2 y 2 · 13 → 0 ·
  14 → 1 · 15 → 0 · 16 → 4 · 17 → 1 · 18 → la compuerta de arriba · 19 → 30 (app 14, 7 nuevos; tests 10, 5 nuevos;
  alembic 1; docs/adr 2; `.env.example`, `conftest.py`, `pyproject.toml`) · 20 → 0 · 21 → `b16d2a7c4e91 (head)`
  (corrido por esta auditoría en una copia `git archive HEAD` sin `.env`, con `DATABASE_URL` de SQLite, como dice el
  plan; el handoff no lo corrió) · 22 → 4. Todas iguales a las cifras "en el corte" del plan.
- AGENTS §3 y §5: el router solo orquesta y arma la respuesta (ADR-0024), devuelve un DTO de salida sobre `BaseModel`
  sin validadores de entrada (A9) y nunca el modelo ORM; la configuración llega por `Depends(get_settings)` (ADR-0013);
  `app.api` importa el adaptador, lo que el contrato de capas permite (KEPT). La ruta nueva está en el inventario como
  ruta de turista con su código tras el guard (ADR-0012). Sin excepciones de dominio nuevas, sin cambios de esquema y
  sin variables nuevas. Tests con las fábricas de `tests/conftest.py`, sin mocks, commit antes de cada petición;
  ninguna aserción sobre texto en español (el 409 solo comprueba que `detail` es `str`).
- Punto de corte (B8; P10): lo que el plan pide medir en el corte está medido arriba y coincide. Lo que sigue al corte
  (PR aquí con PG0 a PG3, los dos "Pagar" a la vez de PG4 y PG-fin, y un ítem nuevo con I a L; o seguir con I) es
  decisión de David, no de la fase.

## Auditoría Fase I — 2026-12-19
**Veredicto Fase I: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío antes y después de la auditoría (fuera de este bloque). `git log`: `1846725` (fase) y
  `779850f` (progreso) encima de `4c24bf7` (auditoría de H); ningún commit ajeno entre medias.
- `progress.json`: JSON válido; `Fase_I` `completed` con `1846725`, que `git show --stat` confirma (los cinco archivos
  de la fase, `189 insertions(+), 25 deletions(-)`); `current_target` `Fase_J`; `last_handoff` de I; `edit_rules` y
  `allowed_statuses` sin cambios (`git diff 1846725 779850f -- progress.json` toca solo esas tres claves).
- Mensaje del commit: idéntico al de `plan.md` 923-941 (`diff` del cuerpo del bloque, sin las cercas, contra
  `git log -1 --format=%B 1846725` → sin diferencias).
- Diff contra el Anexo I: `git diff --abbrev=7 1846725~1 1846725` es idéntico byte a byte (`cmp`) a `plan.md`
  4458-4757, con sus cinco líneas `index`; 0 `\r`. Archivos tocados = los cinco de la fase (`plan.md:908`). Cada punto
  de "Cambios exactos" está: `lock_by_reference` con `with_for_update()` y `populate_existing`
  (`app/repositories/payment_repository.py:52-72`), `confirm` como un solo `UPDATE` sin `SAVEPOINT` ni `commit()`
  (`app/repositories/reservation_repository.py:241-261`), y `sent_to_postgresql` movida a `tests/conftest.py:103-124`
  y quitada de `tests/test_reservation_repository.py`.
- Tests (RED primero), re-ejecutado en una copia `git archive 1846725~1` fuera del repo con solo los `tests/*` del Anexo
  aplicados: los 7 esperados en rojo (4 de `lock_by_reference`, 3 de `confirm`), `7 failed, 1371 passed, 61 warnings`,
  igual a `plan.md:918`; el octavo (`test_pending_attempt_reads_without_a_lock_on_postgresql`) pasa ya en RED, como
  dice el plan. Los 8 existen y pasan en la compuerta.
- Mutantes, cada uno en su copia `git archive HEAD` fuera del repo, `pytest -q` completo:
  MI1 (`lock_by_reference` sin `.with_for_update()`) → `1 failed, 1377 passed, 61 warnings`
  (`test_lock_by_reference_reads_the_row_for_update_on_postgresql`); MI2 (sin
  `.execution_options(populate_existing=True)`) → `1 failed, 1377 passed, 61 warnings`
  (`test_lock_by_reference_replaces_a_stale_copy_the_session_holds`); MI3 (`pending_attempt` con `.with_for_update()`)
  → `1 failed, 1377 passed, 61 warnings` (`test_pending_attempt_reads_without_a_lock_on_postgresql`). Los tres muertos,
  con las cifras de la tabla de mutantes (`plan.md` 144-146) y de P13 b (`plan.md:529`).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `114 files already formatted`,
  `All checks passed!`, `Success: no issues found in 109 source files`, `Analyzed 77 files, 274 dependencies.`,
  `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `TOTAL 1818 10 266 6 99.23%`, `1378 passed, 61 warnings`,
  `Compuerta superada.` Igual a "I GREEN" (`plan.md:97`), al criterio de aceptación (`plan.md:919`) y a `handoff-I.md`.
  Frente a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept) ninguna cifra
  baja; frente a H, cobertura igual con 5 sentencias más. Los dos repositorios tocados no aparecen entre los archivos
  con líneas sin cubrir (las 10 están en `database.py`, `main.py:90`, `user_repository.py:95`, `schemas/user.py` y
  `tourist_services_service.py`).
- Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `5 files already formatted`; `mypy` →
  `Success: no issues found in 5 source files`.
- Verificación final (no es la última fase; solo los comandos que I mueve, sobre `HEAD`): 3 → 3 líneas (el alta, el
  barrido y `confirm`, `reservation_repository.py:260`) · 14 → 2 · 15 → 0 · 19 → 31 (30 del corte más
  `tests/conftest.py`) · 20 → 0. Coherentes con el plan.
- AGENTS §3 y §5: los repositorios no confirman (`confirm` y `lock_by_reference` sin `commit()`, ADR-0030); sin
  excepciones de dominio nuevas, sin esquema ni variables nuevas. Tests sin mocks, con las fábricas y ayudantes
  existentes; ninguna línea añadida en los tests lleva texto en español; las aserciones miran estado guardado, identidad
  del objeto, el SQL compilado para PostgreSQL y el `IntegrityError` del índice seguido del estado tras `rollback()`.
- E5, nota 6: ningún commit de la enmienda cae entre `4c24bf7` y `1846725`; el Anexo I no toca los dos archivos de E5.

## Auditoría Fase J — 2026-12-19
**Veredicto Fase J: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío antes de la auditoría. `git log`: `86f7e29` (fase) y `f269542` (progreso) encima de
  `6c16373` (auditoría de I); el padre de `86f7e29` es `6c16373`, sin commits ajenos entre medias (E5, nota 6: ninguno
  de la enmienda; el Anexo J no toca sus dos archivos).
- `progress.json`: JSON válido; `Fase_J` `completed` con `86f7e29`, que `git show --stat` confirma (los dos archivos de
  la fase, `634 insertions(+), 3 deletions(-)`); `current_target` `Fase_K`; `last_handoff` de J; `edit_rules` y
  `allowed_statuses` sin cambios (`git show f269542 -- progress.json` toca solo esas tres claves y `Fase_J`).
- Mensaje del commit: idéntico al de `plan.md` 961-982 (`diff` del bloque sin la sangría contra
  `git show -s --format=%B 86f7e29` → sin diferencias).
- Diff contra el Anexo J: `git diff 86f7e29^ 86f7e29` es idéntico byte a byte (`diff`) a `plan.md` 4763-5439, con sus
  dos líneas `index` (`bd2fd1f..461a12d`, `0000000..6e0d3ca`). Archivos tocados = los dos de la fase (`plan.md:945`).
  "Cambios exactos": `handle_event` (`app/services/payment_service.py:189-209`), `_settle` (`:211-274`) y `_may_confirm`
  (`:62-87`) con las cuatro condiciones de P6 que E1 (puntos 1 a 4) decide por devolver: monto, estado, paquete que
  ofrece la fecha y día por delante si la ventana terminó.
- Tests (RED primero), re-ejecutado en una copia `git archive 86f7e29^` fuera del repo con solo los `tests/*` del
  Anexo aplicados: `24 failed, 1378 passed, 61 warnings`, igual a `plan.md:955` y a "J RED" (`plan.md:98`); los 24,
  `AttributeError: 'PaymentService' object has no attribute 'handle_event'` (24 de 24). Los 24 casos de `plan.md:948-954`
  existen (contados por nombre y parámetro) y pasan en la compuerta. Cada caso de E1 tiene su test: caso 1,
  `…could_no_longer_be_paid_waits_to_be_refunded` (cinco, con y sin retraso); caso 2, `…second_approval…`; caso 3,
  `…another_amount…`; caso 4, `…whose_day_is_ahead[its-day-is-today]`.
- Mutantes, cada uno en su copia `git archive 86f7e29` fuera del repo, sobre `app/services/payment_service.py`,
  `pytest -q` completo (el `diff` de cada copia contra el original, una sola línea o dos):
  MJ1 (`if attempt is None:`) → `1 failed, 1401 passed, 61 warnings` (`test_the_same_notice_twice_counts_once`);
  MJ2 (`True` por la comparación del monto) → `1 failed, 1401 passed, 61 warnings`
  (`test_an_approval_of_another_amount_waits_to_be_refunded`); MJ3 (sin `_still_offered`) → `5 failed, 1397 passed,
  61 warnings` (los cinco de `…could_no_longer_be_paid…`); MJ4 (`>= today`) → `1 failed, 1401 passed, 61 warnings`
  (`…[its-day-is-today]`); MJ5 (`raise` en el `except IntegrityError`) → `1 failed, 1401 passed, 61 warnings`
  (`test_a_late_approval_whose_date_was_taken_waits_to_be_refunded`, con el `IntegrityError` del índice de fechas);
  MJ6 (sin `await self.unit_of_work.rollback()`) → `1402 passed, 61 warnings`: **vivo, como el plan lo declara**
  (`plan.md:152`, 158-161, 956-957: solo PostgreSQL aborta la transacción; lo prueba PG6); MJ7 (`confirmed` entre los
  estados) → `1 failed, 1401 passed, 61 warnings` (`…second_approval…`, que muere en
  `uq_payment_attempt_one_kept_approval`, la red de la base que P6 caso 2 nombra); MJ8 (sin el `return` del aviso
  `pending`) → `1 failed, 1401 passed, 61 warnings` (`…has_not_ended_changes_nothing`). Las ocho cifras, iguales a la
  tabla de mutantes (`plan.md` 147-154) y a P6 (`plan.md` 399-410).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `115 files already formatted`,
  `All checks passed!`, `Success: no issues found in 110 source files`, `Analyzed 77 files, 276 dependencies.`,
  `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `TOTAL 1854 10 278 6 99.25%`, `1402 passed, 61 warnings`,
  `Compuerta superada.` Igual a "J GREEN" (`plan.md:99`), al criterio de aceptación (`plan.md:956`) y a `handoff-J.md`.
  Frente a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 · mypy 0 · 4 kept) ninguna cifra baja; frente a
  I, 36 sentencias y 12 ramas más, todas cubiertas: `payment_service.py` no aparece entre los archivos con líneas sin
  cubrir (las 10 siguen en `database.py`, `main.py:90`, `user_repository.py:95`, `schemas/user.py` y
  `tourist_services_service.py`).
- Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `2 files already formatted`; `mypy` →
  `Success: no issues found in 2 source files`.
- Verificación final (no es la última fase; solo los comandos que J mueve, sobre `HEAD`): 3 → 3 líneas (alta, barrido y
  `confirm`) · 4 → 2 (el alta y `_may_confirm`, `payment_service.py:84`) · 13 → 1 (el `assert` de la clave foránea) ·
  14 → 2 · 15 → 0 · 19 → 32 (31 de I más `tests/test_payment_settlement.py`) · 20 → 0. Coherentes con el plan.
- AGENTS §3 y §5: el servicio cierra su transacción con `UnitOfWork` y audita cada cambio con `SYSTEM_ACTOR` y
  `changed_fields` (ADR-0021, ADR-0030); sin excepciones de dominio nuevas, sin esquema ni variables nuevas. Tests sin
  mocks (el adaptador falso real firma cada aviso; solo se fija el reloj de las reglas), con las fábricas de
  `conftest.py`; ninguna aserción sobre texto en español; cada test relee el estado guardado y las filas de auditoría.

## Auditoría Fase K — 2026-12-19
**Veredicto Fase K: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío antes y después de la auditoría. `git log`: `20920a9` (fase) y `890a8d2` (progreso)
  encima de `9c73105` (auditoría de J); el padre de `20920a9` es `9c73105`, sin commits ajenos entre medias (E5, nota 6:
  el Anexo K no toca los dos archivos de la enmienda).
- `progress.json`: JSON válido; `Fase_K` `completed` con `20920a9`, que `git show --stat` confirma (los cuatro archivos
  de la fase, `267 insertions(+), 2 deletions(-)`); `current_target` `Fase_L`; `last_handoff` de K; `edit_rules` y
  `allowed_statuses` sin cambios (`git show 890a8d2 -- progress.json` toca solo esas tres claves y `Fase_K`).
- Mensaje del commit: idéntico al de `plan.md` 1000-1013 (`diff` del bloque sin la sangría contra
  `git log -1 --format=%B 20920a9` → sin diferencias).
- Diff contra el Anexo K: el bloque `diff` de `plan.md` 5445-5768, aplicado con `git -c core.autocrlf=false apply`
  sobre una copia `git archive 20920a9^` fuera del repo, deja la copia igual a `git archive 20920a9` (`diff -r -q` vacío);
  las cuatro líneas `index` del commit son las del Anexo (`0000000..55d8f37`, `1e6b8b6..4205713`, `0000000..568b9e6`,
  `479f010..901e9a1`). Archivos tocados = los cuatro de la fase (`plan.md:986-987`). "Cambios exactos": la ruta pública
  lee `await request.body()` y responde `MessageResponse` con la constante `EVENT_RECEIVED`
  (`app/api/routers/payment.py:11,15-36`); `include_router(payment.router, prefix="/pagos")` (`app/main.py:230`); en el
  inventario, `("POST", "/pagos/eventos")` en `PUBLIC_ROUTES` y su 400 en `_ANONYMOUS_ON_PUBLIC_ROUTE`
  (`tests/test_route_guards.py:106,125`).
- Tests (RED primero), re-ejecutado en una copia `git archive 20920a9^` con solo los `tests/*` del Anexo aplicados:
  `12 failed, 1401 passed, 61 warnings`, igual a `plan.md:995` y a "K RED" (`plan.md:100`): los 10 de
  `tests/test_payment_webhook_route.py` (los casos de `plan.md:991-994`, contados por nombre y parámetro) y 2 del
  inventario (`test_every_route_is_listed_as_protected_or_public`,
  `test_public_route_answers_without_token[POST /pagos/eventos]`). Los 12 pasan en la compuerta.
- Mutantes, cada uno en su copia `git archive 20920a9` fuera del repo, sobre `app/api/routers/payment.py`, `pytest -q`
  completo: MK1 (`status_code=202` en el decorador) → `6 failed, 1407 passed, 61 warnings` (los seis del webhook que
  esperan 200); MK2 (`json.dumps(await request.json()).encode()` en vez de `await request.body()`) →
  `2 failed, 1411 passed, 61 warnings` (`test_the_signature_covers_the_body_exactly_as_it_arrived` y
  `test_public_route_answers_without_token[POST /pagos/eventos]`). Las dos cifras, iguales a la tabla de mutantes
  (`plan.md:155-156`) y a P3 (d) y (e) (`plan.md:322-327`); el test del cuerpo compacto con CRLF mata MK2, como P3 (e)
  dice que debía.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `117 files already formatted`,
  `All checks passed!`, `Success: no issues found in 112 source files`, `Analyzed 78 files, 281 dependencies.`,
  `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `TOTAL 1866 10 278 6 99.25%`, `1413 passed, 61 warnings`,
  `Compuerta superada.` Igual a "K GREEN" (`plan.md:101`), al criterio de aceptación (`plan.md:996`) y a `handoff-K.md`.
  Frente a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 · mypy 0 · 4 kept) ninguna cifra baja; frente a
  J, 12 sentencias más, todas cubiertas (`app/api/routers/payment.py` no aparece entre los archivos con líneas sin
  cubrir; las 10 siguen en `database.py`, `main.py:90`, `user_repository.py:95`, `schemas/user.py` y
  `tourist_services_service.py`).
- Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `4 files already formatted`; `mypy` →
  `Success: no issues found in 4 source files`.
- Verificación final (no es la última fase; solo los comandos que K mueve, sobre `HEAD`): 2 → 8 · 6 → 53 · 7 → 20 ·
  11 → 16 · 16 → 5 · 19 → 34 (32 de J más el router y `tests/test_payment_webhook_route.py`; L suma sus tres) ·
  20 → 0 · 1 → 779 (E5, nota 5) · 5 → 3 (lo baja L). Coherentes con el plan.
- AGENTS §3 y §5: el router solo orquesta (pasa cabeceras y cuerpo al servicio y arma la respuesta con su constante,
  ADR-0024); ruta nueva inventariada (ADR-0012, punto 4) como pública con su código anónimo; sin excepciones de dominio,
  esquema ni variables nuevas; sin lista de IP (fuera de alcance, `plan.md:997`). Tests sin mocks (el adaptador falso
  real firma cada aviso; solo se fija el reloj de las reglas), con las fábricas de `conftest.py`; ninguna aserción
  sobre texto en español (el 400 se comprueba por código, claves y tipo de `detail`); cada test comprueba el estado
  guardado (intentos, reservas por `/reservas/mias`, filas de auditoría).

## Auditoría Fase L — 2026-12-19
**Veredicto Fase L: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada punto del protocolo:

- Árbol: `git status --short` vacío antes de la auditoría. `git log`: `cbabed3` (fase) y `1daefe8` (progreso), encima
  de `b6ec161` (auditoría de K).
- `progress.json`: `Fase_L` `completed` con `cbabed3`; `git show --stat cbabed3` existe y toca solo
  `app/schemas/reservation.py` (4 ++--), `app/services/reservation_service.py` (7 +++---) y
  `tests/test_reservation_counts.py` (7 +++---), `3 files changed, 10 insertions(+), 8 deletions(-)`: los tres de
  `plan.md:1017-1018`, ninguno más. `current_target` pasa de `Fase_L` a `null` (no hay fase siguiente; `1daefe8`);
  `last_handoff` presente y de L; `edit_rules` y `allowed_statuses` intactos; JSON válido.
- Mensaje de commit: idéntico al bloque de `plan.md:1023-1036` (asunto, cuerpo, viñetas y `Co-Authored-By`).
- Anexo L (`plan.md:5773-5824`, sin las cercas) frente a `git diff cbabed3~1 cbabed3`: `diff` sin diferencias, líneas
  `index` incluidas (`7efd924..63ef2d6`, `9d2166f..cd0a174`, `c34d8fc..2ae95e3`): la imagen previa es la del plan y el
  resultado es byte a byte el del Anexo. Ningún `\r` en `git show cbabed3`. Solo docstrings: ninguna línea de código ni
  de aserción cambia (`plan.md:1019`); ningún otro texto ("Fuera de alcance", `plan.md:1022`). Ningún otro commit desde
  la auditoría de H toca esos tres archivos.
- Tests (RED primero): ninguno nuevo por plan (`plan.md:1020`). Patrón 4 (comando 5 de la Verificación final) → `0`; el
  RED de 3 líneas es el de `handoff-L.md` y el que mide la auditoría de K (`5 → 3`). Un `grep` más amplio
  (`no payment|payments exist|before payment|until payments|without payment` en `app` y `tests`) tampoco da nada.
- Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `3 files already formatted`; `mypy` →
  `Success: no issues found in 3 source files`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `117 files already formatted`,
  `All checks passed!`, `Success: no issues found in 112 source files`, `Analyzed 78 files, 281 dependencies.`,
  `Contracts: 4 kept, 0 broken.`, `Documentación coherente`, `TOTAL 1866 10 278 6 99.25%`,
  `1413 passed, 61 warnings`, `Compuerta superada.` Igual a las cifras de K (criterio de aceptación,
  `plan.md:1021`), a `handoff-L.md` y al comando 18. Frente a la línea base de `verificacion.md` (1263 · 99,15 % ·
  ruff 0 · mypy 0 · 4 kept) ninguna cifra baja.
- Verificación final completa (`plan.md:1392-1448`; L es la última fase), en Git Bash desde la raíz sobre `1daefe8`:
  1 → `779` (E5, nota 5; el cuerpo dice 774) · 2 → `8` · 3 → 3 líneas (`reservation_repository.py:260` confirmed,
  `:279` expired, `reservation_service.py:162` pending) · 4 → 2 líneas (`payment_service.py:84`, `_may_confirm`, y
  `reservation_service.py:162`, el alta) · 5 → `0` · 6 → `53` · 7 → `20` · 8 →
  `alembic/versions/b16d2a7c4e91_payment_attempts.py` y `0` · 9 → `0` · 10 → `2` · 11 → `16` · 12 → `2` y `2` ·
  13 → `1` · 14 → `2` · 15 → `0` · 16 → `5` · 17 → `1` · 18 → la compuerta de arriba · 19 → `37` (por estado:
  app 17, 8 nuevos; tests 14, 7 nuevos; alembic 1 nuevo; docs/adr 2, 1 nuevo; `.env.example`, `conftest.py` y
  `pyproject.toml`, igual a la "Regla de alcance", `plan.md:602-604`) · 20 → `0` · 21 → `b16d2a7c4e91 (head)`, exit 0,
  en una copia `git archive HEAD` fuera del repo, sin `.env` (`ls` → `No such file or directory`), con
  `DATABASE_URL="sqlite+aiosqlite:///./heads.db"` y el Python del `venv/` · 22 → `4`. Los 22 dan lo del plan.
- AGENTS §4 y §5: texto en inglés; las tres frases nuevas son ciertas en el código (`confirm` escribe `confirmed`,
  `reservation_repository.py:260`; `_may_confirm` admite `expired`, `payment_service.py:84`, que es el revivir de
  ADR-0034); ningún test, mock ni aserción cambia.
- Fuera del alcance de la auditoría: la ronda de David contra PostgreSQL (PG0 a PG-fin, `plan.md:1039`) va después del
  commit de L y no está hecha; los residuales R1 a R11 del plan siguen siendo de David y no de ninguna fase.
