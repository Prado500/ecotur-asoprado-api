# ADR-0034 — El pago de una reserva pasa por un puerto de dos sentidos, cada intento queda guardado y un pago que ya no puede confirmar queda por devolver

- **Estado:** aceptado (David, 18 dic 2026, al aprobar el plan de BE-16). **Superado parcialmente por ADR-0035**
  (21 dic 2026): el puerto puede decir que un aviso no es de un pago, la pasarela puede ser Wompi, y la firma de Wompi
  cubre algunos valores del cuerpo y se comprueba después de interpretarlo. **Y por ADR-0036** (22 dic 2026): una
  referencia puede tener varias filas, una por transacción de la pasarela; cada transacción cuenta una vez, también la
  que llega sobre una referencia que ya tiene resultado; y dos frases del punto 11 que David midió falsas. **Y por
  ADR-0046** (30 dic 2026): la petición del puerto lleva también el id de la reserva. El resto sigue vigente.
- **Propuesta:** Claude, `plan-redactor` (18 dic 2026), sobre las decisiones de David en la fila BE-16 del backlog y en
  las que la citan (30 nov a 3 dic), en la adenda de la verificación (18 dic, de las 10:36 a las 11:31: A1 a A13 y B1
  a B9), las propuestas P1 a P12 del plan y la enmienda E1 del plan (18 dic, de las 14:30 a las 15:17), donde David
  decidió sobre ellas y fijó un solo intento de pago abierto por reserva
- **Ubicación en el repo:** `docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md`
- **Supersede parcialmente:** ADR-0002, en la primera transición de su "Máquina de estados" (`pending` —pago
  aprobado→ `confirmed`): un pago aprobado confirma una `pending` solo si todavía se puede pagar (punto 8), y también
  puede confirmar una reserva vencida (punto 8). El resto de ADR-0002 y su addendum siguen vigentes.
- **Complementa, sin superseder:** ADR-0028 (punto 7: la definición de reserva viva no cambia; ver Consecuencias),
  ADR-0029 (los códigos), ADR-0030 (la transacción), ADR-0021 (la auditoría) y ADR-0026 (borrar no borra lo que cuelga
  de una reserva).
- **Origen:** backlog BE-16; `docs/deuda/BE-16/verificacion.md` (y su adenda del 18 dic); `docs/deuda/BE-16/plan.md`.
  Relación: ADR-0002 (el "ADR de pagos, pendiente" de su sección "Fuera de alcance" es este), ADR-0009 (punto 3: una
  transición nueva en una máquina de estados aceptada es un ADR nuevo), ADR-0012 (guard de turista; ruta pública),
  ADR-0013 (dos campos de `Settings`), ADR-0024 (el router arma la respuesta), ADR-0025 (contrato aditivo), ADR-0031
  (las consultas muestran el estado real), ADR-0032 (la tarea que vence las reservas).

## Contexto

ADR-0002 fijó que una `pending` pasa a `confirmed` con el pago aprobado y dejó la pasarela para "el ADR de pagos,
pendiente". Hasta BE-16 nada escribía `confirmed`. El dinero pasa por un tercero que avisa después: Wompi manda el
resultado final de una transacción por un evento firmado y, si no recibe un 200, lo manda otra vez a los 30 minutos, a
las 3 horas y a las 24 horas. Ese aviso puede llegar tarde, dos veces o a la vez que la tarea que vence las reservas
(ADR-0032) o que la creación de otra reserva en la misma fecha. David decidió, del 30 nov al 18 dic, qué no se paga
(un paquete desactivado o en la papelera, una fecha que salió de la franja, una reserva cuyo plazo terminó), qué se
guarda (cada intento, también el rechazado, con su hora y su resultado: el caso de la turista rechazada a las 10:05,
aprobada a las 10:20, que reclama dos débitos), quién paga (solo el turista dueño), cuántos intentos puede tener
abiertos una reserva (uno) y qué pasa con el aviso que llega cuando la reserva ya no se podía pagar (queda por
devolver; una reserva vencida se confirma solo si su paquete sigue ofreciendo su fecha y ninguna otra reserva viva la
tiene). El código no tenía ningún puerto ni adaptador: el único precedente de integración externa es una clase concreta
en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.

## Decisión

1. **Un puerto de dos sentidos** (A1): `PaymentGateway`, en `app/services/payment_gateway.py`, con
   `start_payment(PaymentRequest) -> Checkout` (preparar el pago de un intento) e
   `interpret_event(headers, body) -> PaymentEvent` (comprobar que un aviso viene de la pasarela y leerlo). La petición
   lleva la referencia, el monto y la hora en que termina el plazo de la reserva (P9: Wompi admite una hora límite,
   `expiration-time`, que muestra al turista una cuenta atrás; su página no dice qué pasa con un pago que se intenta
   después de esa hora, y comprobarlo es de `(backlog BE-27)`). El evento lleva la referencia, el id de la transacción
   en la pasarela, el resultado, el monto cobrado y el medio de pago. El servicio de pagos solo conoce el puerto.
2. **Los adaptadores viven en `app/adapters/`** (P2), una capa del contrato de capas de import-linter entre
   `app.api | app.cli` y `app.services`: un adaptador importa el puerto que implementa, y ningún servicio importa un
   adaptador. El contrato que prohíbe FastAPI y Starlette a los servicios se lo prohíbe también a los adaptadores:
   reciben las cabeceras como un `Mapping` y el cuerpo como bytes. Qué adaptador responde lo dice
   `Settings.payment_gateway` (`PAYMENT_GATEWAY`, A13), que hoy solo admite `fake`: cualquier otro valor detiene la
   aplicación al arrancar. `(backlog BE-27)` añade `wompi`.
3. **El adaptador falso** (`FakePaymentGateway`, P2) no usa la red ni cobra. Su página de pago es
   `https://pasarela-falsa.invalid/pagar/<referencia>`, de un dominio que nunca resuelve. No decide el resultado: quien
   simula el pago lo elige, y `notice` arma el aviso que la pasarela mandaría, con la forma del `transaction.updated` de
   Wompi y firmado con un HMAC-SHA256 del cuerpo entero con `PAYMENT_EVENTS_SECRET`, en la cabecera `X-Event-Checksum`.
   Así notifica sin red: la suite, o quien prueba a mano, manda ese aviso al webhook. El secreto es un campo obligatorio
   de `Settings`, sin valor por defecto.
4. **Una fila por intento** (A6, A9; P1): la tabla `payment_attempts` guarda cada intento de pago de una reserva, el
   rechazado también, con `reference` (la que la aplicación da a la pasarela), `status` (`pending`, `approved`,
   `declined`, `voided` o `error`), `amount` (el precio congelado de la reserva), `gateway_transaction_id`,
   `payment_method`, `refund_due`, `created_at` (cuándo empezó) y `settled_at` (cuándo llegó su resultado). **La base
   garantiza:** que una referencia y una transacción de la pasarela se guardan una sola vez (índices únicos); que una
   reserva conserva un solo pago aprobado (`uq_payment_attempt_one_kept_approval`, índice único parcial sobre
   `reservation_id` donde `status = 'approved' AND NOT refund_due`, con la misma condición en PostgreSQL y en SQLite);
   que una reserva tiene a lo sumo un intento sin resultado (`uq_payment_attempt_one_pending`, índice único parcial
   sobre `reservation_id` donde `status = 'pending'`, con la misma condición en los dos dialectos: punto 6); que solo
   un pago aprobado puede quedar por devolver (`ck_payment_attempts_refund_only_if_approved`); que el monto
   es positivo (`ck_payment_attempts_amount_positive`); y que borrar una reserva no borra sus intentos (clave foránea
   `ON DELETE RESTRICT`, como ADR-0026). **El código decide** qué resultado toma un intento, cuándo queda por devolver y
   la hora. Lo que pide A7 (si se pagó, cuándo, con qué medio, en qué momento de su plazo) sale de estas filas y de la
   reserva; mostrarlo es `(backlog BE-77)`.
5. **Dos rutas** (P3): `POST /reservas/{reservation_id}/pagos`, con el guard de turista, responde 201 con
   `reference`, `status`, `amount`, `expires_at` y `checkout_url` cuando crea un intento, y 200 con el mismo cuerpo
   cuando devuelve el que espera su resultado (punto 6); y `POST /pagos/eventos`, pública, es el webhook.
6. **Iniciar un pago** (B4, B6, A10; P7) bloquea la fila de la reserva y comprueba, en este orden: que la reserva
   existe y es del turista que llama (404, con el mismo cuerpo para una reserva de otro turista que para un id que no
   existe: ADR-0029, puntos 3 y 4); que no está pagada, que no está cancelada y que su plazo no terminó, por la hora y
   no por la columna (409); y que su paquete no está en la papelera, está activo y ofrece su fecha (409). Los dos 409
   son `ReservationNotPayableError`. **Un solo intento abierto por reserva** (David, E1): si la reserva que pasa esas
   comprobaciones tiene un intento sin resultado, la llamada no crea otro; devuelve ese mismo, con su referencia y su
   página de pago, y no deja fila de auditoría, porque nada cambia (ADR-0021). Si no tiene ninguno, crea uno nuevo, con
   su referencia, y lo audita. Así, después de un rechazo, una anulación o un error, la siguiente llamada crea otro
   intento (B5) y los dos quedan guardados (A6); lo mismo después de un pago aprobado que quedó por devolver, mientras
   la reserva se pueda pagar (punto 8). Una reserva que ya no se puede pagar responde su 409 tenga o no un intento
   abierto. Las razones de David: en una demostración, quien pulse "Pagar" dos veces no debe llevarse la impresión de
   una pasarela de juguete; cada pago redundante abriría una devolución; y nadie debe poder abrir intentos sin límite.
7. **El aviso** (P3, P4): el webhook lee el cuerpo tal como llegó, porque la firma lo cubre, y el adaptador la
   comprueba antes de leer nada. Un aviso sin firma válida, o que no se puede leer, responde 400
   (`InvalidPaymentEventError`) y no escribe nada. Todo aviso firmado responde 200, también el repetido, el de un
   intento que nadie empezó y el de una transacción que no terminó, porque la pasarela reintenta lo que no recibe un 200.
   **Idempotencia:** cuenta el primer resultado final de cada intento; un intento que ya tiene resultado no cambia, y
   su transacción no puede guardarse en otro (índice único).
8. **Qué hace un pago aprobado** (A3, B1 a B3; P6, decidida por David en E1). Confirma la reserva si el monto cobrado
   es el del intento, la reserva está `pending` o `expired`, y su paquete no está en la papelera, está activo y ofrece
   su fecha. **Una reserva vencida** (B1) se confirma solo si su paquete sigue ofreciendo su fecha y ninguna otra
   reserva viva la tiene; lo segundo lo decide el índice `uq_reservation_active_service_date`. Para David no son dos
   reglas que se cruzan sino dos escenarios distintos: en uno el paquete estuvo siempre activo y en el otro no, y "por
   algo el admin habrá desactivado el paquete". **Excepción declarada** (David, E1): una reserva vencida cuyo día ya es
   hoy o ya pasó, en Colombia, no revive, aunque su fecha esté libre y su paquete la ofrezca; de no ser por la poca
   antelación, reviviría. Nadie reserva para el mismo día (ADR-0028, punto 2), y la pasarela reintenta un aviso hasta 24
   horas después. En cualquier otro caso el intento queda `approved` y marcado `refund_due`, y la reserva no cambia:
   una reserva ya pagada, una cancelada, una cuyo paquete se retiró o cuya fecha salió de la franja, un monto distinto,
   o una vencida cuyo día ya llegó o cuya fecha tomó otra. Un segundo pago aprobado de una reserva ya pagada queda por
   devolver: con el punto 6 no tiene un camino normal, y la regla y su índice quedan como red. Un intento rechazado,
   anulado o con error guarda su resultado y deja la reserva como estaba (B5).
9. **Concurrencia** (P4): el aviso bloquea la fila del intento y después la de la reserva (`SELECT … FOR UPDATE`, con
   la copia de la sesión reemplazada por la guardada). En PostgreSQL, un segundo aviso del mismo intento espera y
   después lo encuentra con resultado; la tarea que vence y la creación de otra reserva esperan a la fila de la reserva,
   o la encuentran ya vencida. Cuando el índice de fechas rechaza la confirmación, se deshace todo y el aviso se aplica
   otra vez sin confirmar, como pago por devolver, sin leer el texto del error (el patrón de ADR-0028, punto 11: es el
   único índice que esa escritura puede romper). Sin `SAVEPOINT`. Iniciar un pago bloquea solo la reserva y lee el
   intento abierto sin bloquearlo, para no invertir ese orden: dos llamadas a la vez las ordena el bloqueo de la
   reserva, y la segunda encuentra el intento de la primera.
10. **Auditoría** (ADR-0021; P8): iniciar un pago deja un `CREATE` del intento con la cédula del turista y el intento
    como se guardó (`reservation_id`, `reference`, `status`, `amount`). El resultado deja un `UPDATE` del intento, de
    autor `system`, con lo que cambió (`status`, `gateway_transaction_id`, `payment_method`, `settled_at` y, si
    queda por devolver, `refund_due`). Una confirmación deja además un `UPDATE` de la reserva, de autor `system`, con
    `{"status": {"old": "pending" o "expired", "new": "confirmed"}}`. Un intento rechazado no cambia la reserva y no
    deja fila de reserva. Devolver el intento abierto no deja ninguna fila. La pasarela no es una persona: su autor es
    `system`, como el de un vencimiento (ADR-0028, punto 9).
11. **Límites declarados.** Hasta `(backlog BE-71)` nadie devuelve de forma automática un pago marcado `refund_due`
    (B1). Un cambio posterior del resultado de una transacción no se aplica: cuenta el primero (Wompi tiene una
    operación para anular una transacción con tarjeta, "only available for certain statuses": su página no dice
    cuáles). Si la pasarela avisara de otra transacción con una referencia que ya tiene resultado, tampoco: Wompi no
    deja usar dos veces una referencia. No hay lista de direcciones permitidas: la firma es la única prueba de origen.
    Un intento abandonado (nadie pagó ni llegó aviso) se devuelve en la llamada siguiente mientras la reserva se pueda
    pagar; queda `pending` para siempre el de una reserva que ya no se puede pagar (vencida, cancelada o de un paquete
    retirado). Con el adaptador falso nadie cobra: que no se cobre dos veces sobre una misma referencia lo impide la
    pasarela real, y comprobarlo en su entorno de pruebas es de `(backlog BE-27)`. Con una pasarela real, si un pago se
    rechaza y su aviso tarda en llegar, el intento sigue abierto con una referencia que ya se usó: el turista no puede
    volver a pagar hasta que el aviso llegue o su reserva venza (leído en las páginas de Wompi, sin probar). Lo que este
    ADR dice de Wompi sale de su documentación tal como estaba el 18 dic 2026: cuando esa información se vaya a usar, si
    tiene sentido se vuelve a consultar o se amplía, para contar con la más reciente de la fuente (David, 18 y 19 dic
    2026). SQLite no bloquea filas: lo concurrente lo prueba David contra PostgreSQL.
12. **Fuera de este ADR:** el adaptador de Wompi (BE-27), devolver dinero y las cancelaciones (BE-71, BE-72, BE-85),
    los ingresos (BE-75), la consulta completa de una reserva (BE-77) y el cliente (FE-13).

## Consecuencias

- **Contrato nuevo, aditivo** (ADR-0025): dos rutas; ninguna respuesta existente cambia, ningún commit lleva `!`.
- **Variable nueva y obligatoria:** sin `PAYMENT_EVENTS_SECRET` la aplicación no arranca. Cada entorno (`develop`,
  `staging`, `main`) la necesita antes de recibir este código, con un valor propio que nadie más conozca: quien lo
  conozca puede confirmar reservas sin pagar mientras el adaptador sea el falso.
- **Una reserva vencida puede volver a tener su fecha.** ADR-0028, punto 7, se sigue leyendo igual: una reserva vencida
  no tiene fecha mientras siga vencida; si un pago la confirma, desde ese instante es viva. Medido: una reserva revivida
  sale `confirmed` en las cuatro consultas de ADR-0031, ocupa su día en el calendario y deja de contar en la espera por
  reservas sin pagar (ADR-0028, punto 6).
- **Un pago por devolver es dinero recibido sin servicio:** hasta BE-71, alguien de ASOPRADO tiene que verlo y
  devolverlo a mano; hoy solo lo dice la tabla (`refund_due`) y su fila de auditoría.
- El orden fijo de los bloqueos (intento, después reserva) es el que evita que dos avisos se esperen el uno al otro; un
  código nuevo que bloquee las dos filas lo respeta.
- **Pulsar "Pagar" otra vez antes del resultado lleva a la misma página:** el cliente trata el 200 y el 201 igual. Un
  intento abandonado no deja la reserva sin salida: se vuelve a ofrecer mientras la reserva se pueda pagar.
- Lo que la suite sobre SQLite no ve (los bloqueos, dos avisos a la vez, un aviso a la vez que la tarea, el índice que
  rechaza en PostgreSQL) lo prueba David antes del PR (BE-31).

## Alternativas consideradas

1. **Columnas de pago en la reserva, o una fila de pago por reserva que se actualiza** (P1). No elegida: no guarda el
   intento rechazado de las 10:05 junto al aprobado de las 10:20 (A6). Medida: con una fila por reserva fallan quince
   pruebas, entre ellas la del intento rechazado seguido del aprobado y las de un intento nuevo después de un resultado.
2. **El puerto y el adaptador en `app/core/`, como el almacenamiento** (P2). No elegida: fuera de los contratos, un
   servicio podría importar el adaptador sin que import-linter lo note. Medido.
3. **`SAVEPOINT` para que el índice rechace solo la confirmación** (P4). No elegida: con el controlador `sqlite3` en su
   modo de transacciones heredado, un `SAVEPOINT` emitido antes de cualquier escritura no participa de la transacción y
   su `RELEASE` confirma; en la suite, la confirmación quedaba aunque la transacción se deshiciera. Medido. Arreglarlo
   pide cambiar cómo abre transacciones el motor de toda la suite, y ese cambio, medido, la deja sin hacer cumplir las
   claves foráneas.
4. **Responder 404 a un aviso de un intento que no existe, 401 a uno sin firma o 202 a todos** (P3). No elegidas: la
   pasarela reintentaría un aviso que nunca podrá aplicarse; el 401 de la aplicación pide un token `Bearer`; Wompi solo
   da por entregado un 200. Medidas.
5. **Confirmar una reserva vencida con la fecha libre aunque su paquete se haya retirado o su fecha haya salido de la
   franja** (P6). No elegida: lo decidió David, con su razón: "por algo el admin habrá desactivado el paquete". Medida.
6. **Sin filas de auditoría para los intentos: la tabla es su propio registro** (P8). No elegida: el alta y el cambio de
   un intento son un alta y un cambio de estado (ADR-0021). Medida.
7. **403 para la reserva de otro turista** (P7). No elegida: deja ver qué reservas existen (ADR-0029, punto 4). Medida.
8. **Un intento nuevo en cada llamada** (la opción que el plan midió primero). No elegida por David (E1): cada pago
   redundante abriría una devolución y nadie tendría límite para abrir intentos. Medida.
9. **No dejar iniciar otro pago hasta que la pasarela responda** (la idea inicial de David). No elegida, por él: quien
   abre la página y la cierra sin pagar no recibe nunca un aviso, y la reserva vencería sin salida. No medida.

## Evidencia

- Medido en copias del repositorio (plan de BE-16, "Qué medí y qué no"): la suite con los casos de este ADR, los
  mutantes de cada regla y las alternativas 1 a 8.
- Wompi, "Events" (https://docs.wompi.co/en/docs/colombia/eventos/) y "Widget & Checkout Web"
  (https://docs.wompi.co/en/docs/colombia/widget-checkout-web/), leídas enteras el 18 dic 2026: el aviso
  `transaction.updated` con un estado final, el 200 que pide y sus tres reintentos, la firma SHA256 en el cuerpo y en
  `X-Event-Checksum`; "once a reference is used for a payment on your account, it will not be possible to use it
  again"; y el parámetro `expiration-time`.
  El planificador las da por leídas enteras, y no consta cómo las leyó. La sesión Mentor leyó entera la segunda el 18
  dic 2026 y la primera el 19 dic 2026: coinciden con lo dicho, con una precisión: el aviso llega cuando cambia el
  estado de una transacción, "usually to a final state".
- Stripe, "How PaymentIntents and SetupIntents work" (https://docs.stripe.com/payments/paymentintents/lifecycle),
  leída entera el 18 dic 2026: "Create the PaymentIntent as soon as you know the amount to charge so Stripe can record
  all attempted payments", y un intento rechazado deja el pago listo para intentarse otra vez.
  El planificador la da por leída entera, y no consta cómo la leyó; la sesión Mentor la leyó entera el 19 dic 2026, y
  la cita y la frase coinciden con la página.
- Para el intento único del punto 6, a petición de David, leídas por la sesión Mentor el 18 dic 2026 (la de Stripe
  entera y las dos de Wompi en extracto antes de que él decidiera; las tres enteras antes de que aprobara el plan):
  Stripe, "The Payment Intents API" (https://docs.stripe.com/payments/payment-intents; copia guardada del 14 dic 2026),
  que recomienda reutilizar el mismo pago cuando el proceso se interrumpe y se retoma, en vez de crear otro, y cuenta
  "No double charges" entre las ventajas de su modelo; Wompi, "Transactions"
  (https://docs.wompi.co/en/docs/colombia/transacciones/), donde la referencia es única por transacción, una repetida
  recibe un 422 "Duplicate reference" y toda transacción nace en `PENDING`; y la "Widget & Checkout Web" de arriba,
  donde la referencia única sirve también para evitar transacciones duplicadas por accidente. Ninguna de las tres
  recomienda impedir el reintento: apuntan a que el reintento use el mismo pago. Y ninguna dice qué ve el turista cuando
  la pasarela rechaza una referencia repetida: es de `(backlog BE-27)`. Estas páginas se vuelven a consultar cuando su
  información se vaya a usar (punto 11).
- Stripe, "Receive Stripe events in your webhook endpoint" (https://docs.stripe.com/webhooks), **en extracto** (el
  ejemplo de endpoint y las secciones "Event ordering", "Handle duplicate events" y "Verify events are sent from
  Stripe"), leída el 18 dic 2026: un aviso puede llegar más de una vez y en cualquier orden; se verifica la firma sobre
  el cuerpo sin tocar; una firma inválida responde 400.
- PostgreSQL 16, "13.2. Transaction Isolation" y "13.3. Explicit Locking"
  (https://www.postgresql.org/docs/16/transaction-iso.html, https://www.postgresql.org/docs/16/explicit-locking.html),
  **en extracto** (13.2.1 Read Committed y 13.3.2 Row-Level Locks), leídas el 18 dic 2026: un `UPDATE` o un
  `SELECT … FOR UPDATE` que encuentra la fila bloqueada espera a la otra transacción y vuelve a evaluar su condición
  sobre la versión nueva.
- SQLAlchemy 2.0.48, "Transactions with SQLite and the sqlite3 driver" (docstring de
  `sqlalchemy/dialects/sqlite/base.py`, en el código instalado), **en extracto**, leída el 18 dic 2026: "a new
  SAVEPOINT emitted before a BEGIN will function on its own but fails to participate in the enclosing transaction".
- RFC 2606 (https://www.rfc-editor.org/rfc/rfc2606), **en extracto** (sección 2), leída el 18 dic 2026: `.invalid` está
  reservado para nombres "that are sure to be invalid".
- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
