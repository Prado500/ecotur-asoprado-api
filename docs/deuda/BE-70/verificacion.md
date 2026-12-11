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

## Adenda — decisiones de David antes de planear (11 dic 2026, 10:02; escrita el 11 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera alternativas
medidas y la elección la aprueba David en el plan; lo demás (fases, tests, commits) es suyo. Regla del verificador: no
reescribir, añadir. **Veredicto aceptado: confirmada. Línea base aceptada:** `0f34c7c`, con la compuerta completa en
verde (992 passed · 98,89 % · ruff 0 en 82 · mypy 0 en 77 · 4 kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había decidido
en la fila BE-70 (`docs/backlog.md:128`) y en las filas que viajan con ella (BE-13, `:71`; A3, `:152`; BE-17, `:75`).
La sección B son sus siete decisiones del 11 dic, sobre siete preguntas que la sesión Mentor le hizo el 10 dic.

Contraste de la sesión Mentor contra el código de `cdedb66`, sin correcciones de hecho en lo citado:
`app/models/reservation.py` entero; `app/db/database.py:29-35`; `app/repositories/audit_repository.py:16` y los otros
cinco `commit()` de `app/repositories/`; `app/services/audit_service.py:57-77`; `app/models/audit.py:13-21` y `:46-47`;
`app/api/dependencies.py:91`, `:144`, `:150` y `:170`; `tests/test_route_guards.py:32`; `tests/conftest.py:108-112`;
`app/services/availability_rules.py:15-18`, `:25` y `:36`; `app/core/config.py:53`; `app/main.py:125-136`;
`tests/test_package_availability.py:395-405`. **No contrastado:** los pares crear→auditar de `user_service.py` y de
`tourist_services_service.py`, las tres llamadas a `check_availability`, la migración `b19c3f5a7b32` ni las líneas sin
cubrir.

**Tres correcciones a esta verificación:**
- **Línea 4:** la fila BE-70 está en la sección A del backlog (Backend), no en la B.
- **Rincón 2 y conclusión ("decidir […] si se lee `min_lead_days`"):** la regla lee la columna. ADR-0002 lo dice
  ("Disponible si y solo si: `D ≥ hoy + min_lead_days`") y la decisión 4 de la adenda de BE-19 fija que nace en 1 y
  que nadie la edita por ahora. Dicho por la sesión Mentor el 10 dic, sin objeción de David. El borde que deja
  abierto está en C5.
- **Conclusión ("la guardia de BE-13 […] → 409"):** para el paquete eliminado, ver B5 y C3.

### A. Decidido antes de esta adenda (David, del 30 nov al 10 dic; transcrito de sus filas)

1. **Alcance.** Contiene: crear la reserva `pending`, con el precio congelado y su plazo para pagar; el guard de solo
   turista; la guardia de BE-13 y la Unit of Work de A3, que no tienen plan propio y se hacen aquí. **No contiene
   ninguna cancelación** (David, 30 nov, 17:36): las del turista son BE-72 y las de ASOPRADO, BE-71; hasta que
   existan, una `pending` solo deja de estar viva al vencer. Tampoco pagos (BE-16), la consulta de disponibilidad ni
   el historial (BE-17), ni la dirección IP (BE-76).
2. **Solo una cuenta de turista crea una reserva** (30 nov). Un admin o un superadmin no reserva con su cuenta
   administrativa. Es una regla de solo rol y pide un guard nuevo (ADR-0012): hoy hay tres
   (`app/api/dependencies.py:91`, `:150` y `:170`) y el inventario conoce tres tipos (`tests/test_route_guards.py:32`).
   Estrecha lo que ADR-0002 escribe ("hecha por un usuario") y pide un ADR nuevo que lo supersede en ese punto
   (ADR-0009), no un addendum.
3. **"Hoy" es la fecha de Colombia y nadie reserva para el mismo día:** la antelación mínima es 1 día.
4. **La ruta va en español,** como sus vecinas (ADR-0023).
5. **Mientras la `pending` de una persona está viva, otra recibe 409 para ese paquete y esa fecha** y espera a que
   venza (ADR-0002).
6. **Un turista tiene como mucho una reserva sin pagar a la vez, en toda la plataforma** (30 nov, 19:29): con una
   `pending` viva no puede reservar otro paquete; o paga esa o espera a que venza. Su razón: quien abre cinco y paga
   una les quita la fecha a otros durante el plazo de pago. **El índice único por turista lo crea este ítem, en su
   migración y junto a la regla** (David, 1 dic, al aprobar la propuesta P5 del plan de BE-19).
7. **Espera para quien acumula reservas sin pagar** (30 nov, 19:29; cifras, 1 dic, 11:11): un turista que dejó
   vencer 3 reservas sin pagar en las últimas 24 horas no crea otra, y vuelve a poder cuando la más antigua de las
   tres sale de esa ventana. Las dos cifras son campos de `Settings` (ADR-0013). Se cuenta por la hora de
   vencimiento pasada y sin pago, no por el estado `expired`. Límite que se declara: no frena a quien abre varias
   cuentas.
8. **Las tres escrituras van juntas** (vencer las `pending` caducadas, insertar, auditar), con su ADR: cómo, en C2.
   **La colisión del índice se traduce a una excepción de dominio → 409 sin leer el texto del error** (SQLite
   nombra las columnas y PostgreSQL el índice). Medido por la sesión Mentor el 30 nov en los dos motores: deshacer,
   consultar si hay una reserva viva y decidir se comporta igual. La excepción se registra en `_DOMAIN_ERROR_STATUS`
   (ADR-0003).
9. **Registro** (1 dic, 11:11): crear una reserva queda registrado, quién y cuándo, en la propia reserva y en una
   fila de auditoría (ADR-0021, punto 6). **Una reserva que vence sola deja fila de auditoría** (1 dic, 12:03):
   porque su estado cambia y porque es la evidencia ante una reclamación (su ejemplo: un cliente alega que el banco
   le debitó y que no le sale la reserva; se revisa, y la reserva se creó y venció sin pago). Dicho por la sesión
   Mentor ese día: nadie la vence, así que la fila se escribe cuando el sistema la da por vencida; la hora real del
   vencimiento es `expires_at`; quien dispara el vencimiento no figura como su autor (quién figura: B4).
10. **La respuesta del recorte de una franja** (4 dic, 17:31; decisión 9 de la adenda de BE-73): cuando un
    `PUT /servicios/{id}` deja fuera de las franjas fechas que tienen una reserva viva, la respuesta dice qué
    reservas quedaron en fechas que ya no se ofrecen, sin tocar ninguna. Hoy responde solo con el paquete; lo
    provisional termina aquí, con sus tests (`tests/test_package_availability.py:395-427` cambia).
11. **Un paquete mal formado no se puede reservar** (Adenda 3 de BE-73): en `date_ranges` sin franjas o en `always`
    con franjas, estados que solo deja una fila escrita por SQL.
12. **BE-13:** la guardia va en el servidor: crear una reserva sobre un paquete inactivo o eliminado se rechaza con
    su motivo (código: B5 y C3). `GET /servicios/{id}` no existe y no es de este ítem (David, 30 nov, 16:45).
13. **De la fila BE-17** (30 nov, 16:45): en la base las reservas se relacionan por el id; lo que una persona ve y
    escribe es la cédula. Cada reserva se muestra con la cédula de su turista, no con su id (cómo, en C6).
14. **De ADR-0002 y su addendum, que no se reabren:** `total_amount` y `party_size_snapshot` son instantáneas del
    paquete al reservar; `expires_at` no admite vacío.
15. **Lo que la suite sobre SQLite no ve lo prueba David a mano contra su PostgreSQL antes del PR:** dos peticiones
    simultáneas y las comparaciones de hora hechas en SQL (backlog BE-31; decisión 8 de la adenda de BE-19).
16. **Cliente:** el flujo de reserva y el volver a pagar una `pending` son de la fila FE-13; no son de este ítem.

### B. Decidido por David el 11 dic (10:02)

1. **Los seis `commit()` que ya existen se quedan: solo el código nuevo va sin `commit()`.** La fila A3 sigue
   abierta para los seis. Su razón: la fila A3 ya dice "código nuevo con UoW; repos existentes si cabe", y no cabe:
   quitarlos cambia cuándo se confirma una edición en dos caminos (`tourist_services_service.py:405→413` y
   `user_service.py:368→376`), con 992 tests encima y el corte de código nuevo el 18 dic. Sustituye la frase de la
   conclusión "si entra, va en fase propia": no entra.
   **Pide al plan:** un test que haga fallar la escritura de auditoría y compruebe que la reserva no quedó guardada.
   Es lo que demuestra que las tres escrituras van juntas.
   Dato de la sesión Mentor: `AuditService.log_transaction` (`app/services/audit_service.py:57-77`) escribe por
   `AuditRepository.create_audit_log`, que hace `commit()` en `app/repositories/audit_repository.py:16`; el código
   nuevo no puede usar ese camino tal cual.
2. **Nadie reserva más allá de hoy más 365 días, en fecha de Colombia, con el mismo borde que ADR-0027.** Su razón:
   un año mal escrito (2062 por 2027) en un paquete en `always` crearía una reserva con el precio de hoy congelado;
   es la misma razón de ADR-0027, alternativa 7.
   **Pide al plan:** que reutilice la constante que ya existe (`OFFER_HORIZON_DAYS`,
   `app/services/availability_rules.py:18`) y no escriba otro 365. No es un campo de `Settings`.
3. **El plazo para pagar es un campo de `Settings`, 30 minutos por defecto.** Su razón: sus pruebas a mano contra
   PostgreSQL y una demostración no pueden esperar media hora por vencimiento, y el plazo que da la pasarela sigue
   sin leerse (fila BE-16). Precedente: `verification_resend_interval_seconds` (`app/core/config.py:53`). Con los
   dos de A7, son tres campos nuevos.
   **Pide al plan:** que ningún texto al usuario diga "30 minutos" fijo (la respuesta lleva la hora de
   vencimiento), y que el campo rechace cero y negativos al arrancar.
4. **El autor de la fila de auditoría de una reserva que vence sola es un texto fijo, `system`,** la descubra quien
   la descubra (otro turista, un admin o su propia dueña). Su razón: pidió esa fila como evidencia ante una
   reclamación; con la cédula de la dueña el historial diría que ella hizo algo cuando no hizo nada. En el
   registro, la verificación y el bootstrap hay una persona detrás del acto; aquí no.
   **Pide al plan:** que `system` sea una constante con nombre; que el ADR de este ítem lo recoja como el primer
   autor que no es una persona; y que se corrija el comentario del modelo (`app/models/audit.py:46`, "The 'cedula'
   of the administrator who triggered the transaction"). Para el cliente: el panel de auditoría mostrará ese texto
   donde espera una cédula.
5. **Criterio de los códigos de rechazo: 409 cuando el rechazo depende del estado del sistema y no de lo que se
   envía; 400 cuando lo que se envía viola una regla, esté como esté el sistema.**
   - **409:** la fecha ya está reservada por otro; el paquete está inactivo o eliminado; la fecha está fuera de las
     franjas o el paquete está mal formado; el turista ya tiene una reserva sin pagar; la espera por 3 vencidas.
   - **400:** la fecha es hoy, es pasada o está a más de 365 días. **Un solo 400 para la fecha que no cumple la
     antelación** (David, 11 dic, 10:53): la antelación no se va a editar próximamente y sigue en 1 en todos los
     paquetes; su 400 para "hoy o pasada" no cambia, y el ADR lo declara como límite mientras ninguna ruta
     escriba `min_lead_days` (C5).
   - **403:** no es turista (lo decide el guard).
   - No nombrados por David: sin token, 401 (el guard); cuerpo mal formado, 422 (el DTO); un paquete que no existe,
     404 (propuesto por la sesión Mentor el 10 dic).

   **Pide al plan:**
   - **Un ADR propio y corto para el criterio,** que complemente a ADR-0003; no un addendum a ADR-0027 ni un punto
     escondido en el ADR de quién reserva. Rige para el código nuevo desde este ítem y no es retroactivo: el correo
     o la cédula duplicados siguen en 400 (`app/main.py:128`) hasta el ítem BE-23 del backlog. **Qué dice ese ADR
     sobre ADR-0027 lo propones tú** (C10): David pedía a las 10:02 que dijera que no lo contradice, y a las 10:53,
     con `activar` y `recuperar` a la vista, retiró esa exigencia.
   - **Que ningún texto de rechazo nombre a otra persona** (ni cédula, ni nombre, ni correo de quien tiene la
     fecha), con un test por rechazo que compruebe que el cuerpo no trae datos de otra reserva.
   - **Que el ADR anote 429 como alternativa no elegida para la espera.** Ninguna fuente leída: la lees antes de
     citarla (aviso 9).
   - **Propón,** para que David lo apruebe en el plan, si un paquete eliminado responde 409, como dice su fila
     BE-13, o 404, que no revela que existió (C3).
6. **Un turista activo que nunca verificó su correo puede reservar:** la única puerta es `is_active`, como en el
   login (`app/api/dependencies.py:144`). Su razón: por tiempo. Exigir la marca solo al reservar es la mitad del
   ítem BE-62 del backlog, que dejó en `B-FUTURO`, y el rechazo no tendría salida en el cliente hasta FE-18. Por el
   registro normal nadie llega a ese estado: solo una cuenta activada a mano por un admin (BE-63) o una anterior a
   BE-50, que son de prueba.
   **Pide al plan:** que el ADR declare el riesgo (un aviso de cancelación puede ir a un correo que nadie probó) y
   cite ADR-0022, BE-62 y BE-63.
7. **Este ítem hace solo la respuesta del recorte** (A10). Que `desactivar` y la papelera digan qué reservas vivas
   quedan no es de este ítem. Su razón: hasta que exista `B-PAGOS` no hay reservas confirmadas, solo `pending` que
   vencen en su plazo; el aviso sirve cuando hay reservas pagadas, y lo que ASOPRADO hace con las reservas
   existentes es de BE-71.

### C. Propón (alternativas medidas; la elección la aprueba David en el plan)

1. **Dónde se decide el estado real de una `pending` vencida.** El caso, con palabras de David: la reserva vence a
   las 10:30, nadie más pide ese paquete y esa fecha, y la fila sigue diciendo `pending`. **Su criterio: ningún
   lector tiene que acordarse de vencerlas.** Quiénes la leen: crear otra reserva, la disponibilidad, mis reservas,
   el listado del admin, las métricas, el pago y el conteo de las 3 vencidas. **El choque con A6:** si el índice por
   turista está en la base, una `pending` vencida que nadie venció impide a su dueña reservar cualquier otra cosa.
   ADR-0002 solo vence "para ese paquete y fecha": este ítem tiene que vencer también las propias del turista antes
   de crear. De esta decisión depende cuándo se escribe la fila de auditoría del vencimiento (A9, B4).
2. **Cómo se guardan juntas las tres escrituras, con su ADR.** Dónde vive la frontera de la transacción y cómo
   escribe el código nuevo su fila de auditoría sin el `commit()` de `audit_repository.py:16` (B1). Dos datos para
   medir, no para dar por buenos:
   - **`get_db` como frontera.** Lo que va después del `yield` de una dependencia corre, por defecto, después de
     enviar la respuesta (fuente 2, leída en extracto): un `commit()` puesto ahí podría fallar con el 201 ya
     entregado. Además, la suite sustituye `get_db` (`tests/conftest.py:108-112`, ADR-0011) y hoy no ejecuta
     `app/db/database.py:31-35` (rincón 6).
   - **Una colisión y lo ya vencido.** Si el `IntegrityError` deshace la transacción, se deshacen con ella los
     vencimientos y sus filas de auditoría escritos en la misma petición. Di qué queda guardado en ese caso.
3. **Paquete eliminado: 409 o 404** (B5). La fila BE-13 dice 409 con motivo; 404 no revela que existió. Di qué
   responde hoy cada ruta de paquetes ante un id eliminado. Un dato: `PATCH /servicios/{id}/recuperar` responde 400
   también cuando el id no existe (`app/services/tourist_services_service.py:231-232`: `if not service or
   service.deleted_at is None`).
4. **Cuando varios rechazos aplican a la vez** (caso de la sesión Mentor: una turista que ya tiene una `pending`
   viva pide una fecha que otra persona ya tomó), en qué orden se comprueban y cuál responde. Y cómo distingue el
   código cuál de los dos índices únicos chocó sin leer el texto del error (A8).
5. **El borde de la antelación: decidido, ya no es un "propón"** (David, 11 dic, 10:53; está en B5). La regla lee
   `min_lead_days` (corrección 2), que es estado del paquete: con un paquete al que alguien pusiera 3 por SQL, una
   fecha a dos días se rechazaría por lo guardado. David: la antelación no se va a editar próximamente y sigue en
   1 en todos los paquetes; no hay caso que partir. Un solo 400, y el ADR lo declara como límite mientras ninguna
   ruta escriba `min_lead_days`.
6. **La forma de la petición y de la respuesta del alta:** nombre de la ruta y de los campos; qué devuelve (A13: la
   cédula y no el id del turista; B3: la hora de vencimiento). Con `response_model` y el router armando el cuerpo
   (ADR-0024).
7. **La forma de la respuesta del recorte** (A10): qué clave gana la respuesta de `PUT /servicios/{id}`, qué lleva
   de cada reserva sin nombrar más de lo necesario, qué reservas cuentan como vivas (una `pending` ya vencida no) y
   si la clave nueva es un cambio de contrato (ADR-0025).
8. **El índice por turista** (A6): su condición, igual en PostgreSQL y en SQLite como el que existe
   (`app/models/reservation.py:46-55`), y su migración.
9. **`colombia_today` y `utc_now`** viven en `app/services/availability_rules.py:25` y `:36`, el módulo de las
   franjas: si este ítem los mueve a un módulo común o los importa de ahí (residual R4 del plan de BE-73).
10. **Qué respuestas que ya existen clasificaría distinto el criterio de B5, y qué dice de ellas su ADR.** Nada de
    este punto está decidido por David. Medido el 11 dic (por la otra sesión Mentor de David, la que lleva con él
    los bloques de reservas y pagos, a las 10:14; repetido por esta sesión a las 10:53, y coincide):
    - `grep -rn "raise BusinessRuleViolationError" app/` da 7 líneas, todas → 400: `availability_rules.py:66`,
      `:70` y `:75`; `tourist_services_service.py:76`, `:232`, `:264` y `:352`. Las tres de imágenes (`:76`, `:264`
      y `:352`) dependen solo de lo enviado; las otras cuatro, de lo guardado o de hoy.
    - `PATCH /servicios/{id}/activar` sobre un paquete mal formado (ADR-0027, punto 10) y
      `PATCH /servicios/{id}/recuperar` sobre un paquete que no está en la papelera
      (`tourist_services_service.py:232`) responden 400 y la petición no envía nada: son puro estado. El punto 6
      de ADR-0027 da 400 a lo que depende "de hoy o de lo guardado". Los duplicados (`app/main.py:128`) son el
      caso que David ya nombró.
    - **Propuesta de la otra sesión Mentor, para que la midas como una alternativa más:** que el ADR no prometa
      una lista cerrada de excepciones, sino que diga "rige para las rutas que nacen desde BE-70" y traiga la
      lista de las respuestas anteriores medida con `grep`. Qué dice el ADR sobre ADR-0027 lo propones tú (B5).

### D. Avisos para planear y ejecutar

1. **Toca `app/models/`, `alembic/` y SQL propio de PostgreSQL:** David tiene `ecotur_postgres` (PostgreSQL 16,
   puerto 5432) encendido antes de planear. Los pasos contra una base real los corre David, no un agente: en
   sintaxis de `cmd`, cada comando en un bloque para copiar y en líneas cortas, con lo esperado aparte; el primero
   comprueba a qué base está conectado; ninguno destruye lo que comprueba; uno que pide una credencial se diseña
   para que no aparezca en lo que se pega. Antes de levantar algo en un puerto se comprueba con `netstat` (en su
   Windows un PostgreSQL instalado escucha en el 5433 y `docker-compose.yml` reserva el 8000). Lo que escribas de
   memoria, márcalo.
2. **Mide antes de entregar:** en copias `git archive` del `HEAD`, nunca sobre el árbol, con
   `./venv/Scripts/python.exe` por ruta; RED y GREEN de cada fase, la compuerta completa del estado final, cada
   mutante en su copia, y los Anexos aplicados en orden con `git apply` sobre una copia limpia. Declara qué mediste
   y qué no.
3. **Las rutas nuevas se registran en `tests/test_route_guards.py`** (AGENTS §3), con el tipo de guard nuevo.
4. **Cada campo nuevo de `Settings`** lleva su línea en `.env.example` y su valor en el `conftest.py` de la raíz
   (ADR-0013, punto 6; lo exige `tests/test_config.py`).
5. **Cada excepción de dominio nueva** se registra en `_DOMAIN_ERROR_STATUS` en el mismo commit (ADR-0003).
6. **La suite no depende de la fecha real** (medido por la sesión Mentor el 7 dic: con `utc_now` adelantado 800
   días, pasa entera): que siga así. SQLite guarda una columna de fecha y hora como texto sin zona (ADR-0023,
   última consecuencia): las comparaciones de hora que vayan en SQL son de A15.
7. **Hasta que exista `B-PAGOS` toda reserva vence.** En las pruebas a mano, la cuarta reserva de un turista en 24
   horas choca con A7: los tres campos de `Settings` dejan cambiarlo en el `.env` local, y el plan lo dice en los
   pasos de David.
8. **Ningún agente cambia el número de versión;** un commit que cambia un contrato lleva `!` (ADR-0025). La viñeta
   de AGENTS §3, si el plan propone una, la commitea David después de la última auditoría. Si Windows bloquea una
   librería compilada de la compuerta, se repite; `--soft` solo con enmienda.
9. **Ninguna fuente externa se cita de memoria en un ADR.** Las tres de abajo las leyó la sesión Mentor por una
   herramienta que devuelve un resumen de la página, no la página: léelas enteras (Context7) antes de citarlas.

### Fuentes leídas por la sesión Mentor el 10 dic, en extracto (no son decisiones)

1. OWASP, Logging Cheat Sheet (https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), "Event
   attributes": distingue la fecha del suceso de la del registro ("the event timestamp may be different to the time
   of logging"); en "Who" admite un usuario que es una persona o una máquina; lista la dirección de origen (aquí,
   fuera del MVP: BE-76); y dice que los rastros de auditoría y de transacciones suelen ir separados del registro
   de seguridad. Sostiene A9 (la fila del vencimiento se escribe tarde y la hora real es `expires_at`) y B4.
2. FastAPI, "Dependencies with yield" (https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/):
   el código posterior al `yield` corre por defecto después de enviar la respuesta ("Response is already sent,
   can't change it anymore"); `Depends(scope="function")` lo corre antes. Que `scope` llegó en la 0.121.0 se leyó
   en el resultado de una búsqueda sobre la traducción de "Advanced Dependencies", no en la página. El proyecto usa
   0.135.1 (`constraints.txt:29`).
3. SQLAlchemy 2.0, "Session Basics", pregunta frecuente sobre cuándo se construye, se confirma y se cierra una
   sesión (https://docs.sqlalchemy.org/en/20/orm/session_basics.html): pide tener el ciclo de vida de la sesión
   fuera de las funciones que acceden a los datos ("keep the lifecycle of the session separate and external") y,
   en una aplicación web, confirmar al final de la petición que escribe.

### Fuera de este ítem (decidido por David el 11 dic; anotado en la fila BE-71 del backlog)

Qué hace ASOPRADO con las reservas vivas de un paquete que recorta, desactiva o manda a la papelera, y que el
admin pueda ver qué cuentas activadas a mano no tienen el correo verificado. Nada de eso se construye aquí.
