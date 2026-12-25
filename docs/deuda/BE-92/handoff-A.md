# Handoff BE-92 · Fase A

Commit: `3823311` `feat(services): let admins set the minimum lead time of a package`

## Archivos tocados
```
 app/main.py                        |   1 +
 app/schemas/service.py             |  13 ++++
 tests/test_package_availability.py | 142 ++++++++++++++++++++++++++++++++++++-
 tests/test_services.py             |   2 +
 4 files changed, 157 insertions(+), 1 deletion(-)
```

- `app/schemas/service.py`: `MAX_LEAD_DAYS = 365`; `min_lead_days` en `ServiceCreate` (1 por defecto, 1 a 365), en
  `ServiceUpdate` (`NoExplicitNull`) y, sin validadores, en `ServiceListResponse` y `ServiceDetailResponse`.
- `app/main.py`: la etiqueta "antelación mínima" en `field_dict`.
- Tests: 15 casos nuevos en 8 funciones; la clave en `DETAIL_KEYS`, en `LIST_RESPONSE_KEYS` y en la fila `CREATE` exacta.

## Evidencia
Arranque: árbol limpio en `31d1571`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `2353859`, igual a `Base develop`.

| | Antes de tocar nada | Con la fase |
|---|---|---|
| pytest | 1570 passed, 0 failed | 1585 passed, 0 failed |
| Cobertura | 99.39 % | 99.39 % |
| ruff format / check | 125 archivos / 0 errores | 125 archivos / 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 120 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y el código sin tocar (`pytest tests/test_package_availability.py tests/test_services.py`):
`25 failed, 131 passed in 7.49s`. Son los 15 casos nuevos y los 10 de conjuntos exactos de claves que contó la verificación.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó):
```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.39%
1585 passed, 75 warnings in 68.50s (0:01:08)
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
- Los avisos de pytest pasan de 68 a 75. El resumen de avisos muestra la deprecación de `HTTP_422_UNPROCESSABLE_ENTITY` en
  Starlette, anterior a esta fase, y los tests nuevos hacen siete peticiones que responden 422.
- Hasta la fase C, una antelación que deja el paquete sin días reservables se acepta, y el docstring de
  `check_reservation_day` sigue diciendo que ninguna ruta escribe la columna. Es lo que prevé el plan.

## Dudas
Ninguna. Un detalle de lectura: el paquete con 400 días del test de A9 se siembra con el ORM (`_stored_package`), sin pasar por
los DTO, y no con una sentencia SQL a mano; es la ayuda que el plan manda ampliar.
