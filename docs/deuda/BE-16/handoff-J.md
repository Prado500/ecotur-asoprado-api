# Handoff BE-16 · Fase J

Commit: `86f7e29` `feat(payments): settle a payment from the gateway's notice`

## Archivos tocados
`app/services/payment_service.py`, `tests/test_payment_settlement.py` (nuevo): los dos de la fase, ninguno más.

```
 app/services/payment_service.py  | 124 +++++++++-
 tests/test_payment_settlement.py | 513 +++++++++++++++++++++++++++++++++++++++
 2 files changed, 634 insertions(+), 3 deletions(-)
```

## Cómo se aplicó
El scratchpad de las fases anteriores ya no existe; se usó un directorio temporal propio fuera del repo
(`%TEMP%\be16-faseJ`, y el script de mutantes en otro, `%TEMP%\be16-faseJ-tools`). El bloque `diff` del Anexo J
(líneas 4763-5439 de `plan.md`, sin las cercas) se extrajo con `sed -n` a ese directorio; 0 `\r`.
`git -c core.autocrlf=false apply --check` lo aceptó entero. RED: `git apply --include='tests/*'`; GREEN:
`git apply --exclude='tests/*'`. Ninguna otra edición.

Byte a byte: `git apply --reverse --check` del Anexo pasó antes y después del commit (`REVERSE_OK`); `git diff HEAD~1
HEAD`, sin las líneas `index`, es idéntico al Anexo sin ellas (`IDENTICAL`); las dos líneas `index` del commit son las
del Anexo (`bd2fd1f..461a12d`, `0000000..6e0d3ca`). Ningún blob del commit lleva `\r` (0 y 0). El mensaje del commit
es el del plan (`diff` contra las líneas 961-982 de `plan.md`, sin la sangría: idéntico).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_J`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a "I GREEN" y a `handoff-I.md`): `114 files already formatted`,
`All checks passed!`, mypy `109 source files`, `Analyzed 77 files, 274 dependencies.`, `4 kept, 0 broken`,
`1378 passed, 61 warnings`, `TOTAL 1818 10 266 6 99.23%`, `Compuerta superada.`

RED (solo los tests), igual al esperado por el plan (`24 failed, 1378 passed, 61 warnings`):
```
24 failed, 1378 passed, 61 warnings in 136.05s (0:02:16)
```
Los 24, en `tests/test_payment_settlement.py`, con `AttributeError: 'PaymentService' object has no attribute
'handle_event'` (24 de 24). GREEN, el archivo nuevo: `24 passed in 1.65s`.

Mutantes (uno por uno, `pytest -q` completo, sobre `app/services/payment_service.py`, restaurado desde una copia del
directorio temporal; al final `RESTORED_IDENTICAL` y `cmp` → igual):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MJ1 | `if attempt is None:` (sin mirar el estado del intento) | `1 failed, 1401 passed, 61 warnings` (`test_the_same_notice_twice_counts_once`) | igual |
| MJ2 | `True` en vez de `event.amount == attempt.amount` | `1 failed, 1401 passed, 61 warnings` (`test_an_approval_of_another_amount_waits_to_be_refunded`) | igual |
| MJ3 | sin `_still_offered(...)` en `_may_confirm` | `5 failed, 1397 passed, 61 warnings` (los cinco casos de `test_an_approval_of_a_reservation_that_could_no_longer_be_paid_waits_to_be_refunded`) | igual |
| MJ4 | `reservation_date >= today` | `1 failed, 1401 passed, 61 warnings` (`…whose_day_is_ahead[its-day-is-today]`) | igual |
| MJ5 | `except IntegrityError: raise` | `1 failed, 1401 passed, 61 warnings` (`test_a_late_approval_whose_date_was_taken_waits_to_be_refunded`) | igual |
| MJ6 | sin `await self.unit_of_work.rollback()` antes de repetir | `1402 passed, 61 warnings` (vivo) | igual: vivo y declarado (solo PostgreSQL lo ve; PG6) |
| MJ7 | `confirmed` entre los estados que se confirman | `1 failed, 1401 passed, 61 warnings` (`test_a_second_approval_of_a_paid_reservation_waits_to_be_refunded`) | igual |
| MJ8 | sin `if event.status is PaymentStatus.pending: return True` | `1 failed, 1401 passed, 61 warnings` (`test_a_notice_of_a_transaction_that_has_not_ended_changes_nothing`) | igual |

`test-sanitizer`, solo como checklist (Ecotur Enterprise Test Standards): ningún mock (el adaptador falso real firma
cada aviso); fábricas de `conftest.py` (`persist_package`, `persist_user`, `persist_reservation`,
`reservation_service`); nombres y aserciones en inglés; ninguna aserción sobre texto en español; cada test comprueba
el estado guardado (releído con `populate_existing`) y las filas de auditoría. ABAC no aplica (el aviso no tiene
usuario). Ninguna prueba reescrita.

`ruff check` y `mypy` sobre los dos archivos tocados: `All checks passed!` y `Success: no issues found in 2 source files`.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0), salida literal:
```
115 files already formatted
All checks passed!
Success: no issues found in 110 source files
Analyzed 77 files, 276 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1854     10    278      6  99.25%
1402 passed, 61 warnings in 107.71s (0:01:47)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Igual a "J GREEN" del plan (`115` · `110` · `77, 276` · `4 kept` · `1402 passed, 61 warnings` ·
`TOTAL 1854 10 278 6 99.25%`) y al criterio de aceptación (`1402 passed`, 99,25 %). Frente a la línea base de
`verificacion.md` (1263 · 99,15 % · ruff 0 · mypy 0 · 4 kept) ninguna cifra baja; frente a I, cobertura 99,23 % →
99,25 %, 36 sentencias y 12 ramas más, todas cubiertas (siguen 10 sin cubrir y 6 parciales).

## Residuales
Ninguno nuevo. MJ6 sigue vivo, como el plan declara: solo PostgreSQL lo ve, y lo prueba la ronda de David (PG6).
Ruff y mypy sin errores en todo el repo; nada fuera de la fase.

## Dudas
Ninguna. Lo siguiente es `/implementar BE-16 K`.
