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

## Auditoría Fase E — 2026-12-28
**Veredicto Fase E: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase E — ningún test cae si se quita el `ORDER BY` de los pagos: SQLite ya los devuelve por `id`, aunque se guarden en desorden. El código cumple el plan (`app/repositories/payment_repository.py:64`); lo que falta es la red en la suite, porque PostgreSQL no garantiza un orden sin `ORDER BY` — `tests/test_reservation_detail_service.py`, `test_an_admin_reads_every_attempt_by_id_and_of_no_other_reservation`; en una copia sin `.order_by(PaymentAttempt.id)`: `20 passed`.

El opcional de la fase A sigue abierto, en las mismas líneas: `app/schemas/reservation.py:118` y `app/services/reservation_service.py:281`.

Qué se comprobó, sobre `d821a29` con el árbol limpio:

- `progress.json`: `Fase_E` `completed` con `commit` `c148161`, que `git show` confirma; `current_target` `Fase_F`; `last_handoff` presente;
  `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- Archivos: solo los cinco de la fase; el registro (`d821a29`) toca solo `handoff-E.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos, todos en el diff: `ReadSnapshot.begin()` cierra con `commit()`, pide el modo y no lee nada, con las dos entradas de la
  tabla que dicta el análisis y `KeyError` para otro dialecto, y su docstring dice la trampa y por qué no `rollback()`; `find`, con
  `tourist_id` obligatorio y por nombre, su turista, su paquete y el estado real; `list_of_reservation`, por `id`; y el servicio, con
  `begin()` antes de la primera lectura en sus dos métodos, un `NamedTuple` por cada uno y el texto de `payment_service.py:148`.
- E1, punto 4: (a) a (f) están en el código, en la sesión que comparten los repositorios. (g) es de la ronda, (h) de la fase G e (i) del
  residual 1.
- Tests: cada caso del plan existe y pasa (20 en total). Sin mocks: corren sobre los repositorios reales. Ninguna aserción fija un texto en
  español: la reserva ajena y la que no existe se comparan entre sí.
- RED, reproducido por el auditor en una copia fuera del repo (el archivo de tests de `c148161` con el `app/` de `c84c49d`): el módulo no se
  importa (`ModuleNotFoundError`), como declara el handoff. Por eso el auditor probó los tests con once cambios, uno por copia:
  - Caen: sin `commit()`, 2; con `rollback()`, 7; nadie llama a `begin()`, 3; `begin()` después de la primera lectura del turista, 1; `find` sin
    la condición del turista, 1; el turista con todos los pagos, 4; pagos de cualquier reserva, 3; sin la auditoría de los pagos, 1;
    `FOR UPDATE` en los pagos, 1; `FOR UPDATE` en la reserva, 1. Los cuatro que también probó el ejecutor dan lo que dice su handoff.
  - No cae: sin el `ORDER BY` de los pagos (el opcional de arriba).
- Criterio de aceptación: `with_for_update` en dos sitios (`payment_repository.py:89` y `reservation_repository.py:285`);
  `read_snapshot.py` y los otros tres archivos de `app/` de la fase, con cobertura del 100 %.
- Fuera de alcance, sin tocar: `app/db`, `UnitOfWork`, `payment_service.py`, la política y el resto de la lista del comando 7 (sin salida).
  Ninguna ruta usa el servicio todavía.
- `ruff check`, `ruff format --check` y `mypy` sobre los cinco archivos: sin errores.
- Compuerta re-ejecutada por el auditor ("Compuerta superada."): 1851 passed (línea base 1780); cobertura 99.52% (línea base 99.50%); ruff format
  136 archivos; ruff check 0; mypy 0 en 131; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- No se probó contra PostgreSQL: la suite comprueba que las opciones se piden a tiempo y que el dialecto de asyncpg las conoce. Que las
  lecturas reales corren en `repeatable read` y solo lectura lo comprueba la ronda de después de la fase F (punto 6).
- La "Verificación final" del plan corresponde a la fase G y no se corrió completa.

## Auditoría Fase F — 2026-12-28
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. Siguen abiertos los opcionales de las fases A (`app/schemas/reservation.py:118` y
`app/services/reservation_service.py:281`) y E (el `ORDER BY` de los pagos, sin un test que caiga si se quita). La fase F no toca esos archivos.

**Pendiente, y no es un hallazgo:** la ronda de David contra PostgreSQL, que es parte del criterio de aceptación y va después de esta
auditoría. El auditor no la corrió. G no empieza sin `ronda-postgres.md` commiteada.

Qué se comprobó, sobre `a6f178d` con el árbol limpio:

- `progress.json`: `Fase_F` `completed` con `commit` `d43f7c6`, que `git show` confirma; `current_target` `Fase_G`; `last_handoff` presente;
  `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- Archivos: solo los cinco de la fase; el registro (`a6f178d`) toca solo `handoff-F.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos, todos en el diff: los cuatro DTO, con los tres campos que admiten `null` y las listas sin valor por defecto; el router las
  une a la fila de `_shown` con `model_construct`; `get_reservation_detail_service`, con la foto y los dos repositorios sobre `get_db` y con
  `Depends(get_audit_service)`; las dos rutas, la del admin declarada la última; el id acotado, solo en ellas; y las dos en el inventario.
- Tests: cada caso del plan existe, por la ruta, y pasa (11 casos nuevos y las dos rutas del inventario). Sin mocks. Ninguna aserción fija un
  texto en español: los dos 404 se comparan entre sí.
- RED, reproducido por el auditor en una copia fuera del repo (los tests de `d43f7c6` con el `app/` de `cd42cc5`): `19 failed, 89 passed`;
  caen los 11 casos nuevos. El handoff dice 18 y explica la diferencia: al caso de los listados se le añadió después que el detalle responda 200.
- Cambios probados por el auditor, uno por copia. Con los tests del detalle, de `mias`, del listado y del inventario (sin cambios, `207 passed`):
  - Caen: el id sin mínimo, 3; el id sin máximo, 3; la foto sin su `commit()`, 1; el turista lee cualquier reserva, 1; el estado de la
    columna en lugar del real, 6; la ruta del admin sin `audit_trail`, 1; `payments` con valor por defecto, 1; el guard de turista en la
    ruta del admin, 7. Y la ruta del admin declarada antes de `/mias`, con la suite entera, 61.
  - No caen, y la respuesta es la misma: armar los pagos del turista con `AdminPaymentResponse` (el `response_model` deja salir solo los campos
    del suyo) y construir `AuditService` sin pasarle la política (usa `UserAccessPolicy` por defecto).
- Criterio de aceptación: los tests de `/mias` y de `/por-estado`, sin tocar y en verde; `AuditService(` en 5 sitios de `app/`; 1870 tests y
  99.53 %. `with_for_update` sigue en dos sitios, `ReadSnapshot(` está en uno, y el comando 7 no da salida.
- `AGENTS.md`: el router solo orquesta y arma el cuerpo con su `response_model`; ningún DTO de salida hereda de uno de entrada; no hay
  excepciones de dominio nuevas; las dos rutas están en el inventario con su guard.
- `ruff check`, `ruff format --check` y `mypy` sobre los cinco archivos: sin errores.
- Compuerta re-ejecutada por el auditor (exit 0): 1870 passed (línea base 1780); cobertura 99.53% (línea base 99.50%); ruff format
  138 archivos; ruff check 0; mypy 0 en 133; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- La "Verificación final" del plan corresponde a la fase G y no se corrió completa.

## Auditoría Fase G — 2026-12-28
**Veredicto Fase G: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. Siguen abiertos los dos opcionales anteriores, que la fase G no toca: el de la fase A (`app/schemas/reservation.py:118` y
`app/services/reservation_service.py:281`) y el de la fase E (el `ORDER BY` de los pagos, sin un test que caiga si se quita).

Qué se comprobó, sobre `a29ec7a` con el árbol limpio:

- `progress.json`: `Fase_G` `completed` con `commit` `a2bcbc3`, que `git show` confirma; `current_target` `null`, porque no quedan fases;
  `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- La condición de arranque: `ronda-postgres.md` está commiteada (`3bac60c`), antes del commit de la fase, con 56 comprobaciones que pasan. El
  auditor leyó la constancia; no repitió la ronda.
- Archivos: solo los cuatro de la fase; el registro (`a29ec7a`) toca solo `handoff-G.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, más su `Co-Authored-By`. Sin `!`.
- Los textos, comparados por el auditor con un programa propio contra `plan.md`: ADR-0042 es idéntico al bloque del plan, con la corrección de E2
  en "Origen"; cada README es exactamente el de antes con las cuatro líneas y la frase del plan, en su sitio y sin otro cambio; y ADR-0031 solo
  cambia su línea de estado, con el texto de E1, punto 6, y "Superado parcialmente por ADR-0042" sin partir.
- Lo que dicen los documentos, contra el código: los dos guards y el 404 de la ajena; los pagos que ve cada quien y sus campos; el orden de
  `all` y de `service_day`; las cotas del id y de `search`; y la foto, con su `commit()`. Coinciden. Los ejemplos de los README los aceptan los DTO
  de consulta (200); un filtro vacío da 422, y `cedula` vacía y `search` en blanco, no.
- Tests: la fase no lleva, como dice el plan. No toca ningún `.py`.
- "Verificación final" del plan, corrida entera por el auditor. Todo da lo esperado:
  - 1: 3 rutas (`:81`, `:153`, `:248`), y `/{reservation_id}` es la última del router. 2: 3, todas en `payment_repository.py`. 3: 3 y 3. 4: 1 y 2.
  - 5: 2 (`payment_repository.py:89`, `reservation_repository.py:285`). 6: 3, 5 y 3. 7: sin salida. 8: sin salida.
  - 9: 2 y 2; el archivo; 1. 10: 23. 11: 1 (`dependencies.py:143`); 2; 1 (`read_snapshot.py:47`, `commit()`). 12: la compuerta, abajo.
- Compuerta re-ejecutada por el auditor (exit 0): 1870 passed (línea base 1780); cobertura 99.53% (línea base 99.50%); ruff format
  138 archivos; ruff check 0; mypy 0 en 133; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- Queda para el cierre, y no es de esta fase: el texto para `AGENTS.md` §3 (residual 1 del plan), que David lee y coloca la sesión Mentor.
