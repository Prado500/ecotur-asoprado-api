# ADR-0047 — El turista cancela su reserva, y la devolución se hace a mano y queda registrada

- **Estado:** aceptado (David, 30 dic 2026, al aprobar el plan de BE-72)
- **Propuesta:** Claude, `plan-redactor` (30 dic 2026), sobre las decisiones de David del 30 nov, del 1 dic y del 30 dic (secciones A
  y B de la adenda de la verificación de BE-72, y la enmienda E1 de su plan) y las consecuencias que leyó de ellas la sesión Mentor
- **Ubicación en el repo:**
  `docs/adr/0047-el-turista-cancela-su-reserva-y-la-devolucion-se-hace-a-mano-con-registro.md`
- **Supersede parcialmente:**
  1. ADR-0031, en el punto 5: `status` admite además `refund_pending`, que como `live` no es un estado (punto 9).
  2. ADR-0042: en el punto 1, que el detalle del turista lleva lo de su listado y los pagos; y en el punto 7, lo que lleva cada fila
     del admin. Los dos ganan la devolución (puntos 4 y 9).

  El resto de los dos sigue vigente.
- **Origen:** backlog BE-72; `docs/deuda/BE-72/verificacion.md`, con sus dos adendas, y `docs/deuda/BE-72/plan.md`. Relación: ADR-0002
  (ya preveía que el usuario cancela), ADR-0021 (la auditoría), ADR-0028 (la reserva viva y la espera), ADR-0029 (los códigos),
  ADR-0030 (la transacción), ADR-0034 (`refund_due` y el orden de los bloqueos), ADR-0035 (el adaptador sigue sin llamar a nadie),
  ADR-0037 (los términos), ADR-0040 (la política de datos) y ADR-0043 (el redondeo y las métricas).

## Contexto

Los términos prometían al turista cancelar su reserva y recibir el 80 % si lo hacía hasta 36 horas antes, "por la pasarela de pagos",
y ningún código lo hacía. Quien reservaba sin pagar y se arrepentía no podía reservar otra cosa hasta que su plazo venciera.

David probó la pasarela el 30 dic: Wompi solo anula el valor completo, y su operación de reembolsos no se puede usar hoy en su
cuenta. Quedaba devolver por fuera de la aplicación, y entonces nadie sabría desde ella a quién se le debe, cuánto, ni si ya se hizo.

## Decisión

1. **El turista cancela una reserva suya, pagada o sin pagar:** `PATCH /reservas/{reservation_id}/cancelar`, con el guard de turista. La
   reserva queda `cancelled` y su fecha, libre.
2. **Hasta las 23:59 del día anterior al de la reserva,** en hora de Colombia. El corte es de día y no de hora: sin él se podría
   cancelar un servicio ya recibido.
3. **Se devuelve el 80 % de lo pagado si cancela hasta 36 horas antes,** contadas hacia atrás desde las 23:59 del día anterior al de
   la reserva; después cancela igual y no se le debe nada. Para el día 3, el límite es el 1 a las 11:59, con ese minuto entero
   incluido. Lo pagado es `total_amount`, porque solo confirma una reserva un pago por ese valor. Se redondea a dos decimales con la
   regla de ADR-0043. Lo calcula una sola función, `refund_if_cancelled` (`app/services/reservation_cancellation.py`).
4. **El turista lo lee antes, en el detalle de su reserva:** `can_cancel` y `refund_if_cancelled`. Después de cancelar, `refund_amount` y
   `refunded_at` dicen cuánto se le debe y cuándo quedó hecho.
5. **Al confirmar envía el valor que leyó, en `expected_refund`.** Si ya no es ese, porque pasó el límite o entró un pago, recibe 409 y
   no se cancela nada: nadie cancela creyendo que recibe otra cantidad.
6. **Los códigos** (ADR-0029): 404, con el mismo cuerpo, para una reserva ajena y para una que no existe; 409 si ya está cancelada, si
   venció, por la hora y no por la columna, o si su día ya llegó.
7. **La devolución se hace a mano, con registro** (David). La aplicación anota cuánto se debe, congelado al cancelar; ASOPRADO lo
   devuelve por fuera. Vive en la reserva: `refund_amount`, `refunded_at` y `refund_receipt`. La base garantiza que el monto es mayor que
   cero, que solo lo tiene una cancelada, y que la fecha y el comprobante van juntos y solo donde hay monto. Una fila, una
   devolución. `refund_due` no cambia de significado: habla de un pago que no confirmó su reserva, y se debe entero.
8. **La marca un admin o un superadmin, con comprobante obligatorio** (David): `PATCH /reservas/{reservation_id}/devolucion`. Marcar dos
   veces, o una reserva a la que no se le debe nada, es 409. **No se puede desmarcar:** quien se equivoque pide ayuda al equipo de
   desarrollo.
9. **Un admin encuentra lo que se debe con `GET /reservas/?status=refund_pending`.** Cada fila lleva el monto, la fecha y el comprobante.
   Al turista no se le muestra el comprobante.
10. **Cada paso queda en la auditoría** (ADR-0021): la cancelación es un `UPDATE` de la reserva con la cédula del turista, que lleva el
    estado y lo que se debe; marcarla, otro, con la cédula del admin. Así se distingue de una cancelación de ASOPRADO.
11. **Cancelar y marcar bloquean solo la reserva.** El aviso de la pasarela bloquea el intento y después la reserva (ADR-0034, punto 9):
    como la cancelación no toca `payment_attempts`, ninguno puede quedarse esperando al otro.
12. **Los términos pasan a `borrador-2`:** su regla 2 dice hasta cuándo se cancela y que la devolución la hace ASOPRADO por fuera de la
    aplicación; y su regla 4, que borrar la cuenta no cancela las reservas, y que se cancelen antes. El texto lo autorizó David.
13. **La política de datos pasa a `borrador-3`** (ADR-0040, punto 2): su punto 3 dice que se guarda cuánto se debe, cuándo quedó hecha la
    devolución y el comprobante, que puede llevar la cuenta o el celular del turista. El texto lo autorizó David. Cambia antes de que
    ningún commit guarde esos datos.

## Consecuencias

- **Un turista puede tener tomada una fecha sin pagar nunca,** si reserva y cancela en bucle: una cancelada no cuenta para la espera de
  ADR-0028 (punto 6). David lo dejó "sin freno, declarado", por falta de tiempo `(backlog BE-107)`.
- **La misma regla vale para todas las cuentas,** también para las que no consta que aceptaron los términos. Es la respuesta a lo que
  ADR-0037 (punto 2) dejaba a este ítem.
- **Una reserva para mañana nunca da derecho al 80 %:** su límite pasó antes de reservarla. Una para pasado mañana, solo si se cancela
  antes de las 12:00 del día en que se hizo.
- **Quien reserva cerca de la medianoche para el día siguiente** puede llegar a las 00:00 sin haber pagado: todavía puede pagar, y ya no
  puede cancelar. Su cupo queda libre al vencer.
- **Quien dejó de ser turista no cancela,** como ya le ocurre al pagar.
- **Borrar la cuenta no cancela las reservas** (David). El cliente pide cancelarlas antes. No cubre a quien llame directo a la API ni a un
  admin que borre la cuenta de un turista. La reserva sigue ocupando su fecha: sin pagar, hasta que vence, salvo que un pago que quedó
  abierto se apruebe y la confirme; pagada, sin plazo. Y desde una cuenta borrada no se puede cancelar, porque no se puede entrar
  `(backlog BE-85)`.
- **Una reserva para hoy sigue activa y ya no se puede cancelar:** esa cuenta se borra con la reserva puesta, o al día siguiente.
- **Quien cancela una pagada y después borra su cuenta ya no puede leer cuándo quedó hecha su devolución.** A un admin le sigue saliendo
  entre las pendientes, con el nombre, el correo y la fecha en que se borró la cuenta.
- **Un pago que se aprueba después de cancelar** queda `approved` y `refund_due`, por el 100 %. Nadie lo devuelve hasta
  `(backlog BE-71)`.
- **Una anulación hecha en el panel de Wompi no cambia nada en la aplicación.** Para ella, la devolución es la que marca un admin.
- **Nada comprueba que el dinero se devolvió:** la prueba es el comprobante, y quién lo escribió está en la auditoría.
- **No se promete un plazo para devolver.** Lo decide ASOPRADO `(backlog BE-93)`.
- **Las métricas cambian solas:** una pagada que se cancela deja de sumar en `confirmed_amount` y baja la tasa. El 20 % que conserva
  ASOPRADO, o el 100 % de quien canceló tarde, no se cuenta en ningún sitio.
- **Las cuentas que aceptaron `borrador-1` de los términos o `borrador-2` de la política los conservan;** volver a pedir la aceptación
  sigue sin decidir (ADR-0037, ADR-0040).
- **Límite del registro:** cabe una devolución por reserva, y solo en una cancelada. Si `(backlog BE-71)` tiene que devolver dos pagos de
  una reserva, o el de una vencida, necesita otra cosa.
- **Aditivo** (ADR-0025): dos rutas, un valor de un filtro y claves nuevas en tres respuestas. La migración no llena ninguna fila;
  bajarla borra las devoluciones registradas.

## Alternativas consideradas

1. **Devolver por la API, con respaldo a mano.** Devolver por la pasarela era la decisión de David del 30 nov; la cambió al ver las
   pruebas. Si algún día Wompi habilita su API, se añade encima de este registro.
2. **Esperar a Wompi.** No elegida por David: el turista seguiría sin poder cancelar.
3. **Que solo un superadmin marque la devolución.** No elegida por David: nadie decide nada ahí. El turista ya canceló y la aplicación ya
   calculó el monto.
4. **Que una cancelada cuente igual que una vencida para la espera,** que era la primera recomendación de la sesión Mentor, **o un límite
   aparte.** No elegidas por David. Una espera de 5 minutos cada 6 intentos, que él propuso, dejaba la fecha tomada 174 de cada 179
   minutos.
5. **Cancelar hasta el mismo día de la reserva.** No elegida por David.
6. **Una regla distinta para las cuentas que no aceptaron los términos.** No elegida: David respondió que la API no cambia por ellas.
7. **Una tabla de devoluciones.** No elegida: con una por reserva repite la clave de la reserva y no añade nada; y si apuntara al intento
   de pago, insertarla lo bloquearía después de la reserva, al revés que el aviso.
8. **Cancelar con el monto que haya en ese momento, sin preguntar.** No elegida por David: quien leyó 40.000 podría recibir cero sin
   saberlo.
9. **Poder desmarcar una devolución.** No elegida por David: el turista ya la leyó como hecha.
10. **Que borrar la cuenta cancele sus reservas.** Era la decisión de David del 13 y del 14 dic. No elegida el 30: lo resuelve el cliente,
    que pide cancelarlas antes.

## Evidencia

- **Medido por David el 30 dic 2026 en el ambiente de pruebas de Wompi,** con tres pagos aprobados de $50.000:

  | Qué se pidió | Qué respondió |
  |---|---|
  | Anular $40.000 de un pago con tarjeta | HTTP 201, `unprocessable`: "Sólo las transacciones con el mismo monto original pueden ser potencialmente anuladas." Siguió `APPROVED` |
  | Anular el total del mismo pago | HTTP 201. La respuesta todavía decía `APPROVED`; segundos después, `VOIDED` |
  | Devolver $40.000 (`POST /refunds`), con tarjeta y con Nequi | 422: la versión 1 no funciona en pruebas, y para la 2 hay que escribir a soporte |

  **Un 201 de Wompi no significa que lo haya hecho:** quien algún día escriba esa llamada tiene que leer el cuerpo y volver a consultar.
  Límites: solo el ambiente de pruebas, el mismo día del pago y una cuenta. Nada se sabe de producción.
- **Fuentes,** leídas por la sesión Mentor el 30 dic; quien redactó este ADR no las abrió, salvo la de PostgreSQL.
  - Wompi, "Transacciones" (https://docs.wompi.co/docs/colombia/transacciones/): la anulación es solo para tarjeta y "para ciertos
    estados".
  - Wompi, centro de ayuda (https://soporte.wompi.co/hc/es-419/articles/360046916653): el comercio anula el mismo día; después se le pide
    a soporte, que responde en diez días hábiles como máximo.
  - Wompi, reglamento de comercios, cláusula 6.11, por una herramienta que lo resume: no garantiza que un reembolso proceda, y puede
    cobrarlo.
  - En extractos de un buscador: WooCommerce (https://woocommerce.com/document/woocommerce-refunds/) distingue la devolución automática de
    la manual, que solo la registra; Shopify (https://help.shopify.com/manual/orders/refund-cancel-order) la deja en manos de quien tenga
    ese permiso; y OWASP cataloga como OAT-021 apartar existencias sin comprarlas.
  - PostgreSQL 16, "Explicit Locking" (https://www.postgresql.org/docs/16/explicit-locking.html), en extracto (13.3.2), leída por quien
    redactó este ADR: `FOR KEY SHARE` choca con `FOR UPDATE`.
- **La suite:** `tests/test_reservation_cancellation.py`, `tests/test_reservation_detail.py`, `tests/test_reservation_listing.py`,
  `tests/test_migration_reservation_refunds.py`, `tests/test_terms.py` y `tests/test_privacy_policy.py`. Lo que SQLite no ve, los
  bloqueos, lo prueba David contra su PostgreSQL, en la bitácora del día en que lo corre.
