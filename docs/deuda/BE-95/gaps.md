# Gaps — BE-95

## Auditoría Fase A — 2026-12-28
**Veredicto Fase A: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase A — dos docstrings siguen nombrando solo cuatro grupos ("upcoming, past, cancelled or expired") y `all` ya es un valor válido — `app/schemas/reservation.py:110` y `app/services/reservation_service.py:270`. No estaban entre los archivos de la fase; los dos son de la fase B, que cambia esa clase y ese método, aunque su texto no nombra estos docstrings.

Qué se comprobó, sobre `913166b` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `121374c`, que `git show` confirma; `current_target` `Fase_B`; `last_handoff` presente
  y ya sin "Plan sin aprobar"; `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- Archivos: solo los cuatro de la fase; el registro (`913166b`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`.
- Cambios exactos, los cuatro en el diff: `all`, el último de `ReservationGroup`, y los docstrings del modelo y de `_in_group`; `true()` para
  `all`, con `_group_order` sin tocar; `ReservationSort` (`newest`, `service_day`) después de `ReservationStatusFilter`, sin ningún uso en
  `app/` ni en `tests/`; y las etiquetas "reserva" y "orden" en `field_dict`.
- Tests: existen y pasan los tres nuevos y el de contrato. El caso "sin `group` responde `upcoming`" es
  `test_without_a_group_the_upcoming_ones_answer`, que ya existía y no cambió. Los casos de los otros cuatro grupos tampoco cambiaron.
- RED, reproducido por el auditor en una copia fuera del repo (los tests de `121374c` con el `app/` de `2553be3`): `4 failed, 23 passed`;
  caen los tres nuevos (422 en lugar de 200) y el de contrato (falta `all`).
- El handoff dice que ninguna ruta usa todavía los campos de las dos etiquetas. No es exacto para `reservation_id`: es el parámetro de
  `POST /reservas/{reservation_id}/pagos` (`app/api/routers/reservation.py:68`). Medido con `/reservas/una/pagos`, antes y después: 422 y
  `raw_field` `reservation_id` en los dos; en `message`, `'reservation_id'` pasa a `'reserva'`. Es lo que el plan pide, y no es un hallazgo.
- `ruff check`, `ruff format --check` y `mypy` sobre los cuatro archivos: sin errores.
- Compuerta re-ejecutada por el auditor (exit 0): 1783 passed (línea base 1780); cobertura 99.50% (línea base 99.50%); ruff format
  133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- La "Verificación final" del plan corresponde a la fase G y no se corrió completa.

## Auditoría Fase B — 2026-12-28
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. El opcional de la fase A sigue abierto: las dos líneas están ahora en `app/schemas/reservation.py:113` y
`app/services/reservation_service.py:280`. Esta fase editó los dos docstrings para sus parámetros y dejó esas líneas; el plan no las pide.

Qué se comprobó, sobre `a14941b` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `ab5b404`, que `git show` confirma; `current_target` `Fase_C`; `last_handoff` presente;
  `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- Archivos: solo los cinco de la fase; el registro (`a14941b`) toca solo `handoff-B.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos, todos en el diff: los tres campos de `OwnReservationsQuery`, con `ReservationStatus` y `_check_order`; la ruta los pasa y
  `own_reservations` los recibe por nombre y con `None` por defecto; en `list_of_tourist` son obligatorios, como pide el análisis;
  el estado usa `_in_status`; y `_served_within` la usan `list_of_tourist` y `list_matching`, que ya no tiene sus dos `if`.
- Tests: cada caso del plan existe, por la ruta, y pasa. Del código de tests anterior solo cambian dos docstrings y la aserción del
  contrato, que pasa de tres a seis parámetros. Sin aserciones sobre texto en español.
- RED, reproducido por el auditor en una copia fuera del repo (`tests/test_own_reservations.py` de `ab5b404` con el `app/` de `3413ba5`):
  `15 failed, 33 passed`. Los siete casos de `test_no_filter_shows_another_tourist_reservations` pasan ya sin el código, como declara el
  handoff: la condición del dueño existía, y el plan pide el caso.
- Criterio de aceptación: los tests anteriores de `mias` pasan con las mismas aserciones; `tests/test_payment_settlement.py` y
  `tests/test_reservation_listing.py`, sin tocar y en verde.
- `ruff check`, `ruff format --check` y `mypy` sobre los cinco archivos: sin errores.
- Compuerta re-ejecutada por el auditor (exit 0): 1804 passed (línea base 1780); cobertura 99.51% (línea base 99.50%); ruff format
  133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- La "Verificación final" del plan corresponde a la fase G y no se corrió.

## Auditoría Fase C — 2026-12-28
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. El opcional de la fase A sigue abierto: las dos líneas están ahora en `app/schemas/reservation.py:118` y
`app/services/reservation_service.py:281`.

Qué se comprobó, sobre `65d161a` con el árbol limpio:

- `progress.json`: `Fase_C` `completed` con `commit` `9207f3d`, que `git show` confirma; `current_target` `Fase_D`; `last_handoff` presente;
  `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- Archivos: solo los cinco de la fase; el registro (`65d161a`) toca solo `handoff-C.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos, todos en el diff: los tres `str` de `AdminReservationResponse` con `AliasPath`; `search`, con el mismo `Field` que
  `UserDirectoryQuery` (`app/schemas/user.py:251`), y `sort`, `newest` por defecto; el servicio los recibe con `None` y `newest`, y en el
  repositorio son obligatorios, como pide el análisis; `list_matching` normaliza, filtra con `autoescape=True` y no mira `deleted_at` ni el
  rol; `service_day` ordena por día y después `id`, ascendentes, y `newest` conserva `id` descendente.
- Tests: cada caso del plan existe, por la ruta, y pasa. De los tests anteriores solo cambian las claves exactas, que ganan tres, y el de
  contrato, renombrado como pide el plan, que gana los dos parámetros y los valores de `ReservationSort` y conserva sus aserciones.
  Ninguna aserción sobre mensajes en español.
- RED, reproducido por el auditor en una copia fuera del repo (`tests/test_reservation_listing.py` de `9207f3d` con el `app/` de
  `3b1e802`): `18 failed, 33 passed`. Los cuatro casos nuevos que pasan ya sin el código (`search` vacío y de solo espacios, sin `sort`, y
  `sort=newest`) son los que declara el handoff: fijan que la respuesta de hoy no cambie, y el plan los pide.
- Criterio de aceptación: sin parámetros nuevos, las mismas filas en el mismo orden, con tres campos más; `tests/test_payment_settlement.py`
  y `tests/test_own_reservations.py`, sin tocar y en verde.
- `ruff check`, `ruff format --check` y `mypy` sobre los cinco archivos: sin errores.
- Compuerta re-ejecutada por el auditor ("Compuerta superada."): 1823 passed (línea base 1780); cobertura 99.51% (línea base 99.50%); ruff format
  133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- La búsqueda y el orden se probaron en SQLite; contra PostgreSQL los comprueba la ronda de después de la fase F.
- La "Verificación final" del plan corresponde a la fase G y no se corrió.

## Auditoría Fase D — 2026-12-28
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. El opcional de la fase A sigue abierto, en las mismas líneas que en la auditoría de la fase C:
`app/schemas/reservation.py:118` y `app/services/reservation_service.py:281`.

Qué se comprobó, sobre `df45f7e` con el árbol limpio:

- `progress.json`: `Fase_D` `completed` con `commit` `8c12fb9`, que `git show` confirma; `current_target` `Fase_E`; `last_handoff` presente;
  `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- Archivos: solo los tres de la fase; el registro (`df45f7e`) toca solo `handoff-D.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos, los tres en el diff: `list_of_elements` empareja tipo e id juntos, ordena por `timestamp` y después `id`, ascendentes, no
  tiene página, y `account_roles` va sin valor por defecto; la condición de cada rol sale a `_seen_through`, que usan las dos lecturas; y
  `trail_of` pide los roles a la política y llama al repositorio.
- Tests: cada caso del plan existe y pasa. En `tests/test_audit.py` solo hay líneas añadidas. El caso del emparejamiento guarda los ids 31, 8 y 9
  en los cuatro tipos, así que también caería si el tipo y el id se filtraran por separado. El único mock lleva `create_autospec`; ninguna
  aserción sobre texto en español.
- RED, reproducido por el auditor en una copia fuera del repo (`tests/test_audit.py` de `8c12fb9` con el `app/` de `bfa5ecf`):
  `8 failed, 51 passed`, los ocho por `AttributeError`, porque los métodos no existían, como declara el handoff.
- Criterio de aceptación: los 51 casos anteriores de `tests/test_audit.py`, entre ellos los de `GET /auditoria/`, pasan sin cambios.
- La consulta nueva, compilada con el dialecto de PostgreSQL, sin ejecutarla: tipo e id juntos en cada par, el filtro de roles aparte con
  `AND`, y `WHERE false` sin elementos. Contra una base PostgreSQL la comprueba la ronda de después de la fase F.
- `ruff check`, `ruff format --check` y `mypy` sobre los tres archivos: sin errores.
- Compuerta re-ejecutada por el auditor (exit 0): 1831 passed (línea base 1780); cobertura 99.51% (línea base 99.50%); ruff format
  133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- La "Verificación final" del plan corresponde a la fase G y no se corrió.
