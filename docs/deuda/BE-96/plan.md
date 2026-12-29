# PLAN — BE-96: Contar las vistas de cada paquete por día y mostrarlas junto a sus reservas

> Fuente: `docs/deuda/BE-96/verificacion.md` (confirmada; **rige su adenda del 29 dic**, secciones A a F).
> Base: `6fb3ae7`, rama `item/be-96` (el código es el de `1005c53`, la línea base).
> **Estado: aprobado por David el 29 dic 2026 (09:19), con la enmienda E1** (al final); con su aprobación David acepta ADR-0044. **Las seis fases, en PASS; E2 cierra el ítem.**
> Qué fases están ejecutadas lo dice `progress.json`.
> Calibre medio (adenda, E): el plan sale de leer el código. Lo único que se corrió está en "Referencias".

## Donde la adenda y el código no coinciden

**En nada que cambie una decisión:** B1 a B5 y C1 a C15 se sostienen al leer el código. Cinco precisiones; el plan sigue al código.

1. **Caen cuatro casos de tests, no dos (C1, sonda S1).** La sonda puso el campo solo en cada fila de la respuesta. Con el total de la
   plataforma cae también el de "sin paquetes" (`tests/test_package_metrics.py:344`), y con el campo en la consulta, el que compara la
   fila entera (`tests/test_reservation_repository.py:454`). El del contrato (`:361`) no cambia. Los cuatro ganan el dato; ninguno se afloja.
2. **La subconsulta de C4 no puede ir en un `JOIN` sin más.** La consulta agrupa solo por el `id` del paquete: PostgreSQL rechazaría leer una
   columna de otra tabla unida que no esté en el `GROUP BY`, y SQLite la acepta callado. Va como subconsulta correlacionada en el `SELECT`.
3. **"El choque del primer aviso, forzado" (E) no tiene un caso aparte con la forma elegida (C8):** no hay hueco entre leer y escribir. Todo
   aviso sobre una fila que ya existe es ese choque, y eso es lo que se prueba.
4. **El catálogo sin claves de vistas (E) ya lo vigila un test:** `test_the_package_listings_carry_no_figures` compara las claves exactas de
   los tres listados. No nace otro.
5. **Salen seis fases, no cuatro o cinco (E),** por el límite de cinco archivos: "registrar" toca nueve, y "la cuenta", siete. Cada una se
   parte en dos. La tabla va primero, aunque no es la fase más pequeña, porque todas las demás la necesitan.

## Resumen para aprobación

Cada vez que alguien abra un paquete, el cliente avisará al backend, y este sumará una vista a ese paquete en ese día de Colombia. Un admin
verá esas vistas junto a las reservas, en la respuesta que ya usa y con el mismo período. **Seis fases, 24 archivos, una tabla nueva con su
migración y ADR-0044. Una parada tuya: después de la fase E,** contra tu PostgreSQL; esta vez la ronda escribe, y al final retira lo que
puso. **Riesgo principal:** perder vistas cuando llegan varias a la vez, que la suite en SQLite no puede ver; por eso la suma la hace la base y
la ronda manda avisos simultáneos. **No se toca** el catálogo público, el calendario, `por-estado`, la política de datos ni las cuentas, el
valor y la tasa de BE-75.

`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`, con cinco paquetes inventados. Lo nuevo es `total_views` y `views`:

```json
{
  "active_packages": 3,
  "total_views": 453,
  "totals": {"pending": 1, "confirmed": 7, "cancelled": 1, "expired": 9,
             "initiated": 18, "confirmed_amount": "490000.00", "conversion_rate": 0.3889},
  "packages": [
    {"id": 1, "name": "Cabalgata Por La Ribera", "base_price": "85000.00", "party_size": 4, "is_available": true, "deleted_at": null,
     "views": 400,
     "reservations": {"pending": 1, "confirmed": 4, "cancelled": 0, "expired": 7,
                      "initiated": 12, "confirmed_amount": "340000.00", "conversion_rate": 0.3333}},
    {"id": 2, "name": "Avistamiento De Aves", "base_price": "50000.00", "party_size": 4, "is_available": true, "deleted_at": null,
     "views": 15,
     "reservations": {"pending": 0, "confirmed": 0, "cancelled": 0, "expired": 0,
                      "initiated": 0, "confirmed_amount": "0.00", "conversion_rate": null}},
    {"id": 3, "name": "Ruta Del Cacao", "base_price": "50000.00", "party_size": 6, "is_available": true, "deleted_at": null,
     "views": 0,
     "reservations": {"pending": 0, "confirmed": 1, "cancelled": 0, "expired": 1,
                      "initiated": 2, "confirmed_amount": "50000.00", "conversion_rate": 0.5}},
    {"id": 4, "name": "Taller De Metalmecánica", "base_price": "60000.00", "party_size": 6, "is_available": false, "deleted_at": null,
     "views": 30,
     "reservations": {"pending": 0, "confirmed": 1, "cancelled": 1, "expired": 0,
                      "initiated": 2, "confirmed_amount": "60000.00", "conversion_rate": 0.5}},
    {"id": 5, "name": "Pesca En El Prado", "base_price": "40000.00", "party_size": 2, "is_available": false,
     "deleted_at": "2026-12-20T15:00:00Z",
     "views": 8,
     "reservations": {"pending": 0, "confirmed": 1, "cancelled": 0, "expired": 1,
                      "initiated": 2, "confirmed_amount": "40000.00", "conversion_rate": 0.5}}
  ]
}
```

Fila 1, un paquete con vistas y reservas. Fila 2, lo abren y nadie reserva. Fila 3, sin vistas: 0, aunque tenga reservas (por ejemplo, de
antes de que existiera la cuenta). Fila 4, inactivo. Fila 5, en la papelera. Los dos últimos conservan sus vistas.

**Lo que decides al aprobar,** una línea por cosa:

- **Dónde sale (C1):** `views` en cada paquete, 0 si no tiene, y `total_views` para la plataforma; los dos, fuera de las cifras de reservas.
- **El período (C2):** `created_from` y `created_to` cortan también las vistas, por su día y con los dos extremos incluidos. Sin ellos, todas.
- **El día (C3):** lo pone el servidor, y es hoy en Colombia cuando llega el aviso.
- **Una sola consulta (C4):** las vistas se suman aparte de las reservas, para que ninguna multiplique a la otra.
- **Paquetes retirados (C5):** el inactivo y el de la papelera conservan sus vistas. La base rechaza borrar la fila de un paquete que las tenga
  (`RESTRICT`), como con las reservas.
- **La ruta (C6):** `POST /servicios/{service_id}/vistas`, pública y sin cuerpo. Responde 204, sin contenido: no dice la cuenta.
- **Qué cuenta (C7):** solo la vista de un paquete activo. Uno inactivo, 409; uno en la papelera o que no existe, 404; un id mal formado, 422.
- **Cómo suma (C8):** una sola orden que inserta la fila del día o le suma uno. El porqué, en el análisis.
- **Dónde vive la regla (C9):** en un servicio nuevo, `PackageViewService`. Ningún constructor existente cambia.
- **Sin auditoría (C10):** una vista no deja fila en el historial.
- **Sin datos personales (C11):** se guardan el paquete, el día y la cuenta. El texto de la política de datos no cambia.
- **Token (C12):** si el aviso trae uno, bueno o malo, se ignora.
- **Quién la ve (C13):** solo un admin o un superadmin. El catálogo público y `por-estado` siguen igual.
- **Desde cuándo (C14):** desde que se despliegue. No se reconstruye nada anterior.
- **Commits (C15):** ninguno lleva `!`: la ruta es nueva y la respuesta solo gana campos. ADR-0043 no se edita ni se supera.
- **El texto de ADR-0044,** entero, más abajo. Aprobar el plan es aceptarlo.

## Objetivo y decisiones bloqueadas

Calcular y mostrar las visualizaciones por paquete, el criterio 2 de la HU-08 (`docs/ERS.md:207`), junto a las reservas del mismo período.

1. Una vista es una apertura; no se identifica a nadie (B1, C11).
2. Se guarda una cuenta por paquete y día de Colombia (B2, C3), y se pide con el período de las reservas (C2).
3. La registra el cliente con un aviso aparte, y no avisa por un admin (B3, B4). El backend cuenta todo aviso y no lee el token (C12).
4. No hay límite de peticiones: la cuenta se puede inflar, y se declara (B5).
5. La suma la hace la base; dos avisos simultáneos no pierden ninguno ni responden 409 ni 500 (C8).
6. Las cuentas, el valor y la tasa de BE-75 no cambian; una vista no entra en `ReservationCounts` (A4).

## Análisis del redactor

- **Orden.** A abre el esquema. B escribe en la tabla, y C publica la ruta que lo usa. D lee la tabla en la consulta que ya existe, y E lo
  muestra. F describe lo que quedó. Hasta C y hasta E, lo nuevo no lo usa nadie. Los docstrings citan ADR-0044, que se escribe en F: todo va en
  el mismo PR, como en BE-98.
- **C8, la forma elegida: `INSERT … ON CONFLICT (paquete, día) DO UPDATE`.** Las dos que pasaron la medición cuentan bien. Se elige esta porque
  es una sola orden: no hay reintento que escribir ni una rama que solo corra con concurrencia, y que la suite no podría provocar de verdad.
  La otra pide tres órdenes, un punto de guardado y capturar un `IntegrityError` sin confundirlo con el de la clave foránea. **El costo:** es
  sintaxis propia de PostgreSQL, el primer `insert` de ese dialecto en `app/repositories/`, y la suite depende de que SQLAlchemy lo traduzca
  también para SQLite, cosa que hace pero que no hallamos garantizada. Si un día dejara de hacerlo, la suite cae al subir la versión; no falla en
  silencio.
- **C9, un servicio nuevo.** `TouristServicesService` pide el almacenamiento de Azure para construirse, y sus métodos confirman dentro del
  repositorio. Meter ahí la vista haría que un aviso dependiera de Azure y mezclaría dos formas de cerrar la transacción. El método que
  escribe sí va en `ServiceRepository`, sin `commit()`: la tabla cuelga del paquete, y no hace falta otra clase para una orden.
- **C5, `RESTRICT` y no `CASCADE`.** Las imágenes y las franjas no valen nada sin su paquete (ADR-0026, punto 4); sus vistas sí, son un número
  histórico, como sus reservas. La aplicación nunca borra la fila de un paquete: la regla protege de un borrado por SQL.
- **Un aviso cuesta tres lecturas y una escritura:** `get_service_by_id` trae también las imágenes y las franjas, igual que en el calendario
  público. Se reutiliza en vez de añadir otra lectura del paquete; si el volumen lo pide, se cambia sin tocar el contrato.
- **Entre comprobar y sumar, un admin puede desactivar el paquete.** Esa vista cuenta. No se bloquea la fila: es una estadística, no dinero.
- **Tests que congelan algo:** las tablas y columnas (`tests/test_models_schema.py`), el inventario de rutas y los cuatro casos de la precisión 1.
- **Despliegue:** el CD migra y después cambia la imagen. La versión vieja no conoce la tabla y sigue igual.

## Regla de alcance

**Sí:** lo que nombran las seis fases. **No:** lo que la adenda deja fuera ("Fuera de este ítem"); `app/services/tourist_services_service.py`,
`app/schemas/service.py`, `app/models/audit.py`, `app/core/privacy_policy.py`; ADR-0031 y ADR-0043; `AGENTS.md`, `docs/CONTEXT.md`,
`docs/PLAN.md`, `docs/backlog.md`, `docs/ERS.md` y `docs/para-el-cliente.md`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

### Fase A — La tabla de vistas por paquete y día
- **Parada de David: no**
- **Archivos (5):** `app/models/service.py`, `app/models/__init__.py`, `alembic/versions/b96e4a2d7c15_service_daily_views.py` (nuevo),
  `tests/test_migration_service_daily_views.py` (nuevo), `tests/test_models_schema.py`
- **Cambios exactos:**
  - Modelo `ServiceDailyViews`, tabla `service_daily_views`, con tres columnas NOT NULL: `service_id` (clave foránea a `tourist_services.id`,
    `ON DELETE RESTRICT`), `view_date` (fecha) y `views` (entero). La clave primaria son las dos primeras. Sin `id`, sin más índices, sin
    valor por defecto y sin relación en `TouristService`. Exportado en `app/models/__init__.py`.
  - Migración `b96e4a2d7c15`, hija de `b98d4f1a7c63`: crea la tabla vacía y no toca ninguna otra; `downgrade` la borra, con lo que guarde. Primera
    línea de su docstring: `service_daily_views: how many times each package was opened, by day (BE-96)`.
- **Tests (RED primero),** la migración con la forma de `tests/test_migration_payment_attempts.py`:
  - Con un paquete, un turista y una reserva ya guardados: antes la tabla no existe; tras `upgrade`, existe vacía y las demás filas son iguales.
  - La base rechaza repetir un paquete y un día, y admite el mismo día de otro paquete y otro día del mismo.
  - La base rechaza una vista de un paquete que no existe, y borrar la fila de un paquete que tiene vistas.
  - `downgrade` con vistas guardadas: se va solo la tabla; el paquete y la reserva siguen.
  - El SQL que Alembic escribe para PostgreSQL lleva la clave compuesta y `ON DELETE RESTRICT`.
  - La tabla y sus columnas en `EXPECTED` de `tests/test_models_schema.py`.
- **Criterio de aceptación:** una sola cabeza, `b96e4a2d7c15`; los casos fallaron antes y pasan después; compuerta en verde.
- **Fuera de alcance de esta fase:** quién escribe la tabla (B) y quién la lee (D).
- **Commit:** `feat(db): store the views of each package by day`
  ```text
  HU-08 asks for the views of each package, and nothing stored them
  (BE-96, ADR-0044).

  - models/service: ServiceDailyViews, one row for each package and day
    with how many times it was opened. It names nobody: no account, no
    address and no device.
  - migration: the table is born empty and no other row changes. Its key
    is the package and the day, so a day has one count. Deleting a
    package that has views is refused, as with its reservations.

  Nothing writes or reads the table yet.
  ```

### Fase B — La regla: sumar una vista a un paquete activo
- **Parada de David: no**
- **Archivos (4):** `app/core/exceptions.py`, `app/repositories/service_repository.py`, `app/services/package_view_service.py` (nuevo),
  `tests/test_package_view_service.py` (nuevo)
- **Cambios exactos:**
  - `PackageNotActiveError(DomainError)`, con la forma de `PackageNotBookableError`. Es otra clase porque aquí nadie reserva nada.
  - `ServiceRepository.add_view(service_id, day)`: la orden de C8, que inserta la fila con 1 o suma 1 a la guardada. No hace `commit()`, y su
    docstring dice que confirma quien la llama (ADR-0030).
  - `PackageViewService(service_repo, unit_of_work)`, con un método, `record_view(service_id) -> None`: lee el paquete con
    `get_service_by_id`; `NotFoundError` si no está, `PackageNotActiveError` si no está disponible; suma en `colombia_today()`; y cierra con
    `UnitOfWork`. Los `detail`: "Paquete no encontrado.", como en las demás rutas, y "El paquete no está activo.".
- **Tests (RED primero),** por el servicio y con el reloj fijo:
  - El primer aviso del día guarda 1, y el segundo deja 2 en la misma fila. Un `rollback` posterior no los quita.
  - Sobre una fila que ya guardó otro, con 7: queda en 8. Es el choque del primer aviso (precisión 3).
  - `add_view` es una sola orden y no lee antes la tabla. La suma la hace la base: lo muestra la orden compilada para PostgreSQL.
  - Dos paquetes el mismo día no se mezclan. Un aviso a las 04:59 UTC y otro a las 05:00 son dos días y dos filas.
  - Un paquete inactivo, `PackageNotActiveError`; uno en la papelera, también si sigue marcado disponible, y uno que no existe,
    `NotFoundError`. En todos, la tabla queda como estaba.
  - Ninguna fila de auditoría.
- **Criterio de aceptación:** los casos fallaron antes y pasan después; ningún constructor existente cambia; compuerta en verde.
- **Fuera de alcance de esta fase:** el código HTTP de la excepción y la ruta (C). Hasta entonces, nadie la lanza por HTTP.
- **Commit:** `feat(services): count a view of an active package`
  ```text
  A view is one opening of a package, counted on the day it is in
  Colombia (BE-96, ADR-0044).

  - service_repository: add_view inserts the row of the day or adds one
    to it, in a single INSERT ... ON CONFLICT. The database does the sum,
    so two notices at once lose none, not even the first two of a day.
  - package_view_service: only an active package counts. One in the
    recycle bin is not found, as an id of no package is, and an inactive
    one is refused. It is a service of its own because the packages one
    needs the image storage, which a view has nothing to do with.
  - exceptions: PackageNotActiveError, for the inactive one.

  No route calls it yet.
  ```

### Fase C — La ruta pública del aviso
- **Parada de David: no**
- **Archivos (5):** `app/main.py`, `app/api/dependencies.py`, `app/api/routers/service.py`, `tests/test_route_guards.py`,
  `tests/test_package_views.py` (nuevo)
- **Cambios exactos:**
  - `PackageNotActiveError` en `_DOMAIN_ERROR_STATUS`, 409, con las que dependen del estado.
  - `get_package_view_service`, que construye el servicio sobre la sesión de la petición.
  - `POST /{service_id}/vistas` en `public_router`, junto al calendario: 204 sin contenido, sin cuerpo de entrada y sin dependencia de sesión. El id,
    acotado a su columna como `_DetailId`: de 1 a 2**31 - 1. Su docstring dice que el cliente no avisa por un admin y que la cuenta se puede
    inflar (ADR-0044).
  - Inventario: en `PUBLIC_ROUTES` y, con 422, en `_ANONYMOUS_ON_PUBLIC_ROUTE`: ese test pide la plantilla sin rellenar, y `{service_id}` no es un
    entero. El comentario de la tabla nombra también el parámetro de ruta.
- **Tests (RED primero),** por la ruta:
  - Un paquete activo: 204, respuesta vacía, y la fila de hoy con 1; otra vez, 2.
  - Sin token, con uno que no se puede leer, con el de un turista y con el de un admin: lo mismo, y cada aviso cuenta (4 casos).
  - Inactivo, 409; en la papelera y sin paquete, 404 con el mismo cuerpo. Solo `{"detail"}`, y ninguna vista.
  - El id en 0, en `abc` y en 2**31: 422 que nombra `service_id`. En 2**31 - 1: 404.
  - Ninguna fila de auditoría. En el OpenAPI, la ruta no declara seguridad ni cuerpo.
- **Criterio de aceptación:** los casos fallaron antes y pasan después; `tests/test_domain_error_handler.py` no cambia, porque el 409 se prueba por la
  ruta; compuerta en verde.
- **Fuera de alcance de esta fase:** mostrar la cuenta (D y E); un límite de peticiones; `GET /servicios/{service_id}`.
- **Commit:** `feat(services): take the notice of a package view on a public route`
  ```text
  The catalog brings every package at once, so the backend never knows
  that someone opened one: the client has to say it (BE-96, ADR-0044).

  - routers/service: POST /servicios/{service_id}/vistas, public and with
    no body. It answers 204 and never the count, which only an admin
    reads. It ignores any token: the client does not send the notice
    when the session is an admin's.
  - main: an inactive package answers 409, because it depends on the
    state and not on what was sent (ADR-0029).
  - dependencies: the service over the session of the request.

  Nothing limits how many notices arrive, so the count can be inflated.
  ADR-0044 says so.
  ```

### Fase D — Las vistas en la consulta por paquete
- **Parada de David: no**
- **Archivos (4):** `app/repositories/reservation_repository.py`, `app/services/reservation_service.py`, `tests/conftest.py`,
  `tests/test_reservation_repository.py`
- **Cambios exactos:**
  - `PackageReservations` gana `views` (`int`), fuera de `counts`; su docstring lo dice.
  - `count_by_package` recibe además `viewed_from` y `viewed_to` (`date | None`, incluidos). Las vistas salen de una subconsulta correlacionada por el
    `id` del paquete, dentro de la misma sentencia (precisión 2). Sin filas, 0.
  - `metrics_by_package` le pasa `created_from` y `created_to` tal como llegan, sin convertirlos a instantes.
  - `persist_views` en `tests/conftest.py`: guarda la cuenta de un paquete en un día.
- **Tests (RED primero),** en el repositorio:
  - Dos reservas confirmadas de 50 000 y 3 vistas en dos días (2 y 1): 2, 3 y `100000.00`. Es el caso medido del rincón 7.
  - Un paquete sin vistas, 0; dos paquetes, cada uno las suyas.
  - Tres días seguidos con cuentas distintas: sin período, la suma; con cada extremo solo y con los dos, los extremos incluidos.
  - Un período sin vistas no quita la fila del paquete. Las vistas se cortan aunque las reservas no, y al revés.
  - Un paquete inactivo y uno en la papelera, con las suyas.
  - Sigue siendo una sola sentencia. El caso de `:454` gana `views=0`; los demás no cambian.
- **Criterio de aceptación:** los casos fallaron antes y pasan después; ninguna respuesta de la API cambia; compuerta en verde.
- **Fuera de alcance de esta fase:** el total y los DTO (E).
- **Commit:** `feat(reservations): read the views of each package in its query`
  ```text
  The views go next to the reservations of the same period, and both have
  to be of the same instant (BE-96, ADR-0043, ADR-0044).

  - reservation_repository: count_by_package adds the views of each
    package in a subquery of its own. A second join would multiply the
    views by the reservations, and the amount by the views. They stay out
    of ReservationCounts, whose fields add up to the initiated ones.
  - reservation_service: it hands over the period as days. A view has a
    day and not an instant, so nothing is converted.
  - conftest: persist_views, for the two modules that seed them.

  No answer shows them yet.
  ```

### Fase E — Las vistas y su total en `por-paquete`
- **Parada de David: sí** (qué muestra la ronda, abajo)
- **Archivos (4):** `app/services/reservation_service.py`, `app/schemas/reservation.py`, `app/api/routers/reservation.py`,
  `tests/test_package_metrics.py`
- **Cambios exactos:**
  - `PlatformMetrics` gana `total_views`, la suma de `views` de las filas. `_figures` no cambia.
  - `PackageMetricsResponse` gana `views`, y `PlatformMetricsResponse`, `total_views`: enteros obligatorios, en el lugar del ejemplo del resumen. El
    router los pone.
  - Los docstrings de la ruta, de `metrics_by_package` y de `CreationPeriod` dicen que el período corta también las vistas, por su día.
- **Tests (RED primero),** por la ruta:
  - La respuesta completa, como admin y como superadmin: `portfolio` gana vistas en tres paquetes, y el activo sin reservas queda en 0. Las claves y
    los valores de `reservations` y de `totals` son los que el test ya afirma (`:132`).
  - `total_views` es la suma de las filas, sin período y con uno (`:224`).
  - Un período de un solo día, de cada extremo y de los dos, por la ruta.
  - Sin ningún paquete, `total_views` en 0 (`:344`).
  - Un aviso por `POST /servicios/{service_id}/vistas` sube en uno la fila de ese paquete y el total.
  - En el OpenAPI, los dos campos son enteros obligatorios. El 403 de un turista ya lo da el inventario.
- **Criterio de aceptación:** los casos fallaron antes y pasan después; `tests/test_reservation_counts.py` no cambia; 1903 tests o más y 99,54 % o más;
  compuerta en verde; y la ronda de David muestra lo de abajo.
- **Fuera de alcance de esta fase:** `por-estado`, la tasa, los listados de paquetes y los documentos (F).
- **Commit:** `feat(reservations): serve the views by package and their total`
  ```text
  An admin reads how many times each package was opened next to what was
  booked in the same period, as HU-08 asks (BE-96, ADR-0044).

  - reservation_service: the total is added over the rows of the query, as
    the other totals are, so the client adds nothing.
  - schemas and routers/reservation: views in each package and total_views
    in the platform, outside the figures of the reservations. A package
    nobody opened has zero.

  The counts, the amount and the rate do not change, nor does
  GET /reservas/por-estado.
  ```

### Fase F — El ADR y los README
- **Parada de David: no**
- **Archivos (3):** `docs/adr/0044-una-vista-es-cada-apertura-de-un-paquete-y-se-cuenta-por-dia.md` (nuevo), `README.md`, `README.es.md`
- **Cambios exactos:** los textos literales de abajo. Empieza con `docs/deuda/BE-96/ronda-postgres.md` ya en el repositorio.
- **Tests (RED primero):** ninguno; son documentos. La comprobación es la "Verificación final", entera.
- **Criterio de aceptación:** los textos coinciden con los de este plan, y la verificación final da lo que dice.
- **Fuera de alcance de esta fase:** el código y los documentos de la "Regla de alcance"; `AGENTS.md` va como residual.
- **Commit:** `docs(services): record the package views in ADR-0044`
  ```text
  The ADR says what the number means, so nobody reads it as something
  else: it counts openings and not people, it starts on the day it is
  deployed, it depends on the client and it can be inflated.

  Both READMEs list the new route and the new fields of the metrics.
  ```

## Lo que tiene que mostrar la ronda (después de la auditoría de E y antes de F)

Contra el PostgreSQL local de David, con un comando. El guion lo escribe la sesión Mentor, y lo esperado se calcula aparte, sobre las tablas.
**Cualquier diferencia la detiene.** No imprime datos personales.

1. **La migración:** sube de `b98d4f1a7c63` a `b96e4a2d7c15`; la tabla tiene sus tres columnas, su clave de dos y su clave foránea con `RESTRICT`;
   `alembic check` no ve diferencias; y las demás tablas tienen las mismas filas que antes.
2. **Avisos simultáneos, por la aplicación,** sobre cada paquete activo y con la tabla vacía, para que choquen los primeros del día: todos responden
   204, ninguno 409 ni 500, y la cuenta de cada paquete es exacta.
3. **Los rechazos:** el aviso de un paquete inactivo, 409; el de uno en la papelera y el de un id que no existe, 404. Ninguno cambia la tabla.
4. **Los días:** el guion pone por SQL cuentas en días pasados, también en un paquete inactivo y en uno de la papelera. `por-paquete` da las vistas
   sin período, con cada extremo solo y con los dos, incluidos; un paquete sin vistas sale en 0, y los dos retirados, con las suyas.
5. **El total:** `total_views` es la suma de la tabla para el mismo período, hecha aparte.
6. **Lo de BE-75 no cambió:** las cuentas, el valor y la tasa de cada paquete, recalculados aparte como en su ronda, y las filas siguen sumando lo que
   responde `por-estado`, sin período y con uno.

**Cómo retira lo que puso.** La tabla nace en esta ronda y el cliente todavía no avisa, así que toda fila es del guion.

- **Antes de escribir,** comprueba que la tabla está vacía. Si no lo está, se detiene y enseña las filas (paquete, día y cuenta), sin tocar nada.
- **Al terminar,** también si algo falla a mitad, borra todas las filas de `service_daily_views` y comprueba dos cosas: que la tabla quedó
  vacía y que las demás tienen las mismas filas que al empezar. No escribe en ninguna otra tabla.
- **Si se corta sin llegar al final** (una ventana cerrada), lo que quede se retira con `DELETE FROM service_daily_views;`.
- **La migración se queda puesta:** es la del ítem. Para volver a una rama que no la tenga, antes: `venv\Scripts\python.exe -m alembic downgrade -1`.

Si la base no tiene alguno de esos casos (un paquete inactivo, uno en la papelera), el guion lo dice y no lo da por visto. La constancia,
`ronda-postgres.md`, se escribe y se commitea en esta parada: con el árbol sucio, el ejecutor de F se detiene.

## Texto de ADR-0044

Literal, con un solo hueco: `{fecha}` es el día en que David aprueba el plan, el que diga su cabecera.

```markdown
# ADR-0044 — Una vista es cada apertura de un paquete, la avisa el cliente y se cuenta por día

- **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-96)
- **Propuesta:** Claude, `plan-redactor` (29 dic 2026), sobre las decisiones de David del 29 dic (la adenda de la
  verificación de BE-96)
- **Ubicación en el repo:** `docs/adr/0044-una-vista-es-cada-apertura-de-un-paquete-y-se-cuenta-por-dia.md`
- **Origen:** backlog BE-96; HU-08, criterio 2 (`docs/ERS.md`). Relación: ADR-0012 (inventario de rutas), ADR-0021 (qué se
  audita), ADR-0026 (borrar un paquete nunca borra sus reservas), ADR-0027 (hoy en Colombia), ADR-0029 (409 o 404), ADR-0030
  (el servicio cierra su transacción), ADR-0031 (las consultas de reservas no escriben), ADR-0040 (la política de datos) y
  ADR-0043 (las métricas por paquete).
- **No supera ningún punto de otro ADR.** A ADR-0043 le añade dos campos en la respuesta de su punto 6; sus cuentas, su valor,
  su tasa y su única sentencia siguen igual. ADR-0031, punto 1, se cumple: `por-paquete` y el calendario siguen sin escribir,
  y la vista se registra en una ruta aparte.

## Contexto

La HU-08 pide "calcular y mostrar clics/visualizaciones por paquete". El backend no guardaba ninguna, y tampoco se enteraba:
el catálogo entrega todos los paquetes en una petición, y no hay una ruta que lea uno solo. Contar en el calendario tampoco
servía: no escribe (ADR-0031) y el cliente lo pide por meses, varias veces para un mismo paquete.

"Vista" puede significar dos cosas: cuántas veces se abrió algo o cuántas personas lo abrieron. Etsy y Google Analytics
muestran las dos por separado, y en ambos la vista es por apertura. Contar personas pide reconocer a quien vuelve, con un
identificador que sería un dato personal nuevo.

## Decisión

1. **Una vista es una apertura.** Cada vez que alguien abre un paquete suma una; si lo abre tres veces, son tres. No se
   identifica a nadie.
2. **Se guarda una cuenta por paquete y por día de Colombia,** en `service_daily_views`: el paquete, el día y cuántas. El día
   lo pone el servidor, el de hoy en Colombia cuando llega el aviso. No se guarda la cuenta de usuario, la dirección IP ni el
   dispositivo, así que la política de datos no cambia.
3. **La registra el cliente con un aviso aparte:** `POST /servicios/{service_id}/vistas`, pública y sin cuerpo. Responde 204 y
   no dice la cuenta.
4. **Las vistas de un admin no cuentan, y eso lo cumple el cliente:** no avisa cuando la sesión es de un admin o de un
   superadmin. El backend cuenta todo aviso que llega e ignora el token, si trae uno.
5. **Solo cuenta un paquete activo.** Uno inactivo responde 409, porque depende de su estado; uno en la papelera, 404, como un
   id que no existe. Ninguno de los dos suma.
6. **La suma la hace la base, en una sola orden** (`INSERT … ON CONFLICT … DO UPDATE`). Dos avisos simultáneos no pierden
   ninguno, tampoco los dos primeros del día.
7. **La cuenta sale en `GET /reservas/por-paquete`,** solo para un admin o un superadmin: `views` en cada paquete, cero si no
   tiene, y `total_views`, la suma de las filas. Van fuera de las cifras de reservas: una vista no es una reserva iniciada
   ni entra en la tasa.
8. **El período de la petición corta las dos cosas:** las reservas por su día de creación y las vistas por el suyo, con los dos
   extremos incluidos. Sin período, todas. Salen de la misma sentencia que las reservas, sumadas aparte: unirlas las
   multiplicaría.
9. **Un paquete inactivo o en la papelera conserva sus vistas.** La clave foránea es `ON DELETE RESTRICT`, como la de las
   reservas: borrar un paquete por SQL no se lleva sus números.
10. **Una vista no deja fila de auditoría:** no es un cambio a un elemento.
11. **No hay límite de peticiones.** La cuenta se puede inflar, y se declara.

## Consecuencias

- **No dice cuántas personas miraron.** Los visitantes distintos, el segundo número que muestran esas plataformas, quedan como
  trabajo futuro.
- **Cualquiera puede inflar la cuenta** llamando a la ruta muchas veces. Sirve para comparar paquetes, no como prueba de nada.
  La tabla no crece por eso: tiene una fila por paquete y día, como mucho.
- **El histórico empieza cojo:** las vistas cuentan desde el despliegue, y las reservas, desde siempre. Un paquete puede tener
  reservas y ninguna vista, y sin período los dos números no son comparables. Nada se cuenta hacia atrás.
- **Depende del cliente.** Si no avisa, no se cuenta nada; si avisa de más, por ejemplo cada vez que redibuja la pantalla,
  cuenta de más. El backend no puede distinguirlo.
- **Un admin sin sesión iniciada cuenta como público.**
- **La orden que suma es propia de PostgreSQL.** La suite la corre en SQLite, que la entiende, pero con una sola conexión: que no
  pierda vistas con avisos simultáneos lo prueba la ronda contra PostgreSQL.
- **Aditivo:** una ruta nueva y dos campos nuevos. El catálogo público no muestra vistas, y `por-estado` no cambia.

## Alternativas consideradas

1. **"Por persona": contar visitantes distintos.** No elegida por David: pide un identificador por dispositivo, un dato personal
   nuevo.
2. **"Las dos": aperturas y visitantes,** como las plataformas grandes. No elegida por David, por lo mismo.
3. **"Total de siempre": un solo número por paquete.** No elegida por David: no obedece al período, y su detalle por mes no se
   puede reconstruir después.
4. **Una fila por cada vista.** No elegida: con una ruta anónima, la tabla crecería sin tope.
5. **"Detalle que cuenta": una ruta `GET /servicios/{id}` que sume al servir el paquete.** No elegida por David: es una lectura que
   escribe, y un navegador o un buscador la repite sin que nadie mire.
6. **"Cuentan todas", también las de un admin.** No elegida por David: revisar el portafolio subiría la cuenta.
7. **"El backend descarta" las de un admin.** No elegida por David: pide una ruta pública que lea el token solo si viene, que no
   existe, y no evita que alguien sin sesión infle la cuenta.
8. **"Con freno": un límite de peticiones.** No elegida por David: sería el primero de la API, por dirección IP y detrás del proxy
   de Azure.
9. **Sumar con un `UPDATE` y, si no hay fila, un `INSERT` con reintento.** Medida, y tampoco pierde vistas. No elegida: son más
   órdenes y un camino que solo corre cuando dos avisos chocan.

## Evidencia

- `docs/deuda/BE-96/verificacion.md`: la multiplicación al unir vistas y reservas, en SQLite; y, en su adenda, 4000 avisos
  simultáneos contra PostgreSQL 16 con cuatro formas de sumar. Sumar en Python perdió casi todas; la forma elegida, ninguna.
- `docs/deuda/BE-96/ronda-postgres.md`: la migración, los avisos simultáneos y las vistas por período contra el PostgreSQL local
  de David.
- Qué es una vista en Etsy (`https://help.etsy.com/hc/articles/115015774268`) y en Google Analytics 4
  (`https://support.google.com/analytics/answer/12253918`), leído en los resultados de la búsqueda y no en las páginas enteras.
```

## Texto de los README

**La ruta del aviso:** una línea nueva en cada uno, después de la del calendario (`README.md:245` y `README.es.md:242`), que no cambia.

```markdown
* **`POST /servicios/{id}/vistas`**: The client says that someone opened a package, once per opening. No token and no body: it answers 204 and never gives the count. An inactive package answers 409, and one in the recycle bin, or an unknown one, 404; neither counts. The client does not call it when the session is an admin's or a superadmin's, and nothing limits the calls, so the count can be inflated (ADR-0044).
```

```markdown
* **`POST /servicios/{id}/vistas`**: El cliente avisa de que alguien abrió un paquete, una vez por apertura. Sin token y sin cuerpo: responde 204 y nunca da la cuenta. Un paquete inactivo responde 409, y uno en la papelera o que no existe, 404; ninguno cuenta. El cliente no la llama cuando la sesión es de un admin o de un superadmin, y nada limita las llamadas, así que la cuenta se puede inflar (ADR-0044).
```

**Las métricas:** la línea de `por-paquete` (`README.md:336`, que pasa a `:337`; `README.es.md:333`, que pasa a `:334`) se reemplaza por esta.

```markdown
* **`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`**: Every package, active, inactive or in the recycle bin (`deleted_at`), by `id` and with no page, with its `views` in the period and its reservations created in it: the four counts, `initiated` (their sum), `confirmed_amount` and `conversion_rate` (confirmed over initiated, 0 to 1 with four decimals; `null` when none was initiated). It also gives the platform's `totals`, `total_views` and `active_packages`. Without a period, all the reservations and all the views (Admins/Superadmins Only) (ADR-0043, ADR-0044).
```

```markdown
* **`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`**: Todos los paquetes, activos, inactivos o en la papelera (`deleted_at`), por `id` y sin página, con sus vistas (`views`) en el período y sus reservas creadas en él: las cuatro cuentas, `initiated` (su suma), `confirmed_amount` y `conversion_rate` (confirmadas entre iniciadas, de 0 a 1 con cuatro decimales; `null` si no se inició ninguna). Da además los `totals` de la plataforma, `total_views` y `active_packages`. Sin período, todas las reservas y todas las vistas (Solo Admins/Superadmins) (ADR-0043, ADR-0044).
```

## Lo que este ítem le pide al cliente

Rige cuando el PR de BE-96 esté en `develop`. Todo es nuevo; nada de lo que ya usa cambia. **Mientras el cliente no avise, no se cuenta nada.**

- **El aviso:** `POST /servicios/{service_id}/vistas`, sin cuerpo y sin sesión. **Códigos:** 204, contada, sin contenido que leer; 404 si el paquete
  no existe o está en la papelera; 409 si está inactivo; 422 si el id no es un entero de 1 a 2147483647.
- **Cuándo se envía:** una vez por cada apertura de la pantalla de un paquete, y no cada vez que la pantalla se redibuja. Si la misma persona sale
  y vuelve a entrar, es otra apertura y otro aviso.
- **Cuándo no se envía:** con la sesión de un admin o de un superadmin. El backend no lo comprueba: si el aviso llega, cuenta.
- **No se espera su respuesta para mostrar el paquete, y un fallo suyo no se le muestra a nadie.** Tampoco se reintenta: un reintento puede contar
  dos veces la misma apertura.
- **Dónde se lee la cuenta:** en `GET /reservas/por-paquete`, solo para un admin o un superadmin. Cada paquete lleva `views`, un entero, 0 si no
  tiene; la respuesta lleva `total_views`, ya sumado. El ejemplo, en el resumen.
- **El período es el que ya envía:** `created_from` y `created_to` cortan también las vistas. No hay parámetros nuevos.
- **Cómo se rotula:** "vistas" o "visualizaciones", nunca "visitantes" ni "personas": cuenta aperturas. Un paquete con reservas y 0 vistas no es un
  error: las vistas empiezan a contar el día en que esto se despliega.

## Verificación final

En la raíz, con Git Bash, tras la fase F. Los números cuentan el texto que este plan dicta. Entre paréntesis, lo que dan hoy.

```bash
# 1. Las tablas → 8 (hoy 7); y la migración que sigue a la última → el archivo b96e4a2d7c15 (hoy, ninguno)
grep -rnE "^    __tablename__" app/models --include=*.py | wc -l
grep -rlE "^down_revision.*['\"]b98d4f1a7c63" alembic/versions --include=*.py
# 2. Las rutas de un solo paquete → 7, dos de ellas public_router (hoy 6 y una)
grep -nE "^@(public|admin)_router\.[a-z]+\(\"/\{service_id\}" app/api/routers/service.py
# 3. La suma, en un solo sitio → 1 línea, en service_repository.py (hoy 0)
grep -rn "on_conflict_do_update" app --include=*.py
# 4. Las sumas y la agrupación de por-paquete → 2 y 1, en reservation_repository.py (hoy 1 y 1)
grep -rnE "func\.sum" app --include=*.py
grep -rnE "\.group_by\(" app --include=*.py
# 5. Lo que sigue igual → 0; 4 líneas en 2 archivos; 0; 2 líneas; 1 línea; y 1 y 3 (hoy, lo mismo)
sed -n '/^class ServiceListResponse/,/^class ServiceDetailResponse/p' app/schemas/service.py | grep -ciE "^    \w*(view|vista|click)\w*:"
grep -rnE "def _(midnight_in_colombia|creation_bounds|day_bounds)" app --include=*.py
grep -rniE "limiter|rate_limit|request\.client|x-forwarded" app pyproject.toml constraints.txt --include=*.py --include=*.toml --include=*.txt | wc -l
grep -rn "ROUND_HALF_UP" app --include=*.py
grep -n "sum(counts)" app/services/reservation_service.py
grep -rnE "\bTouristServicesService\(" app tests --include=*.py | wc -l
grep -rnE "\bReservationService\(" app tests --include=*.py | wc -l
# 6. Lo que no se toca → sin salida
git diff --name-only 6fb3ae7 HEAD -- app/models/audit.py app/models/reservation.py app/core/privacy_policy.py app/core/config.py app/schemas/service.py app/services/tourist_services_service.py app/services/audit_service.py tests/test_reservation_counts.py tests/test_privacy_policy.py tests/test_domain_error_handler.py pyproject.toml constraints.txt docs/ERS.md docs/adr/0031-*.md docs/adr/0043-*.md
# 7. Ningún commit rompe el contrato → sin salida
git log --format=%s 6fb3ae7..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 8. Los documentos → 1 y 1, tres veces (hoy 0 y 0; 0 y 0; 1 y 1); el archivo; y 0: el hueco de la fecha está lleno
grep -c "/vistas" README.md README.es.md
grep -c "total_views" README.md README.es.md
grep -c "por-paquete" README.md README.es.md
ls docs/adr/0044-*.md
grep -c "{fecha}" docs/adr/0044-*.md
# 9. Los archivos del ítem → 24
git diff --name-only 6fb3ae7 HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 10. Compuerta → código 0; 1903 tests o más; cobertura de 99,54 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

Que la cabeza de las migraciones es una sola lo comprueba
`tests/test_migration_chain.py`, en la compuerta.

## Residuales

1. **`AGENTS.md` §3** (David lo lee; lo coloca la sesión Mentor). Una viñeta nueva, después de "Consultas de reservas (ADR-0031)":
   > - **Vistas de un paquete (ADR-0044):** una vista es cada apertura de un paquete, sin identificar a nadie. La avisa el cliente con
   >   `POST /servicios/{service_id}/vistas`, pública, sin cuerpo y sin leer ningún token: responde 204 y nunca la cuenta. Solo cuenta un paquete
   >   activo: uno inactivo es 409, y uno en la papelera, 404. `service_daily_views` guarda una cuenta por paquete y día de Colombia, y nada de quien
   >   miró: añadirle un dato de la persona pide un ADR y otra versión de la política de datos. La suma la hace la base en una sola orden
   >   (`ServiceRepository.add_view`), nunca Python; no deja fila de auditoría y no tiene límite de peticiones. La cuenta la lee solo un admin, en
   >   `GET /reservas/por-paquete`, cortada por el mismo período: `views` y `total_views` van fuera de las cifras de reservas y de
   >   `ReservationCounts`, y las vistas se suman en su propia subconsulta, nunca con otro `JOIN`.
2. **Un límite de peticiones en la API.** Hoy no hay ninguno (patrón 6 de la verificación), y esta ruta es la primera anónima que escribe sin otra
   comprobación que el paquete. Fila nueva en `docs/backlog.md`, `Sale → B-FUTURO`.
3. **Los visitantes distintos,** el segundo número de la industria: piden un identificador y otra versión de la política de datos. Fila nueva,
   `Sale → B-FUTURO`.
4. **`GET /servicios/{id}`:** sigue sin existir. Sin fila mientras el cliente no lo pida (`docs/backlog.md:71`).
5. **Lo que SQLite no ve:** dos avisos a la vez, y si PostgreSQL acepta la subconsulta junto al `GROUP BY`. Lo cubre la ronda.

## Referencias

**Context7 no se consultó:** su servidor no conectó en esta sesión (tiempo agotado a los 30 s). Por eso no hay enlaces a la documentación oficial. En su lugar:

- SQLAlchemy 2.0.48 · `sqlalchemy.dialects.postgresql.insert` con `on_conflict_do_update`: con el Python del `venv/`, fuera del repositorio y sobre
  dos tablas sueltas, la orden se compiló para PostgreSQL y para SQLite, y en SQLite tres avisos dieron 3. La adenda (D) la midió contra PostgreSQL 16.
  Que funcione en SQLite con el `insert` de PostgreSQL se observó; no se halló garantizado.
- SQLAlchemy 2.0.48 · `scalar_subquery()`: compilada igual, se correlaciona sola con el paquete de la consulta de fuera. **Sin ejecutar contra
  PostgreSQL:** lo hace la ronda.
- FastAPI 0.135.1 · una ruta con 204 y sin contenido: sería la primera de la API. **Sin consultar ni medir;** la fija el primer test de la fase C.

## Enmiendas aprobadas

Cada una rige sobre el cuerpo del plan donde digan cosas distintas.

### E1 — El plan, aprobado por David; la fecha de ADR-0044; y una medición de la precisión 2 (29 dic 2026, 09:19; escrita por la sesión Mentor a las 09:21)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera.

1. **Contraste de la sesión Mentor, de lectura** (el plan entero, contra la adenda y el código de `1005c53`): sigue B1 a B5 y
   las consecuencias C1 a C15, y no reabre ninguna decisión. **No comprobado:** las precisiones 1 y 4, que hablan de
   `tests/`; la copia de la sesión solo trae `tests/conftest.py`. Si alguna no se sostiene, lo dirá la auditoría de su fase.
2. **La precisión 2, medida por la sesión Mentor** contra un PostgreSQL 16.16 de su contenedor y contra SQLite, sobre tres
   tablas de prueba con la forma de las reales (paquete; reserva; y vistas por paquete y día) y el caso del rincón 7 (2
   reservas confirmadas de 50 000; 3 vistas en dos días, 2 y 1), agrupando por el `id` del paquete:

   | Forma | PostgreSQL | SQLite |
   |---|---|---|
   | Subconsulta correlacionada en el `SELECT`, con `coalesce(sum(…), 0)` (la de la fase D) | 2, `100000.00` y 3; con solo el primer día, 2; desde el segundo, 1; un paquete sin vistas, 0 | Lo mismo |
   | `JOIN` a una subconsulta ya agregada, leyendo su columna sin agruparla | La rechaza: `GroupingError`, "must appear in the GROUP BY clause" | La acepta, callada |
   | Segundo `LEFT JOIN` directo a las vistas | 4, `200000.00` y 6: multiplica | Lo mismo |

   El planificador tenía razón, y la forma de la fase D da los números correctos en las dos bases. **No se midió** con las
   tablas reales ni a través de la aplicación: eso sigue siendo de la ronda (residual 5).
3. **Lo que la sesión le llevó a David:** el ejemplo de la respuesta, un paquete por fila; las seis cosas que no había oído
   (la ruta y su 204; seis fases y una sola parada; `RESTRICT`; la orden única que inserta o suma, con su costo; que una
   vista cuenta si el paquete se desactiva entre comprobarlo y sumar; y lo que se le pide de más al cliente: no reintentar
   y rotular "vistas"); la medición de arriba; y lo que no comprobó. **De ADR-0044** le dijo que todo lo que decide ya lo
   había decidido él o estaba en esa lista, y le señaló sus "Consecuencias". **No consta que David leyera el texto del
   ADR.**
4. **La `{fecha}` de ADR-0044 es `29 dic 2026`.**
5. **Texto de David, literal (09:19):** "ok, apruebo el plan".
6. **Aprobación.** David aprueba el plan y, con él, acepta ADR-0044; quedan confirmadas las consecuencias C1 a C15 de la
   adenda y las elecciones del planificador (los nombres, `ON CONFLICT`, `RESTRICT`, el servicio nuevo y las seis fases).
   La `Parada de David` es la de la fase E.
7. **Para la ronda, sin cambiar el plan:** el guion admite que la migración ya esté puesta (una segunda corrida), y lo dice.

### E2 — El texto de `AGENTS.md` §3, colocado con una frase más; el destino de los residuales; y el cierre del ítem (29 dic 2026, 10:31; escrita por la sesión Mentor a las 10:35)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera. Las seis auditorías están en PASS
(`gaps.md`), sin bloqueantes y sin opcionales.

1. **Residual 1, el texto de `AGENTS.md` §3.** La sesión Mentor se lo llevó entero a David, contrastado con el código de la fase E
   y con lo que midió la ronda, y le propuso una frase más, después de "nunca Python": "Esa orden es el `insert` de PostgreSQL, y la
   suite la corre en SQLite porque SQLAlchemy la traduce: un test con una sola conexión no prueba que no se pierdan vistas." **David
   lo autorizó (10:19), literal:** "ok, como aun no he lanzado el encargo al orquestador, autorizo ese fragmento en agents, vuelve a
   mi con el commit". No dijo "con la frase" ni "sin ella"; la sesión lo colocó con ella y se lo dijo. Va como viñeta nueva después
   de "Consultas de reservas (ADR-0031)", partido al ancho de ese archivo, en `3330320`, antes de la fase F; lo demás, con las
   palabras de este plan (comprobado con un programa).
2. **Residual 2,** el límite de peticiones: fila nueva, `(backlog BE-100)`, `Sale → B-FUTURO`. **Residual 3,** los visitantes
   distintos: fila nueva, `(backlog BE-101)`, `Sale → B-FUTURO`. Sus números y su severidad los propone la sesión Mentor.
   **Residual 4,** `GET /servicios/{id}`: sin fila, como dice el plan. **Residual 5,** lo que SQLite no ve: lo cubrió la ronda
   (`ronda-postgres.md`), que dice también lo que no vio.
3. **La ronda** (la `Parada de David` de la fase E): 136 comprobaciones, todas pasan, sobre `5c9de74`. Su constancia entró en
   `4c0ff7c`, antes de la fase F. El guion se probó antes con nueve defectos puestos a propósito.
4. **La lectura del diff.** La sesión Mentor leyó el diff de `app/` contra `1005c53` (12 archivos, sin sus docstrings enteros) y no
   halló defectos; el de `tests/` y el archivo de la migración, no: de la migración consta lo que la ronda midió en PostgreSQL. **De
   ADR-0044, no consta que David leyera su texto;** la sesión le señaló sus "Consecuencias" al llevarle el plan.
5. **"Lo que este ítem le pide al cliente"** vale como está. Está, con sus palabras, en el bloque 10 de `docs/para-el-cliente.md`.
6. **El ítem queda cerrado en sus dueños,** con el PR por abrir. El número del PR, el merge, el CI y el CD van en el primer commit
   del ítem siguiente.
