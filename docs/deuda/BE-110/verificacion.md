# Verificación — BE-110: recuperar una contraseña olvidada, con BE-108 dentro

**Veredicto:** BE-110, **confirmada** · BE-108, **confirmada**
**Fuente del ítem:** `docs/backlog.md:165` (BE-110) y `:163` (BE-108). Ninguna remite a un tag del informe de auditoría.
**Fecha:** 31 dic 2026

## Qué describe el ítem
**BE-110:** quien olvida su contraseña pierde su cuenta. Ninguna ruta la recupera ni la cambia, y ni un admin, ni un superadmin, ni
registrarse otra vez lo resuelven.
**BE-108:** un turista cambia su propio correo sin su contraseña y sin que nadie compruebe que el nuevo es suyo. David decidió que no
lo cambie él (403) y que lo cambie ASOPRADO. Va dentro porque el enlace de recuperación irá a ese correo.

## Cómo se midió
Lectura directa sobre `e8e9614`, más 12 sondas y 3 mutantes en una copia desechable del árbol (`git archive HEAD`, fuera del repo), con
la suite real: HTTP contra SQLite. **Nada se probó contra PostgreSQL ni con un correo de verdad.** "Medido" es lo ejecutado ahí.

## Evidencia en el código — BE-110

**(1) No existe la función, en ningún rincón.**
- `app/api/routers/user.py:75-398` — trece rutas de cuentas; ninguna es de contraseña. Los dos `recuperar` de la API son de la papelera (`user.py:341`, `service.py:315`).
- `password_hash` se escribe en tres sitios, los tres al crear la cuenta: `app/services/user_service.py:152`, `:586` y `app/services/superadmin_bootstrap.py:59`.
- `app/core/security.py:51-52` — hay dos `scope` de token: acceso y verificación. `app/core/email.py:39` — hay un solo correo.

**(2) No hay otra salida.**
- `app/schemas/user.py:201-228` — `UserUpdate` no lleva la contraseña. Medido: un superadmin que envía `{"password": …}` recibe **200 y no cambia nada**, porque la clave que sobra se ignora.
- `app/services/user_service.py:139-143` — registrarse de nuevo con ese correo es 400 (medido). La fila del backlog cita la `:94`, que es donde empieza el método.
- **También para un admin:** el superadmin que lo borra y lo vuelve a crear con su cédula y su correo recibe 400 (medido; `:570-577`), porque la fila borrada los conserva.
- `app/services/superadmin_bootstrap.py:42-43` — el comando no hace nada con un superadmin activo (`tests/test_superadmin_bootstrap.py:82`).

**(3) El enlace de verificación no se puede copiar tal cual.**
- `app/core/security.py:91-115` — el token lleva `sub` (el correo), `scope` y `exp`. No se guarda ni lleva identificador.
- `app/services/user_service.py:233-238` — surte efecto una vez por la marca `email_verified_at`. Una contraseña no tiene una marca así.

**(4) Cambiar la contraseña no cierra las sesiones abiertas.**
- `app/api/dependencies.py:266-289` — mira firma, hora, `scope`, correo, cuenta no borrada y activa. Medido: con otra contraseña en la fila, la sesión vieja sigue en 200.
- `app/services/user_service.py:320` y `app/core/security.py:83` — el token de acceso lleva `sub`, `role`, `scope` y `exp`. **No lleva cuándo se emitió:** hoy no hay con qué distinguir una sesión anterior al cambio de una posterior.

**(5) El correo de una cuenta creada por un superadmin no lo comprobó nadie.**
- `app/services/user_service.py:580-590` — nace sin `email_verified_at`; `app/repositories/user_repository.py:67-73` — el reenvío solo alcanza a turistas.

## Evidencia en el código — BE-108
- `app/services/user_access_policy.py:56-119` — `assert_can_update` mira `role` e `is_active`, y nunca `email`. `app/schemas/user.py:211` lo recibe y `app/services/user_service.py:435-436` lo escribe.
- Medido, un turista con su correo verificado envía otro `email`: 200; la marca de verificado **se queda llena** sobre un correo que nadie probó; entra con el nuevo; y su sesión anterior pasa a 401, porque el token lleva el correo. La auditoría sí guarda el viejo y el nuevo.
- Medido, escribe un correo ajeno: 200, y el dueño de ese correo recibe 400 al registrarse.

| Quién cambia el correo de quién (medido) | Hoy |
|---|---|
| Turista, admin o superadmin, el suyo | 200 |
| Admin el de un turista · superadmin el de un admin | 200 |
| Superadmin el de otro superadmin | 403 |
| Turista, el mismo correo que ya tenía, junto con su celular | 200, y guarda el celular |

- **Pregunta (a) de la fila:** si la regla alcanza a todos, el correo de un superadmin solo se cambia por SQL. El de un admin lo puede cambiar un superadmin.
- **Pregunta (b):** cierto también cuando lo cambia un admin. Medido: marca heredada, y el reenvío al correo nuevo no envía nada, porque la cuenta ya consta verificada.
- **Pregunta (c):** hoy la política decide por la clave enviada (`user_access_policy.py:97`, `:105`; ADR-0021, punto 2). Lo que cuesta cada opción, en la tabla de mutantes.

| Mutante: la regla de BE-108 puesta en la política | Tests que caen |
|---|---|
| Turista, por clave (enviar `email` es 403) | 4 |
| Turista, por valor (solo si cambia) | 2 |
| Cualquier rol sobre sí mismo, por clave | los mismos 4 |

Los 4: `tests/test_email_case.py:217` y `:252`, `tests/test_user_search_text.py:135` (caso `email`) y `tests/test_user_update_audit.py:64`. Con la
regla por valor caen solo `:217` y `:135`. **Ningún test vigila que un admin o un superadmin cambie su propio correo.** La regla por valor necesita
el correo guardado, que la política ya recibe en `target`.

## Ficheros afectados (mapa completo)

**Código, BE-110**
- `app/api/routers/user.py:49-68`, `:166-201` — las rutas públicas nuevas y sus textos; el reenvío es el modelo.
- `app/services/user_service.py:184-323` — pedir el enlace y usarlo; `authenticate_user` es el modelo de soltar la conexión.
- `app/repositories/user_repository.py:49-75` — la consulta de quién recibe un enlace.
- `app/core/security.py:49-115` — `scope` y token propios. `app/core/email.py:39-126` — el correo; el que hay lleva escrito su texto y "15 minutos" (`:108`).
- `app/schemas/user.py:86-114` — las reglas de la contraseña viven en `UserCreate`, atadas a una cuenta entera; los cuerpos nuevos van aquí.
- `app/core/exceptions.py:130` y `app/main.py:50-86`, `:157-181` — el error del enlace, su código y el nombre en español de los campos nuevos.
- `app/core/config.py:63-66`, `.env.example:21-24` y `conftest.py:14-16` — la duración y el intervalo, si son variables.
- `app/models/user.py:88-93` y una migración sobre `b72f1c9e4a60` (la cabeza de hoy) — si se guarda algo: ver el rincón 1.
- `app/api/dependencies.py:233-289` y `app/core/security.py:55-88` — **solo si se decide cerrar las sesiones.**

**Código, BE-108**
- `app/services/user_access_policy.py:56-119` — la regla. `app/services/user_service.py:389-448` — solo si cambiar el correo toca la marca.
- `app/core/privacy_policy.py:30`, `:49-52` y `:64-66` — versión nueva: ver el rincón 2.

**Tests**
- `tests/test_route_guards.py:104-142` — cada ruta nueva, en `PUBLIC_ROUTES` y en `_ANONYMOUS_ON_PUBLIC_ROUTE`.
- `tests/conftest.py:205-218` — el doble del correo solo cubre `send_verification_email`. **Un correo nuevo intentaría salir de verdad en la suite** hasta que se añada; `tests/test_fixtures_contract.py:57-71` lo vigila.
- `tests/test_email.py`, `tests/test_token_failure_paths.py`, `tests/test_verification_resend.py`, `tests/test_auth.py`, `tests/test_user_service.py`, `tests/test_user_repository.py`, `tests/test_domain_error_handler.py` — los modelos de cada caso.
- `tests/test_config.py:39-40` y `:531-532`; `tests/test_models_schema.py:75-86` — si hay variable o columna.
- `tests/test_user_access_policy.py:111-118` y los 4 de arriba; `tests/test_privacy_policy.py:24-28` — la huella de `borrador-4`.

**Documentos:** ADR nuevo; `README.md:263` y `README.es.md:260` (cuerpo de ejemplo del registro, con la versión de la política) y sus listas de rutas;
`docs/para-el-cliente.md:83-84` (dice que el turista corrige sus datos), `:346` y `:364-370`; y `AGENTS.md` §3, que solo cambia un humano por PR.

## Rincones no mencionados por la fuente
1. **El intervalo entre dos enlaces, que ya está decidido, no tiene dónde guardarse.** `users.verification_sent_at` la escriben solo el registro y el reenvío (ADR-0023, punto 3; AGENTS §3). O se añade una columna, con migración, o se comparte esa y se cambia ADR-0023. La fila deja la migración en "depende"; **el intervalo solo ya obliga a elegir.**
2. **De la política de datos cambian dos puntos, no uno.** Además del 8, el 4 (`app/core/privacy_policy.py:49-52`) enumera para qué se usan los datos y nombra un solo enlace, el que verifica la cuenta. No nombra el de recuperar la contraseña.
3. **Un token que nombra la cuenta por su correo puede abrir la de otra persona.** Medido con una sesión: un admin cambió el correo del turista A; otra persona registró y verificó el correo viejo; y la sesión de A, aún vigente, abrió la cuenta de la otra (200, con la cédula ajena). Un enlace de contraseña que solo llevara el correo tendría ese mismo defecto, y con él se cambiaría la contraseña ajena.
4. **Dos usos a la vez del mismo enlace.** La contraseña se calcula sin conexión tomada (ADR-0045), unos 0,25 s más la cola. Entre leer la cuenta y guardar caben otro uso, un cambio de correo o una desactivación. La suite usa una sola conexión y no lo ve; es de la ronda contra PostgreSQL.
5. **Vaciar la marca de verificado al cambiar el correo reabre lo que cerró ADR-0022.** Medido: marca vacía y cuenta desactivada, el enlace de verificación la **reactiva**. Además, hoy esa columna la escribe solo `verify_email_account` (`user_service.py:237`; ADR-0022, punto 1): vaciarla, o llenarla al recuperar la contraseña, pide que el ADR lo diga.
6. **La auditoría no puede usar `changed_fields` con la contraseña:** copiaría los dos hashes en `changes`. El ERS pide las dos cosas: que cada modificación de un usuario quede registrada (`docs/ERS.md:293`) y que no se guarden contraseñas ni tokens (`:310`). Falta decidir qué dice esa fila.
7. **`echo=True` escribe cada consulta con sus valores en el log** (`app/db/database.py:7`; fila A5). Si el token se guardara tal cual en la base, quedaría en el log.
8. **El aviso de una cuenta desactivada:** el login responde 403 y dice "Debe verificar su cuenta" (`user_service.py:317-318`; fila BE-56). Quien cambie su contraseña con la cuenta desactivada leerá eso al entrar.
9. **72 bytes, medido** (`bcrypt` 5.0.0): 72 pasa; 73 lanza `ValueError`, y ninguna capa lo atrapa. Es de `(backlog BE-99)`.
10. **La API no limita peticiones** `(backlog BE-100)`. Una contraseña que se calcule antes de comprobar el token deja que cualquiera ocupe el único hilo de contraseñas.
11. **Lo que se sabe del cliente es del formulario del administrador.** Lo leído el 28 nov, que envía siempre `email`, es `admin_user_form_viewmodel.dart` (`docs/bitacora/2026-11-28.md:596-599`). De una pantalla donde el turista edite su perfil no hay evidencia. Si la regla por clave alcanzara también a los admin, un admin que edite su propia cuenta en ese formulario recibiría 403 aunque solo cambie su celular.

**Descartado:** los guards ya rechazan un token de otro `scope` (`dependencies.py:270`), y la verificación también (`user_service.py:225`): un `scope` nuevo no abre
ninguna de las dos. Y ningún DTO de salida muestra la contraseña ni su hash (`app/schemas/user.py:181-198`).

**No comprobado:** PostgreSQL, un correo real, el código del cliente y su `docs/para-el-backend.md` (otro repositorio, no abierto), las seis respuestas pedidas en
`docs/para-el-cliente.md:364-370`, y los valores de configuración en Azure.

## Patrones de detección (copiables)
```bash
# BE-110. Hoy: 2 líneas, ninguna de contraseñas (config.py:162 y test_check_docs.py:602). Con el ítem: las rutas, el token y sus tests.
git grep -nIiE "forgot|restablec|olvid|password_reset|reset_password|new_password|change_password" -- app tests alembic
# Quién escribe la contraseña. Hoy: solo las tres altas (user_service.py:152 y :586, superadmin_bootstrap.py:59).
git grep -nE "password_hash *=" -- app
# BE-108. Hoy: 0 líneas; la política no mira el correo.
git grep -nE "[\"']email[\"']" -- app/services/user_access_policy.py
# Quién escribe la marca y la hora del enlace. Hoy: user_service.py:156, :237 y :277.
git grep -nE "(email_verified_at|verification_sent_at) *=" -- app
# Textos de la política que dejan de ser ciertos. Hoy: privacy_policy.py:50 y :64.
git grep -nE "el enlace que la verifica|corregir su nombre" -- app/core/privacy_policy.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `e8e9614` (con `git fetch origin` hecho; `git merge-base HEAD origin/develop` es ese mismo commit). La rama añade solo documentos.
- Comando: `./venv/Scripts/python.exe scripts/check.py` → exit 0, Python 3.14.3

```
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
- pytest: `2083 passed, 143 warnings in 99.59s (0:01:39)`, 0 failed
- Cobertura: `Required test coverage of 92.0% reached. Total coverage: 99.57%`
- ruff: `147 files already formatted` · `All checks passed!` — mypy: `Success: no issues found in 142 source files`
- import-linter: `Contracts: 4 kept, 0 broken.` (capas; servicios y adaptadores sin HTTP; repositorios; modelos y schemas: los cuatro KEPT)

## Conclusión para el planificador
**Resolver:** dos operaciones públicas (pedir el enlace y poner la contraseña nueva), con un enlace que surta efecto una sola vez, y la regla del correo en
`UserAccessPolicy`. BE-108 no depende del resto y puede ir primero.
**No tocar:** el enlace de verificación y su regla, `is_active` (una contraseña nueva no reactiva una cuenta), el número de hilos de contraseñas, cambiar la contraseña
con la sesión abierta `(backlog BE-52)`, el límite de peticiones `(backlog BE-100)` ni el resto de `(backlog BE-99)`.
**Riesgos:** el token que solo nombra el correo (rincón 3); dos usos a la vez (4); el hash en la auditoría (6); y el correo de la suite sin doble (`tests/conftest.py:217`).
La ronda contra PostgreSQL tiene que cubrir el 4. BE-108 rompe contrato (ADR-0025) y cambia de 2 a 4 tests que hoy afirman lo contrario.

**Decisiones abiertas para David, de una en una:**
1. **A qué roles les sirve.** Hoy ninguno tiene salida; el correo de admin y superadmin no lo comprobó nadie.
2. **Qué pasa con una cuenta sin verificar, desactivada o en la papelera;** y si usar el enlace cuenta como verificar el correo, porque prueba lo mismo (toca ADR-0022).
3. **Qué deja sin efecto un enlace ya usado,** y también los que se pidieron antes y siguen vigentes.
4. **Si cambiar la contraseña cierra las sesiones abiertas.** Sin eso, quien tenga una sigue dentro hasta que venza (30 minutos por defecto). Con eso cambian el token de acceso y el guard, y hay que decir qué pasa con las sesiones ya emitidas.
5. **Cuánto dura el enlace** (el de verificación, 15 minutos) y cuánto se espera entre dos (60 segundos en el otro). Dónde se guarda esa espera es del plan: rincón 1.
6. **BE-108 (a):** si vale también para el correo propio de un admin y de un superadmin. Al superadmin nadie más se lo puede cambiar.
7. **BE-108 (b):** qué pasa con la marca de verificado cuando un admin cambia el correo. Dejarla da por probado un correo que nadie probó; vaciarla reabre el rincón 5.
8. **BE-108 (c):** si enviar el mismo correo es 403 (por clave, como `role`) o se acepta (por valor). Depende de lo que envíe la pantalla del turista, que falta por responder.
9. **Qué dice la fila de auditoría** de una contraseña cambiada, sin llevarla (rincón 6).
10. **Si los 72 bytes se resuelven aquí para la ruta nueva** o esperan a `(backlog BE-99)`.
11. **El texto de `borrador-4`,** puntos 4 y 8, que David lee y autoriza.
Las respuestas del cliente (la ruta del enlace y qué envía su pantalla) hacen falta antes de la 8 y del plan.

## Adenda — decisiones de David, textos autorizados y calibre del plan (31 dic 2026; escrita por la sesión Mentor a las 11:12)

Rige sobre la "Conclusión para el planificador" y sobre "Rincones" donde digan otra cosa. Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la
sección A transcribe lo ya decidido. El texto literal de cada mensaje de David está en `docs/bitacora/2026-12-31.md`.

Contraste de la sesión Mentor contra el código de `e8e9614` (de lectura): coinciden las quince líneas que comprobó de esta verificación, en `app/`, `tests/` y `docs/ERS.md`. **Sin repetir:** la compuerta, las doce sondas y los tres mutantes. Las
preguntas 1 a 8 y la 11 de "Decisiones abiertas" están respondidas en B y en D; la 9 y la 10 son C13 y C7, propuestas de la sesión que David confirma al aprobar. Donde la verificación dice "No tocar: el enlace de verificación y su regla", rige B7.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **BE-108 va dentro de este ítem** (David, 30 dic): un turista no cambia su propio correo; se lo pide a ASOPRADO.
2. **La respuesta al pedir el enlace es la misma exista o no la cuenta,** sea cual sea su estado y haya pasado o no el intervalo (ADR-0023). Un cuerpo que no es un correo, 422.
3. **Una contraseña se calcula en su hilo, y nunca con una conexión tomada;** el correo sale con la conexión ya devuelta (ADR-0045).
4. **Después de verificar, `is_active` es solo del administrador** (ADR-0022, punto 5). **Ningún superadmin se desactiva a sí mismo** (ADR-0017).
5. Una cuenta en la papelera cuenta como una que no existe (ADR-0045, punto 6). Todo correo de entrada es `LowercaseEmail` (ADR-0016).
6. Una regla de dato va en `UserAccessPolicy`, y cada ruta nueva, en el inventario (ADR-0012). El router arma la respuesta y guarda sus textos (ADR-0024).
7. Un texto nuevo de la política de datos lleva versión nueva, su huella y el ejemplo de los dos README (ADR-0040, punto 2).

### B. Decidido por David el 31 dic (de 09:35 a 10:59)
Una decisión a la vez, cada una con su caso y sus opciones con nombre.
1. **A qué cuentas les sirve: "todas las cuentas"** (09:35), con la recomendación: turista, admin y superadmin. La que no eligió: "solo turistas".
2. **Una cuenta inactiva: "cambia la contraseña y nada más"** (10:21), con la recomendación. Recibe el enlace, cambia su contraseña y sigue inactiva: recuperar no toca `is_active` ni
   `email_verified_at`. Las que no eligió: "solo cuentas activas" y "también verifica", con la que un admin desactivado se reactivaría solo, porque su marca siempre está vacía.
3. **Las sesiones abiertas: "se cierran todas"** (10:23), con la recomendación. El token de sesión lleva una marca que depende de la contraseña vigente, y el guard la compara. La que no
   eligió: "se dejan vencer".
4. **El enlace dura "15 minutos"** (10:24), con la recomendación. Literal: "15 minutos, calcando la mecanica del enlace de verificacion". La que no eligió: "una hora". Confirmó después
   (10:27) la columna para los 60 segundos entre envíos, y con ella la migración.
5. **Un correo cuando la contraseña cambió: "avisar"** (10:27), con la recomendación. La que no eligió: "no avisar".
6. **Quién más no cambia su propio correo: "turistas y admins"** (10:31), con la recomendación. El de un admin lo cambia un superadmin; un superadmin sí cambia el suyo. Las que no eligió:
   "solo turistas" y "nadie".
7. **El correo que ASOPRADO le cambia a un turista: "desactivar hasta que verifique el nuevo"** (10:35), en contra de la recomendación, que era "se queda como está". **Con tres límites,**
   confirmados (10:42): (a) solo para turistas; (b) solo si el correo cambia de valor; (c) a quien desactivó un admin le cambia el correo, pero no le llega enlace y sigue desactivado. La
   otra que no eligió: "se borra la marca".
8. **El propio correo enviado sin cambiarlo: "por valor"** (10:55), con la recomendación: el mismo correo pasa y se guarda lo demás; otro es 403 y no se guarda nada. La que no eligió:
   "por clave".
9. **Los tres correos** (10:56) **y tres puntos de la política de datos** (10:59), autorizados: sección D.

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. **Dos rutas públicas nuevas:** pedir el enlace, y cambiar la contraseña con el token. La segunda es un `POST` con el token y la contraseña en el cuerpo, nunca en la dirección. No abre
   sesión: después se entra por el login. Los nombres los propones tú, junto a sus vecinas de `/usuarios`.
2. **El token del enlace tiene su propio `scope`:** no abre una sesión, no verifica un correo, y ni el de sesión ni el de verificación cambian una contraseña.
3. **Un solo uso, sin guardar el token:** el del enlace lleva la misma marca de B3; al usarlo la contraseña cambia, y ese enlace y cualquier otro pendiente dejan de valer. También sirve si la
   contraseña nueva es igual a la anterior, porque la sal cambia. Si al leer el código ves una razón para otra cosa, dila. **Un enlace pedido antes de que cambiara el correo de la cuenta no
   abre la de quien registre después el correo viejo** (rincón 3, medido con una sesión): la marca lo cierra, y pide su test.
4. **La marca no revela la contraseña guardada:** se deriva de ella con la clave de la aplicación, porque lo que lleva un token lo puede leer cualquiera que lo tenga. Se calcula en un solo sitio.
5. **Entre leer la cuenta y guardar pasa un cuarto de segundo sin conexión** (A3). Dos peticiones con el mismo enlace pueden pasar las dos la primera comprobación: la escritura vuelve a
   comprobar la marca, en la base, y la segunda se rechaza. SQLite no lo ve; lo muestra la ronda.
6. **El token se comprueba antes de calcular nada:** uno falso no gasta el hilo de las claves.
7. **La contraseña nueva cumple las reglas de `UserCreate`,** escritas una sola vez. **Y una de más de 72 bytes, o que no se puede pasar a UTF-8, es 422 en esta ruta, no 500** `(backlog BE-99)`. Si
   compartir la regla cambia también el registro o el login, dilo en el resumen.
8. **Hay migración:** una columna vacía en `users` con la hora del último enlace, sin rellenar ninguna fila. La marca de B3 no necesita columna.
9. **Un token sin la marca es 401.** El día del despliegue se cierran todas las sesiones, como con BE-42. El commit lleva `!`. `make_token`, en `tests/conftest.py`, la pone.
10. **Con la marca se cierra un hueco:** hoy, si otra persona registra el correo viejo de un turista antes de que venza una sesión suya, ese token abre la cuenta de ella (rincón 3, medido). Pide su test.
11. **B6 y B8 rompen el contrato** de `PATCH /usuarios/{cedula}`: el commit lleva `!` (ADR-0025).
12. **B7, caso por caso,** cuando un admin o un superadmin cambia el correo de un turista:

    | La cuenta estaba | Queda | Enlace al correo nuevo |
    |---|---|---|
    | activa, con la marca llena o vacía | inactiva y con la marca vacía | sí |
    | inactiva y sin verificar | igual | sí |
    | inactiva con la marca llena (la desactivó un admin) | igual, con la marca llena | no |
    | en la papelera | igual | no |
    | cualquiera, y la petición trae además `is_active: false` | inactiva, y la marca no cambia | no: es un admin desactivando |
    | inactiva con la marca llena, y la petición trae `is_active: true` | inactiva y con la marca vacía | sí |

    En la tercera la marca se queda llena a propósito: vacía, el turista podría pedir el reenvío y reactivarse solo. Si la misma petición cambia también el rol, decide el rol con que queda. El
    enlace es el de verificación de siempre, con otro texto (D3); cuenta como envío y escribe `verification_sent_at`. Sale solo si la cuenta se guardó.
13. **Auditoría** (ADR-0021): el cambio de correo es un `UPDATE` con `email` y, si cambió, `is_active`. El cambio de contraseña deja una fila con la cuenta como autora, **sin la contraseña, sin su
    hash y sin el token** (`docs/ERS.md:293` pide la fila y `:310` prohíbe lo otro; `changed_fields` copiaría los dos hashes, rincón 6). Con qué forma, lo propones tú en el resumen, sin acción nueva si se puede.
14. **La política de datos cambia en una fase anterior a las que hacen lo que ella dice,** para que ningún commit envíe o guarde algo sin decirlo.
15. **El ítem trae ADR, el 0048.** Supersede en parte a ADR-0022, en el punto 1 ("ningún acto de un administrador la llena ni la vacía"), y a ADR-0023, en el punto 3 (quién escribe
    `verification_sent_at`). Di si supera algo más. Adelanta una parte de `(backlog BE-12)`, sin cerrarla.
16. **Los textos que ve la persona en la respuesta** (al pedir el enlace, al cambiar la contraseña, y cuando el enlace venció o ya se usó) van literales en el plan: David los lee ahí. Un enlace usado, uno
    vencido y uno falso responden con el mismo código.
17. **Ningún test envía un correo de verdad:** el doble de `tests/conftest.py:217` solo cubre `send_verification_email`. Cada función de correo nueva lleva el suyo en la misma fase en que nace.
18. **BE-108 cambia tests que hoy afirman lo contrario:** con la regla por valor caen `tests/test_email_case.py:217` y `tests/test_user_search_text.py:135` (medido en la verificación, con la regla solo para turistas).

**Se declara, sin resolverlo:** quien entre al correo de una cuenta puede quedarse con ella, también la de un admin; el correo de una cuenta que creó un superadmin no lo comprobó nadie; el descuido de una sesión
abierta sigue vivo para un superadmin (B6); el aviso llega al mismo buzón, y puede borrarlo quien siga dentro (B5); a una cuenta desactivada el login le sigue diciendo que verifique `(backlog BE-56)`; dos peticiones a la vez
pueden enviar dos enlaces, como en ADR-0023; mientras no verifique el correo nuevo, un turista no puede ver ni cancelar sus reservas, y para dejarlo fuera
un admin tiene que borrar la cuenta, porque el enlace la activa (ADR-0022, punto 4); y si el admin escribe mal una letra, el enlace llega a un desconocido, que tendría que abrirlo
y pedir además la recuperación con su propio correo (David lo discutió a las 10:39: se acepta y no lleva código).

### D. Los textos, literales y autorizados por David
Van en la plantilla del correo que ya existe, escrita una sola vez. `{nombre}` es `first_name`. Todos tratan de usted; el de verificación de hoy tutea y no se toca.

**D1. Recuperar la contraseña.** Asunto: `Recupere su contraseña de Ecotur Asoprado`

```text
Hola, {nombre}:
Recibimos una solicitud para cambiar la contraseña de su cuenta. Si fue usted, ponga una nueva aquí:
[Cambiar mi contraseña]
Si el botón no funciona, copie y pegue este enlace en su navegador: {enlace}
Este enlace vence en 15 minutos y sirve una sola vez. No lo comparta: quien lo tenga puede cambiar su contraseña.
(pie) Si usted no lo pidió, ignore este correo. Su contraseña sigue siendo la misma.
```

**D2. La contraseña cambió.** Asunto: `Su contraseña de Ecotur Asoprado cambió`

```text
Hola, {nombre}:
La contraseña de su cuenta acaba de cambiar, y se cerraron las sesiones que estaban abiertas.
Si fue usted, no tiene que hacer nada más.
Si no fue usted, es probable que alguien haya entrado a su correo. Cambie primero la contraseña de su correo. Después, recupere la de su cuenta en la aplicación y escriba a atencionalciudadanoasoprado@gmail.com.
```

**D3. ASOPRADO cambió el correo de un turista.** Asunto: `Confirme su correo en Ecotur Asoprado`

```text
Hola, {nombre}:
ASOPRADO registró esta dirección como el correo de su cuenta. Para poder entrar, confirme que es suya:
[Confirmar mi correo]
Si el botón no funciona, copie y pegue este enlace en su navegador: {enlace}
Este enlace vence en 15 minutos. Si se le vence, pida otro en la aplicación.
(pie) Si usted no tiene una cuenta en Ecotur Asoprado, ignore este correo.
```

**D4. La política de datos, `borrador-4`.** Cambian tres de sus diez puntos; cada uno es una sola línea de texto:

```text
2. De su cuenta se guardan su cédula, su nombre, su apellido, su correo electrónico, su celular, si usted lo escribe, y un código calculado a partir de su contraseña, no la contraseña. También se guarda cuándo verificó su correo, cuándo se le enviaron los últimos enlaces, y qué versión de esta política y de los términos y condiciones aceptó, y cuándo.
4. Esos datos se usan para crear su cuenta, para que usted inicie sesión, para escribirle a su correo y para gestionar sus reservas y sus pagos. A su correo se le envían el enlace que lo verifica, el enlace para cambiar una contraseña olvidada y el aviso de que su contraseña cambió. Esos mensajes salen por un servicio de correo externo, que recibe su dirección de correo y su nombre.
8. En la aplicación puede ver los datos de su cuenta, corregir su nombre, su apellido y su celular, y borrar su cuenta. Su correo electrónico lo cambia ASOPRADO, si usted lo pide al correo del punto 9: su cuenta queda inactiva hasta que abra el enlace que llega a la dirección nueva. Borrar la cuenta no suprime sus datos: quedan guardados.
```

Huella (SHA-256 del texto entero): `2703e904a139403c99cc9f0760b8a53e23d2bbaa38f5ef8d24d7777dc6580d1c`. La línea de `borrador-3` en `tests/test_privacy_policy.py` no se toca. Cambia la versión del ejemplo en `README.md:263` y
`README.es.md:260`. **Medido por la sesión** en una copia de `e8e9614` (CPython 3.14.6, Linux): con ese cambio, `2083 passed`, y ruff en verde en los dos archivos. Sin revisión legal `(backlog BE-93)`.

### E. Lo que falta por saber
1. **Las respuestas de la sesión del cliente,** pedidas por David el 31 dic en seis preguntas (`docs/para-el-cliente.md`, punto 4 de "Lo que el backend necesita saber del cliente"). Al escribir esto no han llegado. **La que toca al plan es la ruta que abre el enlace:** planea
   con `/restablecer-contrasena`, detrás de `FRONTEND_URL` y como `/usuarios/verificar-email`, escrita en un solo sitio. Si la respuesta es otra, va en una enmienda antes de ejecutar las fases. Con B8, lo que envíe su pantalla de perfil ya no
   cambia el diseño.
2. **Si el cliente tiene dónde pedir otro enlace de verificación** `(backlog FE-18)`: D3 se lo dice al turista. No cambia el plan.

### F. Lo que dicen las fuentes (leídas por la sesión Mentor el 31 dic; para el ADR)
- **OWASP, Forgot Password Cheat Sheet** (`https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html`), por una herramienta que la resume, sobre una copia guardada del 30 dic: cerrar las sesiones, por elección de la
  persona o de forma automática; no iniciar la sesión sola después del cambio; avisar por correo, sin la contraseña; un token de un solo uso y con plazo, sin dar una cifra; y un límite de envíos por cuenta.

### G. Calibre: medio, con una ronda al final (reglas de David del 17 y del 24 dic; propuesto por la sesión Mentor y aceptado por David a las 11:10)
Trae credenciales, una migración de una columna, el guard de todas las rutas protegidas y una escritura que puede chocar consigo misma; no trae dinero ni pasarela. Para el planificador:
- **Un plan corto, con las fases justas,** de 5 archivos como mucho. Se esperan ocho: la política de datos; la marca en la sesión y en el guard; la columna, la configuración y el token del enlace; pedir el enlace, con su correo; cambiar
  la contraseña, con su aviso; el 403 al propio correo (B6 y B8); el correo que cambia un admin (B7); y ADR-0048 con los README. Sin parches dictados, sin Anexos, sin mutantes y sin mediciones en copia.
- **Los nombres son tuyos:** las rutas, los campos, la columna, las variables y las excepciones.
- **Tests RED primero, por caso:** los de C2, C5 a C7, C9 y C10; cada fila de la tabla de C12; pedir el enlace para cada rol, para una cuenta inactiva, una borrada, una que no existe y dos veces en 60 segundos, con la misma respuesta en
  todos; que el enlace no sirva dos veces ni vencido; que después del cambio la contraseña vieja no entre, la nueva sí y la sesión vieja sea 401; que una cuenta inactiva siga inactiva; el propio correo igual y distinto, para los tres roles;
  y que ni la contraseña ni el token salgan en la respuesta o en la auditoría.
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. El guion de la ronda lo escribe la sesión Mentor. El plan dice qué tiene que mostrar contra su PostgreSQL local, también lo que SQLite no ve: dos cambios a la
  vez con el mismo enlace; y, aparte, los tres correos de verdad en un buzón suyo.
- **La cobertura no baja** de 99,57 % **y los tests no bajan** de 2083.
- **ADR-0048,** con su texto **literal** en el plan: qué decide (B y C), lo que declara y sus alternativas, las de B. Y, como residual, el texto para `AGENTS.md` §3, que David lee y coloca la sesión Mentor. `docs/para-el-cliente.md` lo
  escribe la sesión Mentor al cerrar.
- **Lo que este ítem le pide al cliente,** en una sección corta.
