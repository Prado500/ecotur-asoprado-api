# Ronda de BE-105 — 30 dic 2026: los pagos que no se aprobaron, contra PostgreSQL, y la vuelta, contra Wompi

**Qué es.** La parada del plan después de la fase E: lo que la suite no ve. La suite corre en SQLite y no llama a Wompi.

**Quién hizo qué.** El guion lo escribió la sesión Mentor mientras corrían las fases. Lo probó en su contenedor contra un PostgreSQL 16.16 con datos inventados:
primero con una versión suya de las fases, con trece defectos puestos a propósito, y después con el código de la rama, con once. Los vio todos. La parte de Wompi la
probó con vueltas simuladas, una bien puesta y una con el id delante del `#`. David corrió el guion una vez, a las 14:08, sobre `9b2ff29`, con un túnel de ngrok. La
sesión leyó la salida del archivo que el guion deja.

**Cómo comprueba.**
1. **La configuración,** con el `.env` de David: la dirección que arma el adaptador con el interruptor apagado y encendido, y si `Settings` arranca o no.
2. **El detalle,** en solo lectura (la base rechazaría una escritura): `GET /reservas/mias/{id}` de cada reserva, con un token de su turista que firma la aplicación
   dentro del proceso, comparado con las filas de `payment_attempts` leídas con SQL plano; y el del admin.
3. **La vuelta:** una página de pago armada con el adaptador de la rama, una referencia inventada y el número de una reserva que existe; un pago con la tarjeta que
   rechaza; y la dirección en la que cae el navegador. El resultado de la transacción se le pregunta a Wompi. No crea ninguna reserva ni ningún intento.

No imprime secretos, nombres, correos ni cédulas; la página de pago y el túnel no quedan en la salida.

**Resultado: 24 de 24.** Wompi añade `?id=<transacción>&env=test` detrás del número de la reserva, y ese id es el de la transacción rechazada.

**Lo que no muestra.**
- Ningún pago `voided` ni `error`: la base de David no tiene. Los cubren la suite y la prueba del guion contra el PostgreSQL de la sesión.
- El id de la vuelta dentro de `unapproved_payments`: el aviso de ese rechazo no llega a la base local, y la referencia era inventada. Se ve en `develop`, después del
  merge.
- Un pago que queda `PENDING`, otro medio que no sea tarjeta, la vuelta de un pago aprobado con el número en la ruta, ni el cliente de verdad.

## Salida literal

```text
Ronda de BE-105 - 2026-12-30 14:08:38 | commit 9b2ff29 | Python 3.14.3

1. La configuracion
  Tu .env: PAYMENT_GATEWAY=fake | interruptor apagado | FRONTEND_URL local, con /# al final
  PASA  apagado: los seis datos de siempre, sin vuelta
  PASA  encendido: la vuelta lleva la reserva 31: https://front.example/#/mis-reservas/31
  PASA  encendido: los otros seis datos, con la firma, son los mismos
  PASA  no arranca con Wompi, el interruptor encendido y http://localhost:3000/#: nombra las dos variables
  PASA  no arranca con Wompi, el interruptor encendido y http://localhost:3000/#: el error no muestra el valor
  PASA  no arranca con Wompi, el interruptor encendido y http://127.0.0.1:3000/#: nombra las dos variables
  PASA  no arranca con Wompi, el interruptor encendido y http://127.0.0.1:3000/#: el error no muestra el valor
  PASA  arranca con Wompi, localhost y el interruptor apagado
  PASA  arranca con la pasarela falsa, localhost y el interruptor encendido
  PASA  la politica de datos vigente: borrador-2
  PASA  su punto 6 nombra el numero de la reserva

2. El detalle de cada reserva, contra las filas de payment_attempts
  PostgreSQL 16.14 | migracion b96e4a2d7c15 | solo lectura on
  Reservas: 30, con pagos: 15 | filas de pago: approved 9, declined 6, voided 0, error 0, pending 6
  Reservas consultadas como su turista: 30 | con algun pago sin aprobar: 6 | con uno sin aprobar y uno aprobado: 4
  PASA  cada detalle responde 200
  PASA  la lista nueva llega siempre
  PASA  payments trae los aprobados y ninguno mas, por id
  PASA  unapproved_payments trae los demas con resultado, con su id y su estado, por id
  PASA  cada elemento lleva sus campos y ninguno mas
  PASA  el detalle del admin no cambia (15 reservas)
  PASA  una reserva ajena responde como una que no existe: 404 y 404
  PASA  nada cambio en la base
  Sin caso en tus datos: voided, error

3. La vuelta de Wompi, con la reserva 41
  PASA  la pagina de pago lleva la vuelta a esa reserva
  Paga con la tarjeta que rechaza y pulsa Volver al comercio. Esperando (Ctrl+C para dejarlo)...
  Direccion en la que caiste: <tu tunel>/#/mis-reservas/41?id=12178768-1798657815-23624&env=test
  PASA  el id de Wompi queda detras del numero de la reserva
  PASA  y lo que anade es ?id=...&env=test: ?id=12178768-1798657815-23624&env=test
  PASA  la transaccion de la vuelta es la de este pago
  PASA  y esta rechazada: DECLINED

Comprobaciones: 24 | fallan: 0
```
