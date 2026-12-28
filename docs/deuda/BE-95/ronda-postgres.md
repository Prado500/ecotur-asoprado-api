# Ronda de BE-95 contra PostgreSQL — 28 dic 2026

**Qué es.** La `Parada de David` del plan (`plan.md`, "Lo que tiene que mostrar la ronda", después de la auditoría de la fase F y
antes de la G): las rutas de reservas contra el PostgreSQL local de David. La suite corre en SQLite, con una sola conexión: no ve
un id que no cabe en la columna, ni la búsqueda en PostgreSQL, ni el modo de una transacción. Esto es lo que dejó abierto.

**Quién hizo qué.** El guion lo escribió la sesión Mentor (`build/be95/ronda.py`, fuera de git). David lo corrió una vez, a las
11:36, con `venv\Scripts\python.exe build\be95\ronda.py`, sobre el commit `5fa1525`. La sesión leyó la salida del archivo que el
guion deja.

**Cómo comprueba.** Llama a las rutas dentro del mismo proceso, con un token que firma la aplicación para una cuenta de admin y
para cada turista que tiene reservas, cuentas que ya existen, y compara cada respuesta (ids, orden, estado real, día, paquete,
los datos del turista, cada pago y cada fila de auditoría) con lo que él calcula aparte, con su propia copia de cada regla, sobre
las filas leídas con SQL plano. No imprime cédulas, correos, nombres ni tokens.

**Solo lee, con una diferencia frente a las rondas anteriores.** En las partes 1 a 5 abre cada conexión en solo lectura, y
PostgreSQL rechazaría una escritura. La parte 6 pregunta a PostgreSQL, dentro de la transacción de cada lectura, en qué modo
corre; con esa marca puesta todo dice solo lectura, y no se ve si la aplicación lo pide. Por eso sus cuatro peticiones se hacen
dos veces: con la marca, y sin ella. En las cuatro sin marca, el guion deja pasar solo sentencias `SELECT` y `SHOW` y se detiene
ante cualquier otra: ahí la garantía es del guion y no de la base. Al final comprueba que las cinco tablas tienen las mismas filas
y los mismos estados que al empezar.

**Resultado.** 56 comprobaciones, y todas pasan, sobre 27 reservas, 17 filas de pago, 180 filas de auditoría y 38 cuentas:

1. **Lo que PostgreSQL rechaza:** un id de 2**31, de 2**63, 0 y -1 en las dos rutas del detalle, y el carácter nulo en `search`,
   responden 422 y no 500; 2**31 - 1, 404.
2. **La búsqueda:** por un fragmento del nombre en mayúsculas, del apellido en minúsculas, del correo, y del nombre y el apellido
   con dos espacios, trae justo las reservas de las cuentas que lo contienen; en blanco no filtra; y `%` es texto.
3. **El orden y los filtros:** `sort=service_day` y el orden de siempre, de 100 en 100, de 7 en 7 y de 1 en 1, sin repetir ni
   saltar; 8 reservas comparten día con otra, en 3 días. Y `GET /reservas/mias`, como los dos turistas: 32 consultas (`all`, cada
   grupo, cada estado, cada extremo del rango y sus combinaciones), todas exactas.
4. **El detalle y sus pagos:** el admin ve, de las 27 reservas, sus 17 filas de pago, por `id`; cada turista ve, de las suyas, solo
   los 8 pagos aprobados. 4 reservas tienen varias filas de pago, y una vencida tiene un pago por devolver. Nueve reservas ajenas
   responden 404 con el mismo cuerpo que una que no existe.
5. **La auditoría:** las 81 filas de los 27 detalles son las de cada reserva y las de sus pagos, de la más antigua a la más nueva;
   y en las 15 reservas con más filas, cada elemento trae lo que da `GET /auditoria/`, en orden inverso.
6. **La foto:** las lecturas de los dos detalles corren en `repeatable read` y en solo lectura; las de los dos listados, en `read
   committed`, y sin la marca del guion, sin solo lectura.

**Lo que esta ronda no probó, porque los datos de David no lo tienen:** ninguna cuenta con reservas lleva acento ni eñe en su
nombre; ninguna está en la papelera, inactiva ni dejó de ser de turista; no hay reservas canceladas ni pendientes dentro de su
plazo, así que esos grupos y esos estados se compararon con listas vacías; y no hay una reserva confirmada sin fila de pago. Solo
dos turistas tienen reservas. Los cinco casos los cubre la suite, en SQLite, y el guion los pasó en el contenedor de la sesión, con
filas inventadas. **Tampoco prueba la foto con un aviso de pago en medio:** la ronda solo lee, y eso está en `medicion-foto.md`.

**El guion se probó antes,** en el contenedor de la sesión, contra un PostgreSQL 16.16 con las migraciones del repositorio y filas
inventadas (20 reservas, 12 filas de pago, 55 de auditoría y 8 cuentas, entre ellas una borrada, una inactiva, una que pasó a
admin y tres con acentos): pasa, con 74 comprobaciones, con el código de `5fa1525`. Con 19 defectos puestos a propósito en el
código, uno a la vez, falla en los 19: la foto pedida sin cerrar la transacción del guard; la foto en `READ COMMITTED`; la foto sin
solo lectura; el detalle del admin sin foto; los pagos sin su orden por `id` (el opcional de la auditoría de la fase E); el turista
con todos sus pagos; el turista que lee una reserva ajena; la auditoría buscada por el id sin su tipo; la auditoría al revés; la
auditoría sin desempate; `service_day` sin desempate; la búsqueda sin quitar acentos ni mayúsculas; la búsqueda sin las cuentas
borradas; `all` sin las canceladas; el último día del rango excluido; el estado por la columna y no por la hora; el id de la ruta
sin tope; `search` con el carácter nulo; y el correo de la fila leído de otra columna. Allí, sin el tope, un id de 2**31 responde
500, y sin su regla, el carácter nulo en `search` también: los dos 500 quedan medidos, con el código que los tendría. Y se detiene
ante una base que no es PostgreSQL, una reserva pendiente que vence cerca de la hora de la ronda y una fila de auditoría con
`timestamp` vacío.

## Salida literal

```text
Ronda de BE-95 contra PostgreSQL - 2026-12-28 11:36:21
Python 3.14.3 | commit 5fa1525
PostgreSQL 16.14 | migracion b98d4f1a7c63 | modo por defecto read committed | solo lectura on
Reservas: 27 | confirmed: 6 | expired: 21 | hoy en Colombia: 2026-12-28
Filas de pago: 17 | approved: 8 | declined: 5 | pending: 4 | por devolver: 2
Filas de auditoria: 180 | cuentas: 38 | paquetes: 16
Filas de auditoria con timestamp vacio (BE-30): 0
Cuentas cuyo texto de busqueda no es el de la regla: 0
Quien consulta como admin: cuenta de id 46 | turistas con reservas: 2; se consulta como 2; 0 no pueden entrar (inactivas, borradas o ya no turistas)

1. Lo que PostgreSQL rechaza, y la forma de las consultas
  PASA  admin   GET /reservas/{2147483648}: HTTP 422, raw_field ['reservation_id']
  PASA  turista GET /reservas/mias/{2147483648}: HTTP 422, raw_field ['reservation_id']
  PASA  admin   GET /reservas/{9223372036854775808}: HTTP 422, raw_field ['reservation_id']
  PASA  turista GET /reservas/mias/{9223372036854775808}: HTTP 422, raw_field ['reservation_id']
  PASA  admin   GET /reservas/{0}: HTTP 422, raw_field ['reservation_id']
  PASA  turista GET /reservas/mias/{0}: HTTP 422, raw_field ['reservation_id']
  PASA  admin   GET /reservas/{-1}: HTTP 422, raw_field ['reservation_id']
  PASA  turista GET /reservas/mias/{-1}: HTTP 422, raw_field ['reservation_id']
  PASA  admin   GET /reservas/{2**31 - 1}: HTTP 404
  PASA  turista GET /reservas/mias/{2**31 - 1}: HTTP 404
  PASA  search = caracter nulo: HTTP 422, raw_field ['search']
  PASA  search = 'a', caracter nulo, 'b': HTTP 422, raw_field ['search']
  PASA  search de 151 caracteres: HTTP 422, raw_field ['search']
  PASA  sort desconocido: HTTP 422, raw_field ['sort']
  PASA  mias: rango invertido: HTTP 422, raw_field ['query']
  PASA  mias: status = live: HTTP 422, raw_field ['status']
  PASA  mias: date_from = x: HTTP 422, raw_field ['date_from']
  PASA  search de 150 caracteres: 200 y ninguna: 0 reservas

2. La busqueda del admin: sin mayusculas ni acentos, por fragmento
  PASA  en blanco no filtra: 27 reservas
  PASA  un texto que no es de nadie: 0 reservas
  PASA  el signo % es texto, no comodin: 0 reservas
  PASA  cuenta 78 (turista): nombre, en mayusculas: 27 reservas
  PASA  cuenta 78 (turista): apellido, en minusculas: 27 reservas
  PASA  cuenta 78 (turista): correo, hasta la arroba: 18 reservas
  PASA  cuenta 78 (turista): nombre y apellido, con dos espacios: 27 reservas
  PASA  cuenta 78 (turista): correo y su cedula a la vez: 18 reservas
  PASA  cuenta 79 (turista): nombre, en mayusculas: 27 reservas
  PASA  cuenta 79 (turista): apellido, en minusculas: 27 reservas
  PASA  cuenta 79 (turista): correo, hasta la arroba: 9 reservas
  PASA  cuenta 79 (turista): nombre y apellido, con dos espacios: 9 reservas
  PASA  cuenta 79 (turista): correo y su cedula a la vez: 9 reservas
  Cuentas con reservas cuyo nombre lleva acento o enie: 0

3. El orden y los filtros
  Reservas que comparten dia con otra: 8, en 3 dias.
  PASA  admin   sort=service_day, de 100 en 100: sin repetir, sin saltar y en orden: 27 reservas
  PASA  admin   sin sort, de 100 en 100: el orden de siempre: 27 reservas
  PASA  admin   sort=service_day, de 7 en 7: sin repetir, sin saltar y en orden: 27 reservas
  PASA  admin   sin sort, de 7 en 7: el orden de siempre: 27 reservas
  PASA  admin   sort=service_day, de 1 en 1: sin repetir, sin saltar y en orden: 27 reservas
  PASA  admin   sin sort, de 1 en 1: el orden de siempre: 27 reservas
  PASA  admin   el paquete 65, por dia del servicio: 13 reservas
  PASA  mias, como 2 turistas: 32 consultas: todas exactas

4. El detalle y sus pagos
  Reservas con varias filas de pago: 4 | confirmadas sin ninguna fila de pago: 0 | vencidas o canceladas con un pago por devolver: 1
  PASA  admin   el detalle de 27 reservas: la fila y todas sus filas de pago, por id: 17 filas de pago
  PASA  turista el detalle de 27 reservas, cada una como su turista: la fila y solo sus pagos aprobados: 8 pagos
  PASA  turista 9 reservas ajenas responden como una que no existe: HTTP 404, el mismo cuerpo
  PASA  admin   una reserva que no existe: HTTP 404
  PASA  turista en la ruta del admin: HTTP 403
  PASA  admin   en la ruta del turista: HTTP 403

5. La auditoria del detalle del admin
  PASA  las filas de 27 detalles son las de la reserva y las de sus pagos, de la mas antigua a la mas nueva: 81 filas
  Filas de otro tipo, o de otro pago, con el mismo id que una de esas: 39; ninguna entra si lo de arriba pasa.
  PASA  las 15 reservas con mas filas: cada elemento trae en el detalle lo que da GET /auditoria/, en orden inverso: iguales

6. La foto: el modo de cada lectura, preguntado a PostgreSQL dentro de su transaccion
  Con las conexiones en solo lectura, como en las partes 1 a 5:
  PASA  admin   GET /reservas/{id}: repeatable read, solo lectura on
  PASA  turista GET /reservas/mias/{id}: repeatable read, solo lectura on
  PASA  admin   GET /reservas/: read committed, solo lectura on
  PASA  turista GET /reservas/mias: read committed, solo lectura on
  Sin esa marca, para ver el modo que pide la aplicacion (el guion deja pasar solo SELECT y SHOW):
  PASA  admin   GET /reservas/{id}: repeatable read, solo lectura on
  PASA  turista GET /reservas/mias/{id}: repeatable read, solo lectura on
  PASA  admin   GET /reservas/: read committed, solo lectura off
  PASA  turista GET /reservas/mias: read committed, solo lectura off
  PASA  las cinco tablas tienen al final las mismas filas y los mismos estados que al empezar: 27 reservas

RESULTADO: 56 comprobaciones, TODAS PASAN
```

## El guion

`build/be95/ronda.py` no está en git. Su forma, sobre la de `docs/deuda/BE-94/ronda-postgres.md`: `httpx.ASGITransport` sobre
`app.main.app`, sin servidor; `create_access_token` para cuentas que ya existen; las filas, leídas con SQL plano y no con los
repositorios que se prueban; y de un error inesperado, solo su tipo y su línea. Lo nuevo: un `event.listens_for(engine.sync_engine,
"after_cursor_execute")` que, después de cada lectura de `reservations`, `payment_attempts` o `audit_logs`, pregunta en esa misma
conexión `SHOW transaction_isolation` y `SHOW transaction_read_only`; y, para la segunda pasada de la parte 6, quitar el
`SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY` de las conexiones nuevas y poner en su lugar un `before_cursor_execute` que
detiene todo lo que no empiece por `SELECT` o `SHOW`. No lee `.env`: lo lee la aplicación. Los programas con los que se probó
(`seed95.py`, `defectos.py`) y su salida están en `build/be95/prueba-del-guion/`.
