# Handoff — BE-70 · Fase C (los tres campos de `Settings` de las reservas)

- **Commit de la fase:** `ce7fdf6` — `feat(config): add the payment window and the wait after unpaid reservations`
  (el mensaje exacto del plan, `plan.md:527-541`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `96c52fc` (auditoría de la fase B, PASS).
- `current_target` = `Fase_C`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `992 passed, 40 warnings in 36.22s` · `TOTAL 1247 10 192 6 98.89%` ·
  `Compuerta superada.` Igual que la línea base de `verificacion.md`.

## Archivos tocados

- `app/core/config.py`: `reservation_payment_minutes` (30), `unpaid_reservations_limit` (3) y
  `unpaid_reservations_window_hours` (24), los tres `Field(default=…, gt=0)`.
- `.env.example`: bloque "Reservations (BE-70, ADR-0028)" con las tres variables.
- `conftest.py` (raíz): las tres en `TEST_ENVIRONMENT` (ADR-0013, punto 6).
- `tests/test_config.py`: `OPTIONAL_DEFAULTS` gana los tres; `RESERVATION_SETTINGS`; 3 casos de lectura y 6 de
  "cero o negativo detiene el arranque" (`greater_than`, `loc` = el campo).

Método: el bloque `~~~~diff` del Anexo C (`plan.md:1569-1676`, 108 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Ningún cambio fuera del Anexo.

## TDD

- RED, solo `tests/test_config.py` aplicado, `pytest -q`: `10 failed, 991 passed, 40 warnings in 41.79s` (lo que
  espera el plan). Los 10: `test_optional_variables_keep_their_current_defaults`, los 3
  `test_reservation_settings_are_read_from_the_environment[…]` y los 6
  `test_reservation_settings_reject_zero_and_negatives[…]`.
- GREEN: la compuerta de abajo.
- Mutantes del criterio, cada uno en una copia `git archive HEAD` del scratchpad con los cuatro archivos de la fase,
  nunca en el árbol de trabajo; corrida `pytest -q tests/test_config.py` (no la suite entera):
  - **MC1** (`reservation_payment_minutes` sin `gt=0`): muerto, `2 failed, 44 passed`:
    `test_reservation_settings_reject_zero_and_negatives[RESERVATION_PAYMENT_MINUTES-reservation_payment_minutes-0]`
    y `[…--5]`. Coincide con la tabla del plan.
  - **MC2** (`.env.example` sin la línea `UNPAID_RESERVATIONS_LIMIT=3`): muerto, `1 failed, 45 passed`:
    `test_env_example_documents_every_setting`. Coincide con la tabla del plan.

## Diff del commit (`git show --stat ce7fdf6`)

```
 .env.example         | 10 ++++++++++
 app/core/config.py   |  7 +++++++
 conftest.py          |  3 +++
 tests/test_config.py | 37 +++++++++++++++++++++++++++++++++++++
 4 files changed, 57 insertions(+)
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
· `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` · `1001 passed, 40 warnings in 41.65s` ·
`TOTAL 1250 10 192 6 98.89%`.

Sobre los archivos tocados: `python -m ruff check app/core/config.py conftest.py tests/test_config.py` →
`All checks passed!`; `ruff format --check` → `3 files already formatted`; `python -m mypy` sobre los mismos →
`Success: no issues found in 3 source files`. (`.env.example` no es Python.)

Ratchet: tests 992 → 1001, cobertura 98.89 % → 98.89 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (77 archivos).
Coincide con la fila "C GREEN" de "Qué medí" del plan (82 files, 77 source files, 165 dependencies, 4 kept,
`TOTAL 1250 10 192 6 98.89%`, `1001 passed`).

## `test-sanitizer` (solo checklist)

Sin mocks; reutiliza el helper `_set_required` del módulo (no repite la preparación); nombres en inglés; las
aserciones son sobre `type` y `loc` del error de Pydantic, nunca sobre texto en español; ABAC no aplica. Las pruebas
cumplen los estándares; no se reescribió nada.

## Residuales y dudas

- Ninguno de código. Los mutantes se corrieron solo sobre `tests/test_config.py`; la tabla del plan los midió con la
  suite entera, y los fallos coinciden uno a uno.
- **Siguiente fase: `Fase_D`.** Su condición previa (plan, Fase D, "Antes de empezar"; E2, punto 3): el paso P0 de
  David, con `ecotur_postgres` encendido, tiene que estar en la bitácora del día y coincidir con lo esperado. Esta
  sesión no lo comprobó porque no le toca.
