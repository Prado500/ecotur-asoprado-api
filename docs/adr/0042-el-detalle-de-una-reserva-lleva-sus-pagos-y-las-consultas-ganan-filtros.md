# ADR-0042 — El detalle de una reserva lleva sus pagos, y las consultas de reservas ganan datos y filtros

- **Estado:** aceptado (David, 28 dic 2026, al aprobar el plan de BE-95). **Superado parcialmente por ADR-0046**
  (30 dic 2026): el turista ve además, en una lista aparte, el id y el estado de los pagos que no se aprobaron. **Y por
  ADR-0047** (30 dic 2026): el detalle del turista y la fila del admin llevan además la devolución de una reserva cancelada
  (puntos 1 y 7). El resto sigue vigente.
- **Propuesta:** Claude, `plan-redactor` (27 dic 2026; enmendada el 28 dic), sobre las decisiones de David del 27 dic (la
  adenda de la verificación de BE-95) y del 28 dic (la enmienda E1 del plan)
- **Ubicación en el repo:**
  `docs/adr/0042-el-detalle-de-una-reserva-lleva-sus-pagos-y-las-consultas-ganan-filtros.md`
- **Supersede parcialmente:** ADR-0031, en dos puntos:
  1. punto 4, "Cuatro grupos, y cada reserva en uno solo": hay un quinto, `all`, que las trae todas (punto 6);
  2. punto 5, "Cinco filtros opcionales", "De la más nueva a la más antigua, por id" y lo que cada fila dice del turista:
     hay un sexto filtro, un orden que se elige y tres datos más (puntos 7 y 8).

  El resto sigue vigente, y su punto 1 (ninguna consulta escribe) y su punto 2 (el estado real) valen también para el
  detalle.
- **Origen:** backlog BE-95, y la mitad de consulta de BE-77; HU-09 y HU-10 (`docs/ERS.md`). Relación: ADR-0012 (un guard
  por rol), ADR-0029 (los códigos), ADR-0030 (la unidad de trabajo de quien escribe, junto a la que vive la foto), ADR-0034 y ADR-0036 (los pagos y sus filas), ADR-0039
  (la búsqueda) y ADR-0041 (qué ve cada quien de la auditoría).

## Contexto

Ninguna ruta daba una sola reserva, y ninguna consulta decía nada de su pago. Un turista con la reserva vencida y el pago
aprobado veía "vencida", sin saber que su dinero había llegado. El listado del admin mostraba una cédula, sin nombre ni
correo. Una reserva puede tener varias filas de pago, y ni la primera ni la última es siempre la que la confirmó.

## Decisión

1. **Dos rutas, una por guard:** `GET /reservas/mias/{reservation_id}` para su turista y `GET /reservas/{reservation_id}`
   para un admin o un superadmin. Llevan lo que lleva su listado, y los pagos en `payments`.
2. **Una reserva ajena responde 404, con el mismo cuerpo que una que no existe.** La consulta solo busca entre las del
   turista que pregunta.
3. **El turista ve sus pagos aprobados:** el que confirmó la reserva (`refund_due` en falso; hay uno como máximo) y los que
   quedaron por devolver (`refund_due` en verdadero). No ve los rechazados, los anulados, los fallidos ni el que espera
   resultado.
4. **Un admin ve todas las filas de pago, por `id`, y en `audit_trail` las filas de auditoría de la reserva y de cada uno de
   sus pagos,** de la más antigua a la más nueva y sin página. Entre las filas con la misma `reference`, la de menor `id` es
   el intento que empezó la aplicación, y las demás, transacciones posteriores (ADR-0036). Cada fila de auditoría se busca
   por su tipo y su id juntos, y qué ve cada rol lo sigue diciendo la política de ADR-0041.
5. **De cada pago se dan las dos referencias,** `reference` (la de la aplicación) y `gateway_transaction_id` (la de la
   pasarela), **y su fecha es `settled_at`,** la hora en que la aplicación registró el resultado, en UTC.
6. **`GET /reservas/mias` gana `status`** (los cuatro estados reales), **`date_from` y `date_to`** (el día del servicio, los
   dos incluidos) **y el grupo `all`,** que ordena como `past`. Todo se combina, y sin `group` sigue rigiendo `upcoming`.
7. **Cada fila del admin lleva `first_name`, `last_name` y `email`,** junto a la cédula y `tourist_deleted_at`, también si la
   cuenta ya no es de turista. No lleva el teléfono ni el id de la cuenta.
8. **`GET /reservas/` gana `search`,** un fragmento del nombre, del apellido o del correo con la regla de ADR-0039, sobre
   todas las cuentas, en la papelera o no y con cualquier rol; **y `sort`:** `newest`, el de siempre, o `service_day`, por
   día del servicio y después `id`, ascendentes.
9. **Son 422** un id de la ruta menor que 1 o mayor que 2**31 - 1, un rango invertido, un estado o un orden desconocidos y un
   `search` con el carácter nulo o de más de 150 caracteres. Un `search` en blanco no filtra.
10. **Las lecturas de cada detalle ven un solo instante de la base,** para que un aviso de pago que entre en medio no dé una
    respuesta mezclada. En PostgreSQL corren en una transacción `REPEATABLE READ` y de solo lectura, en la sesión de la
    petición: el detalle cierra la transacción que abrió el guard al leer la cuenta, pide el modo y después lee. La cierra con
    `commit()` y no con `rollback()`, que dejaría ilegible esa cuenta. Los listados y las demás rutas no cambian.

## Consecuencias

- **Aditivo:** ningún campo desaparece y ninguna petición documentada cambia de respuesta. Un parámetro que se ignoraba sin
  aviso, como `status` en `mias`, ahora se valida.
- **No es la letra de la HU-09 en dos frases,** que quedan por refinar en la historia: pide "un error de autorización" para
  la reserva ajena, y aquí es 404, que cumple el resto de la frase ("sin revelar si la reserva existe"); y pide el historial
  "de la reserva más reciente a la más antigua", y `upcoming` va de la más cercana a la más lejana (ADR-0031, punto 4).
- **La aplicación muestra un pago por devolver que todavía no puede devolver** (backlog BE-71).
- **Un admin puede ver el correo de una cuenta que ya no sale en su listado de cuentas,** si esa persona reservó siendo
  turista. Y quien dejó de ser turista recibe 403 en las rutas de turista, también para sus reservas de antes.
- **El detalle no puede escribir:** dentro de esa transacción, la base rechaza cualquier escritura.
- **El modo se pide siempre con la transacción cerrada.** Con una abierta, SQLAlchemy lo ignora y solo emite un aviso, y la
  respuesta puede volver a salir mezclada: un test falla si eso ocurre. El modo se elige por base: en SQLite, la de la suite,
  es `SERIALIZABLE`, el que ya tiene.
- Hay un servicio que solo lee, `ReservationDetailService`; la pieza que toma la foto, `ReadSnapshot`
  (`app/repositories/read_snapshot.py`), junto a `UnitOfWork`; y un módulo de DTO, `app/schemas/reservation_detail.py`.
- Sin migración y sin índices nuevos (ADR-0031, punto 11).

## Alternativas consideradas

1. **403 para la reserva ajena.** No elegida: o revela que existe, o hay que responder 403 también a un id que no existe.
2. **Al turista, solo el pago que confirmó.** No elegida: quien pagó tarde vería "vencida" y nada de su dinero.
3. **Solo una de las dos referencias.** No elegida: con una se busca en la aplicación, y con la otra, en la pasarela.
4. **Ocultar a un admin el nombre y el correo de quien ya no es turista.** No elegida: son los datos de quien reservó, y ya
   ve su cédula.
5. **La auditoría fuera del detalle, en `GET /auditoria/`.** Era la recomendación de la sesión Mentor: esas filas casi solo
   repiten lo que ya dicen el estado y los pagos. No elegida por David: las filas se guardan bajo el id de cada elemento, así que
   ver allá el historial entero de una reserva pide una búsqueda por la reserva y otra por cada pago; con todo en una respuesta,
   la pantalla muestra unas pocas y despliega el resto sin otra llamada.
6. **El orden por día del servicio, en BE-75.** No elegida: es un parámetro de este mismo listado.
7. **Leer sin foto y declarar que una respuesta puede salir mezclada.** Era la recomendación de la sesión Mentor: la lectura
   siguiente ya es coherente. No elegida por David: ese caso se cubre antes de contestar.
8. **Comprobar la respuesta y volver a leer si es incoherente.** No elegida: no ve un caso mezclado (la reserva y el pago
   `pending`, y la auditoría con la reserva ya confirmada), y toma por incoherente uno correcto (una reserva `pending` con un
   pago `approved` que quedó por devolver; ADR-0036, punto 8).
9. **La foto en una segunda sesión.** Funciona, medido. No elegida: gasta dos conexiones por petición.

## Evidencia

- `docs/deuda/BE-95/verificacion.md`: los parámetros ignorados, las reservas con varias filas de pago y lo que rompe el orden
  de las rutas, medidos en SQLite.
- `docs/deuda/BE-95/medicion-foto.md`: la respuesta mezclada, provocada contra un PostgreSQL 16 sin la foto, y que con ella no
  sale; la petición del modo que se ignora, el `rollback()` y la escritura rechazada.
- `docs/deuda/BE-95/ronda-postgres.md`: las consultas contra el PostgreSQL local de David.
