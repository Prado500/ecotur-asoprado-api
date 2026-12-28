# PLAN — BE-75: Dar en una respuesta las reservas, el valor y la tasa de conversión de cada paquete

> Fuente: `docs/deuda/BE-75/verificacion.md` (confirmada; **rige su adenda del 28 dic**, secciones A a D).
> Base: `267feea`, rama `item/be-75` (el código es el de `f011d2f`, la línea base).
> **Estado: aprobado por David el 28 dic 2026 (16:23), con la enmienda E1** (al final); con su aprobación David acepta ADR-0043. **Las tres fases, en PASS; E2 cierra el ítem.**
> Qué fases están ejecutadas lo dice `progress.json`.
> Calibre chico (adenda, D): el plan sale de leer el código; no se corrió nada de él.

## Donde la adenda y el código no coinciden

**En nada que cambie una decisión:** C1 a C16 se sostienen al leer el código. Tres precisiones que la adenda no dice:

1. **El período va en la unión con las reservas, no en el `WHERE` (C8).** En el `WHERE`, un paquete sin reservas en ese período
   desaparece de la respuesta, en lugar de salir en ceros.
2. **El cero del valor se pone en Python (C8).** Con un `coalesce(…, 0)` en SQL, PostgreSQL daría `"0"` y SQLite `"0.00"`, y la suite
   no lo vería. Leído en los tipos de SQLAlchemy, no medido; lo comprueba la ronda.
3. **`created_to=9999-12-31` también fallará en la ruta nueva (A8),** porque reutiliza la conversión de días que ya existe. Es una
   ruta más para `(backlog BE-99)`, no un defecto nuevo.

## Resumen para aprobación

Un admin podrá pedir, en una sola respuesta, todos los paquetes (activos, inactivos y en la papelera) con sus reservas por estado, el
valor de las confirmadas y su tasa de conversión, más los totales de la plataforma y cuántos paquetes hay activos. Sin período es el
panel de la HU-10; con período, las métricas de la HU-08. **Tres fases, 11 archivos, sin migración. Una parada tuya: después de la
fase B,** contra tu PostgreSQL. **Riesgo principal:** que un número salga mal sin que nada falle. Por eso los tests y la ronda comparan
las filas con `por-estado` y con sumas hechas aparte. **No se toca** `por-estado`, los tres listados de paquetes ni los pagos.

`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`, con dos paquetes inventados:

```json
{
  "active_packages": 1,
  "totals": {"pending": 1, "confirmed": 4, "cancelled": 0, "expired": 7,
             "initiated": 12, "confirmed_amount": "340000.00", "conversion_rate": 0.3333},
  "packages": [
    {"id": 1, "name": "Cabalgata Por La Ribera", "base_price": "85000.00", "party_size": 4, "is_available": true, "deleted_at": null,
     "reservations": {"pending": 1, "confirmed": 4, "cancelled": 0, "expired": 7,
                      "initiated": 12, "confirmed_amount": "340000.00", "conversion_rate": 0.3333}},
    {"id": 2, "name": "Taller De Metalmecánica", "base_price": "60000.00", "party_size": 6, "is_available": false,
     "deleted_at": "2026-12-20T15:00:00Z",
     "reservations": {"pending": 0, "confirmed": 0, "cancelled": 0, "expired": 0,
                      "initiated": 0, "confirmed_amount": "0.00", "conversion_rate": null}}
  ]
}
```

- **Un solo instante (C6):** sale de una sola sentencia, así que no usa `ReadSnapshot`. Los totales y los activos se suman en Python
  sobre esas mismas filas.
- **La tasa (C4):** cuatro decimales, y la mitad exacta sube (1 de 32 es 0,03125 y sale `0.0313`). Viaja como número de JSON; el dinero,
  como texto con dos decimales, igual que en el resto de la API.
- **El orden (C11):** por `id` del paquete, ascendente. No cambia con el período, y vienen todas las filas: el cliente reordena si quiere.
- **La ruta (C12):** en el router de reservas, junto a `por-estado`: cuenta reservas, con el mismo período, el mismo servicio y el mismo
  repositorio. El router de paquetes trae el catálogo público y un servicio que pide el almacenamiento de Azure.
- **Servicios (C15):** ningún constructor cambia y no nace ningún servicio; `ReservationService` gana un método.
- **Commits (C16):** ninguno lleva `!`. Hoy `/reservas/por-paquete` responde 422, porque la toma `/{reservation_id}`; nadie la usa.

**Lo que decides al aprobar:** C1 a C16 de la adenda, las líneas de arriba y el texto de ADR-0043.

## Objetivo y decisiones bloqueadas

Que el backend dé los números que piden la HU-08 (`docs/ERS.md:208-211`) y la HU-10 (`:251-253`), salvo las visualizaciones (BE-96).

1. Una reserva cuenta en el período en que se creó, en días de Colombia, y su valor es su `total_amount`; no se leen los pagos (B1).
2. Sale una fila por cada paquete, también los de la papelera, con `deleted_at` (B2). Un paquete sin reservas sale en ceros (C8).
3. Las cuatro cuentas son las del estado real, con `_in_status` (A3, C5). Las iniciadas son su suma (C2).
4. La tasa es confirmadas entre iniciadas, se calcula en Python en un solo sitio y es `null` sin iniciadas (B3, C2 a C4).
5. Una ruta, una sentencia y un solo "ahora" (B4, C6, C13). No escribe nada y no lleva datos personales (A3, C14).

## Análisis del redactor

- **Orden.** A crea la consulta, que nadie usa todavía. B necesita A y publica la ruta. C describe lo que quedó.
- **La consulta** parte de los paquetes, con una unión externa a sus reservas y agrupada por el `id` del paquete. Un `FILTER` sobre
  una fila sin reserva no cuenta, así que las cuentas dan 0; la suma da `NULL`, y el repositorio la cambia por `Decimal("0.00")`.
- **Un solo `_figures` arma las cifras** de cada fila y las del total: la fórmula de la tasa se escribe una vez.
- **La respuesta anida `reservations`** en vez de repetir siete campos: es el mismo objeto que `totals`, con un solo DTO.
- **Tests que congelan algo:** solo cae el inventario de `tests/test_route_guards.py` (sonda S2), que gana la ruta. `CreationPeriod` se
  reutiliza sin campos nuevos, y `ReservationCountsResponse` no cambia: los de `por-estado` siguen igual (sondas S3 y S4).

## Regla de alcance

**Sí:** lo que nombran las tres fases. **No:** lo que la adenda deja fuera ("Fuera de este ítem"); `app/models/`, `app/api/dependencies.py`,
`app/main.py`, `app/schemas/service.py`; `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md` y `docs/ERS.md`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

### Fase A — La consulta por paquete (la más pequeña de código)
- **Parada de David: no**
- **Archivos (3):** `app/repositories/reservation_repository.py`, `tests/conftest.py`, `tests/test_reservation_repository.py`
- **Cambios exactos:**
  - `PackageReservations(NamedTuple)`: `id`, `name`, `base_price`, `party_size`, `is_available`, `deleted_at`, `counts`
    (`ReservationCounts`) y `confirmed_amount` (`Decimal`).
  - `ReservationRepository.count_by_package(now, *, created_since, created_before) -> list[PackageReservations]`: una sentencia, como dice
    el análisis, con `_in_status` y con `_created_within` en la condición de la unión. Por `TouristService.id` ascendente.
  - `persist_package` gana `base_price`, opcional; sin él, los 50 000 de hoy.
- **Tests (RED primero),** en el repositorio:
  - Un paquete con una reserva en cada estado real, una `pending` viva y una vencida: la vencida cuenta como `expired`.
  - Dos paquetes de precios distintos: cada uno suma lo suyo, y solo las confirmadas.
  - Un paquete sin reservas: ceros, y el valor es `0.00` también como texto. Con un período en el que no tiene ninguna, sigue saliendo.
  - Un paquete inactivo y uno en la papelera, con su `deleted_at`. El orden por `id`. Sin paquetes, lista vacía.
  - Una `confirmed` sin fila de pago; y una con un rechazo, el pago que confirmó y uno por devolver: cada una suma una vez.
- **Criterio de aceptación:** los casos fallaron antes y pasan después; `count_by_package` ejecuta una sola sentencia y no menciona los
  pagos; ninguna respuesta de la API cambia; compuerta en verde.
- **Fuera de alcance de esta fase:** la tasa, los totales, el total de activos y la ruta (B).
- **Commit:** `feat(reservations): count the reservations of each package in one query`
  ```text
  The admin panel and the metrics need numbers by package (BE-75, HU-08
  and HU-10), and nothing in the app grouped or added reservations.

  - reservation_repository: count_by_package starts from the packages, so
    one with no reservation comes with zeros. It uses the conditions of
    the count by status, so both agree, and adds the price frozen in each
    reservation and never its payments, which can be several.
  - conftest: persist_package takes a price, to tell the sums apart.

  Nothing uses the query yet.
  ```

### Fase B — Los totales, la tasa y la ruta
- **Parada de David: sí** (qué muestra la ronda, abajo)
- **Archivos (5):** `app/services/reservation_service.py`, `app/schemas/reservation.py`, `app/api/routers/reservation.py`,
  `tests/test_route_guards.py`, `tests/test_package_metrics.py` (nuevo)
- **Cambios exactos:**
  - Servicio: `ReservationFigures` (`counts`, `initiated`, `confirmed_amount`, `conversion_rate`), `PackageMetrics` (el paquete y sus
    cifras) y `PlatformMetrics` (`active_packages`, `totals`, `packages`), los tres `NamedTuple`. `_figures(counts, confirmed_amount)`
    divide con `Decimal`, redondea a cuatro decimales con `ROUND_HALF_UP` y da un `float`, o `None` sin iniciadas.
  - `ReservationService.metrics_by_package(created_from, created_to) -> PlatformMetrics`: `_creation_bounds`, un solo `utc_now()`, la
    consulta de A y los totales, sumados sobre sus filas. Activo es `is_available` y sin `deleted_at`, como en el catálogo.
  - DTO de salida, con los campos del ejemplo del resumen: `ReservationFiguresResponse`, que extiende `ReservationCountsResponse`;
    `PackageMetricsResponse`; y `PlatformMetricsResponse`. El docstring de `CreationPeriod` dice que sirve a las dos rutas.
  - `GET /por-paquete`, con el guard de admin y `CreationPeriod`, declarada después de `/por-estado` y antes de `/{reservation_id}`. El
    comentario de esa última ruta (`:247`) nombra también la nueva. En el inventario, `"admin"`.
- **Tests (RED primero),** por la ruta:
  - La respuesta completa, con sus claves exactas, como admin y como superadmin; el inventario da 401 sin token y 403 a un turista.
  - Los totales son la suma de las filas y lo que responde `por-estado`, sin período y con uno. `active_packages` no cuenta el inactivo ni
    el de la papelera, y no cambia con el período.
  - La tasa: 4 de 12 es `0.3333`; 1 de 1, `1`; 1 de 32, `0.0313`; con iniciadas y ninguna confirmada, `0`; sin iniciadas, `null`, en la
    fila y en el total. La del total sale de los totales y no del promedio: 1 de 1 y 0 de 3 dan `0.25`.
  - El período: cada extremo solo y los dos; una reserva a cada lado de la medianoche de Bogotá (04:59 y 05:00 UTC); el invertido y una
    fecha que no lo es, 422.
  - Sin ningún paquete: `packages` vacía, ceros y `null`.
  - No escribe: una `pending` vencida sigue `pending` en su columna, y no hay filas de auditoría.
  - Las claves exactas de `GET /servicios/`, `/servicios/admin/inactivos` y `/servicios/admin/eliminados`. Este nace en verde: es una guarda.
- **Criterio de aceptación:** los demás casos fallaron antes y pasan después; ningún otro test existente cambia; 1871 tests o más y 99,53 %
  o más; compuerta en verde; y la ronda de David muestra lo de abajo.
- **Fuera de alcance de esta fase:** `por-estado`, los listados de paquetes y los documentos (C).
- **Commit:** `feat(reservations): serve the metrics of the reservations by package`
  ```text
  HU-08 asks for the reservations started and confirmed of each package,
  their value and the conversion rate; HU-10, for the counts of every
  package and how many are active. One admin route gives both, with an
  optional period (BE-75, ADR-0043).

  - reservation_service: metrics_by_package adds the totals over the rows
    of a single query, so they always match. The rate has one formula, in
    Python: confirmed over initiated, four decimals, and null when nothing
    was initiated.
  - schemas/reservation: the same figures for each package and the totals.
  - routers/reservation: GET /reservas/por-paquete goes before the detail
    route, which would take its requests.

  GET /reservas/por-estado and the package listings do not change.
  ```

### Fase C — El ADR y los README
- **Parada de David: no**
- **Archivos (3):** `docs/adr/0043-las-metricas-cuentan-cada-reserva-en-el-periodo-en-que-se-creo.md` (nuevo), `README.md`, `README.es.md`
- **Cambios exactos:** los textos literales de abajo. Empieza con `docs/deuda/BE-75/ronda-postgres.md` ya en el repositorio.
- **Tests:** ninguno; son documentos. La comprobación es la "Verificación final", entera.
- **Criterio de aceptación:** los textos coinciden con los de este plan, y la verificación final da lo que dice.
- **Fuera de alcance de esta fase:** el código y los documentos de la "Regla de alcance"; `AGENTS.md` va como residual.
- **Commit:** `docs(reservations): record the metrics by package in ADR-0043`
  ```text
  The ADR says what the numbers mean, so nobody reads them as something
  else: a reservation counts in the period it was created, its value is
  its frozen price, and the rate is computed only in the backend. It also
  says what they do not tell: how much money came in during a month.

  Both READMEs list the route.
  ```

## Lo que tiene que mostrar la ronda (después de la auditoría de B y antes de C)

Solo `GET` y `SELECT`, contra el PostgreSQL local de David. El guion lo escribe la sesión Mentor, y lo esperado se calcula aparte, sobre
las tablas. **Cualquier diferencia la detiene.**

1. Las filas suman lo que responde `por-estado`, sin período y con uno. Hay una fila por cada paquete de la tabla, por `id`.
2. El valor de cada paquete es la suma de `total_amount` de sus confirmadas, calculada aparte, con dos decimales también en cero.
3. Un paquete sin reservas sale en ceros y con la tasa `null`; también con un período en el que no tiene ninguna.
4. Un paquete inactivo y uno en la papelera salen con lo suyo, y `active_packages` es el número de paquetes de `GET /servicios/`.
5. Una `pending` vencida cuenta como `expired`.
6. Los extremos del período, en días de Colombia: cada uno solo y los dos.
7. La tasa de cada fila y la del total, contra la cuenta hecha aparte.

Si la base no tiene alguno de esos casos, el guion lo dice y no lo da por visto. La constancia, `ronda-postgres.md`, se escribe y se
commitea en esta parada: con el árbol sucio, el ejecutor de C se detiene.

## Texto de ADR-0043

Literal, con un solo hueco: `{fecha}` es el día en que David aprueba el plan, el que diga su cabecera.

```markdown
# ADR-0043 — Las métricas cuentan cada reserva en el período en que se creó, y la tasa la calcula el backend

- **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-75)
- **Propuesta:** Claude, `plan-redactor` (28 dic 2026), sobre las decisiones de David del 28 dic (la adenda de la
  verificación de BE-75)
- **Ubicación en el repo:** `docs/adr/0043-las-metricas-cuentan-cada-reserva-en-el-periodo-en-que-se-creo.md`
- **Origen:** backlog BE-75; HU-08 y HU-10 (`docs/ERS.md`). Relación: ADR-0012 (el guard decide el rol), ADR-0024 (el
  router arma la respuesta), ADR-0026 (borrar un paquete nunca borra sus reservas), ADR-0031 (el estado real y los días de
  Colombia), ADR-0034 y ADR-0036 (una reserva puede tener varios pagos) y ADR-0042 (un solo instante). No supera ningún
  punto de otro ADR: ADR-0031, punto 7, dejó para BE-75 "los ingresos y la proporción de pagadas", y aquí se definen.

## Contexto

`GET /reservas/por-estado` daba cuatro cuentas de toda la plataforma, sin dinero y sin decir nada de cada paquete. La HU-08
pide, por paquete y para un período, las reservas iniciadas, las confirmadas y su valor, y la tasa de conversión del
portafolio; la HU-10, las cuentas de reservas de cada paquete, activo o inactivo, y el total de activos. "Ingresos de un mes"
tenía tres fechas posibles (cuándo se reservó, cuándo se pagó, cuándo se presta el servicio), y cada una da un número
distinto. Además, una reserva puede tener varias filas de pago, y sumarlas cuenta su valor más de una vez.

## Decisión

1. **Una reserva cuenta en el período en que se creó,** en días de Colombia con los dos extremos incluidos: el mismo período
   de `por-estado`. Rige para las cuentas, el valor y la tasa.
2. **El valor es la suma de `total_amount` de las reservas cuyo estado real es `confirmed`.** No se lee de los pagos: una
   reserva confirmada suma una vez, tenga las filas de pago que tenga.
3. **Hay una fila por cada paquete: activo, inactivo o en la papelera.** La del que está en la papelera lleva `deleted_at`,
   desde cuándo. Un paquete sin reservas sale en ceros. Las filas suman lo que responde `por-estado` para el mismo período.
4. **Las cuentas son las cuatro del estado real** (`pending`, `confirmed`, `cancelled`, `expired`), y `initiated` es su suma:
   toda reserva creada cuenta como iniciada.
5. **La tasa de conversión la calcula solo el backend:** confirmadas entre iniciadas del mismo período, de 0 a 1, con cuatro
   decimales, y la mitad exacta sube. Va como número. Sin iniciadas es `null`, no cero: un cero diría que hubo reservas y
   nadie pagó.
6. **Una sola respuesta sirve al panel y a las métricas:** `GET /reservas/por-paquete`, para un admin o un superadmin. Sin
   período cuenta todas las reservas; con `created_from` o `created_to`, las de ese período. Lleva las filas, los totales de
   la plataforma con su propia tasa, porque las tasas no se promedian, y cuántos paquetes hay activos.
7. **Sale de una sola sentencia,** así que todos sus números son del mismo instante, y los totales se suman sobre sus filas.
8. **Un período por petición.** Un mes se pide con su primer y su último día.

## Consecuencias

- **No dice cuánto dinero entró en un mes.** Una reserva del 30 de noviembre pagada el 1 de diciembre es valor de noviembre. Un
  pago recibido y por devolver no se cuenta en ningún mes.
- **El número de un mes puede cambiar después de cerrado:** por un pago que llega el mes siguiente y, cuando existan las
  cancelaciones, por una reserva pagada que se cancela.
- **El período corta las reservas, no los paquetes.** El nombre, el precio, el estado y el total de activos son los de hoy. El
  valor sale del precio que cada reserva congeló: puede no ser el precio de hoy por las confirmadas.
- **Las filas van sin página,** por `id` ascendente. La HU-10 pide paginar los listados, y es una de las frases del ERS que David
  revisa. Los demás listados de paquetes tampoco tienen página.
- **Aditivo:** `por-estado`, el catálogo y los otros dos listados de paquetes no cambian. Sin migración y sin índices nuevos.
- **La división se hace en Python y no en SQL,** para que la pruebe la suite, que corre en SQLite.

## Alternativas consideradas

1. **"Por caja": el dinero cuenta en el mes en que entró** (`settled_at`). No elegida por David: la tasa mezclaría reservas
   creadas en un mes con pagos de otras.
2. **"Sin papelera."** No elegida por David: la suma de los paquetes dejaría de coincidir con la de la plataforma.
3. **Una serie por mes en una petición.** No elegida: el corte mensual se cumple pidiendo un mes, y agrupar por mes en SQL no se
   puede probar en SQLite.
4. **Que la división la hiciera el cliente.** Era la recomendación de la sesión Mentor. No elegida por David: la fórmula vive
   en un solo sitio, y el cliente muestra lo que recibe.
5. **"Dos respuestas", una para el panel y otra para las métricas.** No elegida por David: los mismos números podrían no
   coincidir si un pago entra entre las dos peticiones.
6. **Las cuentas dentro de `ServiceListResponse`.** No elegida: es también la respuesta del catálogo público, y las publicaría.

## Evidencia

- `docs/deuda/BE-75/verificacion.md`: los meses distintos según la fecha, la suma multiplicada por los pagos y lo que rompe cada
  forma, medidos en SQLite.
- `docs/deuda/BE-75/ronda-postgres.md`: las cuentas, el valor y la tasa contra el PostgreSQL local de David.
```

## Texto de los README

Una línea en cada uno, después de la de `por-estado` (`README.md:335` y `README.es.md:332`), que no cambia.

```markdown
* **`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`**: Every package, active, inactive or in the recycle bin (`deleted_at`), by `id` and with no page, with its reservations created in the period: the four counts, `initiated` (their sum), `confirmed_amount` and `conversion_rate` (confirmed over initiated, 0 to 1 with four decimals; `null` when none was initiated). It also gives the platform's `totals` and `active_packages`. Without a period, all the reservations (Admins/Superadmins Only) (ADR-0043).
```

```markdown
* **`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`**: Todos los paquetes, activos, inactivos o en la papelera (`deleted_at`), por `id` y sin página, con sus reservas creadas en el período: las cuatro cuentas, `initiated` (su suma), `confirmed_amount` y `conversion_rate` (confirmadas entre iniciadas, de 0 a 1 con cuatro decimales; `null` si no se inició ninguna). Da además los `totals` de la plataforma y `active_packages`. Sin período, todas las reservas (Solo Admins/Superadmins) (ADR-0043).
```

## Lo que este ítem le pide al cliente

Rige cuando el PR de BE-75 esté en `develop`. Todo es nuevo; nada de lo que ya usa cambia.

- **La ruta:** `GET /reservas/por-paquete`, con `created_from` y `created_to` opcionales (`AAAA-MM-DD`, días de Colombia, incluidos). Sin
  ellos, el panel de paquetes; con ellos, las métricas. **Un mes se pide con su primer y su último día.** Los campos, en el ejemplo del
  resumen. **Códigos:** 200; 401 sin sesión; 403 a un turista; 422 si el período está invertido o una fecha no lo es.
- **`conversion_rate` llega calculada y no se vuelve a calcular,** ni se promedian las de las filas: la de la plataforma es la de `totals`.
  Va de 0 a 1; para mostrarla en porcentaje se multiplica por 100. **`null` se muestra como "sin reservas",** no como 0 %.
- **La papelera:** `deleted_at` con una fecha dice desde cuándo está el paquete ahí; en `null`, no está. Un paquete en la papelera trae
  también `is_available` en `false`: se mira primero `deleted_at`.
- **"Canceladas o liberadas"** es `cancelled` más `expired`, sumadas por el cliente.
- **`confirmed_amount` y `base_price` son texto** (`"340000.00"`). El valor puede no ser el precio por las confirmadas: cada reserva guardó
  el suyo. El precio, el estado y `active_packages` son los de hoy, también con un período.

## Verificación final

En la raíz, con Git Bash, tras la fase C. Los números cuentan el texto que este plan dicta. Entre paréntesis, lo que dan hoy.

```bash
# 1. La suma y la agrupación → 1 línea cada una, en reservation_repository.py (hoy 0 y 0)
grep -rnE "func\.sum" app --include=*.py
grep -rnE "\.group_by\(" app --include=*.py
# 2. La fórmula de la tasa, en un solo sitio → 2 líneas de reservation_service.py: el import y el uso (hoy 0)
grep -rn "ROUND_HALF_UP" app --include=*.py
# 3. El orden de las rutas → 2 líneas, "/por-paquete" primero (hoy 1)
grep -nE '"/(por-paquete|\{reservation_id\})"' app/api/routers/reservation.py
# 4. Lo que sigue igual → 4 líneas; 0; 2 líneas; 4 líneas en 2 archivos; 2 líneas; y 3 (hoy, lo mismo)
grep -rnE "counts?_by_status" app --include=*.py
sed -n '/^class ServiceListResponse/,/^class ServiceDetailResponse/p' app/schemas/service.py | grep -cE "^    (pending|confirmed|cancelled|expired|reservations?_?[a-z]*):"
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v reservation_repository.py
grep -rnE "def _(midnight_in_colombia|creation_bounds|day_bounds)" app --include=*.py
grep -rn "snapshot.begin()" app --include=*.py
grep -rnE "\bReservationService\(" app tests --include=*.py | wc -l
# 5. Lo que no se toca → sin salida
git diff --name-only 267feea HEAD -- alembic app/models app/core app/api/dependencies.py app/main.py app/schemas/service.py app/api/routers/service.py app/repositories/service_repository.py app/repositories/payment_repository.py tests/test_reservation_counts.py tests/test_services.py pyproject.toml constraints.txt docs/ERS.md
# 6. Ningún commit rompe el contrato → sin salida
git log --format=%s 267feea..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 7. Los documentos → 1 y 1 (hoy 0 y 0); el archivo; y 0: el hueco de la fecha está lleno
grep -c "por-paquete" README.md README.es.md
ls docs/adr/0043-*.md
grep -c "{fecha}" docs/adr/0043-*.md
# 8. Los archivos del ítem → 11
git diff --name-only 267feea HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 9. Compuerta → código 0; 1871 tests o más; cobertura de 99,53 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

1. **`AGENTS.md` §3** (David lo lee; lo coloca la sesión Mentor). Al final de la viñeta "Consultas de reservas":
   > Las métricas (ADR-0043) son `GET /reservas/por-paquete`, para un admin: una fila por cada paquete, también los de la papelera, con las
   > cuatro cuentas del estado real, el valor y la tasa, y los totales sumados sobre esas filas. Una reserva cuenta en el período en que se
   > creó, y su valor es su `total_amount`, nunca el de sus pagos. La tasa se calcula solo en `ReservationService`, y sin reservas iniciadas
   > es `null`. Sale de una sola sentencia; si algún día necesita otra lectura, `ReadSnapshot.begin()` va antes de la primera.
2. **Los ingresos por fecha de pago y una serie por mes.** Sin fila mientras nadie los pida.
3. **`created_to=9999-12-31` da 500,** ahora también en la ruta nueva. `(backlog BE-99)`.
4. **El listado de los pagos por devolver.** `(backlog BE-77)`.
5. **Lo que SQLite no ve:** la agrupación por la clave primaria, el valor en cero como texto y las horas con zona. Lo cubre la ronda.

## Referencias

**Context7 no se consultó:** su servidor no conectó en esta sesión (tiempo agotado a los 30 s). Por eso no hay enlaces. En su lugar:

- SQLAlchemy 2.0.48 · `count().filter(…)` ya se usa en `count_by_status`. Que `func.sum` toma el tipo de su columna, y que asyncpg entrega
  el `Decimal` tal como llega, está leído en `sql/functions.py` y `dialects/postgresql/asyncpg.py` del `venv/`.
- **Sin consultar ni medir:** que PostgreSQL admite agrupar solo por la clave primaria y leer las demás columnas del paquete. Si no lo
  admitiera, la ronda fallaría en la primera petición, y bastaría con agrupar por todas ellas.

## Enmiendas aprobadas

Cada una rige sobre el cuerpo del plan donde digan cosas distintas.

### E1 — El plan, aprobado por David, y una precisión en un test de la fase A (28 dic 2026, 16:23; escrita por la sesión Mentor a las 16:25)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera.

1. **Contraste de la sesión Mentor, de lectura** (el plan entero, contra la adenda y el código de `267feea`): sigue B1 a B4 y
   las consecuencias C1 a C16, y no reabre ninguna decisión. Comprobado en el código: las condiciones de `_in_status`
   comparan columnas de la reserva y no cuentan una fila sin reserva (`app/repositories/reservation_repository.py:80-166`);
   "activo" es disponible y fuera de la papelera, como en el catálogo (`app/repositories/service_repository.py:39`); y
   borrar un paquete lo deja no disponible (`app/services/tourist_services_service.py:217-218`). No se corrió nada del plan.
2. **Lo que la sesión le llevó a David:** el ejemplo de la respuesta, por lo que ve un admin; las cuatro elecciones del
   planificador (la ruta, el orden por `id`, el redondeo y que la tasa viaja como número); dos consecuencias de ADR-0043
   que no había oído (el período corta las reservas y no los paquetes; y el valor sale del precio que cada reserva
   congeló); y los límites que el plan declara (Context7 no conectó; dos cosas leídas y no medidas, que comprueba la ronda).
   **Del resto del texto de ADR-0043 no consta que David lo leyera.**
3. **Texto de David, literal (16:12):** "ok, pero, no hay nada que deba decidir? y sobre el paquete n papelera, acuerdate que
   habiamos quedado en que si lo mueven a papelera igual muestra las mtericas que tuviese hasta ese momento no?". Es lo que
   hace el plan (ADR-0043, punto 3; la ronda, punto 4). El ejemplo del resumen muestra en ceros un paquete de la papelera
   porque no tiene reservas, no por estar borrado: así lo pidió el encargo de la sesión Mentor, y confundió. Dicho a David:
   esos números no se congelan al borrar (una `pending` que se paga después pasa a `confirmed`), y no crecen, porque un
   paquete en la papelera no se puede reservar.
4. **Una precisión en los tests de la fase A.** El caso "Un paquete inactivo y uno en la papelera, con su `deleted_at`":
   cada uno de los dos tiene reservas, al menos una `confirmed` y una `pending` vencida, y el test afirma sus cuatro
   cuentas y su valor, no solo que la fila sale. Es lo que David preguntó a las 16:12, y sin esto ningún test lo fijaba.
5. **La `{fecha}` de ADR-0043 es `28 dic 2026`.**
6. **Texto de David, literal (16:23):** "ok, entonces apruebo el plan".
7. **Aprobación.** David aprueba el plan y, con él, acepta ADR-0043; quedan confirmadas las consecuencias C1 a C16 de la
   adenda y las cuatro elecciones del punto 2. La `Parada de David` es la de la fase B.
8. **Para el cliente, sin cambiar el plan:** al pasar la tasa a porcentaje hay que formatearla (0,0313 por 100 puede dar
   3,1300000000000003). Va en el texto que la sesión Mentor le prepara al cliente.

### E2 — El texto de `AGENTS.md` §3, colocado con una corrección; el destino de los residuales; y el cierre del ítem (28 dic 2026, 18:07; escrita por la sesión Mentor a las 18:12)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera. Las tres auditorías están en PASS
(`gaps.md`), sin bloqueantes y sin opcionales.

1. **Residual 1, el texto de `AGENTS.md` §3.** La sesión Mentor se lo llevó entero a David, con una corrección: donde este
   plan dice "La tasa se calcula solo en `ReservationService`", el texto colocado dice "solo en `_figures`
   (`app/services/reservation_service.py`)". La fórmula no está en esa clase sino en una función del mismo módulo, y quien
   la busque por el nombre de la clase no la encuentra. **David lo autorizó (18:07), literal:** "colocalo asi con la
   corrccion". Va al final de la viñeta "Consultas de reservas (ADR-0031)", partido al ancho de ese archivo; lo demás, con
   las mismas palabras que trae este plan (comprobado con un programa).
2. **Residual 2,** los ingresos por fecha de pago y una serie por mes: sin fila, como dice el plan. **Residual 3:** nota en
   `(backlog BE-99)`. **Residual 4:** ya está en `(backlog BE-77)`. **Residual 5,** lo que SQLite no ve: lo cubrió la ronda
   (`ronda-postgres.md`), que además midió, en el contenedor de la sesión, las dos cosas que el plan traía leídas.
3. **La ronda** (la `Parada de David` de la fase B): 75 comprobaciones, todas pasan, sobre `a320dea`. Su constancia entró
   en `b7c9440`, antes de la fase C.
4. **La lectura del diff.** La sesión Mentor leyó entero el diff de `app/` contra `267feea` (4 archivos) y no halló
   defectos; el de `tests/` (4 archivos), no. Le llevó a David un resumen por archivo. **De ADR-0043, David leyó las dos
   consecuencias que la sesión le llevó al aprobar el plan; no consta que leyera el resto,** y la sesión se lo dijo otra
   vez antes del PR, al responder su mensaje de las 18:03, como recomendó el auditor de la fase C.
5. **"Lo que este ítem le pide al cliente"** vale como está, con lo de E1, punto 8. Va al archivo que la sesión Mentor le
   prepara al cliente, que al escribir esto no existe.
6. **El ítem queda cerrado en sus dueños,** con el PR por abrir. El número del PR, el merge, el CI y el CD van en el primer
   commit del ítem siguiente.
