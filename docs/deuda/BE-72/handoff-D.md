# Handoff BE-72 · Fase D

Commit: `5992edc` `feat(reservations): decide when to cancel and how much to refund`

Siguiente: `Fase_E`. La fase D no lleva parada de David.

## Archivos tocados
```
 app/core/exceptions.py                   |  21 ++++
 app/main.py                              |   4 +
 app/services/reservation_cancellation.py |  79 ++++++++++++++
 tests/test_domain_error_handler.py       |   2 +
 tests/test_reservation_cancellation.py   | 182 +++++++++++++++++++++++++++++++
 5 files changed, 288 insertions(+)
```

- `app/services/reservation_cancellation.py` (nuevo): `refund_if_cancelled`, pura, y `stage_cancellation`, que escribe y prepara la auditoría sin bloquear ni confirmar.
- `app/core/exceptions.py`: `CancellationConflictError`.
- `app/main.py`: la excepción en `_DOMAIN_ERROR_STATUS`, con 409, y las etiquetas del 422 de `expected_refund` y `refund_receipt`.
- `tests/test_reservation_cancellation.py` (nuevo): 15 tests. `tests/test_domain_error_handler.py`: un caso más, el 409.

## Evidencia
Arranque: árbol limpio en `5af4165`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `ce29502`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2000 passed, 0 failed | 2014 passed, 0 failed | 2030 passed, 0 failed |
| Cobertura | 99,55 % | 99,55 % | 99,56 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 140 archivos | 0 errores en 142 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin el módulo ni la excepción (`pytest tests/test_reservation_cancellation.py tests/test_domain_error_handler.py`).
Fallan al importar, así que ningún caso llegó a correr por separado:
```
E   ModuleNotFoundError: No module named 'app.services.reservation_cancellation'
E   ImportError: cannot import name 'CancellationConflictError' from 'app.core.exceptions'
2 errors in 0.70s
```
GREEN, los mismos dos archivos: `38 passed in 1.80s`.

`ruff check` y `mypy` sobre los cinco archivos tocados: `All checks passed!` y `Success: no issues found in 5 source files`.

`test-sanitizer`, como checklist: sin mocks; usuarios, paquetes y reservas guardadas salen de las fábricas de `tests/conftest.py`; nombres en inglés; ninguna aserción sobre
texto en español. Los casos de la función pura arman una `Reservation` que nunca se guarda, con un ayudante del propio archivo. ABAC no aplica: la fase no tiene rutas.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
147 files already formatted
All checks passed!
Success: no issues found in 142 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2357      8    364      4  99.56%
2030 passed, 129 warnings in 139.65s (0:02:19)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación:
- `grep -rnE "\b36\b|\b80\b|0\.80" app --include=*.py` da las dos líneas de `app/core/terms.py` y, en `reservation_cancellation.py`, una para cada constante.
- `grep -rnE "datetime\.now|utc_now" tests/test_reservation_cancellation.py`: sin salida. Ningún test usa la hora real.

De la "Verificación final" del plan, con el commit hecho: la 2, una línea; la 3, las mismas dos de hoy; la 5 y la 12, sin salida.

## Sin probar
Las dos etiquetas del 422 no tienen test: ninguna ruta recibe esos campos hasta las fases F y G, y el plan no pide uno.

## Residuales
Ninguno nuevo.

## Dudas
Ninguna.
