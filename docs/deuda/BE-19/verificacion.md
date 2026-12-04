# Verificación — BE-19: Módulo de reservas completo (no existía)

**Veredicto:** confirmada
**Fuente del ítem:** docs/backlog.md (fila BE-19, §B, línea 77; pregunta 3 de §C, línea 199) + `docs/adr/0002-modelo-de-reservas.md`
**Fecha:** 2026-11-30

## Qué describe el ítem
BE-19 no es deuda sobre código existente sino una ausencia: no hay tabla ni lógica de reservas. El ítem pide
construir el módulo según ADR-0002 (paquete ampliado con `party_size`, `availability_mode`, `min_lead_days`;
tablas nuevas `PackageAvailabilityWindow` y `Reservation`; índice único parcial `(package_id, reservation_date)`
para `pending`/`confirmed`; precio e instantánea de grupo congelados; expiración perezosa) con la guardia BE-13.
La fila trae seis lecturas previas de la sesión Mentor, (a) a (f); abajo se contrastan una por una.

## Evidencia en el código
**La ausencia (núcleo del veredicto).** Grep global en `app/`, `tests/` y `alembic/`:
- `reserv|booking|availability|party_size|PackageAvailability|DateAlreadyReserved|min_lead|expires_at`
  (sin distinguir mayúsculas) no devuelve ningún modelo, schema, repositorio, servicio, ruta, migración ni test
  de reservas. Las únicas coincidencias son falsos positivos:
  - `app/core/email.py:111` — "Todos los derechos reservados." (pie del correo).
  - `app/services/tourist_services_service.py:112,120,144,147` — docstrings sobre `is_available` del paquete.
  - `tests/test_check_docs.py:228,248,264,969,970,992` — literales del backlog/plan (`B-RESERVAS`).
  - `tests/test_services.py:80,849,861` — docstring y una descripción de paquete ("Recorrido por la reserva").
- `app/models/__init__.py:11` — `__all__ = ["AuditLog", "ServiceImage", "TouristService", "User"]`: no hay modelo de reserva.
- `app/api/routers/` contiene solo `audit.py`, `service.py`, `user.py`; `app/main.py:200-202` monta
  `/usuarios`, `/servicios`, `/auditoria`. Ninguna ruta de reservas ni de disponibilidad.
- `alembic/versions/`: nueve migraciones, cabeza `a64d0c2e7f15` (`a64d0c2e7f15_users_verification_sent_at.py:15`);
  ninguna crea tablas de reservas ni de ventanas.
- `payment|wompi|UnitOfWork|unit_of_work` tampoco aparece en `app/` (las coincidencias de `transaction` son
  `audit_service.log_transaction` y docstrings "SQL transactions").

**Contraste de las lecturas (a)–(f) de la fila:**
- (a) **Confirmada.** El "Package" de ADR-0002 es `TouristService`: `app/models/service.py:24`
  (`class TouristService(Base):`) y `app/models/service.py:33` (`__tablename__ = "tourist_services"`). La
  clase se extiende hasta la línea 53 (relación `images`); la fila cita `24-34`. Rutas en español:
  `app/main.py:201` (`prefix="/servicios"`). ADR-0002 (línea 70) escribe `GET /packages/{id}/availability`.
- (b) **Confirmada, con dos rincones más (ver abajo).** `max_capacity` aparece en:
  - `app/models/service.py:42` — `max_capacity: Mapped[int] = mapped_column()`
  - `app/schemas/service.py:42,89,106,133` (4 líneas: `ServiceBase`, `ServiceListResponse`,
    `ServiceDetailResponse`, `ServiceUpdate`)
  - `app/main.py:49` — `"max_capacity": "capacidad máxima"` (traducción de campo del handler 422)
  - tests, 27 líneas en 4 archivos: `tests/test_audit.py:27`; `tests/test_models_schema.py:89`
    (`"max_capacity": FrozenColumn("INTEGER")`); `tests/test_service_repository.py:32`;
    `tests/test_services.py:64,144,159,166,362,487,612,633,651,698,706,734,740,742,764,769,771,797,924,1025,1030,1032,1035,1188` (24).
  - Los dos archivos del cliente Flutter **no se verificaron**: no están en este repositorio.
- (c) **Confirmada.** No existe Unit of Work y los repositorios confirman la transacción:
  `app/repositories/audit_repository.py:16`, `app/repositories/service_repository.py:17,93`,
  `app/repositories/user_repository.py:78,101,129` (`await self.db.commit()`). Hoy la auditoría
  (`audit_service.log_transaction`, que llega a `audit_repository.py:16`) hace su propio `commit()`, separado
  del de la entidad: tres escrituras atómicas (expirar, insertar, auditar) no caben en el patrón actual.
- (d) **Confirmada.** `postgresql_where|sqlite_where` no aparece en ningún archivo de `app/`, `tests/` ni
  `alembic/`. La suite corre sobre SQLite: `tests/conftest.py:21` (`"sqlite+aiosqlite:///:memory:"`),
  `tests/conftest.py:25` (`StaticPool`); `conftest.py:11` fija `DATABASE_URL` a SQLite en memoria.
- (e) **Confirmada; los puntos de registro existen y obligan:**
  - `app/main.py:121-132` — `_DOMAIN_ERROR_STATUS` no tiene ninguna entrada a 409 (los códigos son 403, 404,
    400, 401, 403, 400, 400, 503, 415, 400). `app/main.py:153` busca con `type(exc)` exacto, sin recorrer la
    herencia: toda excepción nueva (p. ej. `DateAlreadyReserved`, la guardia BE-13 → 409) necesita su propia
    entrada, aunque herede de una ya registrada.
  - `app/main.py:100-115` — handler global de `IntegrityError` → 409 con un texto genérico; sin traducción
    explícita en el servicio, la colisión del índice parcial saldría por aquí y no como excepción de dominio.
  - `tests/test_route_guards.py:39,72,78,95` — `PROTECTED_ROUTES`, `_TOURIST_PAST_USER_GUARD`,
    `PUBLIC_ROUTES`, `_ANONYMOUS_ON_PUBLIC_ROUTE`.
  - `tests/test_models_schema.py:119-120` (`set(Base.metadata.tables) == set(EXPECTED)`) y `:124-129`
    (columnas congeladas): las tablas y columnas nuevas, y el renombrado, rompen la suite hasta registrarlos.
  - `tests/test_models_registry.py:41,45` — todo modelo nuevo en `app/models/__init__.py` `__all__`.
- (f) No es verificable contra el código (tamaño y partición del ítem); decisión de David.

## Ficheros afectados (mapa completo)
Ficheros que existen y el módulo tocará (los nuevos no existen todavía):
- `app/models/service.py` — `TouristService` gana `party_size` (renombrado), `availability_mode`, `min_lead_days`, relación a ventanas.
- `app/models/__init__.py` — exportar los modelos nuevos en `__all__`.
- `app/schemas/service.py` — 4 líneas con `max_capacity` (contrato JSON de `/servicios`).
- `app/main.py` — `:49` traducción de campo; `:121-132` registro de excepciones nuevas; `:200-202` montaje del router nuevo.
- `app/core/exceptions.py` — excepciones de dominio nuevas (hoy 10 subclases de `DomainError`, ninguna de conflicto).
- `app/repositories/service_repository.py` — `get_service_by_id` (`:58-72`) filtra borrados; la guardia BE-13 necesita también `is_available`.
- `alembic/versions/` — migración nueva sobre la cabeza `a64d0c2e7f15` (tablas, enums, índice parcial, `alter_column` del renombrado).
- `tests/test_route_guards.py`, `tests/test_models_schema.py`, `tests/test_models_registry.py` — inventarios.
- `tests/test_audit.py`, `tests/test_service_repository.py`, `tests/test_services.py`, `tests/test_models_schema.py` — 27 líneas con `max_capacity`.
- `tests/conftest.py` — fábricas nuevas (paquete, reserva) si el plan las centraliza (AGENTS §5).
- Nuevos previsibles: `app/models/reservation.py`, `app/schemas/reservation.py`, `app/repositories/reservation_repository.py`, `app/services/reservation_service.py`, `app/api/routers/reservation.py` y sus tests.

## Rincones no mencionados por la fuente
1. `alembic/versions/a0f621304d75_init_esquema_inicial_limpio.py:30` — `sa.Column('max_capacity', sa.Integer(), nullable=False)`.
   Migración histórica: no se edita; el renombrado va en una migración nueva (`op.alter_column(..., new_column_name=...)`),
   no en un drop+add que pierda los 6 paquetes de las bases desplegadas.
2. `app/models/service.py:42-43` — `max_capacity` e `is_available` usan `mapped_column()` sin tipo SQL explícito,
   contra la regla S1 de AGENTS §3 ("tipo SQL explícito en cada `mapped_column`"). Al renombrar la columna conviene
   declararle `Integer`; `is_available` queda fuera del ítem salvo que el plan lo decida.
3. `app/main.py:153` — el mapa de excepciones se consulta por tipo exacto (`_DOMAIN_ERROR_STATUS.get(type(exc), …)`):
   una subclase no registrada cae al 500 aunque su padre esté registrado.
4. No hay ninguna excepción de dominio que mapee a 409 (`app/main.py:121-132`); BE-13 y ADR-0002 piden 409.
5. `app/api/routers/service.py:40` — la única ruta pública de paquetes es `GET /servicios/` (listado). No existe un
   `GET /servicios/{id}` público; BE-13 dice "el cliente re-consulta el paquete al abrir el detalle". Si el cliente
   lo necesita, es una ruta nueva (y entra en `PUBLIC_ROUTES`).
6. `app/repositories/audit_repository.py:16` — la auditoría confirma su propia transacción: en un servicio de reservas
   que llame a `log_transaction` tras insertar, la reserva y su fila de auditoría no son atómicas (mismo hueco que A3).

## Patrones de detección (copiables)
```bash
# Ausencia del módulo: debe dejar de dar solo falsos positivos cuando el módulo exista
grep -rniE "reserv|booking|availability|party_size|PackageAvailability|DateAlreadyReserved|min_lead|expires_at" app tests alembic --include=*.py

# Renombrado max_capacity -> party_size: debe quedar solo en la migración histórica a0f621304d75
grep -rn "max_capacity" app tests alembic --include=*.py

# Índice único parcial con ambos dialectos (BE-31)
grep -rnE "postgresql_where|sqlite_where" app alembic --include=*.py

# Commits en repositorios (A3, solo en el código nuevo según PLAN §2b)
grep -rn "commit()" app/repositories

# Registro de excepciones y rutas
grep -n "_DOMAIN_ERROR_STATUS\|HTTP_409" app/main.py
grep -n "include_router" app/main.py
grep -n "__all__" app/models/__init__.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `aa60d86` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` = `git rev-parse origin/develop`)
- Rama: `item/be-19` (HEAD `7e582c2`, un commit de documentación sobre `develop`)
- Comando: `./venv/Scripts/python.exe scripts/check.py` (Python 3.14.3), salida 0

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
- pytest: `866 passed, 29 warnings in 37.32s` (0 failed)
- Cobertura total: `98.74%` (`Required test coverage of 92.0% reached.`)
- ruff format: `75 files already formatted` · ruff check: `All checks passed!`
- mypy: `Success: no issues found in 70 source files`
- import-linter: `Contracts: 4 kept, 0 broken.` (Capas api | cli -> services -> repositories -> models KEPT;
  Los servicios no conocen el transporte HTTP KEPT; Los repositorios solo conocen SQLAlchemy y los modelos KEPT;
  Los modelos y los schemas no dependen de capas superiores KEPT)
- docs: `Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).`

La compuerta está en verde antes de tocar nada.

## Conclusión para el planificador
El módulo no existe en ningún rincón: el plan construye desde cero los modelos `Reservation` y la ventana de
disponibilidad, amplía `TouristService` (no un `Package`), y añade migración, repositorio, servicio, router y tests,
registrando cada pieza en sus inventarios (`__all__`, `EXPECTED` de `test_models_schema.py`, `test_route_guards.py`,
`_DOMAIN_ERROR_STATUS` con entrada propia por tipo exacto y la primera a 409). Decisiones previas que el plan no puede
saltarse: nombres de rutas y FK (`/servicios`, `service_id` frente a `package_id`), la estrategia de atomicidad (hoy
cada repositorio y la auditoría hacen `commit()`; A3 solo en el código nuevo) y el `Index` con `postgresql_where` y
`sqlite_where`. El renombrado `max_capacity` → `party_size` es cambio de contrato (`!`, ADR-0025): migración nueva con
`alter_column`, nunca editar `a0f621304d75`; conviene aislarlo en su propia fase. Fuera de alcance: pagos (BE-16),
historial (BE-17), métricas (BE-18), suite sobre Postgres (B-FUTURO) y el `commit()` de los repositorios existentes.

## Adenda — decisiones de David antes de planear (30 nov 2026, escrita entre las 15:49 y las 15:57, sesión Mentor)

Resuelve lo que la conclusión deja abierto y **cambia su alcance**: donde la "Conclusión para el planificador" y esta
adenda difieran, rige la adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice
"propón", espera alternativas medidas y la elección la aprueba David en el plan; lo demás (fases, tests, commits) es
suyo. Regla del verificador: no reescribir, añadir. **Veredicto aceptado: confirmada. Línea base aceptada:**
`aa60d86`, compuerta completa en verde (866 passed · 98,74 % · ruff 0 en 75 · mypy 0 en 70 · 4 kept).

Contraste de la sesión Mentor contra el código de `7e582c2`, sin correcciones de hecho en lo citado:
`app/main.py:100-115`, `:121-132` y `:153`; `app/repositories/service_repository.py:58-72`; las 27 líneas de tests y
las seis de `app/` con `max_capacity`; los seis `commit()` de `app/repositories/`. El rincón 5 es más ancho de lo
que dice: `app/api/routers/service.py` tiene diez rutas y ninguna es `GET /servicios/{id}`, ni pública ni de admin.
**No contrastado:** nada del cliente Flutter (no está conectado a la sesión).

**Dos correcciones a esta verificación:**
- **El rincón 2 no se aplica.** ADR-0010, punto 4, dice que el tipo SQL se omite cuando el tipo de Python lo
  determina (`int`, `bool`): la columna renombrada sigue con `mapped_column()` sin tipo, como `id`
  (`app/models/service.py:35`), e `is_available` no se toca. La frase de AGENTS §3 ("tipo SQL explícito en cada
  `mapped_column`") es la copia que diverge de su dueño; AGENTS lo edita David.
- **El "Fuera de alcance" de la conclusión (líneas 152-153) lo sustituye la decisión 1.**

### Decisiones

1. **Decidido (David, 15:49): BE-19 se parte en dos y este ítem lleva solo el esquema.**
   - **Entra:** el renombrado de `max_capacity` a `party_size` (modelo, schemas, `app/main.py:49`, tests y columna);
     las columnas nuevas de `tourist_services` (`availability_mode`, `min_lead_days`); las tablas
     `service_availability_windows` y `reservations`, con sus modelos, sus enums y el índice único parcial; la
     migración; los inventarios que los modelos nuevos rompen (`app/models/__init__.py`,
     `tests/test_models_registry.py`, `tests/test_models_schema.py`); el addendum de la decisión 7.
   - **No entra:** ninguna ruta, schema de reserva, repositorio ni servicio de reservas; ninguna excepción de
     dominio nueva; la Unit of Work; el guard de turista. Todo eso es `(backlog BE-70)`. Tampoco la consulta de
     disponibilidad `(backlog BE-17)`, ni el registro de las franjas por un admin `(backlog BE-73)`, ni ninguna
     cancelación: las de ASOPRADO son `(backlog BE-71)` y las del turista `(backlog BE-72)`. Si hace falta
     `GET /servicios/{id}` se decide al construir la pantalla del cliente (David, 16:45).
   - En este ítem **ningún DTO gana campos**: `availability_mode`, `min_lead_days` y las franjas existen en la base
     y en los modelos y nadie los lee ni los escribe por HTTP todavía. El único cambio de contrato es el de la
     decisión 3.
2. **Decidido (David, 14:29): nombres.** Tablas en inglés, como las que existen: `reservations` y
   `service_availability_windows`. Clave foránea al paquete: `service_id`, como la de `service_images`
   (`app/models/service.py:62`); al usuario: `user_id`. Donde ADR-0002 escribe `Package`, `package_id`,
   `PackageAvailabilityWindow` o `uq_reservation_active_package_date`, el código dice `TouristService`,
   `service_id`, el modelo de `service_availability_windows` y un índice nombrado con `service`. Los nombres de los
   modelos y del índice, del planificador. Las rutas nuevas, cuando existan (BE-70, BE-17), irán en español.
3. **Decidido (David, 14:29 y 15:09): `party_size` sustituye a `max_capacity` en todas partes, también en la clave
   del JSON** de `/servicios` (sin alias: los alias son de `(backlog P2)`, decisión de BE-65). **Es un cambio de
   contrato:** el commit que lo introduce lleva `!` (ADR-0025) y un cliente sin actualizar deja de crear y de leer
   paquetes `(backlog FE-21)`. La validación del campo no cambia (`gt=0`, `le=30`). Va aislado en su propia fase.
   La columna se renombra con `alter_column`, nunca con borrar y crear: las bases desplegadas tienen paquetes.
4. **Decidido (David, 14:29 y 15:09): la antelación mínima es de 1 día y nunca 0.** `min_lead_days` nace con valor
   1 en todos los paquetes, los que existen y los nuevos, y nadie la edita por ahora. **Propón** cómo garantiza la
   base que no baje de 1 (ADR-0002: la invariante vive también en la base).
5. **Decidido (David, 15:09): las franjas de disponibilidad entran en el backend de este bloque;** lo que va
   después es la pantalla. Aquí, solo su tabla y `availability_mode`. **Decidido (David, 16:17): los paquetes que ya
   existen quedan en `always`** (reservables cualquier día), y son los únicos; en `staging` no debe quedar ninguno
   así, aunque haya que borrar sus paquetes y crearlos de nuevo (hoy `staging` no tiene ningún paquete conocido,
   bitácora `2026-11-30`). **Decidido (David, 16:45): un paquete nuevo nace sin fechas:** en `date_ranges` y sin
   ninguna franja, así que no se puede reservar hasta que alguien registre las suyas `(backlog BE-73)`. La
   migración distingue las dos cosas: las filas que encuentra pasan a `always`; las que se creen después nacen en
   `date_ranges`. **Propón** cómo (valor de relleno frente a valor por defecto) y mídelo en las dos direcciones.
   Corre igual en todas las bases: antes de promover a `staging` o a `main` David cuenta sus paquetes (aviso 1).
6. **Decidido (BE-31, 9 nov; medido el 30 nov): el índice único parcial lleva `postgresql_where` y `sqlite_where`
   con la misma condición** (estado `pending` o `confirmed`), sobre el paquete y la fecha. Medido por la sesión
   Mentor fuera del repo (SQLAlchemy 2.0.48, aiosqlite 0.22.1, asyncpg 0.31.0; SQLite 3.53.1 y PostgreSQL 16.2;
   modelos de réplica): el DDL es el mismo texto en los dos motores (`CREATE UNIQUE INDEX … ON reservations
   (service_id, reservation_date) WHERE status IN ('pending', 'confirmed')`) y los dos rechazan una segunda fila
   viva y aceptan una tras `cancelled` o `expired`. El DDL de PostgreSQL lo congela `tests/test_models_schema.py`.
7. **Decidido (David, 14:29): la diferencia de nombres con ADR-0002 se resuelve con un addendum a ADR-0002**
   (ADR-0009: dice cómo se llaman las cosas, no cambia la decisión). Lo dicta el plan y lo escribe una fase. El ADR
   nuevo sobre quién reserva es de BE-70, y el de quién cancela, de BE-71 y BE-72; ninguno es de este ítem.
8. **Decidido (David, 15:33): la suite sigue sobre SQLite** y lo que SQLite no ve lo prueba David a mano contra su
   PostgreSQL local antes del PR, con pasos escritos en el plan. Para este ítem, los del aviso 1.
9. **Decidido (David, 16:45): borrar un paquete o un usuario nunca borra sus reservas** (el MVP usa borrado
   lógico). **Y, con sus palabras:** "a nivel de bd sí me hace sentido que un paquete o usuario se diferencie de
   otro por el uid […] pero a la hora de mostrar la info debe ir la cédula". Por tanto `user_id` apunta a
   `users.id` (la clave primaria), como `service_images.service_id` apunta a `tourist_services.id`; mostrar y
   buscar por cédula es asunto de los DTO y las rutas de `(backlog BE-17)`, no de este ítem. **Confirmado por David
   (18:24).** **Propón** el `ON DELETE` de cada clave
   foránea nueva; el de las franjas puede seguir al de `service_images`.
10. **Dicho por David (17:59): un paquete puede ofrecerse en fechas sueltas, que no están seguidas** (su ejemplo: el
    12, el 15 y el 19 de un mes y el 3 del siguiente), y no solo en franjas. La tabla de franjas de este ítem tiene
    que poder guardarlas. **Propuesta de la sesión Mentor, confirmada por David (18:24):** una
    fecha suelta es una franja cuyo primer y último día son el mismo. **Propón** la restricción de la tabla (que el
    final no sea anterior al inicio) y si la base impide o no dos franjas del mismo paquete que se solapen. Cómo las
    registra un admin es `(backlog BE-73)`, no este ítem.

### Avisos para planear y ejecutar

1. **Toca `app/models/` y `alembic/`: David tiene su PostgreSQL local (16.14) encendido antes de planear.** Los
   pasos contra una base real los corre David, no un agente, escritos en `cmd` y con el resultado esperado al lado:
   `alembic current` y `alembic check` antes y después; el conteo de paquetes con su valor antes y después del
   renombrado; la migración contra un volcado de `staging` tomado ese día y restaurado en un contenedor
   `postgres:16` (comando en la bitácora `2026-11-28`); la presencia del índice con su `WHERE` y de cada restricción
   en la base; dos `INSERT` seguidos sobre el mismo paquete y fecha, con la salida literal `(backlog BE-31)`; y,
   tras migrar, el modo de disponibilidad de cada paquete que ya existía y el de uno creado después (decisión 5).
2. **Las tres comprobaciones de la migración** `(PLAN §2b)`: el renombrado es un `alter_column` (dicho de memoria
   por la sesión Mentor, sin leerlo hoy: `--autogenerate` no detecta un cambio de nombre y propone borrar y crear;
   confírmalo en Context7); el `WHERE` del índice parcial está en el SQL; y corre contra el volcado de `staging`.
3. **`alembic check` no compara restricciones `CHECK`** (ADR-0016): si la decisión 4 usa una, su presencia se
   comprueba en `pg_constraint`, y en SQLite pide `batch_alter_table`.
4. **Enums nuevos con `name=`** (ADR-0010). En PostgreSQL son tipos que la migración crea y que su `downgrade`
   borra; mide las dos direcciones.
5. **La suite no activa las claves foráneas de SQLite** (ningún `PRAGMA foreign_keys` en `tests/` ni en
   `conftest.py`): medido el 30 nov, una fila con un `service_id` inexistente se acepta en SQLite como corre la
   suite y se rechaza con el `PRAGMA` y en PostgreSQL. **Mide en una copia cuántos de los 866 tests caen con
   `PRAGMA foreign_keys=ON` y propón** si entra como fase de este ítem o queda como residual con fila.
6. **Las filas de auditoría anteriores llevan la clave `max_capacity`** y no se migran (precedente: ADR-0021, punto
   7). Declara en el plan qué muestra el historial después del renombrado.
7. **Mide en copias `git archive`**, nunca sobre el árbol; los mutantes, también en copias (E1 de BE-38). El plan
   llega medido: RED y GREEN de cada fase y la compuerta entera.
8. **Una migración escrita a mano la reescribe el hook de formato** `(backlog AF-18)`. Si Windows bloquea la
   librería de import-linter, el ítem lleva una enmienda como la E1 de BE-50 `(backlog AF-17)`.
9. **Ningún agente cambia el número de versión** (ADR-0025); el `!` va en el commit del renombrado y basta.
10. La viñeta de AGENTS §3, si el plan propone una, la commitea David después de la última auditoría.

## Adenda 2 — una regla de BE-70 que puede tocar esta tabla (30 nov 2026, 19:30, sesión Mentor)

No cambia ninguna decisión de la adenda anterior. David decidió a las 19:29, para `(backlog BE-70)`, que **un turista
tiene como mucho una reserva sin pagar a la vez**, en toda la plataforma. Si esa regla la garantiza también la base
(ADR-0002), el índice sería de la tabla `reservations`, que crea este ítem. **Propón** si entra en la migración de
este ítem (un segundo índice único parcial, por usuario, sobre las reservas `pending`) o si lo añade BE-70 junto a
la regla, y con qué coste en cada caso. Ten presente el hueco anotado en esa fila: una `pending` vencida sigue
diciendo `pending` hasta que algo la vence. David lo aprueba en el plan.
