# ADR-0045 — La clave se calcula fuera del bucle y sin conexión tomada, y un correo que no existe cuesta lo mismo

- **Estado:** aceptado (David, 29 dic 2026, al aprobar el plan de BE-102 rehecho con E1)
- **Propuesta:** Claude, `plan-redactor` (29 dic 2026), sobre las decisiones de David del 29 dic (la adenda de la
  verificación de BE-102 y la enmienda E1 de su plan)
- **Ubicación en el repo:** `docs/adr/0045-la-clave-se-calcula-fuera-del-bucle-y-sin-conexion-tomada.md`
- **Origen:** backlog BE-102 y la mitad de SEC3 que hablaba del login; RNF-04 y HU-02 (`docs/ERS.md`).
- **Relación.** Complementa a ADR-0030 y no supera ninguno de sus puntos: la `UnitOfWork` gana un método que cierra una
  transacción que solo leyó, y los `commit()` de los repositorios existentes se quedan. ADR-0042 es el precedente de cerrar
  una lectura con `commit()`. ADR-0023 no cambia: lo que el registro y el reenvío dejan ver sigue igual.

## Contexto

`bcrypt` es lento a propósito: unos 0,25 s de procesador por clave. El login, el registro y el alta por un superadmin lo
llamaban dentro del bucle de eventos, y el servidor es un solo proceso: mientras calculaba, no atendía a nadie. Con 30 logins
a la vez, el catálogo tardaba 3,8 s de mediana.

Sacarlo a otro hilo no basta. Cada petición retenía su conexión mientras calculaba, y el fondo es de 15: la espera pasaba
del bucle al fondo. Con 150 logins a la vez, solo con el hilo, hubo respuestas 500 que antes no había. Y tampoco basta
cualquier hilo: `asyncio.to_thread` usa los del ejecutor por defecto, que con un procesador son cinco, y entre todos le dejan
al bucle más o menos la sexta parte. Con 16 paquetes en el catálogo, volvía a tardar segundos.

Había además dos cosas junto a esas. El login de un correo que no existe no calculaba nada y respondía en 3 ms, contra 250 de
uno que existe: el tiempo decía qué cuentas hay. Y el registro y el reenvío del enlace retenían su conexión mientras salía el
correo.

## Decisión

1. **La clave se calcula en otro hilo, uno solo y reservado para las claves,** en el login, el registro y el alta por un
   superadmin. Se calculan de una en una, y la que espera su turno no tiene conexión tomada. El hilo es uno por proceso y vive
   en `app/core/password_thread.py`: se usa con `run_in_password_thread`, y el número es la constante `PASSWORD_THREADS`, no
   una variable de entorno. `get_password_hash` y `verify_password` siguen síncronas: el comando que crea el primer superadmin
   corre en su propio proceso y las usa como siempre.
2. **Nadie calcula una clave con una conexión tomada.** El hilo y la conexión suelta van siempre juntos.
3. **La conexión se suelta con `UnitOfWork.release_connection()`,** que confirma una transacción que solo leyó. No es un
   `rollback()`, que expiraría las filas ya cargadas, y una sesión asíncrona no las recarga sola. No se llama entre dos
   escrituras que tengan que quedar juntas.
4. **El login lee la cuenta, suelta la conexión y compara.** No vuelve a la base. Si un admin desactiva la cuenta en ese rato,
   el token no le sirve: cada petición relee la cuenta.
5. **Las dos altas calculan antes de su primera consulta.** El registro, después de comprobar las dos versiones aceptadas; el
   alta por un superadmin, después de soltar la conexión que abrió el guard. Así, mirar si la cuenta existe queda junto al
   `INSERT`.
6. **El login de un correo que no existe hace el mismo cálculo,** contra una clave de mentira fija, con el mismo costo que una
   de verdad: un test cae si dejan de coincidir. No es un secreto y nunca deja entrar: sin cuenta, el login falla dé lo que dé
   la comparación. Una cuenta en la papelera cuenta como una que no existe.
7. **El registro y el reenvío sueltan la conexión después de su última escritura,** antes de que salga el correo. La cuenta y su
   fila de auditoría quedan guardadas como antes, y el correo sale como antes, en segundo plano.
8. **El fondo de conexiones no cambia:** ni su tamaño, ni una variable nueva.

## Consecuencias

- **El login no va más rápido.** Con 100 a la vez, el último sale a los 26 s, y antes a los 25. Lo que mejora es que los demás
  no esperan: el catálogo, con 16 paquetes, responde en unos 0,02 s de mediana, y antes en 13,5 s.
- **Un hilo calcula unas cuatro claves por segundo.** En un servidor con más procesadores no los aprovecha: entonces se cambia
  ese número, que vive en un solo sitio, y se vuelve a medir.
- **El servidor de hoy es el plan gratuito de App Service (F1),** que no promete un procesador y limita sus minutos por día.
  Cada intento de login gasta de ese cupo, también el de un correo inventado. Al agotarse, Azure detiene la aplicación hasta que
  el cupo vuelve.
- **Un correo inventado cuesta 0,25 s de procesador,** lo mismo que uno real, y un alta repetida también, antes de su 400. La API
  no tiene límite de peticiones, y las claves hacen una sola cola: muchos intentos a la vez retrasan el login de todos.
- **La enumeración no queda cerrada:** el registro sigue diciendo que un correo o una cédula ya existen (ADR-0023).
- **Una clave de más de 72 bytes responde 500,** porque `bcrypt` la rechaza. En el login ya no delata la cuenta: antes era 500 si
  existía y 401 si no, y ahora es 500 en los dos casos. Un alta repetida con una clave así pasa de 400 a 500. Se arregla en el
  backlog BE-99, con las demás entradas que fallan más adentro.
- **En el login, una clave con un carácter que no se puede pasar a UTF-8 también responde 500,** como la de más de 72 bytes. Se
  arregla en BE-99.
- **Un correo que no ha salido se pierde si el servidor se reinicia,** como antes. El turista puede pedir otro enlace (ADR-0023).
- **Al apagar el servidor, las claves en cola se terminan,** porque `uvicorn` espera a las peticiones en curso. Si lo cortan
  antes, las que no empezaron se pierden con su petición, y no queda nada a medias: la cuenta se guarda después de su clave.
- **Una ráfaga arranca despacio.** El fondo guarda 5 conexiones y abre hasta 10 más cuando hacen falta, y abrir una con
  contraseña ocupa al bucle. Con 30 logins a la vez, el catálogo tardó hasta 1 s al arrancar, con una mediana de 10 ms. Dejarlas
  siempre abiertas lo evita, pero son más conexiones fijas en la base: queda en el backlog, BE-103.
- **Un `commit()` después de leer extraña a quien lo lee:** por eso tiene un método con su nombre.
- **La suite no ve agotarse el fondo,** porque usa una sola conexión, ni mide cuánto procesador le queda al bucle. Comprueba que
  el bucle atiende, que no se calculan dos claves a la vez y que no hay transacción abierta al calcular ni al salir el correo; lo
  demás lo prueba la ronda contra PostgreSQL.

## Alternativas consideradas

Las cifras de la 1 a la 4 se midieron con el catálogo vacío y con los hilos por defecto: comparan esas variantes entre sí.

1. **"Solo el hilo".** Medida: con 30 y 100 logins mejora poco, y con 150 da errores 500 que el código anterior no daba.
2. **"Fondo más grande", con el hilo.** Medida con 80 conexiones: con 100 logins, el peor catálogo tardó 6,8 s, contra 1,2 s
   soltando antes. No elegida por David: depende además de cuántas conexiones admite el PostgreSQL de Azure, que no se sabe.
3. **"Solo la clave": soltar al calcular y no antes del correo.** Medida con un correo de 6 s y 60 registros: 2,8 s de mediana en el
   catálogo, contra 21 ms soltando también antes del correo. No elegida por David.
4. **En el registro, calcular después de consultar.** Medida: con 30 registros a la vez, de 0,8 a 1,1 s de mediana en el catálogo,
   contra 0,03 a 0,3 s calculando antes.
5. **Más procesos del servidor.** Sin medir. Cada uno se bloquearía igual, y cada uno trae su propio fondo de conexiones.
6. **Bajar el costo de `bcrypt`.** Sin medir. Protege menos las claves guardadas, y el bucle seguiría bloqueado, menos tiempo.
7. **Una cola para el correo.** Sin medir. Pide un servicio nuevo, y soltar la conexión ya quita el problema.
8. **Dejar el tiempo del login como estaba,** en SEC3. No elegida por David: la HU-02 pide evitar la enumeración.
9. **Los hilos por defecto (`asyncio.to_thread`), soltando la conexión.** Es lo que hicieron las fases A y B. Medida con 16
   paquetes: el catálogo tardó de 0,3 a 2,2 s con 30 logins, y de 3,4 a 6,7 s con 100.
10. **Tantos hilos como procesadores.** No elegida: en el plan de hoy no se sabe cuántos ve la aplicación. Con dos hilos en un
    procesador, el catálogo también respondió en 0,02 s.

## Evidencia

- `docs/deuda/BE-102/verificacion.md`: las dos causas, y en la sección D de su adenda las medidas con el catálogo vacío, contra
  PostgreSQL 16.16, con el servidor en un proceso y un procesador. Comparan variantes; no predicen los tiempos de Azure.
- `docs/deuda/BE-102/plan.md`, enmienda E1: las medidas con 16 paquetes, con uno y con dos hilos propios. Corrigen lo que la
  sección D decía de los hilos por defecto. Con más de un procesador no se midió nada.
- `docs/deuda/BE-102/ronda-postgres.md`: el resultado contra el PostgreSQL local de David.
- El plan del servidor, Free F1: captura de David del 29 dic 2026, con 1 GB de memoria y "N/A" en vCPU; la describe E1.
- Microsoft, cupos de App Service (`https://learn.microsoft.com/en-us/azure/app-service/web-sites-monitor`): al pasarse del cupo
  de procesador, la aplicación se detiene y responde 403 hasta que se renueva.
- OWASP, Authentication Cheat Sheet
  (`https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html`): un login que responde antes cuando el
  usuario no existe deja saber cuáles existen; propone hacer el mismo cálculo en los dos casos.
- SQLAlchemy 2.0, Session Basics (`https://docs.sqlalchemy.org/en/20/orm/session_basics.html`): la conexión queda tomada hasta
  que termina la transacción, y `commit()` la devuelve al fondo.
- Las tres páginas las leyó la sesión Mentor el 29 dic 2026 con una herramienta que las resume, no enteras.
