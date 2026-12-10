# Verificación — BE-70: un turista crea una reserva

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md` §B, fila BE-70 (línea 128), con las filas que viajan dentro de ella sin plan
propio: BE-13 (línea 71) y A3 (§A2, línea 152) + sección A3 del informe
`docs/archive/auditorias/Auditoría Ecotur-ASOPRADO.html` (línea 472).
**Fecha:** 2026-12-10

## Qué describe el ítem

Es una funcionalidad que falta, no código que sobra: la mitad de BE-19 que escribe en `reservations`. Un turista crea
una reserva `pending` de un paquete en una fecha, con el precio congelado y 30 minutos para pagar (repositorio, servicio
y ruta en español), con un guard nuevo de "solo turista", antelación mínima de 1 día contada en hora de Colombia,
una sola `pending` viva por turista (índice único parcial en la migración de este ítem), espera tras 3 vencidas en 24 h
(dos campos de `Settings`), la colisión del índice traducida a una excepción de dominio → 409, auditoría de la creación
y del vencimiento, la respuesta del recorte de franjas de `PUT /servicios/{id}` (provisional desde BE-73), que un
paquete mal formado no se pueda reservar, la guardia de BE-13 (paquete inactivo o eliminado → 409) y la Unit of Work de
A3 (código nuevo sin `commit()` en el repositorio). No contiene cancelaciones (BE-71, BE-72).

## Evidencia en el código

**Nada escribe reservas (el núcleo del ítem no existe):**
- `app/models/reservation.py:34` — `class Reservation(Base)`: el modelo existe (BE-19) y es lo único de reservas en `app/`.
- `grep -rniE "reserv" app --include=*.py`: fuera del modelo, solo `app/models/__init__.py:8,14` (registro), un
  texto de `app/core/email.py:111` ("derechos reservados"), `app/schemas/service.py:130` (descripción del modo) y
  `app/services/tourist_services_service.py:186` (docstring). Ningún repositorio, schema, servicio ni router de reservas.
- `app/repositories/` — solo `audit_repository.py`, `service_repository.py`, `user_repository.py`.
- `app/api/routers/` — solo `audit.py`, `service.py`, `user.py`; `app/main.py:204-206` incluye esos tres routers.
- `alembic/versions/b19c3f5a7b32_reservations.py:32` — "The table is born empty; nothing writes it until backlog BE-70."
- Escritores de `Reservation(` en todo el repo: solo tests que insertan a mano
  (`tests/test_reservations_schema.py:53`, `tests/test_package_availability.py:406`).

**Índice "una `pending` por turista" (decisión 5 / P5 de BE-19): no existe.**
- `app/models/reservation.py:46-55` — un único índice, `uq_reservation_active_service_date` sobre
  `(service_id, reservation_date)`; ninguno sobre `user_id`.
- `alembic/versions/b19c3f5a7b32_reservations.py:54-62` — idem en la migración.

**Guard de "solo turista" (decisión 1): no existe; hay tres guards.**
- `app/api/dependencies.py:91` `get_current_user`, `:150` `get_current_admin_user`, `:170`
  `get_current_superadmin_user`; alias `:197-199` (`UserDep`, `AdminDep`, `SuperadminDep`). Ninguno restringe a
  `UserRole.tourist`.
- `tests/test_route_guards.py:32` — `guard: Literal["superadmin", "admin", "user"]`: el inventario conoce tres tipos.
- `tests/test_route_guards.py:72-76` — `_TOURIST_PAST_USER_GUARD` con tres rutas `/usuarios`.

**"Hoy" en Colombia y relojes (decisión 2):**
- `app/services/availability_rules.py:15` `COLOMBIA_TZ`, `:25` `utc_now()`, `:36` `colombia_today()` — existe desde
  BE-73, en el módulo de reglas de franjas (nota R4 de la fila).
- `datetime.now(UTC)` en `app/`: **9 sitios**, no 8 como dice la fila (el noveno lo añadió BE-73):
  `app/core/security.py:78`, `:80`, `:107`; `app/repositories/user_repository.py:98`;
  `app/services/availability_rules.py:33`; `app/services/tourist_services_service.py:204`;
  `app/services/user_service.py:109`, `:181`, `:211`.
- `app/models/service.py:71` — `min_lead_days` (server_default `"1"`, CHECK `>= 1` en `:55`): la columna existe y
  **ningún código de `app/services` ni `app/repositories` la lee** (solo modelo, migración y tests de esquema).

**Colisión del índice → excepción de dominio (409): no existe.**
- `app/core/exceptions.py` — 11 clases (`:4` a `:213`); no hay `DateAlreadyReserved` ni excepción de reservas.
- `app/main.py:125-136` — `_DOMAIN_ERROR_STATUS` sin entrada de reservas.
- `app/main.py:104-118` — handler global de `IntegrityError`: 409 con texto genérico ("Conflicto de datos..."). Hoy
  una colisión del índice que escapara llegaría ahí, no a una excepción de dominio.

**Parámetros de la espera tras 3 vencidas (decisión 6) y ventana de pago:** no existen.
- `app/core/config.py:37-97` — ningún campo de reservas (ni ventana de pago, ni umbral, ni ventana de 24 h).

**Expiración perezosa y su auditoría (hueco de David, 16:17; 1 dic, 12:03):** no existe ningún código que pase una
`pending` a `expired` (`grep -rn "ReservationStatus.expired" app` → solo la definición en
`app/models/reservation.py:31`).

**Respuesta del recorte de franjas (decisión 9 de BE-73): sigue provisional.**
- `app/api/routers/service.py:150-171` — `PUT /servicios/{service_id}` con `response_model=ServiceDetailResponse`:
  devuelve solo el paquete.
- `tests/test_package_availability.py:395-427` — `test_shortening_a_window_leaves_its_reservations_as_they_are`
  fija hoy ese comportamiento ("what to tell about it comes with backlog BE-70", `:400`) con `set(response.json()) ==
  DETAIL_KEYS` (`:422`). Ese test cambiará con este ítem.

**Guardia de BE-13 (paquete inactivo o eliminado → 409): no existe** (no hay creación de reservas donde ponerla).
- `app/repositories/service_repository.py:70-91` — `get_service_by_id(service_id, include_deleted=False)` excluye
  borrados pero **no filtra `is_available`**: quien lo reutilice para reservar debe comprobar `is_available` aparte.
- `app/models/service.py:72` `is_available`, `:76` `deleted_at`.

**Paquete mal formado no reservable (nota de BE-73, adenda 3):** la regla existe, pero solo se aplica al alta, edición y
activación: `app/services/tourist_services_service.py:81`, `:171`, `:330` llaman a `check_availability`; ningún
camino de reserva la invoca.

**A3 — repositorios con `commit()` (dentro de BE-70): persiste.** 6 `commit()` en `app/repositories/`, 0 en servicios:
- `app/repositories/audit_repository.py:16` (`create_audit_log`)
- `app/repositories/service_repository.py:17` (`create_service`), `:109` (`save_service`)
- `app/repositories/user_repository.py:78` (`create_user`), `:101` (`soft_delete_user`), `:129` (`save_user`)
- `grep -rn "rollback(\|begin()\|begin_nested" app` → 0. `app/db/database.py:29-35` — `get_db` solo abre y cierra la
  sesión; no confirma ni deshace (y sus líneas `31-35` son las únicas sin cubrir de ese archivo: el fixture `client`
  la sustituye, ADR-0011).
- Puntos que crean y después auditan (dos commits; si falla el segundo, el primero queda):
  `app/services/user_service.py:113→116` (registro), `:183→185`, `:283→286`, `:440→442`, `:494→496`
  (`create_administrative_account`, ya invertido por BE-38);
  `app/services/tourist_services_service.py:101→106`, `:175→178`, `:207→208`, `:240→242`;
  `app/services/superadmin_bootstrap.py:64→66`.
- Puntos que auditan **antes** de guardar (el `commit()` de la auditoría confirma también los cambios pendientes de la
  entidad en la misma sesión, antes del `save_*`): `app/services/tourist_services_service.py:405→413`
  (`update_package_details`) y `app/services/user_service.py:368→376` (actualización de usuario).
- El informe (A3) cita `user_service.py:388 antes de :393`, `user_repository.py:38,54,77,110`,
  `service_repository.py:18,68`, `audit_repository.py:19`: numeración de sep-2026, ya desplazada; el caso
  "auditoría antes que creación" de `create_administrative_account` ya no existe (BE-38), el patrón de fondo sí.

## Ficheros afectados (mapa completo)

Existentes que el ítem toca o de los que depende:
- `app/models/reservation.py` — modelo; recibe el índice único parcial por turista (`user_id` donde `pending`).
- `app/models/service.py` — `base_price`, `party_size`, `min_lead_days`, `is_available`, `deleted_at`,
  `availability_mode`, `availability_windows`: lo que se congela y se comprueba al reservar (solo lectura).
- `app/api/dependencies.py` — guard nuevo de turista y factoría del servicio de reservas.
- `app/main.py` — `include_router` del router nuevo; registro de la excepción nueva en `_DOMAIN_ERROR_STATUS`;
  handler genérico de `IntegrityError` (`:104`) como red de seguridad.
- `app/core/exceptions.py` — excepción(es) de dominio nueva(s) (fecha reservada, paquete no reservable, límite de
  `pending`, espera tras vencidas).
- `app/core/config.py` + `.env.example` + `conftest.py` de la raíz — campos de `Settings` del umbral y la ventana
  (ADR-0013, punto 6; `tests/test_config.py` lo exige).
- `app/services/availability_rules.py` — `colombia_today`/`utc_now`; el plan decide si se mueven a un módulo común (R4).
- `app/services/audit_service.py` / `app/repositories/audit_repository.py:16` — auditoría de creación y vencimiento;
  el `commit()` de A3.
- `app/repositories/service_repository.py:17`, `:109`; `app/repositories/user_repository.py:78`, `:101`, `:129` — los
  demás `commit()` de A3 ("repos existentes si cabe").
- `app/db/database.py` — `get_db`, candidato a frontera de la Unit of Work.
- `app/services/tourist_services_service.py` + `app/api/routers/service.py:150-171` + `app/schemas/service.py` —
  respuesta del recorte de franjas en `PUT /servicios/{id}`.
- `tests/test_route_guards.py` — inventario (`:32` tipos de guard, `:39-56` `PROTECTED_ROUTES`, `:72-76`
  `_TOURIST_PAST_USER_GUARD`).
- `tests/test_package_availability.py:395-427` — test que fija la respuesta provisional del recorte.
- `tests/test_models_schema.py` — esquema congelado de modelos; recibe el índice nuevo.
- `tests/conftest.py` — fábricas; `get_db` sobrescrito (ADR-0011).
- `alembic/versions/` — migración nueva (cabeza actual: la de `b19c3f5a7b32` es la última de reservas).
- `docs/adr/` — ADR nuevo de quién reserva (supersede ADR-0002 en "hecha por un usuario", `0002:8`), ADR de la Unit of
  Work y de la colisión del índice (lo propone el planificador).

Nuevos (no existen hoy): repositorio, schemas, servicio y router de reservas; sus tests y su migración.

## Rincones no mencionados por la fuente

1. **`datetime.now(UTC)` está en 9 sitios, no en 8** (fila BE-70, decisión 2): el noveno es
   `app/services/availability_rules.py:33` (`utc_now`, BE-73). Es el reloj único de las reglas de franjas.
2. **`min_lead_days` no lo lee nadie** (`app/models/service.py:71`): la antelación de 1 día es una columna con CHECK,
   sin regla de servicio que la aplique. El plan decide si la regla lee la columna o una constante.
3. **`get_service_by_id` no filtra `is_available`** (`app/repositories/service_repository.py:70-91`): para la guardia
   de BE-13 hay que comprobar `is_available` además de `deleted_at`.
4. **Handler global de `IntegrityError`** (`app/main.py:104-118`): una colisión que no se traduzca en el servicio sale
   igualmente como 409, pero con texto genérico y sin excepción de dominio; un test que solo mire el código 409 no
   distingue un camino del otro.
5. **Auditoría antes de guardar** (`tourist_services_service.py:405→413`, `user_service.py:368→376`): con el
   `commit()` en `AuditRepository`, el commit de la auditoría ya confirma la entidad modificada; quitar ese `commit()`
   (A3) cambia cuándo se confirma la edición en esos dos caminos.
6. **`get_db` sin cobertura** (`app/db/database.py:31-35`, 69,23 % del archivo): si la Unit of Work vive en `get_db`,
   la suite no la ejecuta (el fixture `client` la sustituye, ADR-0011); el override del test tendría que replicar la
   misma frontera o la cobertura no la ve.
7. Del informe A3: las líneas citadas están desplazadas y el caso de `create_administrative_account` ya lo invirtió
   BE-38; el fondo (dos transacciones sin atomicidad) persiste en los diez puntos crear→auditar listados arriba.

## Patrones de detección (copiables)

```bash
# Núcleo: código que escribe reservas (hoy: solo el modelo y su registro)
grep -rniE "reserv" app --include=*.py
ls app/repositories app/api/routers app/schemas app/services
grep -rn "Reservation(" app tests alembic --include=*.py
grep -rn "include_router" app/main.py

# Índice por turista (hoy: solo uq_reservation_active_service_date)
grep -rn "Index(\|create_index" app/models/reservation.py alembic/versions/

# Guards y su inventario
grep -n "^async def get_current\|Dep = Annotated" app/api/dependencies.py
grep -n "Literal\[\|_TOURIST_PAST_USER_GUARD" tests/test_route_guards.py

# Relojes y "hoy en Colombia"
grep -rn "datetime.now" app --include=*.py
grep -rn "colombia_today\|COLOMBIA_TZ\|min_lead_days" app --include=*.py

# Excepción de dominio y Settings
grep -n "^class " app/core/exceptions.py
grep -n "_DOMAIN_ERROR_STATUS\|IntegrityError" app/main.py
grep -niE "reserv|pending|unpaid|expired" app/core/config.py .env.example

# Expiración perezosa
grep -rn "ReservationStatus.expired" app --include=*.py

# A3: commits fuera de una frontera de transacción
grep -rn "\.commit(" app --include=*.py
grep -rn "rollback(\|begin()\|begin_nested" app --include=*.py

# Respuesta provisional del recorte (BE-73, decisión 9)
grep -rn "BE-70" app tests alembic --include=*.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)

- Base develop: `0f34c7c` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` = `git rev-parse
  origin/develop`; la rama `item/be-70` lleva 2 commits de documentación por delante: `9c24953`, `d15a638`).
- Comando: `./venv/Scripts/python.exe scripts/check.py` (Python 3.14.3), salida 0.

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

- ruff format: `82 files already formatted` · ruff check: `All checks passed!` (0 errores).
- mypy: `Success: no issues found in 77 source files` (0 errores).
- import-linter: `Contracts: 4 kept, 0 broken.` — `Capas: api | cli -> services -> repositories -> models` KEPT;
  `Los servicios no conocen el transporte HTTP` KEPT; `Los repositorios solo conocen SQLAlchemy y los modelos` KEPT;
  `Los modelos y los schemas no dependen de capas superiores` KEPT.
- docs: `Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).`
- pytest: `992 passed, 40 warnings in 43.50s` (0 failed).
- Cobertura total: **98.89 %** (`Required test coverage of 92.0% reached`). Líneas sin cubrir:
  `app\db\database.py` 31-35 · `app\main.py` 76 · `app\repositories\user_repository.py` 95 ·
  `app\schemas\user.py` 112, 126 · `app\services\tourist_services_service.py` 76, 352.
- La compuerta no fallaba antes de tocar nada.

## Conclusión para el planificador

Resolver el ítem entero tal como lo dicta su fila: repositorio, schemas, servicio y ruta en español de creación de
una reserva `pending` (precio y `party_size` congelados, `expires_at` a 30 min), guard nuevo de turista con su tipo en
el inventario de `tests/test_route_guards.py` y su ADR que supersede ADR-0002 en "hecha por un usuario"; la migración
del índice único parcial por turista (tabla vacía hoy); la antelación con `colombia_today` (decidir si sale de
`availability_rules.py` y si se lee `min_lead_days`, que hoy nadie lee); los dos campos de `Settings` con
`.env.example` y `conftest.py`; la excepción de dominio registrada en `_DOMAIN_ERROR_STATUS`, sin leer el texto del
`IntegrityError`; la guardia de BE-13 (comprobar `is_available` además de `deleted_at`) y la de paquete mal formado
(`check_availability`); la auditoría de creación y vencimiento (el autor del vencimiento no es quien lo dispara); dónde
se decide el estado real de una `pending` caducada; y la respuesta del recorte de `PUT /servicios/{id}`, que cambia
`tests/test_package_availability.py:395-427`. A3: el código nuevo nace sin `commit()` en su repositorio; tocar los 6
`commit()` existentes es "si cabe" y altera el orden de confirmación en los caminos auditar→guardar
(`tourist_services_service.py:405→413`, `user_service.py:368→376`), así que si entra, va en fase propia. No tocar:
cancelaciones (BE-71, BE-72), pagos (BE-16), consulta de disponibilidad e historial (BE-17), IP (BE-76). Riesgos: el
límite de ≤ 5 archivos por fase obliga a varias fases; la Unit of Work en `get_db` queda fuera de la cobertura
(override de ADR-0011); la suite en SQLite no ve concurrencia real ni comparaciones de hora en SQL: David las prueba
a mano contra PostgreSQL antes del PR (BE-31).
