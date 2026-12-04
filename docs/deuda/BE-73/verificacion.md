# Verificación — BE-73: un admin registra el modo de disponibilidad y las franjas de un paquete

**Veredicto:** confirmada
**Fuente del ítem:** docs/backlog.md (§B, fila BE-73, "Decisión de David (30 nov, 16:45)"); sin tag de auditoría,
no aplica el informe de sep-2026. Contexto leído: ADR-0026, ADR-0002 (§ disponibilidad), adenda de
`docs/deuda/BE-19/verificacion.md` (decisiones 1, 4, 5 y 10), `docs/deuda/BE-19/plan.md` (P4 y residual R2),
`docs/CONTEXT.md` §6 y §8.0.
**Fecha:** 2026-12-04

## Qué describe el ítem
Es un ítem de funcionalidad, no de deuda: el esquema de BE-19 creó `tourist_services.availability_mode` y la tabla
`service_availability_windows`, pero ninguna ruta, DTO, servicio ni repositorio las escribe; un paquete nuevo nace en
`date_ranges` sin franjas (ADR-0026) y sus fechas "solo se registran por SQL". La fila pide que `POST` y
`PUT /servicios` reciban el modo y las franjas (también fechas sueltas, como franja de un día) y las guarden; que
recortar una franja no toque ninguna reserva y que la respuesta del recorte diga qué reservas quedaron en fechas que ya
no se ofrecen; que el alta impida franjas que se pisan (rechazar o fundir: lo propone el planificador); y, nota R2 de
BE-19, que la fila `CREATE` de auditoría registre el modo y las franjas.

## Evidencia en el código
Lo que existe (esquema de BE-19):
- `app/models/service.py:24-35` — `class AvailabilityMode(str, enum.Enum)` con `always` y `date_ranges`.
- `app/models/service.py:66-69` — `availability_mode: Mapped[AvailabilityMode] = mapped_column(... server_default=AvailabilityMode.date_ranges.value)`:
  solo valor por defecto de la base; ningún `default=` Python.
- `app/models/service.py:70` — `min_lead_days: Mapped[int] = mapped_column(server_default="1")` (fuera de la fila: decisión 4 de BE-19, "nadie la edita por ahora").
- `app/models/service.py:77-81` — la única `relationship` de `TouristService` es `images`; **no hay relación a las franjas**.
- `app/models/service.py:100-119` — `class ServiceAvailabilityWindow(Base)`, tabla `service_availability_windows`,
  `service_id` FK `ON DELETE CASCADE`, `start_date`, `end_date`, `CHECK end_date >= start_date`. Docstring `:103-105`:
  "windows of one service may overlap, and a day is open if any of them covers it".
- `app/models/__init__.py:9` y `:15` — `ServiceAvailabilityWindow` exportado.
- `alembic/versions/b19b2d4e6a10_tourist_services_availability.py:37`, `:49`, `:51-64` — columna, relleno a `always` de las filas previas y tabla.

Lo que falta (la deuda/funcionalidad):
- `app/schemas/service.py:22-43` — `ServiceBase` (name, description, category, base_price, party_size, is_available):
  sin `availability_mode` ni franjas.
- `app/schemas/service.py:65-74` — `ServiceCreate` añade solo `image_urls`.
- `app/schemas/service.py:119-135` — `ServiceUpdate`: sin `availability_mode` ni franjas.
- `app/schemas/service.py:77-93` y `:96-112` — `ServiceListResponse` y `ServiceDetailResponse` (DTO de salida de
  `POST`/`PUT /servicios`): no exponen `availability_mode` ni franjas, así que quien crea el paquete no puede ver qué dejó configurado.
- `app/services/tourist_services_service.py:55-56` — `tourist_service_data = package_data.model_dump(exclude={"image_urls"})`
  y `TouristService(**tourist_service_data)`: todo campo del DTO no excluido va al constructor del modelo.
- `app/services/tourist_services_service.py:72` — `stored = {field: audit_value(getattr(saved, field)) for field in tourist_service_data}`
  (residual R2 de BE-19): la fila `CREATE` no registra hoy que el paquete nació en `date_ranges`.
- `app/services/tourist_services_service.py:268-271` — `update_dict = update_data.model_dump(exclude_unset=True, exclude={"image_urls"})`,
  `changed_fields(service, update_dict)` y `setattr` por clave: misma forma en la edición.
- `app/repositories/service_repository.py:1-100` — sin ningún método que lea o escriba franjas; `selectinload` solo de `images` (`:22`, `:32`, `:42`, `:52`, `:68`, `:96`).
- `app/api/routers/service.py:94-115` (`crear_paquete`, `POST /servicios/`, `response_model=ServiceDetailResponse`)
  y `:150-171` (`modificar_paquete`, `PUT /servicios/{service_id}`): reciben `ServiceCreate`/`ServiceUpdate`.
- `app/repositories/` — solo `audit_repository.py`, `service_repository.py`, `user_repository.py`: **no existe repositorio
  de reservas**, que la respuesta del recorte ("qué reservas quedaron") necesitaría leer.
- `app/core/exceptions.py` — sin excepción de dominio para franjas (solape, modo incompatible); grep de `Window|Overlap` vacío.

Fuera de `app/models/` y `alembic/`, ningún archivo de `app/` nombra `ServiceAvailabilityWindow`,
`service_availability_windows`, `availability_mode`, `AvailabilityMode`, `start_date` ni `end_date` (grep global abajo).

## Ficheros afectados (mapa completo)
- `app/schemas/service.py` — los DTO de entrada (`ServiceCreate`, `ServiceUpdate`) no llevan modo ni franjas; los de
  salida (`ServiceDetailResponse`, `ServiceListResponse`) no los muestran.
- `app/services/tourist_services_service.py` — `create_tourist_package` (`:27-82`) y `update_package_details`
  (`:233-338`) no los guardan; la fila `CREATE` (`:72`) y el `UPDATE` (`:269`, `:329-336`) no los auditan.
- `app/repositories/service_repository.py` — no carga ni escribe franjas.
- `app/models/service.py` — sin `relationship` `TouristService` ↔ `ServiceAvailabilityWindow` (BE-19 la dejó fuera a
  propósito: "nadie los lee hasta BE-73/BE-17", `docs/deuda/BE-19/plan.md:191`); docstring `:103-105` dice que las
  franjas pueden solaparse.
- `app/api/routers/service.py` — `POST /servicios/` y `PUT /servicios/{service_id}`; sus firmas no cambian de tipo,
  pero su contrato JSON sí.
- `app/core/exceptions.py` (+ `_DOMAIN_ERROR_STATUS`) — si el plan rechaza solapes u otras combinaciones, la excepción nueva se registra ahí.
- `app/main.py:40-50` — `field_dict` traduce nombres de campo en los 422; un campo nuevo sin entrada sale con su nombre en inglés.
- Tests que llaman a las dos rutas (se ven afectados si un campo pasa a ser obligatorio o cambia la respuesta):
  `tests/test_services.py` (POST en `:396`, `:418`, `:434`, `:450`, `:468`, `:590`, `:750`, `:779`, `:1141`, `:1210`,
  `:1336`; PUT en `:152`, `:250`, `:287`, `:313`, `:334`, `:551`, `:572`, `:734`, `:764`, `:805`, `:832`, `:850`,
  `:873`, `:895`, `:945`, `:972`, `:1001`, `:1022`, `:1042`, `:1064`, `:1167`, `:1349`; contrato OpenAPI de los DTO
  en `:1365-1368`), `tests/test_audit.py:34` (POST y fila `CREATE`), `tests/test_route_guards.py:45` y `:48`
  (inventario con `_EMPTY_BODY`; las rutas ya existen, no hay que añadir entradas si no hay rutas nuevas).
- `tests/test_service_availability_schema.py:110-123` — fija que la base guarda franjas solapadas; sigue siendo
  verdad en la base aunque la aplicación las rechace o funda.

## Rincones no mencionados por la fuente
1. **R2 no entra "sin más".** La fila dice que, cuando el ítem añada modo y franjas a `ServiceCreate`, "entran en la
   fila sin más". Es cierto para `availability_mode` (columna escalar). No para las franjas: `:55-56` pasa todo campo
   no excluido a `TouristService(**...)` y `:72` hace `getattr(saved, field)`; una lista de franjas como campo del DTO
   rompe el constructor (no es columna ni relación) salvo que se excluya como `image_urls` y se audite aparte, o que
   el modelo gane una relación con ese nombre. Lo mismo en la edición (`:268-271`, `changed_fields` y `setattr`).
2. **El docstring del modelo y el test de esquema dicen que las franjas pueden solaparse** (`app/models/service.py:104-105`,
   `tests/test_service_availability_schema.py:110-111`), y David decidió que no ve ningún caso en que deban pisarse
   (fila, 19:45). BE-19 dejó a propósito la base permitiéndolo (`docs/deuda/BE-19/plan.md:145-153`, P4: `EXCLUDE USING gist`
   pide `btree_gist` y SQLite no lo ve). La regla nueva vivirá solo en la aplicación; el docstring tendrá que decir las dos cosas.
3. **La respuesta del recorte lee `reservations`, y no existe ningún repositorio ni servicio de reservas** (`app/repositories/`
   tiene tres archivos). BE-73 sería el primer ítem que lee esa tabla, antes de BE-70, que es el primero que la escribe:
   hasta BE-70 solo hay reservas insertadas por SQL o por los tests.
4. **Transacción.** `ServiceRepository.create_service` (`:17`) y `save_service` (`:93`) hacen `commit()`, y en la
   edición `audit_service.log_transaction` (`app/repositories/audit_repository.py:16`, también `commit()`) corre antes
   que `save_service` (`tourist_services_service.py:329-338`). Borrar y reescribir franjas en la edición hereda ese
   orden (deuda `(backlog A3)`); si las franjas cuelgan de una relación ORM con cascada, entran en el mismo commit que el paquete.
5. **Combinaciones sin regla escrita:** un paquete `is_available=True` en `date_ranges` sin ninguna franja (se publica
   en el catálogo pero no se puede reservar ningún día); franjas enviadas con `availability_mode=always` (ADR-0002:
   solo se leen en `date_ranges`); fechas pasadas o anteriores a `hoy + min_lead_days`. Ninguna fuente leída las decide.
6. **`ServiceUpdate` y ADR-0020:** `availability_mode` es NOT NULL, así que en la edición se anotaría
   `Annotated[... | None, NoExplicitNull]`; las franjas no son columna, y si `null` significa "no cambian" (como
   `image_urls`, `app/schemas/service.py:135`) lo decide el plan.
7. **`min_lead_days`** tampoco lo escribe ningún DTO; la decisión 4 de BE-19 dice que nadie lo edita por ahora y la
   fila BE-73 no lo nombra: fuera de alcance salvo que David diga otra cosa.
8. **`app/main.py:40-50`** (`field_dict`): sin entrada para los campos nuevos, un 422 muestra su nombre en inglés.

## Patrones de detección (copiables)
```bash
# 1. Quién nombra las franjas o el modo fuera del modelo y la migración (hoy: solo app/models/__init__.py)
grep -rn --include=*.py -E "ServiceAvailabilityWindow|service_availability_windows|availability_mode|AvailabilityMode" app | grep -v "^app/models/service.py"
# 2. Los DTO de paquete: deben aparecer el modo y las franjas en ServiceCreate/ServiceUpdate y en la salida
grep -n -E "availability_mode|window|start_date|end_date" app/schemas/service.py
# 3. Servicio y repositorio de paquetes: guardado, carga y auditoría de las franjas
grep -n -E "window|availability_mode|start_date|end_date" app/services/tourist_services_service.py app/repositories/service_repository.py
# 4. Relación ORM a las franjas (hoy: solo images y service)
grep -rn --include=*.py "relationship(" app/models
# 5. Lectura de reservas para la respuesta del recorte (hoy: ningún archivo)
grep -rln --include=*.py -E "Reservation\b|reservations" app/repositories app/services app/api
# 6. Constructor y auditoría del alta que reciben todo campo no excluido del DTO (residual R2)
grep -n -E "model_dump\(|TouristService\(\*\*|getattr\(saved" app/services/tourist_services_service.py
# 7. Docstring y test que permiten solapes (revisar si el plan cambia la regla de la aplicación)
grep -rn -i "overlap" app tests --include=*.py
# 8. Tests que llaman a POST/PUT /servicios
grep -rn --include=*.py -E "\"/servicios/\"|f\"/servicios/\{" tests
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `b481654` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` = `git rev-parse origin/develop`; rama `item/be-73`, árbol limpio)
- Comando: `./venv/Scripts/python.exe scripts/check.py` (salida 0)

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
- pytest: `912 passed, 30 warnings in 30.19s` (0 failed)
- Cobertura total: `98.78%` (TOTAL 1154 stmts, 10 miss, 160 branch, 6 partial; umbral 92.0 %). Líneas sin cubrir de
  archivos del ítem: `app\services\tourist_services_service.py 97.22% — 51, 277` (los `raise` de más de 10 imágenes, que el DTO ya impide).
- ruff format: `79 files already formatted` · ruff check: `All checks passed!`
- mypy: `Success: no issues found in 74 source files`
- import-linter: `Contracts: 4 kept, 0 broken.` (Capas: api | cli -> services -> repositories -> models KEPT;
  Los servicios no conocen el transporte HTTP KEPT; Los repositorios solo conocen SQLAlchemy y los modelos KEPT;
  Los modelos y los schemas no dependen de capas superiores KEPT)
- La compuerta pasa completa antes de tocar nada.

## Conclusión para el planificador
Resolver: que `POST` y `PUT /servicios` reciban `availability_mode` y las franjas (fecha suelta = franja de un día),
las guarden en `service_availability_windows`, las devuelvan en la respuesta y las auditen (alta con lo guardado; edición
solo lo que cambió, ADR-0021), con la regla de solapes elegida (rechazar con excepción de dominio registrada en
`_DOMAIN_ERROR_STATUS`, o fundir) y la respuesta del recorte con las reservas que quedaron fuera, sin tocar ninguna reserva.
No tocar: `min_lead_days`, la consulta de disponibilidad (`BE-17`), crear reservas (`BE-70`), cancelaciones y devoluciones
(`BE-71`), la migración de BE-19 ni el `CHECK`/`ON DELETE` de la tabla; añadir modo o franjas a un DTO no es "sin más"
para las franjas (rincón 1). Riesgos: cambio de contrato JSON de dos rutas de admin (si un campo pasa a obligatorio lleva
`!`, ADR-0025, y FE-21 ya está roto contra `develop`); unas 34 llamadas de tests a esas rutas; primer lector de
`reservations` sin repositorio previo (decidir dónde vive esa consulta sin adelantar BE-70); orden de commits heredado de
A3 al reescribir franjas; y el docstring del modelo y el test de esquema que hoy dicen que las franjas pueden solaparse.
