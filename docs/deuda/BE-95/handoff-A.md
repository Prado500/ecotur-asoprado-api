# Handoff BE-95 · Fase A

Commit: `121374c` `feat(reservations): let a tourist list all their reservations at once`

**Parada de David: no.**

## Archivos tocados
```
 app/main.py                                |  2 +
 app/models/reservation.py                  | 24 ++++++++--
 app/repositories/reservation_repository.py | 20 ++++++--
 tests/test_own_reservations.py             | 77 ++++++++++++++++++++++++++++--
 4 files changed, 113 insertions(+), 10 deletions(-)
```

- `app/models/reservation.py`: `ReservationGroup` gana `all`, el último, y su docstring dice que cada reserva está en uno solo de los otros
  cuatro. `ReservationSort` (`newest`, `service_day`), después de `ReservationStatusFilter`; nadie lo usa hasta C.
- `app/repositories/reservation_repository.py`: `_in_group` responde `true()` para `all`. `_group_order` no cambia. El import de
  `sqlalchemy` pasa a varias líneas porque, con `true`, ya no cabe en 100 columnas (`ruff format`).
- `app/main.py`: `reservation_id` ("reserva") y `sort` ("orden") en `field_dict`.
- `tests/test_own_reservations.py`: tres casos nuevos por la ruta (las siete reservas en orden y con el estado real, ninguna de otro turista;
  dos del mismo día por `id` descendente; dos páginas seguidas) y `all` al final de la lista de grupos del test de contrato.

## Evidencia
Arranque: árbol limpio en `2553be3`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `20cb784`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1780 passed, 0 failed | 1780 passed, 0 failed | 1783 passed, 0 failed |
| Cobertura | 99.50 % | 99.50 % | 99.50 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 128 archivos | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin código de la fase: `4 failed, 23 passed` en `tests/test_own_reservations.py`. Caen los tres nuevos (422 en
lugar de 200) y el de contrato (falta `all`). Con el código: `27 passed`.

Sin `group` sigue respondiendo `upcoming`: lo comprueba `test_without_a_group_the_upcoming_ones_answer`, que ya existía y no se tocó. Por
eso no hay un caso nuevo, ni pudo verse en rojo.

`ruff check` y `mypy` sobre los cuatro archivos: `All checks passed!` y `Success: no issues found in 4 source files`.

Compuerta, con los cuatro archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2091      8    330      4  99.50%
Required test coverage of 92.0% reached. Total coverage: 99.50%
1783 passed, 115 warnings in 80.57s (0:01:20)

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
- Dos docstrings siguen nombrando solo cuatro grupos ("upcoming, past, cancelled or expired"): `app/schemas/reservation.py:110` y
  `app/services/reservation_service.py:270`. Los dos archivos son de la fase B, que toca justo esos métodos; aquí quedaban fuera.
- Ningún test comprueba las dos etiquetas de `field_dict`: el plan no lo pide y ninguna ruta usa todavía esos campos.

## Dudas
Ninguna.
