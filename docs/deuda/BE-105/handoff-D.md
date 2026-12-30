# Handoff BE-105 · Fase D

Commit: `b55526f` `feat(payments): bring the tourist back from Wompi's page`

Siguiente: `Fase_E`. La fase D no lleva parada de David; la E sí, al terminar.

## Archivos tocados
```
 app/adapters/wompi_payment_gateway.py | 47 +++++++++++++++++++---------
 app/api/dependencies.py               |  6 ++--
 tests/test_wompi_payment_gateway.py   | 58 +++++++++++++++++++++++++++++++++++
 tests/test_wompi_routes.py            | 55 ++++++++++++++++++++++++++++++---
 4 files changed, 145 insertions(+), 21 deletions(-)
```

- `app/adapters/wompi_payment_gateway.py`: el constructor recibe `return_url: str | None = None`. Con ella, `start_payment` añade al final `redirect-url`: la
  base, `/` y `request.reservation_id`, sin firmar. Sin ella, los seis parámetros de antes. El diccionario pasa a una variable para poder añadirle el dato.
- `app/api/dependencies.py`: `get_payment_gateway` le da `settings.payment_return_url`.
- `tests/test_wompi_payment_gateway.py`: cuatro tests nuevos y un fixture, `returning_gateway`. Ninguna línea quitada.
- `tests/test_wompi_routes.py`: dos tests nuevos (tres casos). El fixture `paying` se parte en `booking` (reserva) y `paying` (además inicia el pago),
  porque el test de la ruta necesita la reserva sin ningún pago iniciado para ver el 201. Ninguna aserción que ya existía cambia.

## Evidencia
Arranque: árbol limpio en `162e3b8`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `4a19778`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1977 passed, 0 failed | 1990 passed, 0 failed | 1997 passed, 0 failed |
| Cobertura | 99,55 % | 99,55 % | 99,55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 139 archivos | 0 errores en 139 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y el código sin tocar: los siete casos nuevos, y solo ellos.
```
FAILED tests/test_wompi_routes.py::test_the_settings_give_wompi_the_way_back[return-on]
FAILED tests/test_wompi_routes.py::test_the_settings_give_wompi_the_way_back[return-off]
FAILED tests/test_wompi_routes.py::test_wompis_page_brings_the_tourist_back_to_that_reservation
ERROR tests/test_wompi_payment_gateway.py::test_the_page_brings_the_tourist_back_to_the_reservation
ERROR tests/test_wompi_payment_gateway.py::test_another_reservation_changes_only_the_way_back
ERROR tests/test_wompi_payment_gateway.py::test_the_same_attempt_gives_the_same_page_with_a_way_back
ERROR tests/test_wompi_payment_gateway.py::test_the_page_with_a_way_back_never_carries_a_secret
3 failed, 92 passed, 4 errors in 3.16s
```
Los cuatro `ERROR` salen del fixture `returning_gateway`, que construye el adaptador con `return_url`. De los `FAILED`, los dos primeros son
`AttributeError: 'WompiPaymentGateway' object has no attribute 'return_url'`, y el tercero, `KeyError: 'redirect-url'`. GREEN: `99 passed in 2.92s`.

Por archivo (los cuatro): `ruff check`, `All checks passed!`; `mypy`, `Success: no issues found in 4 source files`.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
144 files already formatted
All checks passed!
Success: no issues found in 139 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2324      8    358      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
1997 passed, 129 warnings in 94.53s (0:01:34)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación: `test_the_page_carries_the_attempt_signed` pasa sin cambios; `git diff --name-only HEAD~1 -- app/services
app/adapters/fake_payment_gateway.py`, sin salida.

De la "Verificación final" del plan, con el commit hecho: la 1 da un archivo, el adaptador; la 2, una línea cada una, en `app/api/dependencies.py`; la 5, sin
salida; la 10, el puerto y el adaptador de Wompi; la 14, la política antes que la dirección.

`test-sanitizer`, solo como checklist: sin mocks; usuarios, paquetes y cabeceras salen de las fábricas de `tests/conftest.py`; nombres en inglés; ninguna
aserción sobre texto en español.

## Residuales
Ninguno nuevo. Que Wompi abra esta dirección y añada `?id=…&env=test` detrás del número sigue sin medir: lo mira la ronda de David, tras la fase E.

## Dudas
Ninguna.
