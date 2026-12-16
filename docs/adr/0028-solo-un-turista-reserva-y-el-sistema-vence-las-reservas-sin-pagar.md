# ADR-0028 — Solo una cuenta de turista reserva, con una reserva sin pagar a la vez, y la reserva que vence la da por vencida el sistema

- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70). **Superado parcialmente por ADR-0032**
  (16 dic 2026): la primera frase del punto 8 ("no hay tarea programada"), la alternativa 4 y, por su addendum del
  mismo día, tres frases de los puntos 8 y 9 que cuentan solo con la creación para marcar y auditar un vencimiento.
  El resto sigue vigente, también el barrido de cada creación.
- **Propuesta:** Claude, `plan-redactor` (11 dic 2026), sobre las decisiones de David en la fila BE-70 del backlog
  (30 nov a 10 dic) y en la adenda de la verificación (11 dic, 10:02 y 10:53), y las propuestas P1 a P8 del plan
- **Ubicación en el repo:** `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md`
- **Supersede parcialmente:** ADR-0002, en "hecha por un usuario" (su "Decisión (resumen)"): una reserva la hace una
  cuenta de turista. El resto de ADR-0002 y su addendum siguen vigentes; el punto 8 de abajo dice cómo se cumple aquí
  su expiración perezosa.
- **Origen:** backlog BE-70 (con BE-13 y A3, sin plan propio); `docs/deuda/BE-70/verificacion.md` (adenda,
  decisiones A1 a A16 y B2 a B7; propuestas C1 a C9); `docs/deuda/BE-70/plan.md`. Relación: ADR-0002 y su addendum,
  ADR-0009 (punto 3: estrechar una decisión es un ADR nuevo), ADR-0012 (un guard por regla de solo rol), ADR-0013
  (tres campos de `Settings`), ADR-0021 (qué se audita), ADR-0022 y ADR-0023 (la marca de correo verificado),
  ADR-0024 (el router arma la respuesta), ADR-0026 (borrar no borra reservas), ADR-0027 (hoy en Colombia y el
  horizonte de 365 días), ADR-0029 (los códigos), ADR-0030 (la transacción).

## Contexto

ADR-0002 fijó el modelo: un paquete en una fecha, una reserva viva por fecha, el precio congelado y una ventana de
pago tras la cual una `pending` vence de forma perezosa, "antes de crear una reserva [...] para ese paquete y fecha".
BE-19 creó la tabla y nada la escribía. BE-70 es la ruta que la escribe, y David decidió, del 30 nov al 11 dic:
quién reserva (solo un turista, A2), desde cuándo y hasta cuándo (A3, B2), cuántas sin pagar a la vez (A6), qué pasa
con quien deja vencer varias (A7), qué se registra y quién figura como autor de un vencimiento (A9, B4), y que las
escrituras van juntas (A8, B1). Le quedó al plan un hueco que él mismo señaló: con la expiración perezosa de ADR-0002,
una reserva que vence a las 10:30 sigue diciendo `pending` si nadie vuelve a pedir ese paquete y esa fecha, y cada
lector tendría que acordarse de vencerla. Y un choque: con un índice que da a cada turista una sola `pending`, una
suya vencida que nadie venció le impediría reservar cualquier otra cosa.

## Decisión

1. **Solo una cuenta de turista activa reserva.** El guard `get_current_tourist_user` (alias `TouristDep`) responde
   403 a un admin o a un superadmin: no reservan con su cuenta administrativa. Estrecha "hecha por un usuario" de
   ADR-0002. La única puerta es `is_active`, como en el login: un turista activo que nunca verificó su correo reserva
   (B6). **Riesgo declarado:** un aviso sobre su reserva (las cancelaciones de BE-71 y BE-72) puede ir a un correo que
   nadie probó. Por el registro normal nadie llega a ese estado (ADR-0022: el enlace activa la cuenta); solo una cuenta
   activada a mano por un admin `(backlog BE-63)` o una anterior a BE-50, que son de prueba. Exigir la marca al
   reservar es la mitad de `(backlog BE-62)`, que está en `B-FUTURO`, y su rechazo no tendría salida en el cliente
   hasta FE-18.
2. **La fecha:** desde hoy más `min_lead_days` del paquete (hoy, 1 en todos) hasta hoy más `OFFER_HORIZON_DAYS`
   (365, el mismo borde que ADR-0027), con hoy la fecha de Colombia (`colombia_today`, UTC−5 fijo). Nadie reserva
   para el mismo día, ni congela el precio de hoy en una fecha a más de un año.
3. **El paquete:** existe y no está en la papelera (uno en la papelera responde 404, igual que un id que no es de
   ningún paquete: ADR-0029, punto 3); está activo (guardia de BE-13); y ofrece la fecha: en `always` sin
   franjas, cualquier día; en `date_ranges`, los días de sus franjas. Un paquete mal formado (`always` con franjas,
   `date_ranges` sin ellas) no ofrece ninguno.
4. **Lo que se guarda:** `pending`; `total_amount` y `party_size_snapshot` copiados del paquete; `expires_at`, ahora
   más `RESERVATION_PAYMENT_MINUTES` (campo de `Settings`, 30 por defecto, mayor que cero). La respuesta da la hora de
   vencimiento y ningún texto dice la duración.
5. **Una reserva sin pagar a la vez por turista, en toda la plataforma** (A6). Lo garantiza la base con el índice
   único parcial `uq_reservation_one_pending_per_user` (`user_id` donde `status = 'pending'`), con la misma
   condición en PostgreSQL y en SQLite (BE-31), creado en la migración `b70a4c1e2d93`.
6. **La espera** (A7): quien dejó vencer `UNPAID_RESERVATIONS_LIMIT` reservas sin pagar (3) en las últimas
   `UNPAID_RESERVATIONS_WINDOW_HOURS` horas (24) no crea otra, y vuelve a poder cuando la más antigua sale de esa
   ventana. Se cuenta por `expires_at` dentro de (ahora − ventana, ahora] y estado `pending` o `expired`, no por el
   estado `expired`. **Límite declarado:** no frena a quien abre varias cuentas.
7. **Una reserva viva** es la `confirmed`, o la `pending` cuyo `expires_at` es posterior a ahora. Es la única
   definición (`_holds_its_date`, en `app/repositories/reservation_repository.py`): una `pending` cuyo plazo terminó
   no tiene ninguna fecha, la haya marcado alguien `expired` o no. Todo lector decide con ella.
8. **Quién vence (P1):** no hay tarea programada. Cada creación de una reserva marca `expired`, en su transacción y
   antes de insertar, **todas** las `pending` de la plataforma cuyo plazo terminó, de cualquier turista y paquete
   (un `UPDATE … RETURNING`). Así se cumple, y se amplía, la expiración perezosa de ADR-0002: vence también las del
   propio turista, que de otro modo chocarían con el índice del punto 5. Entre el vencimiento y la siguiente creación
   la tabla dice `pending` con un `expires_at` pasado: la aplicación lo lee con el punto 7, y quien consulte la tabla
   a mano, también. El vencimiento solo queda escrito cuando la creación que lo hizo se confirma: una que termina en
   rechazo lo deshace con su `rollback()` (punto 11).
9. **El autor de un vencimiento es `system`** (`SYSTEM_ACTOR`, B4), el primer autor de auditoría que no es una
   persona; ninguna cédula puede ser ese texto (solo dígitos). Cada reserva vencida deja una fila `UPDATE` con
   `{"status": {"old": "pending", "new": "expired"}}` (ADR-0021). La fila se escribe cuando una creación la descubre,
   que puede ser horas después; la hora real del vencimiento es el `expires_at` de la reserva. OWASP distingue las dos
   ("the event timestamp may be different to the time of logging") y admite como autor "human or machine user".
10. **El alta deja una fila `CREATE`** con la cédula del turista como autor y la reserva tal como se guardó
    (ADR-0021, punto 6): `service_id`, `reservation_date`, `status`, `total_amount`, `party_size_snapshot` y
    `expires_at`. La reserva guarda quién (`user_id`) y cuándo (`created_at`, que llena la base).
11. **Vencer, insertar y auditar van en una transacción** (A8, ADR-0030). Los dos índices deciden las dos últimas
    reglas. Si uno rechaza la inserción, se deshace todo, también los vencimientos de esa petición (se repiten en la
    siguiente), y se pregunta a la base cuál fue, sin leer el texto del error (SQLite nombra las columnas y
    PostgreSQL el índice): primero si el turista tiene una reserva sin pagar viva, después si la fecha está tomada. Si
    no es ninguna de las dos, el error sigue hasta el handler genérico (409).
12. **Orden de las comprobaciones (P4):** el paquete existe (404) → la fecha (400) → el estado del paquete (409) → la
    espera (409) → [vencer e insertar] → la reserva sin pagar del turista (409) → la fecha tomada (409). Con dos
    reglas rotas a la vez, responde la primera; en particular, la del propio turista antes que la de otra persona.
13. **Cómo se muestra una reserva (P5):** con la cédula de su turista, nunca con su id (A13). `POST /reservas/`
    recibe `{"service_id", "reservation_date"}` y responde 201 con `id`, `service_id`, `cedula`,
    `reservation_date`, `status`, `total_amount`, `party_size_snapshot` y `expires_at`.
14. **El recorte de franjas (A10, P6):** `PUT /servicios/{id}` responde además `reservations_left_outside`: las
    reservas vivas del paquete, de hoy en adelante, en fechas que ya no ofrece, por fecha, con `id`, `cedula`,
    `reservation_date` y `status`. No toca ninguna ni escribe nada; es el estado después de la edición, así que una
    reserva que dejó fuera una edición anterior sale otra vez. Qué hace ASOPRADO con ellas es `(backlog BE-71)`.
15. **Fuera de este ADR:** cancelaciones (BE-71, BE-72), pagos (BE-16), la consulta de disponibilidad y el historial
    (BE-17), la dirección IP (BE-76) y el cliente (FE-13).

## Consecuencias

- **Contrato nuevo:** `POST /reservas/` (201, 400, 401, 403, 404, 409, 422) y una clave más en la respuesta de
  `PUT /servicios/{id}`; ninguna respuesta existente pierde nada.
- **Lo que solo ve PostgreSQL** lo prueba David a mano antes del PR (BE-31): dos peticiones simultáneas por la misma
  fecha, el `UPDATE … RETURNING` de dos creaciones a la vez y las comparaciones de hora en SQL (SQLite guarda las
  fechas con hora como texto sin zona; la aplicación escribe siempre UTC).
- **Mientras exista `B-PAGOS` sin hacer, toda reserva vence.** En las pruebas a mano, la cuarta reserva de un turista
  en 24 horas choca con la espera: los tres campos de `Settings` se cambian en el `.env` local.
- La tabla puede decir `pending` de una reserva que ya venció. Métricas, listados y pagos (BE-16, BE-17, BE-72)
  deciden con el punto 7; un informe hecho con SQL a mano, también.
- Un turista que no paga queda bloqueado por su propia reserva hasta que vence (punto 5). Sin cancelaciones
  (BE-72), no puede liberarla antes.
- El panel de auditoría muestra `system` donde espera una cédula (FE).

## Alternativas consideradas

1. **El guard de usuario y una regla en el servicio** (`if role != tourist`). Rechazada: es una regla de solo rol y
   va en un guard (ADR-0012, punto 1).
2. **Exigir el correo verificado para reservar** (B6). No elegida por David: es la mitad de BE-62 y el cliente no
   tendría cómo resolverlo hasta FE-18.
3. **Vencer solo las de ese paquete y esa fecha, y las del propio turista** (ADR-0002 al pie de la letra, más lo que
   pide el índice del punto 5). Medida (P1): falla el caso de las 10:30, donde la reserva vencida de otro paquete
   sigue `pending` y sin fila de auditoría, y los dos tests del repositorio que fijan el barrido de toda la
   plataforma; el punto 7 la lee bien, pero su fila de vencimiento puede no escribirse nunca.
4. **Una tarea programada** (un comando `python -m app.cli…` que corre cada pocos minutos). No elegida: ningún
   entorno tiene dónde programarla, ADR-0002 escogió no tener scheduler, y entre dos corridas la tabla sigue
   diciendo `pending`: los lectores necesitarían el punto 7 igual. No entra en BE-70: es la fila
   `(backlog BE-82)`, en `B-FUTURO`, que pedirá un ADR nuevo, porque ADR-0002 dice que no hay scheduler.
5. **Comprobar en el servicio la reserva sin pagar y la fecha tomada antes de insertar**, y traducir la colisión solo
   en carrera (P4). Medida: mismas respuestas, pero el camino de la traducción solo lo recorre una carrera, que la
   suite sobre SQLite no produce; con las comprobaciones previas, quitar la traducción entera deja la suite en verde.
6. **429 para la espera:** ver ADR-0029.
7. **El id del turista en la respuesta.** Rechazada por David (A13).

## Evidencia

- Medido en copias del repositorio (plan de BE-70, "Qué medí y qué no"): la suite con los casos de este ADR, los
  mutantes de cada regla y las alternativas 3 y 5.
- OWASP, Logging Cheat Sheet, "Event attributes"
  (https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), leída entera el 11 dic 2026.
- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
