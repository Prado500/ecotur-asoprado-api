# Verificación — BE-75: métricas con pagos y conteos por paquete

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md:133` (§A, fila BE-75; no remite a ningún tag del informe) y `:76` (BE-18, su primera parte); `docs/ERS.md:199-214` (HU-08) y `:239-266` (HU-10)
**Fecha:** 28 dic 2026

## Qué describe el ítem
Las métricas que BE-18 dejó fuera. (1) Ingresos por período, y cuántas reservas llegaron a pagarse y cuántas no. (2) Por paquete
y para un período: reservas iniciadas, confirmadas y valor total de las confirmadas (HU-08). (3) En el listado de paquetes del
admin, activos e inactivos: reservas pendientes, confirmadas y canceladas o vencidas de cada uno, y el total de paquetes activos (HU-10).
No existe ninguna respuesta con dinero sumado ni con una cuenta por paquete. De la proporción de pagadas existen los sumandos, no el resultado.

## Evidencia en el código
**(1) Ingresos y proporción.**
- `app/repositories/reservation_repository.py:589-616` — `count_by_status`, el único agregado de reservas de la plataforma: cuatro `count() FILTER`, sin suma. No hay ningún `func.sum` en `app/`.
- `app/schemas/reservation.py:252-269` — `ReservationCountsResponse`: cuatro enteros; ni total, ni proporción, ni dinero.
- `app/repositories/payment_repository.py:46`, `:62`, `:85` y `:108` — las cuatro lecturas de pagos son de una reserva, una referencia o una transacción. Ninguna filtra por fecha ni suma.
- `app/models/payment.py:93-99` — los datos ya se guardan: `status`, `amount`, `refund_due`, `settled_at`. `app/models/reservation.py:137` y `:140` — `total_amount` y `created_at`.

**(2) Por paquete y período.**
- `app/schemas/reservation.py:231-243` — `CreationPeriod` solo lleva `created_from` y `created_to`. No hay ningún `group_by` en `app/`.

**(3) Listado de paquetes del admin.**
- `app/schemas/service.py:160-181` — `ServiceListResponse` no lleva ninguna cuenta.
- `app/api/routers/service.py:51`, `:153` y `:169` — tres listados: los activos (el catálogo público), los inactivos y la papelera (los dos del admin). Ninguno junta activos e inactivos, ni da un total.
- `app/repositories/service_repository.py:31-68` — las tres consultas leen paquetes con sus imágenes y franjas; ninguna toca `reservations`.

**Medido** (copia `git archive` del `HEAD`, SQLite; tres reservas confirmadas y una pendiente, en tres paquetes):

| Petición, como admin | Respuesta |
|---|---|
| `GET /reservas/por-estado?service_id=1` | 200 y las cuentas de toda la plataforma: el parámetro se ignora sin aviso |
| `GET /reservas/por-paquete` | 422: hoy la toma `GET /reservas/{reservation_id}` |
| `GET /servicios/`, `/servicios/admin/inactivos`, `/servicios/admin/eliminados` | 200, sin ninguna clave de reservas |
| `GET /reservas/por-estado?created_to=9999-12-31` | `OverflowError` sin capturar, con el cliente de la suite (rincón 9) |

## Afirmaciones de la fila, contrastadas
| Afirmación | Resultado |
|---|---|
| `GET /reservas/por-estado` da las cuatro cuentas de toda la plataforma y solo admite fechas (`app/schemas/reservation.py:211-212`) | Cierta. Las líneas son hoy `:242-243` |
| El `grep` de `ReservationStatus.pending` da una línea, `app/services/reservation_service.py:133` | Era del 12 dic. Hoy da dos, las dos justificadas: `reservation_service.py:163` (el alta) y `payment_service.py:92` (decide junto con `live`, `:94`) |
| Lo que David quiere medir solo existe cuando hay pagos | Cierta, y ya los hay: la única escritura de `confirmed` es `confirm` (`reservation_repository.py:310-314`), que solo llama un pago aprobado (`payment_service.py:258`) |
| De la HU-10, el orden por día del servicio ya está | Cierta: `app/repositories/reservation_repository.py:236-237` |
| "Quien lea reservas decide con `_holds_its_date`" | Vigente. `_in_status` (`:150-166`) ya da los cuatro estados reales |

## Ficheros afectados (mapa completo)
Lo que el ítem toca, según dónde se ponga cada cosa (P5). Los marcados "si" dependen de esa decisión.

**`app/`**
- `app/repositories/reservation_repository.py` — los agregados por paquete y las sumas, junto a `_in_status` y `_created_within`.
- `app/repositories/payment_repository.py` — si los ingresos se leen de los pagos (P1, P2).
- `app/repositories/service_repository.py` — el total de activos y, si hay un listado nuevo, activos e inactivos juntos.
- `app/services/reservation_service.py` — `counts_by_status` (`:359`) y la conversión del período (`:48-77`), o un servicio nuevo que solo lea.
- `app/services/tourist_services_service.py` — `:129-152`, si las cuentas viajan en el listado de paquetes.
- `app/schemas/reservation.py` — `CreationPeriod` y los DTO de respuesta. `app/schemas/service.py` — si hay un DTO de paquete para el admin.
- `app/api/routers/reservation.py` y, si el listado cambia, `app/api/routers/service.py` — las rutas, con guard de admin.
- `app/api/dependencies.py:99-122` — si cambia el constructor de un servicio o nace otro. `ReservationService(` se construye en 3 sitios: `:116`, `tests/conftest.py:439` y `tests/test_reservation_service.py:62`.
- `app/main.py:47-79` — etiqueta en español, solo si hay un parámetro de nombre nuevo.
- `alembic/` — ninguna migración: todo se calcula con columnas que existen.

**`tests/`**
- `tests/test_reservation_counts.py`, `tests/test_services.py` y `tests/test_route_guards.py` — caen según la forma elegida (tabla de sondas).
- `tests/test_reservation_repository.py`, `tests/test_payment_repository.py`, `tests/test_service_repository.py` y `tests/test_query_parameter_limits.py` — donde van los casos nuevos.
- `tests/conftest.py` — no hay fábrica de pagos; `persist_package` fija el precio en 50 000 (`:374`), así que hoy no distingue sumas de paquetes distintos.

**Documentos** — `README.md:335` y `README.es.md:332`; un ADR nuevo si se fija qué es un ingreso (siguiente libre: 0043; ADR-0031, punto 7, remite a este ítem); `AGENTS.md` §3, que cambia un humano por PR.

## Rincones no mencionados por la fuente
1. **"Ingresos por período" tiene tres fechas posibles, y dan meses distintos.** `created_at` (cuándo se reservó), `settled_at` (cuándo la aplicación
   registró el pago) y `reservation_date` (cuándo se presta). Medido: una reserva creada el 30 nov a las 23:50 en Bogotá y pagada a
   las 00:10 del 1 dic cuenta en noviembre por creación; por pago sería diciembre. La reserva no guarda cuándo se confirmó, y `updated_at` no sirve:
   cambia con cualquier escritura (`app/models/reservation.py:141-143`).
2. **La tasa de conversión pide una sola base.** El ERS la define como confirmadas entre iniciadas, con corte mensual (`docs/ERS.md:208-209`), y dice que
   toda reserva creada cuenta como iniciada (`:140-141`). Si el numerador va por fecha de pago y el denominador por creación, no hablan de las mismas reservas.
3. **Esa tasa ya se puede calcular fuera:** `por-estado` con el primer y el último día del mes da `confirmed` y la suma de las cuatro. Lo que
   no se obtiene por ninguna vía directa es lo de cada paquete y el dinero.
4. **Hay dinero recibido que no es de una reserva confirmada.** Un pago `approved` con `refund_due` está cobrado y por devolver
   (ADR-0034; ADR-0036). Sumar todos los `approved` lo cuenta.
5. **Unir reservas con pagos multiplica las filas.** Medido, con una reserva que tiene un rechazo, un pago que confirmó y uno por devolver: las
   tres confirmadas suman 150 000; unidas a todos sus pagos, 250 000; unidas a los `approved`, 200 000; unidas a los `approved` sin
   `refund_due`, 150 000. Un índice único garantiza que de estos hay uno como máximo por reserva (`app/models/payment.py:74-80`).
6. **`ServiceListResponse` es también el catálogo público.** La usan `GET /servicios/`, sin sesión, y `GET /servicios/admin/inactivos`
   (`app/api/routers/service.py:51` y `:153`). Añadirle las cuentas las publica a cualquiera.
7. **Paquetes sin reservas y paquetes en la papelera.** El primero tiene que salir en cero: con un `LEFT JOIN`, `count(*)` da 1 y `count(reservations.id)` da 0
   (medido). El segundo puede tener reservas confirmadas: si se omite, la suma por paquete no cuadra con el total de la plataforma. La HU-10 pide "activos e inactivos" y no nombra la papelera.
8. **Nada escribe `cancelled` todavía.** Cuando existan BE-71 y BE-72, una reserva pagada y cancelada saldrá de `confirmed`: por estado, bajarán
   la conversión y el valor de un mes ya cerrado, y su pago seguirá `approved`.
9. **`created_to=9999-12-31` ya falla por HTTP** en `por-estado` (`app/services/reservation_service.py:76`). Una métrica que reutilice ese cálculo lo
   hereda. Es de BE-99, igual que la conversión duplicada en `app/services/audit_service.py:62-74`; no debe nacer una tercera.
10. **Lo que SQLite no comparte con PostgreSQL.** `date_trunc` no existe en SQLite (medido): agrupar por mes en SQL no se puede probar en la suite tal cual, y el
    corte es el mes de Colombia, no el de UTC. `SUM` sin filas da `NULL`, no cero (medido).
11. **Varias lecturas o una.** Una respuesta de una sola sentencia ve un solo instante. Si la lista de paquetes, sus cuentas y el total salen de
    sentencias distintas, pueden no cuadrar; `ReadSnapshot` (`app/repositories/read_snapshot.py`) existe para eso.
12. **"Los listados deben paginarse en el Backend"** (HU-10, `docs/ERS.md:261`): los de paquetes no se paginan. Es una de las frases que David revisa (`docs/CONTEXT.md:507`), no una falta nueva.
13. **De la HU-08 quedan fuera** las visualizaciones por paquete (BE-96) y los indicadores gráficos (cliente, FE-13).

## Patrones de detección (copiables)
Con Git Bash, desde la raíz. Entre paréntesis, lo que dan hoy.
```bash
# 1. Sumas en SQL (0; tras el arreglo debe haber)
grep -rnE "func\.sum" app --include=*.py
# 2. Agrupaciones en SQL (0; tras el arreglo debe haber, si se agrupa por paquete)
grep -rnE "\.group_by\(" app --include=*.py
# 3. Agregados de reservas (4 líneas: router, repositorio y dos del servicio)
grep -rnE "counts?_by_status" app --include=*.py
# 4. Cuentas en el DTO del catálogo público (0; debe seguir en 0)
sed -n '/^class ServiceListResponse/,/^class ServiceDetailResponse/p' app/schemas/service.py | grep -cE "^    (pending|confirmed|cancelled|expired|reservations?_?[a-z]*):"
# 5. Lectores del estado por la columna (2, justificadas: payment_service.py:92 y reservation_service.py:163; no debe aparecer otro)
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v reservation_repository.py
# 6. Conversión de días de Colombia a instantes (4 líneas, en 2 archivos; no debe aparecer un tercero)
grep -rnE "def _(midnight_in_colombia|creation_bounds|day_bounds)" app --include=*.py
# 7. Lecturas en un solo instante (2, las dos del detalle; una más si la respuesta usa varias lecturas)
grep -rn "snapshot.begin()" app --include=*.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `f011d2f` (refrescada con `git fetch origin`; `git merge-base HEAD origin/develop` coincide, y es también el `HEAD`).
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
- pytest: `1871 passed, 123 warnings in 86.25s (0:01:26)`; 0 failed.
- Cobertura total: 99.53% (`TOTAL 2207 8 340 4 99.53%`).
- ruff: `138 files already formatted`; `All checks passed!`.
- mypy: `Success: no issues found in 133 source files`.
- import-linter: `Contracts: 4 kept, 0 broken.` (las cuatro, KEPT).

## Lo que rompe cada cambio, medido
Copias desechables del `HEAD`, con los tests sin tocar y la suite completa en SQLite. No son una propuesta de diseño.

| Sonda | Fallan | Dónde |
|---|---|---|
| S1. Tres cuentas en `ServiceListResponse` | 6 | `tests/test_services.py::test_public_catalog_returns_stored_package_verbatim`, sus seis casos: el catálogo público cambia |
| S2. Una ruta nueva `GET /reservas/por-paquete`, declarada antes de `/{reservation_id}` | 1 | `tests/test_route_guards.py`: el inventario |
| S3. Un campo más en `ReservationCountsResponse` | 4 | `tests/test_reservation_counts.py`: los casos que fijan las claves exactas |
| S4. `service_id` en `CreationPeriod` | 1 | `tests/test_reservation_counts.py`: el del contrato OpenAPI |

## Preguntas abiertas para David
Ninguna está decidida.
- **P1. ¿Qué es un ingreso?** ¿El valor de las reservas confirmadas (lo que pide la HU-08), o el dinero que entró, que incluye lo que está por devolver (rincón 4)? ¿Se muestra aparte lo que está por devolver?
- **P2. ¿Por qué fecha se corta el período?** La de la reserva, la del pago o la del servicio (rincones 1 y 2). Es la que más cambia los números.
- **P3. ¿El backend da la proporción ya calculada, o solo los dos números?** Y si es por mes, ¿una petición por mes o una serie? Hay que decir qué responde un mes sin reservas.
- **P4. ¿Salen los paquetes en la papelera?** (rincón 7), en las métricas y en el listado.
- **P5. ¿Dónde van las cuentas del listado?** ¿Una ruta de admin con activos e inactivos juntos, o una aparte que dé solo las cuentas por id de paquete? ¿Canceladas y vencidas, juntas como en el ERS o separadas como en `por-estado`?
- **P6. ¿Tienen que cuadrar entre sí en un solo instante?** Solo aplica si la respuesta se arma con varias lecturas (rincón 11).

## Conclusión para el planificador
- **Resolver:** los ingresos y la proporción, las métricas por paquete y período, y las cuentas del listado del admin con el total de activos. P1, P2 y P5 se deciden antes: fijan las consultas y las rutas.
- **Reutilizar:** `_in_status` para el estado real, `_created_within` y `_creation_bounds` para el período. Las cuentas por paquete tienen que sumar lo que da `por-estado`.
- **El dinero** no se suma uniendo reservas con todos sus pagos: el pago que confirmó es `approved` y sin `refund_due`. Una reserva `confirmed` sin filas de pago, como las que siembra la suite, tiene que tener una respuesta definida.
- **No tocar:** `ServiceListResponse` ni el catálogo público, las cuatro claves de `por-estado` si no se decide, las cancelaciones (BE-71, BE-72), las visualizaciones (BE-96) ni el barrido de entradas (BE-99).
- **Solo leen:** ninguna métrica vence ni escribe nada (ADR-0031, punto 1). Guard de admin, sin datos de turistas. Sin migración ni índices nuevos (ADR-0031, punto 11).
- **Riesgos:** el orden de las rutas bajo `/reservas/`; el mes de Colombia; y las sumas y `FILTER` por grupo, que piden una ronda contra PostgreSQL.

## Adenda — decisiones de David y calibre del plan (28 dic 2026; escrita por la sesión Mentor a las 15:46)

Rige sobre "Preguntas abiertas para David" y sobre la "Conclusión para el planificador" donde digan cosas distintas:
**P1 a P6 quedan decididas aquí.** Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la
sección A transcribe lo ya decidido. El texto literal de cada mensaje de David está en `docs/bitacora/2026-12-28.md`.

Contraste de la sesión Mentor contra el código de `f011d2f` (de lectura; no repitió la compuerta, los siete patrones, la
tabla de peticiones ni las sondas S1 a S4): coinciden `docs/ERS.md:140-141`, `:208-211` y `:251-253`;
`app/schemas/reservation.py:231-243` y `:252-269`; `app/schemas/service.py:160-181`; `app/models/reservation.py:137` y
`:140-143`; `app/models/payment.py:74-80` y `:93-99`; `app/services/reservation_service.py:48-77` y `:359`;
`app/repositories/reservation_repository.py:589` y `:607-610`; `app/api/routers/service.py:51`, `:153` y `:169`; y
`app/api/routers/reservation.py:221-245`. `func.sum` y `.group_by(` dan cero líneas en `app/`, y nada en `app/` escribe
`cancelled`.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **El ítem:** las métricas que `GET /reservas/por-estado` dejó fuera: por paquete y para un período, cuántas reservas se
   iniciaron, cuántas se confirmaron y el valor total de las confirmadas (HU-08, `docs/ERS.md:208-211`); y, para el panel
   del admin, las cuentas de reservas de cada paquete, activo o inactivo, y el total de paquetes activos (HU-10,
   `docs/ERS.md:251-253`). **El ERS es la vara** (David, 24 dic, 08:51).
2. **Toda reserva creada cuenta como iniciada** (`docs/ERS.md:140-141`).
3. **Ninguna consulta de reservas escribe, y todas cuentan el estado real,** que decide el repositorio (ADR-0031, puntos 1
   y 2): una `pending` cuyo plazo terminó cuenta como `expired`. La condición es la de `_in_status`.
4. **La forma de una consulta es de su DTO de parámetros: 422** (ADR-0031, punto 9); un período invertido, también.
5. **El rol lo decide el guard del router** (ADR-0012), aquí el de admin, y **toda ruta nueva entra en el inventario** de
   `tests/test_route_guards.py` (ADR-0012, punto 4).
6. **El router arma la respuesta;** el servicio devuelve un dato del dominio (ADR-0024).
7. **Sin migración y sin índices nuevos** (ADR-0031, punto 11).
8. **Se quedan fuera:** las visualizaciones por paquete (BE-96); el barrido de las entradas que un DTO admite y fallan más
   adentro, con `created_to=9999-12-31` y la conversión del día de Colombia que ya está dos veces (BE-99): **no nace una
   tercera;** las cancelaciones (BE-71 y BE-72); y el listado de los pagos por devolver (BE-77).
9. **El cliente lo lleva otra sesión,** en su repositorio; este ítem dice qué le pide.

### B. Decidido por David el 28 dic (de 15:28 a 15:42)
Una decisión a la vez, cada una con su caso y sus opciones con nombre delante.
1. **Una reserva cuenta en el mes en que se creó, y su valor es el de la reserva (P1 y P2): "por reserva".** Literal
   (15:28): "ok, por reserva. ahora, siguiente desicion". Toda cuenta y toda suma de un período se cortan por el día de
   creación de la reserva, un día de Colombia: el mismo período que ya recibe `por-estado`. El valor de las confirmadas es
   la suma de `total_amount` de las reservas cuyo estado real es `confirmed`; **no se lee de los pagos.** La opción que no
   eligió, "por caja": el dinero cuenta en el mes en que entró (`settled_at`). Lo que se pierde, y el ADR lo declara:
   cuánto dinero entró en un mes calendario; y que el número de un mes puede cambiar después de cerrado (un pago del día 1
   sobre una reserva del 30; y las cancelaciones, cuando existan, rincón 8).
2. **Salen también los paquetes de la papelera, con una marca (P4): "con papelera".** Literal (15:29): "con papelera,
   siguiente". Una fila por cada paquete, activo, inactivo o en la papelera, y la del que está en la papelera dice desde
   cuándo. La opción que no eligió, "sin papelera": la suma de los paquetes dejaría de coincidir con la de la plataforma
   (rincón 7). El total de paquetes activos cuenta solo los activos, en las dos.
3. **Un período por petición, y la tasa de conversión la calcula el backend (P3).** Literal (15:36): "ok, entonce snumeros
   por periodo, que sigue_"; y (15:38): "ok, pero entonces, numeros por periodo, pero la formula solo existe en el backend,
   y el cliente la recibe para usarla tal y como sale del backend." No hay serie por mes ni se agrupa por mes en SQL: el
   corte mensual del ERS se cumple pidiendo un mes (rincón 10). **En una parte, contra la recomendación de la sesión
   Mentor,** que era que la división la hiciera el cliente: la fórmula vive solo en el backend, y el cliente pinta lo que
   recibe. David preguntó antes (15:33) qué hacen las fuentes de autoridad; la respuesta está en la bitácora.
4. **El panel de paquetes y las métricas salen de una misma respuesta (P5 y P6): "una sola respuesta".** Literal (15:41):
   "ok, va una sola respuesta". Una ruta nueva, de admin: sin período responde lo del panel (HU-10), y con período, las
   métricas (HU-08). La opción que no eligió, "dos respuestas": dos rutas para los mismos números, que pueden no coincidir
   si un pago entra entre una petición y la otra.
5. **El calibre** (sección D). Literal (15:42): "si, de acuerdfo".

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De B3: **la respuesta trae también los totales de la plataforma, con su tasa,** porque las tasas no se promedian: si
   solo viniera la de cada paquete, la pantalla tendría que dividir. **Y el total de paquetes activos, como número.** Dicho
   a David (15:38), que no lo objetó.
2. De A2 y B1: **las iniciadas de un período son todas las reservas creadas en él,** con cualquier estado real: la suma de
   las cuatro cuentas. **La tasa es confirmadas entre iniciadas, del mismo período.** Está entre 0 y 1.
3. De B3: **sin iniciadas, la tasa viene `null`,** no cero: un 0 diría que hubo reservas y nadie pagó.
4. De B3: **el redondeo lo fija el backend.** Propuesta de la sesión Mentor, dicha a David (15:38): una fracción de 0 a 1
   con cuatro decimales (4 de 12 es `0.3333`). Di la regla de redondeo y cómo viaja en el JSON. **La división se hace en
   Python, no en SQL,** para que la pruebe la suite.
5. De A3: **las cuentas son las cuatro de `por-estado`** (`pending`, `confirmed`, `cancelled`, `expired`), separadas; el
   cliente suma las dos últimas para el "canceladas o liberadas" del ERS (`docs/ERS.md:252`).
6. De B4, y de la decisión de David del 28 dic sobre el detalle (ADR-0042, punto 10): **los números de una respuesta son de
   un solo instante.** Si salen de una sola sentencia, ya lo son, y no hace falta nada más. Si necesitas una segunda
   lectura, `ReadSnapshot.begin()` va antes de la primera (`app/repositories/read_snapshot.py`). Di cuál de las dos es.
7. De B4: **cada fila lleva lo que la HU-10 pide del paquete** (el id, el nombre, el precio, el número de personas, si está
   activo y la marca de la papelera), sus cuatro cuentas, sus iniciadas, el valor de sus confirmadas y su tasa. No lleva
   imágenes ni franjas. **`ServiceListResponse` y los tres listados de paquetes no se tocan** (rincón 6, sonda S1).
8. De B2: **un paquete sin reservas sale con sus cuentas en cero** y el valor en cero, no en `null` (rincones 7 y 10).
   **La suma de las filas es lo que responde `por-estado` para el mismo período:** un test lo fija.
9. De B1: **el valor no se multiplica con los pagos** (rincón 5): una reserva `confirmed` sin ninguna fila de pago, como
   las que siembra la suite, cuenta y suma igual que una pagada.
10. **`GET /reservas/por-estado` no cambia** (sondas S3 y S4).
11. **Sin página** (rincón 12; es una de las frases del ERS que David revisa). Di el orden de las filas.
12. Del medido de la verificación: si la ruta vive bajo `/reservas/`, **se declara antes de `/{reservation_id}`.** El
    nombre y el router son tuyos: di por qué ahí.
13. De A3: **un solo "ahora" para toda la respuesta.**
14. **Ningún dato personal** en la respuesta.
15. `ReservationService(` se construye en tres sitios (`app/api/dependencies.py:116`, `tests/conftest.py:439` y
    `tests/test_reservation_service.py:62`): si tu diseño le añade un argumento, o nace un servicio, dilo en el resumen.
16. Todo es aditivo. **Di si algún commit lleva `!`** (ADR-0025) y por qué.

### D. Calibre: el método del chico, con una ronda al final (reglas de David del 17 y del 24 dic; aceptado por David a las 15:42)
Una ruta nueva de solo lectura. Sin migración, sin escribir dinero y sin concurrencia. Para el planificador:
- **Las fases justas,** de 5 archivos como mucho; se esperan tres o cuatro: la consulta; el servicio, los DTO y la ruta; y
  los documentos. Sin parches dictados ni Anexos, sin mediciones en copia, sin mutantes y sin lista de propuestas: lo que
  David deba decidir va en una línea del "Resumen para aprobación", con un ejemplo de la respuesta.
- **Los nombres son tuyos** (la ruta, los parámetros, los DTO, los métodos).
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. La ronda es de solo lectura (`GET`),
  contra su PostgreSQL local; el guion lo escribe la sesión Mentor, y David lo corre con un comando. El plan dice qué
  tiene que mostrar: que las filas suman lo que responde `por-estado`, sin período y con uno; que el valor de cada paquete
  es la suma de `total_amount` de sus confirmadas, calculada aparte; que un paquete sin reservas sale en ceros; que uno
  inactivo y uno en la papelera salen con lo suyo; que una `pending` vencida cuenta como `expired`; los extremos del
  período, en días de Colombia; y la tasa de cada fila y la del total, contra la cuenta hecha aparte. Su constancia
  (`ronda-postgres.md`) se escribe en esa parada, antes de la fase de documentos.
- **Tests RED primero,** por caso. Un paquete sin reservas: ceros y tasa `null`. Un paquete con una reserva en cada estado
  real, con una `pending` viva y una vencida. El valor, con paquetes de precios distintos (`persist_package` fija el
  precio en 50 000, `tests/conftest.py:374`). Una `confirmed` sembrada sin fila de pago; y una reserva con un rechazo, el
  pago que confirmó y uno por devolver, que suma una sola vez. El período: cada extremo solo y los dos, el invertido (422)
  y una reserva a cada lado de la medianoche de Bogotá. Un paquete inactivo y uno en la papelera, con su marca, y el total
  de activos, que no los cuenta. Los totales, iguales a la suma de las filas y a `por-estado`. La tasa: 4 de 12, 1 de 1,
  sin iniciadas, y un caso en el borde del redondeo. Un turista, 403; sin token, 401; y la ruta, en el inventario, sin que
  la tome `/{reservation_id}`. Que la consulta no escribe (ni fila de auditoría ni cambio de estado). Y que
  `GET /servicios/` y los otros dos listados responden lo de hoy.
- **La cobertura no baja** de 99,53 % **y los tests no bajan** de 1871.
- **Documentos:** **ADR-0043,** con su texto **literal** en el plan: qué decide (B1 a B4 y C1 a C5), si supera algún punto
  de otro ADR (ADR-0031, punto 7, remite a este ítem), lo que queda declarado (no dice cuánto dinero entró en un mes; el
  número de un mes puede cambiar después; van sin página) y sus alternativas ("por caja"; "sin papelera"; una serie por
  mes; la división en el cliente, que era la recomendación de la sesión Mentor; "dos respuestas"; y las cuentas dentro de
  `ServiceListResponse`). Las líneas de `README.md:335` y `README.es.md:332`. Y, como residual, el texto para la viñeta
  "Consultas de reservas" de `AGENTS.md` §3, que David lee y coloca la sesión Mentor.
- **Una sección corta "Lo que este ítem le pide al cliente":** la ruta, con sus parámetros, sus campos y sus códigos; que
  la tasa llega calculada y no se vuelve a calcular; que `null` se muestra como "sin reservas"; que un mes se pide con su
  primer y su último día; cómo se lee la marca de la papelera; y qué suma el cliente para "canceladas o liberadas".
- **Residuales:** los ingresos por fecha de pago y una serie por mes, sin fila mientras nadie los pida;
  `created_to=9999-12-31` `(backlog BE-99)`; el listado de los pagos por devolver `(backlog BE-77)`; y lo que SQLite no
  ve, que cubre la ronda.

### Fuera de este ítem
Las visualizaciones por paquete; los gráficos; cancelar una reserva o devolver un pago; cuánto dinero entró por fecha de
pago; una serie por mes; `GET /reservas/por-estado`, `ServiceListResponse` y los tres listados de paquetes; índices nuevos;
el cliente.
