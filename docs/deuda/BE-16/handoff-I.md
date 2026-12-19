# Handoff BE-16 · Fase I

Commit: `1846725` `feat(payments): lock an attempt by reference and confirm a reservation`

## Archivos tocados
`app/repositories/payment_repository.py`, `app/repositories/reservation_repository.py`, `tests/conftest.py`,
`tests/test_payment_repository.py`, `tests/test_reservation_repository.py`: los cinco de la fase, ninguno más.

```
 app/repositories/payment_repository.py     | 22 +++++++++
 app/repositories/reservation_repository.py | 22 +++++++++
 tests/conftest.py                          | 27 +++++++++++
 tests/test_payment_repository.py           | 67 +++++++++++++++++++++++++-
 tests/test_reservation_repository.py       | 76 ++++++++++++++++++++----------
 5 files changed, 189 insertions(+), 25 deletions(-)
```

## Cómo se aplicó
El scratchpad de las fases anteriores ya no existe; se usó un directorio temporal propio fuera del repo
(`%TEMP%\be16-faseI`). El bloque `diff` del Anexo I (líneas 4458-4757 de `plan.md`, sin las cercas) se extrajo con
`sed -n` a ese directorio. `git -c core.autocrlf=false apply --check` lo aceptó entero. RED:
`git apply --include='tests/*'`; GREEN: `git apply --exclude='tests/*'`. Ninguna otra edición.

Byte a byte: `git apply --reverse --check` del Anexo pasó antes del commit (`REVERSE_OK`, también después de restaurar
los mutantes); `git diff HEAD~1 HEAD` de los cinco archivos, sin las líneas `index`, es idéntico al Anexo sin ellas
(`IDENTICAL`); y las cinco líneas `index` del commit son las del Anexo (`1753f04..8bba089`, `18e57fb..c70c03f`,
`82e15d7..17ffb5b`, `a1ad81d..a3fd009`, `8dc6c94..b2643d6`). Ningún blob del commit lleva `\r` (0 en los cinco).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_I`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual al punto de corte y a `handoff-H.md`): `114 files already formatted`,
`All checks passed!`, mypy `109 source files`, `Analyzed 77 files, 274 dependencies.`, `4 kept, 0 broken`,
`1370 passed, 61 warnings`, `TOTAL 1813 10 266 6 99.23%`, `Compuerta superada.`

RED (solo los tests), igual al esperado por el plan (`7 failed, 1371 passed, 61 warnings`):
```
FAILED tests/test_payment_repository.py::test_lock_by_reference_reads_the_attempt_it_names
FAILED tests/test_payment_repository.py::test_lock_by_reference_returns_none_for_an_unknown_reference
FAILED tests/test_payment_repository.py::test_lock_by_reference_reads_the_row_for_update_on_postgresql
FAILED tests/test_payment_repository.py::test_lock_by_reference_replaces_a_stale_copy_the_session_holds
FAILED tests/test_reservation_repository.py::test_confirm_marks_a_payable_pending_confirmed_without_committing
FAILED tests/test_reservation_repository.py::test_confirm_revives_an_expired_reservation_whose_date_is_free
FAILED tests/test_reservation_repository.py::test_confirm_lets_the_index_refuse_an_expired_whose_date_was_taken
7 failed, 1371 passed, 61 warnings in 133.81s (0:02:13)
```
Motivo: `AttributeError: 'PaymentRepository' object has no attribute 'lock_by_reference'` (4) y
`AttributeError: 'ReservationRepository' object has no attribute 'confirm'` (3). El octavo,
`test_pending_attempt_reads_without_a_lock_on_postgresql`, pasa ya en RED, como dice el plan (congela un método de F).
GREEN, los dos archivos de tests: `39 passed in 2.23s`.

Mutantes (uno por uno, `pytest -q` completo, sobre `app/repositories/payment_repository.py`, restaurado desde una
copia del directorio temporal; `cmp` después de cada uno → igual):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MI1 | `lock_by_reference` sin `.with_for_update()` | `1 failed, 1377 passed, 61 warnings` (`test_lock_by_reference_reads_the_row_for_update_on_postgresql`) | igual |
| MI2 | `lock_by_reference` sin `.execution_options(populate_existing=True)` | `1 failed, 1377 passed, 61 warnings` (`test_lock_by_reference_replaces_a_stale_copy_the_session_holds`) | igual |
| MI3 | `pending_attempt` con `.with_for_update()` | `1 failed, 1377 passed, 61 warnings` (`test_pending_attempt_reads_without_a_lock_on_postgresql`) | igual |

Archivos tocados (`./venv/Scripts/python.exe -m ruff check`, `ruff format --check`, `mypy` sobre los cinco):
`All checks passed!` · `5 files already formatted` · `Success: no issues found in 5 source files`.

Verificación final, los dos comandos que esta fase mueve: 14 (`with_for_update` en `app`) → 2 (el plan: 2; en el
corte, 1); 15 (`begin_nested|savepoint` en `app`) → 0.

`test-sanitizer`, solo como checklist ("Ecotur Enterprise Test Standards"): usuarios, paquetes y reservas salen de las
fábricas y ayudantes existentes (`persist_user`, `_package`, `_seed`, `_reservation`, `_attempt`); ningún mock; cada
test comprueba el estado guardado o la sentencia compilada para PostgreSQL, y el rechazo del índice con
`IntegrityError` seguido del estado tras el `rollback()`; ninguna aserción sobre texto en español; nombres en inglés.
La fixture `sent_to_postgresql` se movió sin tocar ninguna aserción. Ninguna prueba reescrita.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0), salida literal:
```
114 files already formatted
All checks passed!
Success: no issues found in 109 source files
Analyzed 77 files, 274 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1818     10    266      6  99.23%
1378 passed, 61 warnings in 147.12s (0:02:27)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Igual a "I GREEN" del plan (`114` · `109` · `77, 274` · `4 kept` · `1378 passed, 61 warnings` ·
`TOTAL 1818 10 266 6 99.23%`) y al criterio de aceptación (`1378 passed`, 99,23 %). Frente a la línea base de
`verificacion.md` (1263 · 99,15 % · ruff 0 · mypy 0 · 4 kept) ninguna cifra baja; frente al corte, cobertura igual
(99,23 %), 5 sentencias más, todas cubiertas.

## Residuales
Ninguno nuevo. Ruff y mypy sin errores en todo el repo; nada fuera de la fase.

## Dudas
Ninguna. Lo siguiente es `/implementar BE-16 J`.
