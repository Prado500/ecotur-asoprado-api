# Ronda de BE-102 contra PostgreSQL — 29 dic 2026

**Qué es.** La `Parada de David` de la fase C (`plan.md`, "Lo que tiene que mostrar la ronda"): que el servidor siga atendiendo mientras se
calculan claves, que nadie retenga una conexión mientras calcula o mientras sale un correo, y que el tiempo del login no diga qué correos
existen, contra el PostgreSQL local de David. La suite corre en SQLite y con una sola conexión: no ve agotarse el fondo ni cuánto procesador
le queda al bucle.

**Quién hizo qué.** El guion lo escribió la sesión Mentor (`build/be102/ronda.py`, fuera de git). David lo corrió dos veces con
`venv\Scripts\python.exe build\be102\ronda.py`, sobre el commit `67bc27f`: la primera terminó a las 17:42 y la segunda a las 17:51. La sesión leyó
la salida del archivo que el guion deja.

**Cómo comprueba.** Levanta la aplicación en un servidor aparte (`uvicorn`, solo visible desde la máquina), atado a un procesador, y le hace
peticiones de verdad. El servidor cuenta las conexiones tomadas del fondo cada vez que empieza un cálculo y cada vez que empieza y termina un
correo, que es un doble. **Escribe** en `users` y en `audit_logs`, solo cuentas suyas, y al terminar, también si algo falla, las borra y
comprueba que las dos tablas quedaron iguales, fila por fila. No imprime nombres, correos ni cédulas.

**Resultado.** La primera corrida dio 32 de 33; la segunda, con un criterio cambiado por David (E2 del plan), 37 de 37.

- **La que falló:** con 30 logins a la vez, 19 de cada 20 respuestas del catálogo tenían que quedar por debajo de 330 ms, y llegaron a 474. La
  mediana fue de 8 ms.
- **La causa no es el cálculo de las claves.** Una ráfaga abre conexiones nuevas al arrancar (el fondo guarda 5 y abre hasta 10 más), y abrir una
  con contraseña obliga a `asyncpg` a hacer una cuenta dentro del bucle. La sesión lo reprodujo en su contenedor al ponerle contraseña a su base,
  que no la tenía: las respuestas lentas caen todas en los primeros 0,6 s, y con 15 conexiones ya abiertas desaparecen. No pasa con los
  registros, que calculan antes de consultar.
- **En la máquina de David, confirmado por la segunda corrida:** las respuestas de más de 100 ms se pidieron entre el segundo 0,1 y el 1,1 de la
  ráfaga de 30 logins, y entre el 0,2 y el 1,2 de la de 100. La peor tardó 1,0 s. Desde el segundo 2, 19 de cada 20 quedaron en 12 ms o menos.
- **Lo demás, igual en las dos corridas:** ninguna conexión tomada al calcular una clave ni al salir un correo; el login de un correo que existe
  y el de uno que no, 193 y 197 ms (185 y 184 en la primera), con la misma respuesta; ningún 500; 62 altas con 62 filas `CREATE`; y las tablas,
  al final, con las mismas 38 cuentas y 188 filas de auditoría.

**Cómo se probó el guion antes** (en el contenedor de la sesión, CPython 3.14.6, PostgreSQL 16.16, 16 paquetes y el código de `67bc27f`): sin tocar
el código, todas pasan. Con diez defectos puestos a propósito, uno a la vez, falla en los diez y retira siempre lo que puso: el login, el
registro, el reenvío o el alta por un superadmin que no sueltan su conexión; el registro que calcula después de consultar; un correo que no
existe y no calcula; una clave de mentira más barata; soltar con `rollback()`; y un registro sin fila de auditoría o con dos. Esos diez se
probaron con la primera versión del guion y sin las ráfagas, que no cambian esas partes. Con el código de `develop`, 16 fallas. Cortado a
mitad, el servidor se apaga solo, y la corrida siguiente avisa de lo que quedó y no toca nada.

**Por qué cambió el criterio después de fallar.** Lo propuso la sesión y lo decidió David (17:49), con el dato delante. El nuevo separa el
arranque y añade que ninguna respuesta del catálogo tarde lo que la mitad de los logins. Detecta mejor lo que el ítem arregla: con el código
de las fases A y B, el primero pasó en una corrida, y el nuevo falla en tres comprobaciones.

**Lo que esta ronda no vio.**
- **Que haya un solo hilo:** el problema de los cinco aparece unas veces sí y otras no. Lo fija un test de la fase C.
- **Azure:** el plan gratuito no dice cuánto procesador le toca a la aplicación. Los tiempos comparan, no predicen.
- **Un correo de verdad,** ni cuánto tarda.
- **El bucle de producción:** en Windows corre el de `asyncio`; en el contenedor del despliegue, `uvloop`, que la sesión midió aparte (E1).

## Salida literal de la segunda corrida (17:51)

```text
Ronda de BE-102 contra PostgreSQL
commit 67bc27f; Python 3.14.3
PostgreSQL 16.14; fondo de conexiones: 5 + 10
al empezar: 38 cuentas y 188 filas de auditoria
servidor aparte: atada al procesador 12 de 24, 1 hilo(s) para calcular claves, bucle asyncio.windows_events

Parte 1, una peticion cada vez: las conexiones tomadas mientras se calcula la clave y mientras sale el correo
  PASA  un registro se acepta: HTTP 201
  PASA  registro: ninguna conexion tomada al calcular la clave: [['get_password_hash', 0]]
  PASA  registro: ninguna conexion tomada mientras sale el correo: [0, 0]
  PASA  reenvio del enlace: sale el correo y ninguna conexion esta tomada: HTTP 200, [0, 0]
  PASA  reenvio del enlace: la hora del envio quedo guardada
  PASA  login sin verificar el correo: 403, y ninguna conexion tomada al comparar: HTTP 403, [['verify_password', 0]]
  PASA  login correcto: 200, y ninguna conexion tomada al comparar: HTTP 200, [['verify_password', 0]]
  PASA  el token de ese login abre el perfil: HTTP 200
  PASA  login de un correo que no existe: 401, compara igual y sin conexion tomada: HTTP 401, [['verify_password', 0]]
  PASA  alta por un superadmin: 201, y ninguna conexion tomada al calcular la clave: HTTP 201, [['get_password_hash', 0]]
  PASA  un alta y un registro repetidos: 400: HTTP 400 y 400

Parte 2, el tiempo que delataba: 20 logins de cada clase, uno a uno y alternados
  PASA  un correo que existe y uno que no tardan lo mismo, con menos de un 10 % de diferencia: 193 ms y 197 ms
  PASA  y reciben la misma respuesta: 1 distinta(s)

El catalogo, sin nadie mas: mediana 8 ms, con 7 paquetes

Parte 3, 30 logins a la vez: la mitad de una cuenta que existe y la mitad de un correo que no
  30 logins: mediana 4248 ms, el ultimo 7711 ms
  el catalogo, 129 peticiones mientras tanto: mediana 10 ms, la peor 1048 ms
  respuestas del catalogo de mas de 100 ms: 18, pedidas entre el segundo 0.1 y el 1.1 de la rafaga
  PASA  30 logins: cada uno recibe su respuesta, ningun 500: {401: 15, 200: 15}
  PASA  el catalogo responde siempre 200: {200: 129}
  PASA  la mediana del catalogo es menos de la decima parte: 10 ms contra 4248 ms
  PASA  pasados los 2 primeros segundos, 19 de cada 20 respuestas del catalogo tambien: 12 ms contra 4248 ms
  PASA  ninguna respuesta del catalogo tarda lo que la mitad de ellos: 1048 ms contra 4248 ms

Parte 4, 100 logins a la vez: la mitad de una cuenta que existe y la mitad de un correo que no
  100 logins: mediana 12444 ms, el ultimo 24225 ms
  el catalogo, 400 peticiones mientras tanto: mediana 9 ms, la peor 880 ms
  respuestas del catalogo de mas de 100 ms: 17, pedidas entre el segundo 0.2 y el 1.2 de la rafaga
  PASA  100 logins: cada uno recibe su respuesta, ningun 500: {401: 50, 200: 50}
  PASA  el catalogo responde siempre 200: {200: 400}
  PASA  la mediana del catalogo es menos de la decima parte: 9 ms contra 12444 ms
  PASA  pasados los 2 primeros segundos, 19 de cada 20 respuestas del catalogo tambien: 12 ms contra 12444 ms
  PASA  ninguna respuesta del catalogo tarda lo que la mitad de ellos: 880 ms contra 12444 ms

Parte 5, 30 registros a la vez; el correo sale al instante
  30 registros: mediana 3773 ms, el ultimo 7246 ms
  el catalogo, 118 peticiones mientras tanto: mediana 9 ms, la peor 111 ms
  respuestas del catalogo de mas de 100 ms: 1, pedidas entre el segundo 0.1 y el 0.1 de la rafaga
  PASA  30 registros: cada uno recibe su respuesta, ningun 500: {201: 30}
  PASA  el catalogo responde siempre 200: {200: 118}
  PASA  la mediana del catalogo es menos de la decima parte: 9 ms contra 3773 ms
  PASA  pasados los 2 primeros segundos, 19 de cada 20 respuestas del catalogo tambien: 11 ms contra 3773 ms
  PASA  ninguna respuesta del catalogo tarda lo que la mitad de ellos: 111 ms contra 3773 ms

Parte 6, 30 registros a la vez; cada correo tarda 6 s y sale despues de responder
  30 registros: mediana 3768 ms, el ultimo 7236 ms
  el catalogo, 214 peticiones mientras tanto: mediana 10 ms, la peor 96 ms
  respuestas del catalogo de mas de 100 ms: ninguna
  PASA  30 registros: cada uno recibe su respuesta, ningun 500: {201: 30}
  PASA  el catalogo responde siempre 200: {200: 214}
  PASA  la mediana del catalogo es menos de la decima parte: 10 ms contra 3768 ms
  PASA  pasados los 2 primeros segundos, 19 de cada 20 respuestas del catalogo tambien: 14 ms contra 3768 ms
  PASA  ninguna respuesta del catalogo tarda lo que la mitad de ellos: 96 ms contra 3768 ms

Parte 7, cada registro con lo suyo
  PASA  hay tantas cuentas como altas aceptadas: 62 y 62
  PASA  cada una tiene una sola fila CREATE de auditoria: 62 de 62
  PASA  al final no queda ninguna conexion tomada: 0

Al terminar: se retira lo que la ronda puso
  retiradas 62 cuentas y 62 filas de auditoria
  PASA  users y audit_logs tienen las mismas filas que al empezar: 38 cuentas y 188 filas de auditoria

RESULTADO: 37 comprobaciones, TODAS PASAN
Salida guardada en build/be102/salida.txt
```

## Salida literal de la primera corrida (17:42), con el criterio anterior

```text
Ronda de BE-102 contra PostgreSQL
commit 67bc27f; Python 3.14.3
PostgreSQL 16.14; fondo de conexiones: 5 + 10
al empezar: 38 cuentas y 188 filas de auditoria
servidor aparte: atada al procesador 12 de 24, 1 hilo(s) para calcular claves, bucle asyncio.windows_events

Parte 1, una peticion cada vez: las conexiones tomadas mientras se calcula la clave y mientras sale el correo
  PASA  un registro se acepta: HTTP 201
  PASA  registro: ninguna conexion tomada al calcular la clave: [['get_password_hash', 0]]
  PASA  registro: ninguna conexion tomada mientras sale el correo: [0, 0]
  PASA  reenvio del enlace: sale el correo y ninguna conexion esta tomada: HTTP 200, [0, 0]
  PASA  reenvio del enlace: la hora del envio quedo guardada
  PASA  login sin verificar el correo: 403, y ninguna conexion tomada al comparar: HTTP 403, [['verify_password', 0]]
  PASA  login correcto: 200, y ninguna conexion tomada al comparar: HTTP 200, [['verify_password', 0]]
  PASA  el token de ese login abre el perfil: HTTP 200
  PASA  login de un correo que no existe: 401, compara igual y sin conexion tomada: HTTP 401, [['verify_password', 0]]
  PASA  alta por un superadmin: 201, y ninguna conexion tomada al calcular la clave: HTTP 201, [['get_password_hash', 0]]
  PASA  un alta y un registro repetidos: 400: HTTP 400 y 400

Parte 2, el tiempo que delataba: 20 logins de cada clase, uno a uno y alternados
  PASA  un correo que existe y uno que no tardan lo mismo, con menos de un 10 % de diferencia: 185 ms y 184 ms
  PASA  y reciben la misma respuesta: 1 distinta(s)

El catalogo, sin nadie mas: mediana 6 ms, con 7 paquetes

Parte 3, 30 logins a la vez: la mitad de una cuenta que existe y la mitad de un correo que no
  30 logins: mediana 3297 ms, el ultimo 6024 ms
  el catalogo, 97 peticiones mientras tanto: mediana 8 ms, 19 de cada 20 en 474 ms o menos, la peor 700 ms
  PASA  30 logins: cada uno recibe su respuesta, ningun 500: {401: 15, 200: 15}
  PASA  el catalogo responde siempre 200: {200: 97}
  PASA  la mediana del catalogo es menos de la decima parte: 8 ms contra 3297 ms
  FALLA y 19 de cada 20 respuestas del catalogo, tambien: 474 ms contra 3297 ms

Parte 4, 100 logins a la vez: la mitad de una cuenta que existe y la mitad de un correo que no
  100 logins: mediana 10022 ms, el ultimo 19547 ms
  el catalogo, 315 peticiones mientras tanto: mediana 8 ms, 19 de cada 20 en 345 ms o menos, la peor 1582 ms
  PASA  100 logins: cada uno recibe su respuesta, ningun 500: {401: 50, 200: 50}
  PASA  el catalogo responde siempre 200: {200: 315}
  PASA  la mediana del catalogo es menos de la decima parte: 8 ms contra 10022 ms
  PASA  y 19 de cada 20 respuestas del catalogo, tambien: 345 ms contra 10022 ms

Parte 5, 30 registros a la vez; el correo sale al instante
  30 registros: mediana 3083 ms, el ultimo 5917 ms
  el catalogo, 96 peticiones mientras tanto: mediana 7 ms, 19 de cada 20 en 9 ms o menos, la peor 183 ms
  PASA  30 registros: cada uno recibe su respuesta, ningun 500: {201: 30}
  PASA  el catalogo responde siempre 200: {200: 96}
  PASA  la mediana del catalogo es menos de la decima parte: 7 ms contra 3083 ms
  PASA  y 19 de cada 20 respuestas del catalogo, tambien: 9 ms contra 3083 ms

Parte 6, 30 registros a la vez; cada correo tarda 6 s y sale despues de responder
  30 registros: mediana 3051 ms, el ultimo 5861 ms
  el catalogo, 191 peticiones mientras tanto: mediana 8 ms, 19 de cada 20 en 10 ms o menos, la peor 24 ms
  PASA  30 registros: cada uno recibe su respuesta, ningun 500: {201: 30}
  PASA  el catalogo responde siempre 200: {200: 191}
  PASA  la mediana del catalogo es menos de la decima parte: 8 ms contra 3051 ms
  PASA  y 19 de cada 20 respuestas del catalogo, tambien: 10 ms contra 3051 ms

Parte 7, cada registro con lo suyo
  PASA  hay tantas cuentas como altas aceptadas: 62 y 62
  PASA  cada una tiene una sola fila CREATE de auditoria: 62 de 62
  PASA  al final no queda ninguna conexion tomada: 0

Al terminar: se retira lo que la ronda puso
  retiradas 62 cuentas y 62 filas de auditoria
  PASA  users y audit_logs tienen las mismas filas que al empezar: 38 cuentas y 188 filas de auditoria

RESULTADO: 33 comprobaciones, 1 FALLAN: ['y 19 de cada 20 respuestas del catalogo, tambien']
Salida guardada en build/be102/salida.txt
```
