# Handoff BE-95 · Fase C

Commit: `9207f3d` `feat(reservations): show and search the tourist in the admin listing`

**Parada de David: no.**

## Archivos tocados
```
 app/api/routers/reservation.py             |  15 ++-
 app/repositories/reservation_repository.py |  41 ++++++-
 app/schemas/reservation.py                 |  24 +++-
 app/services/reservation_service.py        |  16 ++-
 tests/test_reservation_listing.py          | 188 ++++++++++++++++++++++++++++-
 5 files changed, 260 insertions(+), 24 deletions(-)
```

- `app/schemas/reservation.py`: `AdminReservationResponse` gana `first_name`, `last_name` y `email` (`str`, leídos de `user` con
  `AliasPath`). `ReservationFilters` gana `search` (150 como máximo, sin carácter nulo) y `sort` (`ReservationSort`, `newest` por defecto).
- `app/repositories/reservation_repository.py`: `list_matching` recibe `search` y `sort`, obligatorios y por nombre. Normaliza `search` con
  `normalize_search_text` y, si queda algo, filtra por las cuentas cuyo `search_text` lo contiene (`autoescape=True`), sin mirar
  `deleted_at` ni el rol. El orden sale de una función nueva del módulo, `_sort_order`.
- `app/services/reservation_service.py`: `matching_reservations` los recibe con `None` y `newest` por defecto.
- `app/api/routers/reservation.py`: la ruta los pasa.
- `tests/test_reservation_listing.py`: 19 casos nuevos por la ruta, tres de ellos en el test de 422 que ya existía; las tres claves nuevas
  en `ANSWER_KEYS`; y el test de contrato, renombrado como pide el plan, con los dos parámetros y los valores de `ReservationSort`.

## Evidencia
Arranque: árbol limpio en `3b1e802`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `20cb784`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1780 passed, 0 failed | 1804 passed, 0 failed | 1823 passed, 0 failed |
| Cobertura | 99.50 % | 99.51 % | 99.51 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 128 archivos | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin código de la fase: `18 failed, 33 passed` en `tests/test_reservation_listing.py`. Caen 15 de los 19 casos
nuevos, los dos de claves exactas y el de contrato. **Los otros 4 nuevos no se vieron en rojo:** `search` vacío y de solo espacios, sin
`sort`, y `sort=newest`. Sin el código, esos parámetros se ignoraban y la respuesta ya era la esperada. Protegen de que `search` en blanco
filtre y de que cambie el orden de hoy.

Con el código, `tests/test_reservation_listing.py`, `tests/test_own_reservations.py` y `tests/test_payment_settlement.py` (los dos últimos,
sin tocar): `138 passed`.

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0, al primer intento):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2117      8    336      4  99.51%
Required test coverage of 92.0% reached. Total coverage: 99.51%
1823 passed, 121 warnings in 83.51s (0:01:23)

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
- **El opcional de la fase A sigue abierto, a propósito:** las dos líneas `group: upcoming, past, cancelled or expired` no nombran `all`
  (`app/schemas/reservation.py` y `app/services/reservation_service.py`). Los opcionales se acumulan para el final, por decisión de David.
- La búsqueda y el orden se probaron en SQLite. Contra PostgreSQL los comprueba la ronda de después de la fase F.

## Dudas
Ninguna.
