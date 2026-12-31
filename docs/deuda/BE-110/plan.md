# PLAN — BE-110: Recuperar una contraseña olvidada, y que solo ASOPRADO cambie el correo de una cuenta (BE-108)

> Fuente: `docs/deuda/BE-110/verificacion.md` (confirmada; **rige su adenda del 31 dic**, secciones A a G). Base: `e8e9614`, rama `item/be-110`.
> **Estado: aprobado por David el 31 dic 2026 (11:49), con E1,** que está al final, junto con E2, posterior y solo sobre el texto de ADR-0048; lo que cambió por ella lleva "(E1)". Con él acepta ADR-0048: `{fecha}` es 31 dic 2026. Calibre medio: el plan sale de leer el código. No se corrió la suite ni nada de lo que propone; las comprobaciones
> sueltas que sí se hicieron están en "Análisis del redactor".

## Donde la adenda y el código no coinciden

1. **C12: la fila de `is_active: false` choca con la segunda.** Una cuenta inactiva y sin verificar, con el correo nuevo y `is_active: false`, cae en las dos:
   una manda el enlace y la otra no. Ahí nadie desactiva nada, porque ya estaba inactiva. **Propongo leerla por valor,** como B7 (b) y B8: es "un admin
   desactivando" solo si la cuenta estaba activa. Sin eso, corregir el correo mal escrito de un registro repitiendo su estado dejaría al turista sin enlace.
2. **C12 no nombra dos casos.** Inactiva, sin verificar y con `is_active: true`: sale como la segunda fila (sigue inactiva y le llega el enlace). En la
   papelera con `is_active`: B7 no se aplica y se guarda lo que se guarda hoy; recuperarla la deja inactiva igual.
3. **C5: la base no puede volver a comprobar la marca,** porque se calcula con la clave de la aplicación, que la base no tiene. Se compara lo que la marca
   representa: el `UPDATE` exige el mismo hash, el mismo correo y que la cuenta no esté borrada. Cada hash lleva su sal, así que equivale; y cubre también un
   cambio de correo o un borrado en ese cuarto de segundo.
4. **C7: compartir la regla no copia todo lo que hace el registro.** Medido: el registro le quita a la contraseña los espacios de los extremos
   (`str_strip_whitespace` de `UserBase`) y el login no se los quita. La ruta nueva guarda lo que la persona escribió, que es lo que el login compara.
   El defecto del registro va a Residuales.
5. **C7: el carácter que no pasa a UTF-8 ya es 422 si el campo tiene un largo mínimo** (medido, Pydantic 2.12.5). La regla de 8 caracteres lo cubre. **El que falta
   es el campo del token:** sin largo mínimo, ese carácter llega a PyJWT y sale un `UnicodeEncodeError`, un 500. El token lleva `min_length=1`.
6. **C9: un test que ya existe dejaría de probar lo suyo.** `test_access_token_without_scope_returns_401` (`tests/test_token_failure_paths.py:172`) firma sus datos a mano: sin la
   marca, seguiría en 401 por otra razón. Se le pone. Y `make_user` da a todas las cuentas el mismo hash: los tests de C3 y C10 necesitan dos distintos.
7. **A3 alcanza también a `PATCH /usuarios/{cedula}`,** que ahora envía un correo: `save_user` relee la fila después de guardar y vuelve a tomar la conexión. Hay
   que soltarla antes de que salga.
8. **G: no salen ocho fases, salen diez.** La columna, la configuración y el token suman diez archivos, y los correos no caben con las rutas. Manda el tope de cinco.

C1 a C4, C6, C8, C10, C11 y C13 a C18 se sostienen. **C3 se sostiene:** no hay razón en el código para otra cosa. **La huella de D4 me da la misma,** calculada
sobre el texto de hoy con esos tres puntos cambiados: `2703e904…580d1c`; con la misma cuenta, el de hoy da la de `borrador-3`.

## Resumen para aprobación

Quien olvidó su contraseña pide un enlace, le llega a su correo y pone una nueva. Sirve para los tres roles, 15 minutos y una sola vez; al usarlo se cierran
las sesiones abiertas y llega un aviso. Pedirlo responde lo mismo exista o no la cuenta. Un turista y un admin ya no cambian su propio correo; si ASOPRADO
cambia el de un turista, su cuenta queda inactiva hasta que abra el enlace que llega al nuevo. Diez fases, 33 archivos fuera de `docs/` y una migración de una
columna vacía. **El día del despliegue se cierran todas las sesiones.** Una parada tuya: después de la fase I, la última de código.
**Riesgo principal:** dos usos a la vez del mismo enlace; SQLite no lo ve y lo muestra la ronda.
**No se toca:** el registro ni el login (salvo la marca en su token), el correo de verificación, los hilos de contraseñas, los pagos ni las reservas.

**(E1) Las tres propuestas, decididas ya por David: se quedan las tres.**

- **C7, más de 72 bytes es 422 en la ruta nueva.** El registro y el login no cambian.
- **C13, la fila de auditoría:** un `UPDATE` de `User`, con la cuenta como autora y `{"password_changed": {"old": false, "new": true}}`. No es una columna: es un hecho,
  con la forma de toda fila `UPDATE` (ADR-0021) y sin acción nueva.
- **C12, el correo y `is_active` en la misma petición.** Con `false` sobre una cuenta activa: se desactiva, la marca no cambia y no sale enlace. Con `true`: queda inactiva
  hasta que verifique, y sale. **Gana lo más seguro:** la cuenta queda inactiva en los dos casos. El cliente no los envía juntos.

**Los textos que ve la persona** (C16, y los dos 403 de B6), **autorizados por David (E1):**

| | Cuándo | Texto |
|---|---|---|
| T1 | 200, al pedir el enlace, siempre | Si su correo tiene una cuenta, le acabamos de enviar un enlace para cambiar su contraseña. Revise su bandeja de entrada y la carpeta de correo no deseado. Si ya pidió uno hace poco, espere un minuto antes de intentarlo de nuevo. |
| T2 | 200, contraseña cambiada | Su contraseña cambió y se cerraron las sesiones que estaban abiertas. Para entrar, use la contraseña nueva. |
| T3 | 400, enlace vencido, usado o falso | Este enlace para cambiar la contraseña no sirve: venció, ya se usó o no es válido. Pida uno nuevo. |
| T4 | 422, más de 72 bytes | La contraseña es demasiado larga. Use 72 caracteres como máximo; si lleva tildes, eñes o emojis, menos. |
| T5 | 403, un turista cambia su correo | No puede cambiar el correo de su cuenta desde la aplicación. Pídaselo a ASOPRADO: atencionalciudadanoasoprado@gmail.com. |
| T6 | 403, un admin cambia el suyo | No puede cambiar su propio correo. Solicítelo a un superadministrador. |

T2 no dice "ya puede entrar", porque una cuenta inactiva sigue inactiva. T3 es uno solo para los tres casos: no dice si la cuenta existe.

**Lo que confirmas al aprobar:** las consecuencias de C, con lo que corrige la sección de arriba; y ADR-0048 (abajo).

## Objetivo y decisiones bloqueadas

Que nadie pierda su cuenta por olvidar su contraseña, y que nadie se la lleve cambiándole el correo.

1. Las decisiones de A y B de la adenda, y sus textos D1 a D4, literales. Se copian de `docs/deuda/BE-110/verificacion.md`, sección D: este plan no los repite.
   **(E1) Salvo una frase de D3, que cambió:** rige la de E1.
2. **Rutas,** públicas: `POST /usuarios/recuperar-contrasena`, con `{"email"}`, y `POST /usuarios/restablecer-contrasena` (E1), con `{"token", "new_password"}`. Las dos
   responden 200 con `MessageResponse`. Los manejadores van en inglés.
3. **La marca:** `password_mark(password_hash, secret_key)`, en `app/core/security.py`: `hmac.new` con SHA-256, la clave de la aplicación y un prefijo fijo
   delante del hash. Viaja en el dato `pwd` del token de sesión y del enlace. Es el único sitio que la calcula, y se compara con `hmac.compare_digest`.
4. **El enlace:** `scope` propio, `password_reset`; `sub`, `pwd` y `exp`. No se guarda.
5. **La ruta del cliente es `/restablecer-contrasena`,** escrita solo en `PASSWORD_RESET_PATH` (`app/core/email.py`). Los tests usan la constante. (E1) La sesión del
   cliente la aceptó.
6. **Columna** `users.password_reset_sent_at`. **Variables** `PASSWORD_RESET_TOKEN_EXPIRE_MINUTES` (15) y `PASSWORD_RESET_INTERVAL_SECONDS` (60).
7. **Excepción** `InvalidPasswordResetTokenError`, 400, con T3 en todos los casos.
8. Recuperar no toca `is_active`, `email_verified_at` ni `verification_sent_at`, y no abre sesión.
9. Los dos commits que rompen contrato, B y H, llevan `!`.

## Análisis del redactor

- **Por qué basta la marca.** `gensalt()` pone una sal nueva cada vez: al guardar, el hash cambia aunque la contraseña sea la misma, y con él mueren ese enlace,
  los demás pendientes y las sesiones. El prefijo impide que la marca sirva como firma de un token, que usa la misma clave.
- **Orden al cambiarla:** firma, plazo y `scope`; cuenta por correo, no borrada; marca; soltar la conexión; calcular en su hilo; `UPDATE` con condiciones; auditoría
  y `commit()` juntos; y el aviso, sin releer la fila. Un token malo no llega al hilo (C6). La fila se prepara con `stage_transaction` (ADR-0030).
- **El modelo del `UPDATE`** es `ReservationRepository.expire_overdue`: con `RETURNING`, PostgreSQL vuelve a mirar las condiciones cuando la otra petición suelta la fila.
- **B7 vive en `UserService`,** no en la política: no dice quién puede, sino qué pasa después. La política decide con lo enviado, y lo que se audita es lo que de
  verdad queda (`is_active: true` enviado y no aplicado no sale en la fila).
- **Dependencias.** A va antes que todo lo que guarda o envía. B da la marca que usa F. C y D dan la columna y las variables de F; E, los correos de G e I; F, el
  servicio de G. H no depende de nada. I usa E. J lo describe. Los docstrings citan ADR-0048, que se escribe en J: va en el mismo PR.
- **Ningún test envía un correo (C17).** Los tres correos nacen en E con un doble del cliente SMTP para toda la suite, que cubre también los que vengan. Encima, cada
  ruta que envía uno lleva en sus tests el doble de esa función, con su firma. `test_email.py` ya dobla ese mismo punto, y no se puede doblar dos veces
  (medido: `InvalidSpecError`): pasa a usar el de la suite.
- **Tests que congelan algo:** la huella de la política; `make_token`; las columnas de `tests/test_models_schema.py`; los campos de `tests/test_config.py`; el inventario de rutas; y los
  dos de C18. `test_admin_updates_tourist_email_and_persists_it` (`tests/test_auth.py:708`) sigue en verde. Ninguna aserción se debilita.
- **Riesgos:** el uso doble (ronda); y que un guard mal escrito cierre la API entera: lo ve toda la suite.
- **Comprobado aparte, sin tocar el repositorio:** la huella de D4; `bcrypt` 5.0.0 con 72 y 73 bytes y con el carácter nulo, que acepta; y los puntos 4 y 5 de la primera sección.

## Regla de alcance

**Sí:** lo que nombran las diez fases. **No:** cambiar la contraseña con la sesión abierta `(backlog BE-52)`; los 72 bytes en el registro y el login `(backlog BE-99)`; el límite de peticiones
`(backlog BE-100)`; el texto del login para una cuenta inactiva `(backlog BE-56)`; cerrar una sola sesión `(backlog BE-12)`; el correo de verificación que ya existe; los términos; los
otros siete puntos de la política; y `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md`, `docs/para-el-cliente.md`, `docs/ERS.md` y la verificación.

## Fases

En orden, un commit por fase, con la compuerta en 0, sin bajar de 2083 tests ni de 99,57 % de cobertura. A cada mensaje se le añade la línea `Co-Authored-By`
que dicte el sistema. "Archivos" cuenta también los tests.

### Fase A — La política de datos dice lo que va a pasar
- **Parada de David: no**
- **Archivos (4):** `app/core/privacy_policy.py`, `tests/test_privacy_policy.py`, `README.md`, `README.es.md`
- **Cambios exactos:** los puntos 2, 4 y 8 pasan a los de D4, cada uno en una sola línea de texto; los otros siete no cambian. La versión, `borrador-4`.
  `PUBLISHED_POLICIES` gana su línea, con la huella de la adenda, y las tres que hay no se tocan. En los dos README, `borrador-4` en el cuerpo de ejemplo del registro.
- **Tests (RED primero):** `test_the_current_text_is_the_one_its_version_published` falla con el texto nuevo y la versión vieja, y pasa con la nueva y su huella.
- **Criterio de aceptación:** la huella es `2703e904a139403c99cc9f0760b8a53e23d2bbaa38f5ef8d24d7777dc6580d1c` y **no se vuelve a calcular:** si no pasa, el texto no es el de D4 y la fase se detiene.
- **Fuera de alcance de esta fase:** los términos; volver a pedir la aceptación a quien aceptó otra versión.
- **Commit:** `feat(users): tell people what recovering a password stores and sends`
  ```text
  The next commits store when a recovery link was sent, email that link
  and a notice, and stop tourists from changing their own email (BE-110,
  BE-108, ADR-0048). Points 2, 4 and 8 of the data policy say so before
  any commit does it. A new text takes a new version, borrador-4
  (ADR-0040).
  ```

### Fase B — La sesión muere cuando cambia la contraseña
- **Parada de David: no**
- **Archivos (5):** `app/core/security.py`, `app/services/user_service.py`, `app/api/dependencies.py`, `tests/conftest.py`, `tests/test_token_failure_paths.py`
- **Cambios exactos:** `password_mark` y el nombre del dato `pwd`. `authenticate_user` lo pone, calculado del hash que comparó. `get_current_user` lo compara con el de
  la cuenta, con la clave de los `settings` inyectados; sin él, o si no coincide, la misma respuesta que un token corrupto. `make_token` lo pone.
- **Tests (RED primero):**
  - Un token sin marca, 401 con el mismo cuerpo que uno corrupto (C9). Un token de login deja de servir al cambiar el hash de la fila.
  - C10: otra cuenta, con otro hash, toma el correo viejo; la sesión de la primera es 401 y no abre la segunda.
  - Lo que viaja en el token no es el hash ni lo contiene; y dos claves de aplicación dan dos marcas.
  - El del `scope` que falta lleva la marca (punto 6 de la primera sección).
- **Criterio de aceptación:** ninguna otra prueba de la suite cambia: todas pasan por `make_token` o por el login.
- **Fuera de alcance de esta fase:** el enlace; cerrar una sola sesión.
- **Commit:** `feat(auth)!: close every session when the password changes`
  ```text
  A session kept working after its password changed, and one whose email
  another person registered later opened that person's account (BE-110,
  ADR-0048). The access token now carries a mark derived from the stored
  password with the application key, and the guard compares it.

  A token without the mark is a 401, so deploying this closes every open
  session once.
  ```

### Fase C — La hora del último enlace
- **Parada de David: no**
- **Archivos (4):** `app/models/user.py`, `alembic/versions/b110d7a3f258_users_password_reset_sent_at.py` (nuevo), `tests/test_migration_password_reset_sent_at.py` (nuevo), `tests/test_models_schema.py`
- **Cambios exactos:** `users.password_reset_sent_at`, `DateTime(timezone=True)`, admite vacío. La migración va detrás de `b72f1c9e4a60`, con `batch_alter_table`; no llena
  ninguna fila, y `downgrade` quita solo esa columna.
- **Tests (RED primero):** con la forma de `tests/test_migration_verification_sent_at.py`: llega vacía en todas las filas; bajar conserva las cuentas y `verification_sent_at`. `EXPECTED` la gana.
- **Criterio de aceptación:** una sola cabeza de migraciones; ningún DTO la lleva.
- **Fuera de alcance de esta fase:** quién la escribe.
- **Commit:** `feat(users): store when the last password link was sent`
  ```text
  Two recovery links to one account wait 60 seconds, and nothing recorded
  when the last one left (BE-110, ADR-0048). A column of its own:
  verification_sent_at belongs to the verification link (ADR-0023), and
  sharing it would make one link hold back the other.
  ```

### Fase D — Cuánto dura el enlace y cuánto se espera
- **Parada de David: no**
- **Archivos (4):** `app/core/config.py`, `.env.example`, `conftest.py`, `tests/test_config.py`
- **Cambios exactos:** las dos variables, con la forma de sus vecinas de verificación y con esos valores por defecto. El comentario de cada una avisa de que D1 dice
  "15 minutos" y T1 dice "un minuto": cambiarla pide cambiar el texto.
- **Tests (RED primero):** se leen del entorno; un valor que no es un número entero detiene la aplicación y nombra el campo; `OPTIONAL_DEFAULTS` y el test de `.env.example` ganan los dos.
- **Criterio de aceptación:** sin las variables puestas, la aplicación arranca con 15 y 60: Azure no necesita nada nuevo.
- **Fuera de alcance de esta fase:** quién las usa.
- **Commit:** `feat(config): add the lifespan and the wait of the password link`
  ```text
  The recovery link lasts 15 minutes and leaves once per minute, like the
  verification one (BE-110, ADR-0048). Its own variables, so that changing
  one link does not change the other. Both have a default.
  ```

### Fase E — Los tres correos y su plantilla
- **Parada de David: no**
- **Archivos (4):** `app/core/email.py`, `tests/test_email.py`, `tests/conftest.py`, `tests/test_fixtures_contract.py`
- **Cambios exactos:** la plantilla HTML queda escrita una vez, con el botón y la línea del pie opcionales; `send_verification_email` la usa y su contenido no cambia. Nacen
  `send_password_reset_email` (D1), `send_password_changed_email` (D2, sin enlace) y `send_email_change_email` (D3, con el enlace de verificación de siempre). `PASSWORD_RESET_PATH`.
  En `tests/conftest.py`, el doble del cliente SMTP para toda la suite.
- **Tests (RED primero):** de cada uno, un solo mensaje HTML a su destinatario; el enlace, en el botón y una vez como texto, con su ruta y su token; D2, sin ningún
  enlace; el error de SMTP llega entero; una dirección inválida no llega a SMTP. En el contrato: sin pedir ningún doble, el cliente SMTP es el de la suite.
- **Criterio de aceptación:** los tests de `send_verification_email` pasan sin tocar sus aserciones. Los asuntos y los textos son los de D1 a D3 letra por letra, con la frase de D3 que dicta E1: los compara
  la auditoría, no un test (AGENTS §5).
- **Fuera de alcance de esta fase:** quién los envía; el texto del de verificación.
- **Commit:** `feat(email): write the three emails of the password recovery`
  ```text
  A recovery sends a link and then a notice, and a tourist whose email
  ASOPRADO changed gets a verification link worded for that (BE-110,
  ADR-0048). The template is written once; the verification email reads
  the same. The suite now doubles the SMTP client itself, so no test sends
  a real email, whatever function it reaches.
  ```

### Fase F — Pedir el enlace y usarlo, en el servicio
- **Parada de David: no**
- **Archivos (5):** `app/core/security.py`, `app/core/exceptions.py`, `app/repositories/user_repository.py`, `app/services/user_service.py`, `tests/test_password_reset_service.py` (nuevo)
- **Cambios exactos:**
  - `create_password_reset_token` y su `scope`. `InvalidPasswordResetTokenError`.
  - El repositorio: la cuenta que puede recibir un enlace (cualquier rol, activa o no, no borrada, y fuera del intervalo); y cambiar la contraseña con un `UPDATE` que
    exige el mismo id, el mismo correo, el mismo hash y que no esté borrada, y dice si cambió algo.
  - `request_password_reset(email)`: como `resend_verification_link`; escribe solo `password_reset_sent_at`, sin auditoría, y suelta la conexión.
  - `reset_password(token, new_password)`: en el orden del análisis; devuelve la cuenta. La fila de C13 va en la misma transacción.
- **Tests (RED primero):**
  - Pedir: los tres roles, una inactiva y una sin verificar reciben enlace; una borrada, una que no existe y la segunda vez a los 59 segundos, no; a los 61, sí.
  - Usar: la vieja deja de valer y la nueva vale; `is_active` y `email_verified_at` no cambian, también en una inactiva; la fila de auditoría exacta, y ni la
    contraseña, ni los hashes, ni el token en ella.
  - No sirve: el mismo enlace otra vez, también si la nueva es igual a la anterior; otro enlace pendiente; uno vencido; uno falso; uno de sesión; uno de verificación;
    el de una cuenta borrada; y el pedido antes de cambiar de correo, cuando otra persona, con otro hash, ya registró el viejo (C3). Ninguno calcula nada (C6).
  - C5: mientras se calcula, otra sesión cambia la contraseña, cambia el correo o borra la cuenta: se rechaza, sin escribir y sin auditoría.
  - Al calcular no hay transacción abierta y se usa el hilo de contraseñas. Si guardar falla, no queda ni el cambio ni su fila.
- **Criterio de aceptación:** los tokens de los otros dos `scope` no cambian una contraseña, y este no abre una sesión ni verifica un correo (C2).
- **Fuera de alcance de esta fase:** las rutas; `verify_email_account` y el reenvío.
- **Commit:** `feat(users): let an account replace a forgotten password`
  ```text
  Whoever forgot a password lost the account: no route changed it, and
  neither an admin nor signing up again helped (BE-110, ADR-0048).

  The link is not stored. It carries the mark of the current password, so
  using it once kills it and any other pending one. The password is
  computed without a connection, so the UPDATE checks again that the
  password, the email and the account are the ones the link was read for.
  ```

### Fase G — Las dos rutas públicas
- **Parada de David: no**
- **Archivos (5):** `app/schemas/user.py`, `app/api/routers/user.py`, `app/main.py`, `tests/test_route_guards.py`, `tests/test_password_reset.py` (nuevo)
- **Cambios exactos:**
  - La regla de la contraseña (8 caracteres, mayúscula, minúscula y número) pasa a un tipo que usan `UserCreate` y el cuerpo nuevo; `UserCreate` se comporta igual. El
    cuerpo nuevo añade el tope de 72 bytes (T4), y su token, `min_length=1`. No recorta espacios.
  - Las dos rutas, con T1 y T2 como constantes del módulo. El enlace y el aviso salen en segundo plano; el aviso, solo si cambió.
  - `_DOMAIN_ERROR_STATUS` gana la excepción, 400; y el diccionario de campos, `token` ("enlace") y `new_password` ("contraseña nueva").
  - Las dos rutas, en `PUBLIC_ROUTES` y con 422 en `_ANONYMOUS_ON_PUBLIC_ROUTE`.
- **Tests (RED primero):**
  - Pedir: el mismo código y el mismo cuerpo para cada rol, una inactiva, una borrada, una que no existe y dos veces seguidas; correo solo cuando toca; 422 para lo que
    no es un correo. Sin transacción abierta al salir el correo.
  - El camino entero: login, pedir, cambiar con el token que salió; la sesión vieja es 401, la contraseña vieja no entra, la nueva sí, y salió un aviso. En una
    inactiva cambia, y el login sigue en 403.
  - Usado, vencido, falso y de otra cuenta: 400 con el mismo cuerpo, y sin aviso.
  - (E1) Las dos rutas responden igual con una cabecera `Authorization` válida, vencida o corrupta: nunca 401.
  - 422: 7 caracteres, sin mayúscula, sin minúscula, sin número, 73 bytes, 40 eñes con lo demás (más de 72 bytes en menos de 72 caracteres), un carácter que no pasa
    a UTF-8 en cada campo, y cuerpo incompleto. 72 bytes justos, 200.
  - Una contraseña con un espacio al final entra tal como se escribió. Ni ella ni el token salen en ninguna respuesta.
- **Criterio de aceptación:** los tests del registro y del alta por un superadmin pasan sin tocarlos.
- **Fuera de alcance de esta fase:** los 72 bytes en el registro y el login.
- **Commit:** `feat(users): add the routes to recover a forgotten password`
  ```text
  POST /usuarios/recuperar-contrasena asks for the link and always answers
  the same, so it does not tell which emails have an account. POST
  /usuarios/restablecer-contrasena takes the token and the new password in
  the body and opens no session (BE-110, ADR-0048).

  A used, an expired and a false link get one same 400. A password bcrypt
  cannot take is a 422 here; registration and login keep their answer.
  ```

### Fase H — Ni un turista ni un admin cambian su propio correo (BE-108)
- **Parada de David: no**
- **Archivos (4):** `app/services/user_access_policy.py`, `tests/test_user_access_policy.py`, `tests/test_email_case.py`, `tests/test_user_search_text.py`
- **Cambios exactos:** `assert_can_update` rechaza, sobre la propia cuenta y para quien no es superadmin, un `email` distinto del guardado: T5 para un turista y T6 para un
  admin. El docstring dice que esta regla mira el valor y no la clave.
- **Tests (RED primero):** los tres roles, con el mismo correo (200, y se guarda lo demás), con el mismo en mayúsculas (200) y con otro (403 y no se guarda nada; el
  superadmin, 200). Un admin sigue cambiando el de un turista, y un superadmin, el de un admin. `test_patch_stores_a_new_email_in_lowercase` y el caso `email` de
  `test_be97_update_keeps_the_search_text_current` pasan a un superadmin sobre su cuenta: prueban la grafía y la búsqueda, no quién puede.
- **Criterio de aceptación:** `test_patch_changing_only_the_case_keeps_the_email` y `test_be38_email_in_another_case_is_unchanged` pasan sin tocarlos.
- **Fuera de alcance de esta fase:** qué le pasa a la cuenta cuando otro le cambia el correo.
- **Commit:** `feat(users)!: stop tourists and admins from changing their own email`
  ```text
  Whoever found an open session could move the account to their own email,
  and now also recover its password there (BE-108, ADR-0048). ASOPRADO
  changes the email of a tourist, and a superadmin that of an admin. A
  superadmin still changes their own: nobody else can.

  PATCH /usuarios/{cedula} answers 403 to another email on one's own
  account, and nothing is saved. Sending the same one still passes,
  because the client's form always sends it.
  ```

### Fase I — El correo que ASOPRADO le cambia a un turista
- **Parada de David: sí.** Después de su auditoría viene la ronda; J no empieza antes.
- **Archivos (4):** `app/services/user_service.py`, `app/api/routers/user.py`, `app/models/user.py` (los comentarios de las dos columnas), `tests/test_tourist_email_change.py` (nuevo)
- **Cambios exactos:** `update_user_account` devuelve la cuenta y, si toca, el token de verificación. Con el correo cambiado de valor, el rol con que queda siendo turista y la
  cuenta fuera de la papelera:

  | La cuenta estaba | `is_active` enviado | Queda | Enlace |
  |---|---|---|---|
  | activa | nada o `true` | inactiva, marca vacía | sí |
  | activa | `false` | inactiva, la marca no cambia | no |
  | inactiva, marca vacía | cualquiera | igual | sí |
  | inactiva, marca llena | nada o `false` | igual | no |
  | inactiva, marca llena | `true` | inactiva, marca vacía | sí |

  Con enlace, escribe `verification_sent_at` y suelta la conexión después de guardar. La auditoría sale de lo que queda. El router envía D3 en segundo plano; la respuesta
  no cambia de forma.
- **Tests (RED primero):** cada fila, con un admin y con un superadmin, mirando la cuenta, la auditoría y el correo; la papelera; el mismo correo; y el correo de un admin,
  que no se desactiva. Con cambio de rol, en los dos sentidos. Correo ya tomado: 409, nada cambia y no sale nada. El enlace enviado activa la cuenta y llena la marca;
  uno pedido al correo viejo ya no; la que desactivó un admin no puede pedir reenvío. (E1) A quien
  había verificado el correo anterior, el reenvío al nuevo no le llega a los 59 segundos y sí a los 61. Sin transacción abierta al salir el correo.
- **Criterio de aceptación:** ninguna otra edición de una cuenta cambia; la suite de `PATCH /usuarios/{cedula}` pasa sin tocarla.
- **Fuera de alcance de esta fase:** el correo de un admin; el texto del login `(backlog BE-56)`; la espera entre dos cambios seguidos de un admin.
- **Commit:** `feat(users): verify again the email an admin gives a tourist`
  ```text
  An account kept its verified mark on an email nobody had checked, and
  the recovery link now goes there (BE-108, ADR-0048). When an admin
  changes the email of a tourist, the account waits inactive until the new
  one is verified, with a link sent to it.

  An account an admin had deactivated keeps its mark and gets no link:
  with the mark empty, the tourist could reactivate it alone.
  ```

### Fase J — ADR-0048 y los README
- **Parada de David: no**
- **Archivos (5):** `docs/adr/0048-la-contrasena-se-recupera-con-un-enlace-de-un-solo-uso-y-el-correo-lo-cambia-asoprado.md` (nuevo), la línea "Estado" de
  `docs/adr/0022-la-marca-de-correo-verificado-decide-el-enlace.md` y de `docs/adr/0023-el-enlace-de-verificacion-se-puede-pedir-de-nuevo.md`, `README.md` y `README.es.md`
- **Cambios exactos:** el ADR, con el texto de abajo y `{fecha}` puesta: el día en que David apruebe este plan. En las dos líneas "Estado", detrás de lo que hay:
  - ADR-0022: `**Superado parcialmente por ADR-0048** ({fecha}): un administrador que cambia el correo de un turista vacía la marca (punto 1). El resto sigue vigente.`
  - ADR-0023: `**Superado parcialmente por ADR-0048** ({fecha}): también escribe `verification_sent_at` el cambio de correo de un turista por un administrador (punto 3). El resto sigue vigente.`

  En los README: las dos rutas en la lista pública; y, en la privada, quién cambia el correo de quién y que el turista queda inactivo. No nombran la ruta del cliente.
- **Tests:** ninguno; es documentación. La compuerta incluye `check_docs`.
- **Criterio de aceptación:** ninguna llave `{fecha}` queda sin poner; los dos README dicen lo mismo.
- **Fuera de alcance de esta fase:** los documentos de la sesión Mentor (Residuales).
- **Commit:** `docs(adr): record how a password is recovered and who changes an email`
  ```text
  ADR-0048 records the single-use link, the mark that closes the sessions
  and who changes the email of an account (BE-110, BE-108), with what each
  choice leaves open. It supersedes one point of ADR-0022 and one of
  ADR-0023, and their status lines say so. Both READMEs list the routes.
  ```

## Lo que tiene que mostrar la ronda

Después de la auditoría de I y antes de J, contra el PostgreSQL local de David. El guion lo escribe la sesión Mentor.

1. **La migración:** sube, `alembic check` no encuentra diferencias, y baja y vuelve a subir. La columna llega vacía y las cuentas no cambian.
2. **El recorrido con los tres roles y con una cuenta inactiva:** pedir, cambiar, entrar con la nueva, y la sesión vieja en 401. La inactiva sigue inactiva. La fila de auditoría.
3. **Dos cambios a la vez con el mismo enlace:** un 200 y un 400, una sola fila de auditoría, y entra solo la contraseña del que respondió 200. Lo mismo con dos
   enlaces distintos de la misma cuenta.
4. **Un cambio de contraseña a la vez que un admin cambia el correo de esa cuenta:** o se cambia antes, o se rechaza. Nunca queda la contraseña puesta con el enlace del correo viejo
   después del cambio.
5. **El correo de un turista que cambia un admin:** las cinco filas de la tabla de I, y verificar con el enlace.
6. **La sesión emitida antes de este código** responde 401, y entrar de nuevo la arregla.
7. **Aparte, los tres correos de verdad** en un buzón de David: el asunto, el texto, el botón y el enlace, que abre la ruta del cliente aunque todavía no exista la pantalla.

Si 3 o 4 no salen así, J no empieza. **No muestra** cuántas peticiones aguanta la ruta: no hay límite `(backlog BE-100)`.

## Lo que este ítem le pide al cliente

1. **"Olvidé mi contraseña":** (E1) su página `/recuperar-contrasena` ya existe y hoy avisa de que no está disponible. Pide el correo, llama a `POST /usuarios/recuperar-contrasena` y muestra el `message`, siempre el mismo.
2. **La pantalla que abre el enlace** (`PASSWORD_RESET_PATH`, con `?token=`): se abre sin sesión, y también con la de otra persona. Envía `token` y `new_password` en el cuerpo de
   `POST /usuarios/restablecer-contrasena`. Con 200, borra la sesión guardada y lleva al login; con 400, ofrece pedir otro; con 422, pinta `detalle`.
3. **Nada por el 401 a mitad de uso** (E1): ya borra el token y lleva a la portada. Pasará al cambiar la contraseña, y a todos el día del despliegue.
4. **El perfil:** el correo no se edita para un turista ni para un admin. (E1) El del turista, según su sesión, sale así en su próximo PR. Enviarlo igual no es un error; otro es 403, y no se guarda nada de lo demás.
5. **El formulario del admin** avisa, antes de guardar otro correo de un turista, de que la cuenta queda inactiva hasta que abra el enlace; y pinta el `is_active` de la respuesta.
6. **Nada por pedir otro enlace de verificación** (E1): ya existe en dos pantallas. Conviene que digan que se escribe el correo nuevo.
7. **El panel de auditoría:** un campo nuevo, `password_changed`. Nada por `borrador-4`, si lee la versión de su ruta.

## Texto de ADR-0048

```markdown
# ADR-0048 — La contraseña se recupera con un enlace de un solo uso, y el correo de una cuenta lo cambia ASOPRADO

- **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-110)
- **Propuesta:** Claude, `plan-redactor` (31 dic 2026), sobre las decisiones de David del 30 y del 31 dic (secciones A y B de la
  adenda de la verificación de BE-110) y las consecuencias que leyó de ellas la sesión Mentor
- **Ubicación en el repo:**
  `docs/adr/0048-la-contrasena-se-recupera-con-un-enlace-de-un-solo-uso-y-el-correo-lo-cambia-asoprado.md`
- **Supersede parcialmente:**
  1. ADR-0022, en el punto 1: "ningún acto de un administrador la llena ni la vacía". Cambiar el correo de un turista la vacía
     (punto 9). Sigue siendo cierto que solo el enlace la llena.
  2. ADR-0023, en el punto 3: quién escribe `verification_sent_at`. También ese cambio de correo.

  El resto de los dos sigue vigente.
- **Origen:** backlog BE-110 y BE-108; `docs/deuda/BE-110/verificacion.md`, con su adenda, y `docs/deuda/BE-110/plan.md`. Relación:
  ADR-0012 (rutas públicas y reglas de dato), ADR-0016 (correo en minúsculas), ADR-0017 y ADR-0019 (las cuentas administrativas),
  ADR-0021 (la auditoría), ADR-0024 (quién escribe los textos), ADR-0030 (la transacción), ADR-0040 (la política de datos) y ADR-0045
  (la contraseña se calcula en su hilo y sin conexión: aquí hay un sitio más que lo hace). Adelanta una parte de `(backlog BE-12)`.

## Contexto

Quien olvidaba su contraseña perdía su cuenta: ninguna ruta la cambiaba, registrarse de nuevo era 400, y ni un admin ni un superadmin
podían ponerle otra. El enlace de verificación no servía de modelo exacto: surte efecto una vez porque llena una marca en la cuenta, y una
contraseña no tiene ninguna.

Había dos huecos al lado. Cambiar la contraseña no habría cerrado las sesiones abiertas, porque el token de sesión no decía nada de ella. Y
un turista cambiaba su propio correo sin que nadie comprobara que el nuevo era suyo: con la recuperación, quien encontrara una sesión
abierta se quedaba con la cuenta. Además, un token que solo nombra el correo abre la cuenta de quien registre después ese correo.

## Decisión

1. **Pedir el enlace:** `POST /usuarios/recuperar-contrasena`, pública. Responde siempre lo mismo, exista o no la cuenta, sea cual sea su
   estado y haya pasado o no el intervalo.
2. **Lo recibe toda cuenta no borrada,** de turista, de admin o de superadmin, activa o no (David). Entre dos enlaces pasan 60 segundos;
   la hora va en `users.password_reset_sent_at`, sin auditoría.
3. **Usarlo:** `POST /usuarios/restablecer-contrasena`, pública, con el token y la contraseña en el cuerpo, nunca en la dirección. No abre una
   sesión. **Cambia la contraseña y nada más** (David): una cuenta inactiva sigue inactiva, y su marca de correo verificado no cambia.
4. **La marca de la contraseña.** Es un HMAC-SHA256 del hash guardado, con la clave de la aplicación. No deja ver el hash, y cambia con cada
   contraseña que se guarda, aunque sea la misma, porque la sal es nueva. La calcula solo `password_mark` (`app/core/security.py`).
5. **El enlace dura 15 minutos y sirve una vez** (David), sin guardarse: lleva su propio `scope` y la marca. Al usarlo la marca cambia, y con
   ella mueren ese enlace y cualquier otro pendiente. Uno pedido antes de que cambiara el correo de la cuenta no abre la de quien
   registre después el viejo.
6. **Cambiar la contraseña cierra todas las sesiones** (David): el token de sesión lleva la misma marca y el guard la compara. Un token sin
   ella es 401.
7. **El token se comprueba antes de calcular nada, y la cuenta otra vez al guardar.** Entre las dos cosas pasa un cuarto de segundo sin
   conexión: el `UPDATE` exige que el hash, el correo y la cuenta sean los que se leyeron. De dos usos a la vez, uno se rechaza. Usado,
   vencido y falso responden el mismo 400, con el mismo texto, y nunca 401: el cliente envía su token en toda petición, y ante un 401
   cierra la sesión y pierde la página del enlace.
8. **Un turista y un admin no cambian su propio correo** (David): 403, y no se guarda nada. El de un turista lo cambia ASOPRADO; el de un
   admin, un superadmin; y un superadmin, el suyo. La regla mira el valor: enviar el mismo correo pasa.
9. **Si un administrador cambia el correo de un turista, la cuenta queda inactiva hasta que verifique el nuevo** (David): se vacía la marca y
   sale el enlace de verificación de siempre, con otro texto. Solo si el correo cambia de valor, si la cuenta queda como turista y si no
   está en la papelera. A la que ya había desactivado un administrador le cambia el correo, conserva su marca y no recibe enlace. En la misma petición,
   `is_active: false` sobre una cuenta activa la desactiva sin enlace, y `is_active: true` no la activa: la activa el enlace.
10. **Auditoría.** Una contraseña cambiada es un `UPDATE` de la cuenta, con ella misma como autora y
    `{"password_changed": {"old": false, "new": true}}`: la forma de ADR-0021 para un hecho que no es una columna. Nunca lleva la
    contraseña, su hash ni el token. Un correo cambiado es el `UPDATE` de siempre, con `is_active` si cambió.
11. **Un aviso al correo de la cuenta cuando su contraseña cambió** (David).
12. **La contraseña nueva cumple las reglas del registro,** escritas una vez, y no pasa de 72 bytes: 422. Se guarda tal como se escribió.
13. **La política de datos pasa a `borrador-4`** (ADR-0040, punto 2), en sus puntos 2, 4 y 8, con un texto que autorizó David, antes de que
    ningún commit guarde o envíe algo nuevo.

## Consecuencias

- **El día del despliegue se cierran todas las sesiones,** una vez. Cambiar la clave de la aplicación las cierra también, como antes.
- **Quien entre al correo de una cuenta puede quedarse con ella,** también con la de un admin. Es así en toda recuperación por correo. El
  correo de una cuenta que creó un superadmin no lo comprobó nadie. Y el aviso llega al mismo buzón: puede borrarlo quien siga dentro.
- **El descuido de una sesión abierta sigue vivo para un superadmin,** que sí cambia su correo.
- **Mientras no verifique el correo nuevo, un turista no ve ni cancela sus reservas.** Para dejarlo fuera, un administrador borra la cuenta: el enlace
  la activa (ADR-0022, punto 4).
- **Si un administrador escribe mal el correo, el enlace llega a un desconocido,** que tendría que abrirlo y pedir además la recuperación. David
  lo aceptó, sin código.
- **Un administrador puede activar a mano la cuenta que espera su correo nuevo,** sin que el turista abra el enlace, como ya podía con quien
  nunca verificó (ADR-0022; `(backlog BE-63)`). Es la salida si el correo no llega.
- **El enlace de verificación del correo viejo, abierto en el mismo instante en que un administrador guarda el nuevo,** puede dejar la
  cuenta activa y verificada con un correo que nadie probó o, si estaba activa sin haber verificado nunca, inactiva y con la marca llena.
  Pide un enlace vigente y milésimas de segundo, y la arregla un administrador. David lo aceptó, sin código `(backlog BE-111)`.
- **El aviso puede caer en el correo no deseado.** En la ronda llegaron los tres a un Gmail, y este cayó ahí. Salen de una cuenta de Gmail, sin
  dominio propio. David lo aceptó.
- **A una cuenta desactivada el login le sigue diciendo que verifique,** también después de cambiar su contraseña `(backlog BE-56)`.
- **Dos peticiones a la vez pueden enviar dos enlaces,** como en ADR-0023: vale el primero que se use. Y pedir el enlace puede tardar algo
  más cuando la cuenta existe, como el reenvío.
- **La API no limita peticiones** `(backlog BE-100)`. Un token falso no gasta el hilo de contraseñas; uno verdadero, una vez.
- **Los textos dicen "15 minutos" y "un minuto":** cambiar sus variables pide cambiarlos.
- **El registro y el login no cambian con más de 72 bytes:** siguen en 500 hasta `(backlog BE-99)`.
- **Cierra todas las sesiones o ninguna.** Cerrar una sola, o todas sin cambiar la contraseña, sigue en `(backlog BE-12)`.
- **Rompe dos contratos** (ADR-0025): el token de sesión anterior deja de valer, y `PATCH /usuarios/{cedula}` responde 403 donde respondía 200. La
  migración no llena ninguna fila; bajarla pierde solo las horas de envío.

## Alternativas consideradas

1. **Recuperar solo para turistas,** o solo para cuentas activas. No elegidas por David: un admin que olvida su contraseña tampoco tenía salida.
2. **Que usar el enlace verifique también el correo.** No elegida por David: un admin desactivado, cuya marca siempre está vacía, se
   reactivaría solo.
3. **Dejar vencer las sesiones abiertas.** No elegida por David: quien entró sin permiso seguiría dentro.
4. **Un enlace de una hora.** No elegida por David.
5. **No avisar del cambio.** No elegida por David.
6. **Que solo el turista no cambie su correo, o que nadie lo cambie.** No elegidas por David: lo primero deja el hueco en un admin, y lo segundo
   deja a un superadmin sin nadie que se lo cambie.
7. **Dejar la cuenta como está cuando un administrador le cambia el correo.** Era la recomendación de la sesión Mentor. No elegida por David: daría
   por probado un correo que nadie probó. **Solo borrar la marca,** tampoco.
8. **Rechazar el correo propio por la clave enviada,** como `role`. No elegida por David: el formulario con que un administrador edita a un
   turista la envía siempre, según la sesión del cliente, y corregir un celular habría sido un rechazo.
9. **Guardar el token, o su huella, en una tabla.** No elegida: pide limpieza y no hace falta, porque la marca ya lo gasta.
10. **Una columna con la versión de la sesión** `(backlog BE-12)`. No elegida: hace lo mismo con una migración más y con algo que recordar en
    cada cambio de contraseña.
11. **Bloquear la fila antes de calcular.** No elegida: tendría una conexión tomada durante el cálculo, contra ADR-0045.
12. **Una fila de auditoría sin detalle** al cambiar la contraseña. No elegida por David: no diría qué cambió.
13. **El tope de 72 bytes también en el registro, o en ninguna ruta todavía.** No elegidas por David: lo primero pide además otra respuesta en
    el login, y lo segundo hace nacer la ruta con un 500 conocido `(backlog BE-99)`.
14. **Rechazar el correo y `is_active` en la misma petición.** No elegida por David: es un error más que tratar, y con lo decidido la cuenta queda
    inactiva en los dos casos.
15. **Llamar `cambiar-contrasena` a la ruta del enlace.** No elegida por David: ese nombre es el de cambiarla con la sesión abierta `(backlog BE-52)`.

## Evidencia

- `docs/deuda/BE-110/verificacion.md`: doce sondas sobre `e8e9614`, contra SQLite. La sesión vieja que sigue abierta, la que abre la cuenta de otra
  persona, y quién cambiaba el correo de quién.
- OWASP, Forgot Password Cheat Sheet (`https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html`): cerrar las
  sesiones; no iniciar una después del cambio; avisar por correo, sin la contraseña; un token de un solo uso y con plazo, sin dar una
  cifra; y un límite de envíos por cuenta. La leyó la sesión Mentor el 31 dic con una herramienta que la resume; quien redactó este ADR no la abrió.
- Dos cambios a la vez no los ve la suite, que usa una sola conexión: los mostró la ronda de David contra PostgreSQL, 121 comprobaciones sin
  fallos (`docs/deuda/BE-110/ronda.md`), con los tres correos en un buzón de verdad.
```

## Verificación final

Desde la raíz, en Git Bash. "Hoy" es `e8e9614`.

```bash
# 1. Las dos rutas → 1 y 1 (hoy 0 y 0); el inventario, la cadena de migraciones y la política, en verde
grep -cF '"/recuperar-contrasena"' app/api/routers/user.py
grep -cF '"/restablecer-contrasena"' app/api/routers/user.py
./venv/Scripts/python.exe -m pytest tests/test_route_guards.py tests/test_migration_chain.py tests/test_privacy_policy.py -q
# 2. (E1) La ruta del cliente, en un solo sitio → 2 líneas: la suya, en app/core/email.py, y la de la API, que se llama igual, en app/api/routers/user.py (hoy ninguna)
grep -rnF '"/restablecer-contrasena"' app --include=*.py
# 3. La marca, calculada en un solo sitio → 2 líneas: app/core/security.py y la del adaptador falso, que ya estaba (hoy 1)
grep -rnF "hmac.new(" app --include=*.py
# 4. La contraseña se cambia con un solo UPDATE → 1 línea, en app/repositories/user_repository.py (hoy ninguna)
grep -rnF "update(User)" app --include=*.py
# 5. BE-108: la política mira el correo → alguna línea (hoy ninguna)
git grep -nE "[\"']email[\"']" -- app/services/user_access_policy.py
# 6. Los textos que dejaron de ser ciertos → sin salida (hoy 2 líneas)
git grep -nE "el enlace que la verifica|su correo electrónico y su celular" -- app/core/privacy_policy.py
# 7. En cada README, una línea con la versión nueva → 1 y 1 (hoy 0 y 0); y ninguna huella cambia ni se quita → sin salida
grep -cF '"accepted_privacy_policy_version": "borrador-4"' README.md README.es.md
git diff e8e9614 -- tests/test_privacy_policy.py | grep -E "^-[^-]"
# 8. Lo que no se toca → sin salida
git diff --name-only e8e9614 -- app/adapters app/cli app/db app/core/password_thread.py app/core/terms.py app/models/audit.py app/services/audit_service.py app/services/superadmin_bootstrap.py app/services/payment_service.py app/services/reservation_service.py pyproject.toml constraints.txt
# 9. Los archivos del ítem fuera de docs/ → 33; 34 si AGENTS.md ya lleva su texto
git diff --name-only e8e9614 -- . ':!docs' | wc -l
# 10. Los commits que rompen contrato → 2, los de B y H
git log --format=%s e8e9614..HEAD | grep -cE '^[a-z]+(\([a-z0-9-]+\))?!:'
# 11. Los ADR → 3 archivos (0022, 0023 y 0048); y, con la fecha puesta, sin salida
grep -l "ADR-0048" docs/adr/*.md
grep -n "{fecha}" docs/adr/0022-*.md docs/adr/0023-*.md docs/adr/0048-*.md
# 12. La compuerta → salida 0, 2083 tests o más y 99,57 % o más
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

1. **El registro recorta la contraseña y el login no** (`app/schemas/user.py:29` y `:167`; medido con los dos schemas): quien se registre con un espacio en un extremo no
   entra con lo que escribió. Destino: nota en `(backlog BE-99)`.
2. **Un admin desactivado al que un superadmin convierte en turista** queda con la marca vacía y puede activarse solo pidiendo el reenvío
   (`app/repositories/user_repository.py:67-73`; de lectura). Existe hoy. Destino: nota en `(backlog BE-63)`.
3. **El log escribe el hash viejo y el nuevo** al cambiar la contraseña, porque el motor va con `echo=True` (`app/db/database.py:7`). El registro ya escribía el suyo. Destino:
   nota en la fila A5.
4. **Filas que se tocan sin cerrarse:** BE-12 (una parte), BE-56, BE-99 (los 72 bytes quedan resueltos solo en la ruta nueva) y BE-93
   (`borrador-4`, sin revisión legal).
5. **Los documentos de la sesión Mentor,** al cerrar: `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md` y `docs/para-el-cliente.md`, que hoy dice que recuperar no existe.
6. **El texto para `AGENTS.md` §3,** que David lee y coloca la sesión Mentor. Una regla nueva:
   > - **Recuperar la contraseña y cambiar el correo (ADR-0048):** `POST /usuarios/recuperar-contrasena` responde siempre lo mismo y envía un enlace a toda cuenta no borrada, activa o no,
   >   con `PASSWORD_RESET_INTERVAL_SECONDS` entre dos (`users.password_reset_sent_at`, sin auditoría). `POST /usuarios/restablecer-contrasena` cambia la contraseña y nada más: ni `is_active`, ni
   >   `email_verified_at`, ni abre sesión; usado, vencido y falso son el mismo 400, nunca 401. El token de sesión y el del enlace llevan una marca que depende de la contraseña guardada
   >   (`password_mark`, `app/core/security.py`, su único sitio): quien guarde otra contraseña cierra todas las sesiones y todos los enlaces, y un token de sesión sin marca es 401. El token se
   >   comprueba antes de calcular, y el `UPDATE` vuelve a exigir el hash, el correo y la cuenta que se leyeron. La auditoría dice `password_changed`, nunca la contraseña, su hash ni el
   >   token. Un turista y un admin no cambian su propio correo (403, por valor: el mismo pasa); un superadmin, sí. Si un administrador cambia el de un turista, la cuenta queda inactiva y
   >   con la marca vacía hasta que abra el enlace que llega al nuevo, salvo que ya la hubiera desactivado un administrador. La ruta del cliente está solo en `PASSWORD_RESET_PATH`
   >   (`app/core/email.py`). Ningún test envía un correo: la suite dobla el cliente SMTP.

   Y dos frases que dejan de ser exactas:
   > - En "Verificación de correo (ADR-0022)": "`users.email_verified_at` solo la **llena** `verify_email_account`, **solo la vacía un administrador que cambia el correo de un turista
   >   (ADR-0048)**, y ningún DTO la lleva".
   > - En "Reenvío del enlace (ADR-0023)": "`users.verification_sent_at`, que escriben el registro, el reenvío **y ese cambio de correo (ADR-0048)**".

## Referencias

**Context7 no respondió** (tiempo agotado al iniciar la sesión): ninguna de estas API se consultó en su documentación, y por eso no se enlaza. Lo que sigue sale del código
instalado en `venv/` y del que ya las usa aquí.

- SQLAlchemy 2.0.48, `update().returning()`: ya lo usa `ReservationRepository.expire_overdue`. Sin consultar.
- PyJWT 2.12.1, `jwt.decode`: probado con un carácter que no pasa a UTF-8. Sin consultar.
- Pydantic 2.12.5, `Annotated` con `Field(min_length=…)` y `AfterValidator`: probado; el esquema de un campo así sale igual que el de hoy. Sin consultar.
- Alembic 1.18.4, `batch_alter_table`: ya lo usa `b98d4f1a7c63`. Sin consultar.
- fastapi-mail 1.6.5, `FastMail.send_message`: ya lo usa `app/core/email.py`. Sin consultar.
- Python 3.14, `hmac`: biblioteca estándar; ya lo usan los dos adaptadores de pago.

## Enmiendas aprobadas

### E1 — Lo que respondió el cliente, y lo que David decidió con el plan delante (David, 31 dic 2026, de 11:35 a 11:47; escrita por la sesión Mentor a las 11:48)

**No vuelve al planificador:** son retoques, y la sesión Mentor los puso ya en su sitio, con la marca "(E1)" salvo dentro del texto de ADR-0048 y del de `AGENTS.md`. El número de fases, sus archivos y su orden no cambian.

**Decidido por David, una cosa a la vez:**
1. **D3 cambia una frase** (11:35), que leyó y autorizó. Donde la adenda dice "Si se le vence, pida otro en la aplicación.", queda así, y **rige sobre la sección D de la adenda:**
   ```text
   Este enlace vence en 15 minutos. Si se le vence, pida otro en la aplicación con este mismo correo.
   ```
2. **C13, la fila de auditoría: "dice qué pasó"** (11:37), como la propone el plan. La que no eligió: "fila sin detalle".
3. **C7, más de 72 bytes: "avisar en la ruta nueva"** (11:41), como lo propone el plan. Las que no eligió: "avisar también en el registro" y "dejarlo para BE-99".
4. **C12, el correo y `is_active` en la misma petición: "gana lo más seguro"** (11:45), como lo propone el plan. Las que no eligió: "no mezclar", que era rechazar la petición, e "ignorar el choque".
5. **La ruta que pone la contraseña nueva se llama "restablecer"** (11:46): `POST /usuarios/restablecer-contrasena`, y no `cambiar-contrasena`. Se llama igual que la página del cliente, y `cambiar-contrasena` queda libre para `(backlog BE-52)`.
6. **Los seis textos de la pantalla, T1 a T6, autorizados** (11:47). T5 dice "Pídaselo a ASOPRADO" donde decía "Pídalo a ASOPRADO".

**Lo que respondió la sesión del cliente** (traído por David a las 11:21; leído por ella en su código, `8f0371d`, y no por esta sesión):
1. **La ruta del cliente es `/restablecer-contrasena`,** aceptada con esa forma. No existe todavía: hasta que exista, un enlace a ella abre su portada y pierde el token. `develop` no espera por eso; `staging`, sí.
2. **Un enlace usado, vencido o falso es 400 y nunca 401,** como ya dice el plan. El cliente envía el token de su sesión en toda petición, y ante un 401 cierra esa sesión y sale de la página. **Fase G gana un caso:** las dos rutas responden igual con una cabecera `Authorization` válida, vencida o corrupta.
3. **El formulario con que un admin edita a un turista envía siempre `first_name`, `last_name`, `phone` y `email`.** Confirma B7 (b) y B8. El perfil del turista envía solo lo que cambió, y nunca el correo.
4. **Pedir otro enlace de verificación ya existe, en dos pantallas.** **Fase I gana un caso:** a quien había verificado el correo anterior, el reenvío al nuevo no le llega a los 59 segundos y sí a los 61.
5. **"Activar cuenta" deja activar a mano una cuenta que espera su correo nuevo.** Es lo que ADR-0022 ya dice de quien nunca verificó `(backlog BE-63)`, y la salida si el correo no llega. No se toca, y ADR-0048 lo declara.

**Contraste de la sesión con el código,** de lectura: el plan se sostiene. Su `UPDATE` tiene un modelo ya en uso (`ReservationRepository.expire_overdue`); el único test que llama a `update_user_account` sin pasar por la ruta (`tests/test_user_service.py:332`) no lee lo que devuelve; y sus 33 archivos salen al
contarlos. No corrió nada de sus fases.

### E2 — Dos cosas que la parada mostró y que ADR-0048 declara (David, 31 dic 2026, 15:05 y 15:07; escrita por la sesión Mentor a las 15:08)

**Solo cambia el texto de ADR-0048,** que está arriba y ya lleva estos retoques, sin marca. Ninguna fase, archivo ni línea de código cambia. La ronda pasó: `docs/deuda/BE-110/ronda.md`.

1. **El enlace viejo abierto en el mismo instante: "declararlo"** (15:05). Es el hallazgo opcional de la auditoría de la fase I. La que no eligió: "cerrarlo", con una fase más. "Consecuencias" gana una línea, con `(backlog BE-111)`.
2. **El aviso puede caer en spam** (15:07), visto en la prueba con correos de verdad. La sesión propuso probar otros textos, y David lo dejó como está: "algunos llegan a span y ya, es un mvp". "Consecuencias" gana otra línea.
3. **"Evidencia"** dice el resultado de la ronda, que ya existe.

### E3 — Los dos opcionales que quedaban, y el texto de `AGENTS.md`, que no se coloca (David, 31 dic 2026, de 15:34 a 15:51; escrita por la sesión Mentor a las 15:52)

**Con las diez fases en PASS.** Ninguna línea de código cambia: una frase de cada README y un docstring.

1. **Opcional de la fase J, autorizado** (15:34): la última frase de `PATCH /usuarios/{cedula}`, en los dos README, dice que no recibe enlace la cuenta que esa misma petición desactiva, "verificada o no".
2. **Opcional de la fase H, autorizado** (15:38): el docstring de `update_user_account` nombra la regla del correo propio.
3. **El residual 6 no se hace:** el texto para `AGENTS.md` §3 no se coloca. Literal (15:46): "no, agents.md debe ser para cosas de los agentes, no para pasar contexto de una tarea e item a aotra". Lo que decía está en sus dueños: ADR-0048, `(CONTEXT §4)`, la fila
   `(backlog BE-52)` y `docs/para-el-cliente.md`. **De ese archivo solo se corrigen dos frases que BE-110 volvió falsas** (autorizado a las 15:51), sin nombrar el ítem.
