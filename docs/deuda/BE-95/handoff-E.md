# Handoff BE-95 · Fase E

Commit: `c148161` `feat(reservations): read one reservation with its payments`

**Parada de David: no.** La lleva la fase F, que es la siguiente.

## Archivos tocados
```
 app/repositories/payment_repository.py     |  16 +
 app/repositories/read_snapshot.py          |  48 +++
 app/repositories/reservation_repository.py |  28 ++
 app/services/reservation_detail_service.py | 133 ++++++++
 tests/test_reservation_detail_service.py   | 479 +++++++++++++++++++++++++++++
 5 files changed, 704 insertions(+)
```

- `app/repositories/read_snapshot.py` (nuevo): `ReadSnapshot(db)`, con `begin()`, y la tabla `SNAPSHOT_OPTIONS`, por el nombre del dialecto.
  `begin()` busca las opciones, cierra con `commit()` y pide el modo, en ese orden: un dialecto que no está da `KeyError` antes de tocar la
  transacción.
- `app/repositories/reservation_repository.py`: `find(reservation_id, now, *, tourist_id)`, sin valor por defecto en `tourist_id` y sin bloqueo.
- `app/repositories/payment_repository.py`: `list_of_reservation(reservation_id)`, por `id` y sin bloqueo.
- `app/services/reservation_detail_service.py` (nuevo): `own_detail` devuelve `OwnReservationDetail(listed, payments)`, y `platform_detail`,
  `PlatformReservationDetail(listed, payments, audit_trail)`. `listed` es un `ListedReservation`: la fila y su estado real.
- `tests/test_reservation_detail_service.py` (nuevo): 20 casos. Además de los del plan: un admin que pide un id que no existe, un dialecto sin
  opciones (`KeyError`) y una lectura que falla en la base (`OperationalError`, no una lista vacía).

## Evidencia
Arranque: árbol limpio en `c84c49d`; `current_target` = `Fase_E`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `20cb784`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1780 passed, 0 failed | 1831 passed, 0 failed | 1851 passed, 0 failed |
| Cobertura | 99.50 % | 99.51 % | 99.52 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 128 archivos | 0 errores en 131 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin código de la fase: el módulo de tests no se pudo importar (`ModuleNotFoundError: No module named
'app.repositories.read_snapshot'`), así que no corrió ningún caso. Que los tests distinguen un resultado equivocado lo muestran cuatro
cambios hechos en una copia fuera del repo:

| Cambio en la copia | Resultado |
|---|---|
| `begin()` sin `commit()` (la trampa) | 2 failed, 18 passed: `test_every_read_of_a_detail_runs_in_the_snapshot`, en los dos métodos |
| `rollback()` en lugar de `commit()` | 7 failed, 13 passed |
| Nadie llama a `begin()` | 3 failed, 17 passed: los dos casos de la foto y el del dialecto sin opciones |
| `find` sin la condición del turista | 1 failed, 19 passed: el de la reserva ajena |

Con el código, el primer intento dio `1 failed, 19 passed`: el caso de las seis filas creaba la segunda reserva después de pagar la primera, y
SQLite devuelve `expires_at` sin zona horaria, que no se puede comparar en memoria. Se cambió el orden del montaje en el test (las dos reservas
se crean antes de pagar), no el código ni las aserciones. Después: `20 passed`.

Criterio de aceptación: `grep -rn "with_for_update" app --include=*.py` da 2 líneas (`payment_repository.py:89` y
`reservation_repository.py:285`); `read_snapshot.py` y `reservation_detail_service.py`, 100.00 % de cobertura.

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0, al primer intento):
```
136 files already formatted
All checks passed!
Success: no issues found in 131 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2180      8    340      4  99.52%
Required test coverage of 92.0% reached. Total coverage: 99.52%
1851 passed, 121 warnings in 85.51s (0:01:25)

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
- **La foto no se probó contra PostgreSQL en esta fase.** La suite comprueba las opciones de su tabla y que el dialecto de asyncpg las conoce;
  que la base las aplica lo comprueba la ronda de después de la fase F (punto 6).
- `begin()` confirma lo que la sesión tenga sin guardar. Hoy nadie escribe antes de un detalle; lo dice su docstring.
- Ninguna ruta usa todavía el servicio: lo hace la fase F.
- El opcional de la fase A (los docstrings que no nombran `all`) sigue abierto, a propósito.

## Dudas
Ninguna.
