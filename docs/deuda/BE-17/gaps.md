# Gaps — BE-17

## Auditoría Fase A — 2026-12-14
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: al empezar, HEAD `1c3d172`, con `docs/bitacora/2026-12-14.md` modificado y `docs/commit-msg.txt` sin
  seguimiento, de otra sesión, fuera de los dos commits de la fase. No los toqué. Durante la auditoría, esa sesión
  commiteó `e9fb7a9` (`docs(bitacora): log the contrast of the approved BE-17 plan`, hijo de `1c3d172`, un solo
  archivo: `docs/bitacora/2026-12-14.md`, `46 +`). Después, `git status --short` sale vacío. No es de la fase y no
  cuenta como hallazgo.
- Commit de la fase: `git show --stat f33b3d5`, padre `15f9cf8` (el commit del plan aprobado). Toca dos archivos, los
  de "Archivos (2)" de la Fase A: `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md`
  (`119 +`) y `docs/adr/0002-modelo-de-reservas.md` (`4 +-`, solo su línea de estado). `git diff --name-status
  15f9cf8 1c3d172`: esos dos, más `handoff-Fase_A.md` y `progress.json`. ADR-0028, AGENTS.md, CONTEXT, PLAN y backlog
  no cambian. `plan.md` no cambia desde `15f9cf8`.
- Contenido: extraje a un directorio temporal el bloque del Anexo A (`plan.md:1280-1419`, 140 líneas) y lo apliqué con
  `git -c core.autocrlf=false apply --check -v` y `apply` sobre `git archive 15f9cf8 docs/adr`, sin error.
  `grep -c "<fecha>"` dio `1` y `1`. Sustituí `<fecha>` por `14 dic 2026`, la fecha de la línea Estado de la
  cabecera (`plan.md:7`) y de E2, nota 5 (`plan.md:4799`). Después, `cmp` contra `git show f33b3d5:<archivo>`: los
  dos idénticos. El árbol de trabajo coincide con el commit. En el repo, `grep -c "<fecha>"` da `0` y `0`, y
  `grep -c $'\r'` da `0` y `0`.
- Enmiendas presentes en ADR-0031:
  - E2, punto 2: los dos extremos son obligatorios e incluidos, y sin uno la ruta responde 422 (línea 40).
  - E1, decisión 6: el nombre actual del paquete en los dos listados (línea 58).
  - Hallazgo 3 del contraste: "un día de Colombia" solo para el día de creación (línea 55).
  - Línea 3: `aceptado (David, 14 dic 2026, al aprobar el plan de BE-17)`.
  - ADR-0002, línea 5: `ADR-0031** (14 dic 2026): calcular la disponibilidad no vence ninguna reserva.`
- Mensaje de commit: lo comparé con `diff` contra `plan.md:534-551` sin la sangría de dos espacios. Es idéntico, con
  el trailer `Co-Authored-By` incluido. La única diferencia es la línea vacía final que añade `git log --format=%B`.
- `progress.json` (commit `1c3d172`): el JSON es válido. `Fase_A` está `completed` con commit `f33b3d5`, un hash real
  según `git show --stat`. `current_target` es `Fase_B`. `last_handoff` está presente. `allowed_statuses` y
  `edit_rules` no cambian en `git diff 15f9cf8 1c3d172`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3, exit 0 en el primer intento,
  sin bloqueo de Application Control): `91 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1111 passed, 45 warnings` ·
  `TOTAL 1422 10 214 6 99.02%`. Coincide con tres fuentes:
  - la línea base de `verificacion.md:185-211` (1111 passed, 99,02 %, ruff 0 en 91, mypy 0 en 86, 4 kept);
  - la fila "A (ADR-0031, ADR-0002; E1)" de "Qué medí" (`plan.md:96`);
  - lo que pegó el handoff.
- Tests: la fase no los exige (documentación fuera de `check_docs`). No toca ningún `.py`, así que `ruff` y `mypy`
  sobre archivos tocados no aplican. No es la última fase, así que la "Verificación final" todavía no se ejecuta.

## Auditoría Fase B — 2026-12-14
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `47268e7`; `git status --short` vacío al empezar y al terminar (las copias de trabajo de esta auditoría
  van fuera del repo, en `%TEMP%`).
- Commit de la fase: `git show --stat a2c8493`, padre `6722010` (la auditoría de A). Toca dos archivos, los de
  "Archivos (2)" de la Fase B: `app/services/availability_rules.py` (`54 +++…--`) y `tests/test_availability_rules.py`
  (`99 +++…-`), `2 files changed, 149 insertions(+), 4 deletions(-)`. `git diff --name-status 6722010 HEAD`: esos dos,
  más `handoff-Fase_B.md` y `progress.json` (commit `47268e7`). `git diff a2c8493 HEAD -- app tests` vacío.
  `plan.md` no cambia desde `15f9cf8`.
- Contenido: extraje el bloque del Anexo B (`plan.md:1425-1626`, 202 líneas) a un directorio temporal y lo apliqué con
  `git -c core.autocrlf=false apply --check -v` y `apply` sobre `git archive 6722010` de los dos archivos, sin error.
  `cmp` contra `git show a2c8493:<archivo>` y contra el árbol de trabajo: los dos idénticos. `grep -c $'\r'` → `0` y
  `0`. Las enmiendas no mueven el Anexo B (E2, nota 4: "B y D, idénticos").
- Cambios exactos presentes: `bookable_span(today, min_lead_days)` (`availability_rules.py:131-145`);
  `check_reservation_day` la usa sin cambiar sus dos textos (`:120-128`); `open_days(mode, windows, requested,
  bookable, held)` recorre solo la intersección (`:148-175`); el import gana `Collection` (`:9`).
- Mensaje de commit: comparado con `diff` contra `plan.md:570-586` sin la sangría de dos espacios. Es idéntico, con el
  trailer `Co-Authored-By`; la única diferencia es la línea vacía final que añade `git log --format=%B` (el objeto,
  leído con `git cat-file commit`, termina en un solo `\n`).
- `progress.json` (commit `47268e7`): JSON válido. `Fase_B` está `completed` con commit `a2c8493`, hash real según
  `git show --stat`. `current_target` pasa de `Fase_B` a `Fase_C`. `last_handoff` presente. `allowed_statuses` y
  `edit_rules` no cambian en `git diff 6722010 47268e7`.
- Tests (RED primero): los 13 casos del plan existen y pasan (`-k` sobre los cuatro tests nuevos: `13 passed, 36
  deselected`): 2 de `bookable_span` (1 y 3 días), 7 de rango (`from-yesterday…`, `past-the-horizon…`,
  `a-month-in-the-past`, `a-month-past-the-horizon`, `only-today`, `only-tomorrow`, `years-give-the-span`), franjas y
  días ocupados, los dos mal formados y la antelación mayor que el horizonte. RED reproducido en una copia de
  `6722010` (sin `.env`) con solo `--include="tests/*"`: `ImportError: cannot import name 'bookable_span'` (ruta dentro
  de la copia) · `Interrupted: 1 error during collection`; con `--continue-on-collection-errors`:
  `1075 passed, 45 warnings, 1 error`. Lo que espera el plan.
- Criterio de aceptación:
  - compuerta en 0 con `1124 passed`, 99,03 %, mypy 86 (abajo);
  - los tests de `check_reservation_day` no se tocan: las únicas líneas que el diff quita del test son la docstring
    del módulo;
  - MB1–MB5 muertos, re-ejecutados por mí, cada uno en su copia de `git archive a2c8493` (sin `.env`), suite completa
    con `pytest -q --no-cov`, uno tras otro, con las cifras de la tabla del plan (`plan.md:445-449`):

    | Mutante | Resultado |
    |---|---|
    | MB1 | `6 failed, 1118 passed` (4 de reglas, `test_reservation_service.py`, `test_reservations.py`) |
    | MB2 | `1 failed, 1123 passed` |
    | MB3 | `7 failed, 1117 passed` |
    | MB4 | `3 failed, 1121 passed` |
    | MB5 | `4 failed, 1120 passed` |

    MB1 cae también en los tests de `POST /reservas/`: el alta juzga con `bookable_span`.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3, exit 0 en el primer intento,
  sin `DLL load failed` ni bloqueo de Application Control): `91 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1124 passed, 45 warnings` ·
  `TOTAL 1430 10 214 6 99.03%`. Las 10 líneas sin cubrir son las de la línea base; `availability_rules.py` queda al
  100 %. Coincide con la fila "B GREEN (E1)" (`plan.md:98`), con el criterio de aceptación y con lo que pegó el
  handoff. Contra la línea base (`verificacion.md:185-211`): tests 1111 → 1124, cobertura 99,02 % → 99,03 %, 4 → 4
  kept, ruff 0 y mypy 0.
- Archivos tocados: `python -m ruff check` → `All checks passed!`; `ruff format --check` → `2 files already
  formatted`; `python -m mypy` → `Success: no issues found in 2 source files`.
- AGENTS.md: funciones puras en `app/services`, sin FastAPI ni Starlette; docstrings Google en inglés; ninguna
  excepción de dominio nueva; tests sin mocks ni usuarios ni tokens, sin aserciones sobre texto en español.
- No es la última fase, así que la "Verificación final" todavía no se ejecuta.
