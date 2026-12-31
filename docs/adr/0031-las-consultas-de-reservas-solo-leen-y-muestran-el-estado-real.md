# ADR-0031 — Las consultas de reservas solo leen y muestran el estado real

- **Estado:** aceptado (David, 14 dic 2026, al aprobar el plan de BE-17). **Superado parcialmente por ADR-0042**
  (28 dic 2026): un turista tiene un quinto grupo, `all`, y filtra también por estado y por día del servicio (punto 4);
  y el listado del admin gana un sexto filtro, un orden que se elige y el nombre, el apellido y el correo del turista
  (punto 5). **Y por ADR-0047** (30 dic 2026): el filtro `status` del admin admite además `refund_pending`, las
  devoluciones que se deben (punto 5). El resto sigue vigente.
- **Propuesta:** Claude, `plan-redactor` (13 dic 2026; enmendada el 14 dic), sobre las decisiones de David en las
  filas BE-17 y BE-18 del backlog (30 nov a 12 dic), en la adenda de la verificación (13 dic, de las 11:36 a las
  13:41), en las propuestas P1 a P9 del plan y en su enmienda E1 (14 dic)
- **Ubicación en el repo:** `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md`
- **Supersede parcialmente:** ADR-0002, en "y al calcular disponibilidad" (su "Máquina de estados"): calcular la
  disponibilidad no vence ninguna reserva. Sigue vigente el resto de ADR-0002, incluida la expiración perezosa antes
  de crear una reserva, que ADR-0028 (punto 8) cumple y amplía.
- **Origen:** backlog BE-17 y BE-18 (fila hija, fases I y J de este ítem); `docs/deuda/BE-17/verificacion.md`
  (adenda: A1 a A8, B1 a B16; propuestas C1 a C4, C7 a C9 y C12); `docs/deuda/BE-17/plan.md` (P1 a P9 y la
  enmienda E1). Relación: ADR-0002 (el endpoint de disponibilidad y sus condiciones), ADR-0009 (punto 3: invertir un
  punto es un ADR nuevo), ADR-0012 (un guard por regla de solo rol), ADR-0024 (el router arma la respuesta),
  ADR-0027 (hoy en Colombia, el horizonte de 365 días y el 422 de la forma), ADR-0028 (punto 7: la reserva viva;
  punto 13: la cédula y nunca el id; punto 15: dejó fuera la disponibilidad y el historial), ADR-0029 (los códigos).

## Contexto

ADR-0002 manda vencer las `pending` caducadas "antes de crear una reserva y al calcular disponibilidad, en la misma
transacción". ADR-0028 hizo que cada creación venza todas las de la plataforma (punto 8) y que todo lector decida
por la hora y no por la columna `status` (punto 7), y dejó fuera de su alcance la consulta de disponibilidad y el
historial (punto 15). BE-17 construye esos lectores: el calendario público de un paquete, las reservas de un turista,
el listado del admin y, con BE-18, el conteo por estado. Si el calendario venciera, una petición anónima escribiría en
la base y dejaría filas de auditoría con autor `system`. David decidió el 13 dic que la consulta solo lee (B1); como
eso invierte una frase de ADR-0002, no cabe en un addendum (ADR-0009, punto 3).

## Decisión

1. **Ninguna consulta de reservas escribe** (B1). El calendario, los dos listados y el conteo no vencen nada, no
   confirman nada y no dejan fila de auditoría. Una `pending` cuyo plazo terminó se lee como vencida (ADR-0028, punto
   7) hasta que una creación la marque (ADR-0028, punto 8) o lo haga la tarea programada de `(backlog BE-82)`.
2. **El estado que se muestra, se filtra y se cuenta es el real.** Una `pending` cuyo `expires_at` no es posterior a
   ahora es `expired`, la haya marcado alguien o no; la decide el repositorio de reservas con la misma condición que
   `_holds_its_date`, y es la que llevan las respuestas (A8, B2).
3. **El calendario es público y solo da fechas:** `GET /servicios/{id}/disponibilidad?date_from=&date_to=`, sin
   iniciar sesión, responde la lista de los días del rango en que el paquete se puede reservar: los que van de hoy más
   su antelación a hoy más 365 días (hoy en Colombia), que ofrece su modo y sus franjas, y que ninguna reserva viva
   ocupa. Ninguna reserva ni ninguna cédula sale en la respuesta (rincón 6).
   - Los dos extremos del rango (`date_from` y `date_to`) son obligatorios e incluidos: sin uno de ellos, la ruta
     responde 422. En eso el calendario difiere del listado del admin (punto 5), que acepta un solo extremo (B15).
   - Un día fuera de lo reservable se omite, no se rechaza; un rango entero fuera de lo reservable responde `[]`
     (B7). Un paquete activo sin días libres responde `[]` (B4), y también uno inactivo o mal formado (P5).
   - Un paquete en la papelera responde 404, con el código y el cuerpo de un id que no es de ningún paquete
     (ADR-0029, punto 3; B3).
   - El rango no tiene tope (P6): el cálculo recorre solo los días reservables, así que un rango de años cuesta lo
     mismo que el horizonte.
4. **Un turista lee solo sus reservas** (A1): `GET /reservas/mias?group=`, con el guard de turista. Cuatro grupos, y
   cada reserva en uno solo (B11): `upcoming`, las vivas cuyo día es hoy o posterior; `past`, las vivas de ayer o
   antes; `cancelled`, las canceladas; `expired`, las que vencieron sin pagar. Sin `group`, `upcoming` (P8). Las
   próximas, de la más cercana a la más lejana; las demás, de la más reciente a la más antigua; el id desempata.
5. **Un admin o un superadmin lista las reservas de la plataforma** (B9): `GET /reservas/`, con el guard de admin.
   Cinco filtros opcionales que se combinan: `cedula` (también la de una cuenta en la papelera, B8), `service_id`,
   `status` (los cuatro estados reales y `live`, B14), el rango del día del servicio (`date_from`, `date_to`) y el
   del día de creación (`created_from`, `created_to`), en el que un día es un día de Colombia (B15). Un filtro que no
   encuentra nada responde `[]` (B12). De la más nueva a la más antigua, por id. Cada reserva lleva la cédula de su
   turista y `tourist_deleted_at`, que dice si esa cuenta está en la papelera (B13); nunca el id de la cuenta (B6).
6. **Los dos listados llevan el nombre del paquete** (E1; David, 14 dic). Cada reserva de `GET /reservas/mias` y de
   `GET /reservas/` lleva, además de `service_id`, `service_name`: el nombre actual del paquete, leído por la
   relación de la reserva con su paquete, como la cédula se lee de su turista; no es una copia hecha al reservar, y
   no hay columna ni migración. Sale también de un paquete inactivo o en la papelera. Solo el nombre: la fila no
   dice en qué estado está el paquete ni lleva otro dato suyo. Por qué: A4 dice cómo se pinta el identificador del
   paquete (`paq_001` a partir del id), no que una reserva se muestre sin el nombre de lo reservado; y si el paquete
   se desactivó o se borró, el turista no tiene de dónde leer su nombre, porque el catálogo solo lista los activos y
   `GET /servicios/{id}` no existe. Qué reservas vivas quedan en un paquete desactivado o borrado es de
   `(backlog BE-71)`.
7. **Reservas por estado** (BE-18): `GET /reservas/por-estado`, con el guard de admin, responde las cuatro cuentas
   (`pending`, `confirmed`, `cancelled`, `expired`), cero incluido, con el estado real, y un período opcional de días
   de creación en Colombia (P7). Los ingresos y la proporción de pagadas son `(backlog BE-75)`.
8. **Paginación:** `limit` (20 por defecto, de 1 a 100) y `offset`, como `GET /auditoria/`, sobre un orden total
   (P4).
9. **La forma de una consulta es del DTO.** Los parámetros de cada ruta viven en un modelo de Pydantic que FastAPI
   lee de la cadena de consulta; un rango que termina antes de empezar, un valor desconocido de `group` o de `status`
   y un `limit` fuera de sus límites son 422, como ADR-0027 (punto 6) trata la forma de una franja (B7, B15).
10. **Ninguna respuesta de estas rutas cambia `POST /reservas/`** (P2): sus claves siguen siendo las de ADR-0028,
    punto 13. Las listas llevan además `created_at` (B5) y `service_name` (punto 6) en sus propios DTO de salida.
11. **Sin índices nuevos en este ítem** (P3): las consultas se resuelven con la tabla y los dos índices parciales que
    ya existen; el índice sobre `user_id` que BE-19 dejó para este ítem espera a que el volumen lo pida.

## Consecuencias

- **Contrato nuevo, aditivo:** cuatro rutas `GET`; ninguna respuesta existente cambia. Los nombres de las rutas van
  en español, como sus vecinas, y los de sus parámetros y valores en inglés, como todos los parámetros y campos que
  ya existen (P8).
- La columna `status` puede decir `pending` de una reserva que las respuestas muestran `expired`. Quien consulte la
  tabla a mano decide con ADR-0028, punto 7.
- Lo que la suite sobre SQLite no ve (la comparación de horas en SQL del estado real, los límites del día de creación
  y `count(*) FILTER`) lo prueba David contra PostgreSQL antes del PR (BE-31).
- Un id que existe y uno que no se distinguen en el calendario por 200 frente a 404, también en un paquete inactivo;
  la papelera responde como un id que no existe.
- El cliente (`(backlog FE-13)`) pide meses enteros sin conocer el "hoy" del servidor, y muestra "PRÓXIMAMENTE"
  cuando el calendario responde `[]` (A7).
- El nombre que muestran las reservas es el actual: si un admin renombra un paquete, todas sus reservas, también las
  pasadas, muestran el nombre nuevo (punto 6).

## Alternativas consideradas

1. **Vencer al calcular disponibilidad** (ADR-0002 al pie de la letra). No elegida por David (B1): un `GET` anónimo
   escribiría en la base y dejaría filas de `system`, y la lectura por la hora ya da el mismo calendario.
2. **Un addendum a ADR-0002 o a ADR-0028.** No cabe: invertir un punto de ADR-0002 y ampliar ADR-0028 a lo que su
   punto 15 dejó fuera son ADR nuevos (ADR-0009, punto 3).
3. **Rechazar con 409 el calendario de un paquete inactivo, o con 404** (P5). Medidas: cambian solo esa respuesta;
   no elegidas porque el calendario responde qué días se pueden reservar y la respuesta verdadera es "ninguno".
4. **Un tope al rango del calendario** (P6), como el de 366 franjas de ADR-0027. Medido; no elegido porque el
   cálculo ya está acotado por el horizonte.
5. **`created_at` en la respuesta de `POST /reservas/`** (P2). Medida: caen cinco tests que comparan la respuesta
   exacta del alta, cuyas claves David aceptó el 11 dic.
6. **Un índice sobre `user_id`** (P3). Medido en SQLite con 100 000 reservas: la página del turista baja de unos
   9 ms a menos de 1 ms. No elegido para el MVP: pide migración y la tabla es pequeña.
7. **Los listados sin el nombre del paquete (solo `service_id`), con el nombre copiado al reservar o con el estado
   del paquete** (E1). No elegidas por David: sin el nombre, el turista no sabe qué reservó cuando el paquete ya no
   está en el catálogo; la copia pediría una columna y una migración y no es lo que David pidió; y el estado del
   paquete en la fila es de `(backlog BE-71)`.

## Evidencia

- Medido en copias del repositorio (plan de BE-17, "Qué medí y qué no"): la suite con los casos de este ADR, los
  mutantes de cada regla, las alternativas de código de P2 a P8 y las sondas de FastAPI, Pydantic y SQLAlchemy.
- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
