# Handoff BE-72 · Fase F

Commit: `2eb4231` `feat(reservations): let a tourist cancel their reservation`

Siguiente: `Fase_G`, que lleva parada de David: la ronda contra PostgreSQL, después de su auditoría y antes de H.

## Archivos tocados
```
 app/api/routers/reservation.py             |  58 ++++++-
 app/schemas/reservation_detail.py          |  48 +++++-
 app/services/reservation_detail_service.py |  34 +++--
 tests/test_reservation_detail.py           | 237 ++++++++++++++++++++++++++++-
 tests/test_route_guards.py                 |   4 +-
 5 files changed, 352 insertions(+), 29 deletions(-)
```

- `app/services/reservation_detail_service.py`: `own_detail` devuelve también `refund_if_cancelled`, de la función que aplica la cancelación. Toma la hora una vez: el estado real y el valor
  salen del mismo instante. Por eso `_find` recibe ahora la hora. Está viva si su estado real no es `cancelled` ni `expired`.
- `app/schemas/reservation_detail.py`: las cuatro claves en `OwnReservationDetailResponse`, sin valor por defecto, y los dos DTO de la ruta: `ReservationCancellation` y
  `CancelledReservationResponse`.
- `app/api/routers/reservation.py`: `PATCH /reservas/{reservation_id}/cancelar`. El tipo del id acotado pasa de `_DetailId` a `_ReservationId`, porque ya no es solo de los dos detalles.
- `tests/test_route_guards.py`: la ruta en el inventario, `tourist`, con cuerpo vacío y 422 pasado el guard.
- `tests/test_reservation_detail.py`: 12 casos nuevos. En lo que ya había: `OWN_KEYS` gana las cuatro claves; dos tests afirman además sus valores; `_pay` se parte en `_start` y `_notify`,
  para poder cancelar entre los dos; y el test del contrato exige también las cuatro claves, con otro nombre. Ninguna aserción se quita.

## Evidencia
Arranque: árbol limpio en `d360502`; `current_target` = `Fase_F`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `ce29502`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2000 passed, 0 failed | 2050 passed, 0 failed | 2067 passed, 0 failed |
| Cobertura | 99,55 % | 99,57 % | 99,57 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 142 archivos | 0 errores en 142 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests de la fase y `app/` de `d360502`, en una copia fuera del repositorio
(`pytest tests/test_reservation_detail.py tests/test_route_guards.py`): `21 failed, 109 passed`. Fallan porque la ruta no existe (404 donde se espera otro código, y no está en el inventario) o porque
faltan las claves. En la primera corrida, el test de la reserva ajena pasaba sin la ruta, porque el 404 de una ruta que no existe es igual en los dos casos: ahora comprueba además que
su propio turista sí la cancela, y falla sin ella.
GREEN, los mismos dos archivos: `130 passed`.

`ruff check` y `mypy` sobre los cinco archivos tocados: `All checks passed!` y `Success: no issues found in 5 source files`.

`test-sanitizer`, como checklist: sin mocks (el aviso lo firma el adaptador falso); usuarios, paquetes, reservas y cabeceras salen de las fábricas de `tests/conftest.py`; nombres en
inglés; claves exactas del JSON y ninguna aserción sobre texto en español (la ajena y la inexistente se comparan entre sí). Acceso: 401 y 403 en el inventario, y 404 para la ajena.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
147 files already formatted
All checks passed!
Success: no issues found in 142 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2405      8    376      4  99.57%
2067 passed, 136 warnings in 133.76s (0:02:13)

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
- `payments` y `unapproved_payments` responden lo de antes: sus aserciones siguen iguales, y al cancelar una pagada `payments` no cambia
  (`test_a_tourist_cancels_a_paid_reservation_with_the_refund_they_read`).
- Todas las lecturas del detalle siguen en la foto de ADR-0042: `test_after_the_guard_every_read_of_a_detail_runs_in_the_snapshot`, sin tocar y en verde. No hay ninguna consulta nueva.
- Fuera de alcance: `LISTED_KEYS` y `ADMIN_KEYS` no cambian; el comprobante no sale en el detalle del turista, que se compara por sus claves exactas.

De la "Verificación final" del plan, con el commit hecho: la 1, `cancelar` 1 y `devolucion` 0 (es de G); la 2, una línea; la 3, las mismas dos de hoy; la 4, la 5, la 9 y la 12, sin
salida.

## Sin probar
Los bloqueos reales: SQLite ignora `FOR UPDATE`. Los muestra la ronda contra PostgreSQL (puntos 3 a 5).

## Residuales
Ninguno nuevo. Hasta la fase H los README no nombran la ruta ni las cuatro claves, como dice el plan.

## Dudas
Ninguna.
