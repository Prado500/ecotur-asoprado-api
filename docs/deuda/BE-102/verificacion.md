# Verificación — BE-102: el login y el registro bloquean el servidor mientras calculan la clave

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md:157` (§A, fila BE-102; no remite a ningún tag del informe); `docs/PLAN.md:97` (`B-DIC`); `docs/ERS.md:356-357` (RNF-04) y `:98` (HU-02, criterio 2)
**Fecha:** 29 dic 2026

## Qué describe el ítem
`bcrypt` tarda unos 200 ms y se ejecuta dentro del bucle de eventos en el registro, el login y el alta por un superadmin.
El servidor es un solo proceso, así que mientras calcula no atiende a nadie. La fila añade una segunda causa: cada login
retiene su conexión mientras calcula, y el fondo es el de SQLAlchemy por defecto, 5 más 10. Deja sin decidir cómo soltar
la conexión y si el login de un correo que no existe debe tardar lo mismo.

## Evidencia en el código

**Causa 1: `bcrypt` dentro del bucle.**
- `app/core/security.py:23-24` — `bcrypt.gensalt()` y `bcrypt.hashpw(...)`, en una función síncrona (`get_password_hash`).
- `app/core/security.py:42` — `bcrypt.checkpw(...)`, en una función síncrona (`verify_password`).
- `app/services/user_service.py:136` — `get_password_hash(user_data.password)` dentro de `async def register_tourist`.
- `app/services/user_service.py:279` — `verify_password(...)` dentro de `async def authenticate_user`.
- `app/services/user_service.py:544` — `get_password_hash(...)` dentro de `async def create_administrative_account`.
- En `app/` no hay ningún `to_thread`, `run_in_executor` ni `run_in_threadpool`. Las tres rutas son `async def`
  (`app/api/routers/user.py:105`, `:205` y `:377`), así que FastAPI tampoco las saca a otro hilo.
- `Dockerfile:20` — `uvicorn app.main:app` sin `--workers`: un proceso.

**Causa 2: la conexión retenida.**
- `app/db/database.py:6-8` — `create_async_engine(url, echo=True)`, sin ningún argumento del fondo. Leído del motor con el
  SQLAlchemy instalado (2.0.48): `AsyncAdaptedQueuePool`, 5 + 10, y 30 s de espera antes de fallar.
- `app/repositories/user_repository.py:44-47` y `:18-22` — el `SELECT` previo abre la transacción, y nadie la cierra antes de
  calcular la clave.
- `app/db/database.py:29-35` — `get_db` cierra la sesión al terminar la petición, después de enviar la respuesta.

**Medido** (código del `HEAD` sin cambios, SQLite en un archivo temporal con el fondo por defecto, cliente en el mismo proceso, máquina de 24 procesadores; guion fuera del repo):

| Qué | Resultado |
|---|---|
| `verify_password` / `get_password_hash`, mediana de 10 | 228 / 231 ms |
| Hueco más largo del bucle durante un login / un registro | 228 / 233 ms: todo el cálculo |
| Conexiones fuera del fondo en el instante en que corre `bcrypt` (login y registro) | 1 en cada caso |
| Login, clave errada con un correo que existe / con uno que no | 401 en 233 ms / 401 en 3 ms |

`GET /servicios/` mientras llegan N logins (mediana de 3):

| Variante | 0 | 10 | 30 | 60 |
|---|---|---|---|---|
| Como está | 9 ms | 2051 ms | 6781 ms | 13909 ms |
| `bcrypt` en otro hilo (`asyncio.to_thread`), sin tocar la conexión | 5 ms | 7 ms | 503 ms | 1000 ms |

El salto entre 10 y 30, con el hilo, cae donde el fondo de 15 se agota. Los números comparan variantes; no predicen los de Azure.

## Afirmaciones de la fila, contrastadas
| Afirmación | Resultado |
|---|---|
| Tres sitios llaman a `bcrypt` sin salir del bucle (`:136`, `:279`, `:544`) | Cierta para la web. Hay un cuarto llamador, `app/services/superadmin_bootstrap.py:59`, sin impacto: corre en el proceso propio de `app/cli/bootstrap_superadmin.py:98` |
| `bcrypt` está en `app/core/security.py:42` | Incompleta: esa línea es solo la del login. La del registro y las altas es `:23-24` |
| "El servidor es un solo proceso (`Dockerfile`)" | Cierta para la imagen. El comando de arranque y el número de instancias de la Web App no están en el repo (`.azure-pipelines/cd-pipeline.yml` solo avisa por webhook) |
| "Sacar el cálculo a otro hilo no basta" | Cierta, reproducida arriba |
| El login de un correo inexistente responde antes | Cierta, reproducida: 3 ms contra 233 ms |
| Las cifras contra PostgreSQL (4 / 1007 / 5158 ms y las demás) | No reproducidas: la única base PostgreSQL a mano era la local de David. Mismo patrón en SQLite |

## Ficheros afectados (mapa completo)
Los marcados "si" dependen de las decisiones de la adenda.

**`app/`**
- `app/services/user_service.py:136`, `:279` y `:544` — los tres sitios.
- `app/core/security.py:13-42` — si la salida a otro hilo vive junto a las funciones de clave y no en cada llamador.
- `app/db/database.py:6-8` — si se agranda el fondo. Entonces también `app/core/config.py` (`DatabaseSettings`, `:28`),
  `.env.example` y el `conftest.py` de la raíz (ADR-0013; lo exige `tests/test_config.py`).
- `app/api/dependencies.py:61-66` — si `UserService` recibe algo para soltar la conexión: hoy no tiene `UnitOfWork`.
- `app/services/superadmin_bootstrap.py:59` — solo si `get_password_hash` cambia de firma a `async`.

**`tests/`**
- `tests/test_user_service.py:90` y `tests/test_token_failure_paths.py:83` — construyen `UserService` a mano: cambian si cambia su constructor.
- `tests/test_user_service.py:307-355` y `tests/test_auth.py:486-534` — el login; aquí falta el caso "el bucle sigue atendiendo".
- Usan las funciones de forma síncrona y se rompen solo si pasan a `async`: `tests/test_auth.py:488,510,524,541`,
  `tests/test_email_case.py:192`, `tests/test_user_access_policy.py:1044`, `tests/test_user_service.py:307,338,349`,
  `tests/test_superadmin_bootstrap.py:71` y `tests/test_bootstrap_superadmin_command.py:106`.

**`alembic/`** — nada: no hay cambio de esquema.

## Rincones no mencionados por la fuente
1. **Una clave de más de 72 bytes responde 500, y delata la cuenta por el código.** `bcrypt` 5.0.0 (`constraints.txt:18`)
   lanza `ValueError` en vez de truncar, y ni `UserCreate.password` (`app/schemas/user.py:87`) ni `UserLogin.password`
   (`:169`) tienen máximo. Medido con 73 bytes: login con un correo que existe, **500**; con uno que no, **401**; registro,
   **500**. Es un oráculo más claro que el tiempo: igualar los tiempos no lo cierra. El backlog no lo tiene; por su forma
   encaja en `(backlog BE-99)`, pero toca la misma línea y la misma decisión de HU-02.
2. **El registro retiene su conexión también mientras sale el correo.** `create_audit_log` hace `commit()` y después
   `refresh()` (`app/repositories/audit_repository.py:41-42`), que abre otra transacción; la tarea en segundo plano
   (`app/api/routers/user.py:132`) corre antes de que `get_db` cierre. Medido: 1 conexión fuera mientras corre el correo.
   Soltar la conexión solo alrededor de `bcrypt` no lo cubre. El reenvío (`user.py:193`) tiene la misma forma
   (`save_user` refresca, `app/repositories/user_repository.py:150-154`); leído, no medido.
3. **La misma retención existe con Azure,** sin `bcrypt`: `app/services/tourist_services_service.py:109`, `:283`, `:401` y
   `:409` esperan al CDN con la sesión abierta por el guard. Son rutas de admin. Leído, no medido; fuera del ítem.
4. **En el alta por un superadmin la conexión la abre el guard** (`get_current_user` comparte la sesión), antes de entrar al
   servicio: calcular la clave antes de la consulta del servicio no la libera ahí, y en el registro sí.
5. **SEC3** (`docs/backlog.md:197`, `Sale → B-FUTURO`) ya nombra "enumeración de cuentas por tiempo en login": si la adenda
   lo resuelve aquí, esa fila cambia.
6. **El registro ya dice si un correo o una cédula existen** (`user_service.py:126-127`; declarado en ADR-0023,
   `docs/adr/0023-el-enlace-de-verificacion-se-puede-pedir-de-nuevo.md:51-52`): igualar el login no cierra la enumeración.
7. **Ningún test cubre este ítem.** La suite usa `StaticPool`, una sola conexión (`tests/conftest.py:44-46`): puede probar que
   el bucle sigue vivo, pero no el agotamiento del fondo.

## Patrones de detección (copiables)
```bash
# Causa 1: llamadores de bcrypt en la app. Hoy, user_service.py:136, :279 y :544, y superadmin_bootstrap.py:59
grep -rnE "(get_password_hash|verify_password)\(" app --include=*.py | grep -v "def "
# Causa 1: ¿sale algo del bucle? Hoy, 0 líneas
grep -rnE "to_thread|run_in_executor|run_in_threadpool" app --include=*.py
# Causa 1: usos directos de la librería. Hoy, solo app/core/security.py
grep -rnE "bcrypt\." app --include=*.py
# Causa 2: tamaño del fondo. Hoy, 0 líneas
grep -rnE "pool_size|max_overflow|pool_timeout" app --include=*.py
# Rincón 1: máximo de la clave. Hoy, los dos campos sin max_length
grep -nE -A3 "^    password: str" app/schemas/user.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `63d153f`
- `git fetch origin` sin error; `git merge-base HEAD origin/develop` es igual a `origin/develop`. Lo que la rama añade son solo documentos.
- Comando: `./venv/Scripts/python.exe scripts/check.py` (exit 0)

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
- pytest: `1954 passed, 129 warnings in 86.31s (0:01:26)`; 0 failed
- Cobertura total: 99.54% (mínimo 92.0%)
- ruff: `143 files already formatted`; `All checks passed!` (0)
- mypy: `Success: no issues found in 138 source files` (0)
- import-linter: `Contracts: 4 kept, 0 broken.` — los cuatro KEPT: capas; servicios y adaptadores sin HTTP; repositorios; modelos y schemas

## Conclusión para el planificador
- **Resolver las dos causas en el mismo ítem:** `bcrypt` fuera del bucle en los tres sitios, y la conexión libre mientras se
  calcula (o un fondo que lo aguante). Con una sola, el RNF-04 sigue a medias. Solo el hilo puede ser peor que nada bajo carga
  alta: `build/be102/medicion-salida.txt` (fuera de git; medición de la sesión Mentor, no reproducida aquí) da, con 150 logins,
  respuestas 500 por `QueuePool limit ... timeout 30.00`, y ninguna con el código como está.
- **Decisiones de David antes del plan:** fondo más grande o soltar la conexión; igualar o no el tiempo del login; y si la clave
  de más de 72 bytes (rincón 1) entra aquí o en BE-99. Para dar un número al fondo falta cuántas conexiones admite el
  PostgreSQL de Azure.
- **Riesgos:** soltar con `rollback()` expira la cuenta ya leída, y una sesión asíncrona no la recarga sola; con `commit()`
  no (`expire_on_commit=False`). ADR-0030 deja el cierre al servicio, y `UserService` no tiene `UnitOfWork`. `asyncio.to_thread`
  usa el ejecutor por defecto, de `min(32, procesadores + 4)` hilos, el mismo que resuelve los nombres de red del bucle.
- **No tocar:** el coste de `bcrypt`, los `commit()` de los repositorios existentes `(backlog A3)`, `echo=True` `(backlog A5)`
  ni las rutas de Azure (rincón 3). Un servicio no importa Starlette ni FastAPI: `run_in_threadpool` no sirve ahí.
- **Prueba:** un test puede fijar que el bucle atiende mientras se calcula una clave; el fondo se mide contra PostgreSQL, a mano.

## Adenda — decisiones de David y calibre del plan (29 dic 2026; escrita por la sesión Mentor a las 14:35)

Rige sobre la "Conclusión para el planificador" donde diga otra cosa: **lo que allí queda como decisión de David está decidido
aquí.** Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la sección A transcribe lo ya decidido. El
texto literal de cada mensaje de David está en `docs/bitacora/2026-12-29.md`.

Contraste de la sesión Mentor contra el código de `ffecba0` (de lectura): coinciden las líneas que esta verificación cita de
`app/core/security.py`, `app/services/user_service.py`, `app/db/database.py`, `app/repositories/user_repository.py`,
`app/repositories/audit_repository.py`, `app/api/routers/user.py`, `app/api/dependencies.py`, `app/schemas/user.py`,
`app/services/superadmin_bootstrap.py`, `Dockerfile` y las construcciones de `UserService` en `tests/`. **Reproducido por la
sesión contra PostgreSQL (D):** las dos causas, el tiempo que delata la cuenta, el 500 de la clave de 73 bytes y el efecto de la
conexión que queda tomada mientras sale el correo. **Sin repetir:** la compuerta, los patrones, el hueco del bucle y las líneas
del rincón 3.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **El ítem:** el login y el registro dejan de bloquear el servidor mientras calculan la clave. RNF-04: "peticiones asíncronas
   no bloqueantes" (`docs/ERS.md:356-357`). Va antes de BE-99 (David, 29 dic, 11:56).
2. **Un servicio no importa FastAPI ni Starlette** (`AGENTS.md` §3): se usa `asyncio.to_thread`, no `run_in_threadpool`.
3. **El servicio que escribe cierra su transacción con `UnitOfWork`; los seis `commit()` de los repositorios se quedan**
   (ADR-0030, puntos 2 y 5).
4. **Los mensajes de error y los códigos del login no cambian:** 401 con el mismo cuerpo para la clave errada y para el correo
   que no existe (HU-02, `docs/ERS.md:98`), y 403 para la cuenta inactiva solo después de acertar la clave.
5. **Las entradas que un DTO admite y fallan más adentro se arreglan en BE-99,** en un solo barrido "y no caso por caso"
   (David, 26 dic).

### B. Decidido por David el 29 dic (de 14:13 a 14:30)
Una decisión a la vez, cada una con su caso, sus opciones con nombre y lo medido.
1. **La conexión: "soltar antes de calcular".** Literal (14:13): "ok, pero soltar antes de calcular y supaso extra en el login,
   ese paso extra afecta el ui ux de los usuarios o no? (es decir, para el usuario es un lcic mas??) si no, decido esa". La
   sesión le respondió que no: ni un clic ni un tiempo que se note (250 ms antes, 249 después). El login lee la cuenta, devuelve
   la conexión y después calcula. La opción que no eligió, "fondo más grande": depende de cuántas conexiones admite el servidor
   de Azure, que por su nombre comparten los entornos, y con 100 logins el peor caso fue de 6,8 s contra 1,2 s.
2. **El tiempo del login: "traerlo a este ítem".** Literal (14:17): "ok, traerlo a este item". El login de un correo que no
   existe calcula igual, contra una clave de mentira, y tarda lo mismo. Es la mitad de SEC3 que hablaba del login. La opción que
   no eligió: "dejarlo en SEC3", en `B-FUTURO`.
3. **La conexión mientras sale el correo: "soltar también antes del correo".** Literal (14:30): "ok, entonces confirmo soltar
   antes del correo tambien". Vale para el registro y para el reenvío del enlace (rincón 2). Antes (14:26) preguntó si pedía una
   cola en Azure y si la fila de auditoría seguía ocurriendo: no, y sí. La opción que no eligió: "solo la clave".

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De B1: **las dos causas se arreglan juntas, y ningún commit deja el hilo sin la conexión suelta** en un mismo sitio: el hilo
   solo es peor que lo de hoy con mucha carga (D).
2. De B1: **la conexión se suelta con `commit()`, no con `rollback()`,** que expira la cuenta ya leída, y una sesión asíncrona no
   la recarga sola. `expire_on_commit=False` está en la aplicación (`app/db/database.py`) y en la suite (`tests/conftest.py`).
   `ReadSnapshot` ya cierra así una lectura (ADR-0042). Un `commit()` después de leer extraña a quien lo lee: su nombre o su
   comentario dicen que ahí se devuelve la conexión, no que se guarda algo.
3. De B1: `UserService` no tiene con qué soltarla. **Di qué recibe y por qué:** la `UnitOfWork` de ADR-0030 u otra pieza. Su
   constructor lo llaman `get_user_service` y dos sitios de la suite (`tests/test_user_service.py:90`,
   `tests/test_token_failure_paths.py:83`).
4. De B1: **en el registro, la clave se calcula antes de la primera consulta,** y después de comprobar las dos versiones: así no
   hay conexión que soltar (medido, D). Cuesta 0,25 s de procesador en un registro repetido, que hoy se rechaza antes; se declara.
   **En el alta por un superadmin** la conexión ya la abrió el guard (rincón 4): ahí hay que soltarla también.
5. De B1: **`get_password_hash` y `verify_password` siguen siendo síncronas.** Las usan así el comando del primer superadmin, que
   corre en su propio proceso y no cambia, y la suite. Dónde vive la salida al hilo, en un sitio o en cada llamador, es tuyo.
6. De B1: **el fondo de conexiones no se toca:** ni `app/db/database.py`, ni una variable nueva de `Settings`, ni una migración.
7. De B1: entre leer la cuenta y firmar el token pasa el cálculo, como hoy. Si en ese rato un admin la desactiva, el token no le
   sirve: `get_current_user` relee la cuenta en cada petición.
8. De B2: **la clave de mentira cuesta lo mismo que una de verdad,** y un test lo comprueba: si un día cambia el costo de `bcrypt`
   en `get_password_hash`, el test cae. No es un secreto. **Nunca deja entrar a nadie:** sin cuenta, el login falla aunque la
   comparación diera verdadero, y un test lo fija. Una cuenta en la papelera cuenta como una que no existe, igual que hoy.
9. De B2: **un correo inventado pasa a costar 0,25 s de procesador,** como cualquier intento. Se declara: la API no tiene límite
   de peticiones (`B-FUTURO`).
10. De B2: **la enumeración no queda cerrada del todo:** el registro sigue diciendo que un correo o una cédula ya existen
    (rincón 6; declarado en ADR-0023). Se declara otra vez.
11. De B3: **en el registro y en el reenvío, la conexión se suelta después de la última escritura.** La cuenta y su fila de
    auditoría quedan guardadas como hoy, y el correo sale como hoy, en segundo plano: sin cola y sin servicio nuevo. Lo que el
    router lee después (la cuenta y sus campos) ya está cargado.
12. De A5: **la clave de más de 72 bytes va a BE-99** (rincón 1). Con B2 deja de delatar la cuenta: hoy da 500 si el correo existe
    y 401 si no; con el arreglo, 500 en los dos (medido). El ADR lo declara; no escribas un test que fije ese 500.
13. **Nada cambia para el cliente:** ni rutas, ni códigos, ni cuerpos. Ningún commit lleva `!` (ADR-0025).
14. **El ítem trae ADR, el 0045** (`AGENTS.md` §7: un patrón nuevo, calcular fuera del bucle y soltar antes, y costos que se
    aceptan a sabiendas).
15. **Fuera del ítem:** las rutas de imágenes que retienen su conexión mientras esperan a Azure (rincón 3), que van en los
    residuales; `echo=True`; el costo de `bcrypt`; y el número de procesos del servidor.

### D. Medido por la sesión Mentor antes de escribir B y C (reglas de David del 17 dic; la fila pide medir antes de la adenda; avisada a David antes de empezar)
Un `uvicorn` de un proceso, con `uvloop`, atado a un procesador; el cliente y un PostgreSQL 16.16, en otro. Código de `ffecba0`,
CPython 3.14.6, versiones de `constraints.txt`, `bcrypt` con su costo de hoy (0,25 s por clave), y ningún paquete en la base.
Llegan N peticiones a la vez y, hasta que terminan, un `GET /servicios/` cada 50 ms. Los tiempos comparan, no predicen los de Azure.

**Logins.** Lo que tarda el catálogo, mediana / peor, en ms:

| Variante | 30 | 100 | 150 |
|---|---|---|---|
| Como está | 3839 / 7150 | 13554 / 25025 | 14748 / 37343 |
| Solo el hilo | 2201 / 6944 | 11709 / 25462 | 20 logins y 75 catálogos con 500 (`QueuePool limit … timeout 30.00`), y 50 conexiones cortadas |
| Hilo y fondo de 80 | 29 / 424 | 63 / 6785 | sin medir |
| Hilo y soltar antes | 15 / 258 | 32 / 1247 | 33 / 4449 |
| Lo anterior y la clave de mentira | 20 / 382 | 29 / 1437 | sin medir |

- **El login no va más rápido:** con 30 a la vez, el último sale a los 7,3 s como está y a los 7,8 s con el arreglo; con 100, a los
  25 y a los 28 s. Es procesador: 0,25 s por clave. Lo que mejora es que los demás no esperan. El ADR lo declara.
- **Correos que no existen,** con el arreglo: 30 a la vez, 28 / 303 ms; 100, 27 / 1667 ms. Ningún 500.
- **Con el bucle de `asyncio`** en lugar de `uvloop`: 22 / 297 ms con 30, y 21 / 2858 ms con 100. El ejecutor de hilos por defecto
  basta en los dos: no hace falta uno propio.

**Registros** (30 a la vez, correo instantáneo): como está, 4171 / 8285 ms; hilo con la clave después de consultar, 1141 / 5152,
791 / 4687 y 945 / 4346 en tres corridas; hilo con la clave antes de consultar, 314 / 1015, 29 / 303 y 30 / 501.

**Registros con la clave antes de consultar y un correo simulado:**

| A la vez | Correo de 2 s, como hoy | Correo de 6 s, como hoy | Correo de 6 s, soltando antes |
|---|---|---|---|
| 30 | 18 / 289 | 1169 / 4589 | 23 / 230 |
| 60 | 21 / 273 | 2838 / 13750 | 21 / 372 |

Nadie ha medido cuánto tarda el correo real. Con la conexión soltada antes, 60 registros a la vez dejaron 60 cuentas y 60 filas de
auditoría, sin que faltara ninguna.

**Un login solo,** mediana de 20: como está, 250 ms si el correo existe y 3 ms si no; con el arreglo, 249 y 252. **Una clave de 73
bytes,** o de 37 eñes: como está, 500 si existe y 401 si no; con el arreglo, 500 en los dos.

Los programas y la salida están en `build/be102/` (`medicion-*.py`, `medicion-salida.txt`), fuera de git. No medido: el alta por un
superadmin, el reenvío del enlace, y más de un proceso.

### E. Calibre: chico, con una ronda al final (reglas de David del 17 y del 24 dic; propuesto por la sesión Mentor, y David lo confirma al lanzar el planificador)
Sin migración, sin dinero y sin cambio de contrato. Toca concurrencia, y ya está medida en D. Para el planificador:
- **Plan de una página y las fases justas,** de 5 archivos como mucho; se esperan tres: el login (hilo, soltar y clave de mentira);
  las dos altas y el correo (con el reenvío); y los documentos. Sin parches dictados, sin Anexos, sin mutantes y sin mediciones en
  copia. Lo que David deba decidir va en una línea del "Resumen para aprobación".
- **Los nombres son tuyos.**
- **Tests RED primero,** por caso. En los tres sitios: el bucle sigue atendiendo mientras se calcula la clave, sin depender de
  cuánto tarda la máquina. En el login: la sesión no tiene transacción abierta cuando empieza el cálculo; el correo que no existe
  pasa por el mismo cálculo, y la respuesta es la misma, código y cuerpo; sin cuenta no entra nadie aunque la comparación diera
  verdadero; la clave de mentira cuesta lo que una de verdad; la cuenta inactiva sigue en 403 solo con la clave correcta; y un
  login correcto devuelve un token que sirve. En las altas: tampoco hay transacción abierta al calcular, también en la del
  superadmin, donde la abrió el guard; un registro repetido sigue en 400 y no deja fila; y una versión vencida se rechaza sin
  calcular ninguna clave. En el correo: cuando corre la tarea en segundo plano, la sesión no tiene transacción, en el registro y en
  el reenvío; y la cuenta y su fila de auditoría están guardadas.
- **La suite no ve el fondo agotarse** (una sola conexión, rincón 7): lo prueba la ronda.
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. El guion lo escribe la sesión Mentor, y David lo
  corre con un comando contra su PostgreSQL local. El plan dice qué tiene que mostrar: el catálogo mientras llegan logins y
  registros a la vez, sin ningún 500; cuántas conexiones están tomadas mientras se calculan claves; el tiempo de un correo que
  existe y de uno que no; y cada registro con su fila de auditoría. **Esta ronda escribe** cuentas de prueba en su base y las
  retira al final con sus filas; el correo es un doble y no sale ninguno.
- **La cobertura no baja** de 99,54 % **y los tests no bajan** de 1954.
- **Documentos:** **ADR-0045,** con su texto **literal** en el plan: qué decide (B1 a B3 y C1 a C12); su relación con ADR-0030 (di si
  lo complementa: aquí se cierra una transacción que solo leyó), con ADR-0042 (el precedente de cerrar una lectura con `commit()`) y
  con ADR-0023 (lo que el registro y el reenvío siguen dejando ver); lo que declara (el login no va más rápido; un correo inventado
  cuesta lo mismo que uno real; el registro sigue diciendo qué correos existen; la clave de más de 72 bytes; y un correo que se
  pierde si el servidor se reinicia, como hoy); y sus alternativas ("fondo más grande"; "solo el hilo"; más procesos del servidor;
  bajar el costo de `bcrypt`; "solo la clave"; y una cola para el correo), diciendo cuáles se midieron. Las líneas de los README
  que lo necesiten, si hay alguna. Y, como residual, el texto para `AGENTS.md` §3, que David lee y coloca la sesión Mentor.
- **Al cliente no se le pide nada:** dilo en una línea.
- **Residuales:** la clave de más de 72 bytes, a BE-99; y la conexión retenida en las rutas de imágenes (rincón 3), sin medir.

### F. Lo que dicen las fuentes (leídas por la sesión Mentor el 29 dic, por una herramienta que las resume; para el ADR)
- **OWASP, Authentication Cheat Sheet** (`https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html`): un login
  que responde antes cuando el usuario no existe deja saber qué usuarios existen; propone hacer el mismo cálculo en los dos casos.
- **SQLAlchemy 2.0, Session Basics** (`https://docs.sqlalchemy.org/en/20/orm/session_basics.html`): la conexión queda tomada hasta que
  termina la transacción, y `commit()`, `rollback()` y `close()` la devuelven al fondo; aconseja transacciones cortas.
- **Microsoft, límites de Azure Database for PostgreSQL flexible server**
  (`https://learn.microsoft.com/azure/postgresql/flexible-server/concepts-limits`): el tamaño B1ms admite 35 conexiones de usuario, y
  desaconseja subir el tope por encima del que trae. **No se sabe qué tamaño tiene el servidor del proyecto.**
- **No se buscó** la documentación de `asyncio.to_thread` ni la de `bcrypt` sobre hilos: que el bucle queda libre está medido (D).
