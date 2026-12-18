# ADR-0033 — La columna `availability_mode` no tiene valor por defecto: la base rechaza un paquete que no dice su modo

- **Estado:** aceptado (David, 17 dic 2026, al aprobar el plan de BE-80)
- **Propuesta:** Claude, `plan-redactor` (17 dic 2026), sobre las decisiones de David en la fila BE-81 del backlog (5 y
  10 dic) y en la adenda de la verificación de BE-80 (17 dic: A3, A4 y B1 a B5), y las propuestas P1 a P6 del plan
- **Ubicación en el repo:** `docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md`
- **Supersede parcialmente:** ADR-0027, en la frase de su punto 1 "El valor por defecto de la columna, `date_ranges`,
  se queda: solo lo recibe una fila insertada por SQL sin modo" y en lo que su línea "Supersede parcialmente" dice de
  ese valor ("y el valor por defecto de la columna, `date_ranges`"); y ADR-0026, en la última frase de su punto 1
  ("`date_ranges` es el valor por defecto de la columna en la base"), que ADR-0027 había dejado vigente. El resto de
  los dos sigue vigente.
- **Origen:** backlog BE-81, fila hija de BE-80; `docs/deuda/BE-80/verificacion.md` (medida 1, rincones 1 a 6 y la
  adenda del 17 dic); `docs/deuda/BE-80/plan.md`. Relación: ADR-0009 (punto 3: invertir una frase es un ADR nuevo),
  ADR-0002 (las invariantes críticas viven también en la base), ADR-0025 (ningún contrato cambia).

## Contexto

ADR-0026 hizo de `date_ranges` el valor por defecto de `tourist_services.availability_mode` para que un paquete nuevo
naciera sin fechas. ADR-0027 cambió el punto de partida: quien crea un paquete elige su modo, y `POST /servicios/`
responde 422 sin él. Dejó el valor por defecto porque solo lo recibía una fila insertada por SQL sin modo, y anotó que
la base la rechace como `(backlog BE-81)`. Desde entonces ese `INSERT` es la única vía a un paquete en `date_ranges`
que nadie eligió, sin franjas, que no se puede reservar ni activar (nota del 10 dic en la fila BE-81). La razón de
David para quitarlo (5 dic): si un paquete no se puede crear sin modo, la columna no debe tener uno por defecto.

## Decisión

1. **`tourist_services.availability_mode` no tiene valor por defecto,** ni en el modelo ni en la base, y sigue sin
   admitir vacío. Una fila que no dice su modo la rechaza la base, venga de la aplicación o de un `INSERT` por SQL.
2. **La migración `b81a3e6f0c52` quita el valor por defecto** y no toca ninguna fila: todas tienen ya su modo. Su
   `downgrade()` lo devuelve, `date_ranges`.
3. **La migración que creó la columna no se edita** (`b19b2d4e6a10`, aplicada en `develop`): sigue añadiéndola con
   `DEFAULT 'date_ranges'`, y sus tests siguen probando lo que hizo.
4. **Ni la API ni los DTO cambian** (fila BE-81): `POST /servicios/` ya exigía el modo. Ningún contrato cambia y ningún
   commit lleva `!` (ADR-0025).
5. **Cada test que guarda un paquete dice su modo:** `date_ranges`, el que recibía por defecto, para que cada uno siga
   probando lo mismo.

## Consecuencias

- Un `INSERT` manual que olvida el modo falla en la base, en vez de dejar un paquete que nadie eligió. Uno que dice
  `date_ranges` y no registra franjas sigue siendo posible por SQL: lo detienen la edición y `activar` (ADR-0027,
  puntos 6 y 10).
- `alembic check` no ve este cambio: `alembic/env.py` no compara valores por defecto (`compare_server_default`;
  backlog BE-87). Que la base ya no lo tiene lo dice una consulta al catálogo, antes y después de migrar.
- La antelación mínima, `min_lead_days`, conserva su valor por defecto, 1 (BE-19): no es parte de esta decisión.
- El CI corre la suite sobre SQLite y nunca una migración contra PostgreSQL, y el CD corre `alembic upgrade head` en
  los tres entornos: la migración se prueba contra PostgreSQL en la ronda de David, antes del PR.

## Alternativas consideradas

1. **Un addendum a ADR-0027.** Descartado por David (17 dic): invertir un punto no cabe en un addendum (ADR-0009,
   punto 3).
2. **Dejar el valor por defecto,** como decía ADR-0027. No elegida por David (5 dic): la columna tendría un modo por
   defecto que la API ya no da.
3. **Editar `b19b2d4e6a10` para que no cree el valor por defecto.** Descartada por David (17 dic): está aplicada en
   `develop`, y la cadena dejaría de decir lo que hicieron las bases.
4. **Quitarlo en la misma migración que borra los índices de BE-80** (P1 del plan). No elegida: BE-81 tiene que poder
   no salir con BE-80 (decisión B2 de la adenda), y con dos migraciones cada una sube y baja por separado.
5. **Que `alembic check` lo vea, activando `compare_server_default`.** Fuera de este ADR por decisión de David (17
   dic): fila BE-87.

## Evidencia

- Medido en copias del repositorio (plan de BE-80, "Qué medí y qué no"): con el modelo sin valor por defecto y los
  paquetes de prueba sin modo, 33 tests fallan y 13 dan error (verificación de BE-80, medida 1); con cada paquete de
  prueba diciendo el suyo, la compuerta pasa con 1262 tests y 99,15 %. En la suite, un `INSERT` sin modo da
  `IntegrityError` (`SQLITE_CONSTRAINT_NOTNULL`), y una antelación por debajo de 1 la rechaza el `CHECK`
  (`SQLITE_CONSTRAINT_CHECK`), no el modo. La migración sube y baja en SQLite, y su SQL para PostgreSQL, escrito sin
  base, es un solo `ALTER TABLE tourist_services ALTER COLUMN availability_mode DROP DEFAULT`.
- `alembic check` no ve el valor por defecto. Con la base detrás de la cabeza no compara nada (`Target database is
  not up to date.`); con la base en la cabeza y el valor todavía en la columna, no lo lista.
- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
