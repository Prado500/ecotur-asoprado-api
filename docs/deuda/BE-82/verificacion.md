# Verificación — BE-82: una tarea programada vence las reservas sin pagar sin esperar a otra creación

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md` §A, fila BE-82 (línea 140). La fila no cita ningún tag de auditoría: el informe
de sep-2026 no aplica. Contexto leído: ADR-0002 (Máquina de estados), ADR-0028 (puntos 7 a 9 y alternativa 4), ADR-0031
(punto 1), `docs/deuda/BE-70/plan.md` (P1 d, R12 y E1) y `docs/CONTEXT.md` §4 y §8.
**Fecha:** 2026-12-15

## Qué describe el ítem

Una funcionalidad que falta, no código que sobra: una tarea que corre cada pocos minutos, sin que nadie haga una
petición, y ejecuta el mismo barrido que `POST /reservas/` hace al crear (`expire_overdue`, con una fila de auditoría de
autor `system` por reserva vencida). Contiene el comando o proceso, dónde y cada cuánto se programa en cada entorno,
quién vigila que siga corriendo y un ADR nuevo (ADR-0002 dice "no hay scheduler"). **No contiene** cambiar cómo leen los
lectores: la definición de reserva viva por la hora (ADR-0028, punto 7) se queda. La fila pide medir dónde se puede
programar en Azure (el contenedor arranca solo `uvicorn`; el único comando es `bootstrap_superadmin`).

## Evidencia en el código

**El barrido existe, pero solo lo llama la creación de una reserva.**
- `app/repositories/reservation_repository.py:197` — `async def expire_overdue(self, now: datetime) -> list[int]:`;
  un solo `UPDATE … RETURNING` (`:209-214`) con `.where(Reservation.status == _PENDING, Reservation.expires_at <= now)`
  (`:211`) y `.values(status=ReservationStatus.expired)` (`:212`). No hace `commit()` (ADR-0030). Su docstring
  (`:200-202`) afirma que en PostgreSQL una petición concurrente no cuenta dos veces la misma fila (no medido en la
  suite, que corre en SQLite).
- `app/services/reservation_service.py:162-169` — **único llamador** en `app/`: dentro de `create_reservation`, en línea,
  `for expired_id in await self.reservation_repo.expire_overdue(now):` y `self.audit_service.stage_transaction(...,
  action=AuditAction.UPDATE, performed_by=SYSTEM_ACTOR, changes=_expired_change())`. No existe un método de servicio
  propio para el barrido.
- `app/services/reservation_service.py:47-49` — `_expired_change()` devuelve `{"status": {"old": "pending", "new":
  "expired"}}` (ADR-0021).
- `app/services/reservation_service.py:205` — `await self.unit_of_work.commit()`: el vencimiento solo queda escrito si
  la creación se confirma; un rechazo lo deshace en `:182` (`await self.unit_of_work.rollback()`) (ADR-0028, punto 8).
- `app/services/audit_service.py:12` — `SYSTEM_ACTOR = "system"`; `:85-117` — `stage_transaction` (añade la fila a la
  transacción abierta, sin `commit()`).
- `app/repositories/unit_of_work.py:6-30` — `UnitOfWork` envuelve una sesión; `commit()` / `rollback()`.

**No hay nada que lo ejecute sin una petición (grep global en `app/`, `tests/`, `alembic/`, raíz e infraestructura).**
- `app/main.py:27-31` — `FastAPI(title=…, description=…, version="0.4.0.dev0")`, sin `lifespan`; el archivo no tiene
  `on_event`, `create_task` ni bucle alguno.
- `app/cli/` — solo `__init__.py` y `bootstrap_superadmin.py`. `app/cli/__init__.py:1`: `"""Commands an operator runs
  by hand with python -m, outside the web app (ADR-0015)."""`.
- `Dockerfile:20` — `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`: el contenedor arranca solo
  la API.
- `.azure-pipelines/cd-pipeline.yml:1-8` — `trigger: branches: include: develop, staging, main` y `pr: none`: el CD solo
  corre al empujar a una rama; ningún bloque `schedules:`. Sus pasos por entorno son dos: migrar (`:62`, `:91`, `:120`,
  `docker run --rm -e DATABASE_URL="$FIXED_URL" $(imageRepository):<entorno> alembic upgrade head`) y avisar a la Web App
  (`:69`, `:98`, `:127`, `curl -d "" -X POST "$(WEBHOOK_URL_…)"`).
- `.azure-pipelines/ci-pipeline.yml:1` — `trigger: none` (solo PR).
- `docker-compose.yml:5-34` — dos servicios, `api` y `db`; ninguno programa nada en local.
- `pyproject.toml:11-28` y `constraints.txt:4-81` — ninguna librería de planificación (APScheduler, Celery, arq, rq,
  croniter…).
- `alembic/` — sin `CREATE TRIGGER`, `CREATE FUNCTION`, `CREATE EXTENSION` ni `pg_cron`: la base tampoco vence nada.
- `app/api/routers/user.py:1`, `:70`, `:133` — `BackgroundTasks` de Starlette: envía el correo de verificación después
  de responder **a una petición**; no es un mecanismo periódico.

**Los documentos que lo dicen.**
- `docs/adr/0002-modelo-de-reservas.md:78` — "Expiración **perezosa**: no hay scheduler."
- `docs/adr/0028-…-sin-pagar.md:59` — punto 8: "**Quién vence (P1):** no hay tarea programada."; `:117-120` —
  alternativa 4, "Una tarea programada … No elegida: ningún entorno tiene dónde programarla … es la fila
  `(backlog BE-82)` … que pedirá un ADR nuevo".
- `docs/adr/0031-…-estado-real.md:31-32` — punto 1: una `pending` caducada se lee como vencida "hasta que una creación
  la marque (ADR-0028, punto 8) o lo haga la tarea programada de `(backlog BE-82)`".
- `docs/CONTEXT.md:240` — "no hay tarea programada, así que la tabla puede decir `pending` de una reserva ya vencida
  hasta que la siguiente creación la marca `expired`".

**Tests que fijan el comportamiento actual.**
- `tests/test_reservation_repository.py:98` y `:130` — los dos tests de `expire_overdue` (barre a todos; deja la
  `pending` pagable; no hace `commit()`).
- `tests/test_reservation_service.py:328`, `:433`, `:464` — el barrido dentro de la creación, sus filas de `system` y
  que un fallo de auditoría no guarda ni la reserva ni los vencimientos.
- Lectores que **no escriben** (ADR-0031; deben seguir en verde con la tarea): `tests/test_reservation_availability.py:233`
  (`test_the_route_marks_nothing_expired`), `tests/test_own_reservations.py:326`, `tests/test_reservation_counts.py:36`,
  `tests/test_reservation_repository.py:161`, `tests/test_reservation_service.py:388`.

## Ficheros afectados (mapa completo)

- `app/repositories/reservation_repository.py` — `expire_overdue`, el barrido que la tarea reutiliza (no cambia de
  contrato según la fila).
- `app/services/reservation_service.py` — el único llamador, con el bucle de auditoría en línea (`:162-169`): o se
  extrae a un método que compartan la creación y la tarea, o se duplica.
- `app/services/audit_service.py` — `SYSTEM_ACTOR` y `stage_transaction`, que la tarea usa.
- `app/repositories/unit_of_work.py` — cierra la transacción de la tarea.
- `app/cli/` (nuevo módulo) — donde AGENTS §3 y ADR-0015 ponen lo que se ejecuta con `python -m`.
- `app/core/config.py` — `DatabaseSettings` (`:20-37`) basta para el barrido; `Settings` (`:40-60`) exige cinco
  variables obligatorias (`:37`, `:48`, `:62`, `:63`, `:68`).
- `Dockerfile`, `.azure-pipelines/cd-pipeline.yml`, `docker-compose.yml` — dónde se ejecuta y se programa hoy algo en
  cada entorno: en ninguno.
- `docs/adr/` — ADR nuevo que supersede ADR-0002 en "no hay scheduler" y toca ADR-0028, punto 8 (ADR-0009).
- `tests/` — un archivo nuevo para el comando (precedente: `tests/test_bootstrap_superadmin_command.py`).

## Rincones no mencionados por la fuente

1. **El barrido no es un método de servicio.** Vive en línea dentro de `create_reservation`
   (`app/services/reservation_service.py:162-169`). Un segundo llamador sin extraerlo duplica el bucle, el `changes` y
   el `commit()` (DRY).
2. **`ReservationService` pide `Settings` entera** (`app/services/reservation_service.py:87-99`; la construye
   `app/api/dependencies.py:108-114`). Un comando que la construya exigiría `JWT_SECRET_KEY`, `MAIL_*` y
   `AZURE_STORAGE_CONNECTION_STRING`, que el barrido no usa. Precedente de la casa: ADR-0015, alternativa 4, y
   `tests/test_bootstrap_superadmin_command.py:184` (`test_command_runs_without_the_web_app_secrets`).
3. **El motor de la app escribe cada sentencia** (`app/db/database.py:6-8`, `echo=True`, backlog A5). El comando
   existente abre un motor propio sin `echo` (`app/cli/bootstrap_superadmin.py:35-36`, `:48`). El barrido no lleva
   secretos en sus parámetros, pero cada corrida, cada pocos minutos, llenaría el log.
4. **`app/cli/` se define como "lo que un operador ejecuta a mano"** (AGENTS §3; `app/cli/__init__.py:1`; ADR-0015,
   punto 2: "no corre en `lifespan` ni al arrancar y no es paso del CD"). Una tarea que dispara un planificador no es
   manual: el ADR nuevo tiene que decir si `app/cli/` la acoge. Es una regla escrita que no cubre el caso (ver informe).
5. **Concurrencia tarea ↔ creación.** Las dos ejecutarían el mismo `UPDATE … RETURNING`. Que una fila no se vence ni se
   audita dos veces solo lo afirma el docstring (`reservation_repository.py:200-202`). La suite en SQLite no lo
   ejercita (BE-31), y en los pasos PostgreSQL de BE-70 "no consta que las dos peticiones de cada ronda se solaparan"
   (`docs/CONTEXT.md` §6, fila del 12 dic).
6. **Ningún índice sirve al `WHERE` del barrido** (`status = 'pending' AND expires_at <= now`). `app/models/reservation.py:94-110`
   tiene solo los dos índices únicos parciales y el de `id`. Hoy el barrido corre una vez por creación; con la tarea
   correría cada pocos minutos. Coste sin medir; relacionado con `(backlog BE-86)`.
7. **El precedente de un contenedor de un solo uso ya existe.** El CD corre la imagen con `DATABASE_URL` sola para
   migrar (`cd-pipeline.yml:62`, `:91`, `:120`), y el docstring del bootstrap documenta `docker run --rm -e
   DATABASE_URL=… <image> python -m app.cli…` (`app/cli/bootstrap_superadmin.py:6-8`). Falta lo que lo repita.
8. **Dónde programarlo en Azure: no se puede medir desde el repositorio.** El repo solo muestra Azure DevOps (CD por
   rama, sin `schedules:`), una Web App for Containers que ejecuta `Dockerfile:20` y la imagen en Docker Hub
   (`cd-pipeline.yml:16-17`). Qué servicio de la suscripción de David puede programar un contenedor o un comando, si la
   base administrada admite extensiones de planificación y quién lo vigila (no hay alertas ni sondas en el repo; el
   único chequeo es `GET /`, `app/main.py:227-229`) quedan **sin medir**. Hay que contrastarlo con la documentación de
   Azure y con el portal de David antes de planear.
9. **El `PRAGMA foreign_keys=ON` de la suite se aplica solo a `engine_test`** (`tests/conftest.py:39-52`). Un test del
   comando con motor propio no lo lleva, como los del bootstrap. El barrido no inserta claves foráneas en
   `reservations`, pero sí filas en `audit_logs`.
10. **La hora de la fila de auditoría.** ADR-0028, punto 9: la fila se escribe cuando alguien descubre el vencimiento, y
    la hora real es `expires_at`. Con la tarea, la distancia baja al intervalo de la tarea, pero no desaparece.

## Patrones de detección (copiables)

```bash
# Quién llama al barrido (hoy: reservation_service.py:162 en app; dos tests del repositorio)
grep -rn "expire_overdue" app tests --include=*.py
# Quién escribe status=expired (hoy: solo reservation_repository.py:212)
grep -rnE "values\(status=|status=ReservationStatus\.expired" app --include=*.py
# Planificador en código (hoy: 4 líneas, todas docstrings sobre la vida de un token: dependencies.py:127, security.py:59,68,95)
grep -rniE "apscheduler|scheduler|crontab|celery|\barq\b|repeat_every|lifespan|on_event|create_task|asyncio\.sleep" app alembic --include=*.py
# Dependencias de planificación (hoy: ninguna, exit 1)
grep -niE "apscheduler|celery|schedule|croniter|\barq\b|^rq" pyproject.toml constraints.txt
# Comandos de operador (hoy: __init__.py y bootstrap_superadmin.py)
ls app/cli/*.py
# Arranque del contenedor (hoy: Dockerfile:20, solo uvicorn)
grep -n "CMD\|ENTRYPOINT" Dockerfile
# Programación en pipelines y compose (hoy: ninguna, exit 1)
grep -niE "schedules:|cron" .azure-pipelines/*.yml docker-compose.yml
# Disparadores o extensiones en la base (hoy: ninguno, exit 1)
grep -rniE "create trigger|create function|create extension|pg_cron" alembic app --include=*.py
# Documentos que dicen "no hay scheduler" (hoy: ADR-0002:78, ADR-0028:59; CONTEXT:240 lo dice con otras palabras)
grep -n -i "no hay scheduler\|no hay tarea programada" docs/adr/*.md docs/CONTEXT.md
# R4 de BE-70: fuera del repositorio, cada aparición justificada (hoy: 1, reservation_service.py:174, el alta)
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v app/repositories/reservation_repository.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)

- Base develop: `1c9aab2` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` = `git rev-parse
  origin/develop` = `HEAD`: la rama `item/be-82` no lleva commits propios y ya contiene el merge del PR #116).
- Árbol de trabajo al medir: `M docs/bitacora/2026-12-15.md` y `?? docs/commit-msg.txt` (de David, solo documentación;
  `check_docs` pasó con ellos).
- Comando: `./venv/Scripts/python.exe scripts/check.py` (Python 3.14.3), salida 0, en el primer intento.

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

- ruff format: `95 files already formatted` · ruff check: `All checks passed!` (0 errores).
- mypy: `Success: no issues found in 90 source files` (0 errores).
- import-linter: `Contracts: 4 kept, 0 broken.` — `Capas: api | cli -> services -> repositories -> models` KEPT;
  `Los servicios no conocen el transporte HTTP` KEPT; `Los repositorios solo conocen SQLAlchemy y los modelos` KEPT;
  `Los modelos y los schemas no dependen de capas superiores` KEPT (`Analyzed 65 files, 209 dependencies.`).
- docs: `Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).`
- pytest: `1234 passed, 60 warnings in 124.09s (0:02:04)` (0 failed). Los 60 avisos son
  `StarletteDeprecationWarning: 'HTTP_422_UNPROCESSABLE_ENTITY'`.
- Cobertura total: **99.13 %** (`TOTAL 1592 10 248 6 99.13%`; `Required test coverage of 92.0% reached`). Líneas sin
  cubrir: `app\db\database.py` 31-35 · `app\main.py` 88 · `app\repositories\user_repository.py` 95 ·
  `app\schemas\user.py` 112, 126 · `app\services\tourist_services_service.py` 76, 352.
- La compuerta no fallaba antes de tocar nada. Cifras iguales a las de PLAN §6 tras BE-17 (1234 tests, 99,13 %).

## Conclusión para el planificador

Construir lo que falta: un punto de entrada sin HTTP que ejecute en su propia transacción `expire_overdue` con sus
filas de `SYSTEM_ACTOR`, extrayendo el bucle de `reservation_service.py:162-169` para que lo compartan la creación y
la tarea; que lea solo `DATABASE_URL` y abra un motor sin `echo` (rincones 2 y 3); y el ADR que supersede "no hay
scheduler" (ADR-0002:78; ADR-0028, punto 8). Antes de planear, David decide dónde, cada cuánto y quién vigila la tarea
en cada entorno: el repo no lo responde (rincón 8). No tocar la definición de reserva viva ni los lectores (ADR-0028,
punto 7; ADR-0031) ni el barrido de la creación. Riesgos: carrera tarea ↔ creación sin medir en PostgreSQL (rincón 5,
BE-31); `app/cli/` definido como "a mano" (rincón 4); barrido sin índice (rincón 6, BE-86).

## Adenda — decisiones de David antes de planear (15 dic 2026, de las 12:06 a las 17:16; escrita el 15 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera alternativas
medidas y la elección la aprueba David en el plan; lo demás (fases, tests, commits) es suyo. Regla del verificador: no
reescribir, añadir. **Veredicto aceptado: confirmada. Línea base aceptada:** `1c9aab2`, con la compuerta completa en
verde (1234 passed · 99,13 % · ruff 0 en 95 · mypy 0 en 90 · 4 kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había decidido
en la fila BE-82 (`docs/backlog.md:140`). La sección B son sus decisiones del 15 dic. El texto literal de cada mensaje
suyo, y las salidas de la prueba que corrió en Azure, están en `docs/bitacora/2026-12-15.md`.

Contraste de la sesión Mentor contra el código de `1c9aab2` (solo lectura; no corrió la compuerta ni `pytest`):
coinciden las citas de "El barrido existe", de "No hay nada que lo ejecute" y de "Los documentos que lo dicen", y los
rincones 2 y 3. Sin contrastar: la sección de tests y los rincones 5 a 9. Dos precisiones:

- **Línea 85, `Settings` (`:40-60`):** la clase empieza en `app/core/config.py:40` y no termina en la 60; sus campos
  obligatorios están en `:48`, `:62`, `:63` y `:68`, además de `database_url`, que hereda (`:37`).
- **Línea 106, "(ver informe)":** el informe es el que el orquestador dio a David en Claude Code. Su única frase que
  este archivo no trae: si la regla de `app/cli/` cambia, AGENTS §3 lo edita David en un PR.

### A. Decidido antes de esta adenda (David, del 11 al 14 dic; transcrito de la fila BE-82)

- **A1. Qué es** (11 dic, 16:27): una tarea programada que ejecuta, sin que ningún usuario haga una petición, el
  mismo barrido que la creación de una reserva llama (`expire_overdue`), con su fila de auditoría de autor `system`
  por reserva vencida. Es la alternativa 4 de ADR-0028, que BE-70 no eligió.
- **A2. Por qué:** si nadie reserva en dos días, la tabla sigue diciendo `pending` y la fila del vencimiento no
  existe hasta la siguiente creación confirmada. El caso de David es el de la reclamación: un admin abre la reserva
  un día sin movimiento.
- **A3. Qué contiene:** el comando o proceso que llama al barrido; dónde y cada cuánto se programa en cada entorno;
  quién vigila que siga corriendo; y un ADR nuevo, no un addendum, porque ADR-0002 dice "no hay scheduler" y esto lo
  cambia (ADR-0009, punto 3).
- **A4. Qué no contiene:** cambiar cómo leen los lectores. **La tarea no reemplaza la regla de ADR-0028, punto 7**
  (14 dic): entre dos corridas la tabla puede seguir diciendo `pending`, y todo lector, también el pago cuando
  exista, decide por la hora. El barrido que la creación hace en su transacción (ADR-0028, punto 8) se queda.
- **A5.** Severidad Baja; bloque `B-RESERVAS`, después de BE-17; depende de BE-70, ya hecho. Al cliente no le pide
  nada.

### B. Decidido por David el 15 dic

- **B1. Dónde corre: en un Azure Container Apps Job de tipo Schedule** (17:01). Un job arranca un contenedor propio
  con la imagen que el CD ya publica en Docker Hub, corre el comando y termina; no pasa por la Web App ni depende
  de que esté despierta. Lo decidió después de probarlo él mismo en su suscripción (sección D). **Alternativas que
  no eligió, para el ADR** (la razón contra el pipeline es de David; las otras dos las dio la sesión Mentor y él no
  las discutió)**:** un bucle dentro de la web app (`lifespan`) o un WebJob, porque el plan gratuito de App
  Service no tiene Always On y la app se descarga cuando nadie la usa, que es justo el caso de A2; un pipeline
  programado de Azure DevOps, porque la capa gratuita da un solo trabajo a la vez y el CI de un PR tendría que
  esperar a que termine cada corrida programada; y `pg_cron`, que obligaría a reescribir el barrido y su fila de
  auditoría en SQL, fuera de `expire_overdue` y de lo que la suite ve.
- **B2. Cada cuánto: cada 10 minutos** (17:08). Es el cron del job (`*/10 * * * *`, que Azure evalúa en UTC):
  configuración del job en Azure, no código ni un campo de `Settings`. Con los 24 segundos por corrida que midió la
  prueba, tres entornos a ese ritmo gastan el 43 % de la franja gratuita mensual de Container Apps (calculado por la
  sesión Mentor). "Cada minuto" no cabe en esa franja ni con un solo entorno.
- **B3. En qué entornos: primero en `develop`; en `staging` y en `main`, cuando cada uno reciba la migración del
  esquema de reservas** (17:08). Hoy solo la base de `develop` tiene la tabla `reservations`. Lectura de la sesión
  Mentor, que David no ha confirmado: crear el job de un entorno es un paso de operador, como correr el comando del
  primer superadmin (ADR-0015, punto 2), y no un paso del CD.
- **B4. Cómo se compara el estado final del plan con la línea base** (instrucción de David del 13 dic, traída el 15
  a las 12:06; literal): "el estado final del plan se compara lado a lado con la línea base de su verificación
  (formato, ruff, mypy, contratos, tests, cobertura y líneas sin cubrir). Cada cifra que baje lleva su explicación
  con archivo y línea. Los tests no pueden bajar. Una bajada sin explicar detiene el ítem y me la traes: que la
  compuerta pase con 92 % no la da por buena." La tabla va en "Qué medí y qué no". La línea base está en este
  archivo, líneas 174 a 184.

- **B5. Quién vigila: lo mínimo** (17:16). El comando sale con código distinto de 0 si falla y la ejecución queda
  `Failed` en el historial del job; el README o el manual dicen cómo mirar ese historial y traen la consulta de las
  `pending` vencidas (`status = 'pending' AND expires_at <= now()`), que con la tarea viva da 0 poco después de cada
  corrida. Sin alertas y sin registros guardados. Dato que lo sostiene: si la tarea deja de correr, el sistema se
  comporta como hoy (se lee por la hora y la siguiente creación barre): es un retraso, no un dato falso. Límite que
  se declara: con los registros del entorno en `none`, una ejecución fallida no deja salida para diagnosticar.
- **B6. La cobertura no baja** (17:16): "rige lo más estricto, que es lo que el flujo ya hace cumplir". En ninguna
  fase baja de la línea base, 99,13 %. De B4 queda todo lo demás: la tabla lado a lado, los tests que no bajan y
  las líneas sin cubrir comparadas una a una.
- **B7. El ADR nuevo supersede parcialmente a ADR-0002 y a ADR-0028** (17:16): "ya hay tarea programada y se debe
  reflejar esa realidad". A ADR-0002, en "no hay scheduler" (línea 78); a ADR-0028, en la primera frase de su punto
  8 ("no hay tarea programada", línea 59) y en su alternativa 4. El resto de los dos sigue vigente. Será ADR-0032.
- **B8. El comando vive en `app/cli/`** (17:16), "a menos que hayan razones de peso que hagan mucho sentido
  cambiarlo de lugar sin que se trate de sobreingeniería". Si el planificador encuentra una, la trae como propuesta
  medida; si no, no propone otro sitio. El ADR dice entonces que `app/cli/` acoge también un comando que dispara un
  planificador (rincón 4): la frase de AGENTS §3 ("lo que un operador ejecuta a mano") la edita David, y el
  docstring de `app/cli/__init__.py:1` es del plan.

### C. Propón (alternativas medidas; la elección la aprueba David en el plan)

David decidió C1 y C6 a las 17:16 (son B5, B7 y B8). Los demás siguen abiertos: donde la sesión Mentor recomienda
algo, es su recomendación y no una decisión de David.

- **C1.** Decidido por David: B5.
- **C2. Dónde vive el bucle del barrido** (rincón 1). Lectura de la sesión, que David no ha confirmado: vencer y
  auditar van en una transacción que cierra un servicio con `UnitOfWork` (ADR-0030, puntos 1 a 3), así que el bucle
  de `app/services/reservation_service.py:162-169` pasa a un método que comparten la creación y la tarea.
- **C3. Qué necesita el comando para construirse** (rincón 2): `ReservationService` pide `Settings` entera, con
  cuatro secretos que el barrido no usa. El job recibe solo `DATABASE_URL`, como el contenedor de migraciones del CD
  y como el comando del superadmin (ADR-0015, alternativa 4).
- **C4. Cómo se invoca el comando.** La CLI de Azure rechazó en la prueba un argumento que empieza por guion (`--args
  "-c" "print(1)"` dio `unrecognized arguments`), y `python -m app.cli.<módulo>` lleva un `-m`. Alternativas a medir,
  las dos con el módulo en `app/cli/` (B8): un punto de entrada de consola en `pyproject.toml` (hoy no hay
  `[project.scripts]`), que deja un comando sin guiones; o conservar `python -m`, como el comando existente, y crear
  el job por el portal o con un archivo (`az containerapp job create --yaml`), cosa que nadie ha probado.
- **C5. Qué imprime y con qué código sale:** cuántas reservas venció (0 es un resultado normal), sin ningún dato
  personal ni secreto; 0 cuando termina bien, también si no había nada que vencer; distinto de 0 ante cualquier
  fallo. Y el motor, sin `echo` (rincón 3).
- **C6.** Decidido por David: B7 y B8. El ADR lleva además B1 a B3 con sus alternativas y B5.
- **C7. La carrera entre la tarea y una creación** (rincón 5): qué puede fijar la suite sobre SQLite y qué queda
  para los pasos de David contra su PostgreSQL local (el comando corrido a mano con reservas ya vencidas; el comando
  y una creación lanzados juntos; que ninguna reserva recibe dos filas de `system`).
- **C8. Un índice para el `WHERE` del barrido** (rincón 6): la fila BE-86 del backlog dejó los índices de lectura de
  reservas para cuando el volumen lo pida, con severidad Media. Propón con una medición si este ítem lo necesita; si
  no, ninguno.
- **C9. Dónde queda escrito cómo se crea el job de un entorno** (el README, el docstring del módulo, como hace el
  comando del superadmin, o los dos), con los comandos de la sección D, y qué reintentos y qué tiempo máximo lleva
  cada ejecución.

### D. Avisos para planear y ejecutar

- **La cobertura** no baja de 99,13 % en ninguna fase (B6); es también lo que exige el prompt del auditor. El
  comando existente está cubierto entero (`app/cli/bootstrap_superadmin.py` no figura entre las líneas sin cubrir
  de la línea base).
- **Mide antes de entregar,** como en BE-17 y BE-70: en copias `git archive` del `HEAD`, nunca sobre el árbol, con
  `./venv/Scripts/python.exe` por ruta; RED y GREEN de cada fase, la compuerta completa del estado final, los
  mutantes de cada fase en su copia, y los comandos de la Verificación final. Declara qué mediste y qué no.
- **Lo que no puedes medir:** nada de Azure. Lo que sigue lo midió David el 15 dic en su suscripción (Azure para
  estudiantes), en Azure Cloud Shell, y es lo que el ADR y el README pueden citar como probado:
  - Azure crea hoy un entorno de Container Apps en modo "express" si no se le nombra el modo, y un entorno express no
    admite jobs (`ExpressEnvironmentResourceNotSupported`). Funcionó:
    `az containerapp env create --name <entorno> --resource-group <grupo> --location canadacentral
    --logs-destination none --environment-mode WorkloadProfiles` (la CLI marca esa bandera como Preview). Ese entorno
    quedó con un solo perfil, `Consumption`.
  - Funcionó, con disparo manual: `az containerapp job create --name <job> --resource-group <grupo> --environment
    <entorno> --trigger-type Manual --replica-timeout 300 --replica-retry-limit 0 --image
    "docker.io/daldeoscoder/ecotur-api:develop" --cpu 0.25 --memory 0.5Gi --secrets "db-url=<valor>" --env-vars
    "DATABASE_URL=secretref:db-url" --command alembic --args current`, y `az containerapp job start`. La ejecución
    terminó `Succeeded` en 24 segundos contra la base de `develop`; otra, con `pip list`, en 24.
  - **Nadie corrió un job de tipo `Schedule`:** `--trigger-type Schedule --cron-expression "*/10 * * * *"` sale de la
    documentación, leída en extracto.
  - La URL de la base no se escribe en ningún comando que quede en pantalla: David la guarda con `read -rs`.
- **Lo que nadie verificó:** si los segundos que Azure factura son los que van del inicio al fin de una ejecución; si
  las bases de `staging` y de `main` dejan entrar al job; la creación de un job con `--yaml` o por el portal.
- **Los pasos de David contra su PostgreSQL local** van para `cmd`: cada `set` en un bloque aparte, líneas cortas, lo
  esperado al lado, ninguna clave ni token en lo que se pega, y antes del primero una comprobación de que la app y el
  contenedor ven la misma fila. **El paso de Azure** (crear el job de `develop`) va para Bash de Cloud Shell y solo
  puede correrse después del merge, cuando el CD haya publicado la imagen con el comando: no puede ser criterio de
  ninguna fase.
- **No leas `.env`.** El ítem no toca `app/models/` ni `alembic/`; sí compara horas en SQL.
- **La viñeta de AGENTS §3** de este ítem la commitea David después de la última auditoría.

### Fuentes leídas por la sesión Mentor el 15 dic, en extracto (no son decisiones)

Leídas en resultados de búsqueda o en el resumen que una herramienta hizo de la página, no en la página entera. Un
ADR no las cita sin leerlas enteras.

- App Service, "Configure an App Service app" (https://learn.microsoft.com/azure/app-service/configure-common): sin
  Always On la app se descarga a los 20 minutos sin peticiones; Always On hace falta para un WebJob disparado por
  cron. Que el plan F1 no tiene Always On sale de respuestas del foro de Microsoft.
- Azure Pipelines, "Configure schedules for pipelines"
  (https://learn.microsoft.com/en-us/azure/devops/pipelines/process/scheduled-triggers) y su página de precios: unas
  1000 corridas por pipeline por semana; en un proyecto privado, un trabajo a la vez y 1800 minutos al mes.
- Container Apps: "Jobs in Azure Container Apps" (https://learn.microsoft.com/azure/container-apps/jobs), "Create a
  job with Azure Container Apps" (https://learn.microsoft.com/azure/container-apps/jobs-get-started-cli), la
  referencia de `az containerapp job` (https://learn.microsoft.com/cli/azure/containerapp/job), "Azure Container Apps
  express overview" (https://learn.microsoft.com/en-us/azure/container-apps/express-overview; lista los jobs entre lo
  no soportado) y "Billing in Azure Container Apps" (https://learn.microsoft.com/en-us/azure/container-apps/billing):
  180 000 vCPU-segundo y 360 000 GiB-segundo gratis por suscripción y mes; un job se cobra al precio activo mientras
  su réplica corre; "You aren't billed any plan management charges unless you use a Dedicated workload profile in
  your environment"; los puntos de conexión privados y el mantenimiento planificado sí llevan esa tarifa.

### Fuera de este ítem

Las alertas y los registros guardados del job; pausar un job sin borrarlo; los jobs de `staging` y de `main`, que se
crean en su promoción; los índices de lectura de reservas (BE-86); que la imagen de Docker Hub sea pública (visto en
la prueba; la fila del `.dockerignore` es BE-43); y dónde vive B4 para los ítems siguientes, que David no ha decidido
(propuesto por la sesión: AGENTS §6 y los prompts de `plan-redactor` y de `handoff-auditor`).

## Adenda 2 — dos condiciones de David para C2 y C3 (15 dic 2026, 17:28; escrita el 15 dic; sesión Mentor)

No cambia A ni B. David aprueba la idea de un bucle compartido y **no la da por decidida: C2 y C3 siguen siendo
"propón"**, con dos condiciones suyas, que él contrastó con su otra sesión Mentor contra `dd5a87d`. Donde la adenda y
esta difieran, rige esta. Su texto, literal:

"C2 y C3 van juntas, en una sola propuesta: dónde vive el bucle compartido decide qué necesita el comando para
construirse. Dos condiciones para cualquier alternativa: (1) lo compartido vence y prepara la auditoría, pero no
confirma: confirma quien lo llama, porque en la creación el barrido va en la misma transacción que la reserva
(ADR-0030, alternativa 4, medida en BE-70); (2) el job recibe solo `DATABASE_URL` (C3). Mide al menos estas dos: un
método de `ReservationService`, con lo que eso le exige al comando; y una pieza aparte, como
`app/services/superadmin_bootstrap.py` para el comando del superadmin."

Contrastado por la sesión Mentor, de solo lectura: el constructor de `ReservationService` pide `Settings`
(`app/services/reservation_service.py:87-99`); la alternativa 4 de ADR-0030 es "Dos transacciones: los vencimientos
primero, la reserva y su fila después", medida y no elegida porque un vencimiento queda aunque la reserva falle
(`docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md:58`). La frase de C2 de la adenda ("un método que
comparten la creación y la tarea") era la lectura de la sesión y no decía ninguna de las dos cosas.

A Propuestas van solo los puntos abiertos de C: C2 a C5 y C7 a C9. C1 y C6 están decididos (B5, B7 y B8).

**El disparo programado sigue sin probar** (David, 17:30): el grupo de recursos de la prueba ya está borrado, y un job
de tipo `Schedule` lo prueba su paso de Azure posterior al merge. Añadido por la sesión Mentor: el ADR lo escribe
así, como leído en la documentación y no probado, y no afirma que se corrió.
