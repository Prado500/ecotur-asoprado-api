# Gaps — BE-82

## Auditoría Fase A — 2026-12-16
**Veredicto Fase A: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase A — Dos frases de ADR-0028 que ADR-0032 declara vigentes dejan de ser exactas con la tarea: en el
punto 8, "Entre el vencimiento y la siguiente creación la tabla dice `pending`", y en el punto 9, "La fila se escribe
cuando una creación la descubre". Con ADR-0032 también marca la tarea, sin ninguna creación — evidencia:
`docs/adr/0028-…-sin-pagar.md:64` y `:70`, frente a su línea de estado (`:3-5`, "la primera frase del punto 8 […] y la
alternativa 4. El resto sigue vigente"), a `docs/adr/0032-…-sin-pagar.md:8-11` y a sus puntos 1 y 5. No es un fallo de
la ejecución: el alcance lo fijó David (B7 de la adenda) y el texto es el del Anexo A, literal. Un lector de ADR-0032
no se confunde (sus Consecuencias dicen que el vencimiento "ya no depende de que alguien reserve"); uno que lea solo
ADR-0028, sí puede. Si se corrige, lo decide David; va a Residuales.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-82`, HEAD `ea262f2`):

- Árbol: `git status --short` vacío al empezar y después de la compuerta. Las copias de trabajo de esta auditoría van
  fuera del repositorio.
- Commit de la fase: `git show --stat f2ae267`, padre `064ca63`, posterior a la aprobación (`507cec1`). Toca tres
  archivos, los de "Archivos (3)" de la Fase A: ADR-0032 (nuevo, `104 +`), ADR-0002 (`3 +-`) y ADR-0028 (`4 +-`), en los
  dos últimos solo la línea de estado. `git diff --name-status f2ae267 ea262f2`: `handoff-Fase_A.md` y `progress.json`.
  ADR-0015, ADR-0031, AGENTS.md, CONTEXT, PLAN y backlog no cambian en la fase.
- Contenido: extraje el bloque del Anexo A (`plan.md:663-800`, 138 líneas, `<fecha>` 3 veces) y lo apliqué con
  `git -c core.autocrlf=false apply --check -v` y `apply` sobre `git archive 064ca63 docs/adr`, sin error.
  - Antes de sustituir la fecha, `git hash-object` da `42d8fb0`, `1306541` y `b2d192f`, los de las líneas `index`.
  - Con `<fecha>` → `16 dic 2026` (E1, nota 3) da `18a7b75`, `502becb` y `62c9d00`, los mismos blobs que
    `git ls-tree f2ae267` y que HEAD. `diff -r` de `docs/adr` entero: vacío. Nada más cambia.
  - `grep -c "<fecha>"` → `0`, `0` y `0`; `grep -c $'\r'` → `0`, `0` y `0`; `git diff-tree --check`: sin avisos.
- Mensaje de commit: comparado con `diff` contra `plan.md:265-278` sin la sangría → idéntico, trailer incluido.
- `progress.json` (`ea262f2`): JSON válido; `Fase_A` `completed` con commit `f2ae267` (real y ancestro de HEAD);
  `current_target` `Fase_B`; `last_handoff` presente; `allowed_statuses`, `edit_rules` y las demás fases sin cambios.
- `plan.md`: no cambia desde la aprobación (`507cec1`). De las 1625 líneas entregadas (`aab0d3d`, sha256 `27c694731b76`)
  solo cambia la de **Estado**, como dice el encabezado de las Enmiendas.
- Lo que ADR-0032 cita, contrastado con su fuente: ADR-0002 "no hay scheduler" (`:79`); ADR-0028, puntos 7, 8 y 9 y
  alternativa 4; ADR-0009, punto 3; ADR-0015, punto 2; ADR-0030, punto 2 y alternativa 4; ADR-0031, punto 1; el índice
  `uq_reservation_one_pending_per_user` (`app/models/reservation.py:106`); y la prueba de Azure
  (`docs/bitacora/2026-12-15.md:738-777`: express sin jobs, `WorkloadProfiles`, disparo manual, 24 s). El disparo
  `Schedule` figura como no probado, como piden la Adenda 2 y E1 (nota 6).
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3, exit 0, primer intento):
  `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files` ·
  `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `1234 passed, 60 warnings in 124.51s` · `TOTAL 1592 10 248 6 99.13%`. Lado a lado (B4):

  | | Línea base (`verificacion.md:174-184`) | Esta auditoría |
  |---|---|---|
  | Formato | 95 archivos, 0 por formatear | igual |
  | ruff / mypy | 0 / 0 en 90 archivos | igual |
  | Contratos | 4 kept, 0 broken (65 archivos, 209 dependencias) | igual |
  | Tests | 1234 passed, 0 failed, 60 avisos | igual |
  | Cobertura | 99,13 % (1592, 10; 248, 6) | igual |
  | Sin cubrir | `database.py` 31-35 · `main.py` 88 · `user_repository.py` 95 · `schemas/user.py` 112, 126 · `tourist_services_service.py` 76, 352 | las mismas |

  Ninguna cifra baja. Coincide también con la fila "A" de "Qué medí" y con lo que pegó el handoff.
- Vigencia de la base: `origin/develop` (referencia local, sin `fetch` en esta auditoría) = `merge-base` = `1c9aab2`.
- Tests: la fase no los exige (documentación) y no toca ningún `.py`: `ruff` y `mypy` sobre archivos tocados no aplican.
  `git diff 142737c HEAD` sobre `app`, `tests`, `alembic`, `pyproject.toml` y los README: vacío.
- No es la última fase: la "Verificación final" no se ejecuta aún. De ella, los dos comandos que dependen de A dan lo
  esperado: el 11 → `1`, `1` y `1`; el 12 → `0`, `0` y `0`.
- Sin comprobar: nada de Azure ni de PostgreSQL (no son de esta fase), ni las mediciones del plan que ADR-0032 resume
  (coste del barrido, alternativas de P1 y P2), que se tomaron como dato del plan aprobado.

## Auditoría Fase B — 2026-12-16
**Veredicto Fase B: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase B — El docstring de `UnitOfWork` describe solo la transacción de una petición, y desde esta fase la usa
también la función de la tarea, que no tiene petición — evidencia: `app/repositories/unit_of_work.py:1` ("The transaction
of one request"), `:11` ("the session the request's repositories share (get_db)") y `:14` ("The request's session"),
frente a `app/services/reservation_expiry.py:47-67`. No cambia ningún comportamiento ni es un fallo de la ejecución: el
plan no lista ese archivo y el Anexo B se aplicó literal. Hoy nadie llama a esa función; la frase deja de ser exacta en la
práctica con el comando de C, cuyo Anexo tampoco toca el archivo. Va a Residuales; si se corrige, lo decide David.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-82`, HEAD `93c1f5f`):

- Árbol: `git status --short` vacío al empezar, después de la compuerta y antes de escribir este bloque. Las copias y los
  mutantes de esta auditoría van fuera del repositorio.
- Commit de la fase: `git show --stat e9afb0c`, padre `1467bfa`, ancestro de HEAD. Toca cuatro archivos, los de
  "Archivos (4)" de la Fase B: `reservation_expiry.py` (nuevo, `67 +`), `reservation_service.py`, `reservation_repository.py`
  y `tests/test_reservation_expiry.py` (nuevo, `166 +`). `tests/test_reservation_service.py` y
  `tests/test_reservation_repository.py` no cambian. `git diff --name-status e9afb0c HEAD`: `handoff-Fase_B.md` y
  `progress.json`.
- Contenido: extraje el Anexo B (340 líneas, idéntico en `aab0d3d`, en `507cec1` y en HEAD) y lo apliqué con
  `git -c core.autocrlf=false apply` sobre `git archive 1467bfa app tests`. `diff -r` contra `e9afb0c`: vacío. Los blobs
  son `5ef91a4`, `2759481`, `9d2166f` y `acc6c3a`, los de las líneas `index` del Anexo. Sin `\r`; `git diff-tree --check`,
  sin avisos.
- Cambios exactos, uno a uno: `stage_expiries` no confirma (`reservation_expiry.py:18-44`); `expire_overdue_reservations`
  la llama con `availability_rules.utc_now()` y confirma (`:65-66`); `create_reservation` llama a la primera en el punto
  donde estaba el bucle (`reservation_service.py:157`); `_expired_change` no aparece en `app/` ni en `tests/`; en el
  repositorio cambian cuatro docstrings y ninguna línea de código.
- Mensaje de commit: comparado con `diff` contra `plan.md:295-312` sin la sangría → idéntico, trailer incluido.
- `progress.json`: JSON válido; `Fase_B` `completed` con commit `e9afb0c`; `current_target` `Fase_C`; `last_handoff`
  presente; `allowed_statuses`, `edit_rules` y las demás fases sin cambios.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3, exit 0, primer intento):
  `97 files already formatted` · `All checks passed!` · `Success: no issues found in 92 source files` ·
  `Analyzed 66 files, 215 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `1240 passed, 60 warnings in 135.59s` · `TOTAL 1604 10 248 6 99.14%`. Lado a lado (B4):

  | | Línea base (`verificacion.md:174-184`) | Esta auditoría |
  |---|---|---|
  | Formato | 95 archivos, 0 por formatear | 97, 0 por formatear |
  | ruff / mypy | 0 / 0 en 90 archivos | 0 / 0 en 92 |
  | Contratos | 4 kept, 0 broken (65 archivos, 209 dependencias) | 4 kept, 0 broken (66 y 215) |
  | Tests | 1234 passed, 0 failed, 60 avisos | 1240 passed, 0 failed, 60 avisos |
  | Cobertura | 99,13 % (1592, 10; 248, 6) | 99,14 % (1604, 10; 248, 6) |
  | Sin cubrir | `database.py` 31-35 · `main.py` 88 · `user_repository.py` 95 · `schemas/user.py` 112, 126 · `tourist_services_service.py` 76, 352 | las mismas |

  Ninguna cifra baja. Son las del criterio de aceptación de la fase y las que pegó el handoff.
- Archivos tocados: `ruff check`, `ruff format --check` y `mypy` sobre los cuatro, sin errores.
- RED, reproducido en una copia de `1467bfa` con solo el test nuevo: `ModuleNotFoundError: No module named
  'app.services.reservation_expiry'` e `Interrupted: 1 error during collection`; con
  `--continue-on-collection-errors`, `1234 passed, 60 warnings, 1 error`.
- Mutantes, escritos de nuevo por esta auditoría a partir de la columna "Qué cambia" del plan (`pytest -q` completo, cada
  uno en su copia de `e9afb0c` sin `.env`, de cinco en cinco; `app.__file__` es el de la copia). Los nueve mueren, con las
  cifras del plan:

  | Mutante | Resultado | | Mutante | Resultado |
  |---|---|---|---|---|
  | MB1 | `2 failed, 1238 passed` | | MB6 | `4 failed, 1236 passed` |
  | MB2 | `2 failed, 1238 passed` | | MB7 | `1 failed, 1239 passed` |
  | MB3 | `5 failed, 1235 passed` | | MB8 | `2 failed, 1238 passed` |
  | MB4 | `5 failed, 1235 passed` | | MB9 | `1 failed, 1239 passed` |
  | MB5 | `3 failed, 1237 passed` | | | |

- AGENTS.md: el servicio nuevo no importa FastAPI ni Starlette, devuelve un `int` y cierra con `UnitOfWork`; el
  repositorio no confirma; no hay excepción de dominio, ruta, variable ni esquema nuevos que registrar. Los tests usan las
  fábricas de `conftest.py`, ningún mock y ninguna aserción sobre texto en español.
- E2: entre `f2ae267` y HEAD, en `docs/adr` cambian solo ADR-0032 (29 líneas al final; las 104 anteriores, idénticas) y la
  línea de estado de ADR-0028, los dos en `f2f4f7b`; en `plan.md`, desde `507cec1`, solo se añaden las 48 líneas de E2.
- Vigencia de la base: `origin/develop` (referencia local, sin `fetch` en esta auditoría) = `merge-base` = `1c9aab2`.
- No es la última fase: la "Verificación final" no se ejecuta aún. De ella, los comandos que dependen de B dan lo
  esperado: 1 → `1`, en `reservation_expiry.py:35`; 2 → `1`; 3 → `3`; 4 → `1` y `1` (el comando es de C); 9 → `5` y `13`;
  10 → `1`.
- Sin comprobar: que la tarea y una creación coincidan a la vez sin duplicar la auditoría (SQLite no lo permite: es PG2 de
  David, tras C); nada de Azure ni de PostgreSQL; la ejecución de `expire_overdue_reservations` fuera de los tests, porque
  aún no la llama nadie.
