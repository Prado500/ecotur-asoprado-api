# PLAN — BE-82: Una tarea programada vence las reservas sin pagar cada 10 minutos

> Fuente: `docs/deuda/BE-82/verificacion.md` (confirmada; **rigen su adenda y su Adenda 2 del 15 dic** donde difieran de
> la conclusión), leída del árbol de trabajo: la Adenda 2 no estaba commiteada. Base medida: HEAD **`142737c`** de
> `item/be-82`.
> **Estado: aprobado por David el 16 dic 2026 (E1, al final):** P1 a P6 en la opción recomendada, la de los Anexos, y el
> job de cada entorno lo crea un operador. Ningún Anexo, cifra ni comando cambia. `<fecha>` es `16 dic 2026` (E1, nota 3).
> **Context7 no conectó** (`CONNECT_TIMEOUT`): ninguna API se contrastó con Context7; lo que el plan usa se midió en
> sondas y en la suite, sobre las copias.
> ADR: **ADR-0032** (Anexo A), que supersede parcialmente a ADR-0002 y a ADR-0028 (B7).

## Qué medí y qué no

Cada dato lleva su origen: **medido** (lo corrí yo), **leído** (verificación, bitácora o código) o **deducido**.

**Dónde.** Copias `git archive HEAD` en
`C:\Users\dalde\AppData\Local\Temp\claude\3d697dd508bd54e7\9307134c-2f25-4e35-9c9b-796a626ab223\scratchpad\be82`: una por
estado (`s0` limpia; `stA` … `stD`, en las que no se corrió nada), una por corrida, una por mutante (`m-…`) y una por
alternativa (`alt-…`). Nada sobre el árbol. Intérprete: `venv\Scripts\python.exe` del repositorio por ruta, cwd = la copia
(CPython 3.14.3, SQLAlchemy 2.0.48, Pydantic 2.12.5, asyncpg 0.31.0). Una corrida a la vez, cada una con su `timeout`.
**Comprobado antes de medir:** un test desechable que falla con `app.__file__` imprime
`…\scratchpad\be82\probe\app\__init__.py` y `sqlite+aiosqlite:///:memory:`; ninguna copia tiene `.env`. Las sondas
que arrancan el comando llevan `PYTHONPATH` = la copia y el entorno de pruebas del `conftest.py` raíz. **Ninguna corrida
llegó a una base que no fuera SQLite en el scratchpad**; dos de los fallos de la sonda C5 apuntan a `127.0.0.1:1`, un
puerto que la sonda comprobó cerrado, para ver el error de conexión.

**Estado final contra la línea base** (B4 y B6 de la adenda; la línea base es la de `verificacion.md`, líneas 174 a 184,
repetida aquí sobre `142737c`, con las mismas cifras):

| | Línea base | Estado final (D) | |
|---|---|---|---|
| Formato (`ruff format --check`) | 95 archivos, 0 por formatear | 99, 0 por formatear | +4: dos de `app/`, dos de `tests/` |
| ruff | 0 errores | 0 errores | igual |
| mypy | 0 errores en 90 archivos | 0 errores en 94 | +4, los mismos |
| Contratos (import-linter) | 4 kept, 0 broken (65 archivos, 209 dependencias) | 4 kept, 0 broken (67 y 224) | igual |
| `check_docs` | coherente | coherente | igual |
| Tests | 1234 passed, 0 failed, 60 avisos | 1247 passed, 0 failed, 60 avisos | +13: 6 en B, 7 en C |
| Cobertura | 99,13 % (1592 sentencias, 10 sin cubrir; 248 ramas, 6 parciales) | 99,15 % (1626, 10; 250, 6) | sube |
| `app\db\database.py` sin cubrir | 31-35 | 31-35 | igual |
| `app\main.py` | 88 | 88 | igual |
| `app\repositories\user_repository.py` | 95 | 95 | igual |
| `app\schemas\user.py` | 112, 126 | 112, 126 | igual |
| `app\services\tourist_services_service.py` | 76, 352 | 76, 352 | igual |

**Ninguna cifra baja.** La cobertura por fase es 99,13 % en A (sin código), 99,14 % en B, 99,15 % en C y en D. Los módulos nuevos y los tocados quedan cubiertos enteros.

| Corrida | Comando | Resultado literal |
|---|---|---|
| Línea base (`s0`) | `scripts/check.py` | exit 0 · `95 files already formatted` · mypy `90 source files` · `Analyzed 65 files, 209 dependencies.` · `4 kept, 0 broken` · `1234 passed, 60 warnings` · `TOTAL 1592 10 248 6 99.13%` |
| A | `scripts/check.py --no-tests` | exit 0 · las cifras de la línea base · `Documentación coherente` |
| B RED (solo sus tests) | `pytest -q` | `Interrupted: 1 error during collection`; con `--continue-on-collection-errors`, `1234 passed, 60 warnings, 1 error` |
| B GREEN | `scripts/check.py` | exit 0 · `97 files already formatted` · mypy `92 source files` · `Analyzed 66 files, 215 dependencies.` · `4 kept` · `1240 passed, 60 warnings` · `TOTAL 1604 10 248 6 99.14%` |
| C RED (solo sus tests) | `pytest -q` | `Interrupted: 1 error during collection`; con `--continue-on-collection-errors`, `1240 passed, 60 warnings, 1 error` |
| C GREEN | `scripts/check.py` | exit 0 · `99 files already formatted` · mypy `94 source files` · `Analyzed 67 files, 224 dependencies.` · `4 kept` · `1247 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` |
| **D = estado final** | `scripts/check.py` | exit 0 · las mismas cifras que C · `Documentación coherente` · `Compuerta superada.` |
| Anexos aplicados | `git apply` A → D sobre una copia limpia y `scripts/check.py` | los cuatro, extraídos de este `plan.md`, son idénticos a los generados, se aplican sin error y dejan la copia igual a `stD` (`diff -r` vacío). Compuerta, con el borrador de este plan y el `progress.json` dentro: exit 0 · `99 files already formatted` · mypy `94 source files` · `4 kept` · `Documentación coherente` · `1247 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` · `Compuerta superada.` |
| Alternativas de P1 | `pytest -q` | (b) `1 failed, 1246 passed` · (c) `1247 passed` · (d) `1247 passed` |
| Verificación final | comandos 1 a 13, sobre `stD` y `s0` | los valores que se dan allí |

**Mutantes** (`pytest -q` completo, cada uno en su copia, sobre el estado de su fase):

| Mutante | Qué cambia | Resultado |
|---|---|---|
| MB1 | lo compartido confirma | `2 failed, 1238 passed, 60 warnings` |
| MB2 | la tarea no confirma | `2 failed, 1238 passed, 60 warnings` |
| MB3 | otro autor en la fila de auditoría | `5 failed, 1235 passed, 60 warnings` |
| MB4 | `old` y `new` al revés | `5 failed, 1235 passed, 60 warnings` |
| MB5 | la tarea lee otro reloj | `3 failed, 1237 passed, 60 warnings` |
| MB6 | la creación ya no barre | `4 failed, 1236 passed, 60 warnings` |
| MB7 | la creación confirma el barrido aparte (ADR-0030, alternativa 4) | `1 failed, 1239 passed, 60 warnings` |
| MB8 | solo audita la primera vencida | `2 failed, 1238 passed, 60 warnings` |
| MB9 | la cuenta nunca pasa de 1 | `1 failed, 1239 passed, 60 warnings` |
| MC1 | motor con `echo=True` | `2 failed, 1245 passed, 60 warnings` |
| MC2 | el comando construye `Settings` | `1 failed, 1246 passed, 60 warnings` |
| MC3 | sale con 1 si no había nada | `2 failed, 1245 passed, 60 warnings` |
| MC4 | se traga los errores y sale con 0 | `1 failed, 1246 passed, 60 warnings` |
| MC5 | no imprime nada | `3 failed, 1244 passed, 60 warnings` |
| MC6 | `main()` sin `sys.exit` | `1 failed, 1246 passed, 60 warnings` |
| MC7 | el nombre de consola apunta a otra función | `1 failed, 1246 passed, 60 warnings` |
| MC8 | no cierra el motor | `1247 passed, 60 warnings` — **vivo** |

**MC8 sobrevive, y se declara:** sin `engine.dispose()` el proceso termina igual y cierra la conexión al salir; ningún test
puede verlo en SQLite. Se queda en el código porque es la forma del comando del superadmin y cierra la conexión con
PostgreSQL en orden.

**Sondas:**

| Sonda | Resultado |
|---|---|
| C4: cuatro formas de arrancar el comando (`probe_c4.py`; un venv nuevo del scratchpad con la copia instalada por `pip install --no-deps -e`) | `expire-reservations`, `python -m app.cli.expire_reservations`, `python -mapp.cli.expire_reservations` y `python app/cli/expire_reservations.py`: las cuatro, exit 0 y `Reservas vencidas: 2` |
| C4: `argparse` de la biblioteca estándar con `nargs="*"`, como sustituto de la CLI de Azure | `--args -c "print(1)"` deja `-c print(1)` sin reconocer, lo mismo que le dijo la CLI a David; `-m app.cli…`, igual. `--args=-mapp.cli…`, `--args app/cli/…` y `--command expire-reservations` se leen bien. Que la CLI de Azure use ese analizador está **deducido** de que el error coincide |
| C5: el comando ante siete fallos (`probe_c5.py`, con una clave centinela en la URL) | los siete: exit 1 y salida estándar vacía; la clave no aparece en ninguna salida. **Con la URL vacía, ausente o mal formada, el error salta al importar** (`app/db/database.py` crea el motor de la app en el `import`), antes de entrar en `main`. Con `sslmode=` en la URL: `TypeError: connect() got an unexpected keyword argument 'sslmode'` |
| C7: dos procesos del comando a la vez contra un archivo SQLite con 20 vencidas (`probe_c7.py`, 5 rondas) | en las cinco, uno dijo 20 y el otro 0, los dos con exit 0, y quedaron 20 filas de auditoría para 20 reservas |
| C8: coste del barrido (`probe_c8.py`; SQLite en archivo, 100 000 reservas, 200 `pending`, 100 vencidas, 30 corridas) | sin índice nuevo, mediana 1,70 ms, y el plan es `SCAN reservations USING INDEX uq_reservation_one_pending_per_user`; con un índice parcial sobre `expires_at`, 1,74 ms; con uno sobre `(status, expires_at)`, 1,72 ms |
| Bloques de `cmd` de PG1 y PG2 que no piden PostgreSQL (`probe_cmd.py`, SQLite) | el comando y `echo %ERRORLEVEL%` dan 1 y 0, y luego 0 y 0; `start "" /b cmd /c "… > %TEMP%\be82-tarea.txt 2>&1"` deja su línea en el archivo. Las líneas de `curl` con `%U%`, `%A1%`, `%H%` y `%J%`, también con `start`, llegan a un servidor local de prueba con su token y su JSON correctos (`probe_cmd2.py`) |

**No medido, y por qué:** (1) **Nada de Azure:** lo probado es lo de la sección D de la adenda; siguen sin probar el
disparo `Schedule` y su cron, un job con `--command` y sin `--args`, `expire-reservations` dentro de la imagen, `az
containerapp job execution list` (de memoria) y si cada corrida vuelve a bajar la etiqueta `develop` cuando el CD publica
otra imagen. (2) **Nada contra PostgreSQL:** la carrera y la comparación de horas las prueban los pasos PG1 y PG2 de
David; sus bloques de `docker`, `psql` y `uvicorn` no se corrieron, y los de `curl`, solo contra un servidor de prueba. (3) No construí la imagen de Docker: que
`pip install -e .[test]` (`Dockerfile:11`) deja `expire-reservations` en el `PATH` está deducido de la sonda C4 y de que David corrió `alembic` y
`pip`, dos comandos de consola, en esa imagen. (4) Los comandos con `git` de la Verificación final (las copias no tienen
`.git`). (5) La sustitución de `<fecha>` de la fase A. (6) La opción (b) de P2 (nadie ha creado un job así) y las de P6,
que son de documento.

## Resumen para aprobación

Cuatro fases, sin migración. (A) **ADR-0032**: hay tarea programada; supersede solo las frases de ADR-0002 y ADR-0028 que
decían lo contrario. (B) El bucle que hoy vence y audita dentro de `create_reservation` pasa a
`app/services/reservation_expiry.py`: `stage_expiries`, que no confirma y usan la creación y la tarea, y
`expire_overdue_reservations`, que confirma y es lo que corre la tarea. (C) El comando `expire-reservations`
(`app/cli/expire_reservations.py`): solo necesita `DATABASE_URL`, dice cuántas reservas venció y sale con 0, o con 1 si
falla. (D) Los README: cómo se crea el job en Azure y cómo se mira.
Medido: 1234 → 1247 tests, 99,13 % → 99,15 % de cobertura, ninguna cifra baja; 17 mutantes, 16 muertos y 1 vivo declarado.
**Riesgo principal:** nadie ha corrido un job de tipo `Schedule` (lo prueba tu paso de Azure, después del merge), y que la
tarea y una creación coincidan sin duplicar la auditoría solo lo puede probar PostgreSQL (paso PG2, que fuerza el choque).
**No se toca:** la definición de reserva viva, los lectores, la respuesta de `POST /reservas/`, el esquema, `Settings`, el CD
ni el cliente. **Te toca decidir P1 a P6**; la de más peso es P1 (dónde vive el bucle).

## Objetivo y decisiones bloqueadas

Que una reserva sin pagar quede marcada `expired`, con su fila de auditoría, sin esperar a que alguien cree otra.

Decidido por David; no se reabre:

1. **A1 a A4:** la tarea ejecuta el mismo barrido que la creación, con su fila de autor `system`. No cambia cómo leen los
   lectores (ADR-0028, punto 7) ni quita el barrido de la creación.
2. **B1 a B3:** un Azure Container Apps Job de tipo Schedule, cada 10 minutos (`*/10 * * * *`, configuración del job),
   primero en `develop`; `staging` y `main`, cuando reciban la migración de reservas.
3. **B4 y B6:** el estado final se compara con la línea base; ni los tests ni la cobertura (99,13 %) bajan en ninguna fase.
4. **B5:** vigilancia mínima: código distinto de 0 si falla, historial del job y la consulta de las `pending` vencidas.
5. **B7 y B8:** ADR-0032 supersede parcialmente a ADR-0002 y a ADR-0028; el comando vive en `app/cli/`. No encontré
   ninguna razón de peso para otro sitio.
6. **Adenda 2:** lo compartido vence y prepara la auditoría, pero no confirma: confirma quien lo llama. El job recibe solo
   `DATABASE_URL`.

## Propuestas

### P1 — Dónde vive el bucle compartido y qué necesita el comando para construirse (C2 y C3)
- **Caso:** hoy el bucle está en línea en `create_reservation` (`app/services/reservation_service.py:162-169`), y el
  constructor de `ReservationService` pide `Settings` entera (`:87-99`).
- **(a) Recomendada — una pieza aparte,** `app/services/reservation_expiry.py`, con dos funciones: `stage_expiries` (vence
  y prepara la auditoría, sin confirmar) y `expire_overdue_reservations` (la llama y confirma con `UnitOfWork`). El comando
  arma solo lo que usa: dos repositorios, la auditoría y la unidad de trabajo, como hace el del superadmin. *Medida:*
  `1247 passed`; 5 archivos de `app/`, +145 −22.
- **(b) Un método de `ReservationService`, sin tocar su constructor.** *Medida:* `1 failed, 1246 passed`. Falla
  `test_the_job_needs_the_database_url_alone_and_prints_one_line`: el comando tiene que construir `Settings` y, sin los
  secretos de la web, sale con 1. Incumple tu condición 2.
- **(c) Un método de `ReservationService`, con una clase `ReservationSettings` más pequeña** de la que hereda `Settings`. Es
  la alternativa más fuerte: cumple las dos condiciones. *Medida:* `1247 passed`; 5 archivos, +116 −31. A cambio toca
  `app/core/config.py` y el constructor de un servicio que funciona, y el comando arma un `ServiceRepository` y unos ajustes
  que no usa.
- **(d) Como (a), pero confirma el comando** en vez de una función de servicio. *Medida:* `1247 passed`. Un adaptador
  cerraría la transacción, que es lo que ADR-0030 (punto 2 y alternativa 3) no quiso para el router.
- **Por qué (a):** es el único reparto en el que nadie recibe lo que no usa, y `Settings` no se mueve. **Si eliges otra,**
  cambian B y C, y los puntos 5 y 6 de ADR-0032.

### P2 — Cómo se invoca el comando en el job (C4)
- **Caso:** la CLI de Azure rechazó un argumento que empieza por guion, y `python -m` lleva uno.
- **(a) Recomendada — un nombre de consola,** `expire-reservations`, en `[project.scripts]` de `pyproject.toml`. El job se
  crea con `--command expire-reservations`, sin guiones, y en la imagen es la misma clase de ejecutable que el `alembic` que
  ya corriste. `python -m app.cli.expire_reservations` sigue funcionando. *Medida:* sonda C4 y un test que resuelve el
  nombre declarado. **Límite:** en tu Windows el `.exe` solo aparece si repites `pip install -e .`, y Smart App Control
  puede bloquearlo (AF-12; en mi venv de prueba no lo bloqueó). En local se usa `python -m`, así que no hace falta.
- **(b) `python -m`, y crear el job por el portal o con `--yaml`:** el comando arranca (sonda C4); crear un job así, *no
  medido,* y nadie lo ha probado.
- **(c) La ruta del archivo,** `--command python --args app/cli/expire_reservations.py`: la alternativa más fuerte. *Medida:*
  funciona, y no toca `pyproject.toml`. Depende del directorio de trabajo de la imagen y pone `app/cli/` a la cabeza de la
  ruta de importación: un módulo futuro que se llame como otro lo taparía.
- **(d) `--args=-mapp.cli.expire_reservations`,** todo pegado: *medida* en Python y en `argparse`, no en la CLI de Azure.
  Funciona por un detalle del analizador que nadie recordará al leerlo.
- **Si eliges (b), (c) o (d):** la fase C pierde `pyproject.toml` y un test, y cambian el README y el punto 7 de ADR-0032.

### P3 — Qué imprime, con qué código sale y qué hace con los errores (C5)
- **(a) Recomendada — una línea con la cuenta** (`Reservas vencidas: 2`) y código 0, también con 0 vencidas. Un fallo no se
  captura: Python escribe el error completo en la salida de errores y sale con 1. *Medida:* sonda C5 y cinco tests; la
  clave de la base no sale en ninguno de los siete fallos.
- **(b) Capturar todo e imprimir una línea corta,** como hace el comando del superadmin con sus variables. *Deducida de C5:*
  los fallos de `DATABASE_URL` saltan al importar, antes de `main`, así que el `except` no los vería, y en los demás
  borraría lo único que sirve para diagnosticar cuando se corre a mano. El comando del superadmin captura porque sus
  errores de validación tocan una contraseña; este no recibe ninguna.

### P4 — La carrera entre la tarea y una creación (C7)
- **En la suite:** las dos seguidas, en los dos órdenes, dejan una sola fila de `system`; y una segunda corrida del comando
  no audita nada. **Límite:** SQLite no deja escribir a dos a la vez, así que ningún test de la suite prueba la carrera.
- **(a) Recomendada — que PG2 fuerce el choque:** una tercera sesión bloquea la reserva vencida durante 45 segundos; mientras
  tanto se lanzan el comando y una creación, y `pg_stat_activity` muestra a los dos esperando. Así consta que se solaparon,
  que es lo que faltó en BE-70 (`docs/CONTEXT.md` §6, 12 dic).
- **(b) Lanzarlos juntos sin bloqueo,** como en BE-70: más corto, pero no dice si coincidieron.
- **(c) Dos procesos contra un archivo SQLite, en la suite:** *medido* (sonda C7): pasa siempre, porque SQLite pone a los dos en fila; no diría nada de PostgreSQL, así que no entra.

### P5 — Un índice para el barrido (C8)
- **(a) Recomendada — ninguno.** *Medida* (sonda C8): el barrido ya usa un índice, el parcial que creó BE-70 para la regla de
  una sin pagar por turista, que solo contiene las `pending`. Corrige el rincón 6 de la verificación ("ningún índice sirve
  al `WHERE` del barrido"). En PostgreSQL está **deducido**; PG1 trae un `EXPLAIN` informativo.
- **(b) Un índice parcial sobre `expires_at`:** *medido,* 1,74 ms frente a 1,70 ms: no gana nada y pide una migración. Esa
  opción añadiría una fase con modelo, migración y tests de esquema.

### P6 — Dónde se documenta el job, quién lo crea, y sus reintentos y su tiempo máximo (C9)
- **(a) Recomendada — los comandos en los dos README; en el docstring del módulo, qué hace, cómo se corre y con qué código
  sale, y una remisión al README.** Los comandos quedan en un solo sitio (en dos idiomas, como todo el README). Cero
  reintentos y 300 segundos, los dos valores que ya probaste: 300 segundos son menos que los 10 minutos, así que dos corridas
  no se pisan, y la siguiente corrida es el reintento.
- **(b) Todo en el docstring,** como el comando del superadmin: lejos de quien opera, y con los comandos de `az` dentro de un módulo de Python.
- **(c) Un reintento:** si el primero falla por algo pasajero, gana 10 minutos; a cambio, una corrida que no llega a la base
  gasta el doble.
- **(d) 120 segundos en vez de 300:** acota el gasto si una corrida se cuelga. Calculado: un entorno con todas sus corridas
  colgadas hasta el tope gasta el 180 % de la franja gratuita con 300 segundos y el 72 % con 120. Lo probable es que no
  llegue: una base que no contesta corta a los 60 segundos (el valor por defecto de asyncpg 0.31.0, leído en su código).
- **Lo que confirmas al aprobar P6:** que crear el job de un entorno es un paso de operador y no del CD. Es la lectura de la
  sesión Mentor en B3, que no habías confirmado. Está en ADR-0032, punto 4.

## Análisis del redactor

1. **Orden:** A no depende de nada. C depende de B. D, de C (documenta el comando). Ninguna fase deja algo a medias: tras B,
   la creación hace lo mismo que hoy y nadie llama todavía a `expire_overdue_reservations`.
2. **B no cambia el comportamiento de la creación.** Lo congelan los tests de `tests/test_reservation_service.py` (el
   vencimiento de la propia, el de todas las de la plataforma, y que un fallo de auditoría no guarda nada), que pasan sin
   tocarlos; MB6 y MB7 los hacen caer.
3. **La transacción:** la creación sigue teniendo un solo `commit()`. La tarea tiene el suyo: si no se puede escribir la
   auditoría, tampoco queda el vencimiento (un test en B y otro en C, con la tabla `audit_logs` borrada).
4. **El comando usa `DatabaseSettings()`** y no `get_database_settings()`, que guarda en caché la primera URL: en un proceso
   real dan lo mismo, y es lo que ya hace el comando del superadmin con su clase.
5. **Tests del comando:** escriben en un archivo SQLite propio, porque el comando abre su motor. El módulo redefine
   `db_session` sobre ese archivo, y las fábricas de `tests/conftest.py` sirven sin copiarlas. Tres tests lo corren como
   proceso hijo: es la única forma de ver un `import` que construya `Settings`, el eco de las sentencias y el código de
   salida de un fallo. `_create_schema` (5 líneas) queda repetida en dos módulos (R4).
6. **Cuatro docstrings del repositorio** decían que solo una petición marca los vencimientos; B los pone al día.
7. **Riesgos:** (a) el disparo `Schedule` y el comando dentro de la imagen no están probados en Azure; si fallan, el código
   no cambia, cambian el README y el job. (b) La `DATABASE_URL` de un entorno puede llevar `sslmode=`, que asyncpg rechaza
   (sonda C5); el CD lo reemplaza antes de migrar (`cd-pipeline.yml`, `FIXED_URL`) y el job no: el paso de Azure lo
   comprueba. (c) Un bloqueo mutuo entre la tarea y una creación, con varias vencidas a la vez, es posible en teoría, como ya
   lo era entre dos creaciones: PostgreSQL cancela una de las dos y nada queda a medias. (d) La imagen del job es una
   etiqueta que cambia: no sé si cada corrida la vuelve a bajar.
8. **Qué NO se toca:** `expire_overdue`, `_holds_its_date`, los lectores, `Settings`, `.env.example` (no hay variable nueva),
   `Dockerfile`, los pipelines, `docker-compose.yml`, `alembic/` y `app/models/`.

## Regla de alcance

**Sí:** los 13 archivos de las fases. **No:** alertas y registros del job; pausarlo; los jobs de `staging` y `main`; índices
(BE-86); `.dockerignore` (BE-43); el número de versión (ADR-0025); AGENTS, CONTEXT, PLAN y backlog (los edita David o la
sesión de cierre). Lo que aparezca fuera va a Residuales.

## Fases

Cómo se aplica un Anexo: se copia el bloque entre `~~~~diff` y `~~~~` a un archivo fuera del repositorio, sin esas dos
líneas, y desde la raíz se aplica con `git -c core.autocrlf=false apply`. En B y C, primero con `--include="tests/*"` (RED) y
luego con `--exclude="tests/*"` (GREEN). La compuerta: `./venv/Scripts/python.exe scripts/check.py`.

**Autoverificación:** ninguna fase pasa de cuatro archivos ni de un dominio; A es la más pequeña y no lleva código.

### Fase A — ADR-0032 y las líneas de estado de ADR-0002 y ADR-0028 (la más pequeña)
- **Archivos (3):** `docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md` (nuevo),
  `docs/adr/0002-modelo-de-reservas.md`,
  `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md`.
- **Cambios exactos:** Anexo A, y `<fecha>` (una vez en cada archivo) por la fecha de aprobación de la línea **Estado**. En los
  dos ADR aceptados cambia solo su línea de estado.
- **Tests (RED primero):** no aplica (documentación). Comprobación: `scripts/check.py --no-tests` en verde y
  `grep -c "<fecha>" docs/adr/0032-*.md docs/adr/0002-*.md docs/adr/0028-*.md` → `0`, `0` y `0`.
- **Criterio de aceptación:** los tres archivos son los del Anexo A con la fecha; nada más cambia.
- **Fuera de alcance:** ADR-0015 y ADR-0031 (no cambian), AGENTS.md (R1), CONTEXT y backlog.
- **Commit:**
  ```
  docs(adr): add ADR-0032 on the scheduled expiry of unpaid reservations

  A pending reservation whose payment window ended kept saying pending in
  the table, with no audit row, until somebody booked again. David decided
  on a scheduled task (BE-82): an Azure Container Apps job that runs the
  same sweep every 10 minutes, first in develop.

  ADR-0002 says there is no scheduler and ADR-0028 that there is no
  scheduled task. Inverting a sentence is a new ADR, not an addendum
  (ADR-0009, point 3), so ADR-0032 supersedes those sentences and nothing
  else: every reader still decides by the clock, and each booking still
  sweeps in its own transaction. The status lines of both name it.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — El barrido, en una pieza que comparten la creación y la tarea
- **Archivos (4):** `app/services/reservation_expiry.py` (nuevo), `app/services/reservation_service.py`,
  `app/repositories/reservation_repository.py` (solo docstrings), `tests/test_reservation_expiry.py` (nuevo).
- **Cambios exactos:** Anexo B. `stage_expiries(reservation_repo, audit_service, now) -> int` (el bucle de hoy, sin
  confirmar); `expire_overdue_reservations(reservation_repo, audit_service, unit_of_work) -> int` (lo llama con el reloj de
  las reglas y confirma); `create_reservation` llama a la primera en el mismo punto; `_expired_change` desaparece.
- **Tests (RED primero):** 6. Cada vencida queda con su fila, también la que vence justo ahora, y la pagable no se toca; lo
  compartido no confirma (un `rollback()` lo deshace todo); sin vencidas no escribe nada; con la auditoría rota no queda
  ningún vencimiento; la tarea y una creación, en los dos órdenes, auditan una sola vez. Esperado: `Interrupted: 1 error during collection` (`ModuleNotFoundError`); con `--continue-on-collection-errors`, `1234 passed, 60 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1240 passed, 60 warnings`, 99,14 %, 97 archivos, mypy 92; MB1 a MB9 muertos; `tests/test_reservation_service.py` y
  `tests/test_reservation_repository.py` sin cambios.
- **Fuera de alcance:** quién llama a la tarea (C); `expire_overdue`.
- **Commit:**
  ```
  feat(services): share the sweep of unpaid reservations

  Expiring the overdue reservations and auditing each one lived inline in
  create_reservation, so a scheduled task (ADR-0032) would have had to copy
  it, or build ReservationService with settings it does not use.

  - app/services/reservation_expiry.py: stage_expiries marks and audits
    and never commits, so a booking still stores the expiries with its
    reservation or not at all (ADR-0030); expire_overdue_reservations runs
    it in a transaction of its own, for the task.
  - app/services/reservation_service.py: create_reservation calls the
    shared part at the same point. Its behavior does not change.
  - app/repositories/reservation_repository.py: four docstrings said that
    only a request marks an expiry.

  Nothing calls expire_overdue_reservations yet.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — El comando `expire-reservations`
- **Archivos (4):** `app/cli/expire_reservations.py` (nuevo), `app/cli/__init__.py` (su docstring), `pyproject.toml`
  (`[project.scripts]`), `tests/test_expire_reservations_command.py` (nuevo).
- **Cambios exactos:** Anexo C. `main()` lee `DatabaseSettings`, abre un motor propio sin `echo`, llama a
  `expire_overdue_reservations`, imprime la cuenta y devuelve 0.
- **Tests (RED primero):** 7. Vence solo lo que toca y dice cuántas; una segunda corrida da 0 y sale con 0; con los secretos de
  la web vacíos hace su trabajo e imprime una sola línea; con la auditoría rota sale con 1 y no guarda nada; sin
  `DATABASE_URL` sale con 1 y nombra el campo; `python -m` sale con el código de `main`; el nombre declarado en
  `pyproject.toml` es `main`. Esperado: `Interrupted: 1 error during collection` (`ModuleNotFoundError`); con `--continue-on-collection-errors`, `1240 passed, 60 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1247 passed, 60 warnings`, 99,15 %, 99 archivos, mypy 94; MC1 a MC7 muertos.
- **Fuera de alcance:** el job de Azure; el comando del superadmin; reinstalar el paquete en el `venv`.
- **Después del commit:** pasos PG1 y PG2 de David.
- **Commit:**
  ```
  feat(cli): add expire-reservations, the command of the scheduled task

  A scheduler can now expire the unpaid reservations without anybody
  making a request (BE-82, ADR-0032).

  - app/cli/expire_reservations.py: reads the database URL and nothing
    else, as the migrations do, so the job holds no secret of the web app;
    opens its own engine without echo; prints how many reservations it
    expired and exits with 0, or fails with the error and 1.
  - pyproject.toml: expire-reservations as a console script, because the
    Azure CLI rejects an argument that starts with a hyphen, as in
    python -m, which works as well.
  - app/cli/__init__.py: the package also holds what a scheduler runs.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — Los README dicen cómo se crea y cómo se mira la tarea
- **Archivos (2):** `README.md`, `README.es.md`.
- **Cambios exactos:** Anexo D: una sección tras la tabla de entornos (los cuatro pasos del job, la consulta de las `pending`
  vencidas, qué se probó y qué no, qué pasa si se detiene) y dos líneas puestas al día.
- **Tests (RED primero):** no aplica. Comprobación: `grep -c "expire-reservations" README.md README.es.md` → `5` y `5`.
- **Criterio de aceptación:** compuerta en 0 con las cifras de C, sin cambios.
- **Fuera de alcance:** las notas de versión (PR `chore(release)`, ADR-0025); correr nada en Azure.
- **Commit:**
  ```
  docs(readme): show how the scheduled expiry is created and watched

  The schedule lives in Azure and not in the repository, so both READMEs
  keep the commands that create the job of an environment, where its
  history shows a failed run, and the query that is 0 shortly after each
  run (ADR-0032). They say which of those steps were run on 15 Dec 2026,
  with a manual trigger, and which had not been run yet.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David contra PostgreSQL (`cmd`, después del commit de C)

Desde `C:\projects\ecotur-asoprado`, con el contenedor `ecotur_postgres` arriba y el `.env` apuntando a él. Repiten formas que
ya corriste en BE-17 y BE-70; lo nuevo es el comando, `FOR UPDATE` con `pg_sleep` y `pg_stat_activity`. Cada `set` va en su
bloque. Cada salida, literal, a la bitácora; ninguna clave ni token. Si una no coincide, se detiene. Ningún paso borra datos.

**Preparación.** Anota los valores de estas dos líneas de tu `.env`, cámbialas y devuélveselos al terminar PG2:
`RESERVATION_PAYMENT_MINUTES=1` y `UNPAID_RESERVATIONS_LIMIT=20`.

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

Ventana 2, abierta durante los dos pasos (esperado: `Uvicorn running on http://127.0.0.1:8001`):

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

En la ventana 1, entra como admin, T1 y T2 con los bloques de entrada de BE-17 (`docs/deuda/BE-17/plan.md`, "Entrar"), que
dejan los tokens en `ADMIN`, `T1` y `T2`. Esperado en cada `mi-perfil`: `HTTP/1.1 200 OK`. Y cuatro atajos, sin salida:

```cmd
set U=http://127.0.0.1:8001/reservas/
```

```cmd
set H=-H "Content-Type: application/json"
```

```cmd
set A1=-H "Authorization: Bearer %T1%"
```

```cmd
set A2=-H "Authorization: Bearer %T2%"
```

**Antes del primero: la app y el contenedor ven la misma fila.**

```cmd
curl -s "%U%?limit=1" -H "Authorization: Bearer %ADMIN%"
Q "SELECT id, reservation_date FROM reservations ORDER BY id DESC LIMIT 1;"
```

Esperado: el mismo `id` y la misma fecha en las dos. **Si no coinciden, se detiene:** la app habla con otra base.

Un paquete activo y sin franjas (el de BE-17 sirve); se anota su id:

```cmd
Q "SELECT id, name FROM tourist_services WHERE is_available AND deleted_at IS NULL AND availability_mode = 'always';"
```

```cmd
set ID=pegue-aqui
```

**PG1 — el comando vence lo que nadie venció.** T1 reserva y se deja pasar su minuto:

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-04-10\"}
```

```cmd
curl -s -i %U% %A1% %H% -d "%J%"
```

Esperado: `201 Created`; se anota el id.

```cmd
set R1=pegue-aqui
```

```cmd
timeout /t 65 /nobreak
```

```cmd
Q "SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now();"
Q "SELECT id, status FROM reservations WHERE id = %R1%;"
```

Esperado: `1`, y `R1` en `pending`. (La creación de T1 ya venció las anteriores.)

```cmd
venv\Scripts\python.exe -m app.cli.expire_reservations
echo %ERRORLEVEL%
```

Esperado: `Reservas vencidas: 1` y `0`, sin ninguna sentencia SQL en la pantalla.

```cmd
Q "SELECT id, status FROM reservations WHERE id = %R1%;"
Q "SELECT performed_by, action, changes FROM audit_logs WHERE entity_id = '%R1%' AND performed_by = 'system';"
venv\Scripts\python.exe -m app.cli.expire_reservations
echo %ERRORLEVEL%
```

Esperado: `R1` en `expired`; una fila, `system | UPDATE | {"status": {"new": "expired", "old": "pending"}}`; y la segunda
corrida, `Reservas vencidas: 0` y `0`.

Informativo, para P5 (no decide nada; con pocas filas PostgreSQL prefiere recorrer la tabla, y por eso se le prohíbe):

```cmd
Q "SET enable_seqscan = off; EXPLAIN UPDATE reservations SET status = 'expired' WHERE status = 'pending' AND expires_at <= now();"
```

Esperado (deducido): nombra `uq_reservation_one_pending_per_user`.

**PG2 — la tarea y una creación, a la vez.** T1 reserva otra fecha y se deja vencer:

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-04-11\"}
```

```cmd
curl -s -i %U% %A1% %H% -d "%J%"
```

```cmd
set R2=pegue-aqui
```

```cmd
timeout /t 65 /nobreak
```

Una ventana 3 bloquea esa fila 45 segundos, sin cambiarla (el id se escribe otra vez: es otra ventana):

```cmd
set R2=pegue-aqui
```

```cmd
docker exec ecotur_postgres psql -U postgres -d ecotur_db -c "BEGIN; SELECT id FROM reservations WHERE id = %R2% FOR UPDATE; SELECT pg_sleep(45); COMMIT;"
```

Enseguida, en la ventana 1, se lanzan los dos: el comando, y T2, que pide la misma fecha (`J` no ha cambiado):

```cmd
start "" /b cmd /c "venv\Scripts\python.exe -m app.cli.expire_reservations > %TEMP%\be82-tarea.txt 2>&1"
start "" /b curl -s -i %U% %A2% %H% -d "%J%" -o "%TEMP%\be82-reserva.txt"
```

```cmd
timeout /t 10 /nobreak
```

```cmd
Q "SELECT pid, wait_event_type, left(query, 34) AS consulta FROM pg_stat_activity WHERE wait_event_type = 'Lock';"
```

Esperado: **dos filas**, las dos con `UPDATE reservations SET status=`: es lo que prueba que coincidieron. Con una sola, o
ninguna, el paso no prueba la carrera: se repite con otra fecha. Cuando la ventana 3 termine:

```cmd
type "%TEMP%\be82-tarea.txt"
findstr /b "HTTP" "%TEMP%\be82-reserva.txt"
Q "SELECT id, status FROM reservations WHERE id = %R2%;"
Q "SELECT count(*) FROM audit_logs WHERE entity_id = '%R2%' AND performed_by = 'system';"
Q "SELECT entity_id, count(*) FROM audit_logs WHERE performed_by = 'system' GROUP BY entity_id HAVING count(*) > 1;"
```

Esperado: `Reservas vencidas: 1` o `Reservas vencidas: 0`, según cuál llegó primero (las dos valen); `HTTP/1.1 201 Created`;
`R2` en `expired`; **`1`** fila de `system`; y `(0 rows)` en la última: ninguna reserva tiene dos.

Al terminar: `Ctrl+C` en la ventana 2, las dos líneas del `.env` a su valor y
`del "%TEMP%\be82-tarea.txt" "%TEMP%\be82-reserva.txt"`.

## Paso de David en Azure (Bash de Cloud Shell; después del merge)

**No es criterio de ninguna fase.** Se corre cuando el PR esté mezclado en `develop` y el CD haya terminado en verde: antes, la
imagen no trae el comando. **Probado por ti el 15 dic:** crear el grupo, el entorno y un job con esa imagen, ese tamaño y ese
secreto, con disparo manual. **Sin probar por nadie,** marcado con (sp): el disparo `Schedule` y su cron, `--command` sin
`--args`, y la lista de ejecuciones.

Bloque a bloque:

```bash
RG="rg-ecotur-jobs"
az group create --name "$RG" --location canadacentral -o table
```

```bash
az containerapp env create --name env-ecotur-jobs --resource-group "$RG" \
  --location canadacentral --logs-destination none --environment-mode WorkloadProfiles \
  --query properties.provisioningState -o tsv
```

Esperado: `Succeeded`. Este bloque va solo; se pega la URL de la Web App de `develop` y se pulsa Enter (no se ve):

```bash
read -rs DBURL
```

```bash
echo "[${DBURL:0:18}]"
[[ "$DBURL" == *"sslmode="* ]] && echo "con sslmode: PARAR" || echo "sin sslmode"
```

Esperado: `[postgresql+asyncpg]` y `sin sslmode`. Con `sslmode=` el job fallaría (sonda C5).

```bash
az containerapp job create --name job-expire-reservations-dev --resource-group "$RG" \
  --environment env-ecotur-jobs --trigger-type Schedule --cron-expression "*/10 * * * *" \
  --replica-timeout 300 --replica-retry-limit 0 \
  --image "docker.io/daldeoscoder/ecotur-api:develop" --cpu 0.25 --memory 0.5Gi \
  --secrets "db-url=$DBURL" --env-vars "DATABASE_URL=secretref:db-url" \
  --command expire-reservations --query properties.provisioningState -o tsv
unset DBURL
```

Esperado (sp): `Succeeded`. Pasado el siguiente múltiplo de 10 minutos, y otra vez 10 minutos después:

```bash
az containerapp job execution list --name job-expire-reservations-dev --resource-group "$RG" -o table
```

Esperado (sp): una ejecución más cada vez, `Succeeded`. **La prueba de que hace su trabajo:** un turista de `develop` reserva,
nadie más reserva en 45 minutos (30 de plazo, 10 de intervalo y el arranque), y `GET /auditoria/?entity_name=Reservation&entity_id=<id>` (con un admin) muestra la fila
`UPDATE` de `system`. Si una ejecución dice `Failed`, se detiene y se trae: no hay registros que leer. Para parar la tarea se
borra el job (`az containerapp job delete`, de memoria). Con las salidas delante se corrige la frase del README que dice qué no
se había probado (R2).

## Verificación final

Desde la raíz, en Git Bash, con las cuatro fases hechas. Los números cuentan también el texto que este plan dicta. Medidos con
estos mismos comandos sobre la copia final (`stD`) y, donde dice "era", sobre la limpia; el 12, con la fecha sin sustituir, dio
1, 1 y 1; el 14 (`git`) sale de `diff -rq` entre las dos copias.

```bash
# 1. Quién llama al barrido del repositorio → 1, en reservation_expiry.py (era 1, en reservation_service.py)
grep -rn "\.expire_overdue(" app --include=*.py
# 2. Quién escribe status=expired → 1, como antes (el repositorio)
grep -rnE "values\(status=|status=ReservationStatus\.expired" app --include=*.py | wc -l
# 3. Lo compartido: su definición y sus dos llamadas, la creación y la tarea → 3 (eran 0)
grep -rn "stage_expiries(" app --include=*.py | wc -l
# 4. Quién confirma: la tarea → 1; la creación → 1, como antes; el comando → 0
grep -c "unit_of_work.commit()" app/services/reservation_expiry.py app/services/reservation_service.py app/cli/expire_reservations.py
# 5. El comando no construye Settings → 0; "echo=" → 1 línea, la del docstring
grep -cE "\bSettings\b|get_settings" app/cli/expire_reservations.py; grep -c "echo=" app/cli/expire_reservations.py
# 6. Archivos de app/cli → 3 (eran 2); el nombre de consola → 1 (era 0)
ls app/cli/*.py | wc -l; grep -c '^expire-reservations = "app.cli.expire_reservations:main"$' pyproject.toml
# 7. Planificador en el código → 7 líneas, todas de docstrings (eran 4)
grep -rniE "apscheduler|scheduler|crontab|celery|\barq\b|repeat_every|lifespan|on_event|create_task|asyncio\.sleep" app alembic --include=*.py | wc -l
# 8. Dependencias, pipelines y base → 0, 0 y 0, como antes: la programación vive en Azure
grep -niE "apscheduler|celery|croniter|\barq\b|^rq" pyproject.toml constraints.txt | wc -l; grep -niE "schedules:|cron" .azure-pipelines/*.yml docker-compose.yml | wc -l; grep -rniE "create trigger|create function|create extension|pg_cron" alembic app --include=*.py | wc -l
# 9. Índices de reservations y migraciones → 5 y 13, como antes (P5)
grep -nE "Index\(|create_index" app/models/reservation.py alembic/versions/*reservation*.py | wc -l; ls alembic/versions/*.py | wc -l
# 10. R4 de BE-70: ReservationStatus.pending fuera del repositorio → 1, como antes
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v app/repositories/reservation_repository.py | wc -l
# 11. ADR-0032 → 1 (era 0); las dos líneas de estado que lo nombran → 1 y 1 (eran 0 y 0)
ls docs/adr/0032-* | wc -l; grep -c "ADR-0032" docs/adr/0002-*.md docs/adr/0028-*.md
# 12. Ningún <fecha> sin sustituir → 0, 0 y 0
grep -c "<fecha>" docs/adr/0032-*.md docs/adr/0002-*.md docs/adr/0028-*.md
# 13. Los README: expire-reservations → 5 y 5 (eran 0 y 0); az containerapp → 3 y 3 (eran 0 y 0)
grep -c "expire-reservations" README.md README.es.md; grep -c "az containerapp" README.md README.es.md
# 14. Alcance → 13 archivos: docs/adr 3, app 5, tests 2, pyproject.toml, README 2
git diff --name-only 142737c..HEAD -- app tests alembic docs/adr README.md README.es.md pyproject.toml conftest.py constraints.txt Dockerfile .azure-pipelines .env.example | wc -l
# 15. Compuerta → exit 0; 1247 passed; cobertura ≥ 99,13 % (medido 99,15 %); 99 files; mypy 0 en 94; 4 kept
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

- **R1 — AGENTS.md §3** (lo commitea David tras la última auditoría). En "Comandos de operador (ADR-0015)", `app/cli/` es "lo que
  un operador ejecuta a mano": ya no solo. Sugerencia: "lo que se ejecuta fuera de la web, a mano o por un planificador
  (ADR-0032)". Y una viñeta: "**Vencimiento programado (ADR-0032):** un job de Azure corre `expire-reservations` cada 10
  minutos con `DATABASE_URL` y nada más; `stage_expiries` vence y audita sin confirmar, y confirma quien la llama; ningún
  lector se apoya en que la tarea haya corrido."
- **R2 — Tras el paso de Azure:** quitar de los dos README la frase de lo que no se había probado, o corregirla.
- **R3 — Cierre del ítem** (la sesión de cierre): CONTEXT §4 dice "no hay tarea programada" (`docs/CONTEXT.md:240`); y la fila
  BE-82 debe decir si el job de `develop` quedó creado o pendiente. Los de `staging` y `main` se crean en su promoción.
- **R4 — `_create_schema` está en dos módulos de tests** (este y el del superadmin). Si llega un tercer comando, pasa a
  `tests/conftest.py`.
- **R5 — Dos datos de la verificación que no coinciden con lo medido:** el rincón 6 (P5), y el patrón de "no hay scheduler", que
  da 5 líneas y no 2: faltan `docs/adr/0028-…:120` y `docs/CONTEXT.md:468`, y `docs/CONTEXT.md:240` sí usa esas palabras.

## Referencias

- setuptools · `[project.scripts]`, entry points de consola ·
  https://packaging.python.org/en/latest/specifications/entry-points/ · medido en la sonda C4
- SQLAlchemy · 2.0.48 · `create_async_engine`, `async_sessionmaker` ·
  https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html · medido en la suite
- PostgreSQL · 16 · un `UPDATE` que espera una fila bloqueada vuelve a comprobar su `WHERE` (Read Committed) ·
  https://www.postgresql.org/docs/16/transaction-iso.html · sin medir: PG2
- Azure Container Apps Jobs: las páginas que leyó la sesión Mentor en extracto están en la adenda; este plan no las releyó.
- Los enlaces son de memoria: Context7 no conectó y no se abrieron.

## Anexos — parches exactos de cada fase

Generados con `git diff --no-index` entre los estados de dos fases seguidas, con las rutas relativas a la raíz. Extraídos de este `plan.md` y aplicados en orden con `git apply` sobre una copia limpia de `142737c`, dejan los archivos del
estado final ("Qué medí"). ADR-0032 y las dos líneas de estado van con `<fecha>` por sustituir.

### Anexo A — fase A

~~~~diff
diff --git a/docs/adr/0002-modelo-de-reservas.md b/docs/adr/0002-modelo-de-reservas.md
index cb17b01..42d8fb0 100644
--- a/docs/adr/0002-modelo-de-reservas.md
+++ b/docs/adr/0002-modelo-de-reservas.md
@@ -2,7 +2,8 @@
 
 - **Estado:** aceptado (David, oct 23, validado verbalmente con la gerencia de ASOPRADO el 23 oct 2026). **Superado
   parcialmente por ADR-0028** (11 dic 2026): una reserva la hace una cuenta de turista, no cualquier usuario. **Y por
-  ADR-0031** (14 dic 2026): calcular la disponibilidad no vence ninguna reserva. El resto sigue vigente.
+  ADR-0031** (14 dic 2026): calcular la disponibilidad no vence ninguna reserva. **Y por ADR-0032** (<fecha>): ya hay
+  una tarea programada que vence las reservas sin pagar. El resto sigue vigente.
 - **Ubicación en el repo:** `docs/adr/0002-modelo-de-reservas.md`
 
 ## Decisión (resumen)
diff --git a/docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md b/docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md
index 485a053..1306541 100644
--- a/docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md
+++ b/docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md
@@ -1,6 +1,8 @@
 # ADR-0028 — Solo una cuenta de turista reserva, con una reserva sin pagar a la vez, y la reserva que vence la da por vencida el sistema
 
-- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70)
+- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70). **Superado parcialmente por ADR-0032**
+  (<fecha>): la primera frase del punto 8 ("no hay tarea programada") y la alternativa 4. El resto sigue vigente,
+  también el barrido de cada creación.
 - **Propuesta:** Claude, `plan-redactor` (11 dic 2026), sobre las decisiones de David en la fila BE-70 del backlog
   (30 nov a 10 dic) y en la adenda de la verificación (11 dic, 10:02 y 10:53), y las propuestas P1 a P8 del plan
 - **Ubicación en el repo:** `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md`
diff --git a/docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md b/docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md
new file mode 100644
index 0000000..b2d192f
--- /dev/null
+++ b/docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md
@@ -0,0 +1,104 @@
+# ADR-0032 — Una tarea programada vence las reservas sin pagar cada 10 minutos
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-82)
+- **Propuesta:** Claude, `plan-redactor` (15 dic 2026), sobre las decisiones de David en la fila BE-82 del backlog (11
+  a 14 dic) y en las dos adendas de la verificación (15 dic: B1 a B8 y las dos condiciones de las 17:28), y las
+  propuestas P1 a P6 del plan
+- **Ubicación en el repo:** `docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md`
+- **Supersede parcialmente:** ADR-0002, en "no hay scheduler" (su "Máquina de estados"); y ADR-0028, en la primera
+  frase de su punto 8 ("no hay tarea programada") y en su alternativa 4, que aquí se elige. El resto de los dos sigue
+  vigente: en particular, la definición de reserva viva (ADR-0028, punto 7) y el barrido que hace cada creación en su
+  transacción (el resto del punto 8).
+- **Origen:** backlog BE-82; `docs/deuda/BE-82/verificacion.md` (adenda y Adenda 2); `docs/deuda/BE-82/plan.md`.
+  Relación: ADR-0009 (punto 3: invertir una frase es un ADR nuevo), ADR-0013 (`DatabaseSettings`), ADR-0015 (el otro
+  comando de `app/cli/`), ADR-0021 (qué registra un `UPDATE`), ADR-0030 (quién confirma), ADR-0031 (punto 1, que ya
+  nombra esta tarea).
+
+## Contexto
+
+Una reserva `pending` cuyo plazo terminó está vencida para toda la aplicación, que decide por la hora (ADR-0028, punto
+7). Pero la columna sigue diciendo `pending`, y su fila de auditoría no existe, hasta que alguien crea otra reserva y
+esa creación se confirma (punto 8). El caso de David es el de la reclamación: un admin abre la reserva un día sin
+movimiento y la tabla no cuenta lo que pasó. ADR-0028 no eligió una tarea programada porque ningún entorno tenía dónde
+programarla. El 15 dic David comprobó en su suscripción que Azure Container Apps Jobs puede correr la imagen que el CD
+ya publica contra la base de `develop`.
+
+## Decisión
+
+1. **Una tarea programada ejecuta el barrido sin que nadie haga una petición:** marca `expired` todas las `pending` de
+   la plataforma cuyo plazo terminó y deja, por cada una, la fila `UPDATE` de autor `system` de ADR-0028 (punto 9).
+   Reservas y filas se guardan juntas o no se guardan.
+2. **Corre en un Azure Container Apps Job de tipo Schedule** (B1): un contenedor propio con la imagen del CD, que
+   arranca, ejecuta el comando y termina. No pasa por la Web App ni depende de que esté despierta.
+3. **Cada 10 minutos** (B2): `*/10 * * * *`, en UTC. Es configuración del job en Azure: ni código ni un campo de
+   `Settings`. Cada ejecución tiene 300 segundos como máximo y ningún reintento (P6): como 300 segundos son menos que
+   el intervalo, dos corridas no se pisan, y la corrida siguiente es el reintento.
+4. **Un job por entorno: primero `develop`; `staging` y `main`, cuando cada uno reciba la migración del esquema de
+   reservas** (B3). Lo crea un operador a mano, como corre el comando del primer superadmin (ADR-0015, punto 2); no es
+   un paso del CD. En local no se programa: quien lo necesite corre el comando.
+5. **Un solo barrido, compartido** (P1): `stage_expiries` (`app/services/reservation_expiry.py`) vence y prepara las
+   filas de auditoría, y **no confirma**. Confirma quien lo llama: `create_reservation`, con la reserva (ADR-0030), y
+   `expire_overdue_reservations`, que es lo que ejecuta la tarea, en una transacción propia.
+6. **El job recibe solo `DATABASE_URL`** (condición de David): el comando lee `DatabaseSettings`, como las
+   migraciones, y nunca `Settings`, que exige los secretos de JWT, correo y almacenamiento.
+7. **El comando vive en `app/cli/expire_reservations.py`** (B8). `app/cli/` acoge desde ahora dos clases de comando:
+   el que un operador corre a mano (ADR-0015) y el que dispara un planificador. Su nombre de consola,
+   `expire-reservations`, se declara en `[project.scripts]` de `pyproject.toml` (P2), porque la CLI de Azure rechaza un
+   argumento que empieza por guion; `python -m app.cli.expire_reservations` ejecuta lo mismo.
+8. **Qué dice y cómo termina** (P3): una línea con cuántas reservas venció, sin ningún dato personal ni secreto, y
+   código 0, también cuando no había ninguna. Ante cualquier fallo, el error completo en la salida de errores, código 1
+   y nada escrito. El motor es propio y sin `echo`.
+9. **Vigilancia mínima** (B5): una corrida que falla queda `Failed` en el historial del job. El README dice cómo mirarlo
+   y trae la consulta de las `pending` vencidas, que da 0 poco después de cada corrida. Sin alertas ni registros
+   guardados.
+
+## Consecuencias
+
+- Un vencimiento queda escrito unos 10 minutos después de ocurrir, como mucho, más lo que tarde en arrancar el
+  contenedor, y ya no depende de que alguien reserve. Entre dos corridas la tabla puede seguir diciendo `pending`: todo
+  lector, también el pago cuando exista, decide por la hora. La hora real del vencimiento sigue siendo `expires_at`.
+- Si la tarea deja de correr, el sistema se comporta como antes de este ADR: es un retraso, no un dato falso.
+- **Límite declarado:** con los registros del entorno en `none`, una corrida fallida no deja salida. Para ver el error
+  se corre el mismo comando a mano.
+- La tarea y una creación pueden coincidir. En PostgreSQL, la que llega segunda debe esperar el bloqueo de la fila y
+  volver a comprobar la condición, así que ninguna reserva recibe dos filas de `system`. La suite sobre SQLite solo
+  prueba las dos una tras otra, en los dos órdenes; a la vez, lo prueba David contra PostgreSQL antes del PR (BE-31).
+- La programación vive en Azure y no en el repositorio: ningún PR la revisa. El README guarda los comandos que la crean.
+- Ningún índice nuevo (P5): medido en SQLite con 100 000 reservas, el barrido se sirve del índice parcial
+  `uq_reservation_one_pending_per_user`, que solo contiene las `pending`, y tarda unos 2 ms.
+
+## Alternativas consideradas
+
+1. **Un bucle dentro de la aplicación web (`lifespan`) o un WebJob.** No elegida: el plan gratuito de App Service no
+   tiene Always On y la aplicación se descarga cuando nadie la usa, que es justo el caso que se quiere cubrir. (Razón de
+   la sesión Mentor, sin medir.)
+2. **Un pipeline programado de Azure DevOps.** No elegida por David: con un solo trabajo a la vez, el CI de un PR
+   esperaría a que termine cada corrida.
+3. **`pg_cron`.** No elegida: obligaría a reescribir el barrido y su auditoría en SQL, fuera de `expire_overdue` y de lo
+   que la suite ve. (Razón de la sesión Mentor, sin medir.)
+4. **Cada minuto.** No cabe en la franja gratuita de Container Apps; cada 10 minutos, con tres entornos, gasta cerca del
+   43 %. (Calculado por la sesión Mentor con los 24 segundos por corrida de la prueba y la franja que da la
+   documentación, leída en extracto.)
+5. **El barrido como método de `ReservationService`** (P1). Medida: el comando tiene que construir `Settings`, y sin
+   los secretos de la web sale con código 1. Con una clase de ajustes más pequeña funciona, pero cambia la configuración
+   y el constructor del servicio para que el comando arme piezas que no usa.
+6. **Que confirme lo compartido.** Descartada por David: en la creación, el barrido va en la transacción de la reserva
+   (ADR-0030, alternativa 4).
+7. **Crear el job con `python -m`, por el portal o con `--yaml`** (P2). No elegida: nadie ha creado un job así.
+8. **Dar al job la ruta del archivo (`python app/cli/expire_reservations.py`)** (P2). Medida: funciona, sin guiones y sin
+   tocar `pyproject.toml`. No elegida: depende del directorio de trabajo de la imagen y pone `app/cli/` a la cabeza de la
+   ruta de importación, donde un módulo futuro taparía a otro con su nombre.
+
+## Evidencia
+
+- **Probado por David el 15 dic 2026 en su suscripción** (Azure para estudiantes; bitácora de ese día): un entorno de
+  Container Apps creado sin nombrar el modo es "express" y no admite jobs (`ExpressEnvironmentResourceNotSupported`);
+  con `--environment-mode WorkloadProfiles` (marcado Preview en la CLI) sí. Un job de **disparo manual** con la imagen
+  `develop` y `DATABASE_URL` como secreto terminó `alembic current` con éxito contra la base de `develop`, en 24
+  segundos.
+- **No probado al escribir este ADR:** un job de tipo `Schedule`. Sus banderas salen de la documentación de Azure, leída
+  en extracto; lo prueba el paso de Azure del plan, después del merge. Tampoco, si los segundos que se facturan son los
+  de la ejecución ni si las bases de `staging` y `main` dejan entrar al job.
+- Medido en copias del repositorio (plan de BE-82, "Qué medí y qué no"): la suite con los casos de este ADR, los
+  mutantes de cada regla y las alternativas de P1, P2 y P5.
+- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
~~~~

### Anexo B — fase B

~~~~diff
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
index c35ff67..5ef91a4 100644
--- a/app/repositories/reservation_repository.py
+++ b/app/repositories/reservation_repository.py
@@ -21,8 +21,8 @@ _PENDING = ReservationStatus.pending
 class ListedReservation(NamedTuple):
     """A reservation as a listing shows it: the stored row and its real status (BE-17).
 
-    The column says pending of a reservation whose payment window ended until a booking marks
-    it expired; the real status says expired already (ADR-0028, point 7).
+    The column says pending of a reservation whose payment window ended until a booking or the
+    scheduled task marks it expired; the real status says expired already (ADR-0028, point 7).
 
     Attributes:
         reservation: The stored reservation.
@@ -55,7 +55,7 @@ def _holds_its_date(now: datetime) -> ColumnElement[bool]:
     """Selects the live reservations: confirmed, or pending within their payment window.
 
     It is the one definition of a live reservation (ADR-0028): a pending one whose expires_at
-    has passed holds nothing, whether or not a request has marked it expired yet.
+    has passed holds nothing, whether or not anything has marked it expired yet.
 
     Args:
         now: The current instant, in UTC.
@@ -197,8 +197,9 @@ class ReservationRepository:
     async def expire_overdue(self, now: datetime) -> list[int]:
         """Marks expired every pending reservation whose payment window ended, of anyone.
 
-        One UPDATE with RETURNING: on PostgreSQL a concurrent request that already expired a
-        row is not counted twice, since the WHERE is checked again on the locked row.
+        One UPDATE with RETURNING: on PostgreSQL a row that a concurrent booking or scheduled
+        task already expired is not counted twice, since the WHERE is checked again on the
+        locked row.
 
         Args:
             now: The current instant, in UTC.
@@ -252,7 +253,7 @@ class ReservationRepository:
     async def count_expired_unpaid(self, user_id: int, since: datetime, now: datetime) -> int:
         """Counts a tourist's reservations whose payment window ended in (since, now], unpaid.
 
-        Counted by expires_at and not by status, so a pending one that no request has marked
+        Counted by expires_at and not by status, so a pending one that nothing has marked
         expired yet counts as well (ADR-0028). Confirmed and cancelled ones do not count.
 
         Args:
diff --git a/app/services/reservation_expiry.py b/app/services/reservation_expiry.py
new file mode 100644
index 0000000..2759481
--- /dev/null
+++ b/app/services/reservation_expiry.py
@@ -0,0 +1,67 @@
+"""Expiry of unpaid reservations: one sweep, shared by a booking and the scheduled task (BE-82).
+
+Every reader already takes a pending reservation whose payment window ended as expired, by the
+clock (ADR-0028, point 7). The sweep writes it down: it marks the row expired and audits it.
+A booking runs it inside its own transaction (ReservationService.create_reservation, ADR-0030);
+the scheduled command runs it in one of its own (app/cli/expire_reservations.py, ADR-0032).
+"""
+
+from datetime import datetime
+
+from app.models.audit import AuditAction
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.services import availability_rules
+from app.services.audit_service import SYSTEM_ACTOR, AuditService
+
+
+async def stage_expiries(
+    reservation_repo: ReservationRepository, audit_service: AuditService, now: datetime
+) -> int:
+    """Marks expired every reservation whose payment window ended, and stages its audit row.
+
+    It never commits: the caller ends the transaction, so a booking stores the expiries with
+    its reservation or not at all (ADR-0030). Each row is an UPDATE by SYSTEM_ACTOR, since no
+    person caused it (ADR-0028, point 9).
+
+    Args:
+        reservation_repo: Data access for reservations, over the caller's session.
+        audit_service: Stages the audit rows, over the same session.
+        now: The current instant, in UTC.
+
+    Returns:
+        How many reservations it marked expired.
+    """
+    expired_ids = await reservation_repo.expire_overdue(now)
+    for expired_id in expired_ids:
+        audit_service.stage_transaction(
+            entity_name="Reservation",
+            entity_id=str(expired_id),
+            action=AuditAction.UPDATE,
+            performed_by=SYSTEM_ACTOR,
+            changes={"status": {"old": "pending", "new": "expired"}},
+        )
+    return len(expired_ids)
+
+
+async def expire_overdue_reservations(
+    reservation_repo: ReservationRepository,
+    audit_service: AuditService,
+    unit_of_work: UnitOfWork,
+) -> int:
+    """Runs the sweep in a transaction of its own: what the scheduled task does (ADR-0032).
+
+    The expiries and their audit rows are stored together or not at all. Running it again, or
+    next to a booking, is safe: a reservation already marked expired is not marked again.
+
+    Args:
+        reservation_repo: Data access for reservations.
+        audit_service: Stages the audit rows, over the same session.
+        unit_of_work: Ends the transaction of that session.
+
+    Returns:
+        How many reservations it expired; 0 when none was overdue.
+    """
+    expired = await stage_expiries(reservation_repo, audit_service, availability_rules.utc_now())
+    await unit_of_work.commit()
+    return expired
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
index 2ff5747..9d2166f 100644
--- a/app/services/reservation_service.py
+++ b/app/services/reservation_service.py
@@ -1,7 +1,6 @@
 """Reservations: booked by a tourist (BE-70; ADR-0028 to ADR-0030) and read (BE-17; ADR-0031)."""
 
 from datetime import UTC, date, datetime, time, timedelta
-from typing import Any
 
 from sqlalchemy.exc import IntegrityError
 
@@ -31,7 +30,8 @@ from app.repositories.service_repository import ServiceRepository
 from app.repositories.unit_of_work import UnitOfWork
 from app.schemas.reservation import ReservationCreate
 from app.services import availability_rules
-from app.services.audit_service import SYSTEM_ACTOR, AuditService, audit_value
+from app.services.audit_service import AuditService, audit_value
+from app.services.reservation_expiry import stage_expiries
 
 # The columns the CREATE row records: the reservation as stored (ADR-0021, point 6).
 _AUDITED_COLUMNS = (
@@ -44,11 +44,6 @@ _AUDITED_COLUMNS = (
 )
 
 
-def _expired_change() -> dict[str, Any]:
-    """Returns what the UPDATE row of a reservation that expired records (ADR-0021)."""
-    return {"status": {"old": "pending", "new": "expired"}}
-
-
 def _midnight_in_colombia(day: date) -> datetime:
     """Returns the instant, in UTC, at which a day starts in Colombia (UTC-5 fixed, ADR-0027).
 
@@ -159,14 +154,7 @@ class ReservationService:
                 )
             )
 
-        for expired_id in await self.reservation_repo.expire_overdue(now):
-            self.audit_service.stage_transaction(
-                entity_name="Reservation",
-                entity_id=str(expired_id),
-                action=AuditAction.UPDATE,
-                performed_by=SYSTEM_ACTOR,
-                changes=_expired_change(),
-            )
+        await stage_expiries(self.reservation_repo, self.audit_service, now)
         reservation = Reservation(
             service_id=package_id,
             user=tourist,
diff --git a/tests/test_reservation_expiry.py b/tests/test_reservation_expiry.py
new file mode 100644
index 0000000..acc6c3a
--- /dev/null
+++ b/tests/test_reservation_expiry.py
@@ -0,0 +1,166 @@
+"""Tests of the sweep a booking and the scheduled task share (BE-82; ADR-0030, ADR-0032).
+
+It runs over the real repositories and the test's own session. The rules' clock is fixed at 15
+Dec 2026, noon in Bogotá. What a rollback leaves shows who committed.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+
+import pytest
+from sqlalchemy import select, text
+from sqlalchemy.exc import OperationalError
+
+from app.models.audit import AuditAction, AuditLog
+from app.models.reservation import Reservation, ReservationStatus
+from app.repositories.audit_repository import AuditRepository
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.schemas.reservation import ReservationCreate
+from app.services import availability_rules
+from app.services.audit_service import SYSTEM_ACTOR, AuditService
+from app.services.reservation_expiry import expire_overdue_reservations, stage_expiries
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+TOMORROW = date(2026, 12, 16)
+DAY = date(2027, 1, 20)
+PENDING, EXPIRED = ReservationStatus.pending, ReservationStatus.expired
+EXPIRED_CHANGE = {"status": {"old": "pending", "new": "expired"}}
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the sweep and a booking read."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+async def _sweep(db_session) -> int:
+    """Runs the sweep of the scheduled task over the test's session."""
+    return await expire_overdue_reservations(
+        ReservationRepository(db_session),
+        AuditService(AuditRepository(db_session)),
+        UnitOfWork(db_session),
+    )
+
+
+async def _statuses(db_session) -> dict[int, ReservationStatus]:
+    """Returns the status of every stored reservation, by id."""
+    rows = await db_session.execute(select(Reservation.id, Reservation.status))
+    return dict(rows.tuples().all())
+
+
+async def _expiry_rows(db_session) -> list[tuple]:
+    """Returns the audit rows by the system as (entity, id, action, changes), by entity id."""
+    rows = await db_session.execute(
+        select(AuditLog.entity_name, AuditLog.entity_id, AuditLog.action, AuditLog.changes)
+        .where(AuditLog.performed_by == SYSTEM_ACTOR)
+        .order_by(AuditLog.entity_id, AuditLog.id)
+    )
+    return [tuple(row) for row in rows]
+
+
+async def test_the_sweep_stores_each_expiry_with_its_audit_row(
+    db_session, persist_user, persist_package, persist_reservation
+):
+    """Happy path: every ended window, of anyone, is stored expired with one row by the system."""
+    first, second, third = [await persist_user() for _ in range(3)]
+    package, other = await persist_package(), await persist_package()
+    ended = await persist_reservation(package, first, day=DAY, expires_at=NOW - timedelta(days=2))
+    ends_now = await persist_reservation(other, second, day=DAY, expires_at=NOW)
+    payable = await persist_reservation(
+        package, third, day=DAY + timedelta(days=1), expires_at=NOW + timedelta(minutes=1)
+    )
+
+    expired = await _sweep(db_session)
+    await db_session.rollback()
+
+    assert expired == 2
+    assert await _statuses(db_session) == {
+        ended.id: EXPIRED,
+        ends_now.id: EXPIRED,
+        payable.id: PENDING,
+    }
+    assert await _expiry_rows(db_session) == [
+        ("Reservation", str(ended.id), AuditAction.UPDATE, EXPIRED_CHANGE),
+        ("Reservation", str(ends_now.id), AuditAction.UPDATE, EXPIRED_CHANGE),
+    ]
+
+
+async def test_the_shared_part_stages_and_never_commits(
+    db_session, persist_user, persist_package, persist_reservation
+):
+    """Edge case (condition 1 of David): the caller commits, so a rollback leaves nothing."""
+    ended = await persist_reservation(
+        await persist_package(), await persist_user(), day=DAY, expires_at=NOW
+    )
+    ended_id = ended.id
+
+    staged = await stage_expiries(
+        ReservationRepository(db_session), AuditService(AuditRepository(db_session)), NOW
+    )
+    await db_session.rollback()
+
+    assert staged == 1
+    assert await _statuses(db_session) == {ended_id: PENDING}
+    assert await _expiry_rows(db_session) == []
+
+
+async def test_a_sweep_with_nothing_overdue_writes_nothing(
+    db_session, persist_user, persist_package, persist_reservation
+):
+    """Edge case: most runs of the task find nothing, and that is no error."""
+    payable = await persist_reservation(
+        await persist_package(),
+        await persist_user(),
+        day=DAY,
+        expires_at=NOW + timedelta(microseconds=1),
+    )
+
+    assert await _sweep(db_session) == 0
+
+    assert await _statuses(db_session) == {payable.id: PENDING}
+    assert await _expiry_rows(db_session) == []
+
+
+async def test_a_failed_audit_write_leaves_the_reservation_unexpired(
+    db_session, persist_user, persist_package, persist_reservation
+):
+    """Unhappy path: with the audit table gone the sweep fails, and no expiry is stored."""
+    ended = await persist_reservation(
+        await persist_package(), await persist_user(), day=DAY, expires_at=NOW
+    )
+    ended_id = ended.id
+    await db_session.execute(text("DROP TABLE audit_logs"))
+    await db_session.commit()
+
+    with pytest.raises(OperationalError):
+        await _sweep(db_session)
+    await db_session.rollback()
+
+    assert await _statuses(db_session) == {ended_id: PENDING}
+
+
+@pytest.mark.parametrize("sweeps_first", [True, False], ids=["sweep-first", "booking-first"])
+async def test_a_sweep_and_a_booking_audit_an_expiry_once(
+    db_session,
+    persist_user,
+    persist_package,
+    persist_reservation,
+    reservation_service,
+    sweeps_first,
+):
+    """Edge case: whichever of the two comes first expires the reservation; the other does not."""
+    other, tourist = await persist_user(), await persist_user()
+    package = await persist_package()
+    ended = await persist_reservation(package, other, day=TOMORROW, expires_at=NOW)
+    booking = ReservationCreate(service_id=package.id, reservation_date=TOMORROW)
+
+    if sweeps_first:
+        assert await _sweep(db_session) == 1
+    booked = await reservation_service.create_reservation(booking, tourist)
+    if not sweeps_first:
+        assert await _sweep(db_session) == 0
+
+    assert await _statuses(db_session) == {ended.id: EXPIRED, booked.id: PENDING}
+    assert await _expiry_rows(db_session) == [
+        ("Reservation", str(ended.id), AuditAction.UPDATE, EXPIRED_CHANGE)
+    ]
~~~~

### Anexo C — fase C

~~~~diff
diff --git a/app/cli/__init__.py b/app/cli/__init__.py
index c03b9a6..dc0d703 100644
--- a/app/cli/__init__.py
+++ b/app/cli/__init__.py
@@ -1 +1 @@
-"""Commands an operator runs by hand with python -m, outside the web app (ADR-0015)."""
+"""Commands that run outside the web app: by hand (ADR-0015) or by a scheduler (ADR-0032)."""
diff --git a/app/cli/expire_reservations.py b/app/cli/expire_reservations.py
new file mode 100644
index 0000000..57688ca
--- /dev/null
+++ b/app/cli/expire_reservations.py
@@ -0,0 +1,67 @@
+"""Marks expired every reservation whose payment window ended unpaid (BE-82, ADR-0032).
+
+A scheduler runs it every 10 minutes, outside the web app, with the image the CD deploys:
+
+    docker run --rm -e DATABASE_URL=... <image> expire-reservations
+
+Locally: ./venv/Scripts/python.exe -m app.cli.expire_reservations, with DATABASE_URL in .env or
+in the environment, the only variable it reads. It prints how many reservations it expired and
+nothing else. Exit code 0: it finished, also when none was overdue. Exit code 1: it failed, with
+the error on stderr and nothing written; the next run does what this one could not. How the job
+of each environment is created and watched: README, "Scheduled task".
+"""
+
+import asyncio
+import sys
+
+from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
+
+from app.core.config import DatabaseSettings
+from app.repositories.audit_repository import AuditRepository
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.services.audit_service import AuditService
+from app.services.reservation_expiry import expire_overdue_reservations
+
+
+async def _expire(database_url: str) -> int:
+    """Runs the sweep in one session over an engine of its own, disposed at the end.
+
+    The engine is not the web app's (app/db/database.py, echo=True), which would write every
+    statement to the output, run after run.
+
+    Args:
+        database_url: SQLAlchemy async URL of the target database.
+
+    Returns:
+        How many reservations it expired.
+    """
+    engine = create_async_engine(database_url)
+    try:
+        session_factory = async_sessionmaker(engine, expire_on_commit=False)
+        async with session_factory() as session:
+            return await expire_overdue_reservations(
+                ReservationRepository(session),
+                AuditService(AuditRepository(session)),
+                UnitOfWork(session),
+            )
+    finally:
+        await engine.dispose()
+
+
+def main() -> int:
+    """Expires the overdue reservations and prints how many there were.
+
+    Any failure is raised as it is: Python writes it to stderr and exits with 1, which is how
+    the scheduler learns that the run failed.
+
+    Returns:
+        The exit code: 0, whether or not there was anything to expire.
+    """
+    expired = asyncio.run(_expire(DatabaseSettings().database_url))
+    print(f"Reservas vencidas: {expired}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/pyproject.toml b/pyproject.toml
index 1062141..d0413bf 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -41,6 +41,11 @@ dev = [
     "import-linter>=2.1",
 ]
 
+# Command without a leading hyphen for the scheduled job (ADR-0032): the Azure CLI rejects an
+# argument that starts with one, as in "python -m". Locally, python -m works as well.
+[project.scripts]
+expire-reservations = "app.cli.expire_reservations:main"
+
 [tool.pytest.ini_options]
 pythonpath = "."
 testpaths = ["tests"]
diff --git a/tests/test_expire_reservations_command.py b/tests/test_expire_reservations_command.py
new file mode 100644
index 0000000..ea12d39
--- /dev/null
+++ b/tests/test_expire_reservations_command.py
@@ -0,0 +1,219 @@
+"""Tests of the command that expires unpaid reservations, expire-reservations (BE-82, ADR-0032).
+
+The command opens its own engine from DATABASE_URL, so each test points it at a file database of
+its own. This module's db_session is a session over that file, so the factories of conftest.py
+(persist_user, persist_package, persist_reservation) write where the command reads. The command
+runs with the real clock: a window ended an hour ago, or ends in an hour.
+"""
+
+import asyncio
+import os
+import re
+import runpy
+import subprocess
+import sys
+import tomllib
+from collections.abc import AsyncIterator
+from datetime import UTC, date, datetime, timedelta
+from importlib.metadata import EntryPoint
+from pathlib import Path
+
+import pytest
+import pytest_asyncio
+from sqlalchemy import select, text
+from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
+
+from app.cli.expire_reservations import main
+from app.db.database import Base
+from app.models.audit import AuditLog
+from app.models.reservation import Reservation, ReservationStatus
+from app.services.audit_service import SYSTEM_ACTOR
+
+DAY = date(2027, 1, 20)
+PENDING, CONFIRMED, EXPIRED = (
+    ReservationStatus.pending,
+    ReservationStatus.confirmed,
+    ReservationStatus.expired,
+)
+
+# The required secrets of Settings: the web app needs them, the job never receives them.
+WEB_APP_SECRETS = (
+    "JWT_SECRET_KEY",
+    "MAIL_USERNAME",
+    "MAIL_PASSWORD",
+    "AZURE_STORAGE_CONNECTION_STRING",
+)
+
+REPO_ROOT = Path(__file__).resolve().parents[1]
+
+
+async def _create_schema(url: str) -> None:
+    """Creates every table in the database at url."""
+    engine = create_async_engine(url)
+    async with engine.begin() as conn:
+        await conn.run_sync(Base.metadata.create_all)
+    await engine.dispose()
+
+
+@pytest.fixture
+def database_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
+    """A file database with the schema created, and DATABASE_URL pointing at it."""
+    url = f"sqlite+aiosqlite:///{tmp_path / 'expiry.db'}"
+    asyncio.run(_create_schema(url))
+    monkeypatch.setenv("DATABASE_URL", url)
+    return url
+
+
+@pytest_asyncio.fixture
+async def db_session(database_url: str) -> AsyncIterator[AsyncSession]:
+    """Replaces the suite's session, so conftest's factories write to the command's database."""
+    engine = create_async_engine(database_url)
+    async with AsyncSession(engine, expire_on_commit=False) as session:
+        yield session
+    await engine.dispose()
+
+
+@pytest_asyncio.fixture
+async def seeded(persist_user, persist_package, persist_reservation) -> dict[str, int]:
+    """Two reservations whose window ended, one still payable and one paid; their ids, by name."""
+    now = datetime.now(UTC)
+    ago, ahead = now - timedelta(hours=1), now + timedelta(hours=1)
+    package = await persist_package()
+    ids = {}
+    for n, (name, status, expires_at) in enumerate(
+        [
+            ("ended", PENDING, ago),
+            ("also_ended", PENDING, ago),
+            ("payable", PENDING, ahead),
+            ("paid", CONFIRMED, ago),
+        ]
+    ):
+        reservation = await persist_reservation(
+            package,
+            await persist_user(),
+            day=DAY + timedelta(days=n),
+            expires_at=expires_at,
+            status=status,
+        )
+        ids[name] = reservation.id
+    return ids
+
+
+async def _statuses(db_session) -> dict[int, ReservationStatus]:
+    """Returns the status of every stored reservation, by id."""
+    rows = await db_session.execute(select(Reservation.id, Reservation.status))
+    return dict(rows.tuples().all())
+
+
+async def _audited(db_session) -> list[tuple[str, str]]:
+    """Returns every audit row as (reservation id, author), by id."""
+    rows = await db_session.execute(
+        select(AuditLog.entity_id, AuditLog.performed_by).order_by(AuditLog.id)
+    )
+    return list(rows.tuples().all())
+
+
+def _run(**variables: str) -> subprocess.CompletedProcess[str]:
+    """Runs the command as a child process, as the job does, with variables on top of ours."""
+    return subprocess.run(
+        [sys.executable, "-m", "app.cli.expire_reservations"],
+        cwd=REPO_ROOT,
+        env=os.environ | variables,
+        capture_output=True,
+        text=True,
+        timeout=60,
+        check=False,
+    )
+
+
+async def test_the_command_expires_what_is_overdue_and_prints_how_many(db_session, seeded, capsys):
+    """Happy path: exit 0; only the two ended windows expire, each with its row by the system."""
+    assert await asyncio.to_thread(main) == 0
+
+    assert await _statuses(db_session) == {
+        seeded["ended"]: EXPIRED,
+        seeded["also_ended"]: EXPIRED,
+        seeded["payable"]: PENDING,
+        seeded["paid"]: CONFIRMED,
+    }
+    assert await _audited(db_session) == [
+        (str(seeded["ended"]), SYSTEM_ACTOR),
+        (str(seeded["also_ended"]), SYSTEM_ACTOR),
+    ]
+    output = capsys.readouterr()
+    assert re.findall(r"\d+", output.out) == ["2"]
+    assert output.err == ""
+
+
+async def test_a_second_run_finds_nothing_and_still_exits_zero(db_session, seeded, capsys):
+    """Edge case: the run ten minutes later expires nothing, audits nothing and is no failure."""
+    assert await asyncio.to_thread(main) == 0
+    capsys.readouterr()
+
+    assert await asyncio.to_thread(main) == 0
+
+    assert len(await _audited(db_session)) == 2
+    assert re.findall(r"\d+", capsys.readouterr().out) == ["0"]
+
+
+async def test_the_job_needs_the_database_url_alone_and_prints_one_line(db_session, seeded):
+    """Edge case (condition 2 of David): with every web app secret empty, the job does its work.
+
+    The suite's environment carries every secret (root conftest.py), so only a child process
+    shows an import or a call that builds Settings: an empty secret fails its validation. Its
+    output is one line with the count: no statement is echoed.
+    """
+    completed = await asyncio.to_thread(_run, **dict.fromkeys(WEB_APP_SECRETS, ""))
+
+    assert completed.returncode == 0, completed.stderr
+    assert re.fullmatch(r"\D*2\n", completed.stdout)
+    assert completed.stderr == ""
+    assert len(await _audited(db_session)) == 2
+
+
+async def test_a_run_that_fails_exits_with_one_and_stores_nothing(db_session, seeded):
+    """Unhappy path: the audit table is gone; the job sees a failure and nothing has expired."""
+    before = await _statuses(db_session)
+    await db_session.execute(text("DROP TABLE audit_logs"))
+    await db_session.commit()
+
+    completed = await asyncio.to_thread(_run)
+
+    assert completed.returncode == 1
+    assert completed.stdout == ""
+    assert "OperationalError" in completed.stderr
+    assert await _statuses(db_session) == before
+
+
+def test_a_run_without_a_database_url_exits_with_one() -> None:
+    """Unhappy path: the job was created without its variable; the error names the field."""
+    completed = _run(DATABASE_URL="")
+
+    assert completed.returncode == 1
+    assert completed.stdout == ""
+    assert "database_url" in completed.stderr
+
+
+def test_the_module_exits_with_the_code_of_main(
+    database_url: str, monkeypatch: pytest.MonkeyPatch
+) -> None:
+    """Edge case: python -m app.cli.expire_reservations, on a database with no reservation."""
+    monkeypatch.delitem(sys.modules, "app.cli.expire_reservations")
+
+    with pytest.raises(SystemExit) as exc_info:
+        runpy.run_module("app.cli.expire_reservations", run_name="__main__")
+
+    assert exc_info.value.code == 0
+
+
+def test_the_name_the_job_runs_is_the_command() -> None:
+    """Edge case: pyproject.toml declares expire-reservations, and it resolves to main.
+
+    Read from the file and not from the installed metadata, which an editable install keeps as
+    it was on the day it was made.
+    """
+    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
+
+    target = EntryPoint("expire-reservations", project["scripts"]["expire-reservations"], "")
+
+    assert target.load() is main
~~~~

### Anexo D — fase D

~~~~diff
diff --git a/README.es.md b/README.es.md
index 9fd54bb..511fc88 100644
--- a/README.es.md
+++ b/README.es.md
@@ -67,7 +67,7 @@ La arquitectura impone estrictamente la **Separación de Responsabilidades (SoC)
  ┣ 📂 alembic/           # Scripts y control de versiones de la base de datos
  ┣ 📂 app/               # Código fuente principal de la aplicación
  ┃ ┣ 📂 api/             # Enrutadores (Slim Controllers) e Inyección de Dependencias
- ┃ ┣ 📂 cli/             # Comandos de operador que se ejecutan con `python -m` (segundo adaptador junto al HTTP)
+ ┃ ┣ 📂 cli/             # Comandos que ejecuta un operador o un planificador (segundo adaptador junto al HTTP)
  ┃ ┣ 📂 core/            # Configuraciones globales, seguridad (JWT), clientes de almacenamiento y correos
  ┃ ┣ 📂 db/              # Directorio central de metadatos (SQLAlchemy 2.0 DeclarativeBase)
  ┃ ┣ 📂 models/          # Entidades y mapeo relacional (ORM)
@@ -98,6 +98,51 @@ La arquitectura impone estrictamente la **Separación de Responsabilidades (SoC)
 | **Pruebas (STG)** | `staging` | `[https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net)`<br> |
 | **Producción (MAIN)** | `main` | `[https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net)`<br> |
 
+### Tarea programada: vencer las reservas sin pagar
+
+Cada 10 minutos, un job de Azure Container Apps ejecuta `expire-reservations`, aparte de la Web App: marca `expired` toda reserva `pending` cuyo plazo para pagar terminó, con una fila de auditoría de autor `system` (ADR-0032). Un operador crea un job por entorno, cuando el CD ya migró allí el esquema de reservas y publicó una imagen que trae el comando (hoy, solo `develop`); no es un paso del CD. Desde Azure Cloud Shell, en Bash, bloque a bloque:
+
+1. El entorno de Container Apps, uno para todos los jobs. Sin `--environment-mode`, Azure crea uno "express", que no admite jobs.
+
+```bash
+RG="<grupo-de-recursos>"
+az containerapp env create --name env-ecotur-jobs --resource-group "$RG" \
+  --location canadacentral --logs-destination none --environment-mode WorkloadProfiles \
+  --query properties.provisioningState -o tsv
+```
+
+2. La `DATABASE_URL` de la Web App de ese entorno (con `ssl=`, nunca `sslmode=`): se pega y se pulsa Enter; no se muestra nada.
+
+```bash
+read -rs DBURL
+```
+
+3. El job. Para otro entorno cambian su nombre, la etiqueta de la imagen y la URL.
+
+```bash
+az containerapp job create --name job-expire-reservations-dev --resource-group "$RG" \
+  --environment env-ecotur-jobs --trigger-type Schedule --cron-expression "*/10 * * * *" \
+  --replica-timeout 300 --replica-retry-limit 0 \
+  --image "docker.io/daldeoscoder/ecotur-api:develop" --cpu 0.25 --memory 0.5Gi \
+  --secrets "db-url=$DBURL" --env-vars "DATABASE_URL=secretref:db-url" \
+  --command expire-reservations --query properties.provisioningState -o tsv
+unset DBURL
+```
+
+4. Su historial. Nadie recibe un aviso cuando una corrida falla: aquí dice `Failed`.
+
+```bash
+az containerapp job execution list --name job-expire-reservations-dev --resource-group "$RG" -o table
+```
+
+Poco después de cada corrida, esta cuenta da 0:
+
+```sql
+SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now();
+```
+
+El entorno y un job con esta imagen, este tamaño y este secreto se crearon y se corrieron con disparo manual (15 dic 2026); el disparo `Schedule`, su cron (en UTC), `expire-reservations` como comando del job y el paso 4 no se habían corrido en Azure al escribir esto. Los registros están apagados, así que una corrida fallida no deja salida: para ver el error se corre el comando a mano (`docker run --rm -e DATABASE_URL=... <imagen> expire-reservations` o, en local, `python -m app.cli.expire_reservations`). Si el job se detiene, ninguna respuesta de la API es falsa: todo lector decide por la hora (ADR-0028), y la siguiente creación marca lo que haya vencido.
+
 ---
 
 ## Stack Tecnológico
@@ -239,7 +284,7 @@ La respuesta (201) es la reserva `pending`, con la `cedula` del turista, el prec
 * **`GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31`**: Las reservas de la plataforma, de la más nueva a la más antigua, con cinco filtros opcionales que se combinan: `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` o `live`), el día del servicio (`date_from`, `date_to`) y el día de creación (`created_from`, `created_to`) (Solo Admins/Superadmins). Un filtro que no se usa no se envía: vacío responde 422, y `cedula` vacía, `[]`.
 * **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: Cuántas reservas hay en cada estado; sin período, todas (Solo Admins/Superadmins).
 
-Todo listado y todo conteo muestra el estado real: una reserva `pending` cuyo plazo para pagar terminó es `expired`, la haya marcado ya una creación o no (ADR-0028). Los listados se paginan con `limit` (20 por defecto, de 1 a 100) y `offset`. Cada reserva lleva `service_id` y `service_name`, el nombre actual del paquete, también si está inactivo o en la papelera; el listado del admin muestra además la `cedula` de cada turista y `tourist_deleted_at`, nunca el id de la cuenta; un filtro que no encuentra nada responde `[]`. Un día de creación es un día de Colombia, y un rango que termina antes de empezar responde 422.
+Todo listado y todo conteo muestra el estado real: una reserva `pending` cuyo plazo para pagar terminó es `expired`, la haya marcado ya una creación o la tarea programada, o no (ADR-0028). Los listados se paginan con `limit` (20 por defecto, de 1 a 100) y `offset`. Cada reserva lleva `service_id` y `service_name`, el nombre actual del paquete, también si está inactivo o en la papelera; el listado del admin muestra además la `cedula` de cada turista y `tourist_deleted_at`, nunca el id de la cuenta; un filtro que no encuentra nada responde `[]`. Un día de creación es un día de Colombia, y un rango que termina antes de empezar responde 422.
 
 ---
 
diff --git a/README.md b/README.md
index c148815..4d6f36a 100644
--- a/README.md
+++ b/README.md
@@ -67,7 +67,7 @@ The architecture strictly enforces the **Separation of Concerns (SoC)** through
  ┣ 📂 alembic/           # Database version control and scripts
  ┣ 📂 app/               # Main application source code
  ┃ ┣ 📂 api/             # Routers (Slim Controllers) and Dependency Injection
- ┃ ┣ 📂 cli/             # Operator commands run with `python -m` (a second adapter next to HTTP)
+ ┃ ┣ 📂 cli/             # Commands run by an operator or a scheduler (a second adapter next to HTTP)
  ┃ ┣ 📂 core/            # Global configs, security (JWT), storage clients, and emails
  ┃ ┣ 📂 db/              # Central metadata directory (SQLAlchemy 2.0 DeclarativeBase)
  ┃ ┣ 📂 models/          # Entities and relational mapping (ORM)
@@ -98,6 +98,51 @@ The architecture strictly enforces the **Separation of Concerns (SoC)** through
 | **Staging (STG)** | `staging` | `[https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net)`<br> |
 | **Production (MAIN)** | `main` | `[https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net)`<br> |
 
+### Scheduled task: expire unpaid reservations
+
+Every 10 minutes an Azure Container Apps job runs `expire-reservations`, apart from the Web App: it marks `expired` every `pending` reservation whose payment window ended, with an audit row by `system` (ADR-0032). An operator creates one job per environment, once the CD has migrated the reservations schema there and published an image that carries the command (today, only `develop`); it is not a step of the CD. From Azure Cloud Shell, in Bash, block by block:
+
+1. The Container Apps environment, one for all the jobs. Without `--environment-mode`, Azure creates an "express" one, which does not admit jobs.
+
+```bash
+RG="<resource-group>"
+az containerapp env create --name env-ecotur-jobs --resource-group "$RG" \
+  --location canadacentral --logs-destination none --environment-mode WorkloadProfiles \
+  --query properties.provisioningState -o tsv
+```
+
+2. The `DATABASE_URL` of that environment's Web App (with `ssl=`, never `sslmode=`): paste it and press Enter; nothing is shown.
+
+```bash
+read -rs DBURL
+```
+
+3. The job. For another environment, change its name, the tag of the image and the URL.
+
+```bash
+az containerapp job create --name job-expire-reservations-dev --resource-group "$RG" \
+  --environment env-ecotur-jobs --trigger-type Schedule --cron-expression "*/10 * * * *" \
+  --replica-timeout 300 --replica-retry-limit 0 \
+  --image "docker.io/daldeoscoder/ecotur-api:develop" --cpu 0.25 --memory 0.5Gi \
+  --secrets "db-url=$DBURL" --env-vars "DATABASE_URL=secretref:db-url" \
+  --command expire-reservations --query properties.provisioningState -o tsv
+unset DBURL
+```
+
+4. Its history. Nobody is alerted when a run fails: here it says `Failed`.
+
+```bash
+az containerapp job execution list --name job-expire-reservations-dev --resource-group "$RG" -o table
+```
+
+Shortly after each run, this count is 0:
+
+```sql
+SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now();
+```
+
+The environment and a job with this image, size and secret were created and run with a manual trigger (15 Dec 2026); the `Schedule` trigger, its cron (in UTC), `expire-reservations` as the job's command and step 4 had not been run in Azure when this was written. The logs are off, so a failed run leaves no output: run the command by hand to see its error (`docker run --rm -e DATABASE_URL=... <image> expire-reservations`, or locally `python -m app.cli.expire_reservations`). If the job stops, no answer of the API is wrong: every reader decides by the clock (ADR-0028), and the next booking marks what is overdue.
+
 ---
 
 ##  Tech Stack
@@ -242,7 +287,7 @@ The answer (201) is the `pending` reservation, with the tourist's `cedula`, the
 * **`GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31`**: The platform's reservations, newest first, with five optional filters that combine: `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` or `live`), the day of the service (`date_from`, `date_to`) and the day of creation (`created_from`, `created_to`) (Admins/Superadmins Only). A filter not in use is not sent: an empty one answers 422, and an empty `cedula`, `[]`.
 * **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: How many reservations have each status; without a period, all of them (Admins/Superadmins Only).
 
-Every listing and count shows the real status: a `pending` reservation whose payment window ended is `expired`, whether or not a booking has marked it yet (ADR-0028). Listings page with `limit` (20 by default, 1 to 100) and `offset`. Each reservation carries `service_id` and `service_name`, the package's current name, also when it is inactive or in the recycle bin; the admin's listing also shows each tourist's `cedula` and `tourist_deleted_at`, never the account's id; a filter that matches nothing answers `[]`. A day of creation is a day in Colombia, and a range that ends before it starts answers 422.
+Every listing and count shows the real status: a `pending` reservation whose payment window ended is `expired`, whether or not a booking or the scheduled task has marked it yet (ADR-0028). Listings page with `limit` (20 by default, 1 to 100) and `offset`. Each reservation carries `service_id` and `service_name`, the package's current name, also when it is inactive or in the recycle bin; the admin's listing also shows each tourist's `cedula` and `tourist_deleted_at`, never the account's id; a filter that matches nothing answers `[]`. A day of creation is a day in Colombia, and a range that ends before it starts answers 422.
 
 ---
 
~~~~

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador (`aab0d3d`): de sus
> 1625 líneas solo cambia la línea **Estado** de la cabecera. Los Anexos se extraen del tramo anterior a esta sección.
> E1 rige sobre el cuerpo del plan donde difieran. Ninguna enmienda de esta sección mueve un Anexo, una cifra ni un
> comando: el plan no vuelve al planificador (regla del retoque, README de sesiones).

### E1 — Decisiones de David sobre P1 a P6 y aprobación del plan (David, 16 dic 2026, 09:20; recibida por la sesión Mentor a las 09:25)

Literal:

~~~~
Sobre el plan de BE-82 (David, 16 dic, 09:20):

- Confirmo las dos consecuencias: P1 (b) y P1 (d) quedan fuera.
- Las seis propuestas, como las recomienda el plan: P1 (a), P2 (a), P3 (a), P4 (a), P5 (a) y
  P6 (a).
- Confirmo que el job de cada entorno lo crea un operador a mano en Cloud Shell, y no el CD.
- En P6: anota como residual revisar el tope de 300 segundos al crear los jobs de `staging` y
  de `main`.

Antes de aprobar, una comprobación sobre P3 (a), que deja los fallos sin capturar. C5 pide que
el comando no imprima ningún secreto. Corre el comando en una copia con una `DATABASE_URL` mal
escrita y con otra bien formada pero con la clave errónea, y dime si la salida muestra la URL
o la clave. Si no muestra nada de eso, apruebo el plan con este mismo mensaje. Si lo muestra,
tráeme qué cambia.

Una pregunta: ¿alguien corrió ya un job de tipo `Schedule`? Si no, dime si ADR-0032 lo deja
escrito como probado o como leído.
~~~~

Las notas que siguen son de la sesión Mentor (escritas a las 09:28, hora de `date`).

1. **La condición de la aprobación se cumple: la salida no muestra la URL ni la clave** (nota 5, medida). Con este
   mensaje queda aprobado el plan y aceptado ADR-0032, que escribe la fase A.
2. **Qué versión aprueba.** El plan tal como llegó (`aab0d3d`; sha256 del archivo, primeros doce: `27c694731b76`),
   con las seis propuestas en la opción (a), que es la que implementan los Anexos. Las dos consecuencias que David
   confirma: P1 (b) queda fuera por su condición 2 (el job recibe solo `DATABASE_URL`; medida, `1 failed, 1246
   passed`) y P1 (d), porque el `commit()` es del servicio y no de un adaptador (ADR-0030, punto 2 y alternativa 3).
   Que el job de cada entorno lo crea un operador y no el CD (ADR-0032, punto 4, en el Anexo A) deja de ser una
   lectura de la sesión Mentor del 15 dic (B3 de la adenda): es decisión de David.
3. **`<fecha>` es `16 dic 2026`.** Aparece tres veces, una en cada archivo del Anexo A (la línea **Estado** de
   ADR-0032 y las líneas de estado de ADR-0002 y de ADR-0028). La fase A la sustituye después de aplicar su Anexo.
   Medido por la sesión en una copia: tras la sustitución, `grep -c "<fecha>"` da 0, 0 y 0, y
   `scripts/check.py --no-tests` sale con 0. El commit de A es el Anexo A con esas tres sustituciones y nada más.
4. **Residual nuevo, R6 (David):** al crear los jobs de `staging` y de `main`, revisar el tope de 300 segundos por
   ejecución (`--replica-timeout`; P6 d medía 120). No cambia el job de `develop` ni ningún texto de los Anexos. Lo
   recoge la sesión de cierre junto a R3 (la fila BE-82 y el paso posterior a cada promoción, CONTEXT §8, punto 2).
5. **La comprobación de P3 (a), medida por la sesión Mentor** (Linux, CPython 3.14.10; copia de la fase C sin `.env`;
   el comando como proceso hijo, `python -m app.cli.expire_reservations`, con `env -i` y solo `PATH` y
   `DATABASE_URL`; la clave de cada URL lleva un centinela, y se busca en la salida estándar y en la de errores el
   centinela, el usuario, el host y el comienzo `postgresql+` de la URL):

   | `DATABASE_URL` | Salida | Última línea del error | ¿URL o clave? |
   |---|---|---|---|
   | sin esquema (`usuario:clave@host:5432/base`) | exit 1 | `ArgumentError: Could not parse SQLAlchemy URL from given URL string` | no |
   | falta una barra (`postgresql+asyncpg:/…`) | exit 1 | la misma | no |
   | driver mal escrito (`postgresql+asyncpgg://…`) | exit 1 | `NoSuchModuleError: Can't load plugin: sqlalchemy.dialects:postgresql.asyncpgg` | no; muestra el esquema mal escrito |
   | `postgres://…` | exit 1 | `NoSuchModuleError: Can't load plugin: sqlalchemy.dialects:postgres` | no |
   | sin `+asyncpg` | exit 1 | `ModuleNotFoundError: No module named 'psycopg2'` | no |
   | puerto no numérico | exit 1 | `ValueError: invalid literal for int() with base 10: 'puerto'` | no; muestra el puerto mal escrito |
   | con `sslmode=` | exit 1 | `TypeError: connect() got an unexpected keyword argument 'sslmode'` | no |
   | un parámetro desconocido (`?clave=…`) | exit 1 | `TypeError: connect() got an unexpected keyword argument 'clave'` | no; muestra el nombre del parámetro, no su valor |
   | la clave con una `@` sin escapar | exit 1 | `socket.gaierror: [Errno -2] Name or service not known` | no |
   | host que no existe | exit 1 | la misma | no |
   | puerto cerrado | exit 1 | `ConnectionRefusedError: [Errno 111] Connect call failed ('127.0.0.1', 1)` | no; muestra la dirección y el puerto |
   | **bien formada, clave errónea** (PostgreSQL 16.2 real, con `scram-sha-256`) | exit 1 | `asyncpg.exceptions.InvalidPasswordError: password authentication failed for user "usuariox"` | **no; muestra el usuario de la base** |
   | bien formada, sin clave | exit 1 | la misma | no; muestra el usuario |
   | usuario que no existe | exit 1 | `… password authentication failed for user "otrousuario"` | no; muestra el usuario |
   | base que no existe | exit 1 | `asyncpg.exceptions.InvalidCatalogNameError: database "noexiste" does not exist` | no; muestra el nombre de la base |
   | correcta, contra ese PostgreSQL con el esquema creado | exit 0 | `Reservas vencidas: 0` (una línea) | no |

   **En ninguna de las dieciséis aparece la clave ni la URL.** Lo que sí aparece, y David tiene que saber antes de
   commitear esta enmienda: **el nombre del usuario de la base,** cuando PostgreSQL rechaza la clave; el nombre de
   la base, cuando no existe; y la dirección y el puerto, cuando nadie escucha. Los trae el mensaje del servidor o
   del sistema, no el comando. En Azure los registros del entorno están en `none` (B5): esa salida solo la ve quien
   corre el comando a mano. La traza de Python muestra líneas de código, no valores. **Límites:** el PostgreSQL de
   la sonda es uno propio de la sesión (el 16.2 que trae el paquete `pgserver` de PyPI, en la VM, sin datos y
   apagado al terminar), no el de David ni uno de Azure; no se probó TLS, ni una URL de Azure real.
6. **La pregunta de David: nadie ha corrido un job de tipo `Schedule`.** Su prueba del 15 dic fue con disparo manual
   y el grupo de recursos se borró (Adenda 2 de la verificación). **ADR-0032 lo deja escrito como leído y no
   probado** (Anexo A, sección Evidencia, `plan.md:795-797`): "**No probado al escribir este ADR:** un job de tipo
   `Schedule`. Sus banderas salen de la documentación de Azure, leída en extracto; lo prueba el paso de Azure del
   plan, después del merge." Los README lo dicen igual (Anexo D). Su punto 2 ("corre en un Azure Container Apps Job
   de tipo Schedule") es la decisión B1, no una afirmación de que se corrió.
7. **Contraste de la sesión Mentor sobre esta versión** (bitácora `2026-12-16`, tramo de las 08:47; Linux, copias
   `git archive` de `db566af`): los cuatro Anexos aplican; el RED y el GREEN de B y de C, la compuerta de cada fase
   y los comandos 1 a 13 de la Verificación final dan las cifras de este plan; estado final, `1247 passed, 60
   warnings` y `TOTAL 1626 10 250 6 99.15%`. Sin correcciones de dictado. Dos sondas añadidas: con un `.env` en la
   raíz, como en el árbol de David, ningún test del plan llega a la base que ese `.env` nombra; y
   `expire-reservations` corre en Linux tras una instalación como la del `Dockerfile:11`. **Para el ejecutor y el
   auditor de C:** los tres tests que lanzan el comando como proceso hijo corren con el `.env` de David presente y
   no lo leen, porque el entorno del proceso gana (`conftest.py` de la raíz).
8. **Los bloques "Entrar" de PG1 y PG2** (`plan.md:385-386`) están en `docs/deuda/BE-17/plan.md:981`. La sesión
   Mentor se los da a David enteros antes de PG1.
9. **Si Windows bloquea una librería compilada de la compuerta** (`DLL load failed`), la corrida se repite, sin
   `--soft` y sin aceptar la fase en rojo (fila AF-17 del backlog).
10. **La aprobación se da también en la sesión de Claude Code,** remitiendo a la línea **Estado** de la cabecera y a
    esta enmienda.

### E2 — Un addendum a ADR-0032 por el opcional de la auditoría de A: tres frases de ADR-0028 (David, 16 dic 2026, 10:01)

Literal: "b y si, incluyte la tercera frase". Responde a las tres opciones que la sesión Mentor le llevó sobre el
opcional de la auditoría de la fase A (`gaps.md:6-12`): (a) dejarlo como residual; (b) corregirlo ya, con un addendum
a ADR-0032 y la línea de estado de ADR-0028; (c) un ADR nuevo. Y a su pregunta de si el addendum incluye una tercera
frase, que la sesión halló al leer el hallazgo y el auditor no listaba.

Las notas que siguen son de la sesión Mentor (escritas a las 10:02, hora de `date`).

1. **Qué corrige.** ADR-0032 supersede de ADR-0028 "la primera frase de su punto 8 […] y su alternativa 4" y declara
   vigente el resto. Con la tarea, otras tres frases de ADR-0028 dejan de ser exactas: `:64` ("Entre el vencimiento y
   la siguiente creación la tabla dice `pending`"), `:66` ("El vencimiento solo queda escrito cuando la creación que
   lo hizo se confirma") y `:70` ("La fila se escribe cuando una creación la descubre, que puede ser horas después").
   La lista corta venía de B7 de la adenda, que escribió la sesión Mentor del 15 dic; lo que David dijo ese día fue
   "ya hay tarea programada y se debe reflejar esa realidad".
2. **Por qué un addendum y no un ADR nuevo** (David): corrige una omisión de la línea "Supersede parcialmente" y no
   cambia la decisión (ADR-0009, punto 2); que la tarea marca y audita ya lo dicen los puntos 1 y 5 de ADR-0032. Va
   delimitado como pide el addendum de ADR-0009 del 1 dic.
3. **Qué se escribe, y quién.** Lo escribe la sesión Mentor en el árbol y lo commitea David; ningún agente lo aplica.
   - `docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md`: 29 líneas al final (de la `:105` a la
     `:133`): la línea horizontal, `## Addendum — 16 dic 2026 (David; bitácora `2026-12-16`)`, cómo se leen las tres
     frases desde ADR-0032 y `*Fin del addendum del 16 dic 2026.*`. Sus 104 líneas anteriores no cambian.
   - `docs/adr/0028-…-sin-pagar.md`: solo su línea de estado (`:3-6`, antes `:3-5`), que nombra además "tres frases
     de los puntos 8 y 9 que cuentan solo con la creación para marcar y auditar un vencimiento". Las líneas que el
     auditor citó como `:64` y `:70` pasan a ser `:65` y `:71`.
4. **Cuándo.** Después de la auditoría de A (`2351bed`) y antes de la fase B. Commit, de David:

   ```
   docs(adr): add an addendum to ADR-0032 on three sentences of ADR-0028

   The audit of phase A found that ADR-0032 superseded one sentence of
   point 8 of ADR-0028 and declared the rest in force, while three more
   sentences of its points 8 and 9 count on a booking alone to mark and
   audit an expiry. With the scheduled task they are no longer exact.

   An accepted ADR is not edited (ADR-0009): the addendum says how those
   sentences read since ADR-0032, without changing its decision, and the
   status line of ADR-0028 names them.
   ```
5. **Medido por la sesión** (Linux, copia `git archive` de `ea262f2` con los dos archivos ya cambiados):
   `scripts/check.py --no-tests`, exit 0 y `Documentación coherente`; el comando 11 de la Verificación final sigue
   dando `1`, `1` y `1`, y el 12, `0`, `0` y `0`; los Anexos B, C y D aplican encima sin error. El comando 14 sigue
   en 13 archivos: los dos que cambian ya estaban en la cuenta. Ningún `.py` cambia: la suite no se repitió.
6. **Lo que verán los auditores de B, C y D:** en `docs/adr`, respecto del Anexo A con su fecha, solo esos dos
   archivos, con el commit de la nota 4; en `plan.md`, respecto de `507cec1`, solo esta enmienda. Ningún Anexo, cifra
   ni comando del plan cambia, así que no vuelve al planificador.
7. **El opcional de la fase A queda atendido** con ese commit; no pasa a Residuales.

### E3 — El docstring de `UnitOfWork`, por el opcional de la auditoría de B (David, 16 dic 2026, 10:47)

Literal: "b, escribe e3 en el plan... y por que parche para mi? si es algo que yo deba leer prefiero que me lo
traigas, lo leo, y despues te autorizo a que lo cloques donde deba ir". Responde a las dos opciones que la sesión
Mentor le llevó sobre el opcional de la auditoría de la fase B (`gaps.md:65-70`): (a) dejarlo como residual; (b)
corregirlo ya. La sesión había propuesto dejarle el parche en un archivo para que lo aplicara él con `git apply`.

Las notas que siguen son de la sesión Mentor (escritas a las 10:48, hora de `date`).

1. **Qué corrige.** El docstring de `app/repositories/unit_of_work.py` habla solo de la transacción de una petición
   (`:1`, `:11` y `:14` en `e9afb0c`). Desde la fase B, `expire_overdue_reservations` confirma con una `UnitOfWork`
   sin que haya petición, y desde la fase C la llama el comando, con una sesión que abre él y no `get_db`. Buscado
   por la sesión en `audit_service.py`, `audit_repository.py`, `reservation_repository.py` y `availability_rules.py`:
   no hay otra frase así.
2. **El parche** (un archivo, +4 −3; ninguna línea de código):

   ```diff
   diff --git a/app/repositories/unit_of_work.py b/app/repositories/unit_of_work.py
   index 8778917..16a60cd 100644
   --- a/app/repositories/unit_of_work.py
   +++ b/app/repositories/unit_of_work.py
   @@ -1,4 +1,4 @@
   -"""The transaction of one request, ended by the service that writes (ADR-0030)."""
   +"""The transaction of one request or command run, ended by the service that writes (ADR-0030)."""
    
    from sqlalchemy.ext.asyncio import AsyncSession
    
   @@ -8,10 +8,11 @@ class UnitOfWork:
    
        The repositories born under ADR-0030 add and flush, and never commit: the service that
        writes decides when its writes end, so several of them (expire, insert, audit) are stored
   -    together or not at all. It wraps the session the request's repositories share (get_db).
   +    together or not at all. It wraps the session those repositories share: the request's
   +    (get_db), or the one a command opens for its run (ADR-0032).
    
        Attributes:
   -        db: The request's session.
   +        db: The session of the request, or of the command run.
        """
    
        def __init__(self, db: AsyncSession) -> None:
   ```
3. **Quién lo coloca** (David, 10:47): David lo lee, autoriza a la sesión Mentor a escribirlo en el árbol y lo
   commitea él. Ningún agente del flujo lo aplica.
4. **Cuándo.** Después de la auditoría de B (`5e47be7`) y antes de la fase C. Commit, de David:

   ```
   docs(repositories): say that a command run also ends its transaction

   The docstring of UnitOfWork spoke of the transaction of one request
   only. Since BE-82 the scheduled task ends its own with it, over a
   session the command opens instead of get_db (ADR-0032). The audit of
   phase B found it. No line of code changes.
   ```
5. **Lo único que se mueve en el plan: el comando 14 de la Verificación final** (`plan.md:623-624`), que cuenta los
   archivos tocados: da **14** y no 13 (`docs/adr` 3, `app` **6**, `tests` 2, `pyproject.toml`, README 2). Los "13
   archivos" de la Regla de alcance (`plan.md:241`) son 14 con este. Los demás comandos, los criterios de aceptación
   de C y de D y todas las cifras siguen como están.
6. **Medido por la sesión** (Linux, copias `git archive` de `93c1f5f` con el parche). Sobre el estado de B:
   compuerta, exit 0, `97 files already formatted`, mypy 92, `4 kept`, `1240 passed, 60 warnings`,
   `TOTAL 1604 10 248 6 99.14%`. Con los Anexos C y D encima, que aplican sin error: exit 0, `99 files already
   formatted`, mypy 94, `1247 passed, 60 warnings`, `TOTAL 1626 10 250 6 99.15%`. Entre la copia limpia y ese estado
   final difieren 14 archivos. La línea más larga del archivo tiene 97 columnas; una primera redacción de la línea 1,
   de 101, la rechazó ruff (E501) y se descartó antes de traerla.
7. **Lo que verán los auditores de C y de D:** `app/repositories/unit_of_work.py` cambia en el commit de la nota 4,
   fuera de los Anexos; en `plan.md`, respecto de `507cec1`, solo E2 y E3. No vuelve al planificador.
8. **El opcional de la fase B queda atendido** con ese commit; no pasa a Residuales.

### E4 — El test de "una sola línea" comprueba que sea una, por el opcional de la auditoría de C (David, 16 dic 2026, 12:09)

Literal: "si no hay ninguna buena razon en contra de solucionarlo con una enmienda corta como en las 2 ocaciones
anteriores, entonces se soluciona con enmienda corta". Lo dice al traer el opcional de la auditoría de la fase C
(`gaps.md:139-147`).

Las notas que siguen son de la sesión Mentor (escritas a las 12:11, hora de `date`).

1. **Qué corrige.** `test_the_job_needs_the_database_url_alone_and_prints_one_line`
   (`tests/test_expire_reservations_command.py:159`) afirma en su nombre y en su docstring que la salida es una
   línea, y su patrón, `\D*2\n` (`:169`), acepta varias: `\D` incluye el salto de línea. El comando imprime una
   sola; lo flojo es el test, que viene del Anexo C, literal.
2. **La sesión no halló ninguna razón en contra.** El patrón nuevo sigue sin afirmar sobre texto en español
   (AGENTS §5), no mueve ninguna cifra y no toca el comando.
3. **El parche** (un archivo, +1 −1):

   ```diff
   --- a/tests/test_expire_reservations_command.py
   +++ b/tests/test_expire_reservations_command.py
   @@ -166,7 +166,7 @@ async def test_the_job_needs_the_database_url_alone_and_prints_one_line(db_sessi
        completed = await asyncio.to_thread(_run, **dict.fromkeys(WEB_APP_SECRETS, ""))
    
        assert completed.returncode == 0, completed.stderr
   -    assert re.fullmatch(r"\D*2\n", completed.stdout)
   +    assert re.fullmatch(r"[^\d\n]*2\n", completed.stdout)
        assert completed.stderr == ""
        assert len(await _audited(db_session)) == 2
    
   ```
4. **Quién lo coloca:** como en E3, David lo lee, autoriza a la sesión Mentor a escribirlo en el árbol y lo commitea
   él. Ningún agente del flujo lo aplica.
5. **Cuándo.** Después de la auditoría de C (`afb9f0c`) y antes de la fase D. No depende de PG1 ni de PG2. Commit, de
   David:

   ```
   test(cli): check that expire-reservations prints a single line

   The test that promises one line of output matched it with \D*2\n, and
   \D takes a line break as well: a command printing two more lines kept
   the seven tests of the module green. The audit of phase C found it.
   The pattern now excludes line breaks. The command does not change.
   ```
6. **Medido por la sesión** (Linux, copias `git archive` de `afb9f0c`). Con el parche: compuerta, exit 0, `99 files
   already formatted`, mypy 94, `4 kept`, `1247 passed, 60 warnings`, `TOTAL 1626 10 250 6 99.15%`: las cifras de C.
   Un mutante que imprime dos líneas más antes de la cuenta (el del auditor): con el test como estaba, `7 passed`
   en el módulo; con el parche, `1 failed, 6 passed`, y cae ese test. MC1 (`echo=True`) sigue cayendo: `2 failed,
   5 passed` en el módulo. El Anexo D aplica encima sin error.
7. **Nada más se mueve:** ni cifras, ni comandos de la Verificación final (el 14 sigue en 14: el archivo ya estaba
   en la cuenta), ni el criterio de D. No vuelve al planificador.
8. **Lo que verá el auditor de D:** `tests/test_expire_reservations_command.py` cambia en el commit de la nota 5,
   fuera del Anexo C; en `plan.md`, respecto de `507cec1`, solo E2, E3 y E4.
9. **El opcional de la fase C queda atendido** con ese commit; no pasa a Residuales.

### E5 — Los README definen `RG` en cada sesión de Cloud Shell, por el opcional de la auditoría de D (David, 16 dic 2026, 16:37)

Literal: "si no hay razon de peso para hacer algo distinto, que se corrija como los opcionales anteriores (por favor
detenme si eso no tiene sentido)". Lo dice al traer el opcional de la auditoría de la fase D (`gaps.md:221-227`), que el
auditor proponía atender con R2, después del paso de Azure.

Las notas que siguen son de la sesión Mentor (escritas a las 16:39, hora de `date`).

1. **Qué corrige.** En los dos README, `RG` se define dentro del bloque del paso 1 (`README.md:108`,
   `README.es.md:108`), que se hace una sola vez para todos los jobs, y la usan los pasos 3 y 4 (`:123` y `:135`).
   Quien abra otra sesión de Cloud Shell para crear el job de otro entorno o para mirar el historial correría esos
   bloques con el grupo vacío. A David se le cerró una sesión así el 15 dic (`docs/bitacora/2026-12-15.md:717`).
2. **La sesión no halló una razón de peso en contra, y sí una diferencia con E2, E3 y E4 que David tiene que saber:**
   este arreglo llega **después de la última auditoría,** la que corrió la Verificación final (`gaps.md`, auditoría
   de D: los quince comandos, como se esperaba). No toca código ni tests, y los README no los leen ni la suite ni
   `check_docs.py`; lo mide la sesión sobre el estado final (nota 6). No se repite la auditoría de D, salvo que
   David lo pida.
3. **El parche** (dos archivos, +6 −1 cada uno; los bloques de `az` no cambian):

   ```diff
   diff --git a/README.md b/README.md
   index 4d6f36a..96144d2 100644
   --- a/README.md
   +++ b/README.md
   @@ -102,10 +102,15 @@ The architecture strictly enforces the **Separation of Concerns (SoC)** through
    
    Every 10 minutes an Azure Container Apps job runs `expire-reservations`, apart from the Web App: it marks `expired` every `pending` reservation whose payment window ended, with an audit row by `system` (ADR-0032). An operator creates one job per environment, once the CD has migrated the reservations schema there and published an image that carries the command (today, only `develop`); it is not a step of the CD. From Azure Cloud Shell, in Bash, block by block:
    
   -1. The Container Apps environment, one for all the jobs. Without `--environment-mode`, Azure creates an "express" one, which does not admit jobs.
   +In every Cloud Shell session, before any step (its variables are lost when it closes):
    
    ```bash
    RG="<resource-group>"
   +```
   +
   +1. The Container Apps environment, one for all the jobs: it is created once. Without `--environment-mode`, Azure creates an "express" one, which does not admit jobs.
   +
   +```bash
    az containerapp env create --name env-ecotur-jobs --resource-group "$RG" \
      --location canadacentral --logs-destination none --environment-mode WorkloadProfiles \
      --query properties.provisioningState -o tsv
   diff --git a/README.es.md b/README.es.md
   index 511fc88..98096e5 100644
   --- a/README.es.md
   +++ b/README.es.md
   @@ -102,10 +102,15 @@ La arquitectura impone estrictamente la **Separación de Responsabilidades (SoC)
    
    Cada 10 minutos, un job de Azure Container Apps ejecuta `expire-reservations`, aparte de la Web App: marca `expired` toda reserva `pending` cuyo plazo para pagar terminó, con una fila de auditoría de autor `system` (ADR-0032). Un operador crea un job por entorno, cuando el CD ya migró allí el esquema de reservas y publicó una imagen que trae el comando (hoy, solo `develop`); no es un paso del CD. Desde Azure Cloud Shell, en Bash, bloque a bloque:
    
   -1. El entorno de Container Apps, uno para todos los jobs. Sin `--environment-mode`, Azure crea uno "express", que no admite jobs.
   +En cada sesión de Cloud Shell, antes de cualquier paso (las variables se pierden al cerrarla):
    
    ```bash
    RG="<grupo-de-recursos>"
   +```
   +
   +1. El entorno de Container Apps, uno para todos los jobs: se crea una sola vez. Sin `--environment-mode`, Azure crea uno "express", que no admite jobs.
   +
   +```bash
    az containerapp env create --name env-ecotur-jobs --resource-group "$RG" \
      --location canadacentral --logs-destination none --environment-mode WorkloadProfiles \
      --query properties.provisioningState -o tsv
   ```
4. **Quién lo coloca:** como en E3 y E4, David lo lee, autoriza a la sesión Mentor a escribirlo en el árbol y lo
   commitea él.
5. **Cuándo.** Después de la auditoría de D (`ee1ad9b`) y antes del cierre del ítem. Commit, de David:

   ```
   docs(readme): define the resource group in every Cloud Shell session

   RG was set inside the block of step 1, which runs once for all the
   jobs, while steps 3 and 4 use it too: in a new Cloud Shell session
   they would run with an empty group. The audit of phase D found it.
   Both READMEs now set it before any step and say that step 1 runs once.
   ```
6. **Medido por la sesión** (Linux, copia `git archive` de `ee1ad9b` con el parche): compuerta, exit 0, `99 files
   already formatted`, mypy 94, `4 kept`, `Documentación coherente`, `1247 passed, 60 warnings`,
   `TOTAL 1626 10 250 6 99.15%`; el comando 13 de la Verificación final sigue dando `5` y `5`, y `3` y `3`; entre la
   copia limpia y ese estado difieren los mismos 14 archivos (comando 14). Ningún `az` se corrió: sigue sin probar
   todo lo que los README marcan como no corrido.
7. **R2 no cambia:** tras el paso de Azure, la frase de lo que no se había probado se quita o se corrige en los dos
   README.
8. **Para el paso de Azure de David** (`plan.md:545-588`): `RG` se define en su primer bloque; si la sesión de Cloud
   Shell se cierra, se vuelve a definir antes de seguir.
9. **El opcional de la fase D queda atendido** con ese commit; no pasa a Residuales.

## Cierre del ítem: el paso de Azure, hecho (16 y 17 dic 2026; escrito por la sesión Mentor el 17 dic)

No es una enmienda: ningún Anexo, cifra ni comando del plan cambia. Deja en la carpeta del ítem cómo terminó lo que el
plan dejaba fuera de sus fases. Las salidas, bloque a bloque, están en las bitácoras `2026-12-16` y `2026-12-17`.

1. **PR #117** (16 dic): las cuatro fases, E1 a E5 y el cierre del ítem, en `develop`.
2. **"Paso de David en Azure" (`:535-588`), corrido por David el 16 dic,** tras el CD del merge. Los bloques
   funcionaron como están escritos, **con una condición que el plan no traía:** `--environment-mode` viene con la
   extensión `containerapp` de la CLI, que una sesión nueva de Cloud Shell no trae; antes del bloque del entorno hace
   falta `az extension add --name containerapp --upgrade`. Lo marcado (sp) quedó probado: el job se creó con
   `--trigger-type Schedule`, `--cron-expression "*/10 * * * *"` y `--command expire-reservations` sin `--args`
   (`Succeeded`), y `az containerapp job show` devolvió lo pedido (disparo, cron, 300 segundos, 0 reintentos, comando e
   imagen).
3. **Las ejecuciones (17 dic):** `az containerapp job execution list` trae las veinte más recientes, no todas; las
   veinte, `Succeeded`, una cada 10 minutos.
4. **La prueba de que hace su trabajo (17 dic):** una reserva creada en `develop` a las 13:45:20 UTC, con `expires_at`
   a las 14:15:20, tenía a las 14:20:16 su fila `UPDATE` de `system` con
   `{"status": {"old": "pending", "new": "expired"}}`; las filas de auditoría de la creación y del vencimiento
   llevan `id` consecutivos. No hizo falta esperar 45 minutos: bastó con que nadie reservara entre la creación y la
   corrida siguiente al vencimiento.
5. **Residuales:** R1, hecho (`AGENTS.md` §3, `9560bd1`); R2, hecho (los dos README, `35adae9`, que dicen además lo de
   la extensión y que la lista trae veinte); R3, hecho (CONTEXT §4 y la fila BE-82 del backlog); R4 y R6, abiertos,
   anotados en la fila BE-82 (R6 se aplica al crear los jobs de `staging` y de `main`); R5, en la fila BE-86.
6. **PR #118** (17 dic): las bitácoras del paso, los README y los documentos dueños, en `develop`.
7. **No visto por nadie:** la salida del comando en Azure (registros en `none`); las ejecuciones anteriores a las
   veinte listadas; nada en `staging` ni en `main`, que no tienen job.
