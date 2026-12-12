# Handoff — BE-70 · Fase G (unidad de trabajo y auditoría que se confirma con lo demás)

- **Commit de la fase:** `092e1f1` — `feat(audit): store an audit row with the writes it describes`
  (el mensaje exacto del plan, `plan.md:650-666`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico salvo la línea vacía final que añade `git log --format=%B`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `a24a972` (bitácora de las fases E y F).
- `current_target` = `Fase_G`. La fase no tiene precondición "Antes de empezar".
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 166 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1028 passed, 40 warnings in 41.68s` · `TOTAL 1274 10 198 6 98.91%` ·
  `Compuerta superada.` Igual que la salida de la fase F (`handoff-Fase_F.md`); ruff 0 y mypy 0.

## Archivos tocados

- `app/repositories/unit_of_work.py` (nuevo): `UnitOfWork` con `commit()` y `rollback()` sobre la sesión de la
  petición.
- `app/repositories/audit_repository.py`: `add_audit_log`, que añade la fila a la sesión sin `commit()`.
  `create_audit_log` no cambia (B1).
- `app/services/audit_service.py`: `SYSTEM_ACTOR = "system"` con su docstring y `AuditService.stage_transaction`.
  `log_transaction` no cambia (B1).
- `app/models/audit.py`: el comentario de `performed_by` ya no dice "administrator" (B4).
- `tests/test_unit_of_work.py` (nuevo): los cuatro tests de la fase.

Método: el bloque `~~~~diff` del Anexo G (`plan.md:2408-2631`, 224 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Antes de la compuerta, `apply -R --check` del mismo Anexo sin error: el árbol
era exactamente el Anexo. Ningún cambio fuera del Anexo.

`git show --stat 092e1f1`:

```
 app/models/audit.py                  |  4 +-
 app/repositories/audit_repository.py | 11 +++++
 app/repositories/unit_of_work.py     | 30 +++++++++++++
 app/services/audit_service.py        | 40 +++++++++++++++++
 tests/test_unit_of_work.py           | 87 ++++++++++++++++++++++++++++++++++++
 5 files changed, 171 insertions(+), 1 deletion(-)
```

## TDD

- RED, solo el archivo de tests aplicado, `pytest -q`: `E   ModuleNotFoundError: No module named
  'app.repositories.unit_of_work'` · `ERROR tests/test_unit_of_work.py` · `Interrupted: 1 error during collection` ·
  `1 error in 0.42s`. Con `--continue-on-collection-errors`: `1028 passed, 40 warnings, 1 error in 41.88s` (lo que
  espera el plan).
- GREEN: `tests/test_unit_of_work.py` → `4 passed in 0.10s`; la compuerta de abajo.
- **Mutantes del criterio**, uno a uno en el árbol de trabajo (antes del commit), con copia de respaldo en el
  scratchpad y restaurado después de cada uno; `pytest -q -p no:cacheprovider` completo:
  - **MG1** (`add_audit_log` no añade la fila: la línea 29 de `audit_repository.py`, `self.db.add(audit_log)` →
    `pass`): muerto, `1 failed, 1031 passed, 40 warnings`: `test_a_staged_audit_row_is_stored_by_the_commit`.
  - **MG2** (`UnitOfWork.rollback()` → `pass`): muerto, `1 failed, 1031 passed, 40 warnings`:
    `test_a_staged_audit_row_is_gone_after_a_rollback`.
  - **MG3** (`UnitOfWork.commit()` → `pass`): muerto, `1 failed, 1031 passed, 40 warnings`:
    `test_a_staged_audit_row_is_stored_by_the_commit`.

  Los tres coinciden con la tabla del plan (`plan.md:392-394`). **Una corrida descartada:** el primer intento de MG1
  usó un `sed` sobre el texto de la línea, que también existe en `create_audit_log` (línea 15), y mutó las dos:
  `95 failed, 937 passed`. No es el mutante del plan; se restauró y se repitió sobre la línea 29 sola (la cifra de
  arriba). Tras restaurar, `git diff --stat` dio el mismo `54 insertions(+), 1 deletion(-)` en los tres archivos
  modificados y `apply -R --check` del Anexo pasó.
- `test-sanitizer`, como checklist: sin mocks (sesión real de la suite); las aserciones comparan las filas guardadas
  completas (entidad, id, acción, autor, cambios) o el conteo, y la `loc` del error de validación; ningún texto en
  español afirmado (los nombres de `UserCreate` son entrada). Un camino feliz, uno de fallo y dos de borde, como fija
  el plan. Nada que reescribir.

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

Cifras literales: `84 files already formatted` · `All checks passed!` · `Success: no issues found in 79 source files`
· `Analyzed 61 files, 167 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` · `1032 passed, 40 warnings in 44.03s` ·
`TOTAL 1290 10 198 6 98.92%`.

Contra el criterio de aceptación del plan (`1032 passed`, 98,92 %, mypy 79): coincide; también la fila "G GREEN" de
"Qué medí" (84 formateados, 61 archivos y 167 dependencias). Ratchet: cobertura 98,92 % ≥ 98,91 %; contratos 4 kept = 4;
ruff 0 y mypy 0 en los totales.

`grep -rn "\.commit(" app/repositories | wc -l` → `7` (los seis de siempre: `audit_repository.py:16`,
`service_repository.py:17` y `:109`, `user_repository.py:78`, `:101` y `:129`; y `unit_of_work.py:22`).

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m mypy` sobre los cinco →
`Success: no issues found in 5 source files`.

## Residuales

- Ninguno.

## Dudas y siguiente paso

- Ninguna duda. Siguiente fase: `Fase_H` (`current_target`).
