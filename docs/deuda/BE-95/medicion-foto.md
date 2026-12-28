# Medición de BE-95 — las lecturas del detalle, con y sin foto — 28 dic 2026

**Qué es.** El plan (`plan.md`, "Análisis del redactor") lee la reserva, sus pagos y su auditoría en consultas seguidas, y aceptaba
que un aviso de pago que entrara en medio diera una respuesta mezclada. David decidió el 28 dic (09:33) que las lecturas vean un
solo instante de la base ("una sola foto"). Esto es lo que la sesión Mentor midió antes de escribir la enmienda E1, por la regla
de David del 17 dic: una pieza con concurrencia se mide antes de dictarla.

**Quién hizo qué.** La sesión Mentor, en su contenedor, sobre una copia de `15c118f` (`git archive` de `app`, `alembic` y
`constraints.txt`): CPython 3.14, las versiones de `constraints.txt` (SQLAlchemy 2.0.48, asyncpg 0.31.0, aiosqlite 0.22.1) y un
PostgreSQL 16.16 con `alembic upgrade head`. David no corrió nada. Los dos guiones y sus salidas están en
`build/be95/medicion-foto/`, fuera de git.

**Cómo comprueba.** No es código del ítem: las rutas del detalle no existen todavía. El guion repite el orden de las tres lecturas
del plan con los modelos y la fábrica de sesiones de la aplicación (`AsyncSessionLocal`), sobre una reserva `pending` inventada con
un intento de pago sin resultado. Antes de ellas hace la lectura que hace el guard del admin, que abre la transacción de la
petición. Entre dos lecturas, otra conexión guarda y confirma lo que guarda el aviso de un pago aprobado: el intento pasa a
`approved`, la reserva a `confirmed`, y cada uno deja su fila de auditoría.

**Resultado.**

1. **Como lo trae el plan, la respuesta mezclada se puede provocar** (A1 y A2). Si el aviso entra después de leer la reserva: reserva
   `pending`, pago `approved`. Si entra después de leer los pagos: reserva `pending`, pago `pending`, y la auditoría ya dice que la
   reserva se confirmó. La segunda no la detecta quien solo compare el estado de la reserva con el de sus pagos.
2. **Con la foto no sale** (B1 a B3): cerrada la transacción del guard y pedido `REPEATABLE READ`, las tres lecturas ven el estado de
   antes del aviso; y si el aviso entra antes de la primera lectura, las tres ven el de después.
3. **La trampa** (C1): si la foto se pide sin cerrar antes la transacción del guard, SQLAlchemy ignora las opciones y solo emite un
   aviso ("Connection is already established for the given bind; execution_options ignored"). La respuesta vuelve a salir mezclada.
4. **Se cierra con `commit()`, no con `rollback()`** (B4): el `rollback` expira la cuenta que el guard cargó, y leer su rol después
   falla con `MissingGreenlet`.
5. **Dentro de la foto, PostgreSQL rechaza una escritura** (B5): "cannot execute INSERT in a read-only transaction".
6. **El modo no se queda en la conexión:** ocho sesiones nuevas, después de las peticiones con foto, ven `read committed` y sin solo
   lectura.
7. **En una segunda sesión, sobre otra conexión, también funciona** (D1), a cambio de dos conexiones por petición.
8. **En la base de la suite** (SQLite, una conexión): las opciones de PostgreSQL fallan con `ArgumentError` (S1); sin opciones, o
   con `SERIALIZABLE`, que es el modo que SQLite ya tiene, pasa (S2 y S3); y el aviso de la trampa aparece también ahí cuando las
   opciones no van vacías (S4), y no aparece cuando van vacías (S5).

**Lo que esta medición no probó.** Las rutas reales, que no existen: lo que ellas hacen lo prueban sus tests y la ronda de David.
Dos avisos a la vez, ni un aviso que llega mientras otro espera un bloqueo. El coste en tiempo de la foto. Y que una transacción
`REPEATABLE READ` de solo lectura nunca falla por un conflicto con otra: es de memoria, de la documentación de PostgreSQL, y aquí no
falló en ninguna corrida.

## Salida literal, PostgreSQL

```text
PostgreSQL 16.16 | modo por defecto: read committed

A. Como lo trae el plan: tres lecturas en la transacción de la petición
  A0. sin ningún aviso en medio
    reserva=pending | pagos=[1:pending] | auditoria=[Reservation CREATE, PaymentAttempt CREATE] | modo=read committed, solo lectura=off
    -> coherente
  A1. el aviso del pago aprobado entra después de leer la reserva
    reserva=pending | pagos=[1:approved] | auditoria=[Reservation CREATE, PaymentAttempt CREATE, PaymentAttempt UPDATE, Reservation UPDATE] | modo=read committed, solo lectura=off
    -> CONTRADICTORIA
  A2. el aviso entra después de leer los pagos
    reserva=pending | pagos=[1:pending] | auditoria=[Reservation CREATE, PaymentAttempt CREATE, PaymentAttempt UPDATE, Reservation UPDATE] | modo=read committed, solo lectura=off
    -> CONTRADICTORIA

B. Con foto: cerrar la transacción del guard y pedir REPEATABLE READ, solo lectura
  B1. el aviso entra después de leer la reserva
    reserva=pending | pagos=[1:pending] | auditoria=[Reservation CREATE, PaymentAttempt CREATE] | modo=repeatable read, solo lectura=on | el admin sigue legible: role=admin
    -> coherente
  B2. el aviso entra después de leer los pagos
    reserva=pending | pagos=[1:pending] | auditoria=[Reservation CREATE, PaymentAttempt CREATE] | modo=repeatable read, solo lectura=on
    -> coherente
  B3. el aviso entra después de pedir la foto y antes de la primera lectura
    reserva=confirmed | pagos=[1:approved] | auditoria=[Reservation CREATE, PaymentAttempt CREATE, PaymentAttempt UPDATE, Reservation UPDATE] | modo=repeatable read, solo lectura=on
    -> coherente
  B4. cerrando con rollback en vez de commit
    ERROR MissingGreenlet: greenlet_spawn has not been called; can't call await_only() here. Was IO attempted in an unexpected place? (Background on this error at: https://sqlalche.me/e/20/xd2s)
  B5. una escritura dentro de la foto
    ERROR DBAPIError: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.ReadOnlySQLTransactionError'>: cannot execute INSERT in a read-only transaction

C. Pedir la foto sin cerrar antes la transacción del guard
  C1.
    reserva=pending | pagos=[1:approved] | auditoria=[Reservation CREATE, PaymentAttempt CREATE, PaymentAttempt UPDATE, Reservation UPDATE] | modo=read committed, solo lectura=off | aviso: Connection is already established for the given bind; execution_options ignored
    -> CONTRADICTORIA

D. La foto en una segunda sesión, sobre otra conexión
  D1. el aviso entra después de leer la reserva
    reserva=pending | pagos=[1:pending] | auditoria=[Reservation CREATE, PaymentAttempt CREATE] | modo=repeatable read, solo lectura=on
    -> coherente

Después de las peticiones con foto, 8 sesiones nuevas ven (conexión, modo, solo lectura):
    (32202, 'read committed', 'off')
    (32203, 'read committed', 'off')
    (32204, 'read committed', 'off')
```

## Salida literal, SQLite

```text
SQLite, una sola conexión (StaticPool), como tests/conftest.py
  S1. las opciones de PostgreSQL, tras cerrar la transacción: ERROR ArgumentError: Invalid value 'REPEATABLE READ' for isolation_level. Valid isolation levels for 'sqlite' are READ UNCOMMITTED, SERIALIZABLE, AUTOCOMMIT | dialecto=sqlite
  S2. sin opciones ({}), tras cerrar la transacción: pasa; lee 1 fila(s) | dialecto=sqlite
  S3. SERIALIZABLE, tras cerrar la transacción: pasa; lee 2 fila(s) | dialecto=sqlite
  S4. SERIALIZABLE, SIN cerrar la transacción: pasa; lee 3 fila(s) | aviso: Connection is already established for the given bind; execution_options ignored | dialecto=sqlite
  S5. sin opciones ({}), SIN cerrar la transacción: pasa; lee 4 fila(s) | dialecto=sqlite
  S6. solo postgresql_readonly, tras cerrar: pasa; lee 5 fila(s) | dialecto=sqlite
```

## Los guiones

`build/be95/medicion-foto/medir.py` y `medir_sqlite.py` no están en git. Su forma, para quien repita la medición: una semilla que
vacía las cinco tablas y guarda una reserva `pending` con un intento sin resultado; una función que hace las tres lecturas en el
orden del plan, con un gancho después de la primera y otro después de la segunda; una función que, desde otra sesión, guarda y
confirma lo del aviso; y un veredicto que llama contradictoria a una respuesta cuya reserva dice `pending` mientras un pago dice
`approved` o la auditoría trae un `UPDATE`. El modo y el solo lectura de cada caso los dice PostgreSQL (`SHOW transaction_isolation`
y `SHOW transaction_read_only`), no el guion.
