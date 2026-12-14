# Handoff — BE-17 · Fase A (ADR-0031 y la línea de estado de ADR-0002)

- **Commit de la fase:** `f33b3d5` — `docs(adr): add ADR-0031 on reservation queries that only read` (mensaje
  exacto del plan, con el trailer `Co-Authored-By`; comparado con `diff` contra `plan.md:534-551` sin la sangría:
  idéntico).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `15f9cf8`.
- `current_target` = `Fase_A`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `91 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1111 passed, 45 warnings in 48.64s` ·
  `TOTAL 1422 10 214 6 99.02%`. Igual que la línea base de `verificacion.md`.

## Archivos tocados

- `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md` (nuevo, 119 líneas).
- `docs/adr/0002-modelo-de-reservas.md` (solo su línea de estado, líneas 3-5).

Método: el bloque `~~~~diff` del Anexo A (`plan.md:1280-1419`, 140 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check -v` (los dos archivos) y `apply`, exit 0. Después, `<fecha>` → `14 dic 2026`
(E2, nota 5), una vez en cada archivo. Comprobaciones:

- `grep -c "<fecha>" docs/adr/0031-*.md docs/adr/0002-*.md` → `0` y `0`.
- ADR-0031 comparado con `diff` contra las líneas `+` del Anexo con la fecha sustituida: idéntico. Ningún `\r` en los
  dos archivos.
- ADR-0031, línea 3: `- **Estado:** aceptado (David, 14 dic 2026, al aprobar el plan de BE-17)`. ADR-0002, línea 5:
  `ADR-0031** (14 dic 2026): calcular la disponibilidad no vence ninguna reserva. El resto sigue vigente.`
- El punto 3 de ADR-0031 lleva la precisión de E2 (los dos extremos del rango, obligatorios e incluidos; sin uno, 422),
  tal como viene en el Anexo.

## Diff del commit (`git show --stat HEAD` sobre `f33b3d5`)

```
 docs/adr/0002-modelo-de-reservas.md                |   4 +-
 ...reservas-solo-leen-y-muestran-el-estado-real.md | 119 +++++++++++++++++++++
 2 files changed, 121 insertions(+), 2 deletions(-)
```

Coincide con P1 (a): "119 líneas nuevas y 2 cambiadas".

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py --no-tests` (la comprobación que pide la fase): exit 0 ·
`91 files already formatted` · `All checks passed!` · `Success: no issues found in 86 source files` ·
`Analyzed 65 files, 200 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`Compuerta superada.`

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento. Bloque RESUMEN literal:

```
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Cifras literales: `91 files already formatted` · `All checks passed!` · `Success: no issues found in 86 source files`
· `Analyzed 65 files, 200 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1111 passed, 45 warnings in 45.01s` · `TOTAL 1422 10 214 6 99.02%`.

Ratchet: tests 1111 → 1111, cobertura 99.02 % → 99.02 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0. Coincide con la
fila "A (ADR-0031, ADR-0002; E1)" de "Qué medí" del plan (91 files, 86 source files, 200 dependencies, 4 kept). La fase
no toca ningún `.py`: `ruff`/`mypy` sobre archivos tocados no aplican.

## Residuales y dudas

- TDD no aplica (documentación fuera de `check_docs`, según el plan); `test-sanitizer` no aplica (no hay tests en la
  fase).
- **Cambios ajenos aparecidos durante la fase (no son míos, no los toqué ni los añadí):** a las 14:29:33, mientras
  corría la compuerta de arranque, aparecieron `docs/bitacora/2026-12-14.md` modificado (46 líneas añadidas) y
  `docs/commit-msg.txt` sin seguimiento, cuyo texto es el mensaje de un commit
  `docs(bitacora): log the contrast of the approved BE-17 plan`: el trabajo de otra sesión (Mentor). El arranque
  estaba limpio. Para no arrastrarlos, cada commit de esta fase se hizo con `git add` de mis archivos y
  `git commit -- <rutas>` (solo esas rutas), y el índice se comprobó antes de commitear. Quedan sin commitear en el
  árbol: el `git status` final no está limpio por ellos.
- Siguiente fase: `Fase_B` (Anexo B: `bookable_span` y `open_days` en `app/services/availability_rules.py`, con sus
  tests).
