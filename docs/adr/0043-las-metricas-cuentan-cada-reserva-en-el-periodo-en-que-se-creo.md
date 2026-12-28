# ADR-0043 — Las métricas cuentan cada reserva en el período en que se creó, y la tasa la calcula el backend

- **Estado:** aceptado (David, 28 dic 2026, al aprobar el plan de BE-75)
- **Propuesta:** Claude, `plan-redactor` (28 dic 2026), sobre las decisiones de David del 28 dic (la adenda de la
  verificación de BE-75)
- **Ubicación en el repo:** `docs/adr/0043-las-metricas-cuentan-cada-reserva-en-el-periodo-en-que-se-creo.md`
- **Origen:** backlog BE-75; HU-08 y HU-10 (`docs/ERS.md`). Relación: ADR-0012 (el guard decide el rol), ADR-0024 (el
  router arma la respuesta), ADR-0026 (borrar un paquete nunca borra sus reservas), ADR-0031 (el estado real y los días de
  Colombia), ADR-0034 y ADR-0036 (una reserva puede tener varios pagos) y ADR-0042 (un solo instante). No supera ningún
  punto de otro ADR: ADR-0031, punto 7, dejó para BE-75 "los ingresos y la proporción de pagadas", y aquí se definen.

## Contexto

`GET /reservas/por-estado` daba cuatro cuentas de toda la plataforma, sin dinero y sin decir nada de cada paquete. La HU-08
pide, por paquete y para un período, las reservas iniciadas, las confirmadas y su valor, y la tasa de conversión del
portafolio; la HU-10, las cuentas de reservas de cada paquete, activo o inactivo, y el total de activos. "Ingresos de un mes"
tenía tres fechas posibles (cuándo se reservó, cuándo se pagó, cuándo se presta el servicio), y cada una da un número
distinto. Además, una reserva puede tener varias filas de pago, y sumarlas cuenta su valor más de una vez.

## Decisión

1. **Una reserva cuenta en el período en que se creó,** en días de Colombia con los dos extremos incluidos: el mismo período
   de `por-estado`. Rige para las cuentas, el valor y la tasa.
2. **El valor es la suma de `total_amount` de las reservas cuyo estado real es `confirmed`.** No se lee de los pagos: una
   reserva confirmada suma una vez, tenga las filas de pago que tenga.
3. **Hay una fila por cada paquete: activo, inactivo o en la papelera.** La del que está en la papelera lleva `deleted_at`,
   desde cuándo. Un paquete sin reservas sale en ceros. Las filas suman lo que responde `por-estado` para el mismo período.
4. **Las cuentas son las cuatro del estado real** (`pending`, `confirmed`, `cancelled`, `expired`), y `initiated` es su suma:
   toda reserva creada cuenta como iniciada.
5. **La tasa de conversión la calcula solo el backend:** confirmadas entre iniciadas del mismo período, de 0 a 1, con cuatro
   decimales, y la mitad exacta sube. Va como número. Sin iniciadas es `null`, no cero: un cero diría que hubo reservas y
   nadie pagó.
6. **Una sola respuesta sirve al panel y a las métricas:** `GET /reservas/por-paquete`, para un admin o un superadmin. Sin
   período cuenta todas las reservas; con `created_from` o `created_to`, las de ese período. Lleva las filas, los totales de
   la plataforma con su propia tasa, porque las tasas no se promedian, y cuántos paquetes hay activos.
7. **Sale de una sola sentencia,** así que todos sus números son del mismo instante, y los totales se suman sobre sus filas.
8. **Un período por petición.** Un mes se pide con su primer y su último día.

## Consecuencias

- **No dice cuánto dinero entró en un mes.** Una reserva del 30 de noviembre pagada el 1 de diciembre es valor de noviembre. Un
  pago recibido y por devolver no se cuenta en ningún mes.
- **El número de un mes puede cambiar después de cerrado:** por un pago que llega el mes siguiente y, cuando existan las
  cancelaciones, por una reserva pagada que se cancela.
- **El período corta las reservas, no los paquetes.** El nombre, el precio, el estado y el total de activos son los de hoy. El
  valor sale del precio que cada reserva congeló: puede no ser el precio de hoy por las confirmadas.
- **Las filas van sin página,** por `id` ascendente. La HU-10 pide paginar los listados, y es una de las frases del ERS que David
  revisa. Los demás listados de paquetes tampoco tienen página.
- **Aditivo:** `por-estado`, el catálogo y los otros dos listados de paquetes no cambian. Sin migración y sin índices nuevos.
- **La división se hace en Python y no en SQL,** para que la pruebe la suite, que corre en SQLite.

## Alternativas consideradas

1. **"Por caja": el dinero cuenta en el mes en que entró** (`settled_at`). No elegida por David: la tasa mezclaría reservas
   creadas en un mes con pagos de otras.
2. **"Sin papelera."** No elegida por David: la suma de los paquetes dejaría de coincidir con la de la plataforma.
3. **Una serie por mes en una petición.** No elegida: el corte mensual se cumple pidiendo un mes, y agrupar por mes en SQL no se
   puede probar en SQLite.
4. **Que la división la hiciera el cliente.** Era la recomendación de la sesión Mentor. No elegida por David: la fórmula vive
   en un solo sitio, y el cliente muestra lo que recibe.
5. **"Dos respuestas", una para el panel y otra para las métricas.** No elegida por David: los mismos números podrían no
   coincidir si un pago entra entre las dos peticiones.
6. **Las cuentas dentro de `ServiceListResponse`.** No elegida: es también la respuesta del catálogo público, y las publicaría.

## Evidencia

- `docs/deuda/BE-75/verificacion.md`: los meses distintos según la fecha, la suma multiplicada por los pagos y lo que rompe cada
  forma, medidos en SQLite.
- `docs/deuda/BE-75/ronda-postgres.md`: las cuentas, el valor y la tasa contra el PostgreSQL local de David.
