# Ronda de BE-96 contra PostgreSQL — 29 dic 2026

**Qué es.** La `Parada de David` de la fase E (`plan.md`, "Lo que tiene que mostrar la ronda"): la migración `b96e4a2d7c15`, los
avisos simultáneos a `POST /servicios/{service_id}/vistas`, los avisos que se rechazan, las vistas por período en `GET
/reservas/por-paquete` y que lo de BE-75 no cambió, contra el PostgreSQL local de David. La suite corre en SQLite y con una sola
conexión: no ve la migración en PostgreSQL, ni dos avisos a la vez, ni si PostgreSQL acepta la subconsulta junto al `GROUP BY`
(residual 5 del plan). Esto es lo que dejó abierto.

**Quién hizo qué.** El guion lo escribió la sesión Mentor (`build/be96/ronda.py`, fuera de git) mientras corrían las fases. David lo
corrió una vez, a las 10:16, con `venv\Scripts\python.exe build\be96\ronda.py`, sobre el commit `5c9de74`. La sesión leyó la salida
del archivo que el guion deja.

**Cómo comprueba.** Llama a la aplicación dentro del mismo proceso, sin levantar un servidor, y a `alembic` con el intérprete del
`venv`. Lo esperado lo calcula aparte, en Python y con su propia copia de cada regla, sobre las filas leídas con SQL plano: las
vistas, sumando la tabla; las cuentas, el valor y la tasa de las reservas, como en la ronda de BE-75. **Esta ronda escribe,** y solo
en `service_daily_views`: antes comprueba que está vacía, y al terminar, también si algo falla, borra todas sus filas y comprueba
que las demás tablas quedaron como al empezar. No imprime nombres, correos ni cédulas.

**Cómo se probó el guion antes** (en el contenedor de la sesión Mentor, con CPython 3.14.6, contra un PostgreSQL 16.16, con el
código de `5c9de74` traído con `git archive`, las migraciones del repositorio y 5 paquetes y 11 reservas inventadas): sin tocar el
código, 135 comprobaciones, todas pasan. Con nueve defectos puestos a propósito, uno a la vez, falla en los nueve y retira siempre lo
que puso:

| Defecto | Qué dijo el guion |
|---|---|
| La suma se hace en Python (leer, sumar, guardar) | 6 de 120 avisos, 409; cuentas de 5, 8 y 5 donde iban 40 |
| `UPDATE` y, si no hay fila, `INSERT`, sin tratar el choque | 4 de 120 avisos, 409; cuentas de 39, 38 y 39 |
| Un segundo `JOIN` en vez de la subconsulta | 380 vistas donde hay 76; 9 confirmadas donde hay 3 |
| El período no corta las vistas | 76 donde iban 73 |
| El último día del período queda fuera | 3 donde iban 7 |
| El primer día del período queda fuera | 69 donde iban 73 |
| La vista de un paquete inactivo cuenta | 204 donde iba 409 |
| `total_views` cuenta filas | 5 donde iban 220 |
| Sin `coalesce`: un paquete sin vistas no sale en 0 | 500 en `por-paquete` |

También se probó una segunda corrida, con la migración ya puesta (lo dice y sigue: 133 comprobaciones), y una con una fila ajena en
la tabla (se detiene, la enseña y no la toca).

**Resultado.** La ronda pasa entera: 136 comprobaciones, sobre 16 paquetes (7 activos, 3 inactivos y 6 en la papelera) y 27
reservas. La migración subió de `b98d4f1a7c63` a `b96e4a2d7c15` sin tocar ninguna otra tabla. 280 avisos a la vez con la tabla
vacía, 40 por cada paquete activo, y 175 más sobre las filas ya creadas: los 455 respondieron 204 y la cuenta de cada paquete fue
exacta. Las vistas salen de la misma sentencia que las reservas, y PostgreSQL 16.14 la acepta. Al terminar, la tabla quedó vacía y
las demás, como estaban: ningún aviso dejó fila de auditoría.

**Lo que esta ronda no vio.**
- **Un solo paquete de la base de David tiene a la vez reservas y vistas** (el 77): que las dos no se multiplican se vio ahí. En el
  contenedor de la sesión eran 4, y el defecto del segundo `JOIN` falló.
- **Que el día de una vista es el de Colombia y no el de UTC:** solo se distinguen entre las 19:00 y la medianoche, y la ronda corrió a
  las 10:16. Lo fija un test de la fase B, con el reloj puesto a las 04:59 y a las 05:00 UTC.
- **Avisos desde varios procesos o varias máquinas:** los 455 salieron de un solo proceso, por el fondo de conexiones de la
  aplicación. Los choques en la base son reales; la red, no.
- **El cliente:** nadie ha comprobado que avise.

## Salida literal

```text
Ronda de BE-96 contra PostgreSQL - 2026-12-29 10:16:10
Python 3.14.3 | commit 5c9de74
PostgreSQL 16.14

Parte 1, la migracion
    | INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
    | INFO  [alembic.runtime.migration] Will assume transactional DDL.
    | INFO  [alembic.runtime.migration] Running upgrade b98d4f1a7c63 -> b96e4a2d7c15, service_daily_views: how many times each package was opened, by day (BE-96)
  PASA  alembic upgrade head termino con codigo 0: codigo 0
  PASA  la salida nombra una sola migracion, b98d4f1a7c63 -> b96e4a2d7c15: 1
  PASA  la base dice ahora b96e4a2d7c15
    | service_id | integer | nulo NO | por defecto None
    | view_date | date | nulo NO | por defecto None
    | views | integer | nulo NO | por defecto None
  PASA  la tabla tiene sus tres columnas: paquete (entero), dia (fecha) y cuenta (entero), ninguna admite nulo ni trae valor por defecto
  PASA  la clave primaria son el paquete y el dia, en ese orden
  PASA  una sola clave foranea, del paquete a tourist_services, con ON DELETE RESTRICT: [(['service_id'], 'tourist_services', 'r')]
  PASA  un solo indice, el de su clave primaria: 1
  PASA  alembic check: el modelo y la base dicen lo mismo: codigo 0
  PASA  las demas tablas tienen las mismas filas que antes de migrar

Paquetes: 16 | activos: 7 | inactivos: 3 | en la papelera: 6 | reservas: 27

Parte 2, la tabla nueva esta vacia antes de escribir
  PASA  service_daily_views esta vacia: toda fila que haya de aqui en adelante es de esta ronda

Parte 3, avisos simultaneos por la aplicacion (hoy en Colombia: 2026-12-29)
  280 avisos a la vez, 40 por paquete, los primeros del dia, con la tabla vacia: {204: 280}
  PASA  todos responden 204: ninguno 409 ni 500: {204: 280}
  PASA  la cuenta de cada paquete es exactamente la de los avisos que se mandaron: 40 en cada uno
  PASA  hay una sola fila por paquete, la de hoy: 7 filas para 7 paquetes
  175 avisos a la vez, 25 por paquete, sobre filas que ya existen: {204: 175}
  PASA  todos responden 204: ninguno 409 ni 500: {204: 175}
  PASA  la cuenta de cada paquete es exactamente la de los avisos que se mandaron: 65 en cada uno
  PASA  hay una sola fila por paquete, la de hoy: 7 filas para 7 paquetes
  PASA  un aviso con un token que no se puede leer responde 204 y cuenta: el token se ignora: HTTP 204
  PASA  un aviso con el token de un admin responde 204 y cuenta: el token se ignora: HTTP 204
  PASA  un aviso con el token de un turista responde 204 y cuenta: el token se ignora: HTTP 204
  PASA  la respuesta del aviso viene vacia: no dice la cuenta: HTTP 204, 0 bytes
  PASA  tras esos avisos sueltos, la cuenta del paquete sigue siendo exacta: 69 de 69

Parte 4, los avisos que se rechazan
  PASA  el aviso de un paquete inactivo: 409: HTTP 409
  PASA  el aviso de un paquete en la papelera: 404: HTTP 404
  PASA  el aviso de un id que no es de ningun paquete: 404: HTTP 404
  PASA  el id 0: 422: HTTP 422
  PASA  el id 2147483648: 422: HTTP 422
  PASA  el id abc: 422: HTTP 422
  PASA  ninguno de esos avisos cambio la tabla

Parte 5, cuentas en dias pasados, puestas por SQL
  Puestas 3 vistas el 2026-12-19 y 4 el 2026-12-24 en 3 paquete(s): [77, 65, 66] (activo, inactivo, en la papelera)
  La tabla tiene 13 filas y 480 vistas en total.

Parte 6, sin periodo (todas las vistas y todas las reservas): sin periodo
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: {65: 7, 66: 7, 77: 76, 83: 65, 84: 65, 85: 65, 86: 65, 87: 65, 88: 65}
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 480 de 480
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 27 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 7, lo que la suite no ve
  PASA  las vistas salen de la misma sentencia que los paquetes y las reservas, y de ninguna otra: 1 sentencia(s) leen service_daily_views
  PASA  un paquete sin vistas sale con 0: 7 paquete(s)
  PASA  un paquete inactivo sale con sus 7 vistas: 7
  PASA  un paquete en la papelera sale con sus 7 vistas: 7
  1 paquete(s) tienen a la vez reservas y vistas: ahi es donde un JOIN de mas multiplicaria, y las cuentas de arriba salieron bien.
  PASA  el catalogo publico no trae ninguna clave de vistas: HTTP 200

Parte 8, solo created_from, desde el dia de las 4 (lo incluye): {'created_from': '2026-12-24'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: {65: 4, 66: 4, 77: 73, 83: 65, 84: 65, 85: 65, 86: 65, 87: 65, 88: 65}
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 471 de 471
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 0 iniciadas, 0 confirmadas, valor 0.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 9, solo created_to, hasta el dia de las 4 (lo incluye): {'created_to': '2026-12-24'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: {65: 7, 66: 7, 77: 7}
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 21 de 21
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 27 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 10, un solo dia, el de las 3: {'created_from': '2026-12-19', 'created_to': '2026-12-19'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: {65: 3, 66: 3, 77: 3}
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 9 de 9
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 4 iniciadas, 2 confirmadas, valor 90400.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 11, del dia de las 3 a hoy (debe dar lo mismo que sin periodo en las vistas): {'created_from': '2026-12-19', 'created_to': '2026-12-29'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: {65: 7, 66: 7, 77: 76, 83: 65, 84: 65, 85: 65, 86: 65, 87: 65, 88: 65}
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 480 de 480
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 13 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 12, un solo dia sin vistas, el anterior al de las 4: {'created_from': '2026-12-23', 'created_to': '2026-12-23'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: todas en 0
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 0 de 0
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 0 iniciadas, 0 confirmadas, valor 0.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 13, este mes, con su primer y su ultimo dia: {'created_from': '2026-12-01', 'created_to': '2026-12-31'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: {65: 7, 66: 7, 77: 76, 83: 65, 84: 65, 85: 65, 86: 65, 87: 65, 88: 65}
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 480 de 480
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 27 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 14, un periodo sin vistas ni reservas: {'created_from': '2028-02-02', 'created_to': '2028-03-03'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: todas en 0
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 0 de 0
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 0 iniciadas, 0 confirmadas, valor 0.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7
  PASA  en un periodo vacio siguen saliendo todos los paquetes, con 0 vistas

Parte 15, un periodo de las reservas: del primer dia con reservas al de en medio: {'created_from': '2026-12-12', 'created_to': '2026-12-16'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan, con total_views: ['active_packages', 'packages', 'total_views', 'totals']
  PASA  una fila por cada paquete de la tabla, por id, con views: 16 filas
  PASA  las vistas de cada paquete, contra la suma de la tabla hecha aparte: todas en 0
  PASA  views es siempre un entero: 0 donde no hay vistas, nunca vacio
  PASA  total_views es la suma de la tabla para el mismo periodo: 0 de 0
  PASA  total_views es la suma de las filas de la misma respuesta
  PASA  lo de BE-75 no cambio: los datos, las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  lo de BE-75 no cambio: los totales de la plataforma y su tasa: 14 iniciadas, 0 confirmadas, valor 0.00
  PASA  los totales siguen siendo lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

  PASA  un turista no lee las vistas: 403: HTTP 403

Al terminar: se retira lo que la ronda puso
  PASA  service_daily_views quedo vacia: 0 filas
  PASA  las demas tablas tienen al final las mismas filas y los mismos estados que al empezar: tampoco hay filas de auditoria nuevas

RESULTADO: 136 comprobaciones, TODAS PASAN
```
