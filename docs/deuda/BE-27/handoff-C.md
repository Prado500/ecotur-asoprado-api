# Handoff BE-27 · Fase C

Commit: `bbe2883` `feat(payments): add the Wompi adapter`

## Archivos tocados
```
 app/adapters/wompi_payment_gateway.py | 209 ++++++++++++++++
 tests/conftest.py                     |  65 +++++
 tests/test_wompi_payment_gateway.py   | 443 ++++++++++++++++++++++++++++++++++
 3 files changed, 717 insertions(+)
```

## Cómo se aplicó
Bloque `diff` del Anexo C extraído de `plan.md` sin las cercas (741 líneas), a un archivo del scratchpad fuera del repo, y
aplicado en dos pasos con `git -c core.autocrlf=false apply --include=...`: primero `tests/*`, después `app/*`. Los blobs
del commit son los que nombra el Anexo: `99eeb0b`, `04fb5ef` y `279d64a`. Ninguna otra edición. El orden de los tres campos
firmados no se exige (E2).

## Evidencia
Ritual de arranque: árbol limpio en `a9857b5`; `current_target` = `Fase_C`; `git fetch origin` OK; `origin/develop` =
`7c19516` y `merge-base HEAD origin/develop` = `7c19516`, igual a `Base develop` de `verificacion.md`.

Línea base antes (igual a la de cierre de la fase B): exit 0, 1414 passed, 99.26 %, import-linter 4 kept / 0 broken. La
de `verificacion.md` es 1413 passed y 99.25 %.

RED, con los tests y la fábrica y sin el adaptador (`pytest tests/test_wompi_payment_gateway.py --no-cov -q`, exit 2).
Coincide con el que el plan dedujo:
```
____________ ERROR collecting tests/test_wompi_payment_gateway.py _____________
ImportError while importing test module 'C:\projects\ecotur-asoprado\tests\test_wompi_payment_gateway.py'.
tests\test_wompi_payment_gateway.py:18: in <module>
    from app.adapters.wompi_payment_gateway import WompiPaymentGateway
E   ModuleNotFoundError: No module named 'app.adapters.wompi_payment_gateway'
ERROR tests/test_wompi_payment_gateway.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.32s
```
(líneas literales; se omiten las intermedias). Es un fallo de recogida: ningún caso se vio fallar por separado.

GREEN: ese archivo, 84 passed. `ruff check`, `ruff format --check` y `mypy` sobre los tres archivos tocados: sin errores.
Cobertura del adaptador: 66 de 66 sentencias y 12 de 12 ramas, 100 %, con sus 84 tests solos y también en la compuerta.

Compuerta tras la fase y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; líneas extraídas de su
salida y bloque RESUMEN literal):
```
119 files already formatted
All checks passed!
Success: no issues found in 114 source files
Analyzed 80 files, 292 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1934     10    292      6  99.28%
Required test coverage of 92.0% reached. Total coverage: 99.28%
1498 passed, 61 warnings in 62.62s (0:01:02)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Criterio de aceptación: 1498 tests; el adaptador al 100 % de sentencias y ramas; 4 kept. `test-sanitizer` como checklist:
sin mocks (el adaptador no llama a nadie), los avisos salen de una fábrica de `tests/conftest.py` que no usa el adaptador,
nombres en inglés y ninguna aserción sobre texto para el usuario; nada que reescribir.

## Residuales y dudas
- Ninguno nuevo. R1 a R7 siguen como los dejan el plan, E1 y E2.
- Nada se probó contra Wompi: la firma real de un aviso y la página las comprueban las rondas 1 y 2 de David.
- Nadie construye el adaptador todavía: es de la fase E.
- Context7 no conectó en esta sesión; la fase no lo necesitó.
