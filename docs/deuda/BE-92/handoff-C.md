# Handoff BE-92 · Fase C

Commit: `e11748e` `feat(services): refuse a lead time that leaves no bookable day`

## Archivos tocados
```
 app/services/availability_rules.py       |  35 ++++++++-
 app/services/tourist_services_service.py |  35 +++++++--
 tests/test_availability_rules.py         |  54 +++++++++++++-
 tests/test_package_availability.py       | 121 ++++++++++++++++++++++++++++++-
 4 files changed, 231 insertions(+), 14 deletions(-)
```

- `app/services/availability_rules.py`: `check_lead_time`, sobre `bookable_span` y `open_days`, sin días ocupados; y la frase
  de `check_reservation_day` que decía que ninguna ruta escribe la antelación.
- `app/services/tourist_services_service.py`: el alta la llama si la petición envía el campo; la edición, si lo envía con un
  valor distinto del guardado. En las dos, tras `check_availability`, con el mismo `today`, y antes de cambios e imágenes.
- Tests: 14 casos nuevos en 6 funciones (7 unitarios y 7 por HTTP). Ninguno existente cambia; el docstring
  del módulo `tests/test_package_availability.py` nombra la regla nueva.

## Evidencia
Arranque: árbol limpio en `5a7f6f0`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `2353859`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1570 passed, 0 failed | 1586 passed, 0 failed | 1600 passed, 0 failed |
| Cobertura | 99.39 % | 99.39 % | 99.39 % |
| ruff format / check | 125 archivos / 0 errores | 125 archivos / 0 errores | 125 archivos / 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 120 archivos | 0 errores en 120 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y el código sin tocar:
1. `tests/test_availability_rules.py`: `ImportError: cannot import name 'check_lead_time'`, `1 error in 0.21s`.
2. `tests/test_package_availability.py`: `4 failed, 75 passed`. Son los cuatro rechazos: `assert 201 == 409` en las dos altas y
   `assert 200 == 409` en las dos ediciones. Los tres casos de edición aceptada ya pasaban sin la regla: fijan lo que esta
   no debe rechazar.

Con el código: `135 passed in 3.49s` en los dos archivos.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó):
```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.39%
1600 passed, 75 warnings in 49.55s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los 4 archivos tocados: `All checks passed!` y `Success: no issues found in 4 source files`.

`test-sanitizer`, solo como checklist: sin cambios.

## Residuales
- `tests/test_availability_rules.py:175`, docstring de `test_a_day_from_tomorrow_to_the_horizon_may_be_booked`: dice "the lead
  time of 1 day every package has", que dejó de ser cierto en la fase A. No se tocó: el plan pide que ningún test de
  `check_reservation_day` cambie.
- Los docstrings nuevos citan ADR-0038, que se escribe en la fase D. Es lo que prevé el plan.

## Dudas
Ninguna.
