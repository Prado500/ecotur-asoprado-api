# Verificación — BE-96: visualizaciones por paquete

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md:154` (§A, fila BE-96; no remite a ningún tag del informe); `docs/ERS.md:199-214` (HU-08), criterio 2 en `:207`
**Fecha:** 29 dic 2026

## Qué describe el ítem
La HU-08 pide "calcular y mostrar clics/visualizaciones por paquete". El backend no registra, no guarda y no muestra ninguna vista.
La fila dice que antes de construir hay que decidir qué cuenta como una vista, de quién, quién la registra y dónde se guarda.

## Evidencia en el código
**No se guarda.**
- `app/models/` — siete tablas: `users`, `tourist_services`, `service_images`, `service_availability_windows`, `reservations`, `payment_attempts` y `audit_logs`. Ninguna es de vistas.
- `app/models/service.py:60-75` — `TouristService` no tiene ningún contador. Ninguna migración de `alembic/versions/` lo crea.

**No se registra, y el servidor no se entera de que alguien abre un paquete.**
- `app/api/routers/service.py:51` — `GET /servicios/` entrega el catálogo entero. `ServiceListResponse` (`app/schemas/service.py:160-181`) ya lleva imágenes, descripción, personas y franjas: casi todo lo que la vista "Detalle" de la HU-03 muestra (`docs/ERS.md:113-116`).
- `app/api/routers/service.py:64` — la única ruta pública de un solo paquete es el calendario, `GET /servicios/{service_id}/disponibilidad`. No escribe (`app/services/reservation_service.py:290-325`).
- `GET /servicios/{service_id}` no existe: sobre esa ruta solo hay `PUT` y `DELETE`, de admin (`:185` y `:263`).

**No se muestra.**
- `app/schemas/reservation.py:291-310` — `PackageMetricsResponse`, la fila por paquete de BE-75, no lleva vistas. Tampoco los totales (`:313-326`).

**Medido** (copia `git archive` del `HEAD`, SQLite, un paquete activo y uno inactivo):

| Petición | Respuesta |
|---|---|
| `GET /servicios/1`, sin sesión, como turista y como admin | 405 |
| `POST /servicios/1/vistas`, sin sesión; `GET /servicios/1/vistas`, como admin | 404 |
| `GET /servicios/1/disponibilidad?…`, sin sesión | 200, y ninguna fila nueva en `audit_logs` |
| La misma, sobre el paquete inactivo | 200 y `[]` |
| `GET /reservas/por-paquete`, como admin | 200; las claves de cada paquete son `id`, `name`, `base_price`, `party_size`, `is_available`, `deleted_at` y `reservations` |

## Afirmaciones de la fila, contrastadas
| Afirmación | Resultado |
|---|---|
| Es el criterio 2 de la HU-08 | Cierta: `docs/ERS.md:207` |
| "El 24 dic, un `grep` de `view`, `click` y `visualiz` sobre `app/` no da ninguna línea" | **Falsa tal como está escrita.** Sobre `dd8b871`, el commit que añadió la fila, da 9 líneas; hoy da 41. Ninguna es de visualizaciones: son `viewer`, `review` y "Serialized … view". El fondo es cierto |
| "Trae migración" | Cierta para cualquier forma que guarde las vistas en la base |
| "Último ítem del bloque" | **Desactualizada.** Desde el 26 dic el último es BE-99, por decisión de David (`docs/PLAN.md:97`; `docs/backlog.md:157`) |
| "Una decisión de diseño que nadie ha tomado" | Vigente: no hay ninguna en los ADR, `docs/CONTEXT.md` ni las bitácoras del 24 al 28 dic |

## Ficheros afectados (mapa completo)
Los marcados "si" dependen de las decisiones de abajo.

**`app/`**
- `app/models/service.py` (columna o tabla) o un módulo nuevo — dónde se guarda. Con tabla nueva, `app/models/__init__.py`.
- `alembic/versions/` — una migración, que cuelga de `b98d4f1a7c63`, la única cabeza.
- `app/repositories/` — la escritura de la vista: `service_repository.py` o un repositorio nuevo.
- `app/repositories/reservation_repository.py:643-708` — `count_by_package`, y `PackageReservations` (`:68-89`), si la cuenta sale en `por-paquete`.
- `app/services/tourist_services_service.py` o un servicio nuevo — la regla. `TouristServicesService` no recibe hoy un `UnitOfWork` (`app/api/dependencies.py:91-96`).
- `app/services/reservation_service.py:68-91` y `:450-488` — `PackageMetrics`, `PlatformMetrics` y `metrics_by_package`, si sale en `por-paquete`.
- `app/schemas/reservation.py:291-326` — los DTO de la respuesta, si sale ahí.
- `app/api/routers/service.py` — la ruta que registra. `app/api/routers/reservation.py:267-306` — el armado de `por-paquete`.
- `app/api/dependencies.py` — la construcción del servicio y, si hay que saber quién mira sin exigir sesión, una dependencia nueva (rincón 4).
- `app/core/privacy_policy.py:42-45` — si se guarda quién vio cada paquete (rincón 5).
- `app/main.py:47-79` — la etiqueta en español, solo si hay un parámetro de nombre nuevo (`service_id` ya está, `:66`).

**`tests/`**
- `tests/test_route_guards.py:102` y `:124` — el inventario, con el código que la ruta da sin sesión.
- `tests/test_models_schema.py:93` y `:214` — columnas y tablas congeladas. `tests/test_models_registry.py` — la exportación del modelo.
- `tests/test_package_metrics.py:132`, `:344` y `:361` — las claves exactas de `por-paquete`.
- `tests/test_reservation_repository.py:430-629` — los casos de `count_by_package`, si cambia la consulta.
- `tests/test_privacy_policy.py:21` — si cambia la política. Y un archivo nuevo para la migración, como los demás ítems.

**Documentos** — `README.md:244-245` y `:336`; `README.es.md:241-242` y `:333`; un ADR nuevo (siguiente libre: 0044); `AGENTS.md` §3, que cambia un humano por PR.

## Rincones no mencionados por la fuente
1. **Contar dentro del calendario choca con ADR-0031, punto 1:** el calendario no escribe nada. Además contaría mal: el cliente lo pide por
   meses (`docs/backlog.md:216`), así que abrir un paquete puede ser más de una petición.
2. **Contar en `GET /servicios/` no dice nada de cada paquete:** una petición trae todos.
3. **Una vista escribe sin sesión y sin freno.** Las rutas públicas que escriben hoy son el registro, el reenvío, el enlace de verificación y el
   webhook, cada una con su comprobación. No hay límite de peticiones en `app/` ni en las dependencias (patrón 6): con una ruta anónima, cualquiera puede inflar la
   cuenta. Con una fila por vista, además, la tabla crece sin tope.
4. **La API no tiene "sesión opcional".** `oauth2_scheme` (`app/api/dependencies.py:32`) responde 401 sin token. Una ruta pública no puede
   saber si quien mira es un turista, un admin o nadie: descontar a los admins, o contar personas distintas, pide una dependencia nueva.
5. **Guardar quién vio qué es un dato personal nuevo.** El punto 3 de la política (`app/core/privacy_policy.py:42-45`) enumera lo que se guarda de la actividad y
   no nombra las vistas. Un texto nuevo pide versión, huella y ejemplo de los README (ADR-0040), y el registro que envíe la versión anterior recibe 409. Una cuenta sin persona no lo toca.
6. **Un solo número no admite período.** Una columna contador da el total de siempre. `por-paquete` acepta `created_from` y `created_to`: las vistas
   saldrían sin cortar junto a reservas cortadas. El criterio 2 no pide período; el 4 sí, para las reservas (`docs/ERS.md:210-211`).
7. **Unir vistas y reservas en la consulta de BE-75 multiplica las dos.** Medido, con 2 reservas confirmadas de 50 000 y 3 vistas: un doble `LEFT JOIN` da 6 reservas,
   6 vistas y 300 000. Lo cierto es 2, 3 y 100 000.
8. **`_figures` suma todos los campos de `ReservationCounts`** (`app/services/reservation_service.py:107`, `sum(counts)`). Una vista metida en esa tupla
   contaría como reserva iniciada y bajaría la tasa.
9. **La vista de un paquete que no existe da 409, no 404,** si solo la frena la clave foránea: el handler de `IntegrityError` (`app/main.py:132`) la traduce así
   (medido). La de uno inactivo se guarda (medido): si no debe contar, hay que comprobarlo.
10. **Un `service_id` enorme no da 422.** Medido en el calendario con `10**20`: `OverflowError` sin capturar. El barrido es de BE-99; una ruta nueva puede nacer
    acotada, como `_DetailId` (`app/api/routers/reservation.py:45`).
11. **Dos vistas a la vez.** Sumar en Python (leer, sumar uno, guardar) pierde vistas; la suma tiene que hacerla la base. No hay ningún `ON CONFLICT` en
    `app/`, por si se piensa en una fila por paquete y día. La suite usa una sola conexión (`StaticPool`) y no ve esta carrera (BE-31).
12. **Lo anterior no se recupera.** Las vistas cuentan desde el despliegue; los paquetes existentes empiezan en cero, aunque ya tengan reservas.

## Patrones de detección (copiables)
Con Git Bash, desde la raíz. Entre paréntesis, lo que dan hoy.
```bash
# 1. Vistas en el código y en las migraciones (0; tras el arreglo debe haber)
grep -rnE "\b(view_count|views|viewed_at|clicks?|visitas?|vistas?|visualizaci\w*|package_views?)\b" app alembic --include=*.py
# 2. Rutas de un solo paquete (6: una pública, el calendario, y cinco de admin)
grep -nE "^@(public|admin)_router\.[a-z]+\(\"/\{service_id\}" app/api/routers/service.py
# 3. Tablas (7; ocho si las vistas llevan la suya)
grep -rnE "^    __tablename__" app/models --include=*.py
# 4. Vistas en el DTO del catálogo público (0; debe seguir en 0 si no se decide publicarlas)
sed -n '/^class ServiceListResponse/,/^class ServiceDetailResponse/p' app/schemas/service.py | grep -ciE "^    \w*(view|vista|click)\w*:"
# 5. Conversión de días de Colombia a instantes (4 líneas, en 2 archivos; no debe aparecer un tercero)
grep -rnE "def _(midnight_in_colombia|creation_bounds|day_bounds)" app --include=*.py
# 6. Límite de peticiones (0)
grep -rniE "limiter|rate_limit|request\.client|x-forwarded" app pyproject.toml constraints.txt --include=*.py --include=*.toml --include=*.txt
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `1005c53` (refrescada con `git fetch origin`; `git merge-base HEAD origin/develop` coincide, y es también el `HEAD`).
- Comando: `./venv/Scripts/python.exe scripts/check.py` → código de salida 0. La compuerta pasa antes de tocar nada.

```text
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
- pytest: `1903 passed, 125 warnings in 93.66s (0:01:33)`; 0 failed.
- Cobertura total: 99.54% (`TOTAL 2240 8 342 4 99.54%`).
- ruff: `139 files already formatted`; `All checks passed!`.
- mypy: `Success: no issues found in 134 source files`.
- import-linter: `Contracts: 4 kept, 0 broken.` (las cuatro, KEPT).

## Lo que rompe cada cambio, medido
Copias desechables del `HEAD`, con los tests sin tocar y la suite completa en SQLite. No son una propuesta de diseño.

| Sonda | Fallan | Dónde |
|---|---|---|
| Control, sin cambios | 0 de 1903 | — |
| S1. `views` en cada paquete de `por-paquete` | 2 | `tests/test_package_metrics.py:132`, sus dos casos |
| S2. `views` dentro de las cifras de reservas (`ReservationFiguresResponse`) | 3 | Los dos anteriores y el de sin paquetes (`:344`). El campo de la sonda tenía valor por defecto; si es obligatorio, afecta también al del contrato (`:361`) |
| S3. Una ruta pública `POST /servicios/{service_id}/vistas` | 1 | `tests/test_route_guards.py`: el inventario |
| S4. Una columna contador en `tourist_services` | 1 | `tests/test_models_schema.py`: las columnas congeladas |
| S5. Una tabla nueva sin exportar | 3 | `tests/test_models_registry.py`, dos; `tests/test_models_schema.py`, las tablas congeladas |
| S6. La misma tabla, exportada | 1 | `tests/test_models_schema.py`: las tablas congeladas |
| S7. Una ruta pública `GET /servicios/{service_id}` | 1 | `tests/test_route_guards.py`: el inventario |

No comprobado: qué petición hace el cliente al abrir un paquete (su código está en otro repositorio) y nada contra PostgreSQL.

## Preguntas abiertas para David
Ninguna está decidida.
- **P1. ¿Qué es una vista?** ¿Abrir el detalle de un paquete? Si la misma persona lo abre tres veces, ¿son tres o una?
- **P2. ¿De quién cuentan?** ¿También las de quien no ha iniciado sesión? ¿Y las de un admin que revisa su portafolio? (rincón 4)
- **P3. ¿Quién la registra?** El cliente, con un aviso aparte, o el servidor, con una ruta nueva de detalle que cuente al servirlo. La segunda es una lectura que escribe, y sobre `GET /servicios/{id}` hay una decisión de David del 30 nov: se ve al construir esa pantalla (`docs/backlog.md:71`).
- **P4. ¿Qué se guarda?** Un número por paquete, uno por paquete y día, o una fila por vista. Decide si hay período (rincón 6), cuánto crece la base (3) y si toca la política de datos (5).
- **P5. ¿Dónde se muestra?** ¿En `por-paquete` o en una respuesta aparte? ¿Con un total de la plataforma?
- **P6. ¿Se acepta que la cuenta se pueda inflar,** o hace falta un freno? (rincón 3)

## Conclusión para el planificador
- **Resolver:** registrar la vista de un paquete, guardarla y dar la cuenta por paquete a un admin. P1 a P4 se deciden antes: fijan la tabla, la ruta y la migración.
- **Reutilizar:** `UnitOfWork` para la escritura (ADR-0030), el período y la conversión de días que ya existen (no debe nacer una tercera) y el inventario de rutas. La decisión pide ADR.
- **Si sale en `por-paquete`:** una fila por paquete, también los de la papelera y los que no tienen vistas (cero); un solo instante para toda la respuesta (ADR-0043, punto 7); las vistas fuera de `ReservationCounts` y agregadas aparte, no con un segundo `JOIN`. El campo es aditivo.
- **No tocar:** el calendario, que no escribe (ADR-0031, punto 1); el catálogo público; `GET /reservas/por-estado`; las cuentas, el valor y la tasa de BE-75; ni el barrido de entradas (BE-99). Una vista no es una fila de auditoría.
- **Riesgos:** una escritura anónima sin límite; vistas perdidas por concurrencia, que SQLite no muestra; el 409 donde toca un 404; y un dato personal nuevo si se guarda quién miró. La migración y la suma concurrente piden una ronda contra PostgreSQL.
- **Del cliente:** nada se cuenta hasta que avise de cada vista, si P3 va por ahí. El plan dice qué se le pide.

## Adenda — decisiones de David y calibre del plan (29 dic 2026; escrita por la sesión Mentor a las 09:03)

Rige sobre "Preguntas abiertas para David" y sobre la "Conclusión para el planificador" donde digan cosas distintas:
**P1 a P6 quedan decididas aquí.** Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la
sección A transcribe lo ya decidido. El texto literal de cada mensaje de David está en `docs/bitacora/2026-12-29.md`.

Contraste de la sesión Mentor contra el código de `1005c53` (de lectura; no repitió la compuerta, los seis patrones, la
tabla de peticiones, las sondas S1 a S7 ni las mediciones de los rincones 7 y 9): coinciden `docs/ERS.md:207` y `:210-211`;
`docs/backlog.md:71`, `:154` y `:157`; `app/models/service.py:60-75`; `app/api/routers/service.py:51`, `:64`, `:185` y `:263`;
`app/schemas/reservation.py:291` y `:313`; `app/services/reservation_service.py:107` y `:450-488`;
`app/repositories/reservation_repository.py:643-708`; `app/api/dependencies.py:32` y `:91-96`; `app/main.py:132`;
`app/core/privacy_policy.py:42-45`; y `app/api/routers/reservation.py:45`. El patrón 6 da cero líneas también en la copia de
la sesión.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **El ítem:** calcular y mostrar las visualizaciones por paquete, el criterio 2 de la HU-08 (`docs/ERS.md:207`). **El ERS
   es la vara** (David, 24 dic, 08:51).
2. **El calendario no cuenta vistas:** ninguna consulta de reservas escribe (ADR-0031, punto 1). `GET /servicios/` tampoco:
   una petición trae todos los paquetes (rincón 2).
3. **Las métricas salen de una sola respuesta,** `GET /reservas/por-paquete`, con una fila por cada paquete, también los
   inactivos y los de la papelera, de una sola sentencia y de un solo instante (ADR-0043, puntos 3, 6 y 7).
4. **La fórmula de la tasa vive solo en `_figures`,** y las cuentas, el valor y la tasa de BE-75 no cambian (ADR-0043,
   punto 5). Una vista no entra en `ReservationCounts` (rincón 8).
5. **El servicio que escribe cierra su transacción con `UnitOfWork`,** y el repositorio no hace `commit()` (ADR-0030).
6. **El router arma la respuesta** (ADR-0024); **toda ruta nueva entra en el inventario** de `tests/test_route_guards.py`
   (ADR-0012, punto 4); un rechazo que depende del estado es 409 y uno que depende de lo enviado, 400 o 422; **un paquete
   en la papelera responde 404,** como un id que no existe (ADR-0029, punto 3).
7. **El barrido de las entradas que un DTO admite y fallan más adentro es de BE-99** (`docs/backlog.md:157`), y este ítem
   no lo adelanta; pero una ruta nueva nace con su id acotado, como `_DetailId` (`app/api/routers/reservation.py:45`).
8. **La conversión de un día de Colombia a instantes está ya dos veces** (patrón 5): no nace una tercera. "Hoy en Colombia"
   existe: `colombia_today()` (`app/services/availability_rules.py:36`).
9. **El cliente lo lleva otra sesión,** en su repositorio; este ítem dice qué le pide, y la sesión Mentor lo pasa a
   `docs/para-el-cliente.md`.

### B. Decidido por David el 29 dic (de 08:41 a 08:57)
Una decisión a la vez, cada una con su caso y sus opciones con nombre delante. Antes de la primera, David preguntó (08:38)
qué hacen las fuentes de autoridad; la respuesta, con lo hallado y lo no hallado, está en la bitácora y resumida en F.
1. **Una vista es una apertura (P1): "por apertura".** Literal (08:41): "ok, vamos por apertura, igualmente es un mvp".
   Cada vez que alguien abre un paquete suma una; si la misma persona lo abre tres veces, son tres. No se identifica a
   nadie. Las opciones que no eligió: "por persona" (contar visitantes distintos) y "las dos" (lo que muestran Etsy, Google
   Analytics y Amazon): piden un identificador por dispositivo, que es un dato personal nuevo (rincón 5).
2. **Las vistas se guardan por paquete y por día, y se piden por período (P4): "por día".** Literal (08:51): "ok, entonces
   vamos por dia y por dia es la frecuencia con la que se guarda." Antes (08:47) lo dijo con sus palabras: sin fechas, el
   admin ve el histórico de vistas y de reservas; con un mes, las vistas y las reservas de ese mes. El día es un día de
   Colombia. Las opciones que no eligió: "total de siempre" (un número por paquete, que no obedece al período y cuyo
   detalle por mes no se puede reconstruir después) y una fila por cada vista (crece sin tope con una ruta anónima).
3. **La registra el cliente, con un aviso aparte (P3): "aviso del cliente".** Literal (08:51): "y si, vamos con aviso del
   cliente". Una ruta nueva y pública que solo recibe el aviso. La opción que no eligió, "detalle que cuenta": una ruta
   nueva `GET /servicios/{id}` que sumara al servir el paquete; es una lectura que escribe, y una lectura la repite el
   navegador o un buscador sin que nadie mire. `GET /servicios/{id}` sigue sin existir (`docs/backlog.md:71`).
4. **Las vistas de un admin no cuentan, y eso lo cumple el cliente (P2): "el cliente no avisa".** Literal (08:53): "si,
   vamos con el lciente no avisa porque hasta donde se aun no manejamos sesiones, y ademas ya en la desicion 3 decidimos
   confiar en el cliente". El cliente no envía el aviso cuando la sesión iniciada es de un admin o de un superadmin. El
   backend cuenta todo aviso que llega y no lee ningún token en esa ruta. Las opciones que no eligió: "cuentan todas" y "el
   backend descarta" (una dependencia nueva de "sesión opcional", rincón 4). Dicho a David: la API sí maneja sesiones; lo
   que no existe es una ruta pública que lea el token solo si viene.
5. **La cuenta se puede inflar, y se declara (P6): "sin freno, declarado".** Literal (08:57): "ok, sin freno declarado."
   No hay límite de peticiones. Antes (08:56) preguntó si "el backend descarta" evitaba el problema; no lo evita: un
   programa sin sesión es, para el backend, igual que un visitante sin cuenta. La opción que no eligió, "con freno": sería
   el primer límite de peticiones de la API, por dirección IP y detrás del proxy de Azure.

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De A3 (P5): **la cuenta sale en `GET /reservas/por-paquete`,** en cada fila, como un entero, **fuera de `reservations`**
   (A4; la sonda S1, no la S2). Un paquete sin vistas lleva 0, no `null`. **Y un total de la plataforma,** sumado en Python
   sobre esas filas, para que el cliente no sume: fuera de `totals`, que son cifras de reservas. Los nombres son tuyos.
2. De B2: **el período de las vistas es el de la petición:** `created_from` y `created_to` cortan las reservas por su día de
   creación y las vistas por su día, con los dos extremos incluidos; sin período, todas. No nace un parámetro nuevo. El
   día de una vista es una columna de fecha y se compara como fecha: no pide convertir nada a instantes (A8).
3. De B2: **el día de una vista es "hoy en Colombia" en el instante del aviso** (`colombia_today()`), y lo pone el
   servidor: el aviso no trae fecha.
4. De A3: **todo sale de una sola sentencia.** Las vistas se agregan aparte (una subconsulta por paquete) y no con un
   segundo `JOIN` sobre las reservas, que multiplica las dos (rincón 7). Un test lo fija con el caso medido: 2 reservas
   confirmadas de 50 000 y 3 vistas dan 2, 3 y 100 000.
5. De A3: **las vistas de un paquete inactivo o en la papelera siguen saliendo** en su fila: desactivar o borrar un
   paquete no le quita sus números (ADR-0043, punto 3). Di qué hace la clave foránea al borrar (`reservations` usa
   `RESTRICT`; las imágenes y las franjas, `CASCADE`) y por qué; el borrado de un paquete es lógico.
6. De B3: **la ruta es pública, no lee token y no tiene cuerpo.** Va bajo `/servicios/{service_id}/`, con el id acotado
   (A7): fuera de rango o no entero, 422. **Su respuesta no dice la cuenta:** las vistas las lee solo un admin. Di el
   verbo, el nombre y el código de éxito.
7. De A6: **qué paquete recibe una vista.** Uno activo (disponible y fuera de la papelera), sí. Uno que no existe o está en
   la papelera, 404. **Uno inactivo, 409 y no cuenta:** el público no lo ve en el catálogo, y el aviso solo puede venir de
   un cliente con el catálogo viejo. El 404 no puede salir de la clave foránea: hoy eso da 409 (rincón 9).
8. De B2 y de la medición (D): **la suma la hace la base, y dos avisos simultáneos no pierden ninguno ni responden 409
   ni 500,** tampoco los dos primeros del día sobre un paquete. Elige una de las dos formas que pasaron la medición y di
   por qué.
9. De A5: **la escritura cierra con `UnitOfWork`.** `TouristServicesService` no lo recibe hoy
   (`app/api/dependencies.py:91-96`): di si la regla vive ahí o en un servicio nuevo, y qué constructores cambian.
10. **Una vista no deja fila de auditoría** y `AuditedEntity` no crece: no es un cambio a un elemento, y la haría crecer
    sin tope.
11. De B1: **ningún dato personal.** La tabla guarda el paquete, el día y la cuenta: ni cuenta de usuario, ni dirección
    IP, ni dispositivo. **El texto de la política de datos no cambia** (rincón 5).
12. De B4: **si el aviso trae un token, la ruta lo ignora:** no responde distinto ni lo valida.
13. **El catálogo público no muestra vistas** (patrón 4, que sigue en 0), y `GET /reservas/por-estado` no cambia.
14. **Nada se cuenta hacia atrás** (rincón 12): la migración crea la tabla vacía y no toca ninguna fila.
15. Todo es aditivo. **Di si algún commit lleva `!`** (ADR-0025) y por qué, y si ADR-0043 necesita algo (su punto 6 dice
    qué lleva la respuesta).

### D. Medido por la sesión Mentor antes de escribir C8 (regla de David del 17 dic; avisado a David antes de su primera decisión)
Contra un PostgreSQL 16.16 del contenedor de la sesión, en `read committed`, con SQLAlchemy 2.0.48 y asyncpg 0.31.0, sobre
una tabla de prueba (paquete, día, cuenta; clave primaria en las dos primeras). Cada aviso abre su sesión y confirma, como
una petición. Por cada uno de 20 días sin fila llegan 40 trabajadores a la vez, con 5 avisos cada uno: 4000 avisos
esperados. Dos corridas; un caso adverso a propósito.

| Forma | Contado | Perdidas | Errores |
|---|---|---|---|
| Leer la cuenta, sumar en Python y guardar | 200 y 183 | 3800 y 3817 | 780 y 764 `IntegrityError` |
| `UPDATE … SET n = n + 1` y, si no tocó ninguna fila, `INSERT` | 3227 y 3226 | 773 y 774 | 773 y 774 `IntegrityError` |
| Lo mismo, con el `INSERT` en un `begin_nested()` y, si choca, el `UPDATE` otra vez | 4000 y 4000 | 0 | ninguno |
| `INSERT … ON CONFLICT (paquete, día) DO UPDATE SET n = n + 1` | 4000 y 4000 | 0 | ninguno |

- **El `UPDATE` que suma en la base no pierde nada cuando la fila existe.** Lo que falla es el primer aviso del día: dos
  sesiones no ven la fila, las dos insertan y una choca con la clave. Sin tratar, ese `IntegrityError` llega al handler
  global y responde 409 (`app/main.py:132`).
- **En SQLite** (en memoria, `StaticPool`, como la suite): la tercera forma, con el choque forzado, suma bien; y la cuarta
  compila y suma tanto con `sqlalchemy.dialects.sqlite.insert` como con `sqlalchemy.dialects.postgresql.insert`. Esto
  último se observó; la sesión no halló que SQLAlchemy lo garantice.
- **La suite no ve la carrera** (una sola conexión, BE-31): la prueba la ronda de David.
- No se midió con la tabla real, con la clave foránea ni a través de la aplicación.

### E. Calibre: medio, con una ronda al final (reglas de David del 17 y del 24 dic; propuesto por la sesión Mentor, y David lo confirma al lanzar el planificador)
Una tabla con su migración, una ruta pública que escribe, una lectura que se suma a la respuesta de BE-75 y un ADR. Sin
dinero; la concurrencia está medida en D. El molde es BE-98 (`docs/deuda/BE-98/`). Para el planificador:
- **Las fases justas,** de 5 archivos como mucho; se esperan cuatro o cinco: la tabla y su migración; registrar una vista
  (repositorio, servicio y ruta); la cuenta en `por-paquete`; y los documentos. Sin parches dictados ni Anexos, sin
  mediciones en copia, sin mutantes y sin lista de propuestas: lo que David deba decidir va en una línea del "Resumen para
  aprobación", con un ejemplo de la respuesta de `por-paquete`.
- **Los nombres son tuyos** (la tabla, las columnas, la ruta, los campos, los métodos).
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. El guion lo escribe la sesión Mentor, y
  David lo corre con un comando contra su PostgreSQL local. El plan dice qué tiene que mostrar: la migración (sube; la
  tabla, su clave y su clave foránea; `alembic check` sin diferencias; ninguna fila tocada en las demás tablas); avisos
  simultáneos sobre un paquete, con la cuenta exacta al final y sin ningún 409 ni 500, incluidos los primeros del día; que
  las cuentas, el valor y la tasa de cada paquete son los de antes de este ítem, y las filas siguen sumando lo que responde
  `por-estado`; las vistas sin período y con uno, con los extremos incluidos; un paquete sin vistas, en 0; uno inactivo y
  uno en la papelera, con las suyas, y el 409 y el 404 de sus avisos; y el total de la plataforma contra la suma hecha
  aparte. **Esta ronda escribe** en la base local de David: el plan dice cómo retira al final las vistas que puso. Su
  constancia (`ronda-postgres.md`) se escribe en esa parada, antes de la fase de documentos.
- **Tests RED primero,** por caso. La migración, con filas ya guardadas, subir y bajar; la tabla exportada y las tablas y
  columnas congeladas (`tests/test_models_schema.py:93` y `:214`). El aviso: el primero del día crea la fila con 1 y el
  segundo la deja en 2; dos paquetes no se mezclan; un día distinto es otra fila (con el "hoy" fijado); el choque del
  primer aviso, forzado, no pierde la vista ni responde 409; un paquete inactivo, 409, y la base no cambia; uno en la
  papelera y uno que no existe, 404; el id en 0, no entero y mayor que el tope, 422; sin token y con el token de un
  turista o de un admin, lo mismo; la respuesta no trae la cuenta; ninguna fila de auditoría; y la ruta, en
  `PUBLIC_ROUTES` y en `_ANONYMOUS_ON_PUBLIC_ROUTE`. La lectura: un paquete sin vistas, 0; con vistas de varios días, sin
  período, su suma; con cada extremo solo y con los dos; el caso de C4, que no multiplica; un paquete inactivo y uno en la
  papelera, con sus vistas; el total, igual a la suma de las filas; `reservations` y `totals`, con las mismas claves y los
  mismos valores que hoy (`tests/test_package_metrics.py:132`, `:344` y `:361`); un turista, 403; y `GET /servicios/` sin
  ninguna clave de vistas.
- **La cobertura no baja** de 99,54 % **y los tests no bajan** de 1903.
- **Documentos:** **ADR-0044,** con su texto **literal** en el plan: qué decide (B1 a B5 y C1 a C14); su relación con
  ADR-0031 (punto 1: `por-paquete` sigue sin escribir) y con ADR-0043 (di si supera algún punto o solo le añade); lo que
  queda declarado (los visitantes distintos son el segundo número que muestra la industria y quedan como trabajo futuro; la
  cuenta se puede inflar; el histórico empieza cojo, porque las vistas cuentan desde el despliegue y las reservas desde
  siempre; depende de que el cliente avise y de que no avise por un admin; un admin sin sesión cuenta como público); y sus
  alternativas ("por persona"; "las dos"; "total de siempre"; una fila por vista; "detalle que cuenta"; "cuentan todas";
  "el backend descarta"; y "con freno"). Las líneas de `README.md:244-245` y `:336` y de `README.es.md:241-242` y `:333`.
  Y, como residual, el texto para `AGENTS.md` §3, que David lee y coloca la sesión Mentor.
- **Una sección corta "Lo que este ítem le pide al cliente":** la ruta del aviso, con sus códigos; que se envía una vez por
  cada apertura de la pantalla de un paquete, y no cada vez que la pantalla se redibuja; que no se envía con la sesión de
  un admin o de un superadmin; que no se espera su respuesta para mostrar el paquete, y un fallo suyo no se le muestra a
  nadie; y los campos nuevos de `por-paquete`, con el período que ya envía.
- **Residuales:** el límite de peticiones y los visitantes distintos, cada uno con fila en `B-FUTURO`; `GET
  /servicios/{id}`, sin fila mientras el cliente no lo pida; y lo que SQLite no ve, que cubre la ronda.

### F. Lo que hacen las fuentes de autoridad (buscado por la sesión Mentor el 29 dic, a pedido de David; para el ADR)
- **Muestran dos números, y la "vista" es siempre por apertura.** Etsy define sus "views" como el total de veces que se
  miraron los artículos y, aparte, sus "visits" como cuántas personas miraron (`https://help.etsy.com/hc/articles/115015774268`).
  Google Analytics 4 lleva "Views", un conteo de eventos sin quitar repetidos, y "Total users", los usuarios únicos
  (`https://support.google.com/analytics/answer/12253918`). Airbnb define su conversión sobre visitantes únicos
  (`https://www.airbnb.com/help/article/2714`). De Amazon ("page views" y "sessions") solo se hallaron guías de terceros.
- **El estándar del sector** (IAB y Media Rating Council, "Audience Reach Measurement Guidelines", versión 2.0, 2013:
  `https://www.iab.com/wp-content/uploads/2015/06/AudienceReachMeasurementGuidelines.pdf`) separa cookies, navegadores,
  dispositivos y usuarios únicos, y advierte que los tres primeros no son personas.
- **No hallado:** el glosario oficial de Amazon; otra plataforma de turismo; y ninguna fuente sobre una plataforma pequeña,
  de catálogo público y sin cookies. La sesión leyó los resultados de la búsqueda, no los documentos enteros.

### Fuera de este ítem
Los visitantes distintos y cualquier identificador de quien mira; el límite de peticiones; `GET /servicios/{id}`; la
"sesión opcional"; las vistas en el catálogo público; el calendario; `GET /reservas/por-estado`; las cuentas, el valor y la
tasa de BE-75; el texto de la política de datos; el barrido de BE-99; los gráficos; el cliente.
