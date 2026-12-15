# Handoff — BE-17 · Fase B (las reglas puras del calendario)

- **Commit de la fase:** `a2c8493` — `feat(services): add the bookable span and the open days of a range` (mensaje
  exacto del plan, con el trailer `Co-Authored-By`; `git log -1 --format=%B` comparado con `diff` contra
  `plan.md:570-586` sin la sangría: idéntico).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `6722010`.
- `current_target` = `Fase_B`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0, refrescado). `Base develop` de `verificacion.md`
  (única entrada): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `91 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1111 passed, 45 warnings in 124.80s (0:02:04)` ·
  `TOTAL 1422 10 214 6 99.02%`. Igual que la línea base de `verificacion.md`.

## Archivos tocados

- `app/services/availability_rules.py`: `bookable_span(today, min_lead_days)` y
  `open_days(mode, windows, requested, bookable, held)` nuevas; `check_reservation_day` usa `bookable_span` (sus
  textos no cambian); el import gana `Collection`.
- `tests/test_availability_rules.py`: 13 casos nuevos (2 de `bookable_span`, 7 de rango, 1 de franjas y días
  ocupados, 2 mal formados, 1 de antelación mayor que el horizonte) y la docstring del módulo nombra BE-17.

Método: el bloque `~~~~diff` del Anexo B (`plan.md:1425-1626`, 202 líneas) extraído a un archivo fuera del repo;
`git -c core.autocrlf=false apply --check` con `--include="tests/*"` y con `--exclude="tests/*"`, sin error; después
`apply --include="tests/*"` (RED) y `apply --exclude="tests/*"` (GREEN). `git diff` del árbol comparado con `diff`
contra el bloque extraído, antes del commit: idéntico, líneas `index` incluidas (`2fc84b5..5535ce9` y
`8929249..62b17df`).

## TDD

- **RED** (solo `tests/test_availability_rules.py`), `python -m pytest -q`:
  `ImportError: cannot import name 'bookable_span' from 'app.services.availability_rules'` ·
  `Interrupted: 1 error during collection`. Con `--continue-on-collection-errors`:
  `1075 passed, 45 warnings, 1 error in 108.95s`. Lo que el plan espera.
- **GREEN**, el módulo solo: `49 passed in 0.71s`.
- **Mutantes MB1–MB5** (criterio de aceptación), cada uno en su copia fuera del repo (sin `.env`, sin `venv` ni
  `.git`), suite completa con `pytest -q`, uno tras otro. Todos muertos, con las cifras de la tabla del plan:

| Mutante | Cambio | Resultado |
|---|---|---|
| MB1 | `bookable_span` abre en `min_lead_days - 1` | `6 failed, 1118 passed` (4 de reglas, 1 de `test_reservation_service.py`, 1 de `test_reservations.py`) |
| MB2 | `open_days` sin `and day not in held` | `1 failed, 1123 passed` (`test_open_days_follow_the_windows_and_leave_out_the_held_ones`) |
| MB3 | `open_days` recorre `requested` sin el tramo | `7 failed, 1117 passed` |
| MB4 | `open_days` sin `offers_day(...)` | `3 failed, 1121 passed` |
| MB5 | `open_days` sin el `+ 1` del último día | `4 failed, 1120 passed` |

  Las dos primeras tandas no midieron nada (la primera, por el envoltorio `timeout` de bash: salida vacía; la
  segunda, porque a las copias les faltaban `scripts/` y `docs/`: `2 errors during collection` en `test_check.py` y
  `test_check_docs.py`). Se completaron las copias y la tercera tanda es la de la tabla. Ningún cambio en el repo.
- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): los casos nuevos son de funciones
  puras, sin mocks ni usuarios ni tokens; nombres en inglés; ninguna aserción sobre texto en español; casos felices, de
  borde y de fallo presentes. No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `a2c8493`)

```
 app/services/availability_rules.py | 54 +++++++++++++++++++--
 tests/test_availability_rules.py   | 99 +++++++++++++++++++++++++++++++++++++-
 2 files changed, 149 insertions(+), 4 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento (sin `DLL load failed` ni bloqueo de
Application Control; mypy sin `--soft`). Bloque RESUMEN literal:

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
`1124 passed, 45 warnings in 111.38s (0:01:51)` · `TOTAL 1430 10 214 6 99.03%`. Las 10 líneas sin cubrir son las de
la línea base (`database.py` 31-35, `main.py` 82, `user_repository.py` 95, `user.py` 112 y 126,
`tourist_services_service.py` 76 y 352).

Archivos tocados, aparte: `python -m ruff format --check` → `2 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 2 source files`.

Ratchet: tests 1111 → 1124 (+13), cobertura 99.02 % → 99.03 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (86
archivos). Coincide con la fila "B GREEN (E1)" de "Qué medí" del plan.

## Residuales y dudas

- Ninguno. Los tests de `check_reservation_day` siguen en verde sin tocarlos (criterio de aceptación).
- `open_days` no la llama nadie todavía (fuera de alcance: fase C).
- Siguiente fase: `Fase_C` (Anexo C: `held_days`, `available_days` y las fábricas de `tests/conftest.py`).
