# Ronda de BE-72 — 31 dic 2026: el turista cancela y la devolución queda registrada, contra PostgreSQL

**Qué es.** La parada del plan después de la fase G ("Lo que tiene que mostrar la ronda"): lo que la suite no ve. La suite corre en SQLite, con una sola conexión: no ve la
migración en PostgreSQL ni dos peticiones a la vez sobre la misma reserva.

**Quién hizo qué.** El guion lo escribió la sesión Mentor la noche del 30, mientras corrían las últimas fases. David lo corrió una vez, el 31 a las 07:59, con
`venv\Scripts\python.exe build\be72\ronda.py`, sobre `c3e0d84`. La sesión leyó la salida del archivo que el guion deja. El guion queda fuera de git (`build/be72/ronda.py`, huella
`ffb59d58049c`).

**Cómo comprueba.**
1. **No escribe en la base de David.** La copia dentro del mismo PostgreSQL, trabaja en la copia y la borra. Al terminar compara la base original con la foto del comienzo.
2. **La migración,** sobre la copia de sus datos: sube, baja y vuelve a subir, con `alembic`.
3. **Las rutas,** llamadas dentro del proceso, con la pasarela falsa, cuentas y paquetes inventados y un token que firma la aplicación. Lo guardado se lee aparte, con SQL.
4. **Lo que ocurre a la vez:** otra conexión retiene la reserva hasta que las dos peticiones están en fila en PostgreSQL, y la suelta. Así se fija cuál entra primero. Después repite cada caso 15
   veces sin retener nada.

No imprime secretos, ni nombres, correos o cédulas de la base de David.

**Cómo se probó el guion antes,** en el contenedor de la sesión, con CPython 3.14.6, contra un PostgreSQL 16.16 con 13 reservas inventadas y el código de `a09e473`: sin tocar el código, 90 comprobaciones,
todas pasan. Con veinte defectos puestos a propósito, uno a la vez, los ve todos y borra siempre la copia:

| Defecto | Lo primero que dijo el guion |
|---|---|
| La reserva se lee sin bloquearla | dos cancelaciones a la vez: 200 y 200 |
| Cancelar bloquea también el pago | con un aviso a la vez, un 500: interbloqueo |
| No se compara el valor que leyó el turista | 200 donde iba 409 |
| La reserva ajena responde 409 y no 404 | 409 donde iba 404 |
| Marcar no mira si ya se hizo | marcarla otra vez, 200 |
| Marcar no mira si se debe algo | el 409 de la base, sin el texto de la aplicación |
| `refund_pending` trae también las hechas | la marcada sigue saliendo |
| A las 12:00:00 todavía da el 80 % | 40000.00 donde iba 0.00 |
| Las 36 horas se cuentan en UTC | 0.00 a las 11:59:59 |
| Se puede cancelar el mismo día | `can_cancel` verdadero a las 00:00 |
| Devuelve el 20 % | 10000.00 donde iba 40000.00 |
| Una `pending` vencida cuenta como viva | `can_cancel` verdadero |
| Cancelar no deja auditoría | ninguna fila |
| La auditoría no lleva el monto | la fila solo trae el estado |
| Un cero se guarda como cero | el `CHECK` lo rechaza, 409 |
| El turista ve el comprobante | sale en su detalle |
| El comprobante admite el carácter nulo | no es un 422 |
| La migración olvida un `CHECK` | hay tres donde iban cuatro |
| La migración cambia una columna que ya existía | las reservas de antes no son las mismas |
| La cancelación se guarda sin su auditoría | ninguna fila |

**Resultado: 90 de 90,** sobre 31 reservas y PostgreSQL 16.14. En las 15 parejas sueltas de cancelación y aviso, el aviso ganó 6 y la cancelación 9, siempre con uno de los dos finales previstos y sin ningún
interbloqueo.

**Lo que no muestra.**
- Dinero de verdad, ni nada contra Wompi.
- La migración sobre la base de David: subió en la copia. En la suya se corre aparte, con `alembic upgrade head`.
- La tarea que vence reservas a la vez que una cancelación.
- El cliente de verdad.

## Salida literal

```text
Ronda de BE-72 - 2026-12-31 07:59:50 | commit c3e0d84 | Python 3.14.3

1. La migracion, sobre una copia de tu base
  PostgreSQL 16.14 | tu base esta en b96e4a2d7c15 | reservas: 31
  PASA  alembic upgrade b72f1c9e4a60: codigo 0
  PASA  la copia queda en b72f1c9e4a60
  PASA  las tres columnas, puestas
  PASA  los cuatro CHECK, puestos y validados
  PASA  las reservas que ya existian no cambian
  PASA  ninguna reserva nace con una devolucion
  PASA  alembic downgrade b96e4a2d7c15: codigo 0
  PASA  la copia queda en b96e4a2d7c15
  PASA  las tres columnas, quitadas
  PASA  los cuatro CHECK, quitados
  PASA  las reservas que ya existian no cambian
  PASA  alembic upgrade b72f1c9e4a60: codigo 0
  PASA  la copia queda en b72f1c9e4a60
  PASA  las tres columnas, puestas
  PASA  los cuatro CHECK, puestos y validados
  PASA  las reservas que ya existian no cambian
  PASA  ninguna reserva nace con una devolucion
  PASA  alembic check: el modelo y la base dicen lo mismo: codigo 0

2. El recorrido
  PASA  la base rechaza un monto de cero: ck_reservations_refund_amount_positive
  PASA  la base rechaza un monto en una sin cancelar: ck_reservations_refund_only_if_cancelled
  PASA  la base rechaza una devolucion hecha donde no se debe nada: ck_reservations_refunded_only_if_due
  PASA  la base rechaza una devolucion hecha sin comprobante: ck_reservations_refunded_with_receipt
  - Ana cancela sin haber pagado, y reserva otra enseguida
  PASA  su detalle: puede cancelar, y se le devuelve 0.00
  PASA  con una sin pagar no puede hacer otra, y el aviso dice que la puede cancelar: 409
  PASA  cancela: 200, cancelled y 0.00
  PASA  en la base: cancelada, y no se le debe nada
  PASA  la fecha queda libre: otro la reserva
  PASA  y Ana reserva otra enseguida
  PASA  auditoria: una fila, de Ana, con el cambio de estado
  - Ana cancela a tiempo una pagada de $50.000
  PASA  su detalle dice 40000.00 antes de cancelar
  PASA  si envia otro valor: 409, y le avisa que cambio: 409
  PASA  y no se cancela nada
  PASA  otro turista no la puede cancelar: 404
  PASA  un admin no la puede cancelar: 403
  PASA  la ajena responde lo mismo que una que no existe
  PASA  cancela: 200, cancelled y 40000.00
  PASA  en la base: se le deben 40000.00, sin hacer
  PASA  su pago no cambia: cancelar no toca payment_attempts
  PASA  el calendario vuelve a ofrecer ese dia
  PASA  su detalle: cancelada, se le deben 40000.00, y sin fecha
  PASA  cancelarla otra vez: 409
  - ASOPRADO encuentra la devolucion y la marca
  PASA  status=refund_pending trae esa y ninguna mas, con su valor
  PASA  un turista no la puede marcar: 403
  PASA  sin comprobante, vacio, de espacios, de 101 caracteres o con el caracter nulo: 422
  PASA  la marca: 200, con su fecha y el comprobante sin espacios: 200
  PASA  marcarla otra vez: 409
  PASA  y el comprobante y la fecha siguen siendo los primeros
  PASA  ya no sale entre las pendientes
  PASA  el detalle del admin lleva el valor y el comprobante
  PASA  Ana lee el valor y esa misma fecha
  PASA  y el comprobante no le sale en ninguna parte
  PASA  auditoria: la cancelacion, de Ana, y la marca, del admin
  PASA  y la primera lleva cuanto se le debe
  - Los demas casos
  PASA  de 50000.33 se devuelven 40000.26
  PASA  un superadmin tambien marca
  PASA  una pagada para manana: se puede cancelar, y se le devuelve 0.00
  PASA  la cancela: 200
  PASA  y no se le debe nada
  PASA  no sale entre las pendientes
  PASA  marcar una a la que no se le debe nada: 409, y dice por que: 409
  PASA  marcar una que no existe: 404
  PASA  una que vencio, aunque la columna diga pending: no se puede cancelar
  PASA  e intentarlo es 409
  - Los limites, con el reloj de la aplicacion puesto a mano, en hora de Colombia
  PASA  dos dias antes a las 11:59:59: 40000.00
  PASA  dos dias antes a las 12:00:00: 0.00
  PASA  la vispera a las 23:59:59: todavia se puede
  PASA  el dia de la reserva a las 00:00: ya no
  PASA  y cancelar ese dia es 409
  PASA  leyo 40000.00 a las 11:59 y confirma a las 12:00: 409, y no se cancela
  PASA  la reserva sigue viva

3. Dos cancelaciones a la vez de la misma reserva
  PASA  en fila: la primera 200 y la segunda 409
  PASA  una sola fila de auditoria, y se deben 40000.00 una vez
  PASA  15 veces sin retener nada: siempre un 200 y un 409

4. Una cancelacion a la vez que un aviso de pago
  - Entra primero el aviso
  PASA  el aviso 200, y quien envio 0.00 recibe 409
  PASA  el 409 dice que el valor cambio
  PASA  la reserva queda pagada
  PASA  y el pago, aprobado, sin nada por devolver
  PASA  al volver a leer, ve 40000.00
  - Entra primero la cancelacion
  PASA  las dos responden 200
  PASA  la reserva queda cancelada, sin devolucion del 80 %
  PASA  y el pago, aprobado y por devolver entero (refund_due)
  PASA  no sale en refund_pending: ese pago es de BE-71
  PASA  15 veces sin retener nada: siempre uno de esos dos finales: gano el aviso: 6, gano la cancelacion: 9
  PASA  ningun interbloqueo (40P01) en PostgreSQL

5. Dos admins marcan la misma devolucion a la vez
  PASA  en fila: la primera 200 y la segunda 409
  PASA  queda el comprobante de la primera
  PASA  una sola fila de auditoria de la marca
  PASA  15 veces sin retener nada: siempre una marca y un comprobante

Al terminar
  PASA  la copia quedo borrada
  PASA  tu base quedo como estaba: la misma migracion, las mismas reservas y las mismas filas

Comprobaciones: 90 | fallan: 0
```
