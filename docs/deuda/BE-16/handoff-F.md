# Handoff BE-16 · Fase F

Commit: `a9962e2` `feat(payments): add the payment repository and lock a reservation`

## Archivos tocados
`app/repositories/payment_repository.py` (nuevo), `app/repositories/reservation_repository.py`,
`tests/test_payment_repository.py` (nuevo), `tests/test_reservation_repository.py`: los cuatro de la fase.

```
 app/repositories/payment_repository.py     |  50 +++++++++++++
 app/repositories/reservation_repository.py |  44 ++++++++++++
 tests/test_payment_repository.py           | 106 +++++++++++++++++++++++++++
 tests/test_reservation_repository.py       | 110 ++++++++++++++++++++++++++++-
 4 files changed, 309 insertions(+), 1 deletion(-)
```

## Cómo se aplicó
El bloque `diff` del Anexo F (líneas 3119-3485 de `plan.md`, sin las cercas) se extrajo con `sed -n` a un archivo del
scratchpad, fuera del repo. `git -c core.autocrlf=false apply --check` lo aceptó entero. RED:
`git apply --include='tests/*'`; GREEN: `git apply --exclude='tests/*'`. Ninguna otra edición. Byte a byte:
`git apply --reverse --check` del Anexo sobre el árbol de trabajo pasó antes del commit (`REVERSE_OK`, también después
de restaurar los mutantes); el commit tiene 309 líneas `+` y 1 `-`, las del Anexo. Ningún blob lleva `\r`
(`git show HEAD | grep -c $'\r'` → 0).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_F`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a la salida de la fase E): 1318 passed, 60 warnings, 99.19 %
(`TOTAL 1720 10 252 6`), ruff format 108 files, ruff check 0, mypy 0 en 103, import-linter 74 files / 246 deps,
4 kept / 0 broken.

RED (solo los tests), igual al esperado por el plan:
```
    from app.repositories.payment_repository import PaymentRepository
E   ModuleNotFoundError: No module named 'app.repositories.payment_repository'
=========================== short test summary info ===========================
ERROR tests/test_payment_repository.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.51s
```
Solo `tests/test_reservation_repository.py`: `9 failed, 16 passed in 0.69s`.

Mutantes (uno por uno, `pytest -q` completo, restaurados desde una copia del scratchpad; `sha1sum -c` después →
`app/repositories/payment_repository.py: OK`, `app/repositories/reservation_repository.py: OK`):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MF1 | `lock` sin `.with_for_update()` | `1 failed, 1332 passed, 60 warnings` | igual |
| MF2 | `lock` sin `.execution_options(populate_existing=True)` | `1 failed, 1332 passed, 60 warnings` | igual |
| MF3 | `select(Reservation, Reservation.status.in_([ReservationStatus.pending, ReservationStatus.confirmed]))` (viva por la columna) | `1 failed, 1332 passed, 60 warnings` | igual |
| MF4 | `pending_attempt` sin `PaymentAttempt.status == PaymentStatus.pending` | `2 failed, 1331 passed, 60 warnings` | igual |
| MF5 | `pending_attempt` sin `PaymentAttempt.reservation_id == reservation_id` | `1 failed, 1332 passed, 60 warnings` | igual |

Archivos tocados (`./venv/Scripts/python.exe -m ruff check`, `ruff format --check`, `mypy` sobre los cuatro):
`All checks passed!` · `4 files already formatted` · `Success: no issues found in 4 source files`.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
110 files already formatted
All checks passed!
Success: no issues found in 105 source files
Analyzed 75 files, 249 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1742     10    254      6  99.20%
Required test coverage of 92.0% reached. Total coverage: 99.20%
1333 passed, 60 warnings in 40.03s
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Igual al "F GREEN" del plan: `110` · `105` · `75, 249` · `4 kept` · `1333 passed, 60 warnings` ·
`TOTAL 1742 10 254 6 99.20%`. Ratchet: cobertura 99.19 % → 99.20 %, contratos 4 → 4 kept, ruff y mypy en 0.

## test-sanitizer (checklist)
Los dos archivos de tests son los del Anexo, sin cambios: sin mocks (todo contra la base de la suite), fábricas de
`tests/conftest.py` (`persist_user`, `persist_package`, `persist_reservation`), ninguna aserción sobre texto en
español, aserciones sobre id, estado, `live`, identidad de la instancia y la sentencia compilada. Nada que reescribir.

## Residuales
Ninguno nuevo. El `FOR UPDATE` real contra PostgreSQL sigue siendo de la ronda de David (PG4 a PG6); aquí solo se
comprueba la sentencia compilada.

## Dudas
Ninguna.
