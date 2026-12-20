# ADR-0002 — Modelo de reservas del MVP: un paquete, una fecha, una reserva

- **Estado:** aceptado (David, oct 23, validado verbalmente con la gerencia de ASOPRADO el 23 oct 2026). **Superado
  parcialmente por ADR-0028** (11 dic 2026): una reserva la hace una cuenta de turista, no cualquier usuario. **Y por
  ADR-0031** (14 dic 2026): calcular la disponibilidad no vence ninguna reserva. **Y por ADR-0032** (16 dic 2026): ya hay
  una tarea programada que vence las reservas sin pagar. **Y por ADR-0034** (18 dic 2026): un pago aprobado confirma una
  `pending` solo si todavía se puede pagar, y puede confirmar una reserva vencida cuya fecha sigue libre. El resto sigue
  vigente.
- **Ubicación en el repo:** `docs/adr/0002-modelo-de-reservas.md`

## Decisión (resumen)

Una reserva es **un paquete en una fecha**, hecha por un usuario, con un estado y un precio
congelado. **Cada paquete se puede reservar como máximo una vez por fecha**; paquetes distintos
son independientes entre sí. El número de personas no es un dato de la reserva: es una
característica del paquete (individual, pareja, grupo de N). La regla "una por fecha" se
garantiza en la base de datos con un índice único parcial, no solo en el código.

## Contexto

- ASOPRADO no posee lanchas, hoteles ni restaurantes: cada paquete depende de terceros cuya
  disponibilidad real se desconoce. Por eso la gerencia fijó la capacidad más conservadora
  posible: **una prestación por paquete por día**. Es una decisión inicial de negocio, no una
  limitación técnica, y así se documenta.
- Los paquetes concretos aún no están definidos; sí sus "moldes":
  - **Ventana de disponibilidad:** *siempre reservable* (cualquier día del año) o *solo en
    franjas de fechas* (p. ej. del 7 al 16 de junio y del 1 al 5 de julio).
  - **Tamaño del grupo:** 1 persona, 2 personas (pareja) o N personas (grupo fijo).
  - **Precio:** el precio base sube en temporada alta (fin de año, puentes, fiestas).
- Reservar hoy para mañana debe ser posible (antelación mínima de 1 día).

## Modelo

### `Package` (existente; se amplía)
| Campo | Tipo | Significado |
|---|---|---|
| `party_size` | int ≥ 1 | Personas que cubre el paquete (1, 2 o N). *Hoy existe `max_capacity`; se renombra, porque "capacidad máxima" sugiere cupo y ya no lo es.* |
| `availability_mode` | enum `always` / `date_ranges` | Siempre reservable o solo en franjas. |
| `min_lead_days` | int, default 1 | Antelación mínima. |
| `base_price` | existente | Precio **del paquete completo** (no por persona). |

### `PackageAvailabilityWindow` (nueva, 1:N con `Package`)
`package_id`, `start_date`, `end_date`. Solo se consulta cuando `availability_mode = date_ranges`.
Varias filas = varias franjas (junio y julio).

### `Reservation` (nueva)
| Campo | Tipo | Nota |
|---|---|---|
| `id`, `package_id`, `user_id` | FK | |
| `reservation_date` | date | La fecha de la prestación. |
| `status` | enum `pending` / `confirmed` / `cancelled` / `expired` | Máquina de estados abajo. |
| `total_amount` | numeric | **Instantánea** del precio al reservar. El precio del paquete puede cambiar después; el de la reserva no. |
| `party_size_snapshot` | int | Instantánea del tamaño del grupo al reservar, por la misma razón. |
| `expires_at` | datetime | Solo para `pending`: ventana para pagar (30 min, decisión inicial). |
| `created_at`, `updated_at` | datetime | |

### Invariante en la base de datos (la parte importante)
```sql
CREATE UNIQUE INDEX uq_reservation_active_package_date
ON reservations (package_id, reservation_date)
WHERE status IN ('pending', 'confirmed');
```
Dos peticiones simultáneas pueden pasar la validación en código y ambas intentar insertar; solo
una gana. El índice parcial convierte la regla de negocio en una garantía que no depende de que
nadie se acuerde de comprobarla. La aplicación captura `IntegrityError` y lo traduce a la
excepción de dominio `DateAlreadyReserved` → HTTP 409.

### Disponibilidad de un paquete en una fecha `D`
Disponible si y solo si:
1. `D ≥ hoy + min_lead_days`;
2. `availability_mode = always`, o `D` cae dentro de alguna ventana del paquete;
3. el paquete está activo y no eliminado (guardia BE-13);
4. no existe reserva `pending` vigente ni `confirmed` para `(package_id, D)`.

Endpoint para el selector de fecha del cliente: `GET /packages/{id}/availability?from=&to=`
devuelve las fechas disponibles del rango (el calendario deshabilita el resto).

### Máquina de estados
`pending` —pago aprobado→ `confirmed` · `pending` —vence `expires_at`→ `expired` ·
`pending` / `confirmed` —usuario o admin→ `cancelled`.
Expiración **perezosa**: no hay scheduler. Antes de crear una reserva y al calcular
disponibilidad, en la misma transacción: `UPDATE … SET status='expired' WHERE status='pending'
AND expires_at < now()` para ese paquete y fecha; luego se inserta. Así una `pending` vencida
nunca bloquea el índice único.

## Consecuencias

- **Positivas:** modelo pequeño (2 tablas nuevas, 3 columnas en `Package`), refleja literalmente
  lo acordado con la gerencia, y la regla crítica vive en la BD. El precio congelado hace que la
  tarifa de temporada sea trabajo futuro sin tocar reservas.
- **Negativas / aceptadas:** capacidad fija en 1 por fecha; no hay cupo parcial ni varias
  prestaciones del mismo paquete el mismo día. Renombrar `max_capacity` → `party_size` toca
  migración, schemas y frontend (~30 min).
- **Camino de evolución documentado:** cuando ASOPRADO conozca su "ingrediente limitante"
  (cuántas lanchas, cuántos mototaxistas fiables), se añade `max_reservations_per_date` al
  paquete, se reemplaza el índice único por una comprobación bajo bloqueo (`SELECT … FOR UPDATE`
  sobre el paquete) y nada más cambia. Eso se escribe en el capítulo de trabajo futuro.

## Decisiones iniciales asumidas (para validar con la gerencia cuando convenga, no bloquean)
1. Precio por paquete completo, no por persona.
2. Antelación mínima: 1 día.
3. Ventana de pago de una reserva pendiente: 30 minutos.
4. Tarifa de temporada alta: fuera del MVP (BE-22); el precio congelado la hace trivial después.

## Fuera de alcance de este ADR
Pasarela de pago (ADR de pagos, pendiente), notificaciones, agendamiento por horas, cupos parciales.

---

## Addendum — 1 dic 2026 (David, al aprobar el plan de BE-19; bitácora `2026-12-01`)

**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 1 dic 2026, al aprobar
el plan de BE-19 (`docs/deuda/BE-19/plan.md`, E0). Empieza en la línea horizontal de arriba y termina en la línea
que dice "Fin del addendum". Nada de lo que hay por encima de esa línea horizontal cambia con él.

Dice cómo se llaman en el código las piezas de este ADR y cómo vive en la base cada regla que este ADR ya contiene.
No cambia la decisión (ADR-0009, punto 2). Si un punto anterior y este addendum difieren, rige el addendum. Lo que
este ADR no trataba (en qué modo nace un paquete; qué pasa con una reserva cuando se borra su paquete o su usuario)
no está aquí: es ADR-0026.

1. **Nombres.** El `Package` de este ADR es `TouristService` (tabla `tourist_services`, rutas `/servicios`);
   `PackageAvailabilityWindow` es `ServiceAvailabilityWindow` (tabla `service_availability_windows`), y `Reservation`
   vive en la tabla `reservations`. Las claves foráneas se llaman `service_id`, como la de `service_images`, y
   `user_id`, que apunta a `users.id`; mostrar y buscar por cédula es cosa de los DTO y de las rutas. El índice
   `uq_reservation_active_package_date` se llama `uq_reservation_active_service_date`. Los tipos enumerados de
   PostgreSQL son `availability_mode` y `reservation_status`. `max_capacity` se llama `party_size` en la columna, en
   el modelo y en el JSON de `/servicios`. Las rutas nuevas irán en español, como sus vecinas: el
   `GET /packages/{id}/availability` de este ADR recibe su nombre en `(backlog BE-17)`.
2. **El índice parcial lleva la misma condición en PostgreSQL y en SQLite** (`postgresql_where` y `sqlite_where`:
   `status IN ('pending', 'confirmed')`), así que la suite, que corre sobre SQLite, aplica la misma regla
   `(backlog BE-31)`.
3. **Antelación mínima.** `min_lead_days` no admite vacío, vale 1 si nadie dice otra cosa y la base rechaza un valor
   menor que 1 (`ck_tourist_services_min_lead_days_at_least_one`: `CHECK (min_lead_days >= 1)`).
4. **Franjas.** Cuentan los dos extremos; una fecha suelta es una franja cuyo primer y último día son el mismo. La
   base rechaza una franja que termina antes de empezar (`ck_service_availability_windows_end_not_before_start`:
   `CHECK (end_date >= start_date)`) y admite que dos franjas del mismo paquete se solapen: un día está disponible
   si alguna lo cubre.
5. **`expires_at` no admite vacío.** Toda reserva nace `pending` con su ventana de pago, y la hora en que vencía se
   conserva cuando cambia de estado. `created_at` y `updated_at` los llena la base.

Evidencia: `docs/deuda/BE-19/plan.md` (medido en copias del repositorio; SQL de PostgreSQL generado sin base) y la
salida de los pasos que David corre contra PostgreSQL 16, en la bitácora del día en que los ejecuta.

*Fin del addendum del 1 dic 2026.*
