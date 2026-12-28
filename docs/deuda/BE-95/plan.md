# PLAN — BE-95: Dar el detalle de una reserva con su pago, y completar los datos y filtros de las consultas

> Fuente: `docs/deuda/BE-95/verificacion.md` (confirmada; **rige su adenda del 27 dic** sobre las preguntas y la conclusión).
> Base: `15c118f`, rama `item/be-95` (el código es el de `20cb784`, la línea base).
> **Estado: aprobado por David el 28 dic 2026 (10:12), con las enmiendas E1 y E2** (al final). Rehecho ese día con E1; con su aprobación
> David acepta ADR-0042. Qué fases están ejecutadas lo dice `progress.json`. **Las siete fases, en PASS; E3 resuelve los dos opcionales; E4 cierra el ítem.**
> Calibre chico (adenda, D): el plan sale de leer el código. Lo único que se corrió son dos sondas de librerías ("Referencias").
> **"(E1)" marca lo que cambió con la enmienda.** Dentro de un texto que se copia a otro archivo no va la marca: se dice justo antes.

**P1 a P6 están decididas por David desde el 27 dic** (adenda, sección B), y la tabla de abajo no reabre ninguna (E1).

## Resumen para aprobación

Un turista podrá abrir una reserva suya y ver su pago; un admin podrá abrir cualquiera y ver todos sus intentos de pago y su historial de
cambios. El listado del admin gana nombre, apellido, correo, búsqueda por ellos y orden por día del servicio; `GET /reservas/mias`, rango
de fechas, estado y el grupo `all`. **Siete fases, 23 archivos, sin migración ni índices** (E1). La adenda esperaba cinco o seis; son siete
para no pasar de cinco archivos en ninguna. **La foto no obliga a una fase más:** entra en la E, que llega a cinco (E1). **Una parada tuya:
después de la fase F,** contra tu PostgreSQL.
**Riesgo principal:** exponer datos de más: que un turista lea una reserva ajena, o que el detalle traiga pagos o cambios de otra reserva.
**La foto (E1):** la reserva, sus pagos y sus cambios se leen en un solo instante de la base. Un aviso de pago que entre en medio no puede
dar una respuesta mezclada. Cuesta cerrar una transacción y abrir otra en cada detalle, y un módulo de un solo método.
**Tests que cambian (cinco casos; ninguno se borra ni se debilita):** el de contrato de `tests/test_own_reservations.py` (A y B), los dos
de claves exactas y el de contrato de `tests/test_reservation_listing.py` (C), y el inventario de rutas (F).
**No se toca:** `ReservationResponse`, `POST /reservas/`, las rutas de pago, lo que escribe auditoría, ni los tres sitios que construyen
`ReservationService`: el detalle lo lee un servicio nuevo. Ningún commit lleva `!`.

**Ya decidido (E1):** P1 a P6, las consecuencias C1 a C22, el servicio nuevo, la foto y **D3, con historial:** el detalle del admin trae
también las filas de auditoría. **Lo que falta para aprobar:** tu lectura de las líneas de ADR-0042 que cambian, que están nombradas justo
antes de su texto. Con una reserva 31 inventada, un rechazo y después un pago aprobado, la respuesta del admin termina así:

```text
"payments":    [ {"id": 8, "status": "declined", ...}, {"id": 9, "status": "approved", "refund_due": false, ...} ],
"audit_trail": [ Reservation 31 CREATE por 1020304050  ·  PaymentAttempt 8 CREATE por 1020304050  ·  PaymentAttempt 8 UPDATE por system
                 PaymentAttempt 9 CREATE por 1020304050  ·  Reservation 31 UPDATE por system  ·  PaymentAttempt 9 UPDATE por system ]
```

Lo que cuesta el historial (E1): la fase D entera (tres archivos) y una consulta más en cada detalle. Lo que da: quién hizo cada cambio y a
qué hora, sin una búsqueda en `GET /auditoria/` por la reserva y otra por cada pago.

## P1 a P6, decididas: el trade-off de cada una (E1)

| | Decisión y trade-off (E1) | Viene de | Con otra elección habrían cambiado (E1) |
|---|---|---|---|
| **P1** (fija el alcance) | **Turista:** sus pagos aprobados, es decir, el que confirmó y los que quedaron por devolver, marcados con `refund_due`. Ve que su dinero llegó aunque la reserva venciera; a cambio, la aplicación muestra una deuda que no puede pagar hasta BE-71. **Admin:** todos los intentos y la auditoría. Resuelve un reclamo en una pantalla; a cambio, una respuesta más larga y sin página | B2, B3, A8 | Turista, solo el que confirmó: E y F, un filtro. Admin sin auditoría: **sale D**; E, F y G menores. Admin, solo fecha y referencia: además, E y F más chicas, y A8 (3 dic) queda sin cumplir |
| **P2** | **404, igual que un id que no existe.** No revela nada y es lo que ya hace pagar; a cambio, no es el "error de autorización" que dice el ERS | B1 | 403 para las dos: E y F |
| **P3** | **Las dos referencias, y `settled_at` como fecha.** Sirven para buscar aquí y en Wompi; a cambio, dos códigos en pantalla, y la hora es la del registro, no la del banco | B4, C5 | F y G |
| **P4** | **La cédula se queda** junto al nombre y el correo. No rompe el contrato; a cambio, un dato personal más del que pide la HU-10 | A3, C1 | C, F y G, y el commit de C pasaría a llevar `!` |
| **P5** | **La búsqueda mira todas las cuentas:** en la papelera y las que ya no son de turista. Ninguna reserva queda inencontrable; a cambio, un admin ve el correo de alguien que ya no ve en `GET /usuarios/` | B5, C9 | C (y F, si se oculta el nombre) |
| **P6** | **Entran los tres:** el estado y el grupo `all` en `mias`, y el orden por día del servicio del admin. Cierran criterios sin dueño por poco código; a cambio, una fase más (A) | B6, B7 | Sin estado ni `all`: A y B menores. Sin el orden: A y C menores, y el criterio pasa a la fila BE-75 |

## Objetivo y decisiones bloqueadas

Que las consultas de reservas cumplan la HU-09 y la HU-10 (`docs/ERS.md:216-266`), salvo los conteos por paquete (BE-75).

1. Ninguna consulta escribe, vence ni bloquea; todas muestran el estado real, que decide el repositorio (A2).
2. Un turista lee solo lo suyo, y la regla va en la consulta: una reserva ajena sale como inexistente, no como prohibida (B1).
3. El pago se elige por su resultado (`approved`, y `refund_due` dice cuál confirmó), nunca por el último `id` ni por la referencia (C3).
4. De quién es una reserva: la cédula, el nombre, el apellido y el correo; nunca el id de la cuenta ni el teléfono (A3, C7).
5. Qué ve cada rol de la auditoría lo sigue diciendo solo `UserAccessPolicy.roles_visible_in_audit` (C22).
6. `ReservationResponse` y `POST /reservas/` no cambian (A4). Sin migración y sin índices (C17).
7. Las lecturas de cada detalle ven un solo instante de la base: en PostgreSQL, `REPEATABLE READ` y solo lectura, en la sesión de la
   petición y después de cerrar con `commit()` la transacción que abrió el guard. Los listados y las demás rutas no cambian (E1).

## Análisis del redactor

- **Orden.** A pone el vocabulario; B y C lo usan. D es independiente. E necesita D; F necesita C (el detalle del admin hereda su fila) y
  E; G describe lo que queda. Cada fase deja la compuerta en verde.
- **Dos rutas, no una (C13):** `GET /reservas/mias/{reservation_id}`, con `TouristDep`, y `GET /reservas/{reservation_id}`, con el guard de
  admin, declarada la última del router. Declarada antes de `/mias` caen 36 tests (sonda S3).
- **Un servicio nuevo, `ReservationDetailService`.** Solo lee: une reservas, pagos y auditoría, y no necesita `UnitOfWork` ni `Settings`.
  Darle esos repositorios a `ReservationService` cambiaría sus tres sitios de construcción (C16) y daría a quien reserva dependencias que no
  usa. Coste: un módulo más.
- **Los DTO del detalle van en un módulo nuevo, `app/schemas/reservation_detail.py`.** `app/schemas/audit.py:7` ya importa `PageQuery` de
  `reservation.py`: importar `AuditLogResponse` desde `reservation.py` cerraría un ciclo.
- **La auditoría se lee por `AuditService`** (C22), con un método nuevo que pide los roles a la política y los pasa al repositorio, como
  `retrieve_audit_history`. Si esa regla cambia, el detalle la sigue sin tocarse. `get_audit_service` ya entrega la política.
- **El filtro por estado del turista es `ReservationStatus`, no `ReservationStatusFilter` (C10):** son justo los cuatro reales. El otro
  añade `live`, que para un turista ya son `upcoming` y `past`. La condición SQL sí se reutiliza (`_in_status`).
- **El orden del admin es `sort`:** `newest` (por defecto) o `service_day` (C11).
- **Los argumentos nuevos de `ReservationService` llevan valor por defecto,** porque `tests/test_payment_settlement.py:530-543` llama a los
  dos métodos sin ellos. En el repositorio son obligatorios.
- **Ningún commit lleva `!` (C18).** Un parámetro que se ignoraba no era parte del contrato, y ninguno documentado cambia. Es el precedente
  de BE-97 (`fix(schemas): answer 422 to a query value PostgreSQL refuses`) y de la fase B de BE-94.
- **La foto de las lecturas (E1).** Leídas en consultas seguidas, un aviso de pago que entra en medio da una respuesta mezclada; con la
  foto no sale (`medicion-foto.md`, A1, A2 y B1 a B3).
  - **Dónde vive:** `ReadSnapshot`, con un solo método, `begin()`, en `app/repositories/read_snapshot.py`, junto a `UnitOfWork`. Es la capa
    que conoce la sesión y que un servicio puede importar; así el servicio no la recibe suelta. No es un método de `UnitOfWork`, que es de
    quien escribe (ADR-0030): el detalle tendría en la mano un `commit()` y un `rollback()` que no debe usar.
  - **Qué hace:** cierra con `commit()` la transacción que abrió el guard, pide el modo con `session.connection(execution_options=…)` y no
    lee nada. El servicio lo llama antes de su primera lectura. Al final nadie confirma: `get_db` cierra la sesión, y el modo no se queda
    en la conexión (medido, resultado 6). Con `rollback()` caen los tests del detalle del admin: el rol de su cuenta ya no se puede leer
    (B4).
  - **Qué opciones recibe cada dialecto:** una tabla del módulo, por el nombre del dialecto. `postgresql`: `isolation_level` en
    `REPEATABLE READ` y `postgresql_readonly` en `True`. `sqlite`: `isolation_level` en `SERIALIZABLE`, el modo que ya tiene (S3). **No va
    vacía:** con opciones vacías, SQLAlchemy calla la trampa (S5). Un dialecto que no esté en la tabla da `KeyError`, no una respuesta sin
    foto.
  - **Con qué test falla la suite si se pide con la transacción abierta:** `test_every_read_of_a_detail_runs_in_the_snapshot` (fase E). No
    mira el texto del aviso: en cada lectura comprueba que la conexión lleva las opciones de la foto, y con la transacción abierta no las
    lleva (sonda, "Referencias"). También falla si nadie pide la foto o si una lectura va antes. La fase F lo repite por las dos rutas,
    con el guard real.
  - **Las opciones de PostgreSQL, sin un PostgreSQL:** un test fija su contenido y comprueba que el dialecto de asyncpg conoce las dos
    claves y el valor, porque SQLAlchemy no se queja de una opción que no conoce. Que la base las aplica lo muestra la ronda.
  - **Ninguna línea corre solo en PostgreSQL:** los dos dialectos pasan por las mismas, y lo que cambia es la entrada de la tabla.
  - **Lo que la suite no puede ver:** el aviso en medio, porque SQLite corre con una sola conexión. Eso lo prueba `medicion-foto.md`.

## Regla de alcance

**Sí:** lo que nombran las siete fases. **No:** lo que la adenda deja fuera ("Fuera de este ítem"); `AGENTS.md`, `docs/CONTEXT.md`,
`docs/PLAN.md`, `docs/backlog.md` y `docs/ERS.md`. Ningún otro archivo de `app/` ni de `tests/`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

### Fase A — El grupo `all` y el vocabulario (la más pequeña de código)
- **Parada de David: no**
- **Archivos (4):** `app/models/reservation.py`, `app/repositories/reservation_repository.py`, `app/main.py`,
  `tests/test_own_reservations.py`
- **Cambios exactos:**
  - `ReservationGroup` gana `all`, el último: todas las del turista. Los docstrings dejan de decir que cada reserva está en uno solo: lo
    está en uno de los otros cuatro.
  - `_in_group` responde `true()` para `all`. `_group_order` no cambia: ya lo ordena como `past`.
  - `ReservationSort`, junto a `ReservationStatusFilter` y con su forma: `newest` y `service_day`. Nadie lo usa hasta C.
  - `field_dict`: `reservation_id`, "reserva"; `sort`, "orden".
- **Tests (RED primero):** `all` por la ruta trae las siete reservas del fixture `one_of_each`, de la última fecha a la primera y con el
  estado real, y ninguna de otro turista; dos del mismo día, por `id` descendente; dos páginas seguidas no repiten ni saltan; sin `group`
  sigue respondiendo `upcoming`. El test de contrato gana `all` al final de la lista de grupos.
- **Criterio de aceptación:** los casos fallaron antes y pasan después; los otros cuatro grupos responden lo de hoy; compuerta en verde.
- **Fuera de alcance de esta fase:** el rango y el estado (B); usar `ReservationSort` (C).
- **Commit:** `feat(reservations): let a tourist list all their reservations at once`
  ```text
  A tourist had to ask four times to see a whole history, one per group
  (BE-95, HU-09). A fifth group, all, gives it in one listing, latest day
  first; without a group, the upcoming ones still answer.

  - models/reservation: the group, and the two orders the admin's listing
    will take. Nothing uses the orders yet.
  - repositories/reservation_repository: all adds no condition, and keeps
    the order of every group but upcoming.
  - main: the names of reservation_id and sort in a 422.
  ```

### Fase B — `mias` filtra por estado y por día del servicio
- **Parada de David: no**
- **Archivos (5):** `app/schemas/reservation.py`, `app/repositories/reservation_repository.py`, `app/services/reservation_service.py`,
  `app/api/routers/reservation.py`, `tests/test_own_reservations.py`
- **Cambios exactos:**
  - `OwnReservationsQuery` gana `status: ReservationStatus | None`, `date_from: date | None` y `date_to: date | None`, y valida el rango con
    `_check_order`. La ruta los pasa a `own_reservations`, que los recibe por nombre y con `None` por defecto.
  - `list_of_tourist` los combina con el grupo. El estado usa `_in_status`; los dos extremos salen a una función,
    `_served_within(first_day, last_day)`, que `list_matching` también usa en lugar de sus dos `if`.
- **Tests (RED primero),** por la ruta: cada extremo solo y los dos, incluidos; el rango invertido, 422 con `raw_field` `query`; `date_from=x`,
  422; cada estado con `all`, donde una `pending` cuyo plazo terminó sale en `expired` y no en `pending`; `status=live`, 422; estado, rango y
  grupo a la vez; fechas pasadas sin `group`, `[]`; `group=cancelled&status=confirmed`, `[]`; otro turista, `[]` con cualquier filtro. El test
  de contrato gana los tres parámetros, opcionales.
- **Criterio de aceptación:** sin parámetros nuevos, `mias` responde lo mismo que hoy; `tests/test_payment_settlement.py`, sin tocar y en
  verde; compuerta en verde.
- **Fuera de alcance de esta fase:** el listado del admin, salvo compartir `_served_within`.
- **Commit:** `feat(reservations): filter the caller's reservations by status and day`
  ```text
  HU-09 asks a tourist to filter by status and by the day of the service,
  and the route ignored both without a word (BE-95).

  - schemas/reservation: status takes the four real statuses. The admin's
    live is left out: for a tourist it is upcoming and past. A range that
    ends before it starts is a 422.
  - repositories/reservation_repository: the status condition is the one
    the admin's filter uses, so a pending reservation past its window is
    expired in both. Both listings share the condition of the days.

  A status or a date that is not valid was ignored and now answers 422.
  Neither was a parameter of the route, so the contract does not break.
  ```

### Fase C — El admin ve de quién es cada reserva, busca y ordena
- **Parada de David: no**
- **Archivos (5):** los cuatro de `app/` de B y `tests/test_reservation_listing.py`
- **Cambios exactos:**
  - `AdminReservationResponse` gana `first_name`, `last_name` y `email`, los tres `str` y leídos de `user` con `AliasPath`, como `cedula`.
  - `ReservationFilters` gana `search` (150 como máximo y sin carácter nulo, como en `UserDirectoryQuery`) y `sort` (`ReservationSort`,
    `newest` por defecto). El servicio los recibe con `None` y `newest` por defecto.
  - `list_matching` normaliza `search` con `normalize_search_text`; si queda algo, filtra por las cuentas cuyo `User.search_text.contains(…,
    autoescape=True)`, sin mirar `deleted_at` ni el rol. `service_day` ordena por `reservation_date` y después `id`, ascendentes.
- **Tests (RED primero):**
  - Las claves exactas de la fila, con los tres datos nuevos del turista correcto; ni el teléfono ni el id de la cuenta.
  - `search` por fragmento de nombre, de apellido y de correo, sin mayúsculas ni acentos; `%` como texto; una cuenta en la papelera y una
    que pasó a admin; un texto que no es de nadie, `[]`; vacío y solo espacios, todas.
  - `search` de 150 caracteres, 200; de 151 y con el carácter nulo, 422 con `raw_field` `search`. `sort` desconocido, 422.
  - `search` con `cedula`, `status` y un rango a la vez; con la cédula de otro turista, `[]`.
  - Sin `sort`, el orden de hoy; `service_day`, con dos del mismo día, por `id`, y dos páginas seguidas.
  - El test de contrato gana los dos parámetros y pasa a llamarse `test_the_contract_publishes_the_optional_filters_and_live` (ya no son
    cinco); sus aserciones se conservan.
- **Criterio de aceptación:** una petición de hoy responde las mismas filas en el mismo orden, con tres campos más; compuerta en verde.
- **Fuera de alcance de esta fase:** `service_id` sin máximo y `created_to=9999-12-31` (BE-99).
- **Commit:** `feat(reservations): show and search the tourist in the admin listing`
  ```text
  An admin saw a cedula and had to look the person up elsewhere. HU-10
  asks for the name and the email in each row, a search by them, and the
  reservations of a package by the day of the service (BE-95).

  - schemas/reservation: the first name, the last name and the email,
    next to the cedula. The phone is not needed, so it is not shown.
  - repositories/reservation_repository: the search reads the normalized
    text of the accounts (ADR-0039), of every account: a reservation can
    be found when its tourist is in the recycle bin or is now an admin.
  - sort=service_day orders by day and then id. Without it, the newest
    come first, as before.
  ```

### Fase D — Leer los cambios de unos elementos concretos (E1: se queda)
- **Parada de David: no**
- **Archivos (3):** `app/repositories/audit_repository.py`, `app/services/audit_service.py`, `tests/test_audit.py`
- **Cambios exactos:**
  - `AuditRepository.list_of_elements(elements: Mapping[AuditedEntity, Collection[str]], account_roles)`: las filas cuyo tipo y cuyo id
    coinciden **juntos**, por `timestamp` y después `id`, ascendentes, sin página. `account_roles`, sin valor por defecto.
  - La condición de lo que ve cada rol sale de `get_all_audit_logs` a una función del módulo, y las dos lecturas la usan.
  - `AuditService.trail_of(viewer, elements)`: pide los roles a la política y llama al repositorio.
- **Tests (RED primero):**
  - Con filas del mismo id en los cuatro tipos, pedir `Reservation` 31 y `PaymentAttempt` 8 y 9 trae solo esas.
  - Filas de horas distintas guardadas en desorden, y dos de la misma hora: por hora y después por `id`.
  - Un tipo sin ids no trae nada de ese tipo. Un elemento sin filas, lista vacía.
  - La regla no se decide otra vez: `trail_of` de la cuenta de un admin da su fila a un superadmin y nada a otro admin.
- **Criterio de aceptación:** los tests de `GET /auditoria/` pasan sin cambios; compuerta en verde.
- **Fuera de alcance de esta fase:** quién lo usa (E); la ruta de auditoría.
- **Commit:** `feat(audit): read the audit rows of a set of elements in order`
  ```text
  The detail of a reservation will show its changes and those of its
  payments, which are stored under the id of each payment (BE-95).

  - repositories/audit_repository: a row matches by its type and its id
    together, since the id of a reservation can equal that of a package or
    a payment. Oldest first, to read it as a story.
  - services/audit_service: the policy still says what each role sees
    (ADR-0041). Both reads share that condition, so they cannot disagree.
  ```

### Fase E — La foto y el servicio del detalle (E1)
- **Parada de David: no**
- **Archivos (5) (E1):** `app/repositories/read_snapshot.py` (nuevo), `app/repositories/reservation_repository.py`,
  `app/repositories/payment_repository.py`, `app/services/reservation_detail_service.py` (nuevo),
  `tests/test_reservation_detail_service.py` (nuevo)
- **Cambios exactos:**
  - `ReadSnapshot(db)`, con `begin()` y la tabla de opciones por dialecto, como dice el análisis (E1). Su docstring dice la trampa y por qué
    es `commit()` y no `rollback()`.
  - `ReservationRepository.find(reservation_id, now, *, tourist_id: int | None) -> ListedReservation | None`: con su turista, su paquete y el
    estado real, sin bloqueo. Con `tourist_id`, solo si es suya; `None` no limita. Sin valor por defecto, para que nadie lo olvide.
  - `PaymentRepository.list_of_reservation(reservation_id)`: todas sus filas, por `id` ascendente, sin bloqueo.
  - `ReservationDetailService(snapshot, reservation_repo, payment_repo, audit_service)`. Sus dos métodos llaman a `snapshot.begin()` antes
    de leer nada (E1). `own_detail(tourist, reservation_id)` devuelve la reserva y sus pagos `approved`. `platform_detail(viewer,
    reservation_id)` devuelve la reserva, todos sus pagos y `trail_of` de la reserva y de esos pagos. Cada uno, en su `NamedTuple`. Si no
    hay reserva, `NotFoundError(detail="Reserva no encontrada.")`, el texto de `payment_service.py:148`.
- **Tests (RED primero),** sobre la base de la suite:
  - Turista: la suya; la ajena y la que no existe, `NotFoundError` con el mismo texto; una `pending` cuyo plazo terminó, `expired`, y la
    columna sigue `pending`; una `confirmed` sin ninguna fila de pago, lista vacía.
  - Sus pagos: rechazo y aprobación con la misma referencia, solo la aprobada; dos aprobadas, las dos, y `refund_due` dice cuál no confirmó;
    una reserva `expired` con un pago por devolver, ese pago; `pending`, `voided` y `error`, ninguno.
  - Admin: los cinco resultados, por `id`; nunca un pago de otra reserva.
  - Auditoría: una reserva creada, rechazada y pagada por los servicios reales da las seis filas del ejemplo del resumen, en orden y con su
    autor. No trae las de otra reserva, las de los pagos de otra, ni las de un paquete o una cuenta con el mismo id.
  - No escribe: ni fila de auditoría nueva ni cambio en la reserva. Y ninguna lectura lleva `FOR UPDATE` (`sent_to_postgresql`).
  - La foto (E1), `test_every_read_of_a_detail_runs_in_the_snapshot`, en los dos métodos: con la transacción abierta por una lectura
    anterior, como la deja el guard, todas las lecturas del detalle corren sobre una conexión que lleva las opciones de la foto.
  - Las opciones de PostgreSQL (E1): exactamente las dos del análisis, y conocidas por el dialecto de asyncpg.
- **Criterio de aceptación:** `with_for_update` sigue en dos sitios (comando 5); `read_snapshot.py`, con cobertura del 100 % (E1); compuerta
  en verde.
- **Fuera de alcance de esta fase:** las rutas y los DTO (F); `UnitOfWork` y `app/db/database.py`, que no cambian (E1).
- **Commit:** `feat(reservations): read one reservation with its payments`
  ```text
  No query read one reservation: the only read by id locks the row to pay
  it (BE-95, HU-09 and HU-10).

  - repositories/read_snapshot: every read of a detail sees one instant
    of the database, so a payment notice that lands between two of them
    cannot mix the before and the after. It ends the transaction the
    guard opened before it asks for the mode: with one open, SQLAlchemy
    ignores the request and only warns.
  - repositories/reservation_repository: the tourist goes in the query,
    so another tourist's reservation is not found, like one that does not
    exist. It takes no lock.
  - repositories/payment_repository: every payment row of a reservation.
  - services/reservation_detail_service: a tourist gets the approved
    payments, the one that confirmed and those to refund; an admin, every
    attempt and the audit rows. It is apart from ReservationService
    because it only reads: no unit of work and no settings.

  No route uses it yet.
  ```

### Fase F — Las dos rutas del detalle
- **Parada de David: sí** (qué muestra la ronda, abajo)
- **Archivos (5):** `app/schemas/reservation_detail.py` (nuevo), `app/api/dependencies.py`, `app/api/routers/reservation.py`,
  `tests/test_route_guards.py`, `tests/test_reservation_detail.py` (nuevo)
- **Cambios exactos:**
  - `OwnPaymentResponse`: `reference`, `gateway_transaction_id`, `settled_at` y `refund_due`. `AdminPaymentResponse(OwnPaymentResponse)`
    añade `id`, `status`, `amount`, `payment_method` y `created_at`. Admiten `null` los tres cuya columna lo admite:
    `gateway_transaction_id`, `settled_at` y `payment_method`.
  - `OwnReservationDetailResponse(OwnReservationResponse)` añade `payments`. `AdminReservationDetailResponse(AdminReservationResponse)`
    añade `payments` y `audit_trail: list[AuditLogResponse]`. Las listas son obligatorias, sin valor por defecto: olvidarlas no puede
    parecer "sin pagos". El router las une a la fila que arma `_shown` con `model_construct`.
  - `get_reservation_detail_service`: la foto y los dos repositorios sobre `get_db`, la misma sesión con la que el guard leyó la cuenta, y
    `Depends(get_audit_service)` (E1).
  - Las dos rutas del análisis, `get_own_reservation` y `get_reservation`. El id es `Annotated[int, Path(gt=0, le=2**31 - 1)]`, y solo en
    ellas.
  - En el inventario: `GET /reservas/mias/{reservation_id}`, `"tourist"` y 404 en `_TOURIST_PAST_TOURIST_GUARD`; `GET
    /reservas/{reservation_id}`, `"admin"`.
- **Tests (RED primero),** por la ruta:
  - Las claves exactas de las dos respuestas, de cada pago y de cada fila de auditoría. La del turista no lleva cédula, pagos rechazados ni
    `audit_trail`; la del admin no lleva teléfono ni el id de la cuenta.
  - Ajena e inexistente: 404 y el mismo cuerpo. Un admin con un id que no existe, 404.
  - En las dos rutas, 0, -1, 2**31, 2**63 y `una`: 422 con `raw_field` `reservation_id`. Con 2**31 - 1, 404.
  - Reservar, un rechazo y una aprobación por el webhook, y leer las dos rutas: el turista ve un pago; el admin, dos, y las seis filas.
  - Una reserva `expired` con un pago por devolver: 200, `expired` y ese pago con `refund_due` en `true`.
  - Una cuenta que pasó de turista a admin: 403 en la del turista. El 401 y los demás 403 los da el inventario.
  - La foto, con el guard real (E1): en las dos rutas, después de leer la cuenta, todas las lecturas llevan las opciones de la foto; en
    `GET /reservas/mias` y `GET /reservas/`, ninguna.
- **Criterio de aceptación:** los tests de `/mias` y de `/por-estado` pasan sin tocarlos; `AuditService(` sigue en 5 sitios de `app/`;
  1780 tests o más y 99,50 % o más; compuerta en verde; y la ronda de David muestra lo de abajo.
- **Fuera de alcance de esta fase:** el id de `POST /reservas/{reservation_id}/pagos` (BE-99); los documentos (G).
- **Commit:** `feat(reservations): serve the detail of a reservation with its payments`
  ```text
  HU-09 and HU-10 ask for the detail of a reservation with the date and
  the reference of its payment, and no route gave it (BE-95, ADR-0042).

  - routers/reservation: two routes, one per guard (ADR-0012). The
    admin's is declared last: before /mias it would take its requests.
    The id is bounded to its column, so a huge one is a 422.
  - schemas/reservation_detail: a module of its own, because the audit
    schemas already import the reservation ones. The lists have no
    default, so a route that forgets them cannot look like "no payments".
  - api/dependencies: the service gets the audit service that carries the
    policy, and its snapshot wraps the session the guard read with.
  - tests/test_route_guards: both routes, with their guards.

  Another tourist's reservation answers 404, with the body of one that
  does not exist.
  ```

### Fase G — Los documentos dicen lo que la API hace
- **Parada de David: no**
- **Archivos (4) (E1):** `docs/adr/0042-el-detalle-de-una-reserva-lleva-sus-pagos-y-las-consultas-ganan-filtros.md` (nuevo),
  `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md`, `README.md`, `README.es.md`
- **Cambios exactos:** ADR-0042, con el texto de abajo tal cual, que ya trae su fecha (E1). En ADR-0031, solo su línea de estado: se le
  añade el texto literal de E1, punto 6, con "Superado parcialmente por ADR-0042" sin partir entre dos líneas (E1). En los README, las
  líneas de "Texto de los README".
- **Tests:** ninguno; la comprueba el comando 9.
- **Criterio de aceptación:** los textos son los de este plan; "Verificación final" completa; compuerta en verde.
- **Fuera de alcance de esta fase:** `AGENTS.md` (residual 1); `docs/ERS.md`.
- **Commit:** `docs(reservations): record the reservation detail in ADR-0042`
  ```text
  ADR-0042 owns what each reader sees of a reservation and its payments,
  and the new filters. It replaces two points of ADR-0031 in part: the
  groups of a tourist and the listing of an admin, and the status line of
  ADR-0031 says so. It also declares where the answer differs from the
  letter of HU-09.

  Both READMEs list the two routes and the new parameters.
  ```

## Lo que tiene que mostrar la ronda (después de la auditoría de F y antes de G)

Solo `GET`, `SELECT` y `SHOW` (E1), contra el PostgreSQL local de David. El guion lo escribe la sesión Mentor. Lo esperado se calcula
aparte, sobre las tablas. **Cualquier diferencia la detiene.**

1. **Lo que PostgreSQL rechaza:** 2**31 y 2**63 en las dos rutas del detalle, y el carácter nulo en `search`: 422 y no 500.
2. **La búsqueda:** sin mayúsculas ni acentos, por fragmento, sobre las cuentas que ya hay.
3. **`mias`:** los dos extremos del rango, y `all`. **El listado del admin:** `sort=service_day`. Los dos órdenes, página a página, sin
   repetir ni saltar.
4. **Los pagos:** de cada reserva con varias filas, el turista ve las aprobadas y el admin todas.
5. **La auditoría:** las filas de cada detalle son las que da `GET /auditoria/` por cada tipo e id, en orden inverso.
6. **La foto (E1):** en los dos detalles, la transacción en la que corren las lecturas dice `repeatable read` en `SHOW
   transaction_isolation` y `on` en `SHOW transaction_read_only`. En `GET /reservas/mias` y `GET /reservas/`, `read committed` y `off`. La
   prueba con un aviso en medio es la de `medicion-foto.md` y no se repite sobre esta base.

Antes, el guion cuenta las filas de auditoría con `timestamp` vacío: una daría 500 por `(backlog BE-30)`. La constancia, `ronda-postgres.md`,
se escribe y se commitea en esta parada: con el árbol sucio, el ejecutor de G se detiene.

## Texto de ADR-0042

**Lo que cambia con E1, para que David lea solo eso:** la fecha de "Estado"; "Propuesta"; en "Origen", la relación con ADR-0030; el punto 10
de la decisión; en las consecuencias, las dos que empiezan por "El detalle no puede escribir" y "El modo se pide" (sale la de las consultas
seguidas) y la que nombra `ReadSnapshot`; las alternativas 5, 7, 8 y 9; y `medicion-foto.md` en la evidencia. Lo demás es lo que ya leyó. **Con E2,** en "Origen", lo que el texto dice de ADR-0030.

```markdown
# ADR-0042 — El detalle de una reserva lleva sus pagos, y las consultas de reservas ganan datos y filtros

- **Estado:** aceptado (David, 28 dic 2026, al aprobar el plan de BE-95)
- **Propuesta:** Claude, `plan-redactor` (27 dic 2026; enmendada el 28 dic), sobre las decisiones de David del 27 dic (la
  adenda de la verificación de BE-95) y del 28 dic (la enmienda E1 del plan)
- **Ubicación en el repo:**
  `docs/adr/0042-el-detalle-de-una-reserva-lleva-sus-pagos-y-las-consultas-ganan-filtros.md`
- **Supersede parcialmente:** ADR-0031, en dos puntos:
  1. punto 4, "Cuatro grupos, y cada reserva en uno solo": hay un quinto, `all`, que las trae todas (punto 6);
  2. punto 5, "Cinco filtros opcionales", "De la más nueva a la más antigua, por id" y lo que cada fila dice del turista:
     hay un sexto filtro, un orden que se elige y tres datos más (puntos 7 y 8).

  El resto sigue vigente, y su punto 1 (ninguna consulta escribe) y su punto 2 (el estado real) valen también para el
  detalle.
- **Origen:** backlog BE-95, y la mitad de consulta de BE-77; HU-09 y HU-10 (`docs/ERS.md`). Relación: ADR-0012 (un guard
  por rol), ADR-0029 (los códigos), ADR-0030 (la unidad de trabajo de quien escribe, junto a la que vive la foto), ADR-0034 y ADR-0036 (los pagos y sus filas), ADR-0039
  (la búsqueda) y ADR-0041 (qué ve cada quien de la auditoría).

## Contexto

Ninguna ruta daba una sola reserva, y ninguna consulta decía nada de su pago. Un turista con la reserva vencida y el pago
aprobado veía "vencida", sin saber que su dinero había llegado. El listado del admin mostraba una cédula, sin nombre ni
correo. Una reserva puede tener varias filas de pago, y ni la primera ni la última es siempre la que la confirmó.

## Decisión

1. **Dos rutas, una por guard:** `GET /reservas/mias/{reservation_id}` para su turista y `GET /reservas/{reservation_id}`
   para un admin o un superadmin. Llevan lo que lleva su listado, y los pagos en `payments`.
2. **Una reserva ajena responde 404, con el mismo cuerpo que una que no existe.** La consulta solo busca entre las del
   turista que pregunta.
3. **El turista ve sus pagos aprobados:** el que confirmó la reserva (`refund_due` en falso; hay uno como máximo) y los que
   quedaron por devolver (`refund_due` en verdadero). No ve los rechazados, los anulados, los fallidos ni el que espera
   resultado.
4. **Un admin ve todas las filas de pago, por `id`, y en `audit_trail` las filas de auditoría de la reserva y de cada uno de
   sus pagos,** de la más antigua a la más nueva y sin página. Entre las filas con la misma `reference`, la de menor `id` es
   el intento que empezó la aplicación, y las demás, transacciones posteriores (ADR-0036). Cada fila de auditoría se busca
   por su tipo y su id juntos, y qué ve cada rol lo sigue diciendo la política de ADR-0041.
5. **De cada pago se dan las dos referencias,** `reference` (la de la aplicación) y `gateway_transaction_id` (la de la
   pasarela), **y su fecha es `settled_at`,** la hora en que la aplicación registró el resultado, en UTC.
6. **`GET /reservas/mias` gana `status`** (los cuatro estados reales), **`date_from` y `date_to`** (el día del servicio, los
   dos incluidos) **y el grupo `all`,** que ordena como `past`. Todo se combina, y sin `group` sigue rigiendo `upcoming`.
7. **Cada fila del admin lleva `first_name`, `last_name` y `email`,** junto a la cédula y `tourist_deleted_at`, también si la
   cuenta ya no es de turista. No lleva el teléfono ni el id de la cuenta.
8. **`GET /reservas/` gana `search`,** un fragmento del nombre, del apellido o del correo con la regla de ADR-0039, sobre
   todas las cuentas, en la papelera o no y con cualquier rol; **y `sort`:** `newest`, el de siempre, o `service_day`, por
   día del servicio y después `id`, ascendentes.
9. **Son 422** un id de la ruta menor que 1 o mayor que 2**31 - 1, un rango invertido, un estado o un orden desconocidos y un
   `search` con el carácter nulo o de más de 150 caracteres. Un `search` en blanco no filtra.
10. **Las lecturas de cada detalle ven un solo instante de la base,** para que un aviso de pago que entre en medio no dé una
    respuesta mezclada. En PostgreSQL corren en una transacción `REPEATABLE READ` y de solo lectura, en la sesión de la
    petición: el detalle cierra la transacción que abrió el guard al leer la cuenta, pide el modo y después lee. La cierra con
    `commit()` y no con `rollback()`, que dejaría ilegible esa cuenta. Los listados y las demás rutas no cambian.

## Consecuencias

- **Aditivo:** ningún campo desaparece y ninguna petición documentada cambia de respuesta. Un parámetro que se ignoraba sin
  aviso, como `status` en `mias`, ahora se valida.
- **No es la letra de la HU-09 en dos frases,** que quedan por refinar en la historia: pide "un error de autorización" para
  la reserva ajena, y aquí es 404, que cumple el resto de la frase ("sin revelar si la reserva existe"); y pide el historial
  "de la reserva más reciente a la más antigua", y `upcoming` va de la más cercana a la más lejana (ADR-0031, punto 4).
- **La aplicación muestra un pago por devolver que todavía no puede devolver** (backlog BE-71).
- **Un admin puede ver el correo de una cuenta que ya no sale en su listado de cuentas,** si esa persona reservó siendo
  turista. Y quien dejó de ser turista recibe 403 en las rutas de turista, también para sus reservas de antes.
- **El detalle no puede escribir:** dentro de esa transacción, la base rechaza cualquier escritura.
- **El modo se pide siempre con la transacción cerrada.** Con una abierta, SQLAlchemy lo ignora y solo emite un aviso, y la
  respuesta puede volver a salir mezclada: un test falla si eso ocurre. El modo se elige por base: en SQLite, la de la suite,
  es `SERIALIZABLE`, el que ya tiene.
- Hay un servicio que solo lee, `ReservationDetailService`; la pieza que toma la foto, `ReadSnapshot`
  (`app/repositories/read_snapshot.py`), junto a `UnitOfWork`; y un módulo de DTO, `app/schemas/reservation_detail.py`.
- Sin migración y sin índices nuevos (ADR-0031, punto 11).

## Alternativas consideradas

1. **403 para la reserva ajena.** No elegida: o revela que existe, o hay que responder 403 también a un id que no existe.
2. **Al turista, solo el pago que confirmó.** No elegida: quien pagó tarde vería "vencida" y nada de su dinero.
3. **Solo una de las dos referencias.** No elegida: con una se busca en la aplicación, y con la otra, en la pasarela.
4. **Ocultar a un admin el nombre y el correo de quien ya no es turista.** No elegida: son los datos de quien reservó, y ya
   ve su cédula.
5. **La auditoría fuera del detalle, en `GET /auditoria/`.** Era la recomendación de la sesión Mentor: esas filas casi solo
   repiten lo que ya dicen el estado y los pagos. No elegida por David: las filas se guardan bajo el id de cada elemento, así que
   ver allá el historial entero de una reserva pide una búsqueda por la reserva y otra por cada pago; con todo en una respuesta,
   la pantalla muestra unas pocas y despliega el resto sin otra llamada.
6. **El orden por día del servicio, en BE-75.** No elegida: es un parámetro de este mismo listado.
7. **Leer sin foto y declarar que una respuesta puede salir mezclada.** Era la recomendación de la sesión Mentor: la lectura
   siguiente ya es coherente. No elegida por David: ese caso se cubre antes de contestar.
8. **Comprobar la respuesta y volver a leer si es incoherente.** No elegida: no ve un caso mezclado (la reserva y el pago
   `pending`, y la auditoría con la reserva ya confirmada), y toma por incoherente uno correcto (una reserva `pending` con un
   pago `approved` que quedó por devolver; ADR-0036, punto 8).
9. **La foto en una segunda sesión.** Funciona, medido. No elegida: gasta dos conexiones por petición.

## Evidencia

- `docs/deuda/BE-95/verificacion.md`: los parámetros ignorados, las reservas con varias filas de pago y lo que rompe el orden
  de las rutas, medidos en SQLite.
- `docs/deuda/BE-95/medicion-foto.md`: la respuesta mezclada, provocada contra un PostgreSQL 16 sin la foto, y que con ella no
  sale; la petición del modo que se ignora, el `rollback()` y la escritura rechazada.
- `docs/deuda/BE-95/ronda-postgres.md`: las consultas contra el PostgreSQL local de David.
```

## Texto de los README

En `README.md`, `:332` y `:333` se reemplazan por las líneas 1 a 3, la 4 va después de `:334`, y en `:336` ``each tourist's `cedula` and
`tourist_deleted_at` `` pasa a ``each tourist's `cedula`, `first_name`, `last_name`, `email` and `tourist_deleted_at` ``.

```markdown
* **`GET /reservas/mias?group=all&status=confirmed&date_from=2027-01-01&date_to=2027-01-31`**: The caller's own reservations (Tourists Only), with optional parameters that combine: `group`, `status` (`pending`, `confirmed`, `cancelled` or `expired`) and the day of the service (`date_from`, `date_to`, both included). Groups: `upcoming` (the default) and `past` are the live ones by their day in Colombia; `cancelled` and `expired` the ones that did not happen; `all`, every one, latest day first.
* **`GET /reservas/mias/{reservation_id}`**: One of the caller's own reservations (Tourists Only): the fields of the listing and `payments`, with the payment that confirmed it and any approved one that waits to be refunded (`refund_due`). Each has `settled_at`, `reference` (the app's) and `gateway_transaction_id` (the gateway's). Another tourist's reservation answers 404, as one that does not exist (ADR-0042).
* **`GET /reservas/?search=ana&status=live&date_from=2027-01-01&date_to=2027-01-31&sort=service_day`**: The platform's reservations, with six optional filters that combine: `search` (part of the tourist's name or email, whatever its case and accents), `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` or `live`), the day of the service (`date_from`, `date_to`) and the day of creation (`created_from`, `created_to`) (Admins/Superadmins Only). `sort` is `newest` (the default) or `service_day`. A filter not in use is not sent: an empty one answers 422, an empty `cedula`, `[]`, and a blank `search` filters nothing.
* **`GET /reservas/{reservation_id}`**: Any reservation (Admins/Superadmins Only): the fields of the listing; `payments`, every attempt, also the declined ones, by `id`; and `audit_trail`, its changes and those of its payments, oldest first (ADR-0042).
```

En `README.es.md`, `:329` y `:330` se reemplazan por las líneas 1 a 3, la 4 va después de `:331`, y en `:333` ``la `cedula` de cada turista
y `tourist_deleted_at` `` pasa a ``la `cedula`, `first_name`, `last_name` y `email` de cada turista, y `tourist_deleted_at` ``.

```markdown
* **`GET /reservas/mias?group=all&status=confirmed&date_from=2027-01-01&date_to=2027-01-31`**: Las reservas de quien llama (Solo Turistas), con parámetros opcionales que se combinan: `group`, `status` (`pending`, `confirmed`, `cancelled` o `expired`) y el día del servicio (`date_from`, `date_to`, los dos incluidos). Los grupos: `upcoming` (el valor por defecto) y `past` son las vivas según su día en Colombia; `cancelled` y `expired`, las que no ocurrieron; `all`, todas, de la última fecha a la primera.
* **`GET /reservas/mias/{reservation_id}`**: Una reserva de quien llama (Solo Turistas): los campos del listado y `payments`, con el pago que la confirmó y los aprobados que quedaron por devolver (`refund_due`). Cada uno lleva `settled_at`, `reference` (la de la aplicación) y `gateway_transaction_id` (la de la pasarela). La reserva de otro turista responde 404, como una que no existe (ADR-0042).
* **`GET /reservas/?search=ana&status=live&date_from=2027-01-01&date_to=2027-01-31&sort=service_day`**: Las reservas de la plataforma, con seis filtros opcionales que se combinan: `search` (parte del nombre o del correo del turista, sin importar mayúsculas ni acentos), `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` o `live`), el día del servicio (`date_from`, `date_to`) y el día de creación (`created_from`, `created_to`) (Solo Admins/Superadmins). `sort` es `newest` (el valor por defecto) o `service_day`. Un filtro que no se usa no se envía: vacío responde 422; `cedula` vacía, `[]`; y `search` en blanco no filtra.
* **`GET /reservas/{reservation_id}`**: Cualquier reserva (Solo Admins/Superadmins): los campos del listado; `payments`, todos los intentos, también los rechazados, por `id`; y `audit_trail`, sus cambios y los de sus pagos, del más antiguo al más nuevo (ADR-0042).
```

## Lo que este ítem le pide al cliente

Rige cuando el PR de BE-95 esté en `develop`. Ningún campo desaparece.

- **`GET /reservas/mias/{id}` (turista):** la fila de `mias` y `payments: [{reference, gateway_transaction_id, settled_at, refund_due}]`.
  `refund_due` en `false` es el pago que confirmó; en `true`, dinero por devolver, también con la reserva `expired`. `payments` puede venir
  vacía, incluso en una `confirmed`.
- **`GET /reservas/{id}` (admin):** la fila del listado; `payments`, donde cada uno lleva además `id`, `status`, `amount`, `payment_method` y
  `created_at`; y `audit_trail`, con la forma de `GET /auditoria/`. El `entity_id` de una fila de `PaymentAttempt` es el `id` de su pago.
- **Códigos:** 404 para la ajena y la que no existe, sin distinguirlas; 403 con otro rol; 422 si el id no es un entero de 1 a 2147483647.
- **Listado del admin:** `first_name`, `last_name` y `email` en cada fila; `search` (150 caracteres como máximo) y `sort`.
- **`mias`:** `status`, `date_from`, `date_to` y `group=all`. **Para buscar por fecha en todo el historial se envía `group=all`:** sin
  `group` rige `upcoming`, y unas fechas pasadas dan `[]`.
- **Un parámetro mal formado que antes se ignoraba ahora es 422,** con `{"detalle": [{"raw_field", "message"}]}`.

## Verificación final

En la raíz, con Git Bash, tras la fase G. Los números cuentan el texto que este plan dicta. Entre paréntesis, lo que dan hoy.

```bash
# 1. Rutas con el id de una reserva → 3, y la última es "/{reservation_id}" (hoy 1)
grep -nE '^(@router\.get\(|    )"[^"]*\{reservation_id\}' app/api/routers/reservation.py
# 2. Lecturas de pagos → 3, todas en payment_repository.py (hoy 2)
grep -rnE "select\(PaymentAttempt\)" app --include=*.py
# 3. Datos del pago en el detalle → 3 líneas (hoy no existe el archivo). Datos del turista en la fila → 3 líneas (hoy 0)
grep -nE "^    (settled_at|gateway_transaction_id|payment_method):" app/schemas/reservation_detail.py
grep -nE '"(first_name|last_name|email)"' app/schemas/reservation.py
# 4. La búsqueda → 1 línea (hoy 0). El rango del turista → 2 (hoy 0)
grep -n "User.search_text.contains" app/repositories/reservation_repository.py
sed -n '/^class OwnReservationsQuery/,/^class OwnReservationResponse/p' app/schemas/reservation.py | grep -cE "^    date_(from|to):"
# 5. Ningún bloqueo nuevo → 2 líneas (hoy 2)
grep -rn "with_for_update" app --include=*.py
# 6. Los que construyen, como estaban → 3 y 5 (hoy 3 y 5). La regla de la auditoría → 3 líneas: la política y dos usos (hoy 2)
grep -rnE "\bReservationService\(" app tests --include=*.py | wc -l
grep -rn "AuditService(" app --include=*.py | wc -l
grep -rn "roles_visible_in_audit(" app --include=*.py
# 7. Lo que no se toca → sin salida (E1: también la sesión y UnitOfWork)
git diff --name-only 15c118f HEAD -- alembic app/cli app/adapters app/core app/db app/repositories/unit_of_work.py app/models/payment.py app/models/audit.py app/models/user.py app/schemas/payment.py app/schemas/audit.py app/services/payment_service.py app/services/user_access_policy.py app/services/reservation_expiry.py app/api/routers/audit.py app/api/routers/payment.py tests/conftest.py tests/test_unit_of_work.py tests/test_reservation_service.py tests/test_reservations.py tests/test_payment_settlement.py pyproject.toml constraints.txt docs/ERS.md
# 8. Ningún commit rompe el contrato → sin salida
git log --format=%s 15c118f..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 9. Los documentos → 2 y 2; el archivo; y 1, la línea de estado de ADR-0031 (hoy 0) (E1)
grep -c "ADR-0042" README.md README.es.md
ls docs/adr/0042-*.md
grep -c "Superado parcialmente por ADR-0042" docs/adr/0031-*.md
# 10. Los archivos del ítem → 23 (E1)
git diff --name-only 15c118f HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 11. La foto (E1) → 1, en dependencies.py; 2, los modos de los dos dialectos; y 1 línea, un commit() (hoy, nada en los tres)
grep -rn "ReadSnapshot(" app --include=*.py
grep -rhoE '"(REPEATABLE READ|SERIALIZABLE)"' app --include=*.py | wc -l
grep -nE "await self\.\w+\.(commit|rollback)\(\)" app/repositories/read_snapshot.py
# 12. Compuerta → código 0; 1780 tests o más; cobertura de 99,50 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

1. **`AGENTS.md` §3** (David lo lee; lo coloca la sesión Mentor). Al final de la viñeta "Consultas de reservas (ADR-0031)":
   > El detalle son dos rutas (ADR-0042): `GET /reservas/mias/{reservation_id}`, donde una reserva ajena es 404, igual que una que no existe,
   > y `GET /reservas/{reservation_id}`, para un admin, que se declara la última del router. El turista ve sus pagos `approved` (`refund_due`
   > dice cuáles se deben); el admin, todos, y las filas de auditoría de la reserva y de sus pagos, que lee con `AuditService.trail_of`,
   > nunca por el id sin su tipo. El pago que confirmó se elige por `approved` y sin `refund_due`, no por el último `id`. La fila del admin
   > lleva además el nombre, el apellido y el correo, nunca el teléfono. Las lecturas de cada detalle ven un solo instante de la base:
   > `ReadSnapshot.begin()` (`app/repositories/read_snapshot.py`) va antes de la primera, cierra con `commit()` la transacción que abrió
   > el guard y pide el modo; pedido con la transacción abierta, SQLAlchemy lo ignora y solo emite un aviso.

   La última frase, desde "Las lecturas de cada detalle", es de E1 (E1).
2. **Dos frases de la HU-09 no dicen lo que la API hace por decisión de David** (E1): "un error de autorización" para una reserva ajena, que
   es 404 (`docs/ERS.md:230-231`), y el historial "de la más reciente a la más antigua" (`:227`), cuando `upcoming` va de la más cercana a
   la más lejana. No reciben fila: van a la lista de frases del ERS que David revisa y que no bloquean. ADR-0042 las declara.
3. **El id fuera de rango en `POST /reservas/{id}/pagos`,** y la falta de descripción de los parámetros en `/docs`, que este ítem aumenta en
   cinco de consulta y dos de ruta. Ya son `(backlog BE-99)`.
4. **La hora y el monto de la pasarela,** que no se guardan, y el listado de los pagos por devolver. `(backlog BE-77)`.
5. **`audit_logs.timestamp` admite `NULL`** y `AuditLogResponse` no: una fila así daría 500 en el detalle de su reserva. `(backlog BE-30)`.
6. **Sin objeto (E1):** P6 está decidida y entra entera.

## Referencias

**Context7 no se consultó:** su servidor no conectó en esta sesión (tiempo agotado a los 30 s). Por eso no hay enlaces. En su lugar se
corrió una sonda corta fuera del repositorio, con el Python del `venv/` y las versiones de `constraints.txt`:

- FastAPI 0.135.1 · `Path(gt=0, le=2**31 - 1)`: 0, -1, 2**31 y 2**63 dan 422, y el guard responde 403 antes que ese 422.
- Pydantic 2.12.5 · `model_construct` sobre una fila ya validada: conserva el campo con `AliasPath`, y la lista sale obligatoria en OpenAPI.
- SQLAlchemy 2.0.48 · `true()` dentro de `where` no añade condición; `in_` con una lista vacía no trae nada.

**Para la foto (E1),** el 28 dic: Context7 tampoco conectó. Otra sonda corta fuera del repositorio, y el código de la librería instalada:

- SQLAlchemy 2.0.48 · `AsyncSession.connection(execution_options=…)`: después de `commit()`, `get_execution_options()` de la conexión de la
  sesión trae `isolation_level` en cada lectura; con la transacción abierta no lo trae en ninguna, y sale el aviso. La sesión siguiente nace
  sin él. El dialecto de asyncpg acepta `REPEATABLE READ` y conoce `postgresql_readonly`.
- PostgreSQL · lo que hacen esas opciones en la base: `docs/deuda/BE-95/medicion-foto.md`.

## Enmiendas aprobadas

Cada una rige sobre el cuerpo del plan donde digan cosas distintas.

### E1 — Decisiones de David sobre el plan, la foto de las lecturas y la vuelta al planificador (28 dic 2026, de 09:28 a 09:50; escrita por la sesión Mentor a las 09:52)

**Vuelve al planificador:** rehace lo que dependa de los puntos 4 a 8 (el análisis, las fases E, F y G, "Lo que tiene que mostrar la
ronda", el texto de ADR-0042, la "Verificación final", los "Residuales", la cabecera y `progress.json`). Lo demás del cuerpo queda como
está, y esta sección no se borra. Los cambios del cuerpo se marcan "(E1)".

1. **P1 a P6 estaban decididas desde el 27 dic** (adenda, sección B). La tabla "Propuestas para P1 a P6" no reabre ninguna: queda como
   constancia del trade-off de cada una, sin "pendientes de tu aprobación" en su título. El párrafo "Un choque entre las fuentes" pasa
   a decir solo eso.
2. **D3, confirmada: con historial.** Literal (09:28): "ok, sobre d3, la respuesta es con historial, que el admin vea todo lo que hace
   sentido que deba ver." La fase D se queda.
3. **Un servicio nuevo que solo lee: aceptado.** Literal (09:30): "ok, vamos cons ervicio nuevo".
4. **Las lecturas de cada detalle ven un solo instante de la base ("una sola foto").** Contra la recomendación de la sesión Mentor, que
   era la del plan: aceptar la respuesta mezclada y declararla. Literal (09:33): "ok, nos vamos con una sola foto; la idea es que antes
   de contestar se cubran esos caso de que el pago diga aproved y la reserva pending." David propuso después (09:47) comprobar la
   respuesta y repetir la lectura si era incoherente; la sesión le mostró un caso medido que esa comprobación no ve (reserva `pending`,
   pago `pending` y la auditoría con la reserva ya confirmada) y uno correcto que tomaría por incoherente (una reserva `pending` con
   un pago `approved` que quedó por devolver, ADR-0036, punto 8), y David mantuvo la foto (09:50): "vamos con la foto, no me la
   vuelvas a preguntar cuando haya plan". **El "Riesgo aceptado" del análisis y la consecuencia "se leen en consultas seguidas" de
   ADR-0042 dejan de valer.** Lo medido está en `docs/deuda/BE-95/medicion-foto.md`. Qué exige:
   - **(a) En PostgreSQL, una transacción `REPEATABLE READ` y de solo lectura** para las lecturas de cada detalle, el del turista y el
     del admin. Los listados y las demás rutas no cambian.
   - **(b) En la sesión de la petición,** no en una segunda sesión ni en otra conexión. David delegó esta elección en la sesión Mentor
     (09:50): "te lo  delego a ti que elijas donde hace sentido poner esa foto". El detalle cierra la transacción que el guard abrió al
     leer la cuenta, pide el modo con `session.connection(execution_options=…)` y después lee. Por qué: una conexión por petición, como
     hoy, y ninguna fábrica de sesiones nueva que la suite tenga que reemplazar.
   - **(c) Se cierra con `commit()`, no con `rollback()`:** el `rollback` expira la cuenta que el guard cargó, y leer su rol después
     falla con `MissingGreenlet` (medido, B4). No hay nada que guardar: el detalle no escribe.
   - **(d) La trampa, cubierta por un test:** si el modo se pide con la transacción abierta, SQLAlchemy lo ignora y solo emite un aviso
     (medido, C1), y la respuesta vuelve a salir mezclada. La suite tiene que fallar si eso ocurre. En SQLite ese aviso aparece cuando
     las opciones no van vacías (S4) y no aparece cuando van vacías (S5).
   - **(e) El modo se elige por dialecto:** las opciones de PostgreSQL fallan en SQLite con `ArgumentError` (S1). `SERIALIZABLE` es el
     modo que SQLite ya tiene, y pasa (S3). Di qué opciones recibe cada dialecto, cómo comprueba la suite las de PostgreSQL sin un
     PostgreSQL, y si queda alguna línea que solo corre allí: la cobertura no baja de 99,50 %.
   - **(f) Dónde vive y cómo se llama es tuyo** (junto a `UnitOfWork`, o donde el contrato de capas lo deje): di por qué. Los servicios
     no importan FastAPI ni reciben la sesión suelta.
   - **(g) La ronda gana una comprobación:** en el PostgreSQL de David, las lecturas de cada detalle corren en `repeatable read` y en
     solo lectura. La ronda solo lee: la prueba con un aviso en medio es la de `medicion-foto.md`, y no se repite sobre su base.
   - **(h) ADR-0042:** un punto nuevo de la decisión, con (a) a (c); fuera, la consecuencia de las consultas seguidas; dentro, que el
     detalle no puede escribir porque la base lo rechaza; tres alternativas más, no elegidas (aceptar y declarar, que era la
     recomendación de la sesión Mentor; comprobar y repetir, con los dos casos de arriba; y una segunda sesión, que gasta dos
     conexiones por petición); y `medicion-foto.md` en su evidencia.
   - **(i) El texto para `AGENTS.md` §3** (residual 1) gana una frase con la regla y su trampa.
5. **Las dos frases de la HU-09 no reciben fila:** van a la lista de frases del ERS que David revisa y que no bloquean, la de su
   decisión del 24 dic. El residual 2 deja de proponer la fila BE-100, y el residual 6 deja de nombrarla. ADR-0042 las sigue
   declarando.
6. **La fase G actualiza también la línea de estado de ADR-0031,** que el plan no traía: cada ADR superado en parte lo dice en su
   línea de estado (ADR-0037 lo dice de ADR-0040). Su archivo entra en la fase G, y la "Verificación final" lo cuenta. A la línea
   que hoy termina en "al aprobar el plan de BE-17)" se le añade, aprobado por David (09:50):
   > . **Superado parcialmente por ADR-0042** (28 dic 2026): un turista tiene un quinto grupo, `all`, y filtra también por estado y por
   > día del servicio (punto 4); y el listado del admin gana un sexto filtro, un orden que se elige y el nombre, el apellido y el
   > correo del turista (punto 5). El resto sigue vigente.
7. **La alternativa 5 de ADR-0042 dice por qué,** con este texto, aprobado por David (09:50):
   > 5. **La auditoría fuera del detalle, en `GET /auditoria/`.** Era la recomendación de la sesión Mentor: esas filas casi solo
   >    repiten lo que ya dicen el estado y los pagos. No elegida por David: las filas se guardan bajo el id de cada elemento, así que
   >    ver allá el historial entero de una reserva pide una búsqueda por la reserva y otra por cada pago; con todo en una respuesta,
   >    la pantalla muestra unas pocas y despliega el resto sin otra llamada.
8. **La `<fecha>` de ADR-0042 es `28 dic 2026`.**
9. **Sin cambio, y aceptado al responder todos los puntos:** las consecuencias C1 a C22 de la adenda; dos rutas; `sort`, con `newest`
   y `service_day`; `ReservationStatus` para el filtro del turista; y que ningún commit lleva `!`.

**Aprobación.** David respondió todos los puntos (09:28 a 09:50). El plan queda **sin aprobar** hasta que el planificador lo rehaga
con esta enmienda y la sesión Mentor lo contraste; de lo rehecho, David lee solo las líneas de ADR-0042 que cambien. La foto no se le
vuelve a preguntar.

### E2 — El plan rehecho, aprobado por David, y una corrección al texto de ADR-0042 (28 dic 2026, 10:12; escrita por la sesión Mentor a las 10:13)

**No vuelve al planificador:** del cuerpo cambian la línea de estado de la cabecera y una frase del texto de ADR-0042.

1. **Contraste de la sesión Mentor, de lectura** (`git diff` del plan rehecho, a las 10:02, contra `8bbb566`): sigue E1 en sus nueve
   puntos y no reabre ninguna decisión. La foto entra en la fase E, que llega a cinco archivos, sin fase nueva; el ítem pasa de 21 a 23
   archivos (`app/repositories/read_snapshot.py` y la línea de estado de ADR-0031); y la sección de E1 quedó como estaba. No se corrió
   nada del plan.
2. **Lo que la sesión le llevó a David para leer:** las líneas de ADR-0042 que cambiaron con E1 (el punto 10 de la decisión, tres
   consecuencias, las alternativas 7 a 9 y una línea de la evidencia), enteras, y la corrección del punto 3.
3. **Una corrección al texto de ADR-0042,** propuesta por la sesión Mentor: en "Origen", "ADR-0030 (una sesión por petición)" pasa a
   "ADR-0030 (la unidad de trabajo de quien escribe, junto a la que vive la foto)". ADR-0030 se titula "El servicio que escribe cierra
   su transacción", y no trata de la sesión de la petición.
4. **Texto de David, literal (10:12):** "apruebo el plan con esa slinea sy la correccion, la verdad no lo lei, y si pudieras explicarme
   gerencialmente que implica aceptar y a donde podria importar (desde lo practico, para un admin usando la plataforma), lo apreciaria".
5. **Aprobación.** David aprueba el plan y, con él, acepta ADR-0042, con su fecha, `28 dic 2026`. **Dicho por él: sin haber leído esas
   líneas.** La sesión le dio después la explicación que pidió, y la bitácora `2026-12-28` la resume. La `Parada de David` es la de la
   fase F.
6. **`progress.json` dice en `last_handoff` "Plan sin aprobar":** esa frase es anterior a esta aprobación, y la sesión Mentor no la
   toca, porque ese campo es de quien ejecuta una fase. Rige la línea de estado de este plan.

### E3 — Los dos opcionales, resueltos dentro del ítem; no queda ninguno abierto (28 dic 2026, 14:04 y 14:15; escrita por la sesión Mentor a las 14:16)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera. Las siete auditorías están en PASS (`gaps.md`),
con dos opcionales: uno de la fase A y uno de la E.

1. **Texto de David, literal (14:04):** "ok, arreglar ahora a los 2". La otra opción que se le nombró para el segundo: mandarlo a
   `(backlog BE-99)`.
2. **Opcional de la fase A, dos docstrings que nombraban cuatro grupos.** `app/schemas/reservation.py:118` pasa a decir
   `group: upcoming, past, cancelled, expired or all; upcoming when it is not sent.`, y `app/services/reservation_service.py:281`,
   `group: upcoming, past, cancelled, expired or all.` Nada más cambia en esos dos archivos.
3. **Opcional de la fase E, ningún test caía si se quitaba el `ORDER BY` de los pagos.** Un test nuevo,
   `test_both_details_ask_postgresql_for_the_payments_by_id`, en `tests/test_reservation_detail_service.py`, al final de "HOW A
   DETAIL READS": pide el detalle como su turista y como un admin, y comprueba, con `sent_to_postgresql`, que las dos lecturas de
   `payment_attempts` que recibiría PostgreSQL terminan en `ORDER BY payment_attempts.id`. No cambia código de `app/`.
4. **Los colocó la sesión Mentor,** con la autorización de David (14:15, literal: "si"), después de llevarle el texto exacto de
   los tres cambios (regla del 16 dic). Antes le había dicho que lo haría Claude Code; midiendo, vio que así eran una fase nueva,
   otra aprobación y dos lanzamientos, y se lo dijo.
5. **Medido antes, en una copia de `c23aa86`,** en el contenedor de la sesión (Linux, CPython 3.14.6, las versiones de
   `constraints.txt`): sin `.order_by(PaymentAttempt.id)`, el test nuevo falla (`1 failed, 20 passed`); con el código como está, pasa
   (`21 passed`). Y la compuerta completa (`scripts/check.py`) con los tres cambios: `1871 passed`, 99,53 %, los seis pasos en verde.
   Los tres archivos colocados tienen la misma huella `sha256` que los de esa copia.
6. **Es posterior a la última auditoría,** y nadie repitió la compuerta en Windows después de él: la corre el CI del PR. De la
   "Verificación final" no cambia ninguna cuenta: los tres archivos ya eran del ítem (comando 10, 23), y el comando 12 da ahora 1871
   tests.
7. **Quedan para el cierre del ítem:** el texto de `AGENTS.md` §3 (residual 1), que David lee y coloca la sesión Mentor; y el
   destino de los demás residuales.

### E4 — El texto de `AGENTS.md` §3, colocado; el destino de los residuales; y el cierre del ítem (28 dic 2026, 14:19 y 14:23; escrita por la sesión Mentor a las 14:30)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera.

1. **Residual 1, el texto de `AGENTS.md` §3.** La sesión Mentor se lo llevó entero a David, que lo autorizó (14:19, literal: "si, ve
   y colocalo"). Va al final de la viñeta "Consultas de reservas (ADR-0031)", partido al ancho de ese archivo, con las mismas
   palabras que trae este plan (comprobado con un programa).
2. **Residual 2, las dos frases de la HU-09:** en la lista de frases del ERS que David revisa `(CONTEXT §7)`, como decidió en E1,
   punto 5. Sin fila en el backlog.
3. **Residual 3:** nota en `(backlog BE-99)`. **Residual 4:** nota en `(backlog BE-77)`. **Residual 5:** nota en `(backlog BE-30)`.
   **Residual 6:** sin objeto. Y dos notas más, que no eran residuales: en `(backlog BE-71)`, que la aplicación ya muestra un pago
   por devolver; y en `(backlog BE-75)`, el ítem siguiente, lo que de la HU-10 ya quedó hecho.
4. **La lectura del diff.** La sesión Mentor leyó entero el diff de `app/` contra `20cb784` (13 archivos) y no halló defectos; el de
   `tests/` (6 archivos), no. Le llevó a David un resumen por archivo y las tres cosas que miró con más cuidado (que un turista no
   lee una reserva ajena, que la foto va antes de la primera lectura, y que la auditoría se busca por tipo e id juntos).
5. **Texto de David, literal (14:23):** "haz ritual de cierre completo, no omitas nada, y asegurate que la sesion que retome sepa
   hacerlo sin problemas".
6. **"Lo que este ítem le pide al cliente"** vale como está. David lo recibió junto con los bloques de BE-92, BE-97, BE-98 y BE-94,
   en un solo texto, contrastado contra el contrato de la API y con peticiones sobre la base de la suite.
7. **El ítem queda cerrado en sus dueños,** con el PR por abrir. El número del PR, el merge, el CI y el CD van en el primer commit
   del ítem siguiente.
