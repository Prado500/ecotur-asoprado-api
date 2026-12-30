# PLAN — BE-102: Calcular las claves fuera del bucle y sin retener la conexión

> Fuente: `docs/deuda/BE-102/verificacion.md` (confirmada; **rige su adenda del 29 dic**, secciones A a F) y, donde difieran, la enmienda E1.
> Base: `36d2c45`, rama `item/be-102` (en `app/` y `tests/`, el código de `63d153f`, la línea base).
> **Estado: aprobado por David el 29 dic 2026 (16:55), en esta versión, rehecha con E1,** con la fase C y el texto de ADR-0045 que trae. Literal: "apruebo todo". `{fecha}` es 29 dic 2026. Lo aprobado antes sigue en pie:
> - **Aprobado por David el 29 dic 2026 (15:16), sin enmiendas,** con las dos correcciones de "Donde la sección C y el código no coinciden". Literal: "apruebo el plan el adr y las 2 correcciones". Con él acepta ADR-0045.
> - **Enmendado con E1** (David, 16:45; al final). Donde el plan y E1 difieran, rige E1.
> - **Enmendado con E2** (David, 17:49 y 17:54; al final): un criterio de la ronda y una consecuencia del ADR, ya puestos en su sitio.
>
> Las fases A y B están ejecutadas (`4d28c33` y `61f2780`) y auditadas en PASS; el estado de cada fase lo dice `progress.json`.
> Calibre chico (adenda, E): el plan sale de leer el código; lo que había que medir está en la sección D de la adenda y en E1.

## Donde E1 y el código no coinciden

**Nada de E1 choca con el código.** Hay una condición que E1 no nombra, y dos frases ya escritas que quedan viejas:

1. **Las dos funciones de clave tienen que seguir nombradas en `user_service.py`.** Siete tests de A y B las sustituyen por su nombre en ese módulo
   (`tests/test_user_service.py:427`, `:452`, `:471`, `:495`, `:914`, `:952` y `:976`). Si la pieza nueva las llamara por su cuenta, esos dobles no
   actuarían, y los tests caerían o dejarían de probar algo. Por eso la pieza recibe la función que tiene que correr, y ningún test de A y B
   cambia. Leído, no ejecutado: lo demuestra la compuerta de la C.
2. **El criterio de aceptación de la B pide la ronda,** y la B no se reescribe: se cumple con la de la C.
3. **La sección D de la adenda dice que el ejecutor por defecto basta** (`verificacion.md:246-247`). E1 lo desmiente, y rige E1.

Las líneas de `user_service.py` que cita la sección siguiente son las de `36d2c45`, antes de las fases A y B.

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

- **Qué cambia respecto a lo que aprobaste a las 15:16:** una fase nueva, la C. Las claves del login, del registro y del alta por un superadmin se
  calculan en un hilo reservado para ellas, uno solo, de una en una. Con los hilos por defecto, que es lo que hay hoy en la rama, el catálogo
  volvía a tardar segundos con 16 paquetes; con uno propio, unos 0,02 s (E1).
- **Qué hace el ítem entero:** el servidor sigue atendiendo mientras se calcula una clave, y nadie retiene una conexión mientras calcula, mientras
  espera su turno o mientras sale el correo. El login de un correo que no existe tarda lo mismo que el de uno que existe.
- **Qué no cambia para el usuario:** ni un clic, ni una pantalla, ni un mensaje, ni un código, con una excepción rara: una clave de más de 72 bytes
  o, en el login, con un carácter que no se puede pasar a UTF-8. La fase C no cambia ninguna respuesta. **Al cliente no se le pide nada.**
- **Qué se declara sin resolver:** el login no va más rápido, y un hilo calcula unas cuatro claves por segundo: muchos intentos a la vez retrasan el
  login de todos, aunque no el resto. Un correo inventado y un registro repetido cuestan 0,25 s de procesador; la API no tiene límite de
  peticiones, y el plan gratuito de Azure limita los minutos por día. El registro sigue diciendo que un correo o una cédula ya existen. Esas
  claves raras siguen dando 500, hasta BE-99. Y un correo se pierde si el servidor se reinicia antes de enviarlo, como antes.
- **Tamaño:** cuatro fases, dos ya hechas, y 9 archivos en total; la C toca 3 y la D, 1. Sin migración, sin variable nueva y sin tocar el fondo de
  conexiones. **Una parada tuya, después de la fase C,** contra tu PostgreSQL local: la ronda escribe cuentas de prueba y las retira.
- **Riesgo principal:** que en un servidor con más de un procesador un solo hilo se quede corto; ahí no se midió nada. Se cambia un número, en un
  solo sitio, y se vuelve a medir.
- **Lo que confirmas al aprobar:** dónde vive el hilo y cómo se llama ("Diseño"), que al apagar el servidor las claves en cola se terminan, y el
  texto de ADR-0045, con tus líneas de E1 literales y lo que cambia alrededor de ellas.

## Objetivo y decisiones bloqueadas

Que el servidor siga atendiendo mientras se calcula una clave (RNF-04), sin que la espera pase del bucle al fondo de conexiones ni el cálculo le
quite el procesador al bucle.

1. La conexión se suelta antes de calcular (B1), con `commit()` y nunca con `rollback()` (C2). El fondo no se toca (C6).
2. El login de un correo que no existe calcula igual, contra una clave de mentira que nunca deja entrar (B2, C8).
3. En el registro y en el reenvío, la conexión se suelta después de la última escritura y antes del correo (B3, C11).
4. `get_password_hash` y `verify_password` siguen síncronas; el comando del primer superadmin no cambia (C5).
5. Ningún commit deja un hilo sin su conexión suelta en el mismo sitio (C1), y ninguno lleva `!` (C13).
6. Las tres claves de la web se calculan en un hilo reservado para ellas, **uno solo por proceso,** creado una vez. No queda ningún
   `asyncio.to_thread` en `app/` (E1).
7. El número de hilos es una constante con nombre, en un solo sitio, y no una variable de `Settings` (E1, C6).
8. El orden soltar, calcular y consultar no cambia, y los tests de A y B siguen pasando sin aflojar ninguna aserción (E1).

## Diseño: lo que este plan elige

De las fases A y B, ya en el código:

- **`UserService` recibe la `UnitOfWork` (`unit_of_work`, obligatoria):** ya envuelve la sesión de la petición, y es la pieza que este servicio
  necesitará el día que A3 migre sus repositorios; otra clase haría lo mismo sobre la misma sesión.
- **`UnitOfWork.release_connection()`, un método que confirma por dentro:** el nombre dice que se devuelve la conexión, no que se guarda algo,
  y evita explicar un `commit()` extraño en cuatro sitios (C2).
- **La clave de mentira, `ABSENT_ACCOUNT_HASH`, es una constante de `user_service.py`:** solo la usa el login. Es fija, y no calculada al arrancar,
  para que el test de C8 pueda caer si cambia el costo.

De la fase C:

- **El hilo vive en un módulo nuevo, `app/core/password_thread.py`:** es infraestructura y no una regla de cuentas, así que no va en el servicio; y
  aparte de `security.py`, el comando del primer superadmin, que lo importa, no carga un hilo que no usa. Es el único archivo de `app/core/` que se toca.
- **La pieza es una función, `run_in_password_thread(función, argumentos)`:** el nombre dice dónde corre y para qué es. Recibe la función, y no la
  llama por su cuenta, por la condición 1 de arriba. La llama cada sitio, a la vista: soltar y calcular se siguen leyendo juntos.
- **El número es `PASSWORD_THREADS = 1`, en ese módulo:** al lado de lo único que lo usa, con el porqué en su comentario.
- **Al apagar el servidor no se añade nada, y las claves en cola se terminan:** `uvicorn` espera a las peticiones en curso, sin tope con el comando del
  `Dockerfile`. Si lo cortan antes, las que no empezaron se descartan con su petición. No queda nada a medias: la cuenta se guarda después de
  tener su clave. Un `lifespan` que cerrara el hilo no aportaría nada: corre cuando esas peticiones ya terminaron.

## Análisis del redactor

- **Orden.** A trajo la pieza que suelta la conexión y la usó en el login; B depende de A. C cambia en los tres sitios el hilo en que se calcula, y no
  toca el orden de A y B. D describe lo que quedó, con la ronda ya corrida.
- **Por qué la C no puede empeorar las conexiones:** en los tres sitios la conexión ya está suelta al pedir la clave, así que quien espera su turno en
  la cola tampoco la tiene. Lo comprueban los tests de A y B, que no cambian.
- **Qué usa después el ejecutor por defecto:** en `app/`, nada propio. Le queda la resolución de nombres del bucle, que deja de esperar detrás de
  las claves.
- **El hilo sirve a más de un bucle:** el ejecutor no pertenece a ninguno, y la suite, que abre uno por test, puede compartirlo. No arranca hasta
  la primera clave.
- **En el registro no hay nada que soltar antes de calcular:** la ruta es pública, ningún guard abre la sesión, y se calcula antes de la primera
  consulta. En el alta por un superadmin la abrió el guard (`app/api/dependencies.py:282`), y se suelta al empezar.
- **Qué vuelve a tomar la conexión al final:** los `refresh()` tras el `commit()` (`app/repositories/audit_repository.py:42` y
  `app/repositories/user_repository.py:153`). Por eso se suelta después de ellos. Lo que el router lee luego ya está cargado, y
  `expire_on_commit=False` lo conserva.
- **C7, comprobada:** `get_current_user` relee la cuenta y rechaza la inactiva (`app/api/dependencies.py:282-284`).
- **Riesgo de `release_connection()`:** confirma lo que la sesión tenga pendiente. En los cuatro sitios no hay nada a medias; su docstring prohíbe
  llamarla entre dos escrituras que tengan que ir juntas.
- **Tests que congelan algo:** los de A y B, en `tests/test_user_service.py`, `tests/test_auth.py` y `tests/test_verification_resend.py`: que el
  bucle atiende, que no hay transacción abierta, el orden con la consulta y las respuestas. La C solo añade casos.
- **Los README no cambian:** ninguna línea habla de cuánto tarda el login ni de cómo se calcula la clave, y el contrato es el mismo.

## Regla de alcance

**Sí:** lo que nombran las cuatro fases; de `app/core/`, solo el archivo nuevo `password_thread.py` (E1). **No:** el resto de `app/core/`, también
`security.py` y `config.py`; `app/db/`, `app/schemas/`, `app/api/routers/`, `app/cli/`, `app/main.py`, `app/services/superadmin_bootstrap.py`, los
demás repositorios y sus `commit()`, `alembic/`, `Dockerfile`, el costo de `bcrypt`, `echo=True`, las rutas de imágenes, los ADR aceptados, y
`AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md` y `docs/backlog.md`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema. **Las fases A y B ya
están ejecutadas y auditadas:** su texto es el que se ejecutó, salvo la parada de la B, que E1 pasa a la C.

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
- **Parada de David: no** (E1 la pasa a la C, con la ronda que pide su criterio de aceptación)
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

### Fase C — El hilo reservado para las claves
- **Parada de David: sí** (qué muestra la ronda, abajo)
- **Archivos (3):** `app/core/password_thread.py` (nuevo), `app/services/user_service.py`, `tests/test_user_service.py`
- **Cambios exactos:**
  - `password_thread.py`: `PASSWORD_THREADS = 1`, un ejecutor de hilos con ese número, creado una vez al cargar el módulo y con nombre propio, y
    `run_in_password_thread`, asíncrona y tipada, que corre ahí la función que recibe, con sus argumentos, y devuelve su resultado o deja pasar su
    error.
  - El comentario de `PASSWORD_THREADS` dice por qué es uno: con un procesador, varios hilos a la vez se lo quitan al bucle; el plan de Azure
    no dice cuántos hay; y para subirlo hay que volver a medir (ADR-0045).
  - El docstring del módulo dice por qué no sirve el ejecutor por defecto del bucle, y qué pasa con las claves en cola al apagar el servidor. El de
    la función, que se llama sin conexión tomada, porque la espera del turno puede ser larga.
  - `user_service.py`: el login y las dos altas llaman a `run_in_password_thread` donde hoy usan `asyncio.to_thread`, con las mismas funciones y
    argumentos, y sale el `import asyncio`. Sus tres docstrings dicen que es el hilo reservado para las claves. Nada más cambia de sitio.
- **Tests (RED primero):**
  - Un login, un registro y un alta por un superadmin, pedidos a la vez, no calculan nunca a la vez. Cada cálculo es un doble que, al entrar, espera
    con un tope corto a que entre otro: ninguno se encuentra con otro, y las tres peticiones terminan bien. Hoy se encuentran.
  - Un login calcula su clave y termina aunque el ejecutor por defecto del bucle esté ocupado: el test pone uno de un solo hilo y lo retiene hasta
    el final, y lo suelta también si falla. Hoy la clave espera detrás, y salta el tope del test.
  - Los de A y B siguen pasando: ni sus aserciones ni sus dobles cambian.
- **Criterio de aceptación:** los dos casos nuevos fallaron antes y pasan después; en el diff de `tests/test_user_service.py` no cambia ni se borra
  ninguna aserción; 1977 tests o más y 99,54 % o más; compuerta en verde; y la ronda de David muestra lo de abajo.
- **Fuera de alcance de esta fase:** `app/core/security.py`; más de un hilo, o elegir el número según el servidor; un `lifespan`; un tope de claves en
  cola o de peticiones; las claves que `bcrypt` rechaza (ningún test fija ese 500).
- **Commit:** `fix(auth): compute passwords in one thread of their own`
  ```text
  The default executor of the event loop has five threads on a server
  with one processor, and together they left the loop about a sixth of
  it: with 16 packages, the catalog took seconds again while people
  signed in (BE-102, ADR-0045).

  - password_thread: one thread per process, reserved for passwords. It
    is one because the hosting plan does not say how many processors
    there are. The number is a constant: measure again to change it.
  - user_service: the login and both ways of creating an account use it.
    They still give the connection back before they wait for their turn.

  Passwords are now computed one at a time, so many of them at once make
  a queue of their own and nobody else waits in it. No answer changes.
  ```

### Fase D — ADR-0045
- **Parada de David: no**
- **Archivos (1):** `docs/adr/0045-la-clave-se-calcula-fuera-del-bucle-y-sin-conexion-tomada.md` (nuevo)
- **Cambios exactos:** el texto literal de abajo. Empieza con `docs/deuda/BE-102/ronda-postgres.md` ya en el repositorio.
- **Tests (RED primero):** ninguno; es un documento. La comprobación es la "Verificación final", entera.
- **Criterio de aceptación:** el texto coincide con el de este plan, y la verificación final da lo que dice.
- **Fuera de alcance de esta fase:** el código, los README y `AGENTS.md`, que va como residual.
- **Commit:** `docs(auth): record the password computation off the loop in ADR-0045`
  ```text
  The reserved thread and the released connection only work together, and
  nothing in the code stops someone from undoing one of them. The ADR says
  why, with the measurements of each variant, and what stays unsolved.
  ```

## Lo que tiene que mostrar la ronda (después de la auditoría de C y antes de D)

Contra el PostgreSQL local de David, con un comando. La aplicación corre en un servidor aparte, un solo proceso atado a un procesador. El guion lo
escribe la sesión Mentor. **Cualquier diferencia la detiene.** El correo es un doble: no sale ninguno.

1. **El catálogo mientras llegan 30 y 100 logins a la vez, y 30 registros:** ningún 500; la mediana de `GET /servicios/` y, desde el segundo 2 de
   cada ráfaga, 19 de cada 20 de sus respuestas, por debajo de la décima parte de la mediana de esos logins o registros; y ninguna respuesta,
   tampoco al arrancar, tarda lo que esa mediana (E1 y E2).
2. **Las conexiones:** ninguna tomada por un login, un registro o un alta por un superadmin mientras calculan su clave.
3. **El correo lento:** con un correo simulado de 6 s y 30 registros a la vez, el catálogo sigue respondiendo y ninguna conexión queda tomada
   mientras sale el correo. Lo mismo en un reenvío del enlace, que no se había medido.
4. **El tiempo que delataba:** medianas de 20 logins, uno a uno, con un correo que existe y clave errada, y con uno que no existe: se diferencian en
   menos de un 10 %, y la respuesta es la misma.
5. **Cada registro con lo suyo:** tantas cuentas como registros aceptados, y una sola fila `CREATE` de auditoría para cada una.
6. **La retirada:** el guion borra las cuentas de prueba y sus filas de auditoría, también si algo falla a mitad, y comprueba que `users` y
   `audit_logs` quedan con las mismas filas que al empezar. No toca ninguna fila que no sea suya, y dice cómo retirarlas si se corta.

La constancia, `ronda-postgres.md`, se escribe y se commitea en esta parada: con el árbol sucio, el ejecutor de D se detiene.

## Texto de ADR-0045

Literal, con un solo hueco: `{fecha}` es el día en que David aprueba esta versión del plan. Las líneas que E1 trae van con sus palabras exactas; solo
cambian los saltos de línea.

```markdown
# ADR-0045 — La clave se calcula fuera del bucle y sin conexión tomada, y un correo que no existe cuesta lo mismo

- **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-102 rehecho con E1)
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
```

## Verificación final

En la raíz, con Git Bash, tras la fase D. Entre paréntesis, lo que dan hoy, con A y B hechas. Los docstrings y comentarios nuevos no escriben
`to_thread`, nombran las funciones sin paréntesis y no repiten la asignación del número: así estos números cuentan solo código.

```bash
# 1. Ningún cálculo en los hilos por defecto → sin salida (hoy 3 líneas, en user_service.py)
grep -rn "to_thread" app --include=*.py
# 2. Claves en el hilo reservado → 3, todas en app/services/user_service.py (hoy 0)
grep -rn "await run_in_password_thread(" app --include=*.py
# 3. Un solo ejecutor y un solo número → 2, las dos en app/core/password_thread.py (hoy 0)
grep -rnE "ThreadPoolExecutor\(|^PASSWORD_THREADS = " app --include=*.py
# 4. Llamadas directas a las funciones de clave → 1, superadmin_bootstrap.py:59 (hoy 1)
grep -rnE "(get_password_hash|verify_password)\(" app --include=*.py | grep -v "def "
# 5. Dónde se suelta la conexión → 4, en user_service.py: login, registro, reenvío y alta por un superadmin (hoy 4)
grep -rn "unit_of_work.release_connection()" app --include=*.py
# 6. Confirmaciones en repositorios → 9 (hoy 9)
grep -rnE "await self\.(db\.)?commit\(\)" app/repositories --include=*.py | wc -l
# 7. Construcciones de UserService → 3 (hoy 3); y el fondo, sin configurar → 0 (hoy 0)
grep -rnE "\bUserService\(" app tests --include=*.py | wc -l
grep -rnE "pool_size|max_overflow|pool_timeout" app --include=*.py | wc -l
# 8. Lo que no se toca; de app/core, todo menos el archivo nuevo → sin salida
git diff --name-only 36d2c45 HEAD -- app/core ':(exclude)app/core/password_thread.py' app/db app/models app/schemas app/api/routers app/cli app/main.py app/services/superadmin_bootstrap.py app/services/audit_service.py app/repositories/user_repository.py app/repositories/audit_repository.py alembic tests/conftest.py pyproject.toml constraints.txt .env.example Dockerfile README.md README.es.md docs/adr/0023-*.md docs/adr/0030-*.md docs/adr/0042-*.md
# 9. Ningún commit rompe el contrato → sin salida
git log --format=%s 36d2c45..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 10. El ADR, con su fecha puesta → un archivo; 0
ls docs/adr/0045-*.md
grep -c "{fecha}" docs/adr/0045-*.md
# 11. Los archivos del ítem → 9 (hoy 7)
git diff --name-only 36d2c45 HEAD -- app tests docs/adr | wc -l
# 12. Compuerta → código 0; 1977 tests o más (hoy 1975); cobertura de 99,54 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

1. **`AGENTS.md` §3** (David lo lee; lo coloca la sesión Mentor). Una viñeta nueva, después de "Reenvío del enlace (ADR-0023)":
   > - **Claves y conexiones (ADR-0045):** en la web, una clave se calcula o se compara con `run_in_password_thread`
   >   (`app/core/password_thread.py`), nunca dentro del bucle ni en los hilos por defecto de `asyncio`: es un hilo solo para las claves, uno por
   >   proceso, y `PASSWORD_THREADS` no se sube sin volver a medir. Y nunca con una conexión tomada: antes se llama a
   >   `UnitOfWork.release_connection()`, o se calcula antes de la primera consulta si nadie abrió la sesión. `release_connection()` confirma una
   >   transacción que solo leyó: no va entre dos escrituras que tengan que quedar juntas. El login de un correo que no existe compara contra
   >   `ABSENT_ACCOUNT_HASH`, con el costo de una clave real, y falla siempre. El registro y el reenvío sueltan la conexión después de su última
   >   escritura, antes del correo: una escritura nueva en ellos va antes de soltarla.
2. **La clave de más de 72 bytes, a `(backlog BE-99)`:** `UserCreate.password` y `UserLogin.password` no tienen máximo (`app/schemas/user.py:87` y
   `:169`), y `bcrypt` 5.0.0 lanza `ValueError`. El límite es en bytes, no en caracteres: 37 eñes ya lo pasan. Afecta al login, al registro y al
   alta por un superadmin.
3. **En el login, la clave con un sustituto suelto (`"\ud800"`), a `(backlog BE-99)` con la anterior:** responde 500 porque no se puede pasar a UTF-8
   (`app/core/security.py:39`), y `UserLogin.password` (`app/schemas/user.py:169`) no la rechaza. Las altas sí, con 422, por su `min_length`
   (`gaps.md`, auditorías de A y de B). Con esto queda cerrado el opcional de la A.
4. **Las rutas de imágenes retienen su conexión mientras esperan a Azure** (`app/services/tourist_services_service.py:109`, `:283`, `:401` y `:409`;
   rincón 3). Leído, sin medir. Fila nueva en `docs/backlog.md`, sugerida `Sale → B-FUTURO`: son rutas de admin, con poca concurrencia.
5. **Una ráfaga arranca despacio,** porque abrir conexiones con contraseña ocupa al bucle (E2): `(backlog BE-103)`, en `B-FUTURO`.

## Referencias

**Context7 no se consultó:** su servidor no conectó, ni al escribir el plan ni al rehacerlo (tiempo agotado a los 30 s). OWASP y SQLAlchemy se citan por
la sección F de la adenda, y la página de Microsoft, por E1; no por lectura propia. Lo demás se leyó en lo instalado:

- Python 3.14.3 · `asyncio.to_thread` usa el ejecutor por defecto del bucle, de `min(32, procesadores + 4)` hilos: cinco con un procesador. La
  resolución de nombres del bucle usa el mismo. Leído en su código fuente.
- Python 3.14.3 · `ThreadPoolExecutor` no pertenece a ningún bucle, arranca su hilo con el primer trabajo y atiende en orden de llegada. Leído en su
  código fuente. Con un guion de la biblioteca estándar: al cancelar las tareas, el trabajo en curso termina y los que esperan se descartan.
- uvicorn 0.41.0 · al apagar, espera a las conexiones y tareas en curso, sin tope si no se le da `timeout_graceful_shutdown`. Leído en su código fuente.
- SQLAlchemy 2.0.48 · `Session.commit`: sin transacción abierta no toca la base; `expire_on_commit=False` evita que expire lo cargado. Leído en su docstring.
- bcrypt 5.0.0 · con 72 bytes compara y con 73 lanza `ValueError`; un hash nuevo empieza por `$2b$12$`. Ejecutado con el Python del `venv/`.
- **Sin consultar:** la documentación oficial de `ThreadPoolExecutor`, la de `run_in_executor` y la de `bcrypt` sobre hilos. Que el bucle queda libre
  está medido (E1).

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

### E2 — El arranque de una ráfaga se mide aparte (David, 29 dic 2026, 17:49 y 17:54; escrita por la sesión Mentor a las 17:56)

**Literal.** 17:49: "ok, medir arranque aparte". 17:54, sobre la línea del ADR: "ok, apruebo la linea del adry todas pasron".

**Por qué.** La primera ronda de David falló en una de 33 comprobaciones: con 30 logins a la vez, 19 de cada 20 respuestas del catálogo no quedaron por
debajo de la décima parte de la mediana de los logins (474 ms contra 330). La causa no es la clave: una ráfaga abre conexiones al arrancar, y
abrir una con contraseña ocupa al bucle. Con 15 conexiones ya abiertas, desaparece. El detalle está en `ronda-postgres.md`. La opción que no
eligió, "arreglarlo aquí": dejar 15 conexiones siempre abiertas, que reabría su decisión sobre el fondo (B1).

**Qué cambia:**
1. **El punto 1 de la ronda:** las 19 de cada 20 se exigen desde el segundo 2 de cada ráfaga, y ninguna respuesta del catálogo, tampoco al
   arrancar, tarda lo que la mediana de los logins o registros. Con ese criterio la segunda corrida pasa entera.
2. **ADR-0045 gana una consecuencia,** ya puesta en su texto. **Un número cambió después de que David la aprobara:** decía "hasta 0,7 s", que era de
   la primera corrida, y la segunda midió 1 s.
3. **Un residual más,** el 5: la fila `(backlog BE-103)`.

No vuelve al planificador: ninguna fase, ningún archivo y ningún conteo de la "Verificación final" cambian. La fase D copia el texto del ADR de este
plan, como estaba previsto.
