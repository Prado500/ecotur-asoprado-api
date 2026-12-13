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
