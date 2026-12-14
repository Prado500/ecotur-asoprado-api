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

## Auditoría Fase C — 2026-12-14
**Veredicto Fase C: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase C — El comando 17 de la "Verificación final" (`grep -rl "persist_reservation" tests | wc -l` → 5,
`plan.md:1185-1186`) no filtra por extensión y cuenta también los `.pyc` de `tests/__pycache__/`. Esos archivos los
ignora git (`.gitignore:2`), pero existen en el repo después de cualquier corrida de `pytest`; las copias en que se
midió el plan no los tenían. Quien audite la fase K debe leer la cifra con `--include=*.py` o descontar los `.pyc`.
No pide cambiar código ni nada de esta fase. — Medido hoy en el repo, después de la compuerta:
`grep -rl "persist_reservation" tests | wc -l` → `4` (`conftest.py`, `test_reservation_availability.py` y sus dos
`.pyc`); con `--include=*.py` → `2`. Los demás comandos que recorren directorios llevan `--include=*.py` o leen
archivos concretos; el 2 da `23` con y sin `--include`.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `ac77ece`; `git status --short` vacío al empezar y al terminar. Las copias de trabajo de esta auditoría
  van fuera del repo, en `%TEMP%\be17c-audit`, sacadas con `git archive` (sin `.env`).
- Commit de la fase: `git show --stat 623d716`, padre `7bed502` (la auditoría de B). Toca los cuatro archivos de
  "Archivos (4)" de la Fase C: `app/repositories/reservation_repository.py` (`23 +`),
  `app/services/reservation_service.py` (`39 +`, `2 -`), `tests/conftest.py` (`115 +`, `1 -`) y
  `tests/test_reservation_availability.py` (nuevo, `203 +`); `4 files changed, 380 insertions(+), 3 deletions(-)`.
  - `git diff --name-status 7bed502 HEAD` da esos cuatro, más `handoff-Fase_C.md` y `progress.json` (commit
    `ac77ece`, hijo de `623d716`).
  - `git diff 623d716 HEAD -- app tests` sale vacío.
  - `plan.md` no cambia desde `15f9cf8`.
  - `git diff --check 7bed502 623d716` no da errores.
- Contenido: extraje el bloque del Anexo C (`plan.md:1632-2062`, 431 líneas) a un directorio temporal.
  - `diff` contra `git diff 7bed502 623d716` no da diferencias: es idéntico byte a byte, con las líneas `index`.
  - `git -c core.autocrlf=false apply --check -v` y `apply` sobre `git archive 7bed502` de los tres archivos que
    existían aplican sin error.
  - `cmp` compara los cuatro archivos resultantes con `git show 623d716:<archivo>` y con el árbol de trabajo: son
    idénticos.
  - Ningún `\r`: lo conté con Python, porque `grep -c $'\r'` en Git Bash cuenta cada línea; `git ls-files --eol` da
    `i/lf w/lf`.
  - E1 mueve el Anexo C solo en la fábrica: el parámetro `name` de `persist_package`, que está en el diff.
- Cambios exactos presentes:
  - `held_days(service_id, first_day, last_day, now)` (`reservation_repository.py:159-180`) hace
    `select(Reservation.reservation_date)` con `_holds_its_date(now)`, sin `selectinload` ni ningún turista.
  - `available_days` (`reservation_service.py:193-228`):
    - busca con `get_service_by_id(service_id)`, sin `include_deleted`;
    - lanza `NotFoundError(detail="Paquete no encontrado.")`, el mismo texto que el alta (`:103`);
    - un paquete inactivo devuelve `[]`;
    - llama a `bookable_span(colombia_today(), min_lead_days)`, después a `held_days` sobre ese tramo y después a
      `open_days`.
  - `available_days` no vence, no confirma ni audita. Estos comandos de la Verificación final dan las cifras de
    antes:
    - comando 13: `expire_overdue` en `app/` → `2`; `unit_of_work.commit()` en el servicio → `1`;
    - comando 14: `include_deleted` → `0`;
    - comando 10: `ReservationStatus.pending` fuera del repositorio → `1`;
    - comando 11: `Reservation.status` fuera del repositorio → `0`;
    - comando 16: `datetime.now` → `9`.
  - El comando 6, en el punto intermedio que le toca a C, da `8` métodos en el repositorio (eran 7) y `4` en el
    servicio (eran 3).
  - `tests/conftest.py:315-417` lleva tres fixtures:
    - `persist_package`, con `name` opcional, por defecto el mismo para todos (E1);
    - `persist_reservation`;
    - `reservation_service`, con los cinco argumentos con que lo construye `get_reservation_service`
      (`app/api/dependencies.py:91`).
  - Los cinco archivos de tests con fábrica propia no cambian: en `tests/`, el diff toca solo esos dos archivos.
  - Ninguna ruta llama todavía a `available_days` (la ruta es de la fase D): el comando 5 da `0`.
- Mensaje de commit: comparé `git cat-file commit 623d716` sin la cabecera con `plan.md:608-627` sin la sangría de
  dos espacios. Son idénticos byte a byte (1045 bytes), con el trailer `Co-Authored-By`.
- `progress.json` (commit `ac77ece`): el JSON es válido.
  - `Fase_C` está `completed` con commit `623d716`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_C` a `Fase_D`, y `last_handoff` está presente.
  - En `git diff 7bed502 ac77ece` solo cambian esas cuatro líneas; `allowed_statuses` y `edit_rules` no cambian.
- Tests (RED primero): los 19 casos del plan existen y pasan. `pytest tests/test_reservation_availability.py -rA` da
  `19 passed`:
  - `test_an_active_package_opens_every_bookable_day_of_the_range`;
  - los cinco estados de `test_only_a_live_reservation_holds_its_day`;
  - `test_the_query_marks_nothing_and_audits_nothing`;
  - `test_a_reservation_of_another_package_holds_nothing_here`;
  - `test_a_package_in_date_ranges_opens_only_the_days_of_its_windows`;
  - `test_the_lead_time_is_the_package_own`;
  - los tres rangos de `test_a_range_out_of_the_bookable_days_is_empty`;
  - `test_years_of_range_give_the_days_up_to_the_horizon`;
  - los tres de `test_an_inactive_or_malformed_package_has_no_open_day`;
  - `test_a_package_in_the_recycle_bin_is_not_found_as_one_that_does_not_exist`;
  - `test_today_is_the_date_in_colombia`.
- RED reproducido en una copia de `7bed502` con solo `--include="tests/*"`: `19 failed, 1124 passed, 45 warnings`. Las
  19 líneas `E` son `AttributeError: 'ReservationService' object has no attribute 'available_days'`, y ningún
  `FAILED` cae fuera del módulo nuevo. Es lo que espera el plan.
- Las copias importan su propio `app`. Lo comprobé con una sonda: un test `assert False, app.__file__` en una copia
  imprime `C:\Users\dalde\AppData\Local\Temp\be17c-audit\probe\app\__init__.py`. Cada corrida tiene cwd y
  `PYTHONPATH` = su copia.
- Criterio de aceptación: la compuerta (abajo) y MC1–MC7 muertos. Volví a correr los siete, cada uno en su copia de
  `git archive 623d716`, con la suite completa (`pytest -q --no-cov`), uno tras otro. Dan las cifras y los tests de la
  tabla del plan (`plan.md:450-456`):

  | Mutante | Resultado | Lo mata |
  |---|---|---|
  | MC1 (`held_days` sin `_holds_its_date`) | `4 failed, 1139 passed` | `[pending-ended-now]`, `[expired]`, `[cancelled]`, `test_the_query_marks_nothing_and_audits_nothing` |
  | MC2 (`held_days` por la columna) | `2 failed, 1141 passed` | `[pending-ended-now]`, `test_the_query_marks_nothing_and_audits_nothing` |
  | MC3 (sin mirar `is_available`) | `1 failed, 1142 passed` | `test_an_inactive_or_malformed_package_has_no_open_day[inactive]` |
  | MC4 (`include_deleted=True`) | `1 failed, 1142 passed` | `test_a_package_in_the_recycle_bin_is_not_found_as_one_that_does_not_exist` |
  | MC5 (`expire_overdue` y `commit()` antes) | `1 failed, 1142 passed` | `test_the_query_marks_nothing_and_audits_nothing` |
  | MC6 (`held_days` de todos los paquetes) | `1 failed, 1142 passed` | `test_a_reservation_of_another_package_holds_nothing_here` |
  | MC7 (el hoy en UTC) | `1 failed, 1142 passed` | `test_today_is_the_date_in_colombia` |

- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `92 files already formatted` · `All checks passed!` · `Success: no issues found in 87 source files` ·
    `Analyzed 65 files, 200 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1143 passed, 45 warnings` · `TOTAL 1443 10 218 6 99.04%`.
  - Las 10 líneas sin cubrir son las de la línea base. `reservation_repository.py` y `reservation_service.py` quedan
    al 100 %.
  - Coincide con la fila "C GREEN (E1)" (`plan.md:100`), con el criterio de aceptación (`plan.md:604`) y con lo que
    pegó el handoff.
  - Contra la línea base (`verificacion.md:185-211`): tests de 1111 a 1143, cobertura de 99,02 % a 99,04 %, 4 → 4
    kept, ruff 0 y mypy 0.
- Archivos tocados, aparte: `python -m ruff check` → `All checks passed!`; `ruff format --check` →
  `4 files already formatted`; `python -m mypy` → `Success: no issues found in 4 source files`.
- AGENTS.md:
  - El repositorio solo lee: no hay `commit()`.
  - El servicio no importa FastAPI ni Starlette (contrato KEPT).
  - No hay excepción de dominio nueva: `NotFoundError` ya está registrada.
  - El lector decide con `_holds_its_date`, la definición única de reserva viva (A8, ADR-0028).
  - Docstrings Google en inglés.
  - Los tests no usan mocks: el reloj es un `monkeypatch` de `availability_rules.utc_now`.
  - Paquetes, reservas, usuarios y servicio salen de las fábricas de `tests/conftest.py`.
  - Ninguna aserción sobre texto en español: la papelera compara entre sí el `detail` de dos excepciones.
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 5, 6, 10, 11, 13,
  14, 16 y 17 se corrieron como evidencia de esta fase.
