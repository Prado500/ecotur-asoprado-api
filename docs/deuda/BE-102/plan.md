# PLAN — BE-102: Calcular las claves fuera del bucle y sin retener la conexión

> Fuente: `docs/deuda/BE-102/verificacion.md` (confirmada; **rige su adenda del 29 dic**, secciones A a F).
> Base: `36d2c45`, rama `item/be-102` (en `app/` y `tests/`, el código de `63d153f`, la línea base).
> **Estado: aprobado por David el 29 dic 2026 (15:16), sin enmiendas,** con las dos correcciones de abajo. Literal: "apruebo el plan el adr y las 2 correcciones". Con él acepta ADR-0045 (`{fecha}` es 29 dic 2026). **Enmendado con E1** (David, 16:45; al final): vuelve al planificador, que añade una fase; hasta entonces, donde el plan y E1 difieran, rige E1. Qué fases están ejecutadas lo dice `progress.json`.
> Calibre chico (adenda, E): el plan sale de leer el código; lo que había que medir está en la sección D de la adenda.

## Donde la sección C y el código no coinciden

Dos correcciones. Las demás consecuencias se sostienen al leer el código.

1. **C13 dice que ningún código cambia, y con una clave de más de 72 bytes cambian tres.** C12 ya declara el del login: con un correo que no
   existe, de 401 a 500. Falta el de las altas: un registro repetido, o el alta repetida de un superadmin, responde hoy 400, porque el rechazo
   (`app/services/user_service.py:126-127` y `:532-535`) va antes del cálculo (`:136` y `:544`). Con la clave calculada antes de consultar, será
   500. Leído en el código; no reproducido por HTTP. Lo cierra BE-99 (A5), y ADR-0045 lo declara. Con claves de 72 bytes o menos, C13 se cumple.
2. **C4 se queda corta en el alta por un superadmin: no basta con soltar, también hay que calcular antes de consultar.** Si la consulta del
   duplicado (`:528`) siguiera delante, entre ella y el `INSERT` pasarían unos 0,25 s con el bucle ya libre para atender a otros: un doble clic que
   hoy casi siempre recibe 400 recibiría 409 (`app/main.py:133-149`). Razonado, no medido. Las dos altas quedan en el mismo orden: calcular,
   consultar, guardar. Cuesta 0,25 s de procesador en un alta repetida, como C4 ya acepta en el registro.

## Resumen para aprobación

- **Qué cambia:** el login, el registro y el alta por un superadmin calculan la clave en otro hilo y sin conexión tomada, y el servidor sigue
  atendiendo a los demás. El login de un correo que no existe hace el mismo cálculo que el de uno que existe, y tarda lo mismo. El registro y el
  reenvío del enlace devuelven su conexión antes de que salga el correo.
- **Qué no cambia para el usuario:** ni un clic, ni una pantalla, ni un mensaje, ni un código, con una excepción rara: una clave de más de 72 bytes
  (correcciones, 1). Un login con una cuenta que existe tarda lo de siempre. **Al cliente no se le pide nada.**
- **Qué se declara sin resolver:** el login no va más rápido, lo que mejora es que los demás no esperan; un correo inventado y un registro
  repetido pasan a costar 0,25 s de procesador, y la API no tiene límite de peticiones; el registro sigue diciendo que un correo o una cédula ya
  existen; la clave de más de 72 bytes sigue dando 500, hasta BE-99; y un correo se pierde si el servidor se reinicia antes de enviarlo, como hoy.
- **Tamaño:** tres fases y 8 archivos, sin migración, sin variable nueva y sin tocar el fondo de conexiones. **Una parada tuya, después de la
  fase B,** contra tu PostgreSQL local: la ronda escribe cuentas de prueba y las retira.
- **Riesgo principal:** que en algún sitio quede el hilo sin la conexión suelta, que con mucha carga es peor que lo de hoy. La suite comprueba en
  cada sitio que no hay transacción abierta al calcular; que el fondo no se agota lo prueba la ronda.
- **Decisiones que confirmas al aprobar:** C1 a C15 con las dos correcciones de arriba, las elecciones de "Diseño" y el texto de ADR-0045.

## Objetivo y decisiones bloqueadas

Que el servidor siga atendiendo mientras se calcula una clave (RNF-04), sin que la espera pase del bucle al fondo de conexiones.

1. La conexión se suelta antes de calcular (B1), con `commit()` y nunca con `rollback()` (C2). El fondo no se toca (C6).
2. El login de un correo que no existe calcula igual, contra una clave de mentira que nunca deja entrar (B2, C8).
3. En el registro y en el reenvío, la conexión se suelta después de la última escritura y antes del correo (B3, C11).
4. `get_password_hash` y `verify_password` siguen síncronas; el comando del primer superadmin no cambia (C5).
5. Ningún commit deja un hilo sin su conexión suelta en el mismo sitio (C1), y ninguno lleva `!` (C13).

## Diseño: lo que este plan elige

- **`UserService` recibe la `UnitOfWork` (`unit_of_work`, obligatoria):** ya envuelve la sesión de la petición, y es la pieza que este servicio
  necesitará el día que A3 migre sus repositorios; otra clase haría lo mismo sobre la misma sesión.
- **`UnitOfWork.release_connection()`, un método nuevo que confirma por dentro:** el nombre dice que se devuelve la conexión, no que se guarda algo,
  y evita explicar un `commit()` extraño en cuatro sitios (C2).
- **La salida al hilo va en cada llamador, con `asyncio.to_thread` a la vista:** soltar y calcular se leen juntos, y quien llama es quien sabe si
  hay algo que soltar; escondida en `security.py`, sería fácil usarla con la conexión tomada.
- **La clave de mentira, `ABSENT_ACCOUNT_HASH`, es una constante de `user_service.py`:** solo la usa el login. Es fija, y no calculada al arrancar,
  para que el test de C8 pueda caer si cambia el costo.

## Análisis del redactor

- **Orden.** A trae la pieza que suelta la conexión y la usa en el login. B depende de A. C describe lo que quedó, con la ronda ya corrida. A no es la
  más pequeña (lo es C, de documentos): va primero porque B necesita su constructor.
- **En el registro no hay nada que soltar antes de calcular:** la ruta es pública, ningún guard abre la sesión, y se calcula antes de la primera
  consulta. En el alta por un superadmin la abrió el guard (`app/api/dependencies.py:267`), y se suelta al empezar.
- **Qué vuelve a tomar la conexión al final:** los `refresh()` tras el `commit()` (`app/repositories/audit_repository.py:42` y
  `app/repositories/user_repository.py:153`). Por eso se suelta después de ellos. Lo que el router lee luego ya está cargado, y
  `expire_on_commit=False` lo conserva.
- **C7, comprobada:** `get_current_user` relee la cuenta y rechaza la inactiva (`app/api/dependencies.py:267-270`).
- **Riesgo de `release_connection()`:** confirma lo que la sesión tenga pendiente. En los cuatro sitios no hay nada a medias; su docstring prohíbe
  llamarla entre dos escrituras que tengan que ir juntas.
- **Tests que congelan algo:** los del login y las altas en `tests/test_user_service.py` y `tests/test_auth.py`. Ninguno se afloja; cambian solo las
  dos construcciones de `UserService` (`tests/test_user_service.py:90` y `tests/test_token_failure_paths.py:83`).
- **Los README no cambian:** ninguna línea habla de cuánto tarda el login ni de cómo se calcula la clave, y el contrato es el mismo.

## Regla de alcance

**Sí:** lo que nombran las tres fases. **No:** `app/core/`, `app/db/`, `app/schemas/`, `app/api/routers/`, `app/cli/`,
`app/services/superadmin_bootstrap.py`, los demás repositorios y sus `commit()`, `alembic/`, `Dockerfile`, el costo de `bcrypt`, `echo=True`, las
rutas de imágenes, los ADR aceptados, y `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md` y `docs/backlog.md`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

### Fase A — El login: soltar, calcular en otro hilo y la clave de mentira
- **Parada de David: no**
- **Archivos (5):** `app/repositories/unit_of_work.py`, `app/services/user_service.py`, `app/api/dependencies.py`, `tests/test_user_service.py`,
  `tests/test_token_failure_paths.py`
- **Cambios exactos:**
  - `UnitOfWork.release_connection()`: termina con `commit()` la transacción que solo leyó. Su docstring dice que devuelve la conexión al fondo, que
    las filas cargadas siguen legibles (con `rollback()` no) y que no va entre dos escrituras que tengan que quedar juntas.
  - `UserService` recibe `unit_of_work`; `get_user_service` la construye sobre la sesión de la petición, la misma de sus repositorios (ADR-0030).
  - `ABSENT_ACCOUNT_HASH`: el resultado de `get_password_hash` sobre un texto al azar que se descarta. Su comentario dice que no es un secreto.
  - `authenticate_user`: lee la cuenta, suelta la conexión y compara en otro hilo, con el hash de la cuenta o, si no hay, con el de mentira. Sin
    cuenta falla siempre, dé lo que dé la comparación. El 403 sigue después. Su docstring explica el orden y cita ADR-0045.
- **Tests (RED primero):**
  - El bucle atiende mientras se compara: la comparación es un doble que avisa de que empezó y espera, con un tope, una señal que solo el bucle
    puede darle después de ese aviso. La recibe. No depende de lo que tarde la máquina.
  - Con repositorio y sesión reales, al empezar la comparación la sesión no tiene transacción abierta: con un correo que existe y con uno que no.
  - Un correo que no existe, y una cuenta en la papelera, pasan una vez por la comparación, con la clave enviada y `ABSENT_ACCOUNT_HASH`.
  - `ABSENT_ACCOUNT_HASH` lleva el mismo algoritmo y el mismo costo que un hash recién hecho con `get_password_hash`, y la comparación lo acepta sin error.
  - Congelan lo que ya se cumple, y no salen en rojo: sin cuenta, `InvalidCredentialsError` aunque la comparación dé verdadero; por HTTP, la clave
    errada y el correo que no existe dan el mismo código, cuerpo y cabecera; una cuenta inactiva da 401 con la clave errada y 403 con la
    correcta; y el token de un login correcto abre `GET /usuarios/mi-perfil`.
- **Criterio de aceptación:** los casos nuevos fallaron antes, menos los que congelan, y pasan después; `app/core/security.py` no cambia; compuerta en verde.
- **Fuera de alcance de esta fase:** las dos altas y el correo (B), que siguen calculando dentro del bucle.
- **Commit:** `fix(auth): compute the login password off the event loop`
  ```text
  bcrypt takes about 0.25 s and ran inside the event loop, so while one
  person signed in the server answered nobody else (BE-102, ADR-0045).

  - user_service: the login reads the account, gives its connection back
    and only then compares the password, in another thread. The thread
    alone would move the queue to the connection pool, and under heavy
    load that is worse than blocking.
  - user_service: an email with no account goes through the same
    comparison, against a hash of nobody. It used to answer in 3 ms, and
    that told which emails have an account. It never lets anyone in.
  - unit_of_work: release_connection ends a transaction that only read.
    It commits because a rollback would expire the account just loaded.

  The answers of the login do not change for a password of up to 72
  bytes. A longer one already failed with 500 when the account existed,
  and now it does for any email.
  ```

### Fase B — Las dos altas y el correo
- **Parada de David: sí** (qué muestra la ronda, abajo)
- **Archivos (4):** `app/services/user_service.py`, `tests/test_user_service.py`, `tests/test_auth.py`, `tests/test_verification_resend.py`
- **Cambios exactos:**
  - `register_tourist`: tras comprobar las dos versiones y antes de la primera consulta, calcula la clave en otro hilo. Después de la fila de
    auditoría, suelta la conexión.
  - `create_administrative_account`: suelta la conexión que abrió el guard, calcula la clave en otro hilo y después consulta el duplicado.
  - `resend_verification_link`: suelta la conexión después de guardar la hora del envío.
  - Los tres docstrings dicen el porqué del orden y citan ADR-0045.
- **Tests (RED primero):**
  - En cada alta, el bucle atiende mientras se calcula la clave, con el doble de la fase A.
  - En cada alta, con sesión real, no hay transacción abierta al empezar el cálculo, y todavía no se consultó el duplicado. En la del superadmin,
    la sesión llega con la transacción que abre leer su cuenta.
  - En el registro y en el reenvío, por HTTP y con la sesión de la petición a la vista: cuando corre la tarea del correo, no hay transacción
    abierta. Después quedan guardadas la cuenta y su fila de auditoría, en el registro, y la hora del envío, sin fila, en el reenvío.
  - Congelan lo que ya se cumple, y no salen en rojo: una versión vencida, de cada texto, se rechaza sin calcular ninguna clave; un registro
    repetido y un alta repetida por un superadmin dan 400 y no dejan ni cuenta ni fila de auditoría nuevas.
- **Criterio de aceptación:** los casos nuevos fallaron antes, menos los que congelan, y pasan después; 1954 tests o más y 99,54 % o más; compuerta en
  verde; y la ronda de David muestra lo de abajo.
- **Fuera de alcance de esta fase:** el comando del primer superadmin; la clave de más de 72 bytes (ningún test fija ese 500); una cola para el correo.
- **Commit:** `fix(users): free the loop and the connection when creating accounts`
  ```text
  Creating an account blocked the server as the login did, and it kept a
  connection while the verification email went out (BE-102, ADR-0045).

  - user_service: both ways of creating an account compute the password
    in another thread and before their first query. The registration has
    no connection to give back then; the one by a superadmin gives back
    the one its guard opened. Checking for a duplicate after computing
    also keeps that check next to the insert.
  - user_service: the registration and the resend give their connection
    back after their last write, so a slow mail server does not use up
    the pool.

  A repeated registration now costs the computation before its 400, and
  with a password of more than 72 bytes it fails with 500 instead. What
  is stored and what is audited do not change.
  ```

### Fase C — ADR-0045
- **Parada de David: no**
- **Archivos (1):** `docs/adr/0045-la-clave-se-calcula-fuera-del-bucle-y-sin-conexion-tomada.md` (nuevo)
- **Cambios exactos:** el texto literal de abajo. Empieza con `docs/deuda/BE-102/ronda-postgres.md` ya en el repositorio.
- **Tests (RED primero):** ninguno; es un documento. La comprobación es la "Verificación final", entera.
- **Criterio de aceptación:** el texto coincide con el de este plan, y la verificación final da lo que dice.
- **Fuera de alcance de esta fase:** el código, los README y `AGENTS.md`, que va como residual.
- **Commit:** `docs(auth): record the password computation off the loop in ADR-0045`
  ```text
  The thread and the released connection only work together, and nothing
  in the code stops someone from undoing one of them. The ADR says why,
  with the measurements of each variant, and what stays unsolved.
  ```

## Lo que tiene que mostrar la ronda (después de la auditoría de B y antes de C)

Contra el PostgreSQL local de David, con un comando y la aplicación en un proceso. El guion lo escribe la sesión Mentor. **Cualquier diferencia la
detiene.** El correo es un doble: no sale ninguno.

1. **El catálogo mientras llegan 30 y 100 logins a la vez, y 30 registros:** ningún 500, y la mediana de `GET /servicios/` por debajo de la décima
   parte de la mediana de esos logins o registros. Como está hoy, las dos medianas se parecen (adenda, D).
2. **Las conexiones:** ninguna tomada por un login, un registro o un alta por un superadmin mientras calculan su clave.
3. **El correo lento:** con un correo simulado de 6 s y 30 registros a la vez, el catálogo sigue respondiendo y ninguna conexión queda tomada
   mientras sale el correo. Lo mismo en un reenvío del enlace, que no se había medido.
4. **El tiempo que delataba:** medianas de 20 logins, uno a uno, con un correo que existe y clave errada, y con uno que no existe: se diferencian en
   menos de un 10 %, y la respuesta es la misma.
5. **Cada registro con lo suyo:** tantas cuentas como registros aceptados, y una sola fila `CREATE` de auditoría para cada una.
6. **La retirada:** el guion borra las cuentas de prueba y sus filas de auditoría, también si algo falla a mitad, y comprueba que `users` y
   `audit_logs` quedan con las mismas filas que al empezar. No toca ninguna fila que no sea suya, y dice cómo retirarlas si se corta.

La constancia, `ronda-postgres.md`, se escribe y se commitea en esta parada: con el árbol sucio, el ejecutor de C se detiene.

## Texto de ADR-0045

Literal, con un solo hueco: `{fecha}` es el día en que David aprueba el plan.

```markdown
# ADR-0045 — La clave se calcula fuera del bucle y sin conexión tomada, y un correo que no existe cuesta lo mismo

- **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-102)
- **Propuesta:** Claude, `plan-redactor` (29 dic 2026), sobre las decisiones de David del 29 dic (la adenda de la
  verificación de BE-102)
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
del bucle al fondo. Con 150 logins a la vez, solo con el hilo, hubo respuestas 500 que antes no había.

Había además dos cosas junto a esas. El login de un correo que no existe no calculaba nada y respondía en 3 ms, contra 250 de
uno que existe: el tiempo decía qué cuentas hay. Y el registro y el reenvío del enlace retenían su conexión mientras salía el
correo.

## Decisión

1. **La clave se calcula en otro hilo,** con `asyncio.to_thread`, en el login, el registro y el alta por un superadmin.
   `get_password_hash` y `verify_password` siguen síncronas: el comando que crea el primer superadmin corre en su propio
   proceso y las usa como siempre.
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

- **El login no va más rápido.** Con 100 a la vez, el último sale a los 28 s, y antes a los 25: es procesador. Lo que mejora es
  que los demás no esperan: el catálogo responde en 32 ms de mediana, y antes en 13,5 s.
- **Un correo inventado cuesta 0,25 s de procesador,** lo mismo que uno real, y un alta repetida también, antes de su 400. La API
  no tiene límite de peticiones.
- **La enumeración no queda cerrada:** el registro sigue diciendo que un correo o una cédula ya existen (ADR-0023).
- **Una clave de más de 72 bytes responde 500,** porque `bcrypt` la rechaza. En el login ya no delata la cuenta: antes era 500 si
  existía y 401 si no, y ahora es 500 en los dos casos. Un alta repetida con una clave así pasa de 400 a 500. Se arregla en el
  backlog BE-99, con las demás entradas que fallan más adentro.
- **Un correo que no ha salido se pierde si el servidor se reinicia,** como antes. El turista puede pedir otro enlace (ADR-0023).
- **Los hilos son los del ejecutor por defecto,** que el bucle de `asyncio` usa también para resolver nombres de red: con muchas
  claves en cola, algo que necesite resolver uno puede esperar su turno. En lo medido basta, y no hay uno propio.
- **Un `commit()` después de leer extraña a quien lo lee:** por eso tiene un método con su nombre.
- **La suite no ve agotarse el fondo,** porque usa una sola conexión. Comprueba que el bucle atiende y que no hay transacción
  abierta al calcular ni al salir el correo; lo demás lo prueba la ronda contra PostgreSQL.

## Alternativas consideradas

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

## Evidencia

- `docs/deuda/BE-102/verificacion.md`: las dos causas, y en la sección D de su adenda las medidas de este ADR, contra
  PostgreSQL 16.16, con el servidor en un proceso y un procesador. Comparan variantes; no predicen los tiempos de Azure.
- `docs/deuda/BE-102/ronda-postgres.md`: el resultado contra el PostgreSQL local de David.
- OWASP, Authentication Cheat Sheet
  (`https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html`): un login que responde antes cuando el
  usuario no existe deja saber cuáles existen; propone hacer el mismo cálculo en los dos casos.
- SQLAlchemy 2.0, Session Basics (`https://docs.sqlalchemy.org/en/20/orm/session_basics.html`): la conexión queda tomada hasta
  que termina la transacción, y `commit()` la devuelve al fondo.
- Las dos páginas las leyó la sesión Mentor el 29 dic 2026 con una herramienta que las resume, no enteras.
```

## Verificación final

En la raíz, con Git Bash, tras la fase C. Entre paréntesis, lo que dan hoy. Los docstrings y comentarios nuevos nombran las funciones sin
paréntesis y no escriben `asyncio.to_thread(`: así estos números cuentan solo código.

```bash
# 1. Las salidas al hilo → 3, todas en app/services/user_service.py (hoy 0)
grep -rn "asyncio.to_thread(" app --include=*.py
# 2. Llamadas directas a las funciones de clave → 1, superadmin_bootstrap.py:59 (hoy 4)
grep -rnE "(get_password_hash|verify_password)\(" app --include=*.py | grep -v "def "
# 3. Dónde se suelta la conexión → 4, en user_service.py: login, registro, reenvío y alta por un superadmin (hoy 0)
grep -rn "unit_of_work.release_connection()" app --include=*.py
# 4. Confirmaciones en repositorios → 9, la nueva en unit_of_work.py (hoy 8)
grep -rnE "await self\.(db\.)?commit\(\)" app/repositories --include=*.py | wc -l
# 5. Construcciones de UserService → 3 (hoy 3); y el fondo, sin configurar → 0 (hoy 0)
grep -rnE "\bUserService\(" app tests --include=*.py | wc -l
grep -rnE "pool_size|max_overflow|pool_timeout" app --include=*.py | wc -l
# 6. Lo que no se toca → sin salida
git diff --name-only 36d2c45 HEAD -- app/core app/db app/models app/schemas app/api/routers app/cli app/main.py app/services/superadmin_bootstrap.py app/services/audit_service.py app/repositories/user_repository.py app/repositories/audit_repository.py alembic tests/conftest.py pyproject.toml constraints.txt .env.example Dockerfile README.md README.es.md docs/adr/0023-*.md docs/adr/0030-*.md docs/adr/0042-*.md
# 7. Ningún commit rompe el contrato → sin salida
git log --format=%s 36d2c45..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 8. El ADR, con su fecha puesta → un archivo; 0
ls docs/adr/0045-*.md
grep -c "{fecha}" docs/adr/0045-*.md
# 9. Los archivos del ítem → 8
git diff --name-only 36d2c45 HEAD -- app tests docs/adr | wc -l
# 10. Compuerta → código 0; 1954 tests o más; cobertura de 99,54 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

1. **`AGENTS.md` §3** (David lo lee; lo coloca la sesión Mentor). Una viñeta nueva, después de "Reenvío del enlace (ADR-0023)":
   > - **Claves y conexiones (ADR-0045):** en la web, una clave se calcula o se compara con `asyncio.to_thread`, nunca dentro del bucle, y nunca
   >   con una conexión tomada: antes se llama a `UnitOfWork.release_connection()`, o se calcula antes de la primera consulta si nadie abrió la
   >   sesión. El hilo sin la conexión suelta es peor que nada con mucha carga. `release_connection()` confirma una transacción que solo leyó:
   >   no va entre dos escrituras que tengan que quedar juntas. El login de un correo que no existe compara contra `ABSENT_ACCOUNT_HASH`, con el
   >   costo de una clave real, y falla siempre. El registro y el reenvío sueltan la conexión después de su última escritura, antes del correo:
   >   una escritura nueva en ellos va antes de soltarla.
2. **La clave de más de 72 bytes, a `(backlog BE-99)`:** `UserCreate.password` y `UserLogin.password` no tienen máximo (`app/schemas/user.py:87` y
   `:169`), y `bcrypt` 5.0.0 lanza `ValueError`. El límite es en bytes, no en caracteres: 37 eñes ya lo pasan. Afecta al login, al registro y al
   alta por un superadmin.
3. **Las rutas de imágenes retienen su conexión mientras esperan a Azure** (`app/services/tourist_services_service.py:109`, `:283`, `:401` y `:409`;
   rincón 3). Leído, sin medir. Fila nueva en `docs/backlog.md`, sugerida `Sale → B-FUTURO`: son rutas de admin, con poca concurrencia.

## Referencias

**Context7 no se consultó:** su servidor no conectó en esta sesión (tiempo agotado a los 30 s). OWASP y SQLAlchemy se citan por la sección F de la
adenda, no por lectura propia. Lo demás se leyó en la librería instalada en `venv/`:

- Python 3.14 · `asyncio.to_thread`: usa el ejecutor por defecto del bucle. Leído en su código fuente.
- SQLAlchemy 2.0.48 · `Session.commit`: sin transacción abierta no toca la base; `expire_on_commit=False` evita que expire lo cargado. Leído en su docstring.
- bcrypt 5.0.0 · con 72 bytes compara y con 73 lanza `ValueError`; un hash nuevo empieza por `$2b$12$`. Ejecutado con el Python del `venv/`.
- **Sin consultar:** la documentación oficial de `asyncio.to_thread` y la de `bcrypt` sobre hilos. Que el bucle queda libre está medido (adenda, D).

## Enmiendas aprobadas

### E1 — Las claves se calculan en un hilo propio, uno solo (David, 29 dic 2026, 16:28 y 16:45; escrita por la sesión Mentor a las 16:46)

**Literal.** 16:28: "ok, hilos propios para las claves. por si acaso, estoy usando un app service plan de azure bajo la capa gratuita para
estudiantes, en la imagen anexa vez sus caracteristicas" (la captura muestra el plan Free F1: 1 GB de memoria y "N/A" en vCPU). 16:45, sobre
las líneas de ADR-0045 de abajo: "apruebo esas lineas y la enmienda e1 con un oslo hilo".

**Por qué.** La sección D de la adenda se midió **sin ningún paquete en la base,** y de ahí sacó que "el ejecutor de hilos por defecto basta":
no es cierto. Al probar el guion de la ronda contra el código de `d688510`, la sesión lo volvió a medir con 16 paquetes activos (lo demás,
como en D: `uvicorn` con `uvloop` en un procesador, el cliente y PostgreSQL 16.16 en otro). `asyncio.to_thread` calcula con cinco hilos en
un equipo de un procesador, y entre los cinco le dejan al bucle más o menos la sexta parte. Lo que tarda el catálogo, mediana / peor, en ms:

| Variante | 30 logins | 100 logins | 30 registros |
|---|---|---|---|
| `63d153f` (antes del ítem) | 4014 / 7447 y 3939 / 6849 | 13630 / 22321 y 13501 / 24837 | sin medir |
| `d688510` (fases A y B) | 2234 / 5070, 2132 / 4153 y 272 / 923 | 3379 / 10600, 5736 / 13420 y 6694 / 15577 | 122 / 597, 84 / 2382 y 52 / 465 |
| A y B, con un hilo propio | 20 / 59, 23 / 56 y 15 / 119 | 24 / 316, 26 / 587 y 17 / 283 | 15 / 39, 18 / 42 y 14 / 26 |
| A y B, con dos hilos propios | 19 / 192, 22 / 135 y 19 / 162 | 23 / 684 y 22 / 602 | sin medir |

- **El login no se hace más lento:** con 30 a la vez, medianas de 4,2 a 4,6 s con un hilo, y de 5,1 a 5,6 s con las fases A y B. Con 100, el
  último sale a los 26,3 s, y antes del ítem a los 25,0. Con 150 y un hilo, el catálogo en 18 / 418 y ningún 500.
- **Con el bucle de `asyncio`** (el de Windows) y un hilo: 14 / 126, 18 / 134 y 12 / 64 con 30 logins, y 12 / 297 y 14 / 300 con 100. Con el
  ejecutor por defecto, además, abrir una conexión a un nombre como `localhost` espera su turno detrás de las claves: en una corrida del
  guion, el peor catálogo tardó 29 s.
- **Por qué uno y no tantos como procesadores:** el plan F1 no dice cuántos hay. Con más de un procesador no se midió nada.

**Qué cambia en el plan:**
1. **Fase nueva, la C: el hilo de las claves.** ADR-0045 pasa a ser la fase D. **`Parada de David: sí` pasa de la B a la C:** la ronda se corre
   sobre el código con el hilo propio. Las fases A y B están ejecutadas y auditadas: no se reescriben.
2. **La C hace esto:** las tres claves de la web (login, registro y alta por un superadmin) se calculan en un hilo reservado para ellas, uno
   solo por proceso, creado una vez. No queda ningún `asyncio.to_thread` en `app/`. El número es una constante con nombre, en un solo sitio,
   con un comentario que diga por qué es uno; no es una variable de `Settings` (C6). Dónde vive la pieza lo elige el planificador, y para eso
   se levanta la prohibición de tocar `app/core/` en un solo archivo, si hace falta. Di qué pasa con las claves en cola cuando el servidor se
   apaga. `get_password_hash` y `verify_password` siguen síncronas (C5), y el orden soltar, calcular y consultar no cambia.
3. **Sus tests, RED primero:** dos claves pedidas a la vez no se calculan nunca a la vez; una clave se calcula aunque el ejecutor por defecto
   del bucle esté ocupado; y los de A y B siguen pasando sin aflojar ninguna aserción.
4. **Lo que tiene que mostrar la ronda, cambia en el punto 1:** la aplicación corre en un servidor aparte, atado a un procesador; y no solo la
   mediana del catálogo, también 19 de cada 20 de sus respuestas, quedan por debajo de la décima parte de la mediana de los logins o
   registros. Con la mediana sola, el código de las fases A y B pasó en una corrida y falló en otras. Los demás puntos no cambian.
5. **ADR-0045:** las líneas de abajo van literales. **Sale** la consecuencia que empieza "Los hilos son los del ejecutor por defecto", que
   deja de ser cierta. En "Evidencia" entran esta enmienda, el plan F1 (captura de David, 29 dic) y la página de Microsoft sobre los cupos.
   Donde una alternativa cite cifras de la sección D, di que se midieron con el catálogo vacío.
6. **El texto de `AGENTS.md` §3** (residual 1) deja de nombrar `asyncio.to_thread` y nombra la pieza nueva.
7. **Los residuales ganan uno:** en el login, una clave con un sustituto suelto (`"\ud800"`) responde 500; va a `(backlog BE-99)` con la de más
   de 72 bytes. Es el hallazgo opcional de la auditoría de A, y con esto queda cerrado. El de B corrige una frase del handoff y no pide nada.

**Líneas de ADR-0045, literales:**

*Contexto, al final del párrafo que empieza "Sacarlo a otro hilo no basta":*
> Y tampoco basta cualquier hilo: `asyncio.to_thread` usa los del ejecutor por defecto, que con un procesador son cinco, y entre todos le dejan
> al bucle más o menos la sexta parte. Con 16 paquetes en el catálogo, volvía a tardar segundos.

*Decisión 1, en lugar de su primera frase:*
> **La clave se calcula en otro hilo, uno solo y reservado para las claves,** en el login, el registro y el alta por un superadmin. Se calculan
> de una en una, y la que espera su turno no tiene conexión tomada.

*Consecuencias, en lugar de "El login no va más rápido":*
> **El login no va más rápido.** Con 100 a la vez, el último sale a los 26 s, y antes a los 25. Lo que mejora es que los demás no esperan: el
> catálogo, con 16 paquetes, responde en unos 0,02 s de mediana, y antes en 13,5 s.

*Consecuencias, nuevas:*
> **Un hilo calcula unas cuatro claves por segundo.** En un servidor con más procesadores no los aprovecha: entonces se cambia ese número, que
> vive en un solo sitio, y se vuelve a medir.

> **El servidor de hoy es el plan gratuito de App Service (F1),** que no promete un procesador y limita sus minutos por día. Cada intento de
> login gasta de ese cupo, también el de un correo inventado. Al agotarse, Azure detiene la aplicación hasta que el cupo vuelve.

> **En el login, una clave con un carácter que no se puede pasar a UTF-8 también responde 500,** como la de más de 72 bytes. Se arregla en BE-99.

*Alternativas, nuevas:*
> **Los hilos por defecto (`asyncio.to_thread`), soltando la conexión.** Es lo que hicieron las fases A y B. Medida con 16 paquetes: el catálogo
> tardó de 0,3 a 2,2 s con 30 logins, y de 3,4 a 6,7 s con 100.

> **Tantos hilos como procesadores.** No elegida: en el plan de hoy no se sabe cuántos ve la aplicación. Con dos hilos en un procesador, el
> catálogo también respondió en 0,02 s.

**Fuente de los cupos,** leída por la sesión Mentor el 29 dic con una herramienta que la resume:
`https://learn.microsoft.com/en-us/azure/app-service/web-sites-monitor` (al pasarse del cupo de procesador, la aplicación se detiene y responde
403 hasta que se renueva). Esa página no da la cifra: los 60 minutos al día salen de una respuesta del foro de Microsoft, y el ADR no los cita.

**Vuelve al planificador,** que rehace lo que depende de esto: el resumen, las decisiones bloqueadas, el diseño, el análisis, la regla de alcance, las
fases C y D, la ronda, el texto de ADR-0045, la verificación final, los residuales y `progress.json` (`current_target` sigue en `Fase_C`).
