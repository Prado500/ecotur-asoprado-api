# Ronda de BE-94 contra PostgreSQL — 26 dic 2026

**Qué es.** La `Parada de David` del plan (`plan.md`, "Lo que tiene que mostrar la ronda", después de la auditoría de la fase C y
antes de la D): `GET /auditoria/` contra el PostgreSQL local de David. La suite corre en SQLite, y el auditor de la fase C compiló la
consulta para PostgreSQL sin ejecutarla: esto es lo que dejó abierto.

**Quién hizo qué.** El guion lo escribió la sesión Mentor (`build/be94/ronda.py`, fuera de git). David lo corrió una vez, a las 17:54,
con `venv\Scripts\python.exe build\be94\ronda.py`, sobre el commit `9810981`. La sesión leyó la salida del archivo que el guion deja.

**Cómo comprueba.** Llama a la ruta dentro del mismo proceso, con un token que firma la aplicación para una cuenta de superadmin y
otra de admin que ya existen, y compara cada respuesta (ids, orden, tipo, elemento, acción, autor y hora) con lo que él calcula
aparte, con su propia copia de la regla, sobre las filas leídas con SQL. El día de cada fila lo dice PostgreSQL. **Solo lee:** abre
cada conexión en solo lectura, y PostgreSQL rechaza una escritura (probado en el contenedor de la sesión: `cannot execute DELETE in a
read-only transaction`). No imprime cédulas, correos, nombres ni tokens.

**Resultado.** 76 comprobaciones, y todas pasan, sobre 168 filas y 38 cuentas:

1. **Lo que PostgreSQL rechaza:** el carácter nulo en los tres textos y un `offset` de 2**63 responden 422, no 500.
2. **Las fechas:** los 21 días con filas traen justo las suyas en hora de Colombia. Dos filas son de después de las 19:00, y con días
   UTC habrían caído en el día siguiente. `9999-12-31` y `0001-01-01`, en cada extremo: 200.
3. **Lo que ve cada uno:** el superadmin, las 168; el admin, 163. Se le ocultan 5, todas de `User`: 2 de cuentas de admin y 3 de
   superadmin. De las que ve, 49 las hizo un superadmin y 6 son de turistas en la papelera.
4. **El orden:** 47 de las 168 filas comparten hora con otra, en 22 grupos. De 100 en 100, de 7 en 7 y de 1 en 1, ninguna se repite ni
   falta. Los empates, que la verificación solo había medido en SQLite (rincón 1), existen en datos reales.

**Lo que esta ronda no probó, porque los datos de David no lo tienen:** una fila de `User` cuya cédula no tiene cuenta, y una de otro
tipo cuyo id coincide con una cédula. Tampoco dice si alguna fila cae en el segundo exacto de la medianoche de Colombia, ni si el
admin que consulta tiene filas sobre su propia cuenta: su lista vacía puede venir de que no las haya. Los cuatro casos los cubre la
suite, en SQLite, y el guion los pasó en el contenedor de la sesión, con filas inventadas. Que antes del
arreglo el carácter nulo diera 500 en esta ruta sigue siendo una inferencia: nadie lo midió con el código anterior.

**El guion se probó antes,** en el contenedor de la sesión, contra un PostgreSQL 16 con las migraciones del repositorio y 334 filas
inventadas: pasa con el código de `9810981`, con la zona de la sesión en Colombia y en UTC. Con nueve defectos puestos a propósito en
el código, uno a la vez, falla en los nueve: un admin que ve todo; la cédula mirada en todo tipo; días UTC; sin desempate por `id`; el
extremo final incluido; el inicial excluido; el carácter nulo admitido; el desborde de `9999-12-31`; y un superadmin limitado a cuentas
que existen. Y se detiene ante una fila con `timestamp` vacío, una base que no es local, una que no es PostgreSQL, una apagada y una
sin admin activo.

## Salida literal

```text
Ronda de BE-94 contra PostgreSQL - 2026-12-26 17:54:34
Python 3.14.3 | commit 9810981
PostgreSQL 16.14 | migracion b98d4f1a7c63 | zona de la sesion UTC | solo lectura on
Filas de auditoria: 168 | PaymentAttempt: 27 | Reservation: 54 | TouristService: 61 | User: 26
Cuentas: 38 | borradas: 8 | admin: 7 | superadmin: 3 | tourist: 28
Filas con timestamp vacio (BE-30): 0
Quien consulta como superadmin: cuenta de id 2
Quien consulta como admin: cuenta de id 46

1. Lo que PostgreSQL rechaza, y la forma de la consulta
  PASA  entity_name = caracter nulo: HTTP 422, raw_field ['entity_name']
  PASA  entity_name = 'a', caracter nulo, 'b': HTTP 422, raw_field ['entity_name']
  PASA  entity_id = caracter nulo: HTTP 422, raw_field ['entity_id']
  PASA  entity_id = 'a', caracter nulo, 'b': HTTP 422, raw_field ['entity_id']
  PASA  performed_by = caracter nulo: HTTP 422, raw_field ['performed_by']
  PASA  performed_by = 'a', caracter nulo, 'b': HTTP 422, raw_field ['performed_by']
  PASA  offset = 2**63: HTTP 422, raw_field ['offset']
  PASA  offset = 10**30: HTTP 422, raw_field ['offset']
  PASA  superadmin offset = 2**63 - 1: HTTP 200, lista vacia
  PASA  admin      offset = 2**63 - 1: HTTP 200, lista vacia
  PASA  entity_name = '': HTTP 422, raw_field ['entity_name']
  PASA  entity_name = 'user': HTTP 422, raw_field ['entity_name']
  PASA  entity_name = 'Nope': HTTP 422, raw_field ['entity_name']
  PASA  action = 'NOPE': HTTP 422, raw_field ['action']
  PASA  entity_id de 51 caracteres: HTTP 422, raw_field ['entity_id']
  PASA  performed_by de 51 caracteres: HTTP 422, raw_field ['performed_by']
  PASA  rango invertido: HTTP 422, raw_field ['query']
  PASA  superadmin entity_id de 50 caracteres: 0 filas
  PASA  superadmin entity_id vacio no filtra: 168 filas
  PASA  superadmin performed_by de 50 caracteres: 0 filas
  PASA  superadmin performed_by vacio no filtra: 168 filas

2. Las fechas son dias de Colombia (el dia de cada fila lo dice PostgreSQL)
  PASA  PostgreSQL y Python ponen cada fila en el mismo dia: 21 dias con filas
  PASA  superadmin cada dia, solo: 21 dias, todos exactos
  PASA  admin      cada dia, solo: 21 dias, todos exactos
  Despues de las 19:00 de Colombia hay 2 filas en 2 dias. El 2026-11-10: 2 filas, 1 de ellas de despues de las 19:00; con dias UTC habrian sido 1, y 1 cambiarian de dia.
  PASA  superadmin el 2026-11-10, el dia con mas filas nocturnas: 2 filas
  PASA  superadmin solo desde 2026-12-10: 111 filas
  PASA  superadmin solo hasta 2026-12-10: 59 filas
  PASA  superadmin de 2026-11-10 a 2026-12-19: 77 filas
  PASA  admin      solo desde 2026-12-10: 111 filas
  PASA  admin      solo hasta 2026-12-10: 54 filas
  PASA  admin      de 2026-11-10 a 2026-12-19: 74 filas
  PASA  superadmin desde 9999-12-31: 0 filas
  PASA  superadmin hasta 9999-12-31: 168 filas
  PASA  superadmin desde 0001-01-01: 168 filas
  PASA  superadmin hasta 0001-01-01: 0 filas

3. Lo que ve cada uno
  PASA  superadmin sin filtros, todas las paginas: 168 filas
  PASA  admin      sin filtros, todas las paginas: 163 filas
  PASA  el superadmin ve tantas filas como la tabla: 168
  Al admin se le ocultan 5 filas, todas de User: admin: 2, superadmin: 3
  PASA  superadmin entity_name=User: 26 filas
  PASA  superadmin entity_name=TouristService: 61 filas
  PASA  superadmin entity_name=Reservation: 54 filas
  PASA  superadmin entity_name=PaymentAttempt: 27 filas
  PASA  superadmin action=CREATE: 83 filas
  PASA  superadmin action=UPDATE: 54 filas
  PASA  superadmin action=SOFT_DELETE: 12 filas
  PASA  superadmin action=RECOVER: 3 filas
  PASA  superadmin action=ACTIVATE: 13 filas
  PASA  superadmin action=DEACTIVATE: 3 filas
  PASA  superadmin performed_by, un autor a la vez: 13 autores, 0 con diferencias
  PASA  superadmin performed_by=system: 40 filas
  PASA  superadmin entity_id, uno a la vez: 77 identificadores, 0 con diferencias
  PASA  superadmin User + UPDATE + de 2026-11-10 a 2026-12-19: 8 filas
  PASA  admin      entity_name=User: 21 filas
  PASA  admin      entity_name=TouristService: 61 filas
  PASA  admin      entity_name=Reservation: 54 filas
  PASA  admin      entity_name=PaymentAttempt: 27 filas
  PASA  admin      action=CREATE: 80 filas
  PASA  admin      action=UPDATE: 52 filas
  PASA  admin      action=SOFT_DELETE: 12 filas
  PASA  admin      action=RECOVER: 3 filas
  PASA  admin      action=ACTIVATE: 13 filas
  PASA  admin      action=DEACTIVATE: 3 filas
  PASA  admin      performed_by, un autor a la vez: 13 autores, 0 con diferencias
  PASA  admin      performed_by=system: 40 filas
  PASA  admin      entity_id, uno a la vez: 77 identificadores, 0 con diferencias
  PASA  admin      User + UPDATE + de 2026-11-10 a 2026-12-19: 7 filas
  PASA  admin      filtra por la cedula de un admin: 2 cuentas, 200 y lista vacia
  PASA  admin      filtra por la cedula de un superadmin: 2 cuentas, 200 y lista vacia
  PASA  admin      filtra por su propia cedula: HTTP 200, lista vacia
  De lo que ve el admin: 49 filas las hizo un superadmin; 6 son de turistas en la papelera. Filas de otro tipo cuyo id coincide con una cedula: 0.

4. El orden y las paginas
  Filas que comparten hora con otra: 47, en 22 grupos.
  PASA  superadmin de 100 en 100: sin repetir, sin saltar y en orden: 168 filas
  PASA  superadmin de 7 en 7: sin repetir, sin saltar y en orden: 168 filas
  PASA  superadmin de 1 en 1: sin repetir, sin saltar y en orden: 168 filas
  PASA  admin      de 100 en 100: sin repetir, sin saltar y en orden: 163 filas
  PASA  admin      de 7 en 7: sin repetir, sin saltar y en orden: 163 filas
  PASA  admin      de 1 en 1: sin repetir, sin saltar y en orden: 163 filas
  PASA  la tabla tiene al final las mismas filas que al empezar: 168

RESULTADO: 76 comprobaciones, TODAS PASAN
```

## El guion

`build/be94/ronda.py` no está en git. Su forma, para quien escriba otra ronda de una consulta: `httpx.ASGITransport` sobre
`app.main.app`, sin servidor; `create_access_token` para una cuenta que ya existe; un `event.listens_for(engine.sync_engine,
"connect")` que ejecuta `SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY` y confirma; `engine.echo = False`; las filas, leídas
con SQL plano y no con el repositorio que se prueba; de un error inesperado, solo su tipo y su línea, porque su texto puede llevar una
fila; y una comprobación final de que la tabla tiene las mismas filas. No lee `.env`: lo lee la aplicación.
