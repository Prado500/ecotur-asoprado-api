# ADR-0036 — Cada transacción de la pasarela queda en su fila y cuenta una vez, también la que llega sobre una referencia que ya tiene resultado

- **Estado:** aceptado (David, 22 dic 2026, al aprobar el plan de BE-91)
- **Propuesta:** Claude, `plan-redactor` (21 dic 2026), sobre las decisiones de David del 21 dic (B1, B2 y B3 de la
  adenda de la verificación de BE-91, de las 17:01 a las 17:47) y las propuestas P1 a P11 del plan, que David decide al
  aprobarlo
- **Ubicación en el repo:** `docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md`
- **Supersede parcialmente:** ADR-0034, en estas frases:
  1. punto 4, "**Una fila por intento**" y "que una referencia y una transacción de la pasarela se guardan una sola vez
     (índices únicos)": una fila por transacción, y la referencia se puede repetir (puntos 2 y 3);
  2. punto 7, "**Idempotencia:** cuenta el primer resultado final de cada intento; un intento que ya tiene resultado no
     cambia, y su transacción no puede guardarse en otro (índice único)" (punto 4);
  3. punto 9, "En PostgreSQL, un segundo aviso del mismo intento espera y después lo encuentra con resultado" (punto 4);
  4. punto 10, "El resultado deja un `UPDATE` del intento", que ahora vale solo para su primera transacción (punto 7);
  5. punto 11, "Si la pasarela avisara de otra transacción con una referencia que ya tiene resultado, tampoco: Wompi no
     deja usar dos veces una referencia.": David midió que sí la deja, después de un rechazo (Contexto);
  6. punto 11, "el turista no puede volver a pagar hasta que el aviso llegue o su reserva venza (leído en las páginas de
     Wompi, sin probar)": puede, en la misma página o en la que le devuelve "Pagar" (Contexto).

  Y ADR-0035, en dos:
  7. "Lo demás de ADR-0034 sigue vigente, también para Wompi: los códigos del webhook, la idempotencia, …": la
     idempotencia es la de este ADR;
  8. punto 7, "y el aviso verdadero de ese intento ya no cuenta (ADR-0034, punto 7)": cuenta, en su fila (punto 8).

  El resto de los dos sigue vigente. "Todo aviso firmado responde 200" (ADR-0034, punto 7) ya lo precisó ADR-0035
  (puntos 5 y 6), no este ADR.
- **Origen:** backlog BE-91; `docs/deuda/BE-91/verificacion.md` (y su adenda del 21 dic); `docs/deuda/BE-91/plan.md`.
  Relación: ADR-0009 (cambiar la decisión de un ADR aceptado es un ADR nuevo), ADR-0021 (la auditoría), ADR-0030 (la
  transacción) y ADR-0033 (el esquema).

## Contexto

ADR-0034 contaba el primer resultado de cada intento, y lo apoyaba en que Wompi no deja usar dos veces una referencia.
El 21 dic, contra el entorno de pruebas de Wompi, David midió que eso vale para una referencia aprobada y no para una
rechazada: la referencia `0c0b215eb52a45ddaa072bd28316892c` tiene una transacción declinada (11:59) y una aprobada
(12:00). Con avisos reales por un túnel, la reserva 31 tuvo el mismo caso: su intento 8 fue rechazado a las 14:13, otro
"Pagar" abrió el intento 9 con otra referencia, y a las 14:17 Wompi aprobó un segundo pago sobre la referencia del 8.
La aplicación respondió 200 a los dos avisos y no escribió nada del segundo: el turista pagó, y su reserva siguió
`pending` hasta vencer, sin un pago confirmado ni uno por devolver. Un turista llega a ese caso volviendo atrás desde
"Pago rechazado" y pagando con otra tarjeta, o pulsando "Pagar" antes de que llegue el aviso del rechazo, que le
devuelve el mismo intento (ADR-0034, punto 6). La misma condición que descartaba ese pago era la única que impedía
contar dos veces un aviso repetido.

## Decisión

1. **Cuenta un pago aprobado que llega, con otra transacción, sobre un intento cuyo resultado era un rechazo** (David,
   B1): confirma la reserva. Se trata como cualquier pago aprobado (ADR-0034, punto 8): confirma si la reserva todavía
   se puede pagar, o si venció con la fecha libre y su día por delante; si no, queda `approved` y `refund_due`, y a la
   otra reserva que tiene la fecha no se le quita. Lo mismo vale después de `voided` o de `error`. Esa lectura es de la
   sesión Mentor, que David oyó antes de decidir y no corrigió (B1).
2. **Una fila por transacción** (David, B2: "como es dinero, no hay de otra sino que vaya en una fila por
   transacción"). La forma es la propuesta P1 del plan: en la misma tabla `payment_attempts`. Un intento nace como una
   fila `pending`; su primera transacción la completa, como hasta ahora; cada transacción posterior sobre la misma
   referencia es una fila nueva, nacida con su resultado, con la reserva, la referencia y el monto de la primera. La
   primera fila de una referencia, la de menor `id`, es el intento que empezó la aplicación, y la única que puede estar
   `pending`. `reference` deja de ser única: la migración `b91e4a7c2d68` cambia el índice único
   `ix_payment_attempts_reference` por uno normal, con el mismo nombre, y no toca ninguna fila.
3. **Qué garantiza la base, y qué decide el código.** La base sigue garantizando lo demás de ADR-0034, punto 4: que una
   transacción de la pasarela se guarda una sola vez (`ix_payment_attempts_gateway_transaction_id`, único), que una
   reserva conserva un solo pago aprobado, que tiene a lo sumo una fila sin resultado, que solo un pago aprobado queda
   por devolver, que el monto es positivo y que borrar una reserva no borra sus filas. **Deja de garantizar** que una
   referencia sea una sola fila. Lo decide el código: que una fila nueva copie la reserva, la referencia y el monto de
   la primera, y que nazca con su resultado.
4. **Cada transacción cuenta una vez.** El aviso bloquea la primera fila de su referencia y **solo después** busca su
   transacción en toda la tabla (`PaymentRepository.holds_transaction`); si ya está guardada, con esa referencia o con
   otra, no cambia nada y responde 200. Así cuenta una vez el aviso repetido, también el de una transacción posterior.
   Dos avisos iguales a la vez, en PostgreSQL: el segundo espera al bloqueo y, cuando el primero confirma, su lectura,
   que es una sentencia nueva, ve la fila que este guardó. Eso es de memoria (en `READ COMMITTED` cada sentencia ve lo
   confirmado antes de empezar) y lo mide David contra su base. Si aun así el índice único rechazara la fila, el error
   no se captura: el webhook responde 409, del manejador global de `IntegrityError`, la pasarela lo reintenta, y el
   reintento encuentra la transacción. El orden de los bloqueos no cambia: la primera fila de la referencia, después la
   reserva (ADR-0034, punto 9).
5. **El intento abierto de otra referencia se queda `pending`** (propuesta P4). Cuando la reserva se confirma por la
   referencia vieja, "Pagar" responde 409 a la reserva pagada y no lo vuelve a ofrecer; si el turista lo paga también,
   ese pago queda `approved` y `refund_due`, como cualquier pago de una reserva ya pagada.
6. **Iniciar un pago no cambia** (propuesta P5): sigue devolviendo el intento que espera su resultado, y creando otro,
   con otra referencia, cuando todos tienen resultado (ADR-0034, punto 6). Lee la fila `pending`, y solo la primera de
   una referencia puede estarlo.
7. **Auditoría** (propuesta P6; ADR-0021). La primera transacción de un intento deja, como hasta ahora, un `UPDATE` de
   autor `system` con lo que cambió. Una posterior deja un `CREATE` de su fila, de autor `system`, con lo guardado:
   `reservation_id`, `reference`, `status`, `amount`, `gateway_transaction_id`, `payment_method`, `settled_at` y
   `refund_due`. Si confirma la reserva, deja además su `UPDATE`, como cualquier confirmación.
8. **ADR-0035, punto 7, con esta regla.** Un aviso real y firmado al que se le cambia la referencia, o se le recorta el
   id, podía cerrar solo un intento abierto; desde este ADR puede caer también sobre uno que ya tiene resultado, y deja
   en él una fila con una transacción que no es de ese intento, o que no existe. Si el aviso era de un pago aprobado,
   la fila queda `approved`: confirma la reserva de ese intento si su monto es el del intento y la reserva todavía
   se puede pagar, y queda por devolver en cualquier otro caso; si no lo era, queda con su mismo resultado.
   Lo acota lo mismo que antes: el aviso
   viaja por HTTPS de Wompi a la aplicación, una transacción se guarda una vez (un aviso que conserva su id, con
   cualquier referencia, no cuenta otra vez), y un pago solo confirma si su monto es el del intento. A cambio, el aviso
   verdadero de ese intento ya no se pierde: es otra transacción, y cuenta. Quien devuelva a mano un pago por devolver,
   hasta `(backlog BE-71)`, lo contrasta con el panel de Wompi. Cerrar el límite es `(backlog BE-89)`. Es una ampliación
   del límite que David aceptó (ADR-0035, punto 7); la sesión Mentor le dijo que lo aceptaba dentro de él (17:26), y
   David lo decide al aprobar el plan.
9. **Límites declarados.** Lo concurrente (dos avisos a la vez, el bloqueo, la lectura después de él) no se ve en la
   suite, que corre sobre SQLite: lo prueba David contra PostgreSQL. Bajar la migración con una referencia de dos filas
   falla y no borra ninguna: para bajarla hay que decidir antes qué hacer con esas filas. Un cambio posterior del
   resultado de **la misma** transacción sigue sin aplicarse (ADR-0034, punto 11): es la misma transacción. Sin ver, de
   la adenda de BE-91: qué hace Wompi con una referencia cuya primera transacción sigue `PENDING`, un pago enviado justo
   antes del plazo y aprobado después, y volver a una página rechazada con el plazo vencido.

## Consecuencias

- **Ninguna ruta ni ningún cuerpo cambian** (ADR-0025). El webhook responde 200 a un aviso cuya transacción ya está
  guardada con otra referencia: antes, el índice único lo rechazaba y respondía 409. Ese aviso solo sale de uno
  alterado, y ADR-0034, punto 7, ya decía 200 para el repetido.
- **Una migración sobre una tabla con filas,** que no las cambia. El CD la corre en `develop` (`alembic upgrade head`).
- **Una reserva puede tener más filas que intentos,** y una referencia más de una. Quien las lea (la consulta completa
  de una reserva, `(backlog BE-77)`) distingue el intento, la primera fila de cada referencia, de sus transacciones.
- **Un pago por devolver puede venir de un segundo pago en la misma página,** además de los casos de ADR-0034, punto 8.
- El aviso de un pago que la aplicación ya descartó antes de este ADR no se aplica solo: nada vuelve a leer avisos
  pasados.

## Alternativas consideradas

1. **En la misma fila: el pago nuevo pisa el resultado anterior, que queda solo en la auditoría.** No elegida: la
   descartó David (B2), contra la recomendación de la sesión Mentor, porque es dinero. No medida.
2. **Una tabla de transacciones, hija del intento** (la forma (b) de C1). No elegida. Garantiza más: la referencia sigue
   única, y cada transacción cuelga de su intento por una clave. Pero mueve cuatro columnas y dos reglas de la base a la
   tabla nueva, copia las filas en la subida y en la bajada, y en SQLite pide reconstruir las dos tablas en orden.
   Medida: la migración conserva las filas de ida y vuelta, y la bajada falla con dos transacciones en un intento; el
   esquema solo, sin cambiar el servicio, rompe 49 pruebas de 7 archivos, y 13 líneas de `app/` fuera de los modelos
   leen o escriben las columnas que se mueven.
3. **Dejar que el índice único detecte el aviso repetido y capturar su error** (sin leer la transacción). No elegida:
   pasa la suite, pero cualquier otra regla que la base rechace se tomaría también por un aviso repetido, y el pago se
   perdería respondiendo 200, que es el defecto de BE-91. Medida con un error sembrado.
4. **Comparar la transacción solo con la fila bloqueada.** No elegida: el aviso repetido de una transacción posterior no
   coincide con la primera fila y choca con el índice único. Medida.
5. **Cerrar como `voided` el intento abierto de otra referencia cuando la reserva se confirma.** No elegida: `voided` es
   un resultado de la pasarela que la pasarela no dio; el dinero acaba igual si el turista lo paga; y escribir esa fila
   después de bloquear la reserva invierte el orden de bloqueos frente a un aviso de ese intento (de memoria: dos
   transacciones que se esperan la una a la otra). Medida en la suite; el bloqueo cruzado, no.
6. **Un addendum a ADR-0034.** No elegida: cambia decisiones de un ADR aceptado (ADR-0009, punto 3).

## Evidencia

- Bitácora del 21 dic 2026, **en extracto** (rondas 1 y 2 de BE-27: el paso 1.4 y los pasos 2.5 y 2.5b), leída el 21
  dic 2026 por quien redactó este ADR: las dos transacciones de la referencia `0c0b…892c`, la página que responde "La
  referencia ya ha sido usada" sobre una referencia aprobada, y la reserva 31 con sus intentos 8 y 9.
- La verificación de BE-91 (21 dic 2026), leída entera: la sonda de seis casos con el adaptador falso, sobre la base de
  la suite.
- El plan de BE-91, "Qué medí y qué no": la suite con los casos de este ADR, los mutantes de cada regla, las
  alternativas 2 a 5 y la migración en SQLite y en el SQL que Alembic escribe para PostgreSQL sin base.
- ADR-0034 y ADR-0035, leídos enteros el 21 dic 2026. Ninguna página de Wompi ni de PostgreSQL se leyó para este ADR:
  lo que dice de PostgreSQL es de memoria, y lo comprueba David.
- Pasos de David contra PostgreSQL y contra el entorno de pruebas de Wompi, en la bitácora del día en que los corre.

---

## Addendum — 22 dic 2026 (David, sesión Mentor; bitácora `2026-12-22`)

**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 22 dic 2026 (11:03), al
terminar su ronda 2 de BE-91 contra el entorno de pruebas de Wompi; lo recoge también el segundo opcional de la
auditoría de la fase E (`docs/deuda/BE-91/gaps.md`; enmienda E2 de su plan). Empieza en la línea horizontal de arriba
y termina en la línea que dice "Fin del addendum". Nada de lo que hay por encima de esa línea horizontal cambia con
él.

Corrige una frase del Contexto (ADR-0009, punto 2): "Un turista llega a ese caso volviendo atrás desde "Pago
rechazado" y pagando con otra tarjeta". No cambia la decisión ni ninguno de sus puntos. Si esa frase y este addendum
difieren, rige el addendum.

Ese camino era un supuesto: nadie lo había recorrido. Desde este addendum la frase se lee así:

1. **Cómo llega un turista al caso:** abriendo otra vez la dirección de una página de pago cuya transacción se
   rechazó, y pagando en ella con otra tarjeta. Así se hizo las cuatro veces que el caso se vio con Wompi: el 21 dic
   (12:00 y 14:17) y el 22 dic (10:36 y 10:46).
2. **"Atrás" no lleva a él, en lo visto:** el 22 dic (10:11), desde "Pago rechazado", ni la flecha de "atrás" ni
   refrescar devolvieron el formulario de la tarjeta. Límite de lo visto: un navegador (Brave), un día.
3. **Solo mientras dure el plazo:** pasado el plazo del intento, esa misma dirección responde "Ha terminado el plazo
   para realizar este pago" y no deja pagar (22 dic, 10:20).

El otro camino de esa frase, pulsar "Pagar" antes de que llegue el aviso del rechazo, sigue como está.

*Fin del addendum del 22 dic 2026.*
