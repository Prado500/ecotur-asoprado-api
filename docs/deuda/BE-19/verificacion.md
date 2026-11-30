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
