# Handoff — BE-82 · Fase B (el barrido, en una pieza que comparten la creación y la tarea)

- **Commit de la fase:** `e9afb0c` — `feat(services): share the sweep of unpaid reservations`
  (mensaje extraído de `plan.md:295-312` sin la sangría; el del commit, comparado con `diff`: idéntico).
- **Rama:** `item/be-82`. Ejecutado el 16 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `1467bfa`. `current_target` = `Fase_B`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada): `1c9aab2`. `git rev-parse --short origin/develop` → `1c9aab2`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `1c9aab2`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento):
  `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files` ·
  `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `1234 passed, 60 warnings in 117.68s` · `TOTAL 1592 10 248 6 99.13%`. Igual que la línea base.

## Archivos tocados

- `app/services/reservation_expiry.py` (nuevo): `stage_expiries` y `expire_overdue_reservations`.
- `app/services/reservation_service.py`: `create_reservation` llama a `stage_expiries`; `_expired_change` desaparece.
- `app/repositories/reservation_repository.py`: cuatro docstrings; ninguna línea de código.
- `tests/test_reservation_expiry.py` (nuevo): 6 casos.

Método: el bloque `~~~~diff` del Anexo B (`plan.md:806-1145`, 340 líneas) extraído a un archivo del scratchpad y
aplicado con `git -c core.autocrlf=false apply`, primero `--include="tests/*"` (RED) y luego `--exclude="tests/*"`
(GREEN), los dos con exit 0. `git ls-tree HEAD` de los cuatro archivos → `5ef91a4`, `2759481`, `9d2166f` y `acc6c3a`:
los de las líneas `index` del Anexo. Ningún `\r` en ellos; `git diff-tree --check`, sin avisos.

## Diff del commit (`git show --stat` sobre `e9afb0c`)

```
 app/repositories/reservation_repository.py |  13 +--
 app/services/reservation_expiry.py         |  67 ++++++++++++
 app/services/reservation_service.py        |  18 +---
 tests/test_reservation_expiry.py           | 166 +++++++++++++++++++++++++++++
 4 files changed, 243 insertions(+), 21 deletions(-)
```

`tests/test_reservation_service.py` y `tests/test_reservation_repository.py`: sin cambios.

## RED

- `pytest -q`: exit 2, `ModuleNotFoundError: No module named 'app.services.reservation_expiry'`,
  `Interrupted: 1 error during collection`.
- `pytest -q --continue-on-collection-errors`: exit 1, `1234 passed, 60 warnings, 1 error in 106.93s`.

## Compuerta de salida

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

Cifras literales: `97 files already formatted` · `All checks passed!` · `Success: no issues found in 92 source files`
· `Analyzed 66 files, 215 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1240 passed, 60 warnings in 112.60s` · `TOTAL 1604 10 248 6 99.14%`.

| | Línea base | Tras B |
|---|---|---|
| Formato | 95 archivos, 0 por formatear | 97, 0 por formatear |
| ruff / mypy | 0 / 0 en 90 archivos | 0 / 0 en 92 |
| Contratos | 4 kept, 0 broken (65 archivos, 209 dependencias) | 4 kept, 0 broken (66 y 215) |
| Tests | 1234 passed, 0 failed, 60 avisos | 1240 passed, 0 failed, 60 avisos |
| Cobertura | 99,13 % (1592, 10; 248, 6) | 99,14 % (1604, 10; 248, 6) |
| Sin cubrir | `database.py` 31-35 · `main.py` 88 · `user_repository.py` 95 · `schemas/user.py` 112, 126 · `tourist_services_service.py` 76, 352 | las mismas |

Sobre los cuatro archivos tocados: `ruff check`, `All checks passed!`; `ruff format --check`, `4 files already
formatted`; `mypy`, `Success: no issues found in 4 source files`.

## Mutantes (criterio de aceptación: MB1 a MB9 muertos)

`pytest -q` completo, cada uno en su copia del scratchpad (`git archive` de `1467bfa` más el Anexo B, sin `.env`;
`app.__file__` es el de la copia). De tres en tres, no de uno en uno como en el plan. La copia sin mutar da
`1240 passed, 60 warnings`. Las cifras son las del plan en los nueve:

| Mutante | Resultado |
|---|---|
| MB1 (lo compartido confirma) | `2 failed, 1238 passed, 60 warnings` |
| MB2 (la tarea no confirma) | `2 failed, 1238 passed, 60 warnings` |
| MB3 (otro autor) | `5 failed, 1235 passed, 60 warnings` |
| MB4 (`old` y `new` al revés) | `5 failed, 1235 passed, 60 warnings` |
| MB5 (otro reloj en la tarea) | `3 failed, 1237 passed, 60 warnings` |
| MB6 (la creación no barre) | `4 failed, 1236 passed, 60 warnings` |
| MB7 (la creación confirma el barrido aparte) | `1 failed, 1239 passed, 60 warnings` |
| MB8 (solo audita la primera) | `2 failed, 1238 passed, 60 warnings` |
| MB9 (la cuenta no pasa de 1) | `1 failed, 1239 passed, 60 warnings` |

## Comandos de la Verificación final que dependen de B

- 1: `.expire_overdue(` → 1 línea, `app/services/reservation_expiry.py:35`. 2: → `1`.
- 3: `stage_expiries(` → 3 (`reservation_expiry.py:18` y `:65`, `reservation_service.py:157`).
- 4: `unit_of_work.commit()` → `1` en `reservation_expiry.py` y `1` en `reservation_service.py` (el comando es de C).
- 9: → `5` y `13`. 10: → `1`.

## Residuales y dudas

- `test-sanitizer` como checklist: los tests usan las fábricas de `conftest.py`, ningún mock, nombres en inglés y
  ninguna aserción sobre texto en español. No se reescribió nada.
- Nadie llama todavía a `expire_overdue_reservations`: lo hace el comando de la fase C.
- Que la tarea y una creación coincidan a la vez no lo prueba la suite (SQLite): es el paso PG2 de David, tras C.
- Context7 no conectó; no hizo falta para esta fase (el Anexo se aplicó literal).
- Sin residuales nuevos: R1 a R6 siguen abiertos tal como están escritos.
- Siguiente fase: `Fase_C` (Anexo C: el comando `expire-reservations`, con sus 7 tests).
