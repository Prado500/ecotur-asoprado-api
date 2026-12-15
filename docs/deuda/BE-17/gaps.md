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

## Auditoría Fase D — 2026-12-14
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `e1dccb7`; `git status --short` vacío al empezar y al terminar. Las copias de trabajo de esta auditoría
  van fuera del repo, en `%TEMP%\be17d-audit`, sacadas con `git archive` (sin `.env`). Una sonda (`assert False,
  app.__file__`) en una de ellas imprime `C:\Users\dalde\AppData\Local\Temp\be17d-audit\probe\app\__init__.py`: cada
  copia importa su propio `app` (cwd y `PYTHONPATH` = la copia).
- Commit de la fase: `git show --stat 62643e0`, padre `ef683b3` (la auditoría de C). Toca los cinco archivos de
  "Archivos (5)" de la Fase D: `app/api/routers/service.py` (`30 +-`), `app/main.py` (`2 +`),
  `app/schemas/reservation.py` (`41 +-`), `tests/test_reservation_availability.py` (`111 +`) y
  `tests/test_route_guards.py` (`2 +`); `5 files changed, 183 insertions(+), 3 deletions(-)`.
  - `git diff --name-status ef683b3 HEAD` da esos cinco, más `handoff-Fase_D.md` y `progress.json` (commit `e1dccb7`,
    hijo de `62643e0`).
  - `git diff 62643e0 HEAD -- app tests alembic` sale vacío; `alembic/` no cambia (la fase no trae migración).
  - `plan.md` no cambia desde `15f9cf8`; `git diff --check ef683b3 62643e0` no da errores.
  - `git ls-files --eol` de los cinco archivos: `i/lf w/lf`; `cmp` de cada uno contra `git show 62643e0:<archivo>`:
    idénticos.
- Contenido: extraje el bloque del Anexo D (`plan.md:2068-2339`, 272 líneas) a un directorio temporal. `diff` contra
  `git diff ef683b3 62643e0` no da diferencias: es idéntico byte a byte, con las líneas `index`. E1 y E2 no mueven el
  Anexo D (E2, nota 4: "B y D, idénticos").
- Cambios exactos presentes:
  - `AvailabilityQuery` (`app/schemas/reservation.py:70-89`): `date_from` y `date_to` obligatorios; el
    `model_validator(mode="after")` llama a `_check_order` (`:12-23`), que lanza `ValueError` si el rango termina
    antes de empezar y no juzga un extremo ausente (lo reusan F, H y J).
  - `read_availability` en `public_router` (`app/api/routers/service.py:64-85`), `response_model=list[date]`, con
    `query: Annotated[AvailabilityQuery, Query()]`; solo delega en `ReservationService.available_days`. Sin guard:
    `get_reservation_service` (`app/api/dependencies.py:91-114`) no pide usuario.
  - `field_dict` gana `date_from` y `date_to` (`app/main.py:60-61`).
  - El inventario: la ruta en `PUBLIC_ROUTES` (`tests/test_route_guards.py:98`) y con `422` en
    `_ANONYMOUS_ON_PUBLIC_ROUTE` (`:115`).
  - Comandos de la Verificación final en el punto intermedio de D: 2 → `24` decoradores (eran 23), `1` en `main.py`,
    `4` `include_router`; 4 → `4` (eran 2); 5 → `1` (era 0); 15 → `1` (era 0); 6 → `8` y `4`, como tras C; 9 → `5`;
    10 → `1`; 11 → `5` y `0`; 12 → `8` y `0`; 13 → `2` y `1`; 14 → `0`; 16 → `9` y `13`. Todos como antes salvo los
    que mueve la ruta.
- Mensaje de commit: comparé `git cat-file commit 62643e0` sin la cabecera con `plan.md:648-664` sin la sangría de
  dos espacios. Son idénticos byte a byte, con el trailer `Co-Authored-By`.
- `progress.json` (commit `e1dccb7`): el JSON es válido.
  - `Fase_D` está `completed` con commit `62643e0`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_D` a `Fase_E`, y `last_handoff` está presente.
  - En `git diff ef683b3 e1dccb7` solo cambian esas cuatro líneas; `allowed_statuses` y `edit_rules` no cambian.
- Tests (RED primero): los 9 casos HTTP y de contrato y el del inventario existen y pasan (`pytest -rA`):
  - `test_anyone_reads_the_open_days_without_signing_in`;
  - `test_the_route_marks_nothing_expired`;
  - `test_an_inactive_package_answers_an_empty_list`;
  - `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist`;
  - los tres de `test_a_malformed_range_answers_422` (`inverted`, `without-its-end`, `no-date`);
  - `test_a_range_of_years_answers_the_bookable_days`;
  - `test_the_contract_publishes_a_required_range_and_a_list_of_dates`;
  - `test_public_route_answers_without_token[GET /servicios/{service_id}/disponibilidad]`.
- RED reproducido en una copia de `ef683b3` con solo `--include="tests/*"` del Anexo D (`pytest -q --no-cov`):
  `10 failed, 1143 passed, 45 warnings`. Caen los ocho del módulo salvo la papelera, que pasa sin la ruta (los dos
  reciben el 404 de una ruta que no existe), y del inventario `test_every_route_is_listed_as_protected_or_public` y
  el caso nuevo de `test_public_route_answers_without_token`. Es lo que espera el plan (`plan.md:640-641`, fila
  "D RED (E1)").
- Criterio de aceptación: la compuerta (abajo) y los tres mutantes. Volví a correr MD1–MD3, cada uno en su copia de
  `git archive 62643e0` con una sola línea cambiada (`diff -r` contra `app/`), suite completa (`pytest -q --no-cov`),
  uno tras otro. Dan las cifras de la tabla del plan (`plan.md:457-459`):

  | Mutante | Resultado | Lo mata |
  |---|---|---|
  | MD1 (`@admin_router.get` en vez de `@public_router.get`) | `9 failed, 1144 passed, 45 warnings` | los ocho HTTP del módulo, la papelera incluida, y `test_public_route_answers_without_token[GET /servicios/{service_id}/disponibilidad]` |
  | MD2 (`check_order` sin `_check_order(...)`) | `1 failed, 1152 passed, 48 warnings` | `test_a_malformed_range_answers_422[inverted]` |
  | MD3 (`field_dict` sin `date_from` ni `date_to`) | **vivo**: `1153 passed, 49 warnings` | ninguno, como declara el plan: solo cambia un texto en español del 422, que AGENTS §5 prohíbe afirmar |

- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `92 files already formatted` · `All checks passed!` · `Success: no issues found in 87 source files` ·
    `Analyzed 65 files, 204 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1153 passed, 49 warnings` · `TOTAL 1458 10 220 6 99.05%`.
  - Las 10 líneas sin cubrir son las de la línea base; la de `main.py` pasa de 82 a 84 por las dos líneas de
    `field_dict`. Los avisos nuevos son el `StarletteDeprecationWarning` de los 422 (`backlog S5`):
    `test_reservation_availability.py` 3 y `test_route_guards.py` 6.
  - Coincide con la fila "D GREEN (E1)" (`plan.md:102`), con el criterio de aceptación (`plan.md:642-643`) y con lo
    que pegó el handoff.
  - Contra la línea base (`verificacion.md:185-211`): tests de 1111 a 1153, cobertura de 99,02 % a 99,05 %, 4 → 4
    kept, ruff 0 y mypy 0.
- Archivos tocados, aparte: `python -m ruff check` → `All checks passed!`; `ruff format --check` →
  `5 files already formatted`; `python -m mypy` → `Success: no issues found in 5 source files`.
- AGENTS.md:
  - El router solo orquesta: recibe el DTO de consulta, delega en el servicio y declara `response_model`; no devuelve
    modelos ORM ni arma textos.
  - `AvailabilityQuery` es de entrada; la salida es `list[date]`, sin DTO que herede de uno de entrada.
  - La ruta nueva está en el inventario (ADR-0012, punto 4) y sus parámetros en `field_dict` (aviso D).
  - No hay excepción de dominio nueva: el 404 es `NotFoundError`, ya registrada.
  - Docstrings Google en inglés; el único texto en español es el del `ValueError` que lee el usuario (excepción (c)
    de AGENTS §4).
  - Los tests no usan mocks: el reloj es el `monkeypatch` de `availability_rules.utc_now` de la fase C. Paquetes,
    reservas y usuarios salen de las fábricas de `tests/conftest.py`, y la petición del fixture `client`, sin token.
  - Ninguna aserción sobre texto en español: el 404 compara entre sí los cuerpos de la papelera y del id desconocido
    y sus claves; los 422 afirman `raw_field`; `tourist.cedula not in response.text` busca un número.
- PG1, pendiente; no es hallazgo de esta fase. El plan lo pone después del commit de D y a cargo de David
  (`plan.md:645`, `:913`, `:1016`; E2, nota 7), con su salida literal a la bitácora y a `handoff-Fase_D.md`
  (`plan.md:923-924`). Al auditar no hay salida de PG1 en el repo: `grep -n "PG1" docs/bitacora/2026-12-14.md` solo
  da líneas del plan y del contraste, y el handoff lo declara pendiente (`handoff-Fase_D.md:133-135`).
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 2, 4, 5, 6, 9, 10,
  11, 12, 13, 14, 15 y 16 se corrieron como evidencia de esta fase.

## Auditoría Fase E — 2026-12-14
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `f3c1e33`; `git status --short` vacío al empezar y al terminar. Las copias de esta auditoría van fuera
  del repo, en `%TEMP%\be17e-audit`, sacadas con `git archive` (sin `.env`). Una sonda (`assert False, app.__file__`)
  en la copia de `fc15e20` imprime `C:\Users\dalde\AppData\Local\Temp\be17e-audit\probe\app\__init__.py`: cada copia
  importa su propio `app` (cwd y `PYTHONPATH` = la copia).
- Commit de la fase: `git show --stat fc15e20`, padre `2e424fc` (el PG1 de David, commit de la sesión Mentor, no de
  la fase). Toca los cuatro archivos de "Archivos (4)" de la Fase E: `app/models/reservation.py` (`25 +-`),
  `app/repositories/reservation_repository.py` (`138 +-`), `app/services/reservation_service.py` (`32 +-`) y
  `tests/test_own_reservations.py` (`222 +`, nuevo); `4 files changed, 412 insertions(+), 5 deletions(-)`.
  - `git diff --name-status 2e424fc HEAD` da esos cuatro, más `handoff-Fase_E.md` y `progress.json` (commit
    `f3c1e33`, hijo de `fc15e20`).
  - `alembic/` no cambia (`git diff --stat 2e424fc HEAD -- alembic` vacío): la relación de E1 no trae columna ni
    migración.
  - `plan.md` no cambia desde `15f9cf8`; `git diff --check 2e424fc fc15e20` no da errores.
  - `git ls-files --eol` de los cuatro archivos: `i/lf w/lf`; `cmp` de cada uno contra `git show fc15e20:<archivo>`:
    idénticos.
- Contenido: extraje el bloque del Anexo E (`plan.md:2345-2843`, 499 líneas) a un directorio temporal. `diff` contra
  `git diff 2e424fc fc15e20` no da diferencias: es idéntico byte a byte, con las líneas `index` (`17c1e7b`, `bd5b7e3`,
  `5e1aab6`, `5200ad0`).
- Cambios exactos presentes:
  - `ReservationGroup` (`app/models/reservation.py:39-56`), sin columna; `service: Mapped[TouristService] =
    relationship()` (`:109`), sin `back_populates` (E1); la docstring de `Reservation` la nombra.
  - En el repositorio: `ListedReservation`; `_window_ended` escrita con `not_(_holds_its_date(now))` (`:59`);
    `_expired_in_fact`; `_in_group`; `_group_order`; `list_of_tourist` con `selectinload(Reservation.service)`
    (`:291`); `_listed`, una sola consulta.
  - `ReservationService.own_reservations` lee `colombia_today()` y `utc_now()` de `availability_rules`.
  - `expires_at` es `Mapped[datetime]` (NOT NULL), así que `not_(_holds_its_date(now))` no deja una `pending` sin
    grupo por un `NULL`.
  - Comandos de la Verificación final en el punto intermedio de E: 6 → `10` y `5`; 7 → `26`; 8 → `0` y `0`; 9 → `5`;
    10 → `1`; 11 → `8` y `0`; 13 → `2` y `1`; 14 → `0`; 16 → `9` y `13`; 17 → `3` fuentes `.py` con
    `persist_reservation` en `tests/`; 21 → `1`, `1` y `0` (`service_name` llega en F); 22 → `0`. Todos como antes
    salvo los que mueve la fase.
- Mensaje de commit: comparé `git log -1 --format=%B fc15e20`, sin la línea vacía final, con `plan.md:689-707` sin
  la sangría de dos espacios. Son idénticos, con el trailer `Co-Authored-By`.
- `progress.json` (commit `f3c1e33`): el JSON es válido.
  - `Fase_E` está `completed` con commit `fc15e20`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_E` a `Fase_F`, y `last_handoff` está presente.
  - En `git show f3c1e33 -- docs/deuda/BE-17/progress.json` solo cambian esas cuatro líneas; `allowed_statuses` y
    `edit_rules` no cambian.
- Tests (RED primero): los 12 casos existen y pasan (`pytest tests/test_own_reservations.py -rA --no-cov`,
  `12 passed`): los cuatro de `test_each_reservation_is_in_one_group_and_only_one` (`upcoming`, `past`, `cancelled`,
  `expired`); `test_an_ended_pending_reservation_shows_as_expired_and_stays_pending`; los dos de
  `test_a_pending_reservation_is_upcoming_while_payable` (`a-second-left`, `ended-now`);
  `test_a_tourist_never_reads_another_tourist_reservations`;
  `test_upcoming_come_soonest_first_and_the_rest_latest_first`;
  `test_pages_follow_the_order_without_repeating_or_skipping`; `test_today_is_the_date_in_colombia`;
  `test_each_row_comes_with_its_own_package_loaded` (con `expunge_all`).
- RED reproducido en una copia de `2e424fc` con solo `--include="tests/*"` del Anexo E (`pytest -q --no-cov`):
  `ImportError: cannot import name 'ReservationGroup' from 'app.models.reservation'` e
  `Interrupted: 1 error during collection`. Con `--continue-on-collection-errors`: `1153 passed, 49 warnings,
  1 error`. Es lo que espera el plan (`plan.md:683-684`, fila "E RED (E1)", `plan.md:103`).
- Criterio de aceptación: la compuerta (abajo) y los ocho mutantes. Volví a correr ME1–ME8, cada uno en su copia de
  `git archive fc15e20` con un solo cambio (`diff -r` contra la copia limpia: solo la línea mutada; `tests/` sin
  diferencias), suite completa (`pytest -q --no-cov`), de cuatro en cuatro. Todos muertos, con las cifras de la tabla
  del plan (`plan.md:460-467`):

  | Mutante | Cambio | Resultado | Lo mata |
  |---|---|---|---|
  | ME1 | `_window_ended` con `Reservation.expires_at < now` | `3 failed, 1162 passed` | `[expired]`, `test_an_ended_pending_…`, `test_a_pending_…[ended-now]` |
  | ME2 | el grupo `expired` por la columna | `3 failed, 1162 passed` | los mismos tres |
  | ME3 | próximas `> today`, pasadas `<= today` | `4 failed, 1161 passed` | `[upcoming]`, `[past]`, `test_pages_…`, `test_today_is_the_date_in_colombia` |
  | ME4 | `own_reservations` con `utc_now().date()` | `1 failed, 1164 passed` | `test_today_is_the_date_in_colombia` |
  | ME5 | `_listed` con el estado de la columna | `2 failed, 1163 passed` | `test_an_ended_pending_…`, `test_a_pending_…[ended-now]` |
  | ME6 | `list_of_tourist` sin `user_id == user_id` | `2 failed, 1163 passed` | `[upcoming]`, `test_a_tourist_never_reads_…` |
  | ME7 | `_group_order` siempre ascendente | `4 failed, 1161 passed` | `[cancelled]`, `[expired]`, `test_an_ended_pending_…`, `test_upcoming_come_soonest_first_…` |
  | ME8 | `list_of_tourist` sin `selectinload(Reservation.service)` | `1 failed, 1164 passed` | `test_each_row_comes_with_its_own_package_loaded` |

  Todos con `49 warnings`. La tabla del plan describe ME1 por su efecto; la variante en `_window_ended`, la que la
  fase escribe, reproduce los `3 failed` y los tests que cita (el handoff lo declara en "Residuales y dudas").
- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `93 files already formatted` · `All checks passed!` · `Success: no issues found in 88 source files` ·
    `Analyzed 65 files, 206 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1165 passed, 49 warnings` · `TOTAL 1491 10 228 6 99.07%`.
  - Las 10 líneas sin cubrir son las de la línea base (`main.py` 84 desde D). Los 49 avisos son todos
    `StarletteDeprecationWarning` (`backlog S5`), como en D: ninguno de SQLAlchemy por la relación nueva.
  - Coincide con la fila "E GREEN (E1)" (`plan.md:104`), con el criterio de aceptación (`plan.md:685`) y con lo que
    pegó el handoff.
  - Contra la línea base (`verificacion.md:185-211`): tests de 1111 a 1165, cobertura de 99,02 % a 99,07 %, 4 → 4
    kept, ruff 0 y mypy 0.
- Archivos tocados, aparte: `python -m ruff check` → `All checks passed!`; `ruff format --check` →
  `4 files already formatted`; `python -m mypy` → `Success: no issues found in 4 source files`.
- AGENTS.md:
  - El modelo sigue el estilo 2.0: la relación va anotada (`Mapped[TouristService]`) y no hay `nullable=`.
    `ReservationGroup` no es tabla, así que no entra en `app/models/__init__.py`.
  - El repositorio no hace `commit()` y la definición de reserva viva sigue siendo una sola: `_window_ended` es la
    negación de `_holds_its_date` (ADR-0028, ADR-0031).
  - El servicio no importa FastAPI ni Starlette y devuelve un dato del dominio (`list[ListedReservation]`), sin
    `dict` ni texto (ADR-0024).
  - No hay excepción de dominio nueva. La relación nueva no la lee ningún DTO todavía (`service_name` llega en F).
  - Docstrings Google en inglés.
  - Los tests no usan mocks: el reloj es un `monkeypatch` de `availability_rules.utc_now`. Turistas, paquetes,
    reservas y servicio salen de las fábricas de `tests/conftest.py`.
  - Ninguna aserción sobre texto en español: se comparan ids, enumerados y los nombres de paquete que el propio test
    siembra.
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 6, 7, 8, 9, 10,
  11, 13, 14, 16, 17, 21 y 22 se corrieron como evidencia de esta fase. PG2 es de David, después de F.

## Auditoría Fase F — 2026-12-14
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `64d341d`; `git status --short` vacío al empezar y al terminar. Las copias de esta auditoría van fuera
  del repo, en `%TEMP%\be17f-audit` (carpeta nueva), sacadas con `git archive` (sin `.env`). Una sonda (`assert False,
  app.__file__`) en la copia de `a2d87a9` imprime `C:\Users\dalde\AppData\Local\Temp\be17f-audit\probe\app\__init__.py`:
  cada copia importa su propio `app` (cwd y `PYTHONPATH` = la copia).
- Commit de la fase: `git show --stat a2d87a9`, padre `18403e0` (la auditoría de E). Toca los cinco archivos de
  "Archivos (5)" de la Fase F: `app/api/routers/reservation.py` (`54 +-`), `app/main.py` (`1 +`),
  `app/schemas/reservation.py` (`61 +-`), `tests/test_own_reservations.py` (`189 +`) y `tests/test_route_guards.py`
  (`4 +-`); `5 files changed, 304 insertions(+), 5 deletions(-)`.
  - `git diff --name-status 18403e0 HEAD` da esos cinco, más `handoff-Fase_F.md` y `progress.json` (commit `64d341d`,
    hijo de `a2d87a9`). `git diff a2d87a9 HEAD -- app tests alembic conftest.py` sale vacío; `alembic/` no cambia
    (la fase no trae migración).
  - `plan.md` no cambia desde `15f9cf8` (`git diff 15f9cf8 HEAD -- docs/deuda/BE-17/plan.md`, 0 líneas);
    `git diff --check 18403e0 a2d87a9` no da errores.
  - `git ls-files --eol` de los cinco archivos: `i/lf w/lf`; `cmp` de cada uno contra `git show a2d87a9:<archivo>` y
    contra la copia `git archive`: idénticos.
- Contenido: extraje el bloque del Anexo F (`plan.md:2849-3239`) a un directorio temporal y lo comparé con
  `git diff 18403e0 a2d87a9`: el cuerpo y las cabeceras `@@` son idénticos, y las cinco líneas `index` coinciden
  (`3ab306e..54dd8a2`, `27b8f69..1934adc`, `6934544..16bdccb`, `5200ad0..7d72293`, `f65f8d2..4be3f97`): los blobs que
  deja el commit son los que dicta el Anexo.
- Cambios exactos presentes:
  - `PageQuery` (`app/schemas/reservation.py:92`): `limit` 20, de 1 a 100; `offset` ≥ 0. `OwnReservationsQuery(PageQuery)`
    (`:106`) con `group` = `ReservationGroup.upcoming` (`:113`).
  - `OwnReservationResponse` (`:116`) sobre `BaseModel`, sin heredar de ningún DTO de entrada (A9), `from_attributes`,
    con `created_at` y `service_name` con `AliasPath("service", "name")`; sin cédula ni `user_id`
    (`grep -c "user_id" app/schemas/reservation.py` → 0).
  - `_shown` (`app/api/routers/reservation.py:21-31`) pone `row.status` (el estado real) en lugar del de la columna;
    `list_own_reservations` (`:56-80`) con `TouristDep`, `Annotated[OwnReservationsQuery, Query()]` y
    `response_model=list[OwnReservationResponse]`; solo delega en `own_reservations` (ADR-0024).
  - `field_dict` gana `"group": "grupo"` (`app/main.py:62`).
  - El inventario: `ProtectedRoute("GET", "/reservas/mias", "tourist")` (`tests/test_route_guards.py:59`), que
    `TOURIST_ROUTES` (`:74`) toma de `PROTECTED_ROUTES`, y `("GET", "/reservas/mias"): 200` en
    `_TOURIST_PAST_TOURIST_GUARD` (`:90`).
  - Comandos de la Verificación final en el punto intermedio de F (HEAD frente a una copia de `18403e0`): 1 → `2`
    (era 1); 2 → `25`, `1`, `4` (eran 24, 1, 4); 3 → `1` (era 0); 4 → `6` (era 4); 7 → `27` (era 26); 12 → `11` y
    `0` (eran 8 y 0); 15 → `2` (era 1); 21 → `1`, `1` y `2` (eran 1, 1 y 0). Sin cambio: 5 → `1`; 6 → `10` y `5`;
    8 → `0` y `0`; 9 → `5`; 10 → `1`; 11 → `8` y `0`; 13 → `2` y `1`; 14 → `0`; 16 → `9` y `13`; 17 → `3` fuentes
    `.py`; 22 → `0`. Solo se mueven los que mueve la ruta.
- Mensaje de commit: comparé `git log -1 --format=%B a2d87a9`, sin la línea vacía final, con `plan.md:730-747` sin la
  sangría de dos espacios. Son idénticos, con el trailer `Co-Authored-By`.
- `progress.json` (commit `64d341d`): el JSON es válido.
  - `Fase_F` está `completed` con commit `a2d87a9`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_F` a `Fase_G`, y `last_handoff` está presente.
  - En `git show 64d341d -- docs/deuda/BE-17/progress.json` solo cambian esas cuatro líneas; `allowed_statuses` y
    `edit_rules` no cambian.
- Tests (RED primero): los 17 casos existen y pasan (`pytest tests/test_own_reservations.py tests/test_route_guards.py
  -rA --no-cov`, `99 passed`): los 12 HTTP y de contrato (`test_a_tourist_reads_an_upcoming_reservation_with_its_creation`,
  `test_each_row_shows_the_name_of_its_own_package`,
  `test_an_inactive_package_or_one_in_the_recycle_bin_still_gives_its_name`, `test_the_expired_group_shows_the_real_status`,
  `test_without_a_group_the_upcoming_ones_answer`, `test_a_tourist_reads_only_their_own_whatever_the_query`,
  `test_limit_and_offset_cut_the_page`, los cuatro de `test_a_malformed_query_answers_422` (`unknown-group`,
  `limit-zero`, `limit-over-100`, `negative-offset`) y `test_the_contract_publishes_an_optional_group_and_page`) y los 5
  del inventario para `GET /reservas/mias` (401 sin token, 401 con el token de verificación, 403 a admin, 403 a
  superadmin, 200 al turista).
- RED reproducido en una copia de `18403e0` con solo `--include="tests/*"` del Anexo F (`pytest -q --no-cov`):
  `18 failed, 1164 passed, 49 warnings`, sin errores de fixture. Caen los 12 del módulo, los 5 casos nuevos del
  inventario y `test_every_route_is_listed_as_protected_or_public`. Es lo que espera el plan (`plan.md:724`, fila
  "F RED (E1)", `plan.md:105`).
- Criterio de aceptación: la compuerta (abajo) y los tres mutantes. Volví a correr MF1–MF3, cada uno en su copia de
  `git archive a2d87a9` con un solo cambio (`diff -r` contra la copia limpia: solo las líneas mutadas; `tests/` sin
  diferencias), suite completa (`pytest -q --no-cov`). Todos muertos, con las cifras de la tabla del plan
  (`plan.md:468-470`):

  | Mutante | Cambio | Resultado | Lo mata |
  |---|---|---|---|
  | MF1 | `list_own_reservations` con `tourist: UserDep` (y `UserDep` importado) | `2 failed, 1180 passed, 53 warnings` | `test_tourist_route_rejects_admin_and_superadmin[GET /reservas/mias-admin]` y `[…-superadmin]` |
  | MF2 | `_shown` devuelve `answer.model_validate(row.reservation)` | `1 failed, 1181 passed, 53 warnings` | `test_the_expired_group_shows_the_real_status` |
  | MF3 | `OwnReservationsQuery.group` por defecto `ReservationGroup.past` | `5 failed, 1177 passed, 53 warnings` | `test_a_tourist_reads_an_upcoming_…`, `test_each_row_shows_the_name_…`, `test_an_inactive_package_…`, `test_without_a_group_…`, `test_limit_and_offset_cut_the_page` |

- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `93 files already formatted` · `All checks passed!` · `Success: no issues found in 88 source files` ·
    `Analyzed 65 files, 208 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1182 passed, 53 warnings` · `TOTAL 1507 10 228 6 99.08%`.
  - Las 10 líneas sin cubrir son las de la línea base; la de `main.py` pasa de 84 a 85 por la línea de `field_dict`.
    Los cuatro avisos nuevos son el `StarletteDeprecationWarning` de los 422 (`tests/test_own_reservations.py:
    4 warnings`; backlog S5).
  - Coincide con la fila "F GREEN (E1)" (`plan.md:106`), con el criterio de aceptación (`plan.md:725`) y con lo que
    pegó el handoff.
  - Contra la línea base (`verificacion.md:185-211`): tests de 1111 a 1182, cobertura de 99,02 % a 99,08 %, 4 → 4
    kept, ruff 0 y mypy 0.
- Archivos tocados, aparte: `python -m ruff check` → `All checks passed!`; `ruff format --check` →
  `5 files already formatted`; `python -m mypy` → `Success: no issues found in 5 source files`.
- AGENTS.md:
  - El router solo orquesta: recibe el DTO de consulta y el turista del guard, delega en el servicio, arma la respuesta
    con `_shown` y declara `response_model`; no devuelve modelos ORM ni textos (ADR-0024). Importar el `NamedTuple`
    `ListedReservation` del repositorio lo permite el contrato de capas (`import-linter`, 4 kept).
  - `OwnReservationResponse` es de salida y hereda de `BaseModel`; `PageQuery` y `OwnReservationsQuery` son de entrada.
  - La ruta nueva está en el inventario como `"tourist"`, con su código en `_TOURIST_PAST_TOURIST_GUARD` (ADR-0012,
    punto 4), y su parámetro `group` en `field_dict`.
  - No hay excepción de dominio nueva; no hay modelo nuevo.
  - Docstrings Google en inglés.
  - Los tests no usan mocks: el reloj es el `monkeypatch` de `availability_rules.utc_now` de la fase E. Turistas,
    paquetes, reservas y cabeceras salen de las fábricas de `tests/conftest.py` y del fixture `one_of_each` del módulo.
  - Ninguna aserción sobre texto en español: ids, enumerados, claves, códigos, `raw_field` y los nombres de paquete que
    el propio test siembra; `tourist.cedula not in response.text` busca un número. La mutación de estado se afirma con
    `db_session.refresh(ended)` (la fila sigue `pending`).
- PG2, pendiente; no es hallazgo de esta fase. El plan lo pone después del commit de F y a cargo de David
  (`plan.md:727`, `:913`, `:1064`), con su salida literal a la bitácora y a `handoff-Fase_F.md` (`plan.md:923-924`).
  Al auditar no hay salida de PG2 en el repo: `grep -rn "PG2" docs/bitacora/` solo da `2026-12-14.md:30`, que lo
  anuncia, y el handoff lo declara pendiente (`handoff-Fase_F.md:8-9`).
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 1 a 17, 21, 22 y
  23 (la compuerta) se corrieron como evidencia de esta fase. PG2 es de David, después del commit de F.

## Auditoría Fase G — 2026-12-14
**Veredicto Fase G: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `86d2fa3`; `git status --short` vacío al empezar y antes de escribir este bloque. Las copias de esta
  auditoría van fuera del repo, en `%TEMP%\be17-audit-g1` (carpeta nueva; una subcarpeta por copia, ninguna
  reutilizada), sacadas con `git archive` (ninguna lleva `.env`). En la copia limpia de `8fa4f4a`, con cwd y
  `PYTHONPATH` = la copia, `import app.services.reservation_service` traza
  `C:\Users\dalde\AppData\Local\Temp\be17-audit-g1\mut\clean\app\services\reservation_service.py`: cada copia importa
  su propio `app`.
- Commit de la fase: `git show --stat 8fa4f4a`, padre `3bb553a` (PG2 de la sesión Mentor, solo
  `docs/bitacora/2026-12-14.md` y `handoff-Fase_F.md`). Toca los cuatro archivos de "Archivos (4)" de la Fase G:
  `app/models/reservation.py` (`21 +`), `app/repositories/reservation_repository.py` (`102 +-`),
  `app/services/reservation_service.py` (`89 +-`) y `tests/test_reservation_listing.py` (`231 +`, nuevo);
  `4 files changed, 440 insertions(+), 3 deletions(-)`.
  - `git diff --name-only 3bb553a HEAD` da esos cuatro, más `handoff-Fase_G.md` y `progress.json` (commit `86d2fa3`,
    hijo de `8fa4f4a`). `git diff 8fa4f4a HEAD -- app tests alembic conftest.py` sale vacío; la fase no trae
    migración.
  - `plan.md` no cambia desde `15f9cf8` (`git diff --stat 15f9cf8 HEAD -- docs/deuda/BE-17/plan.md`, sin salida);
    `git diff --check 3bb553a 8fa4f4a` no da errores; `git ls-files --eol` de los cuatro: `i/lf w/lf`.
- Contenido: extraje el bloque del Anexo G (`plan.md:3245-3757`, 0 `\r`) y lo comparé con `diff` contra
  `git -c core.autocrlf=false diff 3bb553a 8fa4f4a`: idénticos, líneas `index` incluidas (`17c1e7b..1efbc4e`,
  `bd5b7e3..8ff5b30`, `5e1aab6..1d5f168`, `0000000..2613af1`).
- Cambios exactos presentes:
  - `ReservationStatusFilter` (`app/models/reservation.py:59`): `pending`, `confirmed`, `cancelled`, `expired`, `live`;
    no se guarda ni se exporta en `app/models/__init__.py`, como `ReservationGroup`.
  - `_in_status` (`app/repositories/reservation_repository.py:103`): `live` → `_holds_its_date`; `pending` → columna y
    `_holds_its_date`; `expired` → `_expired_in_fact`; `confirmed` y `cancelled` → la columna. `_created_within`
    (`:122`): `[since, before)`, un extremo ausente no filtra.
  - `list_matching` (`:342`), con la firma del plan; la cédula por subconsulta sobre `users`, sin condición sobre
    `deleted_at` ni `get_user_by_cedula` (`:380`); `selectinload` del turista y del paquete (`:391`); `id` descendente
    (`:393`); el estado real con `_listed`.
  - `_midnight_in_colombia` (`app/services/reservation_service.py:48`, con `availability_rules.COLOMBIA_TZ`),
    `_creation_bounds` (`:60`) y `matching_reservations` (`:295`), que lee `availability_rules.utc_now()` y delega; no
    vence, no confirma, no audita.
  - Fuera de alcance respetado: ninguna ruta, schema, `main.py` ni inventario (son de H); `UserResponse` sin tocar.
- Mensaje de commit: `git cat-file commit 8fa4f4a` sin la cabecera, comparado con `cmp` contra `plan.md:773-789` sin la
  sangría de dos espacios: idéntico (774 bytes), con el trailer `Co-Authored-By`.
- `progress.json` (commit `86d2fa3`): el JSON es válido.
  - `Fase_G` está `completed` con commit `8fa4f4a`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_G` a `Fase_H`, y `last_handoff` está presente.
  - En `git show 86d2fa3 -- docs/deuda/BE-17/progress.json` solo cambian esas cuatro líneas; `allowed_statuses` y
    `edit_rules` no cambian.
- Tests (RED primero): los 21 casos existen y pasan (`pytest tests/test_reservation_listing.py --no-cov` en la copia
  limpia: `21 passed`): 11 funciones (`:94` a `:227`) que cubren cada punto de la lista del plan (sin filtros; la cédula
  de una activa, de una en la papelera y de un admin; cédula y paquete de nadie; el paquete; los cinco estados; el
  estado real y el turista con `expunge_all`; el paquete de cada fila con `expunge_all`; los tres rangos del día del
  servicio; los tres de creación con 04:59/05:00 UTC; dos combinaciones; una página).
- RED reproducido en una copia de `3bb553a` con solo `tests/test_reservation_listing.py` de `8fa4f4a`:
  `ImportError: cannot import name 'ReservationStatusFilter' from 'app.models.reservation'` ·
  `Interrupted: 1 error during collection`. Es lo que espera el plan (`plan.md:767-768`, fila "G RED (E1)",
  `plan.md:107`).
- Criterio de aceptación: la compuerta (abajo) y los ocho mutantes. Ningún test fuera de
  `tests/test_reservation_listing.py` alcanza el código de G (`grep` de `list_matching`, `matching_reservations`,
  `ReservationStatusFilter`, `_in_status`, `_created_within`, `_creation_bounds` y `_midnight_in_colombia` en `tests/`:
  solo ese módulo), así que corrí cada mutante sobre ese módulo (`pytest -q --no-cov`): un fallo ahí es un fallo de la
  suite completa, con el mismo número. Cada uno en su copia de `git archive 8fa4f4a` con un solo cambio (`diff -r`
  contra la copia limpia: solo la línea mutada). Todos muertos, con las cifras y los tests de la tabla del plan
  (`plan.md:471-478`):

  | Mutante | Cambio | Resultado | Lo mata |
  |---|---|---|---|
  | MG1 | la subconsulta con `User.deleted_at.is_(None)` | `2 failed, 19 passed` | `test_the_cedula_filter_…[a-tourist-in-the-recycle-bin]`, `test_the_filters_combine` |
  | MG2 | `_in_status(pending)` → `Reservation.status == _PENDING` | `1 failed, 20 passed` | `test_the_status_filter_reads_the_real_status[pending-means-payable]` |
  | MG3 | `_in_status(live)` → `status.in_([_PENDING, confirmed])` | `1 failed, 20 passed` | `test_the_status_filter_reads_the_real_status[live]` |
  | MG4 | `_midnight_in_colombia` → `datetime.combine(day, time.min, UTC)` | `3 failed, 18 passed` | los tres de `test_a_day_of_creation_is_a_day_in_colombia` |
  | MG5 | `before = … _midnight_in_colombia(last)` | `2 failed, 19 passed` | `test_a_day_of_creation_…[up-to-the-12th]`, `[only-the-13th]` |
  | MG6 | `order_by(Reservation.id.asc())` | `14 failed, 7 passed` | `test_with_no_filter_every_reservation_comes_newest_first`, `test_a_page_is_a_slice_of_the_same_order` … |
  | MG7 | `.options(selectinload(Reservation.service))` | `1 failed, 20 passed` (`MissingGreenlet`) | `test_each_row_shows_the_real_status_and_its_tourist` |
  | MG8 | `.options(selectinload(Reservation.user))` | `1 failed, 20 passed` (`MissingGreenlet`) | `test_each_row_comes_with_its_own_package` |

- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `94 files already formatted` · `All checks passed!` · `Success: no issues found in 89 source files` ·
    `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1203 passed, 53 warnings` · `TOTAL 1552 10 248 6 99.11%`.
  - Las 10 líneas sin cubrir son las de la línea base (`database.py` 31-35, `main.py` 85, `user_repository.py` 95,
    `user.py` 112 y 126, `tourist_services_service.py` 76 y 352); los tres archivos de `app` tocados están entre los
    `41 files skipped due to complete coverage`. Avisos: 53, como tras F (la fase no tiene tests HTTP).
  - Coincide con la fila "G GREEN (E1)" (`plan.md:108`), con el criterio de aceptación (`plan.md:769`) y con lo que
    pegó el handoff.
  - Contra la línea base (`verificacion.md:185-211`): tests de 1111 a 1203, cobertura de 99,02 % a 99,11 %, 4 → 4
    kept, ruff 0 y mypy 0.
- Archivos tocados, aparte: `python -m ruff format --check` → `4 files already formatted`; `python -m ruff check` →
  `All checks passed!`; `python -m mypy` → `Success: no issues found in 4 source files`.
- AGENTS.md:
  - Capas: el repositorio importa solo SQLAlchemy y modelos (`User`, para la subconsulta); el servicio no importa
    FastAPI ni Starlette y devuelve `list[ListedReservation]`, un dato del dominio (ADR-0024); `import-linter`, 4 kept.
  - El repositorio no hace `commit()` ni `flush()`: `list_matching` solo lee. El estado real sale de las condiciones
    de `reservation_repository.py` (`_holds_its_date`, `_expired_in_fact`), la definición de reserva viva de
    ADR-0028/0030.
  - No hay excepción de dominio nueva, ni modelo nuevo, ni ruta, ni variable de entorno.
  - Docstrings Google en inglés.
  - Los tests no usan mocks: el reloj es el `monkeypatch` de `availability_rules.utc_now`. Turistas, admin, paquetes,
    reservas y servicio salen de `persist_user`, `persist_package`, `persist_reservation` y `reservation_service` de
    `tests/conftest.py`, compuestos en el fixture `platform` del módulo.
  - Ninguna aserción sobre texto en español: se comparan ids, enumerados, cédulas, `deleted_at` y los nombres de
    paquete que el propio test siembra.
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 1 a 17, 21 y 22 se
  corrieron en HEAD frente a una copia de `3bb553a`. Se mueven solo los que mueve G: 6 → `11` y `6` (eran 10 y 5);
  7 → `39` (era 27); 11 → `10` y `0` (eran 8 y 0); 21 → `1`, `2` y `2` (eran 1, 1 y 2). Sin cambio: 1 → `2`; 2 → `25`,
  `1`, `4`; 3 → `1`; 4 → `6`; 5 → `1`; 8 → `0` y `0`; 9 → `5`; 10 → `1`; 12 → `11` y `0`; 13 → `2` y `1`; 14 → `0`;
  15 → `2`; 16 → `9` y `13`; 17 → `4` fuentes `.py` (`8` con los `.pyc` de `tests/__pycache__`, el opcional de la
  auditoría de C); 22 → `0`, `0` y `0`. El comando 23 es la compuerta de arriba. PG3 es de David, después de H.

## Auditoría Fase H — 2026-12-14
**Veredicto Fase H: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `08b85de`; `git status --short` vacío al empezar y antes de escribir este bloque. Las copias de esta
  auditoría van fuera del repo, en `%TEMP%\audit-be17-H-1` (carpeta nueva; una subcarpeta por copia, ninguna
  reutilizada), sacadas con `git archive` (ninguna lleva `.env`). En una copia de `6089f8c` con un test desechable
  `assert False, app.__file__`, con cwd y `PYTHONPATH` = la copia, `pytest` imprime
  `C:\Users\dalde\AppData\Local\Temp\audit-be17-H-1\probe\app\__init__.py`: cada copia importa su propio `app`.
- Commit de la fase: `git show --stat 6089f8c`, padre `f28764f` (auditoría de G). Toca los cinco archivos de
  "Archivos (5)" de la Fase H (`plan.md:793-794`) y ninguno más: `app/api/routers/reservation.py` (`42 +-`),
  `app/main.py` (`3 +`), `app/schemas/reservation.py` (`51 +-`), `tests/test_reservation_listing.py` (`157 +`) y
  `tests/test_route_guards.py` (`1 +`); `5 files changed, 252 insertions(+), 2 deletions(-)`.
  - `08b85de` (hijo de `6089f8c`) toca solo `handoff-Fase_H.md` y `progress.json`. La fase no trae migración.
  - `plan.md` es el mismo en `15f9cf8` y en HEAD (`cmp` de `git show 15f9cf8:…` contra `git show HEAD:…`, idénticos;
    ningún commit lo toca desde entonces). `git diff --check f28764f 6089f8c` no da errores; `git ls-files --eol` de
    los cinco: `i/lf w/lf`.
- Contenido: extraje el bloque `~~~~diff` del Anexo H del `plan.md` de `15f9cf8` y lo comparé con `diff` contra
  `git diff f28764f 6089f8c`: idénticos, líneas `index` incluidas (`54dd8a2..f72ba32`, `1934adc..4a3b971`,
  `16bdccb..4b27bee`, `2613af1..18cb2a2`, `4be3f97..3137970`).
- Cambios exactos presentes:
  - `ReservationFilters(PageQuery)` (`app/schemas/reservation.py:151`): `cedula`, `service_id` con `gt=0`, `status`
    (`ReservationStatusFilter`), `date_from`, `date_to`, `created_from`, `created_to`, todos opcionales;
    `check_ranges` comprueba los dos rangos con `_check_order`.
  - `AdminReservationResponse(OwnReservationResponse)` (`:183`): `cedula` y `tourist_deleted_at` con
    `AliasPath("user", …)` (B13); hereda `service_name` (`AliasPath("service", "name")`, `:142`). Hereda de un DTO de
    salida, no de uno de entrada (A9).
  - `list_reservations` (`app/api/routers/reservation.py:85-90`): `GET /`, `response_model=list[AdminReservationResponse]`,
    `dependencies=[Depends(get_current_admin_user)]`, delega en `matching_reservations` y arma cada fila con `_shown`.
  - `field_dict` (`app/main.py`) gana `status`, `created_from` y `created_to`; el inventario,
    `ProtectedRoute("GET", "/reservas/", "admin")` (`tests/test_route_guards.py:55`).
  - Fuera de alcance respetado: ni BE-77 ni BE-76; `POST /reservas/` y `ReservationResponse` sin tocar.
- Mensaje de commit: `git log -1 --format=%B 6089f8c` comparado con `diff` contra `plan.md:811-827` sin la sangría de
  dos espacios: idéntico, con el trailer `Co-Authored-By`.
- `progress.json` (commit `08b85de`): el JSON es válido.
  - `Fase_H` está `completed` con commit `6089f8c`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_H` a `Fase_I`, y `last_handoff` está presente.
  - En `git show 08b85de -- docs/deuda/BE-17/progress.json` solo cambian esas cuatro líneas; `allowed_statuses` y
    `edit_rules` no cambian.
- Tests (RED primero): los 14 casos existen y pasan (`pytest --collect-only` en la copia limpia de `6089f8c`): 11 HTTP
  en `tests/test_reservation_listing.py` (admin y superadmin con las claves exactas, `service_name` incluido; el
  nombre del paquete de cada fila; el de un paquete inactivo y el de uno en la papelera; los filtros en la cadena de
  consulta; cinco 422: `days-inverted`, `creation-inverted`, `unknown-status`, `service-id-zero`, `limit-over-100`; el
  OpenAPI) y 3 del inventario (`…without_token[GET /reservas/]`, `…verification_token_as_bearer[GET /reservas/]`,
  `test_admin_route_rejects_tourist[GET /reservas/]`).
- RED reproducido en una copia de `f28764f` con solo los dos archivos de `tests/` de `6089f8c`, suite completa
  (`pytest -q -p no:cacheprovider`): `15 failed, 1202 passed, 53 warnings`. Los 15 son los 11 HTTP, los tres del
  inventario y `test_every_route_is_listed_as_protected_or_public`; los HTTP fallan con `assert 405 == 200` y
  `assert 405 == 422`. Es lo que espera el plan (`plan.md:804-805`, fila "H RED (E1)", `plan.md:109`).
- Criterio de aceptación (`plan.md:806`): la compuerta (abajo) y los tres mutantes. Cada uno en su copia de
  `git archive 6089f8c` con un solo cambio (`diff -r` contra la copia limpia: solo la línea quitada), suite completa.
  Todos muertos, con las cifras y los tests de la tabla del plan (`plan.md:479-481`):

  | Mutante | Cambio | Resultado | Lo mata |
  |---|---|---|---|
  | MH1 | sin `dependencies=[Depends(get_current_admin_user)]` | `3 failed, 1214 passed, 58 warnings` | `…without_token[GET /reservas/]`, `…verification_token_as_bearer[GET /reservas/]`, `test_admin_route_rejects_tourist[GET /reservas/]` |
  | MH2 | sin el campo `tourist_deleted_at` | `2 failed, 1215 passed, 58 warnings` | `test_an_admin_or_a_superadmin_lists_every_reservation[admin]`, `[superadmin]` |
  | MH3 | sin `_check_order(self.created_from, self.created_to)` | `1 failed, 1216 passed, 57 warnings` | `test_a_malformed_filter_answers_422[creation-inverted]` |

- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `94 files already formatted` · `All checks passed!` · `Success: no issues found in 89 source files` ·
    `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1217 passed, 58 warnings` · `TOTAL 1572 10 248 6 99.12%`.
  - Las 10 líneas sin cubrir son las de la línea base (`database.py` 31-35, `main.py` 88 —era 85: las tres líneas
    nuevas de `field_dict` la desplazan—, `user_repository.py` 95, `user.py` 112 y 126,
    `tourist_services_service.py` 76 y 352); los tres archivos de `app` tocados están entre los
    `41 files skipped due to complete coverage`. Avisos: 53 → 58, los cinco 422 nuevos (`StarletteDeprecationWarning`
    de `HTTP_422_UNPROCESSABLE_ENTITY`, fila S5 del backlog, ya conocida).
  - Coincide con la fila "H GREEN (E1)" (`plan.md:110`), con el criterio de aceptación (`plan.md:806`) y con lo que
    pegó el handoff.
  - Contra la línea base (`verificacion.md:185-211`): tests de 1111 a 1217, cobertura de 99,02 % a 99,12 %, 4 → 4
    kept, ruff 0 y mypy 0.
- Archivos tocados, aparte: `python -m ruff format --check` → `5 files already formatted`; `python -m ruff check` →
  `All checks passed!`; `python -m mypy` → `Success: no issues found in 5 source files`.
- AGENTS.md:
  - Capas: el router recibe, delega en el servicio y devuelve DTO (`response_model`), nunca el modelo ORM; el texto de
    respuesta lo arma el router (ADR-0024); `import-linter`, 4 kept.
  - Autorización: el guard de admin en la ruta es su único control de rol (ADR-0012); ningún `if role ==`. La ruta
    está en el inventario de `tests/test_route_guards.py` como `"admin"`.
  - El turista se muestra por la cédula y nunca por el id (`grep -c "user_id" app/schemas/reservation.py` → 0). No hay
    excepción de dominio nueva, ni modelo, ni variable de entorno, ni migración.
  - Docstrings Google en inglés.
  - Los tests no usan mocks: el reloj es el `monkeypatch` de `availability_rules.utc_now`. Usuarios, tokens, paquetes
    y reservas salen de `persist_user`, `make_auth_headers`, `persist_package` y `persist_reservation` de
    `tests/conftest.py` y del fixture `platform` del módulo.
  - Ninguna aserción sobre texto en español: se comparan códigos HTTP, claves exactas, ids, enumerados, cédulas,
    `tourist_deleted_at`, el `raw_field` del 422 y los nombres de paquete que el propio test siembra.
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 1 a 19, 21 y 22 se
  corrieron en HEAD frente a una copia de `f28764f`. Se mueven solo los que mueve H: 1 → `3` (era 2); 2 → `26`, `1`,
  `4` (eran 25, 1, 4); 3 → `2` (era 1); 4 → `7` (era 6); 7 → `41` (era 39); 12 → `16` y `0` (eran 11 y 0); 15 → `3`
  (era 2). Sin cambio: 5 → `1`; 6 → `11` y `6`; 8 → `0` y `0`; 9 → `5`; 10 → `1`; 11 → `10` y `0`; 13 → `2` y `1`;
  14 → `0`; 16 → `9` y `13`; 17 → `4` fuentes `.py` (`8` con los `.pyc` de `tests/__pycache__`, el opcional de la
  auditoría de C); 18 → `1`, `0` y `0`; 19 → `2` y `2`; 21 → `1`, `2` y `2`; 22 → `0`, `0` y `0`. El 20 da `16`
  (app 8, tests 6, docs/adr 2; faltan el módulo de tests de J y los dos README de K). El comando 23 es la compuerta
  de arriba.
- PG3 es de David, después del commit de H; al cerrar esta auditoría no hay salida suya en el repo, como el plan
  anuncia (`plan.md:808`, `plan.md:1091`), y el handoff lo declara pendiente (`handoff-Fase_H.md:8-10`).

## Auditoría Fase I — 2026-12-15
**Veredicto Fase I: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase I — El docstring del fixture `seven` dice "Seven reservations of four tourists"
(`tests/test_reservation_counts.py:31`), y la línea "Tests" de la fase dice lo mismo ("siete reservas de cuatro
turistas", `plan.md:837`). Pero el bucle llama a `persist_user()` una vez por reserva (`tests/test_reservation_counts.py:49`),
y `make_user` da a cada llamada una cédula y un correo nuevos (`tests/conftest.py:218-221`), así que el fixture crea
siete turistas. Las cuentas no dependen de eso; lo que está mal es el texto. El ejecutor copió el Anexo I tal cual
(`plan.md:4240`), así que no se desvió del plan. Se arregla con una enmienda del plan o se anota en Residuales: J toca
este módulo, pero solo con su Anexo exacto. No pide cambiar nada en esta fase. — Medido en una copia de `77e8bba` con
un test desechable que cuenta las filas de `users` después del fixture: `AssertionError: tourists=7 reservations=7`.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `596207c`; `git status --short` vacío al empezar y antes de escribir este bloque. Las copias de esta
  auditoría van fuera del repo, en `%TEMP%\audit-be17-I-1`, una carpeta nueva con una subcarpeta por copia, todas
  sacadas con `git archive` y ninguna con `.env`. La subcarpeta `red` se descartó sin usar porque salió del commit
  equivocado, y el RED se corrió en `red2`. En la copia `probe` de `77e8bba`, un test desechable
  `assert False, app.__file__`, con cwd y `PYTHONPATH` = la copia, imprime
  `C:\Users\dalde\AppData\Local\Temp\audit-be17-I-1\probe\app\__init__.py`: cada copia importa su propio `app`.
- Commits:
  - `git show --stat 77e8bba`, padre `3494683`. Toca los tres archivos de "Archivos (3)" de la Fase I
    (`plan.md:831-832`) y ninguno más: `app/repositories/reservation_repository.py` (`47 +`),
    `app/services/reservation_service.py` (`29 +-`) y `tests/test_reservation_counts.py` (`102 +`, nuevo);
    `3 files changed, 177 insertions(+), 1 deletion(-)`.
  - `3494683` (el PG3 de David, sesión Mentor) toca solo `docs/bitacora/2026-12-15.md` y `handoff-Fase_H.md`.
    `596207c` (hijo de `77e8bba`) toca solo `handoff-Fase_I.md` y `progress.json`. La fase no trae migración.
  - `plan.md` es el mismo en `15f9cf8` y en HEAD (`git show 15f9cf8:…` contra el archivo con `cmp`, idénticos;
    ningún commit lo toca desde entonces). `git diff --check 3494683 77e8bba` no da errores; `git ls-files --eol` de
    los tres: `i/lf w/lf`.
- Contenido: extraje el bloque `~~~~diff` del Anexo I (`plan.md:4095-4311`, 217 líneas) y lo comparé con `diff`
  contra `git diff 3494683 77e8bba` (217 líneas): idénticos byte a byte, líneas `index` incluidas (`8ff5b30..c35ff67`,
  `1d5f168..2ff5747`, `0000000..d0e8f5b`, confirmadas con `git rev-parse <commit>:<ruta>`).
- Cambios exactos presentes:
  - `ReservationCounts(NamedTuple)` con `pending`, `confirmed`, `cancelled` y `expired`
    (`app/repositories/reservation_repository.py:36`).
  - `count_by_status(now, *, created_since, created_before)` (`:417`): un solo `select` con cuatro
    `func.count().filter(_in_status(ReservationStatusFilter.<x>, now))` (`:435-438`), es decir, la misma condición
    que usa el filtro de estado del listado del admin. Lleva `.select_from(Reservation)` y
    `.where(*_created_within(created_since, created_before))` (`:440-441`); no hace `commit()`.
  - `ReservationService.counts_by_status(created_from, created_to)` (`app/services/reservation_service.py:347`) pasa
    por `_creation_bounds` (`:363`) y le da al repositorio `availability_rules.utc_now()`. Devuelve un dato del dominio
    (ADR-0024).
  - Fuera de alcance respetado: ni ingresos ni proporción de pagadas (BE-75); ninguna ruta (eso es J).
- Mensaje de commit: `git log -1 --format=%B 77e8bba` comparado con `diff` contra `plan.md:845-855` sin la sangría de
  dos espacios: idéntico, con el trailer `Co-Authored-By`.
- `progress.json` (commit `596207c`): el JSON es válido.
  - `Fase_I` está `completed` con commit `77e8bba`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_I` a `Fase_J`, y `last_handoff` está presente.
  - En `git show 596207c -- docs/deuda/BE-17/progress.json` solo cambian esas cuatro líneas; `allowed_statuses` y
    `edit_rules` no cambian (`edit_rules` igual que en `15f9cf8`).
- Tests (RED primero): los 7 casos existen y pasan (`pytest --collect-only` en el repo: `7 tests collected`; el módulo
  solo, `7 passed`). Son `test_every_reservation_counts_once_by_its_real_status`,
  `test_with_no_reservation_every_count_is_zero`, los cuatro casos de
  `test_the_period_is_a_range_of_creation_days_in_colombia` (`from-the-13th`, `up-to-the-12th`, `only-the-13th`,
  `a-period-with-none`) y `test_counting_writes_nothing`. Repasé a mano las cifras esperadas contra el `created_at` de
  cada reserva y los bordes de 04:59 y 05:00 UTC, y cuadran.
- RED reproducido en una copia de `3494683` con solo `tests/test_reservation_counts.py` de `77e8bba`, suite completa
  (`pytest -q -p no:cacheprovider`): `ImportError: cannot import name 'ReservationCounts'` ·
  `Interrupted: 1 error during collection` · `1 error in 1.15s`. Con `--continue-on-collection-errors`:
  `1217 passed, 58 warnings, 1 error in 128.09s`. Es lo que espera el plan (`plan.md:839-840`, fila "I RED (E1)",
  `plan.md:111`).
- Criterio de aceptación (`plan.md:841`): la compuerta (abajo) y los dos mutantes. Cada mutante va en su copia de
  `git archive 77e8bba` con un solo cambio (`diff -r` contra la copia limpia: solo la línea mutada), suite completa,
  los dos en paralelo (base SQLite en memoria). Los dos mueren con las cifras y los tests de la tabla del plan
  (`plan.md:482-483`):

  | Mutante | Cambio | Resultado | Lo mata |
  |---|---|---|---|
  | MI1 | la cuenta `pending` con `Reservation.status == ReservationStatus.pending` (`435c435`) | `4 failed, 1220 passed, 58 warnings` | `test_every_reservation_counts_once_by_its_real_status`, `test_the_period_is_a_range_of_creation_days_in_colombia[from-the-13th]`, `[up-to-the-12th]`, `[only-the-13th]` |
  | MI2 | sin `.where(*_created_within(created_since, created_before))` (`441d440`) | `4 failed, 1220 passed, 58 warnings` | `test_the_period_is_a_range_of_creation_days_in_colombia[from-the-13th]`, `[up-to-the-12th]`, `[only-the-13th]`, `[a-period-with-none]` |

- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files` ·
    `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1224 passed, 58 warnings in 140.17s` · `TOTAL 1580 10 248 6 99.12%`.
  - Las 10 líneas sin cubrir son las de la línea base (`database.py` 31-35, `main.py` 88, `user_repository.py` 95,
    `user.py` 112 y 126, `tourist_services_service.py` 76 y 352). Los dos archivos de `app` tocados están entre los
    `41 files skipped due to complete coverage`. Avisos: 58 → 58.
  - Coincide con la fila "I GREEN (E1)" (`plan.md:112`), con el criterio de aceptación (`plan.md:841`) y con lo que
    pegó el handoff.
  - Contra la línea base (`verificacion.md:185-211`): tests de 1111 a 1224, cobertura de 99,02 % a 99,12 %, 4 → 4
    kept, ruff 0 y mypy 0. Contra la auditoría de H: 1217 → 1224, 94 → 95 archivos formateados, mypy 89 → 90.
- Archivos tocados, aparte: `python -m ruff format --check` → `3 files already formatted`; `python -m ruff check` →
  `All checks passed!`; `python -m mypy` → `Success: no issues found in 3 source files`.
- AGENTS.md:
  - Capas: el repositorio solo arma la consulta y no decide la transacción. El servicio no importa FastAPI ni
    Starlette y devuelve un `NamedTuple` del dominio (ADR-0024). `import-linter`: 4 kept.
  - La definición de reserva viva la sigue decidiendo el repositorio (ADR-0028/0030): las cuatro cuentas reutilizan
    `_in_status`, y quien compara la columna `status` fuera del repositorio sigue en 0 (comando 11).
  - No hay excepción de dominio nueva, ni modelo, ni ruta, ni variable de entorno, ni migración.
  - Docstrings Google en inglés.
  - Los tests no usan mocks: el reloj es el `monkeypatch` de `availability_rules.utc_now`. Paquetes, turistas,
    reservas y servicio salen de `persist_package`, `persist_user`, `persist_reservation` y `reservation_service` de
    `tests/conftest.py` (B16).
  - Ninguna aserción sobre texto en español: se comparan valores de `ReservationCounts`, su suma y el enumerado
    `status`.
  - La fase no tiene caminos de fallo propios (el servicio no lanza nada); los 422 y el guard son de J, como fija el
    plan.
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 1 a 19, 21 y 22 se
  corrieron en HEAD frente a una copia de `3494683`. Se mueven solo los que mueve I: 6 → `12` y `7` (eran 11 y 6; ya
  son las cifras finales); 8 → `0` y `4` (eran 0 y 0; finales); 17 → `5` fuentes `.py` (era 4; final; `10` con los
  `.pyc` de `tests/__pycache__`, el opcional de la auditoría de C).
  - Sin cambio: 1 → `3`; 2 → `26`, `1`, `4`; 3 → `2`; 4 → `7`; 5 → `1`; 7 → `41`; 9 → `5`; 10 → `1`; 11 → `10` y `0`;
    12 → `16` y `0`; 13 → `2` y `1`; 14 → `0`; 15 → `3`; 16 → `9` y `13`; 18 → `1`, `0` y `0`; 19 → `2` y `2`;
    21 → `1`, `2` y `2`; 22 → `0`, `0` y `0`.
  - El 20 da `17` (app 8, tests 7, docs/adr 2; faltan los dos README de K). El comando 23 es la compuerta de arriba.
- La fase I no necesita PostgreSQL. El paso PG4 de David va después de J (`plan.md:868`).

## Auditoría Fase J — 2026-12-15
**Veredicto Fase J: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `d077afa`; `git status --short` vacío al empezar y antes de escribir este bloque. Las copias de esta
  auditoría van fuera del repo, en `%TEMP%\audit-be17-J-1`, una carpeta nueva con una subcarpeta por copia (`probe`,
  `red`, `mj1`, `mj2`), todas sacadas con `git archive` y ninguna con `.env`. En la copia `probe` de `98907cf`, un test
  desechable `assert False, app.__file__`, con cwd y `PYTHONPATH` = la copia, imprime
  `C:\Users\dalde\AppData\Local\Temp\audit-be17-J-1\probe\app\__init__.py`: cada copia importa su propio `app`.
- Commits:
  - `git show --stat 98907cf`, padre `ac6eb65` (E3 del plan). Toca los cuatro archivos de "Archivos (4)" de la Fase J
    (`plan.md:859-860`) y ninguno más: `app/api/routers/reservation.py` (`28 +`), `app/schemas/reservation.py`
    (`41 +`), `tests/test_reservation_counts.py` (`77 +`) y `tests/test_route_guards.py` (`1 +`);
    `4 files changed, 147 insertions(+)`.
  - `d077afa` (hijo de `98907cf`) toca solo `handoff-Fase_J.md` y `progress.json`. La fase no trae migración.
  - `plan.md`: `git diff 15f9cf8 HEAD` da `70 insertions(+)` y ninguna línea quitada, todas de E3 (`ac6eb65`, que
    además toca solo `docs/bitacora/2026-12-15.md`). Entre `ac6eb65` y HEAD no cambia. `git diff --check ac6eb65
    98907cf` no da errores; `git ls-files --eol` de los cuatro: `i/lf w/lf`.
- Contenido: extraje el bloque `~~~~diff` del Anexo J (`plan.md:4317-4515`, 199 líneas, ningún `\r`) y lo comparé con
  `diff` contra `git diff 98907cf^ 98907cf` (199 líneas): idénticos byte a byte, líneas `index` incluidas
  (`f72ba32..7de8df9`, `4b27bee..7efd924`, `d0e8f5b..9b83816`, `3137970..0e92c9c`, confirmadas con
  `git rev-parse <commit>:<ruta>` en `ac6eb65` y `98907cf`).
- Cambios exactos presentes:
  - `CreationPeriod(BaseModel)` (`app/schemas/reservation.py:200`): `created_from` y `created_to` opcionales;
    `check_order` llama a `_check_order` (`:217`), así que un período invertido da 422.
  - `ReservationCountsResponse(BaseModel)` (`:221`): `pending`, `confirmed`, `cancelled` y `expired`, las cuatro
    obligatorias (`:235-238`). Es un DTO de salida que no hereda de uno de entrada (A9).
  - La ruta `GET /reservas/por-estado` (`app/api/routers/reservation.py:125-148`, `count_reservations_by_status`):
    `response_model=ReservationCountsResponse`, `dependencies=[Depends(get_current_admin_user)]`,
    `query: Annotated[CreationPeriod, Query()]`; delega en `counts_by_status` y arma la respuesta con
    `ReservationCountsResponse.model_validate(counts._asdict())` (`:148`).
  - El inventario: `ProtectedRoute("GET", "/reservas/por-estado", "admin")` (`tests/test_route_guards.py:56`).
    `field_dict` ya tenía `created_from` y `created_to` desde H (`app/main.py:64-65`), como dice el plan.
  - Fuera de alcance respetado: ni ingresos ni proporción de pagadas (BE-75).
- Mensaje de commit: el cuerpo de `git cat-file commit 98907cf` (sin la cabecera) comparado con `cmp` contra
  `plan.md:871-883` sin la sangría de dos espacios: idéntico, con el trailer `Co-Authored-By`.
- `progress.json` (commit `d077afa`): el JSON es válido.
  - `Fase_J` está `completed` con commit `98907cf`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_J` a `Fase_K`, y `last_handoff` está presente.
  - En `git show d077afa -- docs/deuda/BE-17/progress.json` solo cambian esas cuatro líneas; `allowed_statuses` y
    `edit_rules` no cambian (`edit_rules` igual que en `596207c`).
- Tests (RED primero): los 7 casos HTTP y los 3 del inventario existen y pasan (`pytest -rA` en el repo: `11 passed`,
  contando `test_every_route_is_listed_as_protected_or_public`):
  - HTTP (`tests/test_reservation_counts.py:111-179`): `test_an_admin_or_a_superadmin_reads_the_counts[admin]` y
    `[superadmin]`, `test_the_period_goes_in_the_query_string`,
    `test_with_no_reservation_the_four_counts_answer_zero`, `test_a_malformed_period_answers_422[inverted]` y
    `[no-date]`, y `test_the_contract_publishes_an_optional_period_and_four_counts`.
  - Inventario: `…without_token[GET /reservas/por-estado]`, `…verification_token_as_bearer[GET /reservas/por-estado]`
    y `test_admin_route_rejects_tourist[GET /reservas/por-estado]`.
- RED reproducido en una copia de `ac6eb65` con solo los dos archivos de `tests/` de `98907cf` (`diff -rq` contra la
  copia de `98907cf`: solo los dos de `app`), suite completa (`pytest -q -p no:cacheprovider --no-cov`):
  `11 failed, 1223 passed, 58 warnings in 134.65s`. Los once son los diez de arriba y el inventario global; fallan con
  `assert 404 == 200` (4), `assert 404 == 422` (2), `assert 404 == 401` (2), `assert 404 == 403` (1),
  `KeyError: '/reservas/por-estado'` y el `AssertionError` del inventario. Es lo que espera el plan (`plan.md:865`,
  fila "J RED (E1)", `plan.md:113`).
- Criterio de aceptación (`plan.md:866`): la compuerta (abajo) y los dos mutantes. Cada mutante va en su copia de
  `git archive 98907cf` con un solo cambio (`diff -r` contra la copia limpia: solo la línea quitada), suite completa,
  uno tras otro. Los dos mueren con las cifras y los tests de la tabla del plan (`plan.md:484-485`):

  | Mutante | Cambio | Resultado | Lo mata |
  |---|---|---|---|
  | MJ1 | sin `dependencies=[Depends(get_current_admin_user)]` en `GET /reservas/por-estado` (`128d127`) | `3 failed, 1231 passed, 60 warnings` | `…without_token[GET /reservas/por-estado]`, `…verification_token_as_bearer[GET /reservas/por-estado]`, `test_admin_route_rejects_tourist[GET /reservas/por-estado]` |
  | MJ2 | sin `_check_order(self.created_from, self.created_to)` en `CreationPeriod.check_order` (`217d216`) | `1 failed, 1233 passed, 59 warnings` | `test_a_malformed_period_answers_422[inverted]` |

- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py` (`Raíz del repo: C:\projects\ecotur-asoprado ·
  Python 3.14.3`). Salió con 0 en el primer intento, sin `DLL load failed` ni bloqueo de Application Control, y sin
  `--soft`.
  - Cifras: `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files` ·
    `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
    `1234 passed, 60 warnings in 131.19s` · `TOTAL 1592 10 248 6 99.13%`.
  - Las 10 líneas sin cubrir son las de la línea base (`database.py` 31-35, `main.py` 88, `user_repository.py` 95,
    `user.py` 112 y 126, `tourist_services_service.py` 76 y 352). Los dos archivos de `app` tocados están entre los
    `41 files skipped due to complete coverage`. Avisos: 58 → 60, los dos 422 nuevos (`StarletteDeprecationWarning`
    de `HTTP_422_UNPROCESSABLE_ENTITY`, fila S5 del backlog, ya conocida; MJ2, con un 422 menos, da 59).
  - Coincide con la fila "J GREEN (E1)" (`plan.md:114`), con el criterio de aceptación (`plan.md:866`) y con lo que
    pegó el handoff.
  - Contra la línea base (`verificacion.md:185-213`): tests de 1111 a 1234, cobertura de 99,02 % a 99,13 %, 4 → 4
    kept, ruff 0 y mypy 0. Contra la auditoría de I: 1224 → 1234, 99,12 % → 99,13 %, 95 archivos y mypy 90 sin
    cambio.
- Archivos tocados, aparte: `python -m ruff format --check` → `4 files already formatted`; `python -m ruff check` →
  `All checks passed!`; `python -m mypy` → `Success: no issues found in 4 source files`.
- AGENTS.md:
  - Capas: el router recibe, delega en el servicio y devuelve un DTO (`response_model`), nunca el modelo ORM; el
    servicio devuelve el `NamedTuple` `ReservationCounts` y el router arma el cuerpo (ADR-0024). `import-linter`:
    4 kept.
  - Autorización: el guard de admin en la ruta es su único control de rol (ADR-0012); ningún `if role ==`. La ruta
    está en el inventario de `tests/test_route_guards.py` como `"admin"`, y por eso entra en `ADMIN_ROUTES` (turista
    → 403).
  - No hay excepción de dominio nueva, ni modelo, ni variable de entorno, ni migración. Docstrings Google en inglés.
  - Los tests no usan mocks. Usuarios, cabeceras, paquetes y reservas salen de `persist_user`, `make_auth_headers`,
    `persist_package` y `persist_reservation` de `tests/conftest.py`, vía el fixture `seven`.
  - Ninguna aserción sobre texto en español: se comparan códigos HTTP, el cuerpo exacto de las cuatro cuentas, el
    `raw_field` de cada error del 422 (bajo la clave `detalle` del handler, el mismo contrato que afirma H) y el
    OpenAPI.
  - Caminos: feliz (admin y superadmin; el período), borde (sin reservas, cuatro ceros; el OpenAPI) y fallo (dos 422;
    y en el inventario, sin token y con token de verificación → 401, turista → 403).
- No es la última fase, así que la "Verificación final" todavía no se ejecuta entera. Los comandos 1 a 19, 21 y 22 se
  corrieron en HEAD; el 17, con el `--include=*.py` de E3, punto 1. Se mueven solo los que mueve J, y quedan en sus
  cifras finales: 1 → `4` (era 3); 2 → `27`, `1`, `4` (eran 26, 1, 4); 3 → `3` (era 2); 4 → `8` (era 7); 15 → `4`
  (era 3).
  - Sin cambio: 5 → `1`; 6 → `12` y `7`; 7 → `41`; 8 → `0` y `4`; 9 → `5`; 10 → `1`; 11 → `10` y `0`; 12 → `16` y
    `0`; 13 → `2` y `1`; 14 → `0`; 16 → `9` y `13`; 17 → `5` (`10` sin el filtro, por los `.pyc` de
    `tests/__pycache__`); 18 → `1`, `0` y `0`; 19 → `2` y `2` (los pone en 6 y 6 la fase K); 21 → `1`, `2` y `2`;
    22 → `0`, `0` y `0`.
  - El 20 da `17`, como después de I: J no añade archivos (app 8, tests 7, docs/adr 2; faltan los dos README de K).
    El comando 23 es la compuerta de arriba.
- Lo que queda fuera de esta auditoría, por el plan:
  - PG4 es de David, después del commit de J (`plan.md:868`, `plan.md:1127-1142`). Al cerrar esta auditoría no hay
    salida suya en el repo, y el handoff lo declara pendiente (`handoff-Fase_J.md:8-9`).
  - El parche del docstring de E3 (`plan.md:4830-4843`) va después de esta auditoría y antes de K. No está aplicado:
    `grep -c "four tourists" tests/test_reservation_counts.py` → `1` y `"seven tourists"` → `0`. Por eso el opcional
    de la auditoría de I sigue abierto, y el commit de J es idéntico al Anexo J.

## Auditoría Fase K — 2026-12-15
**Veredicto Fase K: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-17`):

- Árbol: HEAD `578a4b1`; `git status --short` vacío al empezar y antes de escribir este bloque. La fase no trae tests
  ni mutantes, así que no hizo falta ninguna copia del repo. Los archivos de comparación (el bloque del Anexo, el diff
  del commit y los mensajes) van en `%TEMP%\audit-be17-K1`, una carpeta nueva fuera del repo.
- Commits:
  - `git show --stat d9f3df5`, padre `4047924`: `README.es.md | 7 +++++++`, `README.md | 7 +++++++`,
    `2 files changed, 14 insertions(+)`. Son los dos de "Archivos (2)" de la Fase K (`plan.md:887`) y ninguno más.
  - `578a4b1` (hijo de `d9f3df5`) toca solo `handoff-Fase_K.md` y `progress.json`.
  - Entre `d077afa` (progreso de J) y `d9f3df5` hay tres commits que no son de ninguna fase: `d4dd3ea` (solo
    `gaps.md`), `14df6c1` (solo `tests/test_reservation_counts.py`, 1 línea) y `4047924`
    (`docs/bitacora/2026-12-15.md` y `handoff-Fase_J.md`, con la salida de PG4). Ninguno toca los README.
  - `plan.md`: `git diff 15f9cf8 HEAD` da `70 insertions(+)` y ninguna línea quitada. El único commit que lo toca
    después de `15f9cf8` es `ac6eb65` (E3).
- Contenido: extraje el bloque `~~~~diff` del Anexo K (`plan.md:4521-4570`, 50 líneas) y lo comparé con `diff`
  contra `git diff 4047924 d9f3df5` (50 líneas). Son idénticos, líneas `index` incluidas. `git rev-parse` de los
  README da `a00499c` (`README.es.md`) y `63935ab` (`README.md`) en `4047924`, y `9fd54bb` y `c148815` en `d9f3df5`,
  como dice el Anexo. `git diff --check 4047924 d9f3df5` no da errores, y `git ls-files --eol` da `i/lf w/lf`.
- Cambios exactos presentes (`plan.md:888-891`):
  - En "Public Routes"/"Rutas Públicas":
    `GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`.
  - Después del párrafo de `POST /reservas/`: `GET /reservas/mias?group=upcoming&limit=20&offset=0`,
    `GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31` y
    `GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`.
  - Un párrafo sobre el estado real, `service_name` (E1), la paginación, los filtros, el `[]` y el 422.
  - Cada ejemplo lleva valores, y el texto dice que un filtro que no se usa no se envía: uno vacío responde 422 y una
    `cedula` vacía, `[]`.
  - Lo contrasté con el código: `limit` es `Field(20, ge=1, le=100)` y `offset` es `Field(0, ge=0)`
    (`app/schemas/reservation.py:102-103`); `group` vale `upcoming` por defecto (`:113`). Las cuatro rutas reciben su
    modelo con `Query()` (`app/api/routers/reservation.py:60-62`, `:87-93` y `:125-131`;
    `app/api/routers/service.py:64-67`).
  - Fuera de alcance respetado: no hay notas de versión.
- Mensaje de commit: comparé `git log -1 --format=%B d9f3df5` con `diff` contra `plan.md:898-906` sin la sangría de
  dos espacios. Es idéntico, con el trailer `Co-Authored-By`.
- `progress.json` (commit `578a4b1`): el JSON es válido.
  - `Fase_K` está `completed` con commit `d9f3df5`, un hash real según `git show --stat`.
  - `current_target` pasa de `Fase_K` a `null`. Es la última fase, y así quedan los ítems cerrados (p. ej. `BE-15`,
    `BE-19`).
  - `last_handoff` está presente.
  - En el diff solo cambian esas cuatro líneas; `allowed_statuses` y `edit_rules` no cambian. Las once fases están
    `completed`.
- Tests (RED primero): no aplica (`plan.md:892`). La comprobación de la fase,
  `grep -c "/reservas/\|disponibilidad" README.md README.es.md`, da `6` y `6`; en `4047924` daba `2` y `2`.
- Criterio de aceptación (`plan.md:894`): la compuerta sale en 0 con `1234 passed`, sin cambios (abajo).
- Compuerta re-ejecutada con `./venv/Scripts/python.exe scripts/check.py`. Salió con 0 en el primer intento, sin
  `DLL load failed` ni bloqueo de Application Control, y sin `--soft`.
  - Cifras: `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files` ·
    `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro KEPT) ·
    `Documentación coherente` · `1234 passed, 60 warnings in 145.31s (0:02:25)` · `TOTAL 1592 10 248 6 99.13%`.
  - Las 10 líneas sin cubrir son las de la línea base (`database.py` 31-35, `main.py` 88, `user_repository.py` 95,
    `user.py` 112 y 126, `tourist_services_service.py` 76 y 352).
  - Contra la línea base (`verificacion.md:185-213`): tests de 1111 a 1234, cobertura de 99,02 % a 99,13 %, 4 → 4
    kept, ruff 0 y mypy 0 (en 90 archivos; eran 86). Contra la auditoría de J y el handoff de K: las mismas cifras.
  - `ruff` y `mypy` sobre los archivos tocados no aplican: son dos `.md`, sin ningún `.py`.
- Verificación final (`plan.md:1152-1198`), entera, en Git Bash desde la raíz, después de la compuerta. El 17 se corre
  con el `--include=*.py` de E3, punto 1:

  | # | Esperado | Medido |
  |---|---|---|
  | 1 | 4 | `4` |
  | 2 | 27; 1; 4 | `27`; `1`; `4` |
  | 3 | 3 | `3` |
  | 4 | 8 | `8` |
  | 5 | 1 | `1` |
  | 6 | 12 y 7 | `12` y `7` |
  | 7 | 41 | `41` |
  | 8 | 0; 4 | `0`; `4` |
  | 9 | 5 | `5` |
  | 10 | 1 | `1` |
  | 11 | 10; 0 | `10`; `0` |
  | 12 | 16; 0 | `16`; `0` |
  | 13 | 2; 1 | `2`; `1` |
  | 14 | 0 | `0` |
  | 15 | 4 | `4` |
  | 16 | 9; 13 | `9`; `13` |
  | 17 (E3) | 5 | `5` (sin el filtro, `10`: los `.pyc` de `tests/__pycache__/`) |
  | 18 | 1; 0 y 0 | `1`; `0` y `0` |
  | 19 | 6 y 6 | `6` y `6` |
  | 20 | 19: app 8, tests 7, docs/adr 2, README 2 | `19`: app 8, tests 7, docs/adr 2, README 2 |
  | 21 | 1; 2; 2 | `1`; `2`; `2` |
  | 22 | 0; 0 y 0 | `0`; `0` y `0` |
  | 23 | exit 0; 1234 passed; ≥ 99,02 %; 95 files; mypy 0 en 90; 4 kept | la compuerta de arriba: igual |

  - Los 19 archivos del 20 son exactamente los de la Regla de alcance (`plan.md:498-505`). Fuera de `app`, `tests`,
    `docs/adr` y los README, desde `f08cae0` solo cambian documentos: `docs/deuda/BE-17/`, las bitácoras del 14 y el
    15 de dic, `docs/sesiones/mentor.md`, y `docs/CONTEXT.md`, `docs/PLAN.md` y `docs/backlog.md`. Esos tres últimos
    los tocan `382836a`, `1fe1674` y `0c6bfdc`, todos anteriores a la aprobación y a la fase A.
- E3:
  - Punto 2: `grep -c "seven tourists" tests/test_reservation_counts.py` → `1`, y
    `grep -rn --include=*.py "four tourists" tests app | wc -l` → `0`.
  - El commit `14df6c1` (padre `d4dd3ea`, después de la auditoría de J y antes de K) cambia una sola línea. Su hunk
    es idéntico al parche de `plan.md:4831-4842`, y su mensaje es el de `plan.md:4855-4859` más el trailer
    `Co-Authored-By`. Ese archivo no cambia entre `14df6c1` y HEAD.
  - Con eso quedan atendidos los dos opcionales anteriores: el de la Fase C (el comando 17, `ac6eb65`, E3 punto 1) y
    el de la Fase I (el docstring, `14df6c1`).
- AGENTS.md: la fase solo toca documentación. El commit sigue Conventional Commits, en inglés, con un cuerpo que
  explica el porqué (§9). `check_docs` sale en verde.
- Una observación que no es hallazgo de K y no cambia nada: el asunto del commit `d4dd3ea` dice
  `(0 blocking, 1 optional)`, pero su bloque en este archivo dice `0 opcionales`. `check_docs` lee el bloque.
- Lo que queda por el plan después de esta auditoría (no son hallazgos):
  - R2: la viñeta de AGENTS §3, que commitea David.
  - R3: el cierre (CONTEXT, PLAN §2b y backlog, con BE-17 y BE-18 "Hecho").
  - Las filas sugeridas de R1 y de R4 a R9.
  - Las dos líneas del `.env` de David, de vuelta a sus valores (`plan.md:1141-1142`).
  - El PR, que lo abre David.
