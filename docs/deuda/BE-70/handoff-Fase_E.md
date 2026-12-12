# Handoff — BE-70 · Fase E (las reglas puras del día que se puede reservar)

- **Commit de la fase:** `74d355f` — `feat(services): add the rules of the day a reservation may take`
  (el mensaje exacto del plan, `plan.md:595-609`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico salvo el salto de línea final que añade `git log --format=%B`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `c300a22` (bitácora de la fase D, su auditoría y el P1 de
  David).
- `current_target` = `Fase_E`. La fase no tiene precondición "Antes de empezar".
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `Success: no issues found in 77 source files` · `Analyzed 60 files, 166 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1010 passed, 40 warnings in 31.13s` · `TOTAL 1253 10 192 6 98.89%` ·
  `Compuerta superada.` Igual que la salida de la fase D (`handoff-Fase_D.md`); ruff 0 y mypy 0.

## Archivos tocados

- `app/services/availability_rules.py`: docstring del módulo; `offers_day(mode, windows, day)` (un paquete en
  `always` con franjas o en `date_ranges` sin ellas no ofrece ningún día) y `check_reservation_day(day, today,
  min_lead_days)` (`BusinessRuleViolationError` antes de `today + min_lead_days` o después de
  `today + OFFER_HORIZON_DAYS`).
- `tests/test_availability_rules.py`: docstring del módulo, imports y 14 casos (8 de `offers_day`, 2 que entran,
  3 que no, 1 de la antelación del paquete).

Método: el bloque `~~~~diff` del Anexo E (`plan.md:2091-2242`, 152 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Ningún cambio fuera del Anexo.

## TDD

- RED, solo el archivo de tests aplicado, `pytest -q`: `Interrupted: 1 error during collection` · `1 error in 0.44s`;
  el error: `ImportError: cannot import name 'check_reservation_day' from 'app.services.availability_rules'`. Con
  `--continue-on-collection-errors`: `988 passed, 40 warnings, 1 error in 30.37s` (lo que espera el plan).
- GREEN: `tests/test_availability_rules.py` → `36 passed`; la compuerta de abajo.
- **Mutantes del criterio**, en una copia `git archive HEAD` del scratchpad con los dos archivos de la fase, uno a uno,
  `pytest -q tests/test_availability_rules.py` (las reglas son puras: solo ese archivo las importa en esta fase), nunca
  en el árbol de trabajo:
  - **ME1** (`always` → `return True`): muerto, `1 failed, 35 passed`:
    `test_a_package_offers_the_days_of_its_mode_and_windows[always-with-windows]`.
  - **ME2** (`start < day <= end`): muerto, `1 failed, 35 passed`: `[first]`.
  - **ME3** (antelación con `<=`): muerto, `2 failed, 34 passed`:
    `test_a_day_from_tomorrow_to_the_horizon_may_be_booked[tomorrow]`, `test_the_lead_time_is_the_package_own`.
  - **ME4** (horizonte con `>=`): muerto, `1 failed, 35 passed`:
    `test_a_day_from_tomorrow_to_the_horizon_may_be_booked[up-to-the-horizon]`.
  - **ME5** (`timedelta(days=1)` fijo): muerto, `1 failed, 35 passed`: `test_the_lead_time_is_the_package_own`.
  Los cinco coinciden con la tabla del plan (`plan.md:385-389`), tests incluidos.
- `test-sanitizer`, solo como checklist (sección "Ecotur Enterprise Test Standards"): funciones puras, ningún mock ni
  fábrica que aplique; nombres y docstrings en inglés; ninguna aserción sobre texto en español (solo `pytest.raises`
  del tipo y `is expected`); camino feliz, de fallo y bordes cubiertos. No se reescribió ninguna prueba.
- B2: `grep -rn "365" app --include=*.py | wc -l` → `2`, los de antes; el código nuevo usa `OFFER_HORIZON_DAYS`.

## Diff del commit (`git show --stat 74d355f`)

```
 app/services/availability_rules.py | 49 ++++++++++++++++++++++++++-
 tests/test_availability_rules.py   | 69 ++++++++++++++++++++++++++++++++++++--
 2 files changed, 115 insertions(+), 3 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0. Bloque RESUMEN literal:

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

Cifras literales: `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source files`
· `Analyzed 60 files, 166 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` · `1024 passed, 40 warnings in 31.41s` ·
`TOTAL 1262 10 198 6 98.90%`.

Contra el criterio de aceptación del plan (`1024 passed`, 98,90 %, mypy 77): coincide. Ratchet: cobertura 98,90 % ≥
98,89 %; contratos 4 kept = 4; ruff 0 y mypy 0 en los totales.

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m mypy` sobre los dos →
`Success: no issues found in 2 source files`.

## Residuales

- Ninguno.

## Dudas y siguiente paso

- Ninguna duda. Siguiente fase: `Fase_F` (`current_target`).
