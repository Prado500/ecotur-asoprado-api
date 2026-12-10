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

## Adenda — decisiones de David antes de planear (4 dic 2026, cerrada a las 18:01; sesión Mentor)

Esta adenda rige donde difiera del resto del archivo y de la fila BE-73. **Está cerrada:** David decidió su último
punto a las 18:01 (decisión 11) y `/deuda-planear BE-73` puede lanzarse.
Las decisiones son de David (4 dic, 17:03, 17:31 y 18:01; bitácora `2026-12-04`), cada una tomada con un caso delante; lo que dice
la sesión Mentor va marcado como suyo.

### Decisiones

1. **Un admin puede elegir `always`** para un paquete, al crearlo y al editarlo.
2. **El modo es obligatorio al crear un paquete, y si el modo es `date_ranges` las franjas también: ningún paquete
   nace "por defecto".** Razón de David: "dejar que un paquete se cree 'por defecto' es asumir algo que tal vez el
   admin o gerente no pidió. Una API es un contrato". Contra la recomendación de la sesión, que proponía los dos
   campos opcionales. Con la decisión 7, un alta en `date_ranges` sin ninguna franja se rechaza.
3. **Dos franjas del mismo paquete que se pisan se rechazan**, no se funden (cierra lo que la fila dejaba al
   planificador: "rechazarlas o fundirlas"). Razón de David: un paquete se reserva como mucho una vez por día, así
   que dos franjas sobre las mismas fechas no tienen sentido.
4. **Al pasar un paquete a `always`, sus franjas se borran.** Razón de David: son dos modalidades distintas y no
   coexisten, tampoco con las franjas "dormidas". Consecuencia dicha por la sesión, por confirmar: una petición que
   trae franjas junto con `always` se rechaza.
5. **Ninguna franja empieza ni termina en el pasado:** el backend lo rechaza (y el calendario del cliente bloqueará
   las fechas pasadas). Razón de David: nadie puede reservar una fecha pasada. Contra la recomendación de la sesión,
   que proponía aceptar cualquier fecha. "Pasado" se mide con la fecha de Colombia (decisión de David del 30 nov
   para `(backlog BE-70)`); dicho por la sesión, por confirmar. Cómo se aplica en una edición lo dice la decisión 11.
6. **Un paquete en `date_ranges` tiene siempre al menos una franja; no existe el estado "activo, en `date_ranges` y
   sin franjas" por el alta ni por la edición.** David: "o se decide que nace con franjas y entonces se colocan sí o
   sí las franjas y estas van mirando siempre hacia el futuro, o se decide que nace con `always`. Pero no 'por
   defecto con date_ranges'".
7. **Fuera del ítem, sin cambio:** `min_lead_days` (decisión 4 de la adenda de BE-19); una fecha suelta es una
   franja de un solo día.
8. **La lista de franjas se edita de una sola forma** (17:31): el `PUT /servicios/{id}` trae la lista como debe
   quedar y esa lista reemplaza a la guardada; ampliar es reenviarla con una franja más, y recortar, con una menos
   o más corta. No hay rutas propias para añadir o quitar una franja. **Toda edición de las franjas deja una fila
   de auditoría** con la lista anterior y la nueva (ADR-0021).
9. **La respuesta del recorte no es de este ítem** (17:31): qué reservas quedaron en fechas que ya no se ofrecen se
   construye en `(backlog BE-70)`, con sus tests, cuando puedan existir reservas desde la aplicación. Hasta
   entonces, y de forma provisional, un recorte cambia las franjas, no toca ninguna reserva y responde solo con el
   paquete. Lo provisional termina en BE-70 (nota en su fila). Este ítem no lee la tabla `reservations` (rincón 3).
10. **Toda franja está delimitada de principio a fin** (17:31): no existe una franja sin fecha final. Dicho por la
    sesión, leído en el código: la base ya lo exige, porque `start_date` y `end_date` no admiten vacío
    (`app/models/service.py:118-119`); el DTO de entrada los pide los dos.

### Lo que estas decisiones cambian de ADR-0026 (dicho por la sesión Mentor)

ADR-0026, punto 1, dice: "Un paquete nuevo nace en `date_ranges` y sin franjas: no se puede reservar ningún día
hasta que alguien registre sus fechas". Las decisiones 2 y 6 cambian ese punto: desde BE-73 quien crea el paquete
elige el modo y, en `date_ranges`, registra al menos una franja en la misma petición. Es un cambio de decisión, no
una aclaración: pide un **ADR nuevo que supersede el punto 1 de ADR-0026** (ADR-0009, punto 3), que dicta el plan.
El punto 2 (los paquetes que ya existían quedan en `always`), el 3 y el 4 no cambian. El valor por defecto de la
columna (`date_ranges`) puede quedarse como está: solo lo usaría una fila insertada por SQL; lo propone el
planificador. David recordaba el ADR como escrito solo para los seis paquetes que ya existían; su texto cubre también
los nuevos (punto 1), y es ese punto el que hoy cambia.

**Cambio de contrato:** `POST /servicios` pasa a exigir un campo que hoy no recibe. El commit que lo introduzca lleva
`!` (ADR-0025) y los 11 tests que hoy llaman a `POST /servicios/` cambian su cuerpo. El cliente ya no crea paquetes
contra `develop` desde el PR #111 `(backlog FE-21)`.

### Decisión 11 — la regla del pasado se escribe sobre las fechas (David, 18:01)

11. **Ninguna petición abre una fecha pasada.** La decisión 5 se aplica comparando las fechas que ofrece la lista
    nueva con las que ofrecía la guardada: solo se juzgan las fechas que la petición añade, y ninguna de ellas puede
    ser anterior a hoy (fecha de Colombia). En un alta no hay nada guardado, así que todas las fechas son nuevas y
    ninguna franja puede empezar ni terminar en el pasado. En una edición, una franja que ya estaba guardada y se
    reenvía igual, o más corta, no abre ninguna fecha y se acepta aunque haya empezado antes de hoy. Casos que David
    tuvo delante, con el paquete en `[1–31 dic]` y hoy 15 de diciembre:

    | Petición | Fechas que abre | Resultado |
    |---|---|---|
    | Alta de un paquete con `[1–31 dic]` | del 1 al 31; del 1 al 14 ya pasaron | rechazada |
    | Reenviar `[1–31 dic]` y añadir `[5–10 ene]` | del 5 al 10 de enero | aceptada |
    | Recortar `[1–31 dic]` a `[1–20 dic]` | ninguna | aceptada |
    | Estirar `[1–31 dic]` a `[25 nov–31 dic]` | del 25 al 30 de noviembre | rechazada |
    | Añadir una franja `[1–10 dic]` | del 1 al 10, ya pasaron | rechazada |

    Elegida por David frente a tres salidas que él mismo planteó: una ruta `POST` propia para las franjas (no
    resuelve recortar una franja a medias y añade rutas); permitir franjas que empiezan en el pasado (reabre la
    decisión 5); y declarar el comportamiento para que el cliente lo bloquee (el contrato es la API). Si hoy mismo se
    puede abrir (la antelación mínima impide reservarlo, no ofrecerlo), lo propone el planificador.

    **Fuentes leídas por la sesión Mentor el 4 dic, en extractos de una búsqueda web y no en la página entera; el
    planificador las lee él antes de citarlas en un ADR** (regla del 14 nov): Kubernetes, KEP-4008 "CRD Validation
    Ratcheting" (https://www.kubernetes.dev/resources/keps/4008/): una actualización se acepta si lo que no valida
    está en una parte que no cambió; el propio KEP excluye lo anidado en listas que cambian como una unidad, así que
    comparar por fechas es trabajo de este ítem. RFC 9110, sección 9.3.4: `PUT` reemplaza el estado del recurso.
    Booking.com, API de disponibilidad (https://developers.booking.com/connectivity/docs/b_xml-availability.md):
    rechaza fechas pasadas (admite hasta un día atrás, en una zona horaria fija), tiene un error para fechas que se
    pisan y un tope hacia el futuro; trabaja por fechas, no reemplazando una lista. **Sin decidir, para que lo
    proponga el planificador:** un tope hacia el futuro y un máximo de franjas por paquete.

### Avisos para planear y ejecutar

1. El ítem toca `app/models/` si el paquete gana una relación a sus franjas: `alembic check` de David antes y
   después, contra su PostgreSQL local (`ecotur_postgres`, puerto 5432), ADR-0010, punto 7. En su Windows un
   PostgreSQL instalado escucha en el 5433 (bitácora `2026-12-04`).
2. La petición de medir en copias viaja con `/deuda-planear` (regla del 19 nov).
3. Un campo de lista no entra "sin más" en `TouristService(**…)` ni en la fila `CREATE` (rincón 1): se trata aparte,
   como `image_urls`.

## Adenda 2 — decisiones de David sobre las propuestas del plan (5 dic 2026) y precisiones del 7 dic (escrita el 7 dic; sesión Mentor)

Esta adenda rige donde difiera de la adenda del 4 dic, del resto de este archivo, de la fila BE-73 del backlog y de
`docs/deuda/BE-73/plan.md` tal como llegó (`6a2b6b8`). Las decisiones son de David (5 dic, 17:20, 17:46, 18:23 y
19:04, bitácora `2026-12-05`; 7 dic, 11:07, bitácora `2026-12-07`), cada una tomada con un caso delante; lo que dice
la sesión Mentor va marcado como suyo. El plan de `6a2b6b8` está medido y sin aprobar: vuelve a `plan-redactor`, por
mensaje directo y no con `/deuda-planear`, para que mida lo que aquí cambia (P6 y P9) y añada el paso manual de David.

### Decisiones sobre las propuestas P1 a P10 del plan

| Propuesta | Decisión de David | Frente a lo que mide el plan de `6a2b6b8` |
|---|---|---|
| P1, tope hacia el futuro | (a) Ninguna petición abre un día posterior a hoy más 365 días, contados desde el día de la petición y no desde la creación del paquete. Un paquete en `always` no tiene franjas ni tope hasta que cambie de modo | igual |
| P2, máximo de franjas | (a) 366 por paquete | igual |
| P3, abrir hoy | (a) Sí: hoy se puede ofrecer; reservar para hoy lo impide la antelación mínima | igual |
| P4, códigos | (a) Un JSON mal formado es 422; uno bien formado que contraviene una regla de negocio es 400, sin excepción nueva | igual |
| P5, franjas en el alta | (a) La clave de las franjas puede faltar; `date_ranges` sin franjas o con `[]` es 400, en el alta y en la edición, comprobado en un solo sitio (el servicio) | igual |
| **P6, edición de un paquete en `date_ranges` sin franjas** | **(b) Toda edición exige que el paquete quede válido:** uno en `date_ranges` sin franjas no se edita en nada mientras la petición no lo deje válido | **cambia:** el plan medía (a) |
| P7, valor por defecto de la columna | (a) Se queda en este ítem; quitarlo es `(backlog BE-81)` | igual |
| P8, "hoy" | (a) La fecha de Colombia, en UTC−5 fijo | igual |
| **P9, dónde se ven el modo y las franjas** | **(b) También en los listados de paquetes,** además de las respuestas del alta, de la edición y de la papelera | **cambia:** el plan medía (a) |
| P10 | (a) Una petición que trae franjas con `always` se rechaza con 400; pasar de `always` a `date_ranges` es posible, deja fila de auditoría y exige las franjas en la misma petición. (b) Como la mide el plan (punto 5 de más abajo) | igual |

**Razón de David para P6 (b)** (5 dic, 18:23): no creó ningún paquete entre el PR #111 y este ítem, y no quiere una
excepción a su propia regla ("un paquete solo existe con date ranges siempre y cuando tenga configuradas fechas
válidas") por paquetes que no existen. **Precisado por David el 7 dic (11:07):** los paquetes que estén en
`date_ranges` sin franjas **los borra él**; son todos de prueba, también los de `main`, y no le interesa "abrir
puertas para salvar paquetes de pruebas". Que ningún paquete nazca en `date_ranges` sin franjas está por encima de
arreglar paquetes desechables.

**Razón de David para P9 (b)** (5 dic, 17:20): esa lista es la que usa el cliente para sus tres vistas de
administración (eliminados, por activar y activos) y para pintar el catálogo; el catálogo usará las franjas en el
calendario donde reserva el turista, y un admin tiene que verlas "en el mismo sitio donde se editan las fechas".
Dicho por la sesión: como la edición es por reemplazo (decisión 8), quien edita tiene que poder leer la lista que
reenvía, y con la opción (a) solo la veía quien acababa de crear o editar el paquete.

**Paso manual de David contra PostgreSQL, después de la fase E, la última de código** (5 dic, 18:23): sí. Dicho por
la sesión: el plan de `6a2b6b8` declara como no medido que PostgreSQL acepte el `DELETE` y el `INSERT` de las
franjas en el mismo commit y el valor del tipo `availability_mode` escrito desde Python; sus pasos P0 y P1 solo
corren `alembic`.

### Razón de la decisión 1 de la adenda del 4 dic (David, 7 dic, 11:07)

La adenda del 4 dic no la traía. Un admin puede elegir el modo al crear y cambiarlo al editar porque así ocurre con
todos los atributos de un paquete, y hasta hoy no se ha identificado ninguna razón de peso para que un dato del
paquete se pueda configurar al crearlo y no al editarlo.

### Lo que esta adenda cierra o corrige de la adenda del 4 dic

1. **Decisión 4,** "consecuencia dicha por la sesión, por confirmar: una petición que trae franjas junto con
   `always` se rechaza": confirmada por David (P10 a).
2. **Decisión 5,** "'pasado' se mide con la fecha de Colombia; dicho por la sesión, por confirmar": confirmada por
   David (P8 a).
3. **Decisión 11,** "si hoy mismo se puede abrir, lo propone el planificador": decidido, sí (P3 a). "Sin decidir, para
   que lo proponga el planificador: un tope hacia el futuro y un máximo de franjas por paquete": decididos (P1 a y
   P2 a).
4. **"Lo que estas decisiones cambian de ADR-0026",** "el valor por defecto de la columna puede quedarse como está;
   lo propone el planificador": decidido, se queda (P7 a).
5. **Decisión 11, fila 5 de su tabla** ("añadir una franja `[1–10 dic]`" a un paquete en `[1–31 dic]`, "del 1 al 10,
   ya pasaron", rechazada): la razón escrita era de la sesión y está mal. La lista nueva sería `[1–31 dic]` y
   `[1–10 dic]`, que se pisan: se rechaza con 422 por la decisión 3, antes de mirar fechas. A un paquete que no
   ofrece esos días (por ejemplo, en `[20–31 dic]`), añadir `[1–10 dic]` se rechaza con 400 por la regla del pasado
   (P10 b, hallado por `plan-redactor` el 5 dic).
6. **Decisión 11, fuentes:** la frase "tiene un error para fechas que se pisan", sobre Booking.com, era de un
   extracto y está mal: sus errores de fechas que se pisan son de precios, no de disponibilidad (leído en la página
   entera por `plan-redactor` el 5 dic; `plan.md`, Anexo A, Evidencia).

### Leído por la sesión Mentor en el código el 7 dic, para el planificador (no son decisiones)

- **P9 (b) toca también el repositorio.** Los dos listados usan `ServiceListResponse`
  (`app/api/routers/service.py:40`, `GET /servicios/`, y `:118`, `GET /servicios/admin/inactivos`) y sus consultas
  son `get_all_active_services` y `get_inactive_services` (`app/repositories/service_repository.py:28` y `:38`),
  que no cargan las franjas; `plan.md:292` las excluía porque su DTO no las leía.
- **P6 (b) convierte en regla lo que el plan medía como mutante** (`plan.md:226`, ME7, "comprueba siempre"): los 22
  tests que lo mataban, 21 de ellos de `tests/test_services.py`, editan paquetes en `date_ranges` sin franjas.
- Las notas de las filas BE-17 (los listados ya llevan modo y franjas) y FE-21 (el cliente envía el modo) se
  escriben cuando vuelva el plan.

## Adenda 3 — decisiones de David sobre las propuestas P11 y P12 del plan enmendado (7 dic 2026; sesión Mentor)

Esta adenda rige donde difiera de las dos anteriores y de `docs/deuda/BE-73/plan.md` tal como volvió de
`plan-redactor` el 7 dic (980 tests; sección "Propuestas nuevas para David"). Las decisiones son de David (7 dic,
12:34, 13:02 y 13:42; bitácora `2026-12-07`), cada una con un caso delante; lo que dice la sesión Mentor va marcado
como suyo. Las dos propuestas tratan estados que, después de este ítem, solo deja una fila escrita por SQL: un
paquete en `date_ranges` sin franjas o uno en `always` con franjas ("paquete mal formado", abajo).

### Principio de David (12:34)

Ante información escrita a mano en la base en contra de las reglas de negocio, el sistema responde con un fallo
ruidoso "en el sitio que hace sentido": un paquete mal formado no se usa hasta que se corrija, a mano o por el
cliente. Lo cree fuera del alcance de un jurado; lo decide porque cabe en este plan. Dicho por la sesión, y con eso
delante decidió: leer no falla (el DTO de salida no vuelve a aplicar reglas, para que un paquete fuera de regla no
tumbe el catálogo: `app/schemas/service.py:80-82`, backlog A9, y `test_public_catalog_survives_one_off_rule_package`,
`tests/test_services.py:682`); lo que este plan hace es que la API se niegue a operar sobre ese paquete.

### P11 — (b), contra la opción que mide el plan

`PATCH /servicios/{id}/activar` responde 400 cuando el paquete está mal formado, y no lo activa. `PATCH
/servicios/{id}/desactivar`, `DELETE /servicios/{id}` (papelera) y `PATCH /servicios/{id}/recuperar` no comprueban
nada: retirar un paquete mal formado se permite, y recuperarlo lo deja en "por activar", inactivo.

### P12 — (b), contra la opción que mide el plan

Un paquete en `always` con franjas no se repara solo. Sobre ese paquete:

| Petición | Respuesta |
|---|---|
| `PUT {"party_size": 6}`, o cualquier otra que no nombre el modo ni las franjas | 400; nada cambia |
| `PUT {"availability_windows": []}` | 200; las franjas se borran, con su fila de auditoría (lista anterior y `[]`) |
| `PUT {"availability_mode": "always"}` | 200; las franjas se borran: nombrar `always` las borra (decisión 4) |

Razón de David: es la extensión de su P6 (b); un paquete mal formado no devuelve 200 a una edición que no lo
corrige. La sesión había recomendado (a) y David señaló que no entendía el alcance de su decisión: con (a), uno de
los dos estados mal formados responde 400 y el otro se arregla dentro de una edición que no lo nombra.

Dicho por David (13:02) sobre otra vía para corregirlo: "cambiando el always por date_ranges y que las franjas sigan
siendo válidas o se inserten nuevas que sean válidas". Dicho por la sesión: no pide una regla nueva; el planificador
aplica la regla general (el estado final tiene que ser válido) y declara qué mide para `PUT {"availability_mode":
"date_ranges"}` sobre ese paquete.

### Lo que no cambia (confirmado por David, 13:42)

- **La forma de las respuestas.** La clave `availability_windows` va en todas las respuestas de un paquete; en
  `always` vale `[]`. David preguntó si un paquete en `always` debía responder sin la clave y eligió dejarla (opción
  A de la sesión). Su lectura: una lista vacía en una respuesta solo puede ser de un paquete en `always`. Dicho por
  la sesión: las franjas son filas de `service_availability_windows`, no un dato del paquete; `[]` dice "cero
  filas", como `images` (`app/schemas/service.py:92`).
- **P4 (a) y P5 (a), como en la Adenda 2.** El alta en `always` sin la clave o con `[]` se acepta; el alta en
  `date_ranges` sin la clave o con `[]` es 400; `PUT {"availability_windows": []}` se acepta cuando el paquete queda
  en `always` y es 400 cuando queda en `date_ranges`. A las 13:02 David propuso 422 para `[]` y a las 13:42 lo dejó
  en 400. Dicho por la sesión: es 400 y no 422 porque `[]` es un cuerpo bien formado y lo que lo rechaza depende del
  modo guardado, que el DTO no conoce; es la regla de negocio de la decisión 6.

### Límites que se declaran (dichos por la sesión, 12:34 y 13:02)

- Un paquete mal formado insertado por SQL ya activo sigue saliendo en el catálogo: ninguna lectura comprueba.
- Que la base rechace un `INSERT` sin modo es `(backlog BE-81)`. Las dos reglas que cruzan tablas (`date_ranges`
  sin franjas; `always` con franjas) no caben en un `CHECK`: pedirían un disparador de PostgreSQL que la suite sobre
  SQLite no vería. Fuera de este ítem.
- Que no se pueda reservar un paquete mal formado es de `(backlog BE-70)`.
- Un paquete válido cuyas franjas ya pasaron todas sigue activo y en el catálogo sin ningún día reservable: no es un
  estado mal formado, pasa con el tiempo. Si el catálogo lo oculta o lo marca es de `(backlog BE-17)`.
