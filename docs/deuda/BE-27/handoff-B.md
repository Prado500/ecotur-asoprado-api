# Handoff BE-27 · Fase B

Commit: `0726f43` `feat(payments): let a gateway say an event is not about a payment`

## Archivos tocados
```
 app/services/payment_gateway.py  |  8 +++++---
 app/services/payment_service.py  | 11 +++++++----
 tests/test_payment_settlement.py | 27 ++++++++++++++++++++++++---
 3 files changed, 36 insertions(+), 10 deletions(-)
```

## Cómo se aplicó
Bloque `diff` del Anexo B extraído de `plan.md` sin las cercas (110 líneas), a un archivo del scratchpad fuera del repo, y
aplicado en dos pasos con `git -c core.autocrlf=false apply --include=...`: primero el test, después los dos archivos de
`app/`. Los blobs del commit son los que nombra el Anexo: `da6dce0`, `ec9e76f` y `7a69172`. Ninguna otra edición.

## Evidencia
Ritual de arranque: árbol limpio en `5654b14`; `current_target` = `Fase_B`; `git fetch origin` OK; `origin/develop` =
`7c19516` y `merge-base HEAD origin/develop` = `7c19516`, igual a `Base develop` de `verificacion.md`.

Línea base antes (igual a la de `verificacion.md`): exit 0, 1413 passed, 99.25 %, ruff format 117 files, ruff check 0, mypy
0 en 112, import-linter 4 kept / 0 broken.

RED, con el test nuevo y sin el código (`pytest tests/test_payment_settlement.py --no-cov -q`, exit 1). Coincide con el
que el plan dedujo:
```
>       await payment_service.handle_event({"x-any": "header"}, b"any body")

tests\test_payment_settlement.py:262: 
app\services\payment_service.py:207: in handle_event
    if not await self._settle(event, now, may_confirm=True):
>       if event.status is PaymentStatus.pending:
E       AttributeError: 'NoneType' object has no attribute 'status'

app\services\payment_service.py:229: AttributeError
FAILED tests/test_payment_settlement.py::test_a_signed_notice_that_is_not_about_a_payment_changes_nothing
1 failed, 24 passed in 2.08s
```
(líneas literales; se omiten las intermedias del traceback).

GREEN: ese archivo y `tests/test_fake_payment_gateway.py`, 52 passed. `ruff check`, `ruff format --check` y `mypy` sobre los
tres archivos tocados: sin errores.

Compuerta tras la fase y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; líneas extraídas de su
salida y bloque RESUMEN literal):
```
117 files already formatted
All checks passed!
Success: no issues found in 112 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1868     10    280      6  99.26%
Required test coverage of 92.0% reached. Total coverage: 99.26%
1414 passed, 61 warnings in 61.25s (0:01:01)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Criterio de aceptación: 1414 tests; el adaptador falso, sus tests y el router no cambian, y mypy acepta el falso tal como
está. `test-sanitizer` como checklist: el doble lleva `create_autospec`, el turista y la reserva salen de los fixtures
existentes y no se afirma sobre texto; nada que reescribir.

## Residuales y dudas
- Ninguno nuevo. R1 a R7 siguen como los dejan el plan, E1 y E2.
- Context7 no conectó en esta sesión; la fase no lo necesitó.
