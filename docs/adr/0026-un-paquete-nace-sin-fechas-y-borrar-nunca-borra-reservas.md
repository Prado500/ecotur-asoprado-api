# ADR-0026 — Un paquete nuevo nace sin fechas, y borrar un paquete o un usuario nunca borra sus reservas

- **Estado:** aceptado (David, 1 dic 2026, al aprobar el plan de BE-19 con E0). **Superado parcialmente por ADR-0027**
  (7 dic 2026): el punto 1 (un paquete nuevo nace en `date_ranges` y sin franjas); los puntos 2, 3 y 4 siguen vigentes.
  **Y por ADR-0033** (17 dic 2026): la columna ya no tiene valor por defecto, la última frase del punto 1, que
  ADR-0027 había dejado vigente.
- **Propuesta:** sesión Mentor (1 dic 2026), con los dos puntos que `plan-redactor` había escrito para el addendum de
  ADR-0002 y las decisiones 5 y 9 de David en la adenda de la verificación (30 nov 2026)
- **Ubicación en el repo:** `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`
- **Origen:** backlog BE-19; `docs/deuda/BE-19/verificacion.md` (adenda, decisiones 5 y 9); `docs/deuda/BE-19/plan.md`
  (P2, P3 y E0). Relación: ADR-0002 (lo complementa: no cambia ni contradice ninguno de sus puntos), ADR-0009 (punto
  3: un addendum no amplía el alcance de un ADR; por eso esto no va en el addendum de ADR-0002), ADR-0018
  (precedente: un caso que el ADR anterior no trataba es un ADR nuevo), backlog BE-73 (registrar las franjas).

## Contexto

ADR-0002 define dos modos de disponibilidad, `always` y `date_ranges`, y no dice en cuál nace un paquete. Tampoco dice
qué pasa con una reserva si se borra la fila de su paquete o la de su usuario. BE-19 crea el esquema y tiene que
escribir las dos cosas en la base. Hasta BE-19 todo paquete se podía reservar cualquier día, porque no existía otra
cosa. La aplicación borra de forma lógica (`deleted_at`): ningún código de `app/` borra filas de paquetes ni de
usuarios.

## Decisión

1. **Un paquete nuevo nace en `date_ranges` y sin franjas:** no se puede reservar ningún día hasta que alguien
   registre sus fechas `(backlog BE-73)`. `date_ranges` es el valor por defecto de la columna en la base.
2. **Los paquetes que existían cuando llegó el esquema quedan en `always`,** y son los únicos: la migración
   `b19b2d4e6a10` pone en `always` toda fila que encuentra, en cualquier base.
3. **Borrar la fila de un paquete o de un usuario nunca borra sus reservas.** Las dos claves foráneas de
   `reservations` son `ON DELETE RESTRICT`: la base rechaza el borrado de un paquete o de un usuario que tenga alguna
   reserva, en cualquier estado.
4. **Las franjas y las imágenes de un paquete sí se borran con él** (`ON DELETE CASCADE`): no valen nada sin su
   paquete.

## Consecuencias

- Un paquete no se vende por descuido: quien lo crea tiene que decir cuándo se ofrece. Hasta BE-73, un paquete nuevo
  no se puede reservar y sus fechas solo se registran por SQL.
- Antes de promover a un entorno la migración `b19b2d4e6a10` se cuentan sus paquetes: los que encuentre quedan
  reservables cualquier día. David no quiere ninguno así en `staging`.
- Una reserva conserva siempre a qué paquete y a qué usuario pertenece: lo necesitan su consulta
  `(backlog BE-17)` y la revisión de una reclamación.
- **Lo que `RESTRICT` no hace** (observación de David, 1 dic 2026): no impide borrar la fila de un paquete o de un
  usuario que no tenga reservas, y las imágenes y las franjas de ese paquete se van con él. La regla protege a la
  reserva, no al paquete. Que nada se borre de verdad es una regla de la aplicación (borrado lógico), no de la base.
- Impedir en la base todo borrado físico pediría que la cuenta con la que la aplicación se conecta no tuviera
  permiso para borrar. No se midió ni se adopta en el MVP `(backlog BE-79)`: ninguna ruta borra filas, y quien entra
  a la base con la cuenta de administración puede deshacer cualquier defensa que viva en ella.

## Alternativas consideradas

1. **Que un paquete nuevo nazca en `always`.** Rechazada por David: un paquete recién creado quedaría a la venta
   todos los días sin que nadie lo hubiera decidido.
2. **Dejar en `date_ranges` también los paquetes que ya existían.** No elegida (decisión 5 de la adenda): dejarían
   de poder reservarse al migrar.
3. **`ON DELETE CASCADE` en las claves de `reservations`.** Rechazada: un borrado por SQL se llevaría reservas,
   también las pagadas, sin dejar rastro.
4. **`ON DELETE SET NULL`.** Rechazada: la reserva perdería de quién y de qué era, y las dos claves tendrían que
   admitir vacío.
5. **No escribir `ON DELETE`.** No elegida: no dice la intención; el esquema congelado de la suite distingue las dos
   formas.
6. **Escribir estas reglas en el addendum de ADR-0002** (propuesta inicial del plan). Rechazada por David: ADR-0009,
   punto 3.

## Evidencia

- `docs/deuda/BE-19/plan.md`, medido por `plan-redactor` en copias del repositorio (SQLite, con las claves foráneas
  activas): tras la migración, los paquetes previos quedan `('always', 1)` y uno insertado después
  `('date_ranges', 1)`; borrar la fila de un paquete o de un usuario con una reserva da `IntegrityError` y deja las
  dos filas; borrar un paquete borra sus franjas. Mutantes MF1, MF3, MF7, MG5, MG6 y MG9, muertos.
- Sesión Mentor (1 dic 2026, Linux, copias del repositorio): los Anexos del plan aplican y la compuerta final da
  `912 passed`; `grep` de `session.delete` y `db.delete` en `app/`, sin ninguna línea.
- En PostgreSQL 16 no se midió al escribir este ADR: lo miden los pasos M2 y M3 del plan, que corre David, con su
  salida en la bitácora del día en que los ejecuta.
