# PLAN — BE-94: Filtrar la auditoría por autor, acción y fechas, y mostrar a un admin solo lo que le corresponde

> Fuente: `docs/deuda/BE-94/verificacion.md` (confirmada; **rige su adenda del 26 dic** sobre las preguntas y la conclusión).
> Base: `0ad1bac`, rama `item/be94` (el código es el de `36b0c0b`, la línea base).
> **Estado: aprobado por David el 26 dic 2026 (17:02), con la enmienda E1** (al final: sus decisiones sobre el plan, la política inyectada y la aprobación; con él acepta ADR-0041). Qué fases están ejecutadas lo dice `progress.json`. **Las cuatro fases, en PASS; E2 manda los dos opcionales a BE-99.**
> Calibre chico (adenda, D): el plan sale de leer el código; no se corrió nada de él.

## Donde la adenda y el código no coinciden

1. **Son cuatro fases, no tres.** Un solo commit con `!` (C8) obliga a que la jerarquía y la lista cerrada de `entity_name` vayan
   juntas, y con la regla de la política y las etiquetas pasarían de cinco archivos. Una fase A, que no rompe nada, las adelanta.
2. **`visible_roles` no sirve tal cual (C3).** A un superadmin le da los tres roles, y con eso perdería las filas de `User` cuya cédula
   no tiene cuenta, que C1 le deja ver. La regla nueva la reutiliza para un admin y añade el caso "todo".
3. **`_creation_bounds` no se puede importar (C7):** `reservation_service.py` ya importa `audit_service.py`, y sería un ciclo. La
   auditoría lleva su propia conversión, sin el defecto de `9999-12-31`; quedan dos copias hasta BE-99.
4. **La adenda no dice qué hace un `entity_id` vacío.** Hoy no filtra; el plan lo deja así, y `performed_by` hace lo mismo.

**Tests que cambian** (los seis de la sonda S1, todos en `tests/test_audit.py`; ninguno se borra y ninguna aserción se debilita):

- Los cuatro de `TestAuditServiceHistory`: en B pasan sus argumentos en el DTO y la llamada exacta al repositorio gana los filtros
  nuevos; en C ganan a quien consulta y los roles visibles. En C, el tipo `"Ghost"` pasa a ser uno de la lista.
- `test_audit_trail_accessible_for_admin` y `test_audit_history_filters_by_entity_name_and_id`: en C crean antes las cuentas de turista
  `"1"` y `"2"`, que hoy no existen. Sus aserciones quedan iguales.
- `tests/test_user_access_policy.py` solo gana casos. `tests/test_route_guards.py` no cambia.

## Resumen para aprobación

`GET /auditoria/` gana cuatro filtros: `performed_by`, `action`, `date_from` y `date_to`. Su orden termina en `id`, para que una página no
repita ni omita filas. `entity_name` pasa a lista cerrada. Un superadmin sigue viendo todo; un admin deja de ver los cambios a cuentas de
admin y de superadmin, también los de la suya. Cuatro fases, 13 archivos, sin migración. `AuditService` recibe la política por su constructor, y la ruta se la entrega por `Depends` (E1):
de sus 23 sitios cambia uno, `get_audit_service`. **Una parada tuya: después de la fase C,** contra tu PostgreSQL.
**Riesgo principal:** la fase C rompe el contrato: un admin recibe menos filas, y un `entity_name` vacío o desconocido, o un
`entity_id` de más de 50 caracteres, pasa de 200 a 422.
**No se toca:** los 18 sitios que escriben, la forma de `changes`, `AuditLogResponse`, el guard de la ruta ni `reservation_service.py`.

**Lo que decides o confirmas al aprobar:** (1) el texto de ADR-0041 y las consecuencias C1 a C10 de la adenda; (2) que un `entity_id` o un `performed_by` vacíos no filtren; (3) que un quinto tipo de elemento, si algún día existe, lo vea un admin mientras nadie decida otra cosa.

## Objetivo y decisiones bloqueadas

Que la consulta cumpla los criterios 5 y 6 de la HU-12 (`docs/ERS.md:309-312`).

1. Rige el elemento afectado, no el autor (B1), y el rol **actual** de la cuenta (B2). Sin migración.
2. Un admin ve toda fila que no sea de `User`, y de las de `User`, solo las de una cédula que hoy es de turista, borrada o no (C1).
3. La regla la decide la política y se aplica en la consulta, antes de cortar la página (A2). El rol lo sigue decidiendo el guard (A3).
4. Filtrar por algo que no se ve: 200 y lista vacía (B4). Nada se oculta dentro de una fila visible (B6).
5. `performed_by` es un valor exacto (B5); `entity_name`, lista cerrada (B7); las fechas, días de Colombia con los dos extremos (B8).
6. El orden es `timestamp` descendente y, a igualdad, `id` descendente (B9). Un solo commit con `!`, el de C (C8).

## Análisis del redactor

- **Orden.** A crea la regla, la lista y las etiquetas. B crea el DTO y los filtros. C necesita A y B: aplica la regla y cierra la lista. D
  describe lo que queda. A y B no rompen nada, y cada fase deja la compuerta en verde.
- **`AuditService` recibe la política por su constructor (E1),** en un segundo argumento opcional, y `get_audit_service` se la entrega
  con `Depends(get_user_access_policy)`, como a `UserService`. Los otros 22 sitios, que solo escriben, no lo pasan: sin él, el servicio usa
  una política propia, que no tiene estado ni configuración. Un argumento obligatorio tocaría los 23 sitios, en 13 archivos más.
- **La lista cerrada se entera de un quinto tipo por un test** que lee el código de `app/`: los `entity_name` de las llamadas a
  `log_transaction` y `stage_transaction` son literales, y su conjunto es el de la lista. Si falta uno, la suite cae.
- **Tests que congelan algo:** los de arriba. Los casos nuevos de B leen como superadmin, para que C no los cambie.
- **Las horas de los tests se fijan en `timestamp`, en UTC.** SQLite compara texto, y la hora por defecto se guarda sin microsegundos: en
  un límite exacto daría un resultado falso.
- **Riesgo:** `entity_id` sirve a cuatro tipos, y el id de un paquete puede coincidir con una cédula. La consulta mira `users` solo para
  las filas de `User`, y un test lo fija.

## Regla de alcance

**Sí:** lo que nombran las cuatro fases. **No:** lo que la adenda deja fuera ("Fuera de este ítem"); de `app/api/dependencies.py`, todo
salvo `get_audit_service` (E1);
`AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md` y `docs/ERS.md`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

### Fase A — La regla, la lista de tipos y las etiquetas (la más pequeña de código)
- **Parada de David: no**
- **Archivos (5):** `app/services/user_access_policy.py`, `app/models/audit.py`, `app/main.py`, `tests/test_user_access_policy.py`,
  `tests/test_audit.py`
- **Cambios exactos:**
  - `UserAccessPolicy.roles_visible_in_audit(viewer_role) -> frozenset[UserRole] | None`: `None` para un superadmin (ve todas las filas,
    también la de una cédula sin cuenta); para los demás, `visible_roles`: los roles de las cuentas cuyos cambios ve. El docstring dice que
    solo limita las filas de cuentas.
  - `AuditedEntity`, junto a `AuditAction` y con su forma: `User`, `TouristService`, `Reservation` y `PaymentAttempt`. El comentario de
    `entity_name` (`:35`), que nombra dos tipos, remite a ella.
  - `field_dict`: `entity_name`, "tipo de elemento"; `entity_id`, "identificador del elemento"; `performed_by`, "autor del cambio";
    `action`, "acción".
- **Tests (RED primero):** la regla para superadmin (`None`), admin (solo turista) y turista (ninguno); y la lista contra los literales
  que escribe `app/`, como dice el análisis.
- **Criterio de aceptación:** los casos fallaron antes y pasan después; ninguna respuesta cambia, salvo el texto de un 422; compuerta en verde.
- **Fuera de alcance de esta fase:** quién usa la regla y la lista (C).
- **Commit:** `feat(audit): add the rule of what each role sees in the audit trail`
  ```text
  HU-12 lets a superadmin read every audit row, and an admin only some
  (BE-94, ADR-0041). What a viewer sees depends on the data, so the
  policy decides it (ADR-0012).

  - user_access_policy: roles_visible_in_audit reuses visible_roles, and
    says apart that a superadmin has no limit: a row can name a cedula
    with no account, and only they see it.
  - models/audit: the closed list of audited types. A test compares it
    with what the code writes, so a fifth type cannot be forgotten.
  - main: the names of the audit parameters in the 422.

  Nothing uses the rule or the list yet.
  ```

### Fase B — Los filtros, la página y el orden
- **Parada de David: no**
- **Archivos (5):** `app/schemas/audit.py`, `app/repositories/audit_repository.py`, `app/services/audit_service.py`,
  `app/api/routers/audit.py`, `tests/test_audit.py`
- **Cambios exactos:**
  - `AuditHistoryQuery(PageQuery)`, todo opcional: `entity_name` y `entity_id`, texto sin carácter nulo; `performed_by`, igual y de 50 como
    máximo; `action`, `AuditAction`; `date_from` y `date_to`, `date`. Un rango invertido es 422. La ruta la recibe con
    `Annotated[AuditHistoryQuery, Query()]`, como los listados de cuentas, y la pasa entera al servicio.
  - El servicio convierte los días en instantes UTC, desde la medianoche de Colombia del primero (incluida) hasta la del día siguiente al
    último (excluida), con `availability_rules.COLOMBIA_TZ`. Si el último es `date.max`, no hay límite superior.
  - El repositorio añade un `where` por filtro: `AuditLog.performed_by ==`, `AuditLog.action ==`, `AuditLog.timestamp >=` y
    `AuditLog.timestamp <`. El orden es `AuditLog.timestamp.desc(), AuditLog.id.desc()`.
- **Tests (RED primero),** por la ruta y como superadmin, salvo los cuatro del servicio:
  - Cada filtro solo, todos combinados, y el autor `system`. `entity_id` y `performed_by` vacíos: no filtran.
  - 422 con su `raw_field`: una acción desconocida; el carácter nulo en cada uno de los tres textos; `performed_by` de 51 caracteres (con
    50, 200); `offset` de 2**63 (con 2**63 - 1, 200 y lista vacía); una fecha que no lo es; el rango invertido (`raw_field` `query`).
  - Un día de Colombia: entran las filas de las 05:00:00 UTC y de las 04:59:59 UTC del día siguiente; no entran las de un segundo antes y
    un segundo después. Cada extremo solo. `9999-12-31` en cada extremo: 200.
  - Dos filas con la misma hora: por `id` descendente, y dos páginas de una fila las traen a las dos sin repetir.
- **Criterio de aceptación:** una petición que hoy responde 200 con los cuatro parámetros de hoy responde lo mismo, salvo el orden entre
  filas con la misma hora y el carácter nulo; compuerta en verde.
- **Fuera de alcance de esta fase:** la lista cerrada, el largo de `entity_id` y quién consulta (C).
- **Commit:** `feat(audit): filter the audit trail by author, action and days`
  ```text
  HU-12 asks to filter the audit trail by user, action and dates, and the
  route ignored those parameters without a word (BE-94, ADR-0041).

  - schemas/audit: a DTO for the query. It refuses what PostgreSQL does:
    a null character and an offset over 2**63 - 1.
  - services/audit_service: a day is a day in Colombia, both ends
    included. The last date Python has sets no upper bound, instead of
    overflowing.
  - repositories/audit_repository: one condition per filter, and the order
    ends in id. Rows of one transaction share their timestamp, so a page
    could repeat or skip one.
  ```

### Fase C — La jerarquía y la lista cerrada (rompe el contrato)
- **Parada de David: sí** (qué muestra la ronda, abajo)
- **Archivos (6):** los mismos cinco de B y `app/api/dependencies.py` (uno más del límite de cinco: E1, aprobada por David sabiéndolo)
- **Cambios exactos:**
  - `AuditService.__init__` gana un segundo argumento opcional, la política (`UserAccessPolicy | None`, `None` por defecto), y guarda la
    que reciba, o una propia si no recibe ninguna. `get_audit_service` (`app/api/dependencies.py:51-54`) la recibe con
    `Depends(get_user_access_policy)` y se la pasa. Ningún otro sitio que construye el servicio cambia (E1).
  - La ruta recibe a quien consulta con `AdminDep` y lo pasa al servicio, que pide a la política los roles y los entrega al repositorio. El
    guard del router sigue. Los docstrings de la ruta y del servicio dejan de decir que no hay regla de datos.
  - El repositorio recibe los roles en un argumento **sin valor por defecto**, para que nadie lo olvide. Con `None` no añade nada; si no,
    trae las filas que no son de `User` y las de `User` cuyo `entity_id` está entre las cédulas de las cuentas con esos roles, sin mirar
    `deleted_at`. Va en la misma consulta, antes del `limit`.
  - `entity_name` pasa a `AuditedEntity`, y `entity_id`, a 50 caracteres como máximo.
- **Tests (RED primero),** por la ruta:
  - Un superadmin ve todas las filas, también las de un admin, las de un superadmin y la de una cédula sin cuenta.
  - Un admin ve las de paquetes, reservas y pagos (también con autor `system`) y las de cuentas de turista, una de ellas borrada, también
    si las hizo un superadmin, con la cédula de este en `performed_by`. No ve las de otro admin, la suya, las de un superadmin ni la de una
    cédula sin cuenta.
  - Un paquete cuyo id es la cédula de un admin: se ve. Un admin que filtra por la cédula de otro admin: 200 y lista vacía.
  - Con filas ocultas más nuevas que las visibles, la página de un admin sale llena.
  - Una cuenta que pasa de turista a admin: sus filas dejan de verse; al volver a turista, se ven.
  - 422 con su `raw_field`: `entity_name` desconocido, vacío y en minúscula; `entity_id` de 51 caracteres (con 50, 200).
  - La política llega inyectada (E1): con `get_user_access_policy` sustituida (`app.dependency_overrides`) por una política que no limita
    a nadie, un admin ve la fila de una cuenta de admin; y un `AuditService` construido sin política aplica la regla de siempre.
- **Criterio de aceptación:** `tests/test_route_guards.py`, sin tocar y en verde (turista, 403; sin token, 401); `AuditLogResponse` no
  cambia; `AuditService(` sigue en 5 sitios de `app/` (comando 4); compuerta en verde, con 1733 tests o más y 99,49 % o más; y la ronda de David muestra lo de abajo.
- **Fuera de alcance de esta fase:** los otros 22 sitios que construyen `AuditService`; ocultar datos dentro de una fila; los documentos (D).
- **Commit:** `feat(audit)!: show an admin no changes to administrative accounts`
  ```text
  Any admin read the whole audit trail, also the changes to a superadmin.
  HU-12 gives them the changes to the packages and to tourist accounts; by
  David's decision they keep the reservations and payments (BE-94,
  ADR-0041).

  - repositories/audit_repository: the visibility goes in the query,
    before the page is cut. It looks at users only for the rows of an
    account: the id of a package may equal a cedula.
  - services/audit_service and routers/audit: the route says who reads,
    and the policy which accounts they see, by their current role.
  - api/dependencies: the service of the route receives the policy
    through Depends, as UserService does. The sites that only write
    rows pass none.
  - schemas/audit: entity_name takes one of the four audited types, and
    entity_id no more characters than its column.
  - tests: two cases read, as an admin, rows of accounts that did not
    exist; now they do.

  BREAKING CHANGE: GET /auditoria/ no longer gives an admin the changes to
  admin and superadmin accounts, their own included. An entity_name that is
  empty or not one of the four types, and an entity_id over 50 characters,
  answer 422 instead of 200.
  ```

### Fase D — Los documentos dicen lo que la API hace
- **Parada de David: no**
- **Archivos (3):** `docs/adr/0041-la-auditoria-se-filtra-y-un-admin-no-ve-los-cambios-a-cuentas-administrativas.md` (nuevo),
  `README.md`, `README.es.md`
- **Cambios exactos:** ADR-0041, con el texto de abajo y `<fecha>` por la de la aprobación (`D mmm AAAA`). En cada README, la línea de
  `GET /auditoria/` (`README.md:273`, `README.es.md:270`) pasa a:
  - EN: ``* **`GET /auditoria/?entity_name=User&action=UPDATE&date_from=2026-12-01&date_to=2026-12-31`**: The audit trail, newest first (Admins/Superadmins Only). Optional parameters that combine: `performed_by` (the cedula of who made the change, or `system`), `entity_name` (`User`, `TouristService`, `Reservation` or `PaymentAttempt`), `entity_id`, `action`, `date_from` and `date_to` (days in Colombia, both included), `limit` (20 by default, 1 to 100) and `offset`. An admin does not see the changes to admin or superadmin accounts, their own included (ADR-0041).``
  - ES: ``* **`GET /auditoria/?entity_name=User&action=UPDATE&date_from=2026-12-01&date_to=2026-12-31`**: El historial de cambios, del más nuevo al más antiguo (Solo Admins/Superadmins). Parámetros opcionales que se combinan: `performed_by` (la cédula de quien hizo el cambio, o `system`), `entity_name` (`User`, `TouristService`, `Reservation` o `PaymentAttempt`), `entity_id`, `action`, `date_from` y `date_to` (días de Colombia, los dos incluidos), `limit` (20 por defecto, de 1 a 100) y `offset`. Un admin no ve los cambios a cuentas de admin ni de superadmin, tampoco los de la suya (ADR-0041).``
- **Tests:** ninguno; la comprueba el comando 7.
- **Criterio de aceptación:** los textos son los de este plan; "Verificación final" completa; compuerta en verde.
- **Fuera de alcance de esta fase:** `AGENTS.md` (residual 1); `docs/ERS.md`.
- **Commit:** `docs(audit): record who sees what in the audit trail in ADR-0041`
  ```text
  ADR-0041 owns how the audit trail is read: its filters, its order, what
  an admin sees and what is left declared, as the reservations and payments
  that HU-12 does not name. It answers a question open since 12 November.

  Both READMEs list the parameters and the visibility.
  ```

## Lo que tiene que mostrar la ronda (después de la auditoría de C y antes de D)

Solo `GET` y `SELECT`, contra el PostgreSQL local de David. El guion lo escribe la sesión Mentor. Lo esperado se calcula aparte, sobre
las filas de la tabla. **Cualquier diferencia la detiene.**

1. **Lo que PostgreSQL rechaza:** el carácter nulo en `entity_name`, en `entity_id` y en `performed_by`, y un `offset` de 2**63: 422 y no
   500. Con 2**63 - 1, 200 y lista vacía.
2. **Los extremos de un rango, con la zona:** un día con filas trae justo las de ese día en Colombia, también una de después de las
   19:00, que en UTC ya es del día siguiente (si no hay ninguna, se dice). `9999-12-31` en cada extremo, 200.
3. **Lo que ve cada uno,** recorriendo todas las páginas: un superadmin, tantas filas como la tabla; un admin, las de C1. Con cuántas se le
   ocultan y por qué (cuenta de admin, de superadmin, sin cuenta).
4. **El orden:** ninguna fila se repite ni falta entre páginas, y cuántas comparten hora.

Antes, el guion cuenta las filas con `timestamp` vacío: una sola daría 500 por `(backlog BE-30)`, no por este ítem. La constancia,
`ronda-postgres.md`, se escribe y se commitea en esta parada: con el árbol sucio, el ejecutor de D se detiene.

## Texto de ADR-0041
```markdown
# ADR-0041 — La auditoría se filtra por autor, acción y días, y un admin no ve los cambios a cuentas administrativas

- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-94)
- **Propuesta:** Claude, `plan-redactor` (26 dic 2026), sobre las decisiones de David del 26 dic (la adenda de la
  verificación de BE-94)
- **Ubicación en el repo:**
  `docs/adr/0041-la-auditoria-se-filtra-y-un-admin-no-ve-los-cambios-a-cuentas-administrativas.md`
- **Origen:** backlog BE-94; HU-12, criterios 5 y 6 (`docs/ERS.md`). Relación: ADR-0012 (el guard decide el rol; la
  política, el dato), ADR-0021 (qué guarda cada fila), ADR-0025 (el commit que rompe un contrato), ADR-0028 (el autor
  `system`), ADR-0031 (los días de Colombia) y ADR-0039 (qué cuentas ve cada quien). No supera a ninguno.

## Contexto

`GET /auditoria/` filtraba solo por tipo de elemento y por su identificador, e ignoraba sin aviso cualquier otro
parámetro. La HU-12 pide filtrar también por usuario, acción y fechas, y que un admin vea solo "los cambios al portafolio
y a las cuentas de Turistas". Un admin veía todo, también los cambios a un superadmin: si debía verlos era una pregunta
abierta desde el 12 nov. Desde ADR-0039 tampoco encuentra esas cuentas en los listados. La fila guarda la cédula del
autor y la del afectado, y el rol de ninguno.

## Decisión

1. **Un superadmin ve todas las filas. Un admin ve toda fila que no sea de una cuenta, y de las de cuentas, solo las de
   quien hoy es turista,** esté o no en la papelera. Rige el elemento afectado, no el autor: un admin ve lo que un
   superadmin le cambió a un paquete o a un turista.
2. **La política dice de qué roles ve cambios cada quien** (`roles_visible_in_audit`), con la regla de los listados de
   cuentas, y el repositorio lo aplica en la misma consulta, antes de cortar la página. La cédula se busca en `users` solo
   para las filas de `User`: el id de un paquete puede coincidir con una cédula.
3. **Quien filtra por algo que no ve recibe 200 y una lista vacía.**
4. **Dentro de una fila visible no se oculta nada,** tampoco la cédula del superadmin que hizo el cambio.
5. **Los filtros son opcionales y se combinan:** `performed_by`, el valor exacto (una cédula o `system`); `action`;
   `entity_name`; `entity_id`; `date_from` y `date_to`, días de Colombia, los dos incluidos.
6. **`entity_name` es una lista cerrada, `AuditedEntity`:** `User`, `TouristService`, `Reservation` y `PaymentAttempt`. Otro
   valor, también vacío o en otra grafía, es 422. Un test la compara con los tipos que escribe el código.
7. **También son 422** una acción desconocida, un rango invertido, un texto con el carácter nulo o de más de 50 caracteres
   y un `offset` de más de 2**63 - 1. Un `entity_id` o un `performed_by` vacíos no filtran.
8. **El orden es `timestamp` descendente y, a igualdad, `id` descendente.** Las filas de una transacción comparten la hora,
   y sin desempate una página puede repetir u omitir una.

## Consecuencias

- **Rompe el contrato de `GET /auditoria/`** (el commit lleva `!`): un admin recibe menos filas, y un `entity_name` vacío o
  desconocido o un `entity_id` de más de 50 caracteres pasan de 200 a 422.
- **Un admin deja de ver los cambios a su propia cuenta** y a las de los demás admins.
- **Un admin ve también las reservas y los pagos,** que el criterio 6 no nombra. Va más allá de su letra, a propósito: ya
  lista las reservas de la plataforma.
- **Lo que un admin ve cambia con el rol de la cuenta.** Si un turista pasa a admin, sus filas dejan de verse, también las
  anteriores; si un admin pasa a turista, aparecen las de cuando era admin y la del cambio de rol.
- **Una fila de `User` cuya cédula no tiene cuenta la ve solo un superadmin.** Pueden existir de antes de ADR-0021, cuando
  un alta fallida dejaba su fila.
- **Un tipo nuevo de elemento lo ve un admin,** mientras nadie decida otra cosa: quien lo añada a la lista tiene que
  decidirlo.
- `action` no tiene índice, y no se añade ninguno.

## Alternativas consideradas

1. **Decidir por el autor.** No elegida: ocultaría a un admin lo que un superadmin le cambió a un paquete, y el criterio 6
   habla del elemento.
2. **El rol del momento del cambio.** No elegida: exige una migración y tocar lo que escribe filas, y las filas que ya
   existen no lo tendrían.
3. **Solo lo que nombra el ERS,** sin reservas ni pagos. No elegida: un admin consulta las reservas y perdería su historial.
4. **Ocultar la cédula del autor cuando es un superadmin.** No elegida: el criterio 2 pide que cada registro diga quién hizo
   el cambio.
5. **`entity_name` como texto libre.** No elegida: un error de tecleo respondía 200 y una lista vacía, igual que si no
   hubiera cambios.

## Evidencia

- `docs/deuda/BE-94/verificacion.md`: los parámetros ignorados, el 500 del `offset`, los 18 sitios que escriben y el efecto
  de cambiar un rol, medidos en SQLite.
- `docs/deuda/BE-94/ronda-postgres.md`: la consulta contra el PostgreSQL local de David.
```

## Lo que este ítem le pide al cliente

Rige cuando el PR de BE-94 esté en `develop`. El cuerpo de la respuesta no cambia.

- **Parámetros de `GET /auditoria/`,** todos opcionales y combinables:
  - `performed_by`: la cédula exacta de quien hizo el cambio, o `system`. No busca por nombre ni correo: el nombre se busca antes en
    `GET /usuarios/?search=…` y aquí se envía su cédula. Un admin solo encuentra turistas en ese listado.
  - `entity_name`: `User`, `TouristService`, `Reservation` o `PaymentAttempt`, con esa grafía. `entity_id`: el identificador exacto.
  - `action`: `CREATE`, `UPDATE`, `SOFT_DELETE`, `RECOVER`, `ACTIVATE` o `DEACTIVATE`.
  - `date_from` y `date_to`: `AAAA-MM-DD`, días de Colombia, los dos incluidos; cada uno puede ir solo.
  - `limit`, de 1 a 100 (20 por defecto), y `offset`.
- **Para no filtrar, el parámetro no se envía.** `entity_name` vacío ya no equivale a no filtrar: es 422, como `action` o una fecha vacías.
- **422** `{"detalle": [{"raw_field", "message"}]}`: un valor fuera de su lista, una fecha que no lo es, un texto de más de 50 caracteres,
  una página fuera de rango. Con el rango invertido, `raw_field` es `query`.
- **Un admin recibe menos filas:** ya no le llegan los cambios a cuentas de admin ni de superadmin, tampoco los de la suya, ni los de una
  cédula sin cuenta. Si filtra por una de ellas, 200 y `[]`: la pantalla dice "sin resultados", no un error.

## Verificación final

En la raíz, con Git Bash, tras la fase D. Los números cuentan el texto que este plan dicta. Solo se corrió el 4 (hoy ya da eso); de la segunda línea del 3, lo de hoy.

```bash
# 1. Los cuatro filtros nuevos → 4 líneas
grep -nE "AuditLog\.(performed_by|action)|AuditLog\.timestamp (>=|<)" app/repositories/audit_repository.py
# 2. Ni orden sin desempate ni parámetros sueltos → sin salida
grep -nE "order_by\(AuditLog\.timestamp\.desc\(\)\)" app/repositories/audit_repository.py
grep -rnE "= Query\(" app/api --include=*.py
# 3. La regla y su único uso → 2 líneas: user_access_policy.py y audit_service.py. Y quién la entrega → 3 líneas (hoy 2)
grep -rn "roles_visible_in_audit(" app --include=*.py
grep -n "get_user_access_policy" app/api/dependencies.py
# 4. Los que escriben y los que construyen, como estaban → 3 PaymentAttempt, 3 Reservation, 5 TouristService, 7 User; y 5
grep -rhoE 'entity_name="[A-Za-z]+"' app --include=*.py | sort | uniq -c
grep -rn "AuditService(" app --include=*.py | wc -l
# 5. Lo que no se toca → sin salida
git diff --name-only 0ad1bac HEAD -- alembic app/cli app/schemas/reservation.py app/services/user_service.py app/services/superadmin_bootstrap.py app/services/tourist_services_service.py app/services/reservation_service.py app/services/reservation_expiry.py app/services/payment_service.py tests/conftest.py tests/test_route_guards.py pyproject.toml constraints.txt docs/ERS.md
# 6. Un solo commit rompe el contrato → feat(audit)!: show an admin no changes to administrative accounts
git log --format=%s 0ad1bac..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 7. Los documentos → 1 y 1; el archivo; y sin salida
grep -c "ADR-0041" README.md README.es.md
ls docs/adr/0041-*.md
grep -n "<fecha>" docs/adr/0041-*.md
# 8. Los archivos del ítem → 13
git diff --name-only 0ad1bac HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 9. Compuerta → código 0; 1733 tests o más; cobertura de 99,49 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

1. **`AGENTS.md` §3** (David lo lee; lo coloca la sesión Mentor). Una viñeta nueva después de "Auditoría (ADR-0021)":
   > **Consulta de la auditoría (ADR-0041):** `GET /auditoria/` filtra por `performed_by` (valor exacto: una cédula o `system`),
   > `entity_name`, `entity_id`, `action` y días de Colombia (`date_from`, `date_to`), y ordena por `timestamp` y después `id`,
   > descendentes. Un superadmin ve todas las filas; un admin, toda fila que no sea de `User` y, de las de `User`, solo las de una cuenta
   > que hoy es de turista, borrada o no. Lo dice `UserAccessPolicy.roles_visible_in_audit`, y el repositorio lo aplica en la consulta,
   > antes de cortar la página; `entity_id` se compara con `users.cedula` solo en las filas de `User`. Un tipo de elemento nuevo se añade a
   > `AuditedEntity` (`app/models/audit.py`), o la suite falla, y quien lo añade decide si lo ve un admin.
2. **`timestamp` admite `NULL`** y `AuditLogResponse` no (`app/schemas/audit.py:29`). Ya es `(backlog BE-30)`.
3. **El defecto de `_creation_bounds`** con `9999-12-31` en las reservas (`app/services/reservation_service.py:59-76`). Ya es
   `(backlog BE-99)`; nota: al cerrarlo, unir las dos conversiones de días en una.
4. **`action` no tiene índice.** Destino: nota en la fila BE-94 del backlog, por si la tabla crece.
5. **Lo que un admin ve cambia con el rol de la cuenta** (B2). Declarado en ADR-0041; sin acción.

## Referencias

Context7 no se consultó: no conectó en esta sesión. No hay enlaces. Cada API que el plan usa tiene precedente en el repositorio, con las
versiones de `constraints.txt`:

- FastAPI 0.135.1 · un modelo como parámetros de consulta, `Annotated[…, Query()]`: `app/api/routers/user.py:299`.
- Pydantic 2.12.5 · `Field(max_length=…, pattern=…)` y `model_validator(mode="after")`: `app/schemas/user.py:251`, `app/schemas/reservation.py`.
- SQLAlchemy 2.0.48 · `in_` con una colección de roles: `app/repositories/user_repository.py:131`. `in_` con una subconsulta:
  `app/repositories/reservation_repository.py:465`.

## Enmiendas aprobadas

Cada una rige sobre el cuerpo del plan donde digan cosas distintas. El cuerpo ya lleva sus cambios, marcados "(E1)".

### E1 — Decisiones de David sobre el plan, la política inyectada y su aprobación (26 dic 2026, 17:02; escrita por la sesión Mentor a las 17:06)

Literal: "de aucerdo contigo en los 4 puntos, pero en el punto 4 quiero que funcione inyectada". Los cuatro puntos, como se los
llevó la sesión Mentor, con el caso y las opciones delante:

1. **El texto de ADR-0041 y las consecuencias C1 a C10 de la adenda: aceptados.** La `<fecha>` del ADR es `26 dic 2026`.
2. **Un `entity_id` o un `performed_by` vacíos no filtran: aceptado.** Es lo que `entity_id` hace hoy.
3. **Un quinto tipo de elemento lo ve un admin mientras nadie decida otra cosa: aceptado,** sabiendo que es elegir lo simple
   sobre negar por defecto.
4. **La política se inyecta.** La sesión Mentor recomendaba lo que traía el plan, que `AuditService` creara su política; David
   decide lo contrario.

**Qué cambia en el plan por el punto 4** (lo demás queda como estaba; la tabla de fases y `progress.json` no cambian):

- **El diseño:** `AuditService.__init__` gana un segundo argumento opcional, la política, y `get_audit_service`
  (`app/api/dependencies.py:51-54`) se la entrega con `Depends(get_user_access_policy)`, como `get_user_service` a `UserService`.
  Los otros 22 sitios que construyen el servicio, que solo escriben filas, no cambian: sin argumento, el servicio usa una
  política propia.
- **Por qué opcional:** la opción que David eligió se le describió así: "igual que `UserService`; toca `dependencies.py` y deja
  la fase C en seis archivos, uno más del límite". Un argumento obligatorio tocaría los 23 sitios, en 13 archivos más, y pediría
  fases nuevas. **Es lectura de la sesión Mentor:** si David quiere el argumento obligatorio, es otra enmienda.
- **La fase C pasa a seis archivos,** uno más del límite de cinco, con `app/api/dependencies.py`. David lo aprobó sabiéndolo.
- **Un test nuevo en la fase C:** la ruta usa la política que entrega `get_user_access_policy`.
- **En el cuerpo:** el estado; el resumen (13 archivos); el análisis; la regla de alcance; la fase C (archivos, cambios, tests,
  fuera de alcance y el cuerpo de su commit); y la Verificación final, comandos 3, 5 y 8.

**Aprobación.** Al responder los cuatro puntos, David aprueba el plan, y con él acepta ADR-0041. La `Parada de David` es la de la
fase C.

### E2 — Los dos opcionales, a BE-99; la viñeta de `AGENTS.md`; y el destino de los residuales (26 dic 2026, 18:16; escrita por la sesión Mentor a las 18:20)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera. Las cuatro auditorías están en PASS
(`gaps.md`), con dos opcionales, los dos de la fase B.

**Texto de David, literal:** "manda los 2 opcionales a be 99 y coloca esa viñeta en agents".

1. **Opcional 1, los parámetros de `GET /auditoria/` sin descripción en `/docs`: a `(backlog BE-99)`.** Medido por la sesión Mentor
   sobre el `openapi()` de la fase C: 8 rutas `GET` tienen parámetros de consulta, 33 en total, y ninguno tiene descripción. La
   auditoría era la única que llevaba, en cuatro. Se describen todos juntos.
2. **Opcional 2, la comprobación del rango invertido repetida: a `(backlog BE-99)`,** junto con la conversión de días (residual 3).
3. **Residual 1, la viñeta de `AGENTS.md` §3:** David la leyó y la autorizó en ese mensaje; la coloca la sesión Mentor, con el texto
   de este plan, partido en líneas del ancho de ese archivo.
4. **Residual 2** (`timestamp` admite `NULL`): ya es `(backlog BE-30)`; sin cambio. **Residual 3:** nota en `(backlog BE-99)`.
   **Residual 4** (`action` sin índice): nota en la fila BE-94. **Residual 5:** declarado en ADR-0041.
5. **El argumento opcional de E1:** la sesión le dijo a David que avisara antes de lanzar si quería el obligatorio; lanzó sin pedirlo.
6. **Lo que le falta al bloque para el cliente:** nada; vale como está, y lo lleva David a la sesión del cliente.
