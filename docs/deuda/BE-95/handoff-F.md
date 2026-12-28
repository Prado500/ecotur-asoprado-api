# Handoff BE-95 · Fase F

Commit: `d43f7c6` `feat(reservations): serve the detail of a reservation with its payments`

**Parada de David: sí, y está pendiente.** La ronda contra PostgreSQL ("Lo que tiene que mostrar la ronda", en el plan) va después de la
auditoría de esta fase y antes de G. No se corrió, y `ronda-postgres.md` no existe todavía. `current_target` ya dice `Fase_G`, pero G no
empieza sin esa constancia commiteada.

## Archivos tocados
```
 app/api/dependencies.py           |  27 +++
 app/api/routers/reservation.py    |  71 ++++++-
 app/schemas/reservation_detail.py |  84 ++++++++
 tests/test_reservation_detail.py  | 398 ++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py        |   3 +
 5 files changed, 582 insertions(+), 1 deletion(-)
```

- `app/schemas/reservation_detail.py` (nuevo): `OwnPaymentResponse`, `AdminPaymentResponse`, `OwnReservationDetailResponse` y
  `AdminReservationDetailResponse`. Las listas no tienen valor por defecto.
- `app/api/dependencies.py`: `get_reservation_detail_service`, sobre la sesión de `get_db` y con `Depends(get_audit_service)`.
- `app/api/routers/reservation.py`: `get_own_reservation` y `get_reservation`, esta la última del router. El id acotado es `_DetailId`, y solo
  lo usan las dos.
- `tests/test_route_guards.py`: las dos rutas en `PROTECTED_ROUTES`, y el 404 en `_TOURIST_PAST_TOURIST_GUARD`.
- `tests/test_reservation_detail.py` (nuevo): 11 casos. Además de los del plan: un intento sin resultado, con sus tres campos en `null`, y el
  contrato OpenAPI (listas obligatorias y límites del id).

## Evidencia
Arranque: árbol limpio en `cd42cc5`; `current_target` = `Fase_F`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `20cb784`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1780 passed, 0 failed | 1851 passed, 0 failed | 1870 passed, 0 failed |
| Cobertura | 99.50 % | 99.52 % | 99.53 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 131 archivos | 0 errores en 133 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin código de la fase: `18 failed, 90 passed` en los dos archivos de tests. De los 11 casos nuevos pasaba uno,
el de los listados fuera de la foto, porque describe lo que ya ocurría; después se le añadió que el detalle previo responda 200. Con el
código: `108 passed`.

Siete cambios, uno por copia fuera del repo, contra `test_reservation_detail.py`, `test_own_reservations.py` y `test_route_guards.py`
(sin cambios, `156 passed`):

| Cambio en la copia | Resultado |
|---|---|
| La ruta del turista olvida `payments` | 3 failed |
| La ruta del admin olvida `audit_trail` | 1 failed |
| La ruta del admin, declarada antes de `/mias` | 39 failed |
| El id sin máximo | 3 failed |
| Nadie pide la foto | 1 failed |
| La respuesta del turista gana `cedula` | 1 failed |
| `payments` con valor por defecto | 1 failed |

Criterio de aceptación: `grep -rn "AuditService(" app --include=*.py | wc -l` da 5; los tests de `/mias` y de `/por-estado` pasan sin
tocarse; `with_for_update` sigue en 2 sitios. **La ronda de David, que también es parte del criterio, está pendiente.**

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0, al primer intento):
```
138 files already formatted
All checks passed!
Success: no issues found in 133 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2207      8    340      4  99.53%
Required test coverage of 92.0% reached. Total coverage: 99.53%
1870 passed, 123 warnings in 87.82s (0:01:27)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

## Residuales
- **Nada de esta fase se probó contra PostgreSQL.** La suite corre en SQLite: que la base aplica `repeatable read` y solo lectura en las dos
  rutas, y que un id de 2**31 da 422 y no 500, lo comprueba la ronda.
- **Olvidar una lista en el router no da error en el servidor.** `model_construct` no valida: la respuesta sale con 200 y sin la clave. No
  parece "sin pagos", que es lo que pide el plan, y los tests lo detectan.
- `tests/test_reservation_detail.py` repite el fixture `isolation_of_reads` de `tests/test_reservation_detail_service.py`: `tests/conftest.py`
  no entra en la fase y el plan pide que no cambie (comando 7).
- Los docstrings nuevos citan ADR-0042, que no existe hasta la fase G.
- Siguen abiertos, a propósito, los opcionales de las fases A y E.

## Dudas
Ninguna.
