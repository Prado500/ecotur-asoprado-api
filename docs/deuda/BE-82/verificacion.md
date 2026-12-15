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
