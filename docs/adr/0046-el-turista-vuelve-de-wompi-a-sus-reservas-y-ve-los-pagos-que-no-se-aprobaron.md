# ADR-0046 — El turista vuelve de Wompi a sus reservas, y ve los pagos que no se aprobaron en una lista aparte

- **Estado:** aceptado (David, 30 dic 2026, al aprobar el plan de BE-105)
- **Propuesta:** Claude, `plan-redactor` (30 dic 2026), sobre las decisiones de David del 30 dic (B1 a B3 de la adenda de la
  verificación de BE-105), las consecuencias que leyó de ellas la sesión Mentor (C1 a C12) y la enmienda E1 del plan (30 dic, 10:58
  y 11:01), donde David decidió que la vuelta lleve la reserva, la frase de la política de datos y que la aplicación no arranque
  con una vuelta a `localhost`
- **Ubicación en el repo:**
  `docs/adr/0046-el-turista-vuelve-de-wompi-a-sus-reservas-y-ve-los-pagos-que-no-se-aprobaron.md`
- **Supersede parcialmente:**
  1. ADR-0034: en el punto 1, "La petición lleva la referencia, el monto y la hora en que termina el plazo de la reserva": lleva
     también el id de la reserva (punto 2).
  2. ADR-0035: en el punto 2, la lista de lo que lleva la dirección de pago y "No lleva `redirect-url`", con su razón
     (puntos 1 a 4); y dos consecuencias, "Usar Wompi en un entorno es poner cuatro variables" (pide además una
     `FRONTEND_URL` bien puesta) y la última, que el turista se queda en la página de Wompi.
  3. ADR-0042: en el punto 1, que los pagos van en `payments`; en el punto 3, que el turista no ve los rechazados, los
     anulados ni los fallidos; y en el punto 5, que de cada pago se dan las dos referencias y su fecha (puntos 5 a 7).

  Lo demás de los tres sigue vigente: un intento abierto se devuelve con la misma página, volver no es haber pagado, y el
  turista no ve el intento que espera resultado.
- **Origen:** backlog BE-105; `docs/deuda/BE-105/verificacion.md`, con su adenda, y `docs/deuda/BE-105/plan.md`. Relación:
  ADR-0009 (un punto que se invierte pide un ADR nuevo), ADR-0013 (la configuración), ADR-0025 (qué rompe un contrato) y
  ADR-0040 (un texto nuevo de la política de datos lleva una versión nueva: aquí se aplica, no se supera).

## Contexto

La dirección de pago no decía adónde volver, así que el turista terminaba en el resumen de Wompi. Y el detalle de su
reserva daba solo los pagos aprobados: aunque volviera, el cliente no podía distinguir un pago rechazado de uno cuyo
aviso todavía no ha llegado. El rechazo ya estaba guardado, con el id de su transacción.

Al volver, la página del cliente se carga de nuevo y solo conserva la sesión: no recuerda qué reserva se estaba pagando. Y Wompi
añade a la vuelta el id de la transacción, no el de la reserva.

## Decisión

1. **La dirección de pago lleva `redirect-url`:** `FRONTEND_URL` sin su `/` final, más `/mis-reservas/`, más el id de la reserva que se
   paga (David: "la reserva en la ruta"). La base sigue la regla del enlace del correo: si las rutas del cliente llevan `/#`, lo
   trae la variable, y el código no lo añade. No va firmada, porque la firma de Wompi no la cubre.
2. **La base sale de la configuración y nunca de la petición del turista;** el id, de la reserva cuyo pago se inicia. La petición del
   puerto, `PaymentRequest`, lleva además `reservation_id`, obligatorio, para que nadie pueda olvidarlo. El adaptador de Wompi recibe
   la base al construirse, puede no recibir ninguna, y es quien le une el id; el falso lo recibe y no lo usa. Un intento es siempre
   de la misma reserva, así que la misma petición sigue dando la misma dirección; y nadie puede usar la página de pago para mandar
   a un turista a otro sitio.
3. **Un interruptor, `PAYMENT_RETURN_ENABLED`, encendido por defecto** (David: "interruptor local"). Apagado, la dirección es
   exactamente la de antes. Se apaga donde el cliente está en `localhost`, porque Wompi no admite esa vuelta. En un
   entorno desplegado no se configura.
4. **La misma vuelta para todos** (David): también quien paga desde Android vuelve al cliente web.
5. **El turista ve los pagos que no se aprobaron en `unapproved_payments`** (David: "lista aparte"), dentro de
   `GET /reservas/mias/{reservation_id}`. `payments` no cambia: solo los aprobados. En ella, `refund_due` en falso significa
   que ese pago confirmó la reserva, y un rechazo también lo lleva en falso.
6. **"No se aprobó" son `declined`, `voided` y `error`.** El intento `pending` no sale en ninguna lista: no tiene id de
   transacción.
7. **Cada elemento lleva `gateway_transaction_id` y `status`,** y nada más. La lista va por `id` y llega siempre, vacía si no hay
   ninguno.
8. **Con `PAYMENT_GATEWAY=wompi`, el interruptor encendido y `FRONTEND_URL` en `localhost` o `127.0.0.1`, la aplicación no
   arranca** (David: "no arrancar"), y el error nombra las dos variables, sin sus valores. Con `fake` no se mira.
9. **La política de datos dice que el número de la reserva se envía a la pasarela,** en su punto 6, con la frase que David leyó y aceptó.
   Es un texto nuevo, así que pasa a `borrador-2`, con su huella (ADR-0040, punto 2). Cambió en un commit anterior al que envía el
   número.

## Consecuencias

- **Volver no es haber pagado.** El estado lo da el aviso firmado, que puede llegar después que el turista: mientras el id de
  la vuelta no esté en ninguna de las dos listas, el cliente sigue confirmando y vuelve a preguntar.
- **Wompi recibe el número de la reserva,** que además queda en la dirección que ve el navegador. No abre nada:
  `GET /reservas/mias/{reservation_id}` responde 404 a una reserva ajena.
- **Las cuentas que aceptaron `borrador-1` la conservan, y hoy nada les vuelve a pedir la aceptación,** aunque sus pagos también lleven el
  número. Si se les pide otra vez sigue sin decidir, como lo dejó ADR-0040 `(backlog BE-93)`.
- **El cliente tiene que tener la ruta `mis-reservas/<id de la reserva>`** en cada entorno que reciba este código. Si no la tiene, el
  turista vuelve a una página que no existe.
- **No todos vuelven.** En la prueba, Wompi mostró un botón y no volvió solo: quien cierra la pestaña no vuelve.
- **Quien paga desde la aplicación de Android vuelve a la web,** no a la aplicación.
- **En local no hay vuelta** con el interruptor apagado. Para verla hace falta una dirección pública, como la de un túnel.
- **`FRONTEND_URL` importa más que antes.** Mal puesta, el turista vuelve a una página que no existe, y nada avisa: el punto 8 solo
  detecta los dos hosts locales, y ninguno si la dirección no lleva `http://` o `https://`.
- **Un entorno con Wompi y sin `FRONTEND_URL` deja de arrancar** (punto 8), porque su valor por defecto es `localhost`.
- **Ningún contrato se rompe** (ADR-0025): la respuesta gana una clave. Sin migración y sin otra consulta. El detalle del admin,
  que ya llevaba todas las filas, no cambia. Un registro que envíe `borrador-1` responde 409, como ya decidía ADR-0040.
- **Un pago aprobado que la pasarela anula después sigue en `payments`:** cada transacción cuenta una vez (ADR-0036).

## Alternativas consideradas

1. **Enviar la vuelta siempre.** No elegida: con el cliente en `localhost`, la página de pago responde 403 y no se puede pagar.
2. **No enviarla en local, deducido de `FRONTEND_URL`.** Era la recomendación de la sesión Mentor. No elegida por David, que
   prefirió un interruptor propio.
3. **Una variable con la dirección completa en cada entorno.** No elegida: David la cambió por el interruptor, que no pide
   configurar nada en Azure.
4. **Que el cliente diga desde dónde paga.** No elegida por ahora: David la reconsidera si hay tiempo el 6 de enero. Pide
   recibirla en la petición y aceptar solo direcciones conocidas.
5. **Todos los pagos en `payments`, con su estado,** como hace Stripe con sus cobros y como hace el detalle del admin. No elegida
   por David: un cliente que no mirara el estado daría por pagada una reserva rechazada.
6. **Arrancar igual y dejar que Wompi rechace la página** (punto 8). No elegida: el 403 no dice la causa, y lo vería el turista.
7. **Dos ADR, uno por punto.** No elegida: el cliente necesita los dos a la vez, y el id de la vuelta solo sirve con la lista.
8. **Que el cliente recuerde qué reserva se estaba pagando,** con la vuelta a `/mis-reservas` y sin enviar el número a Wompi. No elegida por
   David: se rompe con quien paga desde Android y vuelve a un navegador que no guardó nada.
9. **Que el servicio arme la vuelta entera y el puerto lleve una dirección.** No elegida: el servicio no sabe si la pasarela admite una
   vuelta ni si está encendida, y tendría que leer la configuración para decírselo.

## Evidencia

- **Medido el 30 dic 2026 por la sesión Mentor,** con un `GET` a la página de pago por caso y llaves inventadas: 200 sin vuelta, con
  la del cliente de `develop`, con `#` y sin él, y con un dominio de túnel; 403 de CloudFront con `localhost` y con `127.0.0.1`.
  A las 11:00, con `/#/mis-reservas/31` del cliente de `develop`, también 200.
- **Comprobado por David ese mismo día, en su ronda, con el código de la rama:** Wompi añade `?id=…&env=test` detrás del número de la reserva
  (`…/#/mis-reservas/41?id=12178768-1798657815-23624&env=test`), y ese id es el de la transacción rechazada. Un solo pago, con tarjeta, y
  sin que esa reserva se estuviera pagando de verdad.
- **Dos pagos de David ese día, en el ambiente de pruebas,** sobre una misma referencia: uno rechazado
  (`12178768-1798643405-96278`) y uno aprobado (`12178768-1798643506-63575`). Los dos volvieron a
  `…/#/mis-reservas?id=<transacción>&env=test`, cada uno con su id: Wompi respeta el `#` y añade sus datos al final, dentro del
  fragmento. `env` no está en su documentación.
- **Límites de esa prueba:** un pago de cada clase, solo con tarjeta, con una página de prueba en lugar del cliente, sin reserva y sin
  base de datos. Que el id de la vuelta sea el que se guarda se deduce: los dos son el de la transacción de Wompi. No se vio
  un pago que queda `PENDING`.
- **Fuentes,** leídas el 30 dic por la sesión Mentor: la primera, por una herramienta que la resume; las demás, en extractos de un
  buscador. Quien redactó este ADR no las abrió.
  - Wompi, "Widget & Checkout Web" (https://docs.wompi.co/docs/colombia/widget-checkout-web/): `redirect-url` es opcional, y la
    redirección no sirve para validar un pago. No habla de `localhost`, del `#`, de `env` ni de los rechazos.
  - Mercado Pago, notas de versión (https://www.mercadopago.com/developers/en/changelog/): tampoco admite `localhost`.
  - Stripe, "The Charge object" (https://docs.stripe.com/api/charges/object): los cobros fallidos salen en la misma lista.
- **La suite:** `tests/test_config.py`, `tests/test_payment_service.py`, `tests/test_privacy_policy.py`,
  `tests/test_wompi_payment_gateway.py`, `tests/test_wompi_routes.py`, `tests/test_reservation_detail_service.py` y
  `tests/test_reservation_detail.py`.
