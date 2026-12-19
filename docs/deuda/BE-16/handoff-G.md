# Handoff BE-16 · Fase G

Commit: `24ecda5` `feat(payments): start a payment of a tourist's reservation`

## Archivos tocados
`app/services/payment_service.py` (nuevo), `tests/test_payment_service.py` (nuevo): los dos de la fase.

```
 app/services/payment_service.py | 156 ++++++++++++++++++
 tests/test_payment_service.py   | 343 ++++++++++++++++++++++++++++++++++++++++
 2 files changed, 499 insertions(+)
```

## Cómo se aplicó
El bloque `diff` del Anexo G (líneas 3491-4001 de `plan.md`, sin las cercas) se extrajo con `sed -n` a un archivo del
scratchpad, fuera del repo. `git -c core.autocrlf=false apply --check` lo aceptó entero. RED:
`git apply --include='tests/*'`; GREEN: `git apply --exclude='tests/*'`. Ninguna otra edición. Byte a byte:
`git apply --reverse --check` del Anexo sobre el árbol de trabajo pasó antes del commit (`REVERSE_OK`, también después
de restaurar los mutantes); el commit tiene 499 líneas `+` y 0 `-`, las del Anexo (156 + 343, las cabeceras de hunk
`@@ -0,0 +1,156 @@` y `@@ -0,0 +1,343 @@`). Ningún blob lleva `\r` (`git show HEAD | grep -c $'\r'` → 0).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_G`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a la salida de la fase F): 1333 passed, 60 warnings, 99.20 %
(`TOTAL 1742 10 254 6`), ruff format 110 files, ruff check 0, mypy 0 en 105, import-linter 75 files / 249 deps,
4 kept / 0 broken.

RED (solo los tests), igual al esperado por el plan (`1 error`):
```
    from app.services.payment_service import PaymentService
E   ModuleNotFoundError: No module named 'app.services.payment_service'
=========================== short test summary info ===========================
ERROR tests/test_payment_service.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.77s
```
GREEN, solo el archivo nuevo: `21 passed in 0.85s` (los 21 del plan).

Mutantes (uno por uno, `pytest -q` completo, sobre `app/services/payment_service.py`, restaurado desde una copia del
scratchpad; `sha1sum -c` después → `app/services/payment_service.py: OK`):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MG1 | `if locked is None:` (sin el dueño) | `2 failed, 1352 passed, 60 warnings` (`test_another_tourists_reservation_is_not_found[payable]`, `[expired]`) | igual |
| MG2 | `if reservation.status is not ReservationStatus.pending:` en lugar de `if not locked.live:` | `3 failed, 1351 passed, 60 warnings` | igual |
| MG3 | `if False:` en lugar de `if not _still_offered(...)` | `5 failed, 1349 passed, 60 warnings` | igual |
| MG4 | `_still_offered` sin `package.deleted_at is None` | `1 failed, 1353 passed, 60 warnings` (`[in-the-recycle-bin]`) | igual |
| MG5 | `PaymentRequest(..., availability_rules.utc_now())` en `_checkout` | `2 failed, 1352 passed, 60 warnings` (camino feliz y segunda llamada) | igual |
| MG6 | `if False:` en lugar de `if waiting is not None:` | `1 failed, 1353 passed, 60 warnings` (`test_a_second_call_gives_back_the_attempt_that_waits_for_its_result`) | igual |
| MG7 | el bloque del intento abierto movido antes de la comprobación de `confirmed` | `2 failed, 1352 passed, 60 warnings` (`test_an_open_attempt_is_not_given_back_once_the_reservation_cannot_be_paid[window-ended]`, `[package-inactive]`) | igual |
| MG8 | en la rama del intento abierto, `stage_transaction(...)` y `commit()` antes de devolver | `1 failed, 1353 passed, 60 warnings` (`test_a_second_call_gives_back_the_attempt_that_waits_for_its_result`) | igual |

Archivos tocados (`./venv/Scripts/python.exe -m ruff check`, `ruff format --check`, `mypy` sobre los dos):
`All checks passed!` · `2 files already formatted` · `Success: no issues found in 2 source files`.

`test-sanitizer`, solo como checklist ("Ecotur Enterprise Test Standards"): el doble de la pasarela es
`create_autospec(FakePaymentGateway, instance=True)`; usuarios, paquetes y reservas salen de las fábricas de
`tests/conftest.py`; nombres en inglés; ninguna aserción sobre texto en español; el caso del dueño se prueba antes que
el estado (404 también con la reserva ajena vencida). Ninguna prueba reescrita.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
112 files already formatted
All checks passed!
Success: no issues found in 107 source files
Analyzed 76 files, 264 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1792     10    264      6  99.22%
Required test coverage of 92.0% reached. Total coverage: 99.22%
1354 passed, 60 warnings in 54.08s
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura
Compuerta superada.
```
Igual a "G GREEN" del plan (línea 93) y al criterio de aceptación (línea 841): `1354 passed`, 99,22 %. Frente a la
fase F: +21 tests, cobertura 99,20 → 99,22 %, las 10 sentencias sin cubrir siguen siendo 10; ruff 0, mypy 0, 4 kept.

## Residuales
Ninguno nuevo. Sin excepciones de dominio nuevas (las dos de pagos son de la fase D) ni cambios de esquema.

## Dudas
Ninguna. Siguiente: fase H (`POST /reservas/{reservation_id}/pagos`, punto de corte).
