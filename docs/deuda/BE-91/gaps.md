# Gaps — BE-91

## Auditoría Fase A — 2026-12-22
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este archivo; HEAD `dd4e9e2` (registro) sobre `abf1e7d` (fase A),
  cuyo padre es `30158e8` (la aprobación con E1).
- `progress.json`: `Fase_A` `completed` con `commit` `abf1e7d`, que `git show --stat` confirma (3 archivos, 153+/2-);
  `current_target` `Fase_B`; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Contenido: sobre una copia de `30158e8` fuera del repositorio se aplicaron el Anexo A, el parche de la nota 3 de E1 y
  `<fecha>` por `22 dic 2026`, en ese orden. Los tres archivos salen idénticos a los de `abf1e7d` (blobs `a6abcfa`,
  `60313fb` y `acd3fe8`). Sobre ese resultado, los Anexos B a E se aplican en orden sin error.
- Archivos: solo los tres de la fase; el registro toca solo `handoff-A.md` y `progress.json`. De ADR-0034 y ADR-0035
  solo cambia la línea de estado.
- RED/GREEN: en `30158e8` no existe `docs/adr/0036-*` y ADR-0034 no nombra ADR-0036; ahora `grep -c "ADR-0036"` da 1 y
  2, y `grep -c "<fecha>"` da 0, 0 y 0. La fase no pide tests de código.
- Citas: siete frases que ADR-0036 supersede de ADR-0034 y dos de ADR-0035 están literales en esos archivos.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar").
- Compuerta re-ejecutada por el auditor (exit 0), igual a la línea base de `verificacion.md`: 1517 passed; cobertura
  99.29% (`1950 10 298 6`); ruff format 120 archivos; ruff check 0; mypy 0 en 115; import-linter 4 kept, 0 broken.
- "Verificación final" del plan: no aplica, A no es la última fase.

## Auditoría Fase B — 2026-12-22
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `2dbdb66` (registro) sobre `a5bb602` (fase B),
  cuyo padre es `eb6992e`.
- `progress.json`: JSON válido; `Fase_B` `completed` con `commit` `a5bb602`, que `git show --stat` confirma (5 archivos,
  288+/11-); `current_target` `Fase_C`; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Contenido: el Anexo B, extraído de `plan.md` y aplicado sobre una copia de `eb6992e` fuera del repositorio, da un árbol
  idéntico al de `a5bb602` (`diff -r` vacío). E1 no cambia el Anexo B. Sobre ese resultado, los Anexos C, D y E se
  aplican en orden sin error.
- Archivos: solo los cinco de la fase; el registro toca solo `handoff-B.md` y `progress.json`.
- RED, en una copia de `eb6992e` con solo los tests del Anexo: `5 failed, 33 passed, 6 errors`, como el plan. GREEN, en
  una copia de `a5bb602`: `44 passed`.
- Mutantes, en la copia: la subida deja la referencia única (5 fallan); la bajada crea un índice normal (4); la bajada
  borra filas antes de crear el índice (2); el modelo deja la referencia única (3). Ninguno sobrevive.
- `alembic heads`: `b91e4a7c2d68 (head)`. La migración no se aplicó a ninguna base real; contra PostgreSQL solo se comprobó
  el SQL que escribe Alembic (sus tests). La base real es la ronda 1 de David.
- Invariantes: `ix_payment_attempts_gateway_transaction_id`, `uq_payment_attempt_one_kept_approval` y
  `uq_payment_attempt_one_pending` siguen únicos en el modelo y tras la subida, fijados por tests.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar").
- Compuerta re-ejecutada por el auditor (exit 0): 1526 passed (línea base 1517, +9 como el plan); cobertura 99.29%
  (`1950 10 298 6`), igual a la línea base; ruff format 121 archivos; ruff check 0; mypy 0 en 116; import-linter 4 kept,
  0 broken. `mypy` sobre los cinco archivos de la fase, 0; `ruff` con la exclusión del proyecto (`alembic/versions`), 0.
- "Verificación final" del plan: no aplica, B no es la última fase.

## Auditoría Fase C — 2026-12-22
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `6a28063` (registro) sobre `4f6f558` (fase C),
  cuyo padre es `945bfdc`. `plan.md` no cambió desde `945bfdc`.
- `progress.json`: JSON válido; `Fase_C` `completed` con `commit` `4f6f558`, que `git show --stat` confirma (2 archivos,
  88+/7-); `current_target` `Fase_D`; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Contenido: el Anexo C, extraído de `plan.md` y aplicado sobre una copia de `945bfdc` fuera del repositorio, da los
  mismos blobs que `4f6f558` (`b568d50` y `67e8052`) y ningún otro archivo distinto. E1 no cambia el Anexo C. Sobre ese
  resultado, los Anexos D y E se aplican en orden sin error.
- Archivos: solo los dos de la fase; el registro toca solo `handoff-C.md` y `progress.json`.
- RED, en una copia de `945bfdc` con solo los tests del Anexo: `4 failed, 13 passed`, como el plan (el de la primera fila
  pasa ya en RED, como el plan avisa). GREEN, en una copia de `4f6f558`: `17 passed`.
- Mutantes, en la copia: orden por id descendente (2 fallan); sin `ORDER BY` (1); sin `LIMIT` (2); sin `FOR UPDATE` (2);
  buscar por referencia y no por transacción (1); la búsqueda bloquea (1); sin `populate_existing` (1). Ninguno sobrevive.
- Criterio de aceptación: `grep -rn holds_transaction app` da su definición y su mención en el docstring de
  `lock_by_reference`; ninguna llamada. El repositorio no hace `commit()`.
- Límite, ya declarado por el plan: el bloqueo y la lectura posterior a él no se ejercitan en SQLite; aquí solo se fija el
  SQL que recibiría PostgreSQL. Lo concurrente es la ronda 1 de David.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar").
- Compuerta re-ejecutada por el auditor (exit 0): 1531 passed (línea base 1517; +9 de B y +5 de C, como el plan);
  cobertura 99.29% (`1953 10 298 6`), igual a la línea base; ruff format 121 archivos; ruff check 0; mypy 0 en 116;
  import-linter 4 kept, 0 broken. `ruff` y `mypy` sobre los dos archivos de la fase, 0.
- "Verificación final" del plan: no aplica, C no es la última fase.
