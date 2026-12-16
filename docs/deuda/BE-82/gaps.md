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
