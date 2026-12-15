# Verificación — BE-17: consultas de reservas (historial, disponibilidad por rango y métricas por estado de BE-18)

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md` §B, fila BE-17 (línea 75), con la nota de BE-70 que añadió la versión 1.35
(residual R4), y la fila hija BE-18 (línea 76), que se salda como fase de este ítem y esta verificación mide
(AGENTS §8). La fila no cita ningún tag de auditoría: el informe de sep-2026 no aplica.
**Fecha:** 2026-12-12

## Qué describe el ítem

Una funcionalidad que falta, no código que sobra: las **consultas** de reservas, sobre lo que dejaron BE-19 (esquema) y
BE-70 (`POST /reservas/`). Según la fila: (1) un turista consulta **solo sus** reservas, en un endpoint paginado;
(2) admins y superadmins consultan el historial de reservas **por usuario, buscado por cédula**, y cada reserva se
muestra con la cédula de su turista, nunca con su id (antes de `B-PAGOS`: quién, estado, creación y vencimiento; lo
completo es BE-77); (3) la **disponibilidad de un paquete por rango**, consultable sin iniciar sesión (el
`GET /packages/{id}/availability?from=&to=` de ADR-0002, con nombre en español); (4) **BE-18**: un endpoint de
agregados, reservas por estado (los ingresos son BE-75). La nota R4 exige que todo lector decida con la definición
única de reserva viva y no con la columna `status`. Fuera: IP (BE-76), datos de pago y cancelación (BE-16, BE-71, BE-72,
BE-77), cliente (FE-13), `GET /servicios/{id}` (se decide con la pantalla del cliente).

## Evidencia en el código

**Ninguna ruta lee reservas (el núcleo del ítem no existe).**
- `app/main.py:218` — `app.include_router(reservation.router, prefix="/reservas", tags=["Reservas"])`.
- `app/api/routers/reservation.py:13` — única ruta del router: `@router.post("/", response_model=ReservationResponse,
  status_code=status.HTTP_201_CREATED)`. Ningún `GET`. De los 23 decoradores de ruta de `app/` (22 en routers y
  `GET /`, `app/main.py:221`), es la única de reservas.
- `tests/test_route_guards.py:58` — el inventario solo conoce `ProtectedRoute("POST", "/reservas/", "tourist", …)`;
  `:87-89` `_TOURIST_PAST_TOURIST_GUARD` solo `("POST", "/reservas/"): 422`; `PUBLIC_ROUTES` (`:91-104`) no tiene
  ninguna ruta de disponibilidad.
- `app/repositories/reservation_repository.py` — sus métodos: `add` `:38`, `expire_overdue` `:55`, `has_unpaid` `:75`
  (un turista, solo `pending` viva), `holds_date` `:92` (un paquete, **un** día), `count_expired_unpaid` `:110` (un
  turista, una ventana de horas), `live_from` `:136` (un paquete desde una fecha, sin tope, con `selectinload(user)`).
  Ninguno lista por usuario ni por cédula, ninguno acota un rango de fechas por arriba, ninguno agrupa por estado.
- `app/services/reservation_service.py` — `create_reservation` `:60` y `reservations_left_outside` `:167`; ningún
  método de historial, disponibilidad ni métricas.

**(1) Historial del turista, paginado: no existe.**
- Guard disponible: `get_current_tourist_user` `app/api/dependencies.py:222-244`, alias `TouristDep` `:254`.
- Paginación: **solo** en `GET /auditoria/`: `app/api/routers/audit.py:12-15` (`limit: int = Query(20, ge=1, le=100,
  …)`, `offset: int = Query(0, ge=0, …)`), `app/services/audit_service.py:119-141`,
  `app/repositories/audit_repository.py:51` (`.order_by(AuditLog.timestamp.desc()).limit(limit).offset(offset)`). Ninguna
  librería de paginación en `pyproject.toml` ni en `constraints.txt`.

**(2) Historial por cédula para admin y superadmin: no existe.**
- Guard disponible: `get_current_admin_user` `app/api/dependencies.py:179-196` admite admin y superadmin (`:192`
  `if current_user.role not in [UserRole.admin, UserRole.superadmin]`); alias `AdminDep` `:252`.
- Búsqueda de usuario por cédula: `app/repositories/user_repository.py:118` `get_user_by_cedula(self, cedula: str,
  include_deleted: bool = False)`; por defecto excluye la papelera.
- **Índices de `reservations`:** `ix_reservations_id` (PK) y dos parciales únicos: `uq_reservation_active_service_date`
  sobre `(service_id, reservation_date)` WHERE `status IN ('pending','confirmed')` (`app/models/reservation.py:54-61`;
  `alembic/versions/b19c3f5a7b32_reservations.py:54-62`) y `uq_reservation_one_pending_per_user` sobre `user_id` WHERE
  `status = 'pending'` (`app/models/reservation.py:62-68`; `alembic/versions/b70a4c1e2d93_reservations_one_pending_per_user.py:31-38`).
  Ningún índice sobre `user_id` para todos los estados; BE-19 lo aplazó a propósito: "ni índice sobre
  `service_id`/`user_id`: nadie los lee hasta BE-73/BE-17" (`docs/deuda/BE-19/plan.md:191`).
- **Cédula en vez de id: la regla ya la cumplen los dos DTO de reservas que existen**, leyendo `user` cargado:
  `app/schemas/reservation.py:47` y `app/schemas/service.py:211` (`cedula: str =
  Field(validation_alias=AliasPath("user", "cedula"))`); relación `user` `app/models/reservation.py:86`; la carga
  asíncrona la hace `selectinload(Reservation.user)` (`app/repositories/reservation_repository.py:149`) o la asignación
  `user=tourist` del alta (`app/services/reservation_service.py:131`).
- `UserResponse` envía las dos cosas: `app/schemas/user.py:157` `cedula: str` y `:162` `id: int` (la fila cita `:158` y
  `:163`: desfase de una línea). El `id` está congelado en `tests/test_user_response.py:26` y `:84` y en
  `tests/test_auth.py:41`.
- "Creación" no se expone: el modelo tiene `created_at` (`app/models/reservation.py:81`), pero `ReservationResponse`
  (`app/schemas/reservation.py:45-52`) da `id`, `service_id`, `cedula`, `reservation_date`, `status`, `total_amount`,
  `party_size_snapshot`, `expires_at`. Sus claves están congeladas: `tests/test_reservations.py:26` (`ANSWER_KEYS`),
  afirmadas en `:167` (respuesta) y `:291` (OpenAPI).

**(3) Disponibilidad por rango, pública: no existe.**
- Ninguna ruta: `grep -rniE "disponibilidad|/availability" app/api` sin resultados. El contrato está en
  `docs/adr/0002-modelo-de-reservas.md:72-73`; su nombre en español es de este ítem (addendum, punto 1, `:124-125`).
- Las piezas de la regla "disponible si y solo si" (ADR-0002 `:66-70`) existen, para **un** día:
  `app/services/availability_rules.py:83` `offers_day(mode, windows, day) -> bool` (modo y franjas; un paquete mal
  formado no ofrece nada); `:104` `check_reservation_day(day, today, min_lead_days) -> None` (antelación y horizonte;
  **lanza** `BusinessRuleViolationError`, no devuelve un booleano); `:18` `OFFER_HORIZON_DAYS = 365`; `:36`
  `colombia_today()`; `:25` `utc_now()`. El plan de BE-70 las dejó "para el calendario de BE-17"
  (`docs/deuda/BE-70/plan.md:607`).
- Estado del paquete: `is_available` y `deleted_at` (`app/models/service.py:72`, `:76`);
  `ServiceRepository.get_service_by_id` excluye la papelera por defecto (`app/repositories/service_repository.py:88`) y
  carga las franjas (`:83`). `min_lead_days` (`app/models/service.py:71`) no sale en ningún DTO
  (`ServiceListResponse` `app/schemas/service.py:150-170`, `ServiceDetailResponse` `:173-192`): solo el servidor puede
  aplicar la antelación.
- Reservas que ocupan días: `holds_date` (`reservation_repository.py:92-108`) pregunta un día por consulta;
  `live_from` (`:136-157`) no tiene tope y carga el turista (cédula).
- `GET /servicios/` ya devuelve `availability_mode` y `availability_windows` (`app/schemas/service.py:166-167`): son las
  franjas configuradas, no los días libres (nota de BE-73 en la fila).

**(4) BE-18, reservas por estado: no existe.**
- `grep -rniE "group_by|func\.sum|metric|m[eé]trica" app --include=*.py`: ninguna línea. Los únicos `func.count()` de
  `app/` son `reservation_repository.py:125` (`count_expired_unpaid`) y `user_repository.py:32`
  (`count_active_superadmins`).

**Nota R4 (definición única de reserva viva), medida.**
- `_holds_its_date` `app/repositories/reservation_repository.py:14-29`: `confirmed`, o `pending` con `expires_at > now`.
- `grep -rn "ReservationStatus.pending" app --include=*.py | grep -v app/repositories/reservation_repository.py` → **1
  línea**: `app/services/reservation_service.py:133` (`status=ReservationStatus.pending,`), el alta: justificada. Igual
  que al cerrar BE-70.
- La columna puede decir `pending` de una reserva vencida: `expire_overdue` solo lo llama el alta
  (`app/services/reservation_service.py:121`). `ReservationResponse.status` (`app/schemas/reservation.py:49`) copia la
  columna: reutilizado en un listado, mostraría `pending` de una vencida; un `GROUP BY status` la contaría como
  `pending`. ADR-0028 punto 7 (`docs/adr/0028-…:56-58`) y consecuencia (`:101-102`: "Métricas, listados y pagos
  (BE-16, BE-17, BE-72) deciden con el punto 7").

## Ficheros afectados (mapa completo)

- `app/api/routers/reservation.py` — solo `POST /`; donde faltan las rutas de historial (turista y admin) y, según se
  decida, la de métricas y la de disponibilidad.
- `app/api/routers/service.py` — `public_router` (`:31`): alternativa para una disponibilidad bajo `/servicios/…`.
- `app/services/reservation_service.py` — sin ningún método de lectura de historial, rango ni agregados.
- `app/repositories/reservation_repository.py` — sin consulta por usuario, por rango con tope ni por estado; es el dueño
  de `_holds_its_date` (R4).
- `app/schemas/reservation.py` — solo `ReservationCreate` y `ReservationResponse` (sin `created_at`); no hay DTO de
  página, de disponibilidad ni de agregados.
- `app/services/availability_rules.py` — reglas de un día; ninguna función de rango.
- `app/api/dependencies.py` — guards (`TouristDep`, `AdminDep`) y `get_reservation_service` (`:91-114`), ya existentes.
- `app/repositories/user_repository.py` — `get_user_by_cedula` (`:118`) para el historial por cédula.
- `app/main.py` — `field_dict` (`:43-60`) traduce los nombres de campo de un 422; los parámetros de consulta nuevos no
  están.
- `app/models/reservation.py` + `alembic/versions/` — solo si se decide un índice sobre `user_id` (migración).
- `tests/test_route_guards.py` — inventario obligatorio de toda ruta nueva (AGENTS §3).
- `tests/test_reservations.py` — `ANSWER_KEYS` (`:26`, `:167`, `:291`) si cambia `ReservationResponse`.
- `tests/test_reservation_repository.py`, `tests/test_reservation_service.py` — pruebas de las capas que crecen.

## Rincones no mencionados por la fuente

1. **CONTEXT §4 dice que no existe paginación** (`docs/CONTEXT.md:241`, "No existe: … pagos, paginación"), pero
   `GET /auditoria/` pagina con `limit`/`offset` (`app/api/routers/audit.py:12-15`). Es el único precedente del repo y
   no usa ninguna librería. Discrepancia documental, no editada.
2. **Desfase de líneas en la fila:** `app/schemas/user.py:158` y `:163` son hoy `:157` (`cedula`) y `:162` (`id`).
3. **Sin índice para leer por usuario ni por estado** (§Evidencia, punto 2): el único índice con `user_id` es
   parcial (`status = 'pending'`), así que no sirve a una consulta del historial con todos los estados; BE-19 dejó la
   decisión a este ítem. Añadirlo es migración: toca `alembic/` y pide el PostgreSQL local de David encendido
   (práctica de CONTEXT §8).
4. **`ReservationResponse` no tiene `created_at`** y sus claves están congeladas en dos aserciones: ampliarlo cambia
   (aditivamente) la respuesta de `POST /reservas/` y rompe `tests/test_reservations.py:167` y `:291`; un DTO aparte
   no.
5. **ADR-0002 frente a ADR-0028 en la disponibilidad:** ADR-0002 (`:78-81`) manda vencer "antes de crear una reserva y
   **al calcular disponibilidad**, en la misma transacción". ADR-0028 solo lo supersede en "hecha por un usuario"
   (`:7-9`) y su punto 8 (`:59-65`) describe el vencimiento en el alta. Si la consulta pública vence, un `GET` anónimo
   escribe en la base y deja filas de auditoría de `system`; si solo lee con el punto 7, se aparta del texto de
   ADR-0002. Lo decide la adenda (y quizá un ADR o un addendum, ADR-0009).
6. **La disponibilidad pública no puede filtrar cédulas:** `live_from` carga el turista; una consulta para la ruta
   pública debe traer solo fechas.
7. **Sin fábrica de reservas en `tests/conftest.py`:** cinco archivos construyen `Reservation(` con un helper local:
   `tests/test_package_availability.py:397` (`_hold`), `tests/test_reservations.py:69` (`_seed`),
   `tests/test_reservations_schema.py:46` (`_reservation`), `tests/test_reservation_repository.py:37` (`_reservation`),
   `tests/test_reservation_service.py:98` (`_seed`). BE-19 eligió fábricas locales (`docs/deuda/BE-19/plan.md:191`);
   un archivo de pruebas nuevo sería la sexta copia.
8. **Métricas antes de `B-PAGOS`:** la aplicación solo escribe `pending` (`reservation_service.py:133`) y `expired`
   (`reservation_repository.py:70`); `confirmed` y `cancelled` solo existen por SQL a mano. "Reservas por estado" da
   hoy, en la práctica, vivas sin pagar frente a vencidas (contando las `pending` caducadas como vencidas, R4).
9. **Casos sin decidir en la fila**, para la adenda: qué responde el historial por cédula de una cédula que no existe
   (404 o lista vacía), de un admin o superadmin (no reservan) y de un turista en la papelera
   (`get_user_by_cedula` lo excluye por defecto); si el listado de admin filtra además por estado (`m5` de la
   secuencia lo decía); qué responde la disponibilidad de un paquete inactivo, mal formado o en la papelera (con
   ADR-0029: 404 papelera, 409 estado, 400 lo enviado, p. ej. un rango invertido o mayor que el horizonte); el orden y
   el tamaño de página; y si el `id` sale de `UserResponse` (la fila lo describe, no lo decide).

## Patrones de detección (copiables)

```bash
# Rutas de reservas (hoy: solo POST /reservas/, línea 13)
grep -rnE "@[a-z_]*router\.(get|post|put|patch|delete)\(" app/api/routers/reservation.py
grep -n "include_router" app/main.py
# Inventario de rutas (hoy: solo POST /reservas/, líneas 58 y 88)
grep -nE "\"/reservas|disponibilidad|metricas" tests/test_route_guards.py
# Consulta de disponibilidad (hoy: ninguna línea, exit 1)
grep -rniE "disponibilidad|/availability" app/api --include=*.py
# Lectores del repositorio y del servicio de reservas (hoy: 6 métodos y 2 métodos)
grep -nE "^    (async )?def " app/repositories/reservation_repository.py app/services/reservation_service.py
# Paginación (hoy: solo /auditoria/; availability_rules.py:5 es "fixed offset" en un docstring)
grep -rnE "\b(limit|offset)\b" app/api app/repositories app/services --include=*.py | grep -v "limit(1)"
# Métricas / agregados (hoy: ninguna línea, exit 1)
grep -rniE "group_by|func\.sum|metric|m[eé]trica" app --include=*.py
# Índices de reservations (hoy: id, service+fecha parcial, user parcial pending)
grep -nE "Index\(|create_index" app/models/reservation.py alembic/versions/*reservation*.py
# R4: fuera del repositorio, cada aparición justificada (hoy: 1, reservation_service.py:133, el alta)
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v app/repositories/reservation_repository.py
# R4: quién compara la columna status (hoy: solo reservation_repository.py:27,28,69,87,129)
grep -rnE "Reservation\.status|status\.in_" app --include=*.py
# Cédula y nunca id en los DTO de reservas (hoy: cedula en reservation.py:47 y service.py:211; ningún user_id)
grep -nE "cedula|user_id|created_at" app/schemas/reservation.py app/schemas/service.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)

- Base develop: `ff8ae62` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` = `git rev-parse
  origin/develop` = `HEAD`: la rama `item/be-17` no lleva commits propios).
- Comando: `./venv/Scripts/python.exe scripts/check.py` (Python 3.14.3), salida 0, en el primer intento (ningún paso
  bloqueado por el entorno; no hizo falta reintentar).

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

- ruff format: `91 files already formatted` · ruff check: `All checks passed!` (0 errores).
- mypy: `Success: no issues found in 86 source files` (0 errores).
- import-linter: `Contracts: 4 kept, 0 broken.` — `Capas: api | cli -> services -> repositories -> models` KEPT;
  `Los servicios no conocen el transporte HTTP` KEPT; `Los repositorios solo conocen SQLAlchemy y los modelos` KEPT;
  `Los modelos y los schemas no dependen de capas superiores` KEPT (`Analyzed 65 files, 200 dependencies.`).
- docs: `Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).`
- pytest: `1111 passed, 45 warnings in 49.44s` (0 failed).
- Cobertura total: **99.02 %** (`TOTAL 1422 10 214 6 99.02%`; `Required test coverage of 92.0% reached`). Líneas sin
  cubrir: `app\db\database.py` 31-35 · `app\main.py` 82 · `app\repositories\user_repository.py` 95 ·
  `app\schemas\user.py` 112, 126 · `app\services\tourist_services_service.py` 76, 352.
- La compuerta no fallaba antes de tocar nada. Cifras iguales a las de PLAN §6 tras BE-70.

## Conclusión para el planificador

Resolver las cuatro consultas que dicta la fila, ninguna existe: historial paginado del turista (`TouristDep`), historial
por cédula para admin y superadmin (`AdminDep`, `get_user_by_cedula`), disponibilidad por rango pública (reusar
`offers_day`, `colombia_today`, `OFFER_HORIZON_DAYS` y la antelación, sin exponer cédulas) y BE-18 (reservas por estado,
como fase dentro de este ítem). Toda lectura decide con `_holds_its_date` / punto 7 de ADR-0028: el estado que se
muestra o se cuenta no puede ser la columna cruda (una `pending` caducada es vencida). Cada ruta nueva entra en
`tests/test_route_guards.py`; las respuestas las arma el router (ADR-0024), con la cédula y nunca el id. Llevar a la
adenda antes de planear: el rincón 5 (¿la disponibilidad vence o solo lee? ADR-0002 frente a ADR-0028), el índice
sobre `user_id` (migración, PostgreSQL local) y los casos del rincón 9. No tocar: cancelaciones (BE-71, BE-72), pagos y
sus datos (BE-16, BE-75), consulta completa (BE-77), IP (BE-76), el barrido programado (BE-82), los 400 de paquetes
(BE-83), el cliente (FE-13) ni el contrato de `POST /reservas/` salvo decisión expresa (rincón 4). Riesgos: el límite de
≤ 5 archivos por fase obliga a varias fases; la suite en SQLite compara horas como texto (lo que dependa de `expires_at`
frente a ahora y del rango lo mide David en PostgreSQL, BE-31); `limit`/`offset` sin orden total da páginas inestables.

## Adenda — decisiones de David antes de planear (13 dic 2026, de las 11:36 a las 13:41; escrita el 13 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera alternativas
medidas y la elección la aprueba David en el plan; lo demás (fases, tests, commits) es suyo. Regla del verificador: no
reescribir, añadir. **Veredicto aceptado: confirmada. Línea base aceptada:** `ff8ae62`, con la compuerta completa en
verde (1111 passed · 99,02 % · ruff 0 en 91 · mypy 0 en 86 · 4 kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había decidido
en las filas BE-17 (`docs/backlog.md:75`) y BE-18 (`:76`). La sección B son sus decisiones del 13 dic. El texto literal
de cada mensaje suyo está en `docs/bitacora/2026-12-13.md`.

Contraste de la sesión Mentor contra el código de `ff8ae62` (solo lectura; no corrió la compuerta ni `pytest`): los
once patrones de detección dan lo que la verificación dice. Tres correcciones:

- **Decoradores de ruta.** La verificación dice "23 decoradores de ruta de `app/` (22 en routers y `GET /`)". Son 24:
  23 en `app/api/routers` (audit 1, reservation 1, service 10, user 11) y `app/main.py:221`.
- **Rincón 5, resuelto** (B1): la disponibilidad solo lee. No es una pregunta abierta para el plan; lo que queda es
  cómo se corrige el texto de los ADR (C1).
- **Rincón 9, el rango invertido:** la verificación lo pone como ejemplo de 400. Es 422 (B7).

### A. Decidido antes de esta adenda (David, del 30 nov al 12 dic; transcrito de las filas BE-17 y BE-18)

- **A1. Un turista consulta solo sus reservas,** en un endpoint paginado por usuario autenticado (30 nov).
- **A2. La disponibilidad de un paquete se consulta sin iniciar sesión** (30 nov), por rango de fechas, y va en este
  ítem (30 nov, 19:29). Es el `GET /packages/{id}/availability?from=&to=` de ADR-0002 (líneas 72 y 73), con nombre en
  español (addendum de ADR-0002, punto 1).
- **A3. BE-18 va en este ítem, como fila hija:** una carpeta, un plan y un PR (30 nov, 15:57). Es la primera parte de
  las métricas, la que no necesita pagos: reservas por estado. Los ingresos por período y la proporción de reservas
  pagadas no son de este ítem (30 nov, 17:59; son la fila BE-75, de `B-PAGOS`).
- **A4. En la base las reservas se relacionan por el id; lo que una persona ve y escribe es la cédula** (30 nov,
  16:45): se busca por cédula y cada reserva se muestra con la cédula de su turista, nunca con su id (ADR-0028, punto
  13). Un paquete no tiene cédula: el cliente lo puede mostrar como `paq_001` a partir del id, sin cambio en la API.
- **A5. `GET /servicios/{id}` no es de este ítem:** se decide al construir la pantalla del cliente.
- **A6. Qué muestra una reserva a un admin o a un superadmin antes de `B-PAGOS`** (1 dic, 11:11; el recorte lo
  escribió la sesión Mentor en la fila y David lo confirma en B5): quién la creó, su estado, cuándo se creó y cuándo
  vence. Los datos de pago y de
  cancelación los guarda el ítem que los produce, y la consulta completa de una reserva es la fila BE-77. La dirección
  IP queda fuera del MVP (fila BE-76).
- **A7. Un paquete activo que se queda sin fechas reservables se sigue mostrando en el catálogo** (7 dic, 14:01): el
  portafolio se ve siempre, y el cliente dice "PRÓXIMAMENTE" cuando la consulta de disponibilidad no devuelve fechas.
  `GET /servicios/` no filtra por fechas.
- **A8. Quien lee reservas decide con la definición única de reserva viva** (`confirmed`, o `pending` con `expires_at`
  posterior a ahora; `_holds_its_date`, `app/repositories/reservation_repository.py:14-29`; ADR-0028, punto 7), y no
  con la columna `status` (12 dic, residual R4 del plan de BE-70). Al abrir este ítem,
  `grep -rn "ReservationStatus.pending" app --include=*.py | grep -v app/repositories/reservation_repository.py` da una
  línea, `app/services/reservation_service.py:133`; cada aparición nueva se justifica.

### B. Decidido por David el 13 dic

- **B1. La consulta de disponibilidad solo lee** (11:36): decide por la hora y no vence nada; no escribe en la base
  ni deja filas de `system`. Es consecuencia de ADR-0028 (el punto 7, líneas 56 a 58: "Todo lector decide con ella";
  el punto 8, línea 59: vence cada creación; y la línea 101, que nombra a BE-17 entre los lectores) y de su decisión
  P1 (b) del 11 dic; David la confirma aquí. La fila BE-82 es la que vence sin esperar a una creación, y no es de este
  ítem.
- **B2. Qué cuenta "por estado" (BE-18)** (11:36): reservas por estado, sabiendo que antes de pagos ninguna está
  pagada. Una `pending` caducada cuenta como vencida (A8).
- **B3. Los códigos de un rechazo en las rutas nuevas son los de ADR-0029** (11:36): un paquete en la papelera, 404,
  igual que un id que no existe; lo que depende del estado, 409; lo que depende de lo enviado, 400; la forma, 422 en
  el DTO.
- **B4. Un paquete activo sin fechas reservables responde lista vacía, no error** (11:36; A7).
- **B5. El listado muestra la creación** (11:36; A6): cada reserva lleva su `created_at`. Cómo se añade es C2.
- **B6. Cada reserva se muestra con la cédula de su turista, nunca con su id** (11:36; A4).
- **B7. La consulta de disponibilidad no rechaza por fechas** (12:16). Devuelve los días reservables del rango y omite
  los demás, estén antes de hoy más la antelación o después del horizonte. Un rango entero fuera de lo reservable
  responde lista vacía. **Un rango invertido es error de forma: 422 en el DTO,** como en ADR-0027 (punto 6, línea 49).
  Es consecuencia de ADR-0002 (líneas 67, 72 y 73: "devuelve las fechas disponibles del rango (el calendario
  deshabilita el resto)") y de A7. Así el cliente pide meses enteros sin conocer el "hoy" del servidor.
- **B8. Un admin o un superadmin consulta también las reservas de un turista que está en la papelera** (12:16; C1 de
  la conversación, opción a): la búsqueda por cédula usa `include_deleted=True`, como `recuperar`
  (`app/services/user_service.py:429`), y no el valor por defecto de `get_user_by_cedula`
  (`app/repositories/user_repository.py:118-122`). Razones puestas delante: ADR-0026, líneas 39 y 40 (la reserva
  conserva a su usuario para "su consulta `(backlog BE-17)` y la revisión de una reclamación"); un admin ya ve la
  cuenta borrada en `GET /usuarios/admin/eliminados` (`app/api/routers/user.py:277`); y `live_from`
  (`reservation_repository.py:136-157`) ya muestra la reserva viva de un turista borrado.
- **B9. El admin no consulta "el historial de una cédula": lista las reservas de la plataforma y filtra** (13:03 a
  13:13). Amplía A6 y lo que la fila decía ("historial por usuario, buscado por cédula"). Una ruta para admin y
  superadmin (`AdminDep`), paginada, con **cinco filtros opcionales y combinables:**
  1. **cédula** del turista (con B8);
  2. **paquete** (`service_id`);
  3. **estado**, el real y no la columna (A8): pedir las `pending` no devuelve una caducada, y pedir las vencidas sí;
  4. **rango del día del servicio** (`reservation_date`, desde y hasta);
  5. **rango del día en que se hizo la reserva** (`created_at`, desde y hasta).
  Sin ningún filtro, lista todas. El historial de una persona es el filtro 1, solo o con otros. **Cada fila muestra
  el estado real** (A8): una `pending` caducada se muestra vencida.
- **B10. El `id` no sale de `UserResponse`** (13:14; `app/schemas/user.py:162`): el backend envía y el cliente
  decide qué pinta (criterio de David del 28 nov). Este ítem no toca el contrato de las rutas de usuarios.
- **B11. El listado del turista (A1) se consulta por cuatro grupos** (13:25 y 13:34): **próximas, pasadas, canceladas
  y vencidas.** Cada reserva está en un grupo y solo en uno:
  - **canceladas:** las `cancelled`, sea cual sea su fecha;
  - **vencidas:** las que vencieron sin pago, por la hora y no por la columna (A8): una `expired`, o una `pending`
    cuyo plazo terminó, la haya marcado ya una creación o no;
  - **próximas:** las vivas (A8) cuyo día del servicio es hoy o posterior;
  - **pasadas:** las vivas cuyo día del servicio es ayer o anterior.
  "Hoy" es la fecha de Colombia (`colombia_today`; ADR-0027, punto 4). Razones de David: las canceladas y las
  vencidas "no pertenecen ni al futuro ni al pasado porque no ocurrieron"; y son dos grupos porque una cancelada
  tiene autor y una vencida solo venció. El turista no tiene los cinco filtros del admin (B9), y nunca ve reservas
  de otra cuenta, envíe lo que envíe.

**B12 a B16: decididos por David a las 13:41.** Eran "propón" de esta adenda (C5, C6, C10, C11 y C13). La otra sesión
Mentor de David (la que lleva con él, en otra conversación, las reglas de reservas y pagos) leyó la adenda sin
commitear a las 13:35 y escribió qué elegiría en cada uno; David leyó ese texto, lo trajo a las 13:38 y a las 13:41
confirmó que las cinco son decisiones suyas. El plan las toma como dadas.

- **B12. Un filtro que no encuentra nada responde lista vacía** (era C5): una cédula que no es de ningún usuario, la
  de un admin o un superadmin (no reservan) y un paquete que no existe. Con B9 son filtros, no "el historial de
  alguien que no existe".
- **B13. La respuesta del listado del admin dice si la cuenta del turista está en la papelera** (era C6; B8). Solo en
  la respuesta del admin. El nombre y la forma del dato son tuyos.
- **B14. El filtro por estado del admin (B9.3) ofrece, además de los cuatro estados, el valor "vivas"** (era C10):
  `confirmed`, o `pending` dentro de su plazo (A8). **El listado del admin no lleva los cuatro grupos del turista**
  (B11): "próximas" es "vivas" más el rango del día del servicio desde hoy, y el admin ya tiene los dos filtros.
- **B15. Los dos rangos del listado del admin (B9.4 y B9.5)** (era C11): un rango invertido es 422, como en B7; un
  solo extremo vale (solo "desde" o solo "hasta"); y en el filtro de creación un día es el día de Colombia, UTC−5
  fijo (`colombia_today`, `app/services/availability_rules.py:36`; ADR-0027, punto 4): quien filtra "creadas el 13
  de diciembre" piensa en el día de Colombia.
- **B16. Una fábrica común de reservas, nueva, en `tests/conftest.py`, usada solo por los tests nuevos** (era C13;
  rincón 7). Los cinco archivos que ya tienen su copia no se tocan. Es el criterio del residual R10 del plan de BE-70
  (`docs/deuda/BE-70/plan.md:1182-1184`): BE-17 es el tercer módulo.

### C. Propón (alternativas medidas; la elección la aprueba David en el plan)

Quedan ocho: C1 a C4, C7 a C9 y C12. Los números de los que David decidió después no se reutilizan.

- **C1. Cómo se corrige el texto de los ADR sobre el vencimiento al calcular disponibilidad.** ADR-0002 (líneas 78 y
  79) dice "Antes de crear una reserva y al calcular disponibilidad"; ADR-0028 lo supersede solo en "hecha por un
  usuario" y su punto 15 (línea 89) deja la disponibilidad fuera. B1 decide el fondo; propón la forma con ADR-0009
  delante (su punto 3: invertir un punto no cabe en un addendum).
- **C2. `created_at` en las respuestas.** Ampliar `ReservationResponse` cambia la respuesta de `POST /reservas/`,
  cuyas claves David aceptó el 11 dic, y rompe `tests/test_reservations.py:167` y `:291`. **Sin decisión expresa
  suya, va un DTO aparte.**
- **C3. Índices.** BE-19 dejó para este ítem el índice sobre `user_id` (`docs/deuda/BE-19/plan.md:191`). Con B9 las
  consultas son más: por turista, por paquete, por los dos rangos y por estado. Propón, con medición, cuáles se crean
  (migración) y cuáles no, y por qué.
- **C4. Orden y tamaño de página** de los dos listados (el del turista y el del admin). Precedente:
  `app/api/routers/audit.py:12-15` (`limit` 20, de 1 a 100; `offset`). Con un orden total, para que las páginas no
  cambien entre peticiones. Para el del turista, las fuentes de B11 ponen primero las próximas.
- **C5 y C6.** Decididos por David: B12 y B13.
- **C7. Disponibilidad de un paquete inactivo o mal formado:** rechazo (los códigos, en B3) o lista vacía. Dato: el
  catálogo público solo lista los activos que no están en la papelera
  (`app/repositories/service_repository.py:39`), y un paquete mal formado no ofrece ningún día (`offers_day`,
  `app/services/availability_rules.py:83`).
- **C8. Un tope al tamaño del rango de la disponibilidad,** porque la ruta es pública y sin él alguien puede pedir
  diez años. Si lo hay, es regla de forma (422); precedente: el tope de 366 franjas de ADR-0027 (punto 5, línea 47).
- **C9. La forma de la respuesta de BE-18:** qué estados lista, quién la ve y si lleva período.
- **C10 y C11.** Decididos por David: B14 y B15.
- **C12. Los nombres de las rutas y de sus parámetros,** en español como sus vecinas (ADR-0023; addendum de ADR-0002,
  punto 1). **Dónde vive la de disponibilidad no es una propuesta:** ADR-0002 (línea 72) la cuelga del paquete
  (`GET /packages/{id}/availability`), así que va bajo `/servicios/{id}/…`; queda traducirla, no reubicarla. También
  la forma del parámetro de los grupos de B11 (su nombre, sus cuatro valores y qué responde la ruta cuando no se
  envía).
- **C13.** Decidido por David: B16.

### D. Avisos para planear y ejecutar

- **Mide el plan antes de entregarlo,** en copias `git archive` y nunca sobre el árbol; la petición viaja con
  `/deuda-planear`.
- **La disponibilidad pública no lleva cédulas ni datos de ninguna reserva** (rincón 6): solo fechas. `live_from`
  carga al turista; hace falta una consulta que traiga solo fechas.
- **El listado del turista (A1) lleva los grupos de B11 y nada más,** paginado y con el estado real en cada fila.
  Un test fija que un turista no ve reservas de otra cuenta.
- **Toda ruta nueva entra en `tests/test_route_guards.py`** (AGENTS §3): la del turista, con `TouristDep`; la del
  admin y la de BE-18, con el guard que propongas en C9; la de disponibilidad, en `PUBLIC_ROUTES`.
- **El router arma la respuesta** (ADR-0024) con DTO de salida que no heredan de uno de entrada.
- **Los parámetros de consulta nuevos no están en `field_dict`** (`app/main.py:43-60`), que traduce los nombres de
  campo de un 422.
- **Lo que la suite sobre SQLite no ve:** SQLite guarda las horas como texto. Dependen de una comparación de horas
  en SQL el estado real (`expires_at` frente a ahora) y el filtro de creación (B9.5). Escribe los pasos que David
  corre a mano contra su PostgreSQL local, y avísale en el plan de cuándo lo necesita encendido (también si C3 trae
  migración).
- **Los pasos de David van para `cmd`,** en bloques cortos para copiar, con lo esperado aparte; un solo `set /p` por
  bloque; nada que deje una clave o un token en la pantalla; el token de acceso dura 30 minutos
  (`app/core/config.py:50`); en su equipo el puerto 5433 lo usa otro PostgreSQL y `docker-compose.yml` reserva el
  8000: antes de levantar algo, `netstat`.
- **CONTEXT §4 dice que no existe paginación** (rincón 1) y `GET /auditoria/` pagina: lo corrige el cierre del
  ítem, no el plan.

### Fuentes leídas por la sesión Mentor el 13 dic, en extracto (no son decisiones)

Pedidas por David para B9. Leídas con una herramienta que devuelve un resumen de la página, no la página; quien las
cite en un ADR las lee enteras. Son documentación de producto: dicen qué filtra el listado de reservas de cada API, y
ninguna recomienda nada.

- Rezdy, API para proveedores, `GET /v1/bookings` (https://developers.rezdy.com/rezdyapi/index-supplier.html):
  estado, producto, rango de la fecha reservada, rango de la fecha de creación, nombre del cliente.
- Cloudbeds, `getReservations` (https://developers.cloudbeds.com/reference/get_getreservations-2): estado, rango de
  la fecha en que se reservó, rangos de entrada y de salida, huésped, habitación.
- Square, Bookings API, `GET /v2/bookings`
  (https://developer.squareup.com/reference/square/bookings-api/list-bookings): cliente, empleado y local, opcionales;
  rango de la hora de inicio. Sin filtro por estado.
- KennelBooker (https://developer.kennelbooker.com/Filtering): rango de entrada, estado, cliente, servicio; los
  filtros se combinan antes de paginar. Proveedor pequeño: la fuente más débil.

El rango sobre la fecha del servicio está en las cuatro; el cliente como filtro opcional, en tres; el estado, en tres;
el rango por creación, en dos.

Pedidas por David para B11 (el listado del propio cliente), leídas en los extractos de una búsqueda web; son páginas
de ayuda de productos, salvo la última:

- Airbnb (https://www.airbnb.com/help/article/2064): las reservas vigentes en "Trips", las pasadas aparte y las
  canceladas aparte.
- Spotnana (https://spotnana.freshdesk.com/support/solutions/articles/72000606528), Expensify Travel
  (https://help.expensify.com/articles/travel/managing-trips/View-Upcoming-and-Past-Trips), Ostrovok
  (https://help.ostrovok.ru/en/articles/10730671) y Travelnest
  (https://travelnest.freshdesk.com/support/solutions/articles/101000432328-view-your-bookings): tres pestañas o
  filtros, próximas, pasadas (o completadas) y canceladas; en Travelnest, las próximas por defecto.
- Withlocals (https://helpcenter.withlocals.com/en/articles/633871): sin filtro; las próximas primero, y las pasadas
  y las canceladas debajo de un separador.
- Microsoft Dynamics 365 Commerce, historial de pedidos
  (https://learn.microsoft.com/en-us/dynamics365/commerce/order-history-module): filtro por fecha, canal y estado.
- Baymard Institute, investigación de usabilidad sobre el historial de pedidos
  (https://baymard.com/research-articles/accounts-and-self-service-ux-research-2026): sin el estado de cada pedido a
  la vista y sin medios para identificar el que se busca, el usuario se retrasa. El extracto no dice qué filtros; las
  guías detalladas son de pago y no se leyeron.

Ninguna da al cliente filtros por producto ni por fecha de creación. El grupo "vencidas" no sale de estas fuentes:
es de David, porque en Ecotur una reserva sin pagar vence sola.

### Fuera de este ítem

Cancelaciones (filas BE-71 y BE-72); pagos y sus datos (BE-16, BE-75); la consulta completa de una reserva (BE-77);
la dirección IP (BE-76); la tarea programada que vence (BE-82); los 400 de las rutas de paquetes (BE-83); el cliente
(FE-13); `GET /servicios/{id}` (A5); el `id` de `UserResponse` (B10); el contrato de `POST /reservas/`, salvo decisión
expresa (C2). **Y lo que pasa con las reservas vivas de un turista que borra su cuenta** (David, 13 dic, 12:16:
borrarla obliga a liberar el cupo): hoy borrar una cuenta no mira sus reservas; va a una fila propia del backlog, no
a este ítem.
