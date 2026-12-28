# Handoff BE-75 · Fase B

Commit: `333537f` `feat(reservations): serve the metrics of the reservations by package`

`current_target` queda en `Fase_C`. **La fase lleva parada de David:** antes de C van la auditoría, su ronda contra PostgreSQL y
`ronda-postgres.md` en el repositorio.

## Archivos tocados
```
 app/api/routers/reservation.py      |  66 +++++-
 app/schemas/reservation.py          |  57 +++++-
 app/services/reservation_service.py | 107 ++++++++++
 tests/test_package_metrics.py       | 397 ++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py          |   1 +
 5 files changed, 625 insertions(+), 3 deletions(-)
```

- `app/services/reservation_service.py`: `ReservationFigures`, `PackageMetrics`, `PlatformMetrics`, `_figures` y `metrics_by_package`.
- `app/schemas/reservation.py`: `ReservationFiguresResponse`, `PackageMetricsResponse` y `PlatformMetricsResponse`; el docstring de
  `CreationPeriod`.
- `app/api/routers/reservation.py`: `GET /por-paquete`, entre `/por-estado` y `/{reservation_id}`, y `_shown_figures`, que arma las cifras de
  cada fila y las del total.
- `tests/test_route_guards.py`: la ruta en el inventario, `"admin"`. Ningún otro test existente cambia.

## Evidencia
Arranque: árbol limpio en `fac2933`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `f011d2f`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1871 passed, 0 failed | 1879 passed, 0 failed | 1903 passed, 0 failed |
| Cobertura | 99.53 % | 99.53 % | 99.54 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 133 archivos | 0 errores en 133 archivos | 0 errores en 134 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con la ruta en el inventario y sin código: `20 failed, 100 passed` entre `tests/test_package_metrics.py` y
`tests/test_route_guards.py`. Fallaron 19 de los 20 casos del archivo nuevo (la ruta respondía 422 por `/{reservation_id}`) y el
inventario. El que pasó es la guarda de los tres listados, que el plan declara en verde.

| Caso del plan | Test de `tests/test_package_metrics.py` |
|---|---|
| La respuesta completa, admin y superadmin | `test_an_admin_or_a_superadmin_reads_every_package_and_the_totals` |
| Totales = suma de las filas = `por-estado`; `active_packages` no cambia con el período | `test_the_totals_are_the_sum_of_the_rows_and_the_counts_of_the_platform` |
| La tasa: 4 de 12, 1 de 1, 1 de 32, ninguna confirmada, sin iniciadas | `test_the_rate_is_confirmed_over_initiated_with_four_decimals` |
| 1 de 1 y 0 de 3 dan `0.25` en el total | `test_the_rate_of_the_totals_is_not_the_average_of_the_rows` |
| Cada extremo solo y los dos; la medianoche de Bogotá | `test_the_period_is_a_range_of_creation_days_in_colombia` |
| Período invertido y fecha que no lo es, 422 | `test_a_malformed_period_answers_422` |
| Sin ningún paquete | `test_with_no_package_the_answer_is_empty_and_in_zeros` |
| No escribe | `test_reading_the_metrics_writes_nothing` |
| Las claves de los tres listados | `test_the_package_listings_carry_no_figures` |
| 401 sin token y 403 a un turista | los casos de `tests/test_route_guards.py` |

**Dos tests que el plan no lista,** en el mismo archivo:
- `test_the_contract_publishes_an_optional_period_and_the_figures`: el OpenAPI de la ruta, como ya lo tiene `por-estado`. Falló antes.
- `test_a_trashed_package_is_not_active_whatever_its_flag`: se escribió **después** del código. El paquete en la papelera de los demás tests
  está también inactivo, así que ninguno comprobaba la condición `deleted_at` de "activo". Quitándola, solo falla este.

Otras cuatro pruebas de los tests, deshechas antes del commit: redondeo a la mitad par (falla solo 1 de 32), contar como activos los inactivos
o todos (fallan 5 casos cada una) y la ruta con otro nombre (fallan 19).

Compuerta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
139 files already formatted
All checks passed!
Success: no issues found in 134 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2240      8    342      4  99.54%
Required test coverage of 92.0% reached. Total coverage: 99.54%
1903 passed, 125 warnings in 90.22s (0:01:30)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los cinco archivos tocados: sin errores. Los 2 avisos de más (de 123 a 125) son el
`StarletteDeprecationWarning` del 422 que ya salía, una vez por cada caso 422 nuevo.

De la "Verificación final", lo que ya aplica (comandos 1 a 4, salvo la cuenta de `ServiceListResponse`, que no se corrió): `func.sum` 1 y
`.group_by(` 1; `ROUND_HALF_UP` 2, en `reservation_service.py`; `"/por-paquete"` antes de `"/{reservation_id}"`; `counts?_by_status` 4;
`ReservationStatus.pending` 2; conversión de días 4; `snapshot.begin()` 2; `ReservationService(` 3.

## Residuales
- **Sin comprobar en PostgreSQL,** y no se intentó: es la ronda de David (el plan, "Lo que tiene que mostrar la ronda").
- **`deleted_at` sale sin zona en la suite** (`2026-12-12T15:00:00`), porque SQLite la descarta. El ejemplo del plan la lleva (`Z`): conviene
  mirarlo en la ronda, en la fila del paquete de la papelera.
- **`created_to=9999-12-31`** usa la misma conversión que `por-estado`; no se probó en la ruta nueva. `(backlog BE-99)`, ya en el plan.
- **Los docstrings citan ADR-0043,** que no existe hasta la fase C.
- **Context7 no conectó en esta sesión:** no se consultó y no hizo falta; nada de esta fase cita una referencia de memoria.

## Dudas
Ninguna.
