# Handoff — BE-70 · Fase F (cuatro excepciones de dominio → 409)

- **Commit de la fase:** `b5e1084` — `feat(reservations): add the domain errors of a refused reservation`
  (el mensaje exacto del plan, `plan.md:624-633`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico salvo el salto de línea final que añade `git log --format=%B`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `abae85e` (auditoría de la fase E, PASS).
- `current_target` = `Fase_F`. La fase no tiene precondición "Antes de empezar".
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 166 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1024 passed, 40 warnings in 45.29s` · `TOTAL 1262 10 198 6 98.90%` ·
  `Compuerta superada.` Igual que la salida de la fase E (`handoff-Fase_E.md`); ruff 0 y mypy 0.

## Archivos tocados

- `app/core/exceptions.py`: `PackageNotBookableError` (su docstring dice que un paquete en la papelera es
  `NotFoundError`, P3 b), `DateAlreadyReservedError`, `PendingReservationExistsError` y
  `UnpaidReservationsCooldownError`, todas subclases de `DomainError`, entre `UnsupportedMediaTypeError` e
  `InvalidImageUrlError`.
- `app/main.py`: los cuatro imports y sus cuatro entradas en `_DOMAIN_ERROR_STATUS` → `status.HTTP_409_CONFLICT`, con
  el comentario de ADR-0029.
- `tests/test_domain_error_handler.py`: los cuatro imports y cuatro filas más en la tabla parametrizada
  (`exc10`–`exc13`, las cuatro esperan 409).

Método: el bloque `~~~~diff` del Anexo F (`plan.md:2248-2402`, 155 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Ningún cambio fuera del Anexo.

`git show --stat b5e1084`:

```
 app/core/exceptions.py             | 79 ++++++++++++++++++++++++++++++++++++++
 app/main.py                        |  9 +++++
 tests/test_domain_error_handler.py |  8 ++++
 3 files changed, 96 insertions(+)
```

## TDD

- RED, solo el archivo de tests aplicado, `pytest -q`: `ERROR tests/test_domain_error_handler.py` ·
  `Interrupted: 1 error during collection` · `1 error in 0.61s` (los imports de las cuatro clases aún no existen).
  Con `--continue-on-collection-errors`: `1011 passed, 40 warnings, 1 error in 41.31s` (lo que espera el plan).
- GREEN: `tests/test_domain_error_handler.py` → `17 passed in 0.31s`; la compuerta de abajo.
- **Mutantes del criterio**, uno a uno sobre `app/main.py` del árbol de trabajo (antes del commit), con copia de
  respaldo en el scratchpad y restaurado después de cada uno; `git diff --stat` tras restaurar: el mismo `9 +++++` del
  Anexo. `pytest -q` completo:
  - **MF1** (`PackageNotBookableError` → `HTTP_400_BAD_REQUEST`): muerto, `1 failed, 1027 passed, 40 warnings`:
    `test_known_domain_errors_map_to_documented_status[exc10-409]`.
  - **MF2** (la línea de `UnpaidReservationsCooldownError` borrada, cae a 500): muerto,
    `1 failed, 1027 passed, 40 warnings`: `test_known_domain_errors_map_to_documented_status[exc13-409]`.

  Los dos coinciden con la tabla del plan (`plan.md:390-391`). Diferencia de método con la fase E: allí los mutantes
  se corrieron en una copia `git archive`; aquí en el árbol de trabajo con respaldo, y el commit se hizo después de
  restaurar y comprobar el `diff --stat`.
- `test-sanitizer`, como checklist: la tabla afirma código HTTP y el cuerpo JSON exacto (`{"detail": exc.detail}`),
  con centinelas en inglés; ningún texto en español; el caso de borde del fallback a 500 ya existe
  (`test_unmapped_subtype_falls_back_to_internal_server_error`). Nada que reescribir.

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
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` · `1028 passed, 40 warnings in 42.89s` ·
`TOTAL 1274 10 198 6 98.91%`.

Contra el criterio de aceptación del plan (`1028 passed`, 98,91 %, mypy 77): coincide. Ratchet: cobertura 98,91 % ≥
98,90 %; contratos 4 kept = 4; ruff 0 y mypy 0 en los totales.

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m mypy` sobre los tres →
`Success: no issues found in 3 source files`.

## Residuales

- Ninguno.

## Dudas y siguiente paso

- Ninguna duda. Siguiente fase: `Fase_G` (`current_target`).
