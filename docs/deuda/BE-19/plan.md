# PLAN — BE-19: Crear el esquema de reservas y renombrar `max_capacity` a `party_size`

> Fuente: `docs/deuda/BE-19/verificacion.md` (confirmada; rigen la "Adenda" de David del 30 nov, decisiones 1–10 y
> avisos 1–10, y la "Adenda 2"). Base: HEAD **`01f8ca6`** de `item/be-19` (el encargo decía `9aefaa5`; encima hay
> `db8d4fe` y `01f8ca6`, que solo tocan `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md` y la bitácora del 1 dic, y
> el último confirma "BE-19 stays as its addendum says"). **Estado: aprobado por David el 1 dic 2026, 15:12, con E0
> y E1 (sección "Enmiendas aprobadas", al final).** ADR: un addendum a ADR-0002 (Anexo A) y ADR-0026 (Anexo A2); los
> escribe la fase A.

## Qué se midió y qué no

Todo en copias `git archive HEAD` (`01f8ca6`) en el scratchpad de la sesión, una carpeta por fase (acumulando las
anteriores, que es el estado en que `fase-ejecutor` ejecutará cada una), una por RED y **una por mutante**; nunca
sobre el árbol de trabajo. Intérprete: `C:/projects/ecotur-asoprado/venv/Scripts/python.exe` por ruta (CPython
3.14.3, Windows), con cwd = la copia. **Comprobado antes de medir:** `import app; app.__file__` →
`…\scratchpad\be19-base\app\__init__.py`, y lo mismo dentro de pytest (test sonda que imprimió
`ORIGIN …\scratchpad\be19-base\app\__init__.py`); `scripts/check.py` imprime `Raíz del repo: …\scratchpad\be19-5G`.
Versiones del venv: SQLAlchemy 2.0.48, Alembic 1.18.4, aiosqlite 0.22.1, asyncpg 0.31.0, pydantic 2.12.5, pytest 9.0.2,
ruff 0.17.2, mypy 2.4.0, import-linter 2.15; la biblioteca SQLite del venv es la **3.50.4** (la sesión Mentor midió
la decisión 6 con 3.53.1). El código y los tests de los Anexos B–G se aplicaron con scripts de reemplazo exacto (cada
ancla tenía que aparecer una vez); los Anexos son el diff entre copias consecutivas.

| Corrida | Comando | Resultado literal |
|---|---|---|
| Línea base (copia limpia de `01f8ca6`) | `scripts/check.py` | exit 0 · `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `866 passed, 29 warnings` · `TOTAL 1114 10 160 6 98.74%` · `Compuerta superada.` (**igual que la verificación**) |
| Aviso 5: `PRAGMA foreign_keys=ON` sobre la línea base | `pytest -q`, dos variantes | Solo el motor de la suite: `866 passed`. Un oyente global en `Engine` (también los motores propios de los tests de migración): `866 passed`. **Caen 0 de 866.** Sonda: sin el `PRAGMA`, `PRAGMA foreign_keys` = 0 y una imagen con `service_id=999` se guarda (`DID NOT RAISE`); con él, = 1 e `IntegrityError` |
| B RED (solo tests de B) | `pytest -q` | `7 failed, 860 passed, 3 errors`: `test_table_columns_match_the_frozen_schema[tourist_services]` (AssertionError), 5 de `test_service_repository.py` y 3 errores de preparación en `test_migration_party_size.py` (`TypeError: 'party_size' is an invalid keyword argument for TouristService`), `test_postgresql_gets_a_rename_and_never_a_drop` (`FileNotFoundError`: la migración no existe) |
| B GREEN | `scripts/check.py` | exit 0 · `76 files` · mypy `71 source files` · `4 kept` · `870 passed, 29 warnings` · `98.75%` |
| C RED (solo tests de C) | `pytest -q` | `30 failed, 843 passed`: 27 tests que ya existían y ahora envían o leen `party_size` (`test_services.py` 26, `test_audit.py` 1; 422 o `KeyError`) y los 3 nuevos `test_be19_*` |
| C GREEN | `scripts/check.py` | exit 0 · `76 files` · mypy 71 · `4 kept` · `873 passed, 30 warnings` · `98.74%`. El aviso nuevo es el `StarletteDeprecationWarning` de `HTTP_422_UNPROCESSABLE_ENTITY` (backlog S5) que emite el 422 de `test_be19_create_with_the_old_key_is_422_and_stores_nothing` (medido con `-k be19`) |
| D (sin tests) | `scripts/check.py` | exit 0 · `873 passed` · `98.74%` (solo cambian los dos README) |
| E RED | `pytest -q` | `3 failed, 874 passed`: dos `Failed: DID NOT RAISE <class 'sqlalchemy.exc.IntegrityError'>` y `assert 1 == 0` (la imagen sobrevive al borrado del paquete) |
| E GREEN | `scripts/check.py` | exit 0 · `76 files` · mypy 71 · `4 kept` · `877 passed, 30 warnings` · `98.74%` |
| F RED | `pytest -q --continue-on-collection-errors` | `5 failed, 874 passed, 1 error`: 5 de `test_models_schema.py` (tablas, columnas de `tourist_services` y de `service_availability_windows`, enums, CHECK) y `test_service_availability_schema.py` sin recoger (`ImportError: cannot import name 'AvailabilityMode'`; sus 14 tests no corren) |
| F GREEN | `scripts/check.py` | exit 0 · `77 files` · mypy 72 · `4 kept` · `893 passed, 30 warnings` · `98.76%` |
| G RED | `pytest -q --continue-on-collection-errors` | `5 failed, 891 passed, 1 error`: 5 de `test_models_schema.py` (tablas, columnas de `reservations`, enums, y el DDL del índice en `[postgresql]` y `[sqlite]`, con `KeyError: 'reservations'`) y `test_reservations_schema.py` sin recoger (`ModuleNotFoundError: app.models.reservation`; sus 16 tests no corren) |
| **G GREEN = estado final** | `scripts/check.py` | exit 0 · `79 files already formatted` · `All checks passed!` · `Success: no issues found in 74 source files` · `Analyzed 58 files, 158 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `912 passed, 30 warnings` · `TOTAL 1154 10 160 6 98.78%` · `Compuerta superada.` |
| SQL de PostgreSQL fuera de línea, sin base | `DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x python -m alembic upgrade a64d0c2e7f15:head --sql` y `… downgrade head:a64d0c2e7f15 --sql` | Fragmentos en "Análisis", punto 4. `alembic heads` → `b19c3f5a7b32 (head)`. La URL ficticia va solo en esa invocación; la copia no trae `.env` (`git ls-files` no lo lista) y `alembic/env.py` lee la URL de `get_database_settings()` (variable de entorno por delante de `.env`) |
| Paridad modelo ↔ migración en SQLite | base creada con los modelos de `01f8ca6`, `alembic stamp a64d0c2e7f15`; luego, con el código de G: `alembic check`, `upgrade head`, `current`, `check`, `downgrade a64d0c2e7f15`; y con el código de `01f8ca6`, `check` | antes de subir: `FAILED: Target database is not up to date.`; tres `Running upgrade …`; `b19c3f5a7b32 (head)`; `No new upgrade operations detected.`; tres `Running downgrade …`; con el código base: `No new upgrade operations detected.` |
| Aviso 2: ¿`--autogenerate` detecta el renombrado? | misma base SQLite sellada en `a64d0c2e7f15`; copia con solo el atributo renombrado; `alembic revision --autogenerate -m probe` | `Detected added column 'tourist_services.party_size'` · `Detected removed column 'tourist_services.max_capacity'`; el archivo generado: `op.add_column('tourist_services', sa.Column('party_size', sa.Integer(), nullable=False))` y `op.drop_column('tourist_services', 'max_capacity')`. **No lo detecta: propone borrar y crear** |
| Aviso 6: historial tras el renombrado | test sonda sobre la copia final: una fila `UPDATE` vieja con `{"max_capacity": …}`, un `POST` y un `PUT` nuevos, `GET /auditoria/` | `ROW UPDATE {'party_size': {'old': 4, 'new': 6}}` · `ROW CREATE {…, 'party_size': 4, …}` · `ROW UPDATE {'max_capacity': {'old': 15, 'new': 20}}` |
| Mutantes | `pytest -q` completo, una copia por mutante, sobre el estado de su fase | 25 mutantes (24 con la suite entera, MREG solo con su archivo): **24 muertos, 1 vivo declarado** (MC2, un texto en español). Tabla en el Análisis, punto 7 |
| Verificación final | comandos 1–14 sobre la copia final | los valores que se dan abajo; el alcance, con `diff -rq` entre la copia base y la final (20 archivos; el ADR de la fase A no se escribió en las copias) |

**No medido, y por qué:** (1) **nada contra un PostgreSQL real** (ni el local de David ni ningún otro): el `CREATE
TYPE`,
las `CHECK`, el `WHERE` y el `RENAME` se vieron en el SQL que Alembic escribe sin base, no ejecutados; los mensajes de
error y la forma en que PostgreSQL reescribe el `WHERE` en `pg_indexes` que se dan en los pasos de David son **de
memoria**; los mide David. (2) Si `alembic check` contra PostgreSQL compara el `WHERE` del índice parcial: medido solo
en SQLite. (3) Context7 no conectó en esta sesión: ninguna API se contrastó con su documentación; lo que el aviso 2
pedía confirmar ahí se midió en la copia (fila de arriba) y los enlaces de "Referencias" son de memoria. (4) La
restricción `EXCLUDE` de la alternativa P4-b (pide PostgreSQL y la extensión `btree_gist`). (5) El segundo índice
único parcial de la Adenda 2 no se escribió ni se midió (P5 recomienda no crearlo aquí). (6) El hook de formato: las
copias no lo ejecutan; los Anexos ya salen formateados (`ruff format --check` en verde) y el hook reescribiría las
tres migraciones `(backlog AF-18)`. (7) La fase A (el ADR no se escribió en las copias; `docs/adr` queda fuera de
`check_docs`). (8) Los comandos con `git` de la Verificación final (las copias no tienen `.git`). (9) La skill
`test-sanitizer`. (10) El cliente Flutter `(backlog FE-21)`. (11) `import-linter` no se bloqueó en ninguna corrida
(`_rustgrimp` cargó): la enmienda del aviso 8 `(backlog AF-17)` no hizo falta hoy.

## Resumen para aprobación

Siete fases, solo esquema; ninguna ruta, DTO nuevo, repositorio, servicio ni excepción. (A) Addendum a ADR-0002 con los
nombres del código y cómo vive cada regla en la base. (B) La columna `max_capacity` pasa a `party_size` con un
`RENAME` (nunca borrar y crear); el atributo viejo queda un commit como sinónimo para no romper el JSON todavía.
(C) **Cambio de contrato, commit con `!`:** el JSON de `/servicios` dice `party_size`; un cliente que envíe
`max_capacity` recibe 422 al crear y, al editar, la clave se ignora. (D) Los dos README. (E) La suite activa las claves
foráneas de SQLite: medido, no rompe ninguno de los 866 tests y es lo que deja probar los `ON DELETE` de F y G.
(F) `availability_mode` (los paquetes existentes quedan en `always`; los nuevos nacen en `date_ranges` y sin fechas),
`min_lead_days` (1, con `CHECK >= 1`) y la tabla de franjas. (G) La tabla `reservations` con el índice único parcial en
los dos motores y claves `ON DELETE RESTRICT`. Tres migraciones nuevas sobre `a64d0c2e7f15`. Medido: 866 → 912 tests,
98,74 % → 98,78 %. **Riesgo principal:** el renombrado y los tipos nuevos solo se ejecutaron en SQLite; David corre
los pasos M1–M4 contra su PostgreSQL 16 y contra un volcado de `staging`, y C, G y el PR esperan su salida. **No se
toca:** ninguna ruta ni DTO de reservas (BE-70, BE-17, BE-71/72/73), el `commit()` de los repositorios (A3), la versión
(ADR-0025), el cliente (FE-21). **David decide:** P1–P10 (abajo); cada una trae la recomendada y su medida.

## Objetivo y decisiones bloqueadas

Que la base sepa qué es una reserva y cuándo se puede reservar un paquete, con las reglas de ADR-0002 garantizadas
por la propia base, y que el paquete llame `party_size` a lo que ya no es un cupo; sin ninguna lógica de reservas.

1. **Alcance solo esquema** (adenda, decisión 1): renombrado, dos columnas nuevas, dos tablas, sus modelos, enums,
   índice, migraciones, inventarios y el addendum. Ningún DTO gana campos (`tests/test_services.py`
   `LIST_RESPONSE_KEYS`/`DETAIL_RESPONSE_KEYS` lo congelan).
2. **Nombres** (decisión 2): tablas `reservations` y `service_availability_windows`; claves `service_id` y `user_id`
   (a `users.id`); modelos `Reservation` y `ServiceAvailabilityWindow`; índice `uq_reservation_active_service_date`.
3. **`party_size` en todas partes, también en el JSON, sin alias** (decisión 3); validación igual (`gt=0`, `le=30`);
   commit con `!` y pie `BREAKING CHANGE`; renombrado con `alter_column`, migración nueva, `a0f621304d75` intacta.
   `party_size` sigue con `mapped_column()` sin tipo SQL (ADR-0010, punto 4; corrección 1 de la adenda).
4. **`min_lead_days` = 1 en todos los paquetes** (decisión 4); nadie lo edita.
5. **Existentes en `always`, nuevos en `date_ranges` y sin franjas** (decisión 5); corre igual en todas las bases.
6. **Índice único parcial con `postgresql_where` y `sqlite_where`**, condición `status IN ('pending', 'confirmed')`
   sobre `(service_id, reservation_date)` (decisión 6); su DDL de PostgreSQL lo congela `tests/test_models_schema.py`.
7. **Addendum a ADR-0002** (decisión 7), fase A.
8. **La suite sigue sobre SQLite**; lo que no ve, lo prueba David (decisión 8; pasos M1–M4).
9. **Borrar paquete o usuario nunca borra reservas**; `user_id` → `users.id` (decisión 9).
10. **Una fecha suelta es una franja de un día** (decisión 10).
11. **Enums con `name=`**; sus tipos se crean en `upgrade` y se borran en `downgrade` (aviso 4).
12. **Ningún agente cambia la versión** (ADR-0025, aviso 9).

## Propuestas para David (con lo medido)

Cada una trae la recomendada en negrita. Si David elige otra, la fase afectada se reescribe en una enmienda y se
vuelve a medir.

- **P1 — Cómo garantiza la base `min_lead_days >= 1` (decisión 4).** **(a) `NOT NULL`, `server_default '1'` y
  `CHECK (min_lead_days >= 1)` con nombre `ck_tourist_services_min_lead_days_at_least_one`, en el modelo
  (`__table_args__`) y en la migración (`batch_alter_table`, como `ck_users_email_lowercase`, ADR-0016).** Medido:
  rechaza 0 y −1 en la base de la suite y en la que construye la migración; el SQL de PostgreSQL lleva
  `ALTER TABLE tourist_services ADD CONSTRAINT … CHECK (min_lead_days >= 1);`; los mutantes MF4 (sin la `CHECK` en el
  modelo) y MF5 (sin ella en la migración) mueren. (b) Sin `CHECK`, solo el valor por defecto: la base aceptaría 0 por
  cualquier vía que no pase por un DTO (y hoy ningún DTO lo escribe); contra ADR-0002. (c) `CHECK (min_lead_days = 1)`:
  fija también "nadie lo edita", pero el día que se edite pide otra migración; la regla de negocio es "nunca menos de
  1", no "siempre 1". (d) Un disparador: más código SQL que no ve SQLite. Coste de (a): `alembic check` no compara
  `CHECK` (ADR-0016): su presencia la congelan `test_check_constraints_keep_their_names_and_conditions` y
  `pg_constraint` en M2.
- **P2 — Existentes en `always`, nuevos en `date_ranges` (decisión 5), medido en las dos direcciones.** **(a) Relleno:
  la columna nace con `DEFAULT 'date_ranges' NOT NULL` (lo que reciben las filas nuevas) y un
  `UPDATE tourist_services SET availability_mode = 'always'` sin `WHERE` pone en `always` todas las filas que la
  migración encuentra.** Medido: los dos paquetes previos quedan `('always', 1)` y uno insertado después sin nombrar las
  columnas queda `('date_ranges', 1)`, en SQLite; en el SQL de PostgreSQL el `UPDATE` va después del `ADD COLUMN`
  (lo comprueba `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always`); MF1 (sin `UPDATE`) muere.
  (b) Valor por defecto: `ADD COLUMN … DEFAULT 'always' NOT NULL` (rellena las existentes) y luego `SET DEFAULT
  'date_ranges'`. Medido como alternativa ALT5A, en dos `batch_alter_table` separados: las pruebas de comportamiento
  en SQLite pasan (los dos paquetes previos en `always`, el posterior en `date_ranges`) y su SQL de PostgreSQL es `ADD
  COLUMN availability_mode availability_mode DEFAULT 'always' NOT NULL;` seguido de `ALTER COLUMN availability_mode
  SET DEFAULT 'date_ranges';`; solo falla el test que busca el `UPDATE` (`1 failed, 892 passed`), que con esta opción
  se reescribiría. **La trampa medida** (MF2): si los dos pasos van en **un solo** `batch_alter_table`, SQLite reconstruye la tabla con el valor por defecto
  final y las filas existentes quedan en `date_ranges`, mientras PostgreSQL haría lo correcto: `3 failed, 890 passed`
  (los dos tests de migración en SQLite: `[… 'date_ranges', 1)] == [… 'always', 1)]`, y el del SQL), con un SQL de
  PostgreSQL **idéntico** al de ALT5A. Una suite que solo mirara el SQL de PostgreSQL no lo vería. (a) se lee
  literalmente como la decisión ("las filas que encuentra pasan a `always`") y no depende de cómo agrupa el modo
  batch; su coste es un `UPDATE` de toda la tabla, que con los 6 paquetes de la base local (bitácora 28 nov) y 0 en
  `staging` es nada.
- **P3 — `ON DELETE` de cada clave nueva (decisión 9).** **`reservations.service_id` y `reservations.user_id`:
  `ON DELETE RESTRICT`, escrito explícito; `service_availability_windows.service_id`: `ON DELETE CASCADE`, como
  `service_images`.** Medido con las claves foráneas activas (fase E): borrar la fila de un paquete o de un usuario con
  una reserva da `IntegrityError` y deja las dos filas; borrar un paquete borra sus franjas. Mutantes: MG5 (`CASCADE`
  en el paquete) y MG9 (`CASCADE` en el usuario, en la migración) mueren; MG6 (sin `ondelete` en el usuario, es decir
  `NO ACTION`) solo lo mata el esquema congelado, porque en SQLite `NO ACTION` también rechaza el borrado: la
  diferencia con `RESTRICT` es que `NO ACTION` se puede diferir al final de la transacción en PostgreSQL. Alternativas:
  `NO ACTION` (el valor por defecto; mismo efecto salvo ese matiz, y no dice la intención); `SET NULL` (pide claves
  que admitan vacío y pierde de quién y de qué era la reserva); `CASCADE` (contradice la decisión 9). Hoy la app no
  borra filas de paquetes ni de usuarios (`grep` de `session.delete`/`db.delete` en `app/`: 0); `RESTRICT` protege
  contra un borrado a mano.
- **P4 — Restricción de las franjas y solapes (decisión 10).** **(a) `CHECK (end_date >= start_date)` con nombre
  `ck_service_availability_windows_end_not_before_start`; la base admite franjas solapadas del mismo paquete.**
  Medido: rechaza una franja del 16 al 7 de junio (modelo y migración); guarda el 12–12, el 15–15 y el 7–16 a la vez;
  MF6 (`>` estricto) muere porque rechaza la fecha suelta. Por qué admitir solapes: la disponibilidad es "algún día
  cubierto por alguna franja"; dos franjas que se solapan no producen una respuesta equivocada, solo redundante, y
  cómo las registra un admin (unir, rechazar) es de `(backlog BE-73)`. (b) Impedirlos en la base: `EXCLUDE USING gist
  (service_id WITH =, daterange(start_date, end_date, '[]') WITH &&)` pide la extensión `btree_gist` en las tres bases
  de Azure, no existe en SQLite (la suite no lo vería) y no se midió. (c) `UNIQUE (service_id, start_date, end_date)`:
  solo evita duplicados exactos, que tampoco dañan.
- **P5 — Segundo índice único parcial "una `pending` por turista" (Adenda 2).** **Lo añade BE-70, junto a la regla.**
  Coste de hacerlo ahora: congela en la base una regla cuyo mecanismo no está decidido (el hueco de la expiración
  perezosa: una `pending` vencida que nadie marcó sigue diciendo `pending` y el índice bloquearía al turista con un
  `IntegrityError` hasta que BE-70 la venza por usuario, y traducir ese error a una excepción de dominio también es
  código de BE-70); si BE-70 decide otra forma de contar, hay que deshacerlo con otra migración. Coste de hacerlo en
  BE-70: una migración más (un `create_index`) y sus pasos de PostgreSQL. Lo que lo abarata, medido: en este ítem nada
  escribe `reservations` (`grep` de `Reservation`, `availability_mode`, `min_lead_days` y `party_size_snapshot` en
  `app/schemas`, `app/services`, `app/repositories`, `app/api` y `app/core`: 0), así que la tabla llega vacía a BE-70 y
  crear el índice entonces no puede fallar por datos. Va como nota en la fila BE-70 (Residual R1).
- **P6 — `PRAGMA foreign_keys=ON` en la suite (aviso 5).** **Entra como fase E.** Medido: caen 0 de los 866 (dos
  variantes); con F y G encima, 912 en verde. Sin él, las pruebas de `RESTRICT` y `CASCADE` de F y G no pueden
  fallar: medido como ME1G (el estado final sin el `PRAGMA`), `8 failed, 904 passed`: los 3 de contrato de E y los 5
  de F y G que prueban claves foráneas (franja o reserva de un paquete o usuario inexistente, la cascada de franjas y
  los dos `RESTRICT`). Coste: un oyente de 4 líneas en `tests/conftest.py` sobre el motor de la suite (no el global:
  los
  tests de migración usan su propio motor y no lo necesitan) y 4 tests de contrato.
- **P7 — Qué muestra el historial tras el renombrado (aviso 6).** No se migra ninguna fila de `audit_logs`
  (precedente: ADR-0021, punto 7). Medido con `GET /auditoria/`: las filas anteriores siguen diciendo `max_capacity`
  (`{'max_capacity': {'old': 15, 'new': 20}}`) y las nuevas `party_size`; las dos claves significan lo mismo y el
  lector las distingue por la fecha de la fila. Además, la fila `CREATE` de un paquete nuevo no lleva
  `availability_mode` ni `min_lead_days`: se arma con los campos del DTO (`tourist_services_service.py:72`) y ningún
  DTO los tiene; entrarán solos cuando `(backlog BE-73)` los añada a `ServiceCreate` (Residual R2).
- **P8 — El renombrado en dos fases (B sin contrato, C con `!`).** El renombrado entero toca 9 archivos (modelo,
  schemas, `main.py`, cuatro de tests, migración y su test); el tope es 5. B renombra la columna y el atributo y deja
  `max_capacity` como `synonym("party_size")` del modelo, con un comentario que dice que se va en el commit siguiente;
  C quita el sinónimo y renombra el JSON. Cada commit deja la compuerta en verde (medido) y la parte peligrosa para
  los datos (B, el `RENAME`) se prueba en PostgreSQL (M1) antes del cambio de contrato. Alternativa: una sola fase de 9
  archivos, rompiendo el tope; o mapear `max_capacity = mapped_column("party_size")` en B (no usa `synonym`, pero
  obliga a mover `tests/test_service_repository.py` a C, que quedaría con 6).
- **P9 — Decisiones menores del redactor (se aprueban en bloque).** Módulo `app/models/reservation.py`;
  `ServiceAvailabilityWindow` y `AvailabilityMode` en `app/models/service.py` (mismo agregado que `ServiceImage`).
  Tipos `availability_mode` y `reservation_status`; nuevos `str, enum.Enum` con `# noqa: UP042 (backlog D2)` como los
  existentes (D2 pasa de 4 a 6 `noqa`, Residual R3). `date` sin tipo SQL explícito (lo determina, ADR-0010 punto 4).
  `reservations`: `expires_at` `NOT NULL` (toda reserva nace `pending` con su ventana; BE-70 cuenta vencimientos por
  esa hora); `created_at`/`updated_at` `NOT NULL` con `server_default now()` y `updated_at` con `onupdate` (las tablas
  nuevas no heredan BE-30); `status` sin valor por defecto (lo escribe BE-70); `total_amount` `NUMERIC(10, 2)` como
  `base_price`. Clave primaria con `index=True` como las cuatro tablas existentes (índice redundante, Residual R4).
  Sin relación ORM `TouristService.windows` ni índice sobre `service_id`/`user_id`: nadie los lee hasta BE-73/BE-17.
  Fábricas de paquete y reserva locales a sus tests (como `_persist_package` de `test_services.py`); los usuarios, con
  `make_user`/`persist_user`. Textos para el usuario: `"party_size": "tamaño del grupo"` (handler del 422) y
  `description="Personas que cubre el paquete"` (OpenAPI), palabras de ADR-0002. Ids de migración `b19a1c0f3e21`,
  `b19b2d4e6a10`, `b19c3f5a7b32`.
- **P10 — Contenido del addendum (fase A).** **Nombres (decisión 7) y, además, cómo vive cada regla en la base**
  (P1–P4, P2 y `expires_at`), para que esas decisiones no vivan solo en este plan (Anexo A). ADR-0009 permite a un
  addendum "corregir una omisión" y "decir cómo se cumple un punto"; si David juzga que el punto 6 (`RESTRICT`) amplía
  el alcance de ADR-0002 en vez de completarlo, sale del addendum y va a un ADR propio. Alternativa: solo los nombres.

## Análisis del redactor

**1. Qué cambia y por qué este orden.** A primero (el ADR antes del código, precedente BE-64). B y C juntas resuelven
el renombrado: B es el paso con riesgo de datos y se prueba en PostgreSQL antes de C, que es el que rompe el contrato.
D cierra el renombrado en la documentación. E va antes de F y G porque sus tests de `ON DELETE` necesitan las claves
foráneas activas. F antes que G: las migraciones van en cadena
(`a64d0c2e7f15 → b19a1c0f3e21 → b19b2d4e6a10 → b19c3f5a7b32`), el test de migración de G comprueba que la tabla de
franjas sigue ahí después de bajar la suya, y G es la fase más grande. Una migración por fase, para que cada commit
deje el modelo y su migración a la par; medido solo sobre el estado final (SQLite: `alembic check` limpio tras subir
las tres); en PostgreSQL lo mide David en M1–M3.

**2. Dependencias entre fases (medidas, no supuestas).** El orden importa en un caso: la primera versión del plan
ponía E antes del renombrado, y su helper de test construía `TouristService(max_capacity=15)`; tras C eso rompía 2
tests y obligaba a tocar un sexto archivo en C. Con E después de C, el helper usa `party_size` desde el principio.
`app/models/service.py` lo tocan B, C y F; `tests/test_models_schema.py`, B, F y G; `app/models/__init__.py`, F y G:
cada fase parte del estado que deja la anterior.

**3. Tests que congelan comportamiento relacionado.** `tests/test_models_schema.py` (columnas, enums; desde F, las
`CHECK`; desde G, el DDL del índice en los dos dialectos y `onupdate`); `tests/test_models_registry.py` (descubre los
modelos solo: no se edita, y su test falla si `Reservation` o `ServiceAvailabilityWindow` no están en `__all__`);
`tests/test_services.py` `LIST_RESPONSE_KEYS`/`DETAIL_RESPONSE_KEYS` (comparan el conjunto exacto de claves: ningún
campo nuevo se cuela en las respuestas); los tests de migración de BE-50 y BE-64 (crean el esquema entero y bajan su
propia migración: siguen en verde con las tablas nuevas, medido); `tests/test_route_guards.py` (ninguna ruta nueva:
no se toca).

**4. Lo que solo PostgreSQL muestra, en el SQL generado sin base** (`alembic upgrade a64d0c2e7f15:head --sql` y
`downgrade head:a64d0c2e7f15 --sql`, fragmentos literales):

```sql
-- Running upgrade a64d0c2e7f15 -> b19a1c0f3e21
ALTER TABLE tourist_services RENAME max_capacity TO party_size;
-- Running upgrade b19a1c0f3e21 -> b19b2d4e6a10
CREATE TYPE availability_mode AS ENUM ('always', 'date_ranges');
ALTER TABLE tourist_services ADD COLUMN availability_mode availability_mode DEFAULT 'date_ranges' NOT NULL;
ALTER TABLE tourist_services ADD COLUMN min_lead_days INTEGER DEFAULT '1' NOT NULL;
ALTER TABLE tourist_services ADD CONSTRAINT ck_tourist_services_min_lead_days_at_least_one CHECK (min_lead_days >= 1);
UPDATE tourist_services SET availability_mode = 'always';
CREATE TABLE service_availability_windows (
    id SERIAL NOT NULL, service_id INTEGER NOT NULL, start_date DATE NOT NULL, end_date DATE NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT ck_service_availability_windows_end_not_before_start CHECK (end_date >= start_date),
    FOREIGN KEY(service_id) REFERENCES tourist_services (id) ON DELETE CASCADE
);
-- Running upgrade b19b2d4e6a10 -> b19c3f5a7b32
CREATE TYPE reservation_status AS ENUM ('pending', 'confirmed', 'cancelled', 'expired');
CREATE TABLE reservations ( … status reservation_status NOT NULL, total_amount NUMERIC(10, 2) NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL, created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, …
    FOREIGN KEY(service_id) REFERENCES tourist_services (id) ON DELETE RESTRICT,
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE RESTRICT );
CREATE UNIQUE INDEX uq_reservation_active_service_date ON reservations (service_id, reservation_date) WHERE status IN ('pending', 'confirmed');
-- downgrade (en orden): DROP INDEX uq_reservation_active_service_date; DROP INDEX ix_reservations_id;
-- DROP TABLE reservations; DROP TYPE reservation_status; … DROP TABLE service_availability_windows;
-- ALTER TABLE tourist_services DROP CONSTRAINT ck_tourist_services_min_lead_days_at_least_one;
-- … DROP COLUMN min_lead_days; … DROP COLUMN availability_mode; DROP TYPE availability_mode;
-- ALTER TABLE tourist_services RENAME party_size TO max_capacity;
```

`op.create_table` crea `reservation_status` solo; `op.drop_table` **no** lo borra (un solo `DROP TYPE`, el explícito:
MG8 lo demuestra). `op.add_column` no crea `availability_mode`: la migración de F lo crea a mano antes (medido: sin
esa línea el SQL no lleva `CREATE TYPE`, y PostgreSQL fallaría; mutante MF9, `1 failed, 892 passed`, que solo mata el
test del SQL, porque SQLite no tiene tipos enumerados). Estos
fragmentos no se quedan en el plan: cada migración tiene un test que genera su SQL de PostgreSQL sin base
(`MigrationContext.configure(dialect_name="postgresql", opts={"as_sql": True, …})`) y busca las líneas clave, así la
suite comprueba lo que SQLite no puede (las tres comprobaciones del aviso 2, salvo correr contra `staging`, que es M4).

**5. Riesgos.** (a) El renombrado en PostgreSQL es un `RENAME` de catálogo: no reescribe filas ni cambia valores; si
falla, la transacción de Alembic deshace todo. M1 lo comprueba con el conteo y los valores. (b) `UPDATE` sin `WHERE`
en F: deliberado (P2); corre en la misma transacción que el `ADD COLUMN`. (c) SQLite reconstruye `tourist_services`
en B y en F (modo batch); con las claves foráneas **desactivadas** en los motores propios de los tests de migración
(medido: así corren hoy) eso no toca `service_images`; en PostgreSQL no hay reconstrucción. (d) Un cliente sin
actualizar deja de crear paquetes desde C y, al editar, su `max_capacity` se ignora en silencio con 200 (medido en
`test_be19_update_with_only_the_old_key_changes_nothing`): es el `!` de C y la fila FE-21. (e) El hook reescribe las
migraciones al editarlas `(backlog AF-18)`: el ejecutor las escribe con un heredoc de Bash o las restaura byte a byte
como en BE-50, y el handoff lo declara.

**6. Lo que NO se toca.** `alembic/versions/a0f621304d75_*.py` y cualquier migración existente; los servicios, los
repositorios (A3: sus 6 `commit()` siguen), los routers y `tests/test_route_guards.py`; `app/core/exceptions.py` y
`_DOMAIN_ERROR_STATUS`; `tests/test_models_registry.py`; los DTO salvo el renombrado de C; `is_available` (corrección
1 de la adenda); AGENTS.md (si David quiere una viñeta, R5).

**7. Mutantes** (cada uno en su copia del estado de su fase, `pytest -q` completo salvo donde se dice; la
alternativa ALT5A está en P2):

| Mutante | Fase | Cambio | Resultado | Lo mata |
|---|---|---|---|---|
| MB1 | B | la migración borra y crea (lo que propone autogenerate) | `4 failed, 866 passed` | muerto: `test_rename_keeps_every_value_under_the_new_name`, `test_rename_keeps_each_image_on_its_package`, `test_downgrade_puts_the_old_name_back_with_the_same_values` y 1 más |
| MB2 | B | `downgrade` vacío | `4 failed, 866 passed` | muerto: `test_rename_keeps_every_value_under_the_new_name`, `test_rename_keeps_each_image_on_its_package`, `test_downgrade_puts_the_old_name_back_with_the_same_values` y 1 más |
| MC1 | C | `ServiceUpdate` conserva `max_capacity` | `7 failed, 866 passed` | muerto: `test_update_package_details`, `test_update_on_off_rule_package_returns_200_with_persisted_change`, `test_update_still_rejects_capacity_over_limit` y 4 más |
| MC2 | C | el handler del 422 sigue traduciendo `max_capacity` (texto en español) | `873 passed` | **vivo, declarado**: solo cambia un texto en español, que AGENTS §5 prohíbe afirmar |
| ME1 | E | sin `PRAGMA foreign_keys=ON` | `3 failed, 874 passed` | muerto: `test_be19_the_test_session_refuses_an_image_of_a_missing_package`, `test_be19_an_app_session_refuses_an_image_of_a_missing_package`, `test_be19_deleting_a_package_row_deletes_its_images_in_the_database` |
| MF1 | F | sin el `UPDATE` a `always` | `3 failed, 890 passed` | muerto: `test_migration_leaves_the_packages_it_finds_in_always`, `test_migration_gives_a_package_inserted_later_date_ranges`, `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` |
| MF2 | F | `DEFAULT 'always'` y `SET DEFAULT 'date_ranges'` en **un** `batch_alter_table` | `3 failed, 890 passed` | muerto: `test_migration_leaves_the_packages_it_finds_in_always`, `test_migration_gives_a_package_inserted_later_date_ranges`, `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` |
| MF3 | F | el modelo nace en `always` | `2 failed, 891 passed` | muerto: `test_table_columns_match_the_frozen_schema[tourist_services]`, `test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead` |
| MF4 | F | sin la `CHECK` de `min_lead_days` en el modelo | `3 failed, 885 passed, 5 errors` | muerto: `test_check_constraints_keep_their_names_and_conditions`, `test_a_lead_time_below_one_day_is_refused[0]`, `test_a_lead_time_below_one_day_is_refused[-1]` y 5 más |
| MF5 | F | sin la `CHECK` en la migración | `3 failed, 890 passed` | muerto: `test_migration_refuses_a_lead_time_below_one_day`, `test_migration_downgrade_drops_what_it_added_and_keeps_the_packages`, `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` |
| MF6 | F | `end_date > start_date` (estricto) | `2 failed, 891 passed` | muerto: `test_check_constraints_keep_their_names_and_conditions`, `test_single_dates_and_overlapping_windows_are_stored` |
| MF7 | F | franjas sin `ON DELETE CASCADE` | `2 failed, 891 passed` | muerto: `test_table_columns_match_the_frozen_schema[service_availability_windows]`, `test_deleting_a_package_row_deletes_its_windows` |
| MF8 | F | el `downgrade` no borra el tipo `availability_mode` | `1 failed, 892 passed` | muerto: `test_postgresql_downgrade_drops_the_availability_mode_type` |
| MF9 | F | la migración no crea el tipo `availability_mode` | `1 failed, 892 passed` | muerto: `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` |
| ME1G | G | sin `PRAGMA foreign_keys=ON`, con F y G encima | `8 failed, 904 passed` | muerto: `test_be19_the_test_session_refuses_an_image_of_a_missing_package`, `test_be19_an_app_session_refuses_an_image_of_a_missing_package`, `test_be19_deleting_a_package_row_deletes_its_images_in_the_database` y 5 más |
| MG1 | G | índice sin `sqlite_where` en el modelo | `3 failed, 909 passed` | muerto: `test_live_reservation_index_compiles_with_its_where[sqlite]`, `test_a_cancelled_or_expired_reservation_frees_its_date[cancelled]`, `test_a_cancelled_or_expired_reservation_frees_its_date[expired]` |
| MG2 | G | índice sin `postgresql_where` en el modelo | `1 failed, 911 passed` | muerto: `test_live_reservation_index_compiles_with_its_where[postgresql]` |
| MG3 | G | índice sin `postgresql_where` en la migración | `1 failed, 911 passed` | muerto: `test_postgresql_upgrade_creates_the_status_type_and_the_where_of_the_index` |
| MG4 | G | índice sin `sqlite_where` en la migración | `1 failed, 911 passed` | muerto: `test_migration_creates_the_table_with_its_partial_index` |
| MG5 | G | `reservations.service_id` con `CASCADE` | `2 failed, 910 passed` | muerto: `test_table_columns_match_the_frozen_schema[reservations]`, `test_deleting_the_service_or_the_user_of_a_reservation_is_refused[TouristService]` |
| MG6 | G | `reservations.user_id` sin `ondelete` (`NO ACTION`) | `1 failed, 911 passed` | muerto: `test_table_columns_match_the_frozen_schema[reservations]` |
| MG7 | G | índice solo sobre `service_id` | `3 failed, 909 passed` | muerto: `test_live_reservation_index_compiles_with_its_where[postgresql]`, `test_live_reservation_index_compiles_with_its_where[sqlite]`, `test_another_date_or_another_service_is_independent` |
| MG8 | G | el `downgrade` no borra el tipo `reservation_status` | `1 failed, 911 passed` | muerto: `test_postgresql_downgrade_drops_the_status_type` |
| MG9 | G | `user_id` con `CASCADE` en la migración | `1 failed, 911 passed` | muerto: `test_postgresql_upgrade_creates_the_status_type_and_the_where_of_the_index` |
| MREG | G | `Reservation` fuera de `__all__` (corrido solo `tests/test_models_registry.py`) | `2 failed (solo ese archivo)` | muerto: `test_models_package_exports_every_model_defined_in_its_modules`, `test_exported_models_cover_every_table_in_metadata` |

## Regla de alcance

**Sí:** lo que nombra la decisión 1 de la adenda, el addendum, los dos README (contrato documentado) y el `PRAGMA` de
la suite (P6). **No:** ninguna ruta, schema, repositorio, servicio ni excepción de reservas; ningún campo nuevo en un
DTO; el segundo índice de la Adenda 2 (P5); la Unit of Work; el cliente; la versión; las filas viejas de
`audit_logs`; cualquier hallazgo fuera del ítem (→ Residuales).

## Fases

### Fase A — Addendum de ADR-0002 y ADR-0026 (la más pequeña; reescrita por E0, punto 2)
- **Archivos (2):** `docs/adr/0002-modelo-de-reservas.md`,
  `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md` (nuevo).
- **Cambios exactos:** añadir al final de ADR-0002 el texto del Anexo A, y crear ADR-0026 con el texto del Anexo A2.
  Los dos se copian literales: ya llevan la fecha (E0, punto 3). Nada más de ADR-0002 cambia.
- **Tests (RED primero):** no aplica (documentación). Comprobación: `git diff --stat` muestra solo líneas añadidas en
  ADR-0002 y `git status` un archivo nuevo en `docs/adr/`; `./venv/Scripts/python.exe scripts/check.py --no-tests`
  en verde.
- **Criterio de aceptación:** lo añadido a ADR-0002 es exactamente el Anexo A y ADR-0026 es exactamente el Anexo A2;
  `check_docs` sigue coherente.
- **Fuera de alcance:** el ADR de quién reserva (BE-70) y los de quién cancela (BE-71, BE-72); CONTEXT y backlog.
- **Commit:**
  ```
  docs(adr): fix the names of the booking schema and add ADR-0026

  ADR-0002 speaks of Package, package_id and PackageAvailabilityWindow;
  the code has TouristService and service_id. BE-19 builds the schema,
  so an addendum to ADR-0002 fixes the names first, together with how
  the rules that ADR already holds live in the database: the partial
  unique index with the same WHERE on PostgreSQL and SQLite,
  min_lead_days never below one, single dates as one-day windows and
  expires_at never empty.

  Two rules that ADR-0002 did not cover go to a new ADR, because an
  addendum cannot widen a decision (ADR-0009, point 3): a new package
  is born in date_ranges with no window while the existing ones stay
  in always, and deleting a package or a user never deletes its
  reservations (ON DELETE RESTRICT).

  The decision of ADR-0002 does not change (ADR-0009, point 2).

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — La columna se llama `party_size` (sin cambio de contrato)
- **Archivos (5):** `app/models/service.py`, `alembic/versions/b19a1c0f3e21_tourist_services_party_size.py` (nuevo),
  `tests/test_models_schema.py`, `tests/test_service_repository.py`, `tests/test_migration_party_size.py` (nuevo).
- **Antes de empezar (David, M0 de "Pasos de David"):** `alembic current` → `a64d0c2e7f15 (head)`; `alembic check` →
  `No new upgrade operations detected.`; conteo y valores de `max_capacity`.
- **Cambios exactos:** Anexo B. Modelo: `party_size: Mapped[int] = mapped_column()` y, solo hasta C,
  `max_capacity: Mapped[int] = synonym("party_size")` con su comentario. Migración escrita a mano con
  `batch_op.alter_column(..., new_column_name=...)` en las dos direcciones, nunca `add_column`/`drop_column`.
- **Tests (RED primero):** los tres archivos de tests sin tocar `app/` ni `alembic/`. Esperado: `7 failed, 860 passed,
  3 errors` (tabla de mediciones).
- **Criterio de aceptación:** compuerta en 0 con `870 passed`, cobertura ≥ 98,74 % (medido 98,75 %), mypy en 71
  archivos, `76 files already formatted`. SQL fuera de línea (Git Bash, sin base):
  `DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x ./venv/Scripts/python.exe -m alembic upgrade
  a64d0c2e7f15:b19a1c0f3e21 --sql` contiene `ALTER TABLE tourist_services RENAME max_capacity TO party_size;` y ningún
  `DROP COLUMN`; el handoff copia la salida. Mutantes MB1 y MB2 muertos.
- **Después del commit (David, M1, antes de la fase C).**
- **Fuera de alcance:** schemas, `app/main.py`, `tests/test_services.py`, `tests/test_audit.py` (fase C).
- **Commit:**
  ```
  refactor(services): rename the max_capacity column to party_size

  ADR-0002 renames the package's max_capacity to party_size: it is the
  number of people a package covers, not a quota. This commit moves the
  database and the model; the JSON of /servicios still says max_capacity
  until the next commit, which carries the breaking change.

  - alembic b19a1c0f3e21: renames the column in place (ALTER TABLE ...
    RENAME on PostgreSQL), never a drop and an add: the deployed
    databases hold packages and the column is NOT NULL. Autogenerate
    proposes the drop and the add, so the migration is written by hand.
  - app/models/service.py: party_size, still without an SQL type
    (ADR-0010, point 4). max_capacity stays as a synonym of it, only
    until the next commit, so the schemas and the service keep working.
  - tests: the frozen schema and the repository factory use party_size;
    a migration test seeds two packages and an image, and checks that
    the values and the image survive both directions, and that the
    PostgreSQL SQL is a RENAME with no DROP COLUMN.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — El JSON de `/servicios` dice `party_size` (cambio de contrato)
- **Archivos (5):** `app/models/service.py`, `app/schemas/service.py`, `app/main.py`, `tests/test_services.py`,
  `tests/test_audit.py`.
- **Antes de empezar:** la salida de M1 (David) está en la bitácora y coincide con lo esperado.
- **Cambios exactos:** Anexo C. Quitar el sinónimo y su import; las 4 líneas de `app/schemas/service.py`; la
  traducción de `app/main.py:49`. En tests, `max_capacity` → `party_size` en las 25 apariciones de
  `tests/test_services.py` (24 líneas) y la de `tests/test_audit.py:27`; ruff junta en una línea el `parametrize` de
  `tests/test_services.py:796-798`; y tres tests nuevos al final de `tests/test_services.py`.
- **Tests (RED primero):** solo los dos archivos de tests. Esperado: `30 failed, 843 passed`.
- **Criterio de aceptación:** compuerta en 0 con `873 passed`, ≥ 98,74 % (medido 98,74 %), mypy 71; `grep -rn
  "max_capacity" app` → 0 líneas. MC1 muerto; MC2 vivo y declarado (solo cambia un texto en español, que AGENTS §5
  prohíbe afirmar).
- **Fuera de alcance:** el cliente (FE-21), los README (D), la versión (ADR-0025), las filas viejas de auditoría (P7).
- **Commit:**
  ```
  feat(services)!: call the package group size party_size in the API

  The JSON of /servicios now says party_size where it said max_capacity,
  in the create and update bodies and in every package answer, with the
  same validation (greater than 0, at most 30). There is no alias: the
  old key is gone (BE-65 left aliases for backlog P2).

  - app/schemas/service.py: ServiceBase, ServiceListResponse,
    ServiceDetailResponse and ServiceUpdate rename the field.
  - app/models/service.py: the max_capacity synonym of the previous
    commit goes away.
  - app/main.py: the 422 handler names the field "tamaño del grupo".
  - tests: every package test sends and reads party_size; three new
    ones pin the break: a create with max_capacity is a 422 that stores
    nothing, an update with only max_capacity changes nothing and
    leaves no audit row, and the OpenAPI of the four package schemas
    names party_size and never max_capacity.

  Audit rows written before this commit keep the key max_capacity; they
  are not migrated (ADR-0021, point 7).

  BREAKING CHANGE: /servicios reads and writes party_size instead of
  max_capacity. A client that still sends max_capacity gets a 422 when
  creating a package, and on an update the key is ignored with a 200.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — Los README muestran `party_size`
- **Archivos (2):** `README.md`, `README.es.md`.
- **Cambios exactos:** Anexo D (la línea `"max_capacity": 15,` del ejemplo de `/servicios/` en cada uno).
- **Tests (RED primero):** no aplica (documentación fuera de `check_docs`). Comprobación: `grep -n "max_capacity"
  README.md README.es.md` → 0.
- **Criterio de aceptación:** compuerta en 0 con `873 passed` (sin cambios).
- **Fuera de alcance:** el resto de los README.
- **Commit:**
  ```
  docs(readme): show party_size in the /servicios payload example

  The previous commit renamed max_capacity to party_size in the JSON of
  /servicios; both READMEs still showed the old key in their example.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — La suite activa las claves foráneas de SQLite
- **Archivos (2):** `tests/conftest.py`, `tests/test_fixtures_contract.py`.
- **Cambios exactos:** Anexo E. Un oyente `connect` sobre `engine_test.sync_engine` que ejecuta `PRAGMA
  foreign_keys=ON` (solo el motor de la suite, P6); cuatro tests de contrato.
- **Tests (RED primero):** solo `tests/test_fixtures_contract.py`. Esperado: `3 failed, 874 passed`.
- **Criterio de aceptación:** compuerta en 0 con `877 passed`, ≥ 98,74 %; ME1 (quitar el `PRAGMA`) muerto.
- **Fuera de alcance:** los motores propios de los tests de migración; `app/` (la base de producción, PostgreSQL,
  siempre aplica las claves foráneas).
- **Commit:**
  ```
  test(fixtures): enforce foreign keys on the suite's SQLite engine

  SQLite ignores FOREIGN KEY clauses unless each connection turns them
  on, so the suite accepted a row that points at no row and never ran an
  ON DELETE rule. BE-19 adds tables whose ON DELETE rules matter (a
  reservation must outlive its package and its user), and their tests
  need the database to enforce them, as PostgreSQL does.

  - tests/conftest.py: a connect listener on the suite's engine runs
    PRAGMA foreign_keys=ON; with the StaticPool it is one connection,
    shared by the test's session and by every request's session.
  - tests/test_fixtures_contract.py: an image of a stored package is
    kept; one of a missing package is refused by the test's session and
    by a request's session; deleting a package row deletes its images in
    the database.

  Measured before this commit: none of the 866 existing tests fails with
  the PRAGMA on.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase F — Cuándo se puede reservar un paquete: modo, antelación y franjas
- **Archivos (5):** `app/models/service.py`, `app/models/__init__.py`,
  `alembic/versions/b19b2d4e6a10_tourist_services_availability.py` (nuevo), `tests/test_models_schema.py`,
  `tests/test_service_availability_schema.py` (nuevo).
- **Cambios exactos:** Anexo F. `AvailabilityMode`; en `TouristService`, la `CHECK` en `__table_args__`,
  `availability_mode` (`server_default` `date_ranges`) y `min_lead_days` (`server_default` `"1"`);
  `ServiceAvailabilityWindow` con su `CHECK` y su clave `CASCADE`; exportado en `__all__`. Migración: crea el tipo,
  añade
  las dos columnas y la `CHECK` en un `batch_alter_table`, el `UPDATE` a `always` (P2), crea la tabla de franjas; el
  `downgrade` deshace todo y borra el tipo.
- **Tests (RED primero):** los dos archivos de tests. Esperado: `5 failed, 874 passed, 1 error` (con
  `--continue-on-collection-errors`; sin esa opción pytest se detiene en el error de recogida).
- **Criterio de aceptación:** compuerta en 0 con `893 passed`, ≥ 98,74 % (medido 98,76 %), mypy 72, `77 files`. SQL
  fuera de línea de `b19a1c0f3e21:b19b2d4e6a10` con las líneas del Análisis, punto 4; el handoff lo copia. Mutantes
  MF1–MF9 muertos (P2 explica MF2 y la alternativa ALT5A).
- **Después del commit (David, M2, antes de la fase G).**
- **Fuera de alcance:** ningún DTO ni ruta lee o escribe estos campos (BE-73); sin relación ORM a las franjas.
- **Commit:**
  ```
  feat(services): add availability mode, lead time and availability windows

  ADR-0002 lets a package be booked any day or only inside date ranges,
  never on the same day. This commit adds that to the schema; no route
  reads or writes it yet (backlog BE-73).

  - app/models/service.py: AvailabilityMode (always, date_ranges) and
    two columns on TouristService: availability_mode, whose database
    default is date_ranges, so a new package has no dates and cannot be
    booked until its windows exist; and min_lead_days, 1 by default,
    with a CHECK that keeps it at 1 or more. ServiceAvailabilityWindow:
    both ends included, so a single date is a one-day window; a CHECK
    refuses an end before the start; overlaps are allowed; deleting the
    package deletes its windows (ON DELETE CASCADE).
  - alembic b19b2d4e6a10: creates the availability_mode type, adds both
    columns and the CHECK, sets every package it finds to always (they
    were bookable any day), and creates the windows table. Downgrade
    drops all of it and the type.
  - tests: the frozen schema gains the columns, the table, the enum and
    the CHECK constraints; the new tests cover the defaults, both CHECKs,
    overlapping and single-day windows, the cascade, what the migration
    leaves in old and later rows, and its PostgreSQL SQL.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase G — La tabla `reservations`: una reserva viva por paquete y fecha
- **Archivos (5):** `app/models/reservation.py` (nuevo), `app/models/__init__.py`,
  `alembic/versions/b19c3f5a7b32_reservations.py` (nuevo), `tests/test_models_schema.py`,
  `tests/test_reservations_schema.py` (nuevo).
- **Antes de empezar:** la salida de M2 (David) está en la bitácora y coincide con lo esperado.
- **Cambios exactos:** Anexo G. `ReservationStatus` y `Reservation` (columnas de ADR-0002, P9), el índice con la misma
  condición en los dos dialectos (constante `_HOLDS_ITS_DATE`), claves `RESTRICT`; exportado en `__all__`. En
  `test_models_schema.py`, `FrozenColumn` gana `onupdate` y se congela el DDL del índice en `[postgresql]` y `[sqlite]`.
- **Tests (RED primero):** los dos archivos de tests. Esperado: `5 failed, 891 passed, 1 error` (con
  `--continue-on-collection-errors`).
- **Criterio de aceptación:** compuerta completa en 0 con `912 passed`, ≥ 98,74 % (medido 98,78 %), mypy 74,
  `79 files`, `4 kept`. SQL fuera de línea `a64d0c2e7f15:head` y `head:a64d0c2e7f15` con los fragmentos del Análisis.
  Mutantes MG1–MG9, ME1G y MREG muertos (Análisis, punto 7).
- **Después del commit (David, M3 y M4, antes del PR).**
- **Fuera de alcance:** crear, listar o cancelar reservas; el índice "una `pending` por turista" (P5); fábricas en
  `conftest.py`.
- **Commit:**
  ```
  feat(reservations): add the reservations table, one live booking per date

  ADR-0002: a package can be booked at most once per date, and the
  database enforces it. This commit adds the table and that guarantee;
  nothing writes reservations yet (backlog BE-70).

  - app/models/reservation.py: ReservationStatus (pending, confirmed,
    cancelled, expired) and Reservation, with the price and party size
    copied at booking time and expires_at for the payment window. The
    partial unique index uq_reservation_active_service_date covers
    (service_id, reservation_date) while the status is pending or
    confirmed, with the same WHERE for PostgreSQL and SQLite, so the
    suite enforces it too (backlog BE-31). Both foreign keys are ON
    DELETE RESTRICT: deleting a package or a user never deletes its
    reservations.
  - alembic b19c3f5a7b32: creates the table, its reservation_status
    type and both indexes; downgrade drops them and the type.
  - tests: the frozen schema gains the table, the enum, updated_at's
    onupdate and the index DDL on both dialects; the new tests cover a
    second live booking refused, cancelled and expired ones freeing the
    date, the RESTRICT keys, and the migration on SQLite and in its
    PostgreSQL SQL.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David contra PostgreSQL (`cmd`, aviso 1 de la adenda)

Desde `C:\projects\ecotur-asoprado`, con su PostgreSQL local 16 (`ecotur_postgres`, usuario `postgres`, base
`ecotur_db`; bitácora 28 nov) y su `.env` apuntando a él. Primer comando de la ventana (una macro de `cmd`; si no se
quiere, se escribe el comando entero donde dice `Q`):

```
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

Las salidas de `alembic` las mide este plan en SQLite; **las de `psql` son lo esperado, dicho de
memoria** (texto exacto por confirmar): lo que importa está marcado. Cada salida, literal, a la bitácora y al handoff de
la fase. Si una no coincide, se detiene y se avisa.

**M0 — antes de la fase B (código de `develop`, sin ninguna fase aplicada):**

| Comando | Esperado |
|---|---|
| `venv\Scripts\python.exe -m alembic current` | `a64d0c2e7f15 (head)` |
| `venv\Scripts\python.exe -m alembic check` | `No new upgrade operations detected.` |
| `Q "SELECT count(*) FROM tourist_services;"` | `N` (el 28 nov eran **6**); se anota |
| `Q "SELECT id, max_capacity FROM tourist_services ORDER BY id;"` | N filas; se guardan para M1 |

**M1 — después del commit de B, antes de C:**

| Comando | Esperado |
|---|---|
| `venv\Scripts\python.exe -m alembic check` | `FAILED: Target database is not up to date.` (medido en SQLite: el código ya va por delante de la base) |
| `venv\Scripts\python.exe -m alembic upgrade head` | `Running upgrade a64d0c2e7f15 -> b19a1c0f3e21, tourist_services: max_capacity renamed to party_size, every value kept (BE-19)` |
| `Q "SELECT id, party_size FROM tourist_services ORDER BY id;"` | **las mismas N filas y valores que en M0** |
| `Q "SELECT column_name FROM information_schema.columns WHERE table_name = 'tourist_services' AND column_name IN ('max_capacity', 'party_size');"` | solo `party_size` |
| `venv\Scripts\python.exe -m alembic check` | `No new upgrade operations detected.` |
| `venv\Scripts\python.exe -m alembic current` | `b19a1c0f3e21 (head)` |

**M2 — después del commit de F, antes de G:**

| Comando | Esperado |
|---|---|
| `venv\Scripts\python.exe -m alembic upgrade head` | `Running upgrade b19a1c0f3e21 -> b19b2d4e6a10, …` (y la de B si C, D o E se aplicaron sin subir) |
| `Q "SELECT availability_mode, min_lead_days, count(*) FROM tourist_services GROUP BY 1, 2;"` | **una fila: `always \| 1 \| N`** |
| `Q "INSERT INTO tourist_services (name, category, base_price, party_size, is_available) VALUES ('Paquete Creado Despues De BE19', 'otro', 50000, 2, false) RETURNING id, availability_mode, min_lead_days;"` | **`<id> \| date_ranges \| 1`** |
| `Q "UPDATE tourist_services SET min_lead_days = 0 WHERE name = 'Paquete Creado Despues De BE19';"` | `ERROR: new row for relation "tourist_services" violates check constraint "ck_tourist_services_min_lead_days_at_least_one"` |
| `Q "DELETE FROM tourist_services WHERE name = 'Paquete Creado Despues De BE19';"` | `DELETE 1` |
| `Q "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE contype = 'c' ORDER BY conname;"` | 3 filas: `ck_service_availability_windows_end_not_before_start \| CHECK ((end_date >= start_date))`, `ck_tourist_services_min_lead_days_at_least_one \| CHECK ((min_lead_days >= 1))`, `ck_users_email_lowercase \| …` |
| `Q "SELECT enum_range(NULL::availability_mode);"` | `{always,date_ranges}` |
| `venv\Scripts\python.exe -m alembic check` | `No new upgrade operations detected.` |

**M3 — después del commit de G, antes del PR:**

| Comando | Esperado |
|---|---|
| `venv\Scripts\python.exe -m alembic upgrade head` | `Running upgrade b19b2d4e6a10 -> b19c3f5a7b32, reservations: one service, one date, one live reservation (BE-19)` |
| `Q "SELECT indexdef FROM pg_indexes WHERE tablename = 'reservations' ORDER BY indexname;"` | 2 filas; **la de `uq_reservation_active_service_date` es `CREATE UNIQUE INDEX … (service_id, reservation_date) WHERE …` con `pending` y `confirmed`** (PostgreSQL la reescribe, probablemente como `(status = ANY (ARRAY['pending'::reservation_status, 'confirmed'::reservation_status]))`) |
| `Q "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = 'reservations'::regclass AND contype = 'f' ORDER BY conname;"` | 2 filas, las dos con **`ON DELETE RESTRICT`** |
| `Q "SELECT enum_range(NULL::reservation_status);"` | `{pending,confirmed,cancelled,expired}` |
| `Q "INSERT INTO reservations (service_id, user_id, reservation_date, status, total_amount, party_size_snapshot, expires_at) SELECT (SELECT min(id) FROM tourist_services), (SELECT min(id) FROM users), DATE '2027-06-20', 'pending', 50000, 2, now() + interval '30 minutes';"` | `INSERT 0 1` |
| el mismo `INSERT` otra vez | **`ERROR: duplicate key value violates unique constraint "uq_reservation_active_service_date"`** y `DETAIL: Key (service_id, reservation_date)=(…, 2027-06-20) already exists.` `(backlog BE-31)` |
| `Q "UPDATE reservations SET status = 'cancelled';"` y el mismo `INSERT` | `UPDATE 1` y **`INSERT 0 1`** (la cancelada libera la fecha) |
| `Q "BEGIN; DELETE FROM tourist_services WHERE id = (SELECT min(id) FROM tourist_services); ROLLBACK;"` | **`ERROR: update or delete on table "tourist_services" violates foreign key constraint … on table "reservations"`**. Va dentro de una transacción que se deshace (E0, punto 5): no borra nada en ningún caso. Si en vez del error saliera `ROLLBACK`, la clave no protege: se detiene y se avisa |
| `Q "DELETE FROM reservations;"` | `DELETE 2` (deja la tabla vacía) |
| `venv\Scripts\python.exe -m alembic check` | `No new upgrade operations detected.` |
| `venv\Scripts\python.exe -m alembic downgrade a64d0c2e7f15` | tres `Running downgrade …` (G, F, B) |
| `Q "SELECT typname FROM pg_type WHERE typname IN ('availability_mode', 'reservation_status');"` | **`(0 rows)`**: los tipos se borraron (aviso 4) |
| `Q "SELECT id, max_capacity FROM tourist_services ORDER BY id;"` | **las mismas N filas y valores que en M0** |
| `venv\Scripts\python.exe -m alembic upgrade head`, luego `… alembic current` y `… alembic check` | tres `Running upgrade …`; `b19c3f5a7b32 (head)`; `No new upgrade operations detected.` |

**M4 — la migración contra un volcado de `staging` del mismo día** (aviso 1; comando de volcado de la bitácora
`2026-11-28`; el volcado tiene el correo y el hash del superadmin de `staging`: fuera del repo):

| Comando | Esperado |
|---|---|
| `docker run --rm -it -e PGSSLMODE=require -v C:\projects\ecotur-dumps:/dump postgres:16 pg_dump -h srv-db-ecoturasoprado-shared.postgres.database.azure.com -p 5432 -U db_ecotur_admin -d db_ecotur_stg --no-owner --no-privileges -Fc -f /dump/stg-AAAA-MM-DD.dump` | pide la contraseña; sin más salida |
| `docker run -d --name be19-stg -e POSTGRES_PASSWORD=be19local -p 5433:5432 -v C:\projects\ecotur-dumps:/dump postgres:16` | el id del contenedor |
| `docker exec be19-stg createdb -U postgres stg` | sin salida (si dice que el servidor no acepta conexiones, esperar unos segundos y repetir) |
| `docker exec be19-stg pg_restore -U postgres -d stg --no-owner --no-privileges /dump/stg-AAAA-MM-DD.dump` | sin errores |
| `set DATABASE_URL=postgresql+asyncpg://postgres:be19local@localhost:5433/stg` | (la variable de entorno manda sobre `.env`, ADR-0013) |
| `venv\Scripts\python.exe -m alembic current` | la cabeza de `staging` (se anota; si no es `a64d0c2e7f15`, el `upgrade` aplica también las que falten) |
| `docker exec be19-stg psql -U postgres -d stg -c "SELECT count(*) FROM tourist_services;"` | el 30 nov `staging` no tenía paquetes conocidos: se anota el número |
| `venv\Scripts\python.exe -m alembic upgrade head` | los `Running upgrade …` hasta `b19c3f5a7b32` |
| `docker exec be19-stg psql -U postgres -d stg -c "SELECT count(*) FROM tourist_services WHERE availability_mode = 'always';"` | el número anterior. **Decisión 5: en `staging` no debe quedar ninguno en `always`**; si no es 0, se detiene y decide David (borrar y crear de nuevo esos paquetes) |
| `venv\Scripts\python.exe -m alembic check` | `No new upgrade operations detected.` |
| `set DATABASE_URL=` y `docker rm -f be19-stg` | la variable desaparece de esa ventana; el contenedor se borra |

## Verificación final

Sobre el árbol con las siete fases, Git Bash, desde la raíz. Los números se midieron en la copia final (los de `git`
no: las copias no tienen `.git`) y cuentan el texto literal que dictan los Anexos.

```bash
# 1. max_capacity → 22 líneas: la migración histórica (1), la del renombrado (5), su test (8) y los tests de C que
#    envían la clave vieja a propósito (8, tests/test_services.py). En app/ → 0
grep -rn "max_capacity" app tests alembic --include=*.py | wc -l
grep -rn "max_capacity" app --include=*.py | wc -l
grep -n "max_capacity" README.md README.es.md | wc -l            # → 0
# 2. Índice parcial en los dos dialectos → 4 (modelo 2, migración 2)
grep -rnE "postgresql_where|sqlite_where" app alembic --include=*.py | wc -l
# 3. A3 fuera de alcance: los commit() de los repositorios no cambian → 6
grep -rn "commit()" app/repositories | wc -l
# 4. Sin excepción ni registro nuevo → 3 líneas (107, 121, 153) y 11 clases, como antes
grep -n "_DOMAIN_ERROR_STATUS\|HTTP_409" app/main.py | wc -l
grep -c "^class " app/core/exceptions.py
# 5. Sin router nuevo → 3
grep -n "include_router" app/main.py | wc -l
# 6. Ningún DTO, servicio, repositorio, ruta ni core conoce lo nuevo → 0
grep -rnE "availability_mode|min_lead_days|party_size_snapshot|AvailabilityWindow|Reservation" app/schemas app/services app/repositories app/api app/core | wc -l
# 7. party_size en app → 7 líneas: main.py 1, reservation.py 1 (party_size_snapshot), models/service.py 1, schemas 4
grep -rn "party_size" app --include=*.py | wc -l
# 8. Modelos exportados → los seis nombres
DATABASE_URL=sqlite+aiosqlite:///:memory: ./venv/Scripts/python.exe -c "import app.models; print(app.models.__all__)"
#    → ['AuditLog', 'Reservation', 'ServiceAvailabilityWindow', 'ServiceImage', 'TouristService', 'User']
# 9. Una sola cabeza, y una sola migración desciende de a64d0c2e7f15 → b19c3f5a7b32 (head); 1
DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x ./venv/Scripts/python.exe -m alembic heads
grep -l "down_revision.*'a64d0c2e7f15'" alembic/versions/*.py | wc -l
# 10. La migración histórica no cambió → sin salida
git diff 01f8ca6 HEAD -- alembic/versions/a0f621304d75_init_esquema_inicial_limpio.py
# 11. Claves foráneas activas solo en el motor de la suite → 1 (tests/conftest.py)
grep -rn "PRAGMA foreign_keys" app tests --include=*.py | wc -l
# 12. noqa de D2 → 6 (eran 4)
grep -rn "noqa: UP042" app | wc -l
# 13. Alcance → 23 archivos: los 20 del diff entre copias, docs/adr/0002-modelo-de-reservas.md, ADR-0026 (E0, punto 2)
#     y docs/adr/0009-addenda-a-adr-aceptados.md (E1)
git diff --name-only 01f8ca6 HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 14. Compuerta → exit 0; 912 passed; cobertura ≥ 98,74 % (medido 98,78 %); ruff 0 en 79; mypy 0 en 74; 4 kept
./venv/Scripts/python.exe scripts/check.py
```

Y los pasos M0–M4 de David, con su salida en la bitácora.

## Residuales

- **R1 — Nota para la fila BE-70 (Adenda 2, P5):** si la regla "una `pending` por turista" también la garantiza la
  base, el índice único parcial `(user_id) WHERE status = 'pending'` lo crea BE-70 en su migración, junto a la regla y
  a la expiración por usuario; la tabla llega vacía. Destino: `docs/backlog.md`, fila BE-70.
- **R2 — Nota para la fila BE-73 (P7):** la fila `CREATE` de un paquete se arma con los campos de `ServiceCreate`
  (`app/services/tourist_services_service.py:72`); cuando BE-73 añada `availability_mode` y las franjas al DTO, entran
  en la fila sin más, y hasta entonces un alta no registra su `date_ranges`. Destino: fila BE-73.
- **R3 — D2 crece:** `AvailabilityMode` y `ReservationStatus` llevan `# noqa: UP042 (backlog D2)` como los enums
  existentes; D2 pasa de 4 a 6 `noqa` (medido). Destino: nota en la fila D2.
- **R4 — Índice redundante sobre cada clave primaria:** las seis tablas declaran `index=True` en `id`
  (`ix_<tabla>_id`), que duplica el índice de la clave primaria; las dos tablas nuevas siguen la costumbre por
  coherencia. Destino sugerido: fila nueva en `B-FUTURO`, Baja, si David la quiere.
- **R5 — Viñeta de AGENTS §3 (aviso 10):** propuesta, la commitea David tras la última auditoría: "**Reservas
  (ADR-0002, su addendum y ADR-0026):** el índice único parcial lleva `postgresql_where` y `sqlite_where` con la misma
  condición; las claves de `reservations` son `ON DELETE RESTRICT`; la suite corre con `PRAGMA foreign_keys=ON`."
- **R6 — `alembic check` con el `WHERE` del índice contra PostgreSQL** no se midió (solo SQLite); M3 lo cubre. Si
  diera operaciones, es hallazgo para la auditoría, no para corregir de paso.

## Referencias

Context7 no conectó en esta sesión: ninguna se contrastó hoy con la documentación; las versiones son las del venv y
lo que se usa se midió en las copias.

- SQLAlchemy 2.0.48 · `Index(..., postgresql_where=, sqlite_where=)` (índices parciales):
  https://docs.sqlalchemy.org/en/20/dialects/postgresql.html#partial-indexes y
  https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#partial-indexes
- SQLAlchemy 2.0.48 · `synonym()` (fase B): https://docs.sqlalchemy.org/en/20/orm/mapped_attributes.html#synonyms
- SQLAlchemy 2.0.48 · `CheckConstraint`, `ForeignKey(ondelete=)`:
  https://docs.sqlalchemy.org/en/20/core/constraints.html
- SQLAlchemy 2.0.48 · claves foráneas de SQLite con un oyente `connect`:
  https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#foreign-key-support
- Alembic 1.18.4 · modo batch para SQLite (`batch_alter_table`): https://alembic.sqlalchemy.org/en/latest/batch.html
- Alembic 1.18.4 · lo que autogenerate no detecta (renombrados de columna; `CHECK`):
  https://alembic.sqlalchemy.org/en/latest/autogenerate.html#what-does-autogenerate-detect-and-what-does-it-not-detect
- Alembic 1.18.4 · modo fuera de línea (`--sql`, `as_sql`): https://alembic.sqlalchemy.org/en/latest/offline.html
- PostgreSQL 16 · índices parciales: https://www.postgresql.org/docs/16/indexes-partial.html; `ON DELETE RESTRICT`
  frente a `NO ACTION`: https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-FK
- SQLite · `PRAGMA foreign_keys`: https://www.sqlite.org/foreignkeys.html; índices parciales:
  https://www.sqlite.org/partialindex.html

## Anexo A — texto del addendum de ADR-0002 (fase A; reescrito por E0, punto 2)

Se añade al final de `docs/adr/0002-modelo-de-reservas.md`, sin tocar nada de lo anterior (ADR-0009, punto 1). La
fecha ya está escrita (E0, punto 3): la fase A lo copia literal.

```markdown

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
```

## Anexo A2 — texto de ADR-0026 (fase A; añadido por E0, punto 2)

Archivo nuevo `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`, con este texto literal.

```markdown
# ADR-0026 — Un paquete nuevo nace sin fechas, y borrar un paquete o un usuario nunca borra sus reservas

- **Estado:** aceptado (David, 1 dic 2026, al aprobar el plan de BE-19 con E0)
- **Propuesta:** sesión Mentor (1 dic 2026), con los dos puntos que `plan-redactor` había escrito para el addendum de
  ADR-0002 y las decisiones 5 y 9 de David en la adenda de la verificación (30 nov 2026)
- **Ubicación en el repo:** `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`
- **Origen:** backlog BE-19; `docs/deuda/BE-19/verificacion.md` (adenda, decisiones 5 y 9); `docs/deuda/BE-19/plan.md`
  (P2, P3 y E0). Relación: ADR-0002 (lo complementa: no cambia ni contradice ninguno de sus puntos), ADR-0009 (punto
  3: un addendum no amplía el alcance de un ADR; por eso esto no va en el addendum de ADR-0002), ADR-0018
  (precedente: un caso que el ADR anterior no trataba es un ADR nuevo), backlog BE-73 (registrar las franjas).

## Contexto

ADR-0002 define dos modos de disponibilidad, `always` y `date_ranges`, y no dice en cuál nace un paquete. Tampoco dice
qué pasa con una reserva si se borra la fila de su paquete o la de su usuario. BE-19 crea el esquema y tiene que
escribir las dos cosas en la base. Hasta BE-19 todo paquete se podía reservar cualquier día, porque no existía otra
cosa. La aplicación borra de forma lógica (`deleted_at`): ningún código de `app/` borra filas de paquetes ni de
usuarios.

## Decisión

1. **Un paquete nuevo nace en `date_ranges` y sin franjas:** no se puede reservar ningún día hasta que alguien
   registre sus fechas `(backlog BE-73)`. `date_ranges` es el valor por defecto de la columna en la base.
2. **Los paquetes que existían cuando llegó el esquema quedan en `always`,** y son los únicos: la migración
   `b19b2d4e6a10` pone en `always` toda fila que encuentra, en cualquier base.
3. **Borrar la fila de un paquete o de un usuario nunca borra sus reservas.** Las dos claves foráneas de
   `reservations` son `ON DELETE RESTRICT`: la base rechaza el borrado de un paquete o de un usuario que tenga alguna
   reserva, en cualquier estado.
4. **Las franjas y las imágenes de un paquete sí se borran con él** (`ON DELETE CASCADE`): no valen nada sin su
   paquete.

## Consecuencias

- Un paquete no se vende por descuido: quien lo crea tiene que decir cuándo se ofrece. Hasta BE-73, un paquete nuevo
  no se puede reservar y sus fechas solo se registran por SQL.
- Antes de promover a un entorno la migración `b19b2d4e6a10` se cuentan sus paquetes: los que encuentre quedan
  reservables cualquier día. David no quiere ninguno así en `staging`.
- Una reserva conserva siempre a qué paquete y a qué usuario pertenece: lo necesitan su consulta
  `(backlog BE-17)` y la revisión de una reclamación.
- **Lo que `RESTRICT` no hace** (observación de David, 1 dic 2026): no impide borrar la fila de un paquete o de un
  usuario que no tenga reservas, y las imágenes y las franjas de ese paquete se van con él. La regla protege a la
  reserva, no al paquete. Que nada se borre de verdad es una regla de la aplicación (borrado lógico), no de la base.
- Impedir en la base todo borrado físico pediría que la cuenta con la que la aplicación se conecta no tuviera
  permiso para borrar. No se midió ni se adopta en el MVP `(backlog BE-79)`: ninguna ruta borra filas, y quien entra
  a la base con la cuenta de administración puede deshacer cualquier defensa que viva en ella.

## Alternativas consideradas

1. **Que un paquete nuevo nazca en `always`.** Rechazada por David: un paquete recién creado quedaría a la venta
   todos los días sin que nadie lo hubiera decidido.
2. **Dejar en `date_ranges` también los paquetes que ya existían.** No elegida (decisión 5 de la adenda): dejarían
   de poder reservarse al migrar.
3. **`ON DELETE CASCADE` en las claves de `reservations`.** Rechazada: un borrado por SQL se llevaría reservas,
   también las pagadas, sin dejar rastro.
4. **`ON DELETE SET NULL`.** Rechazada: la reserva perdería de quién y de qué era, y las dos claves tendrían que
   admitir vacío.
5. **No escribir `ON DELETE`.** No elegida: no dice la intención; el esquema congelado de la suite distingue las dos
   formas.
6. **Escribir estas reglas en el addendum de ADR-0002** (propuesta inicial del plan). Rechazada por David: ADR-0009,
   punto 3.

## Evidencia

- `docs/deuda/BE-19/plan.md`, medido por `plan-redactor` en copias del repositorio (SQLite, con las claves foráneas
  activas): tras la migración, los paquetes previos quedan `('always', 1)` y uno insertado después
  `('date_ranges', 1)`; borrar la fila de un paquete o de un usuario con una reserva da `IntegrityError` y deja las
  dos filas; borrar un paquete borra sus franjas. Mutantes MF1, MF3, MF7, MG5, MG6 y MG9, muertos.
- Sesión Mentor (1 dic 2026, Linux, copias del repositorio): los Anexos del plan aplican y la compuerta final da
  `912 passed`; `grep` de `session.delete` y `db.delete` en `app/`, sin ninguna línea.
- En PostgreSQL 16 no se midió al escribir este ADR: lo miden los pasos M2 y M3 del plan, que corre David, con su
  salida en la bitácora del día en que los ejecuta.
```

## Anexos B a G — cambios exactos de cada fase

Cada anexo es el diff entre la copia medida de la fase anterior y la de esta fase (contexto de 2 líneas). Los archivos nuevos van enteros. Las tres migraciones se escriben a mano con este texto; si el hook las reformatea `(backlog AF-18)`, se restauran byte a byte y el handoff lo declara.

### Anexo B — fase B (columna)

```diff
diff --git a/alembic/versions/b19a1c0f3e21_tourist_services_party_size.py b/alembic/versions/b19a1c0f3e21_tourist_services_party_size.py
new file mode 100644
--- /dev/null
+++ b/alembic/versions/b19a1c0f3e21_tourist_services_party_size.py
@@ -0,0 +1,34 @@
+"""tourist_services: max_capacity renamed to party_size, every value kept (BE-19)
+
+Revision ID: b19a1c0f3e21
+Revises: a64d0c2e7f15
+Create Date: 2026-12-01 14:00:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b19a1c0f3e21'
+down_revision: Union[str, Sequence[str], None] = 'a64d0c2e7f15'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+
+def upgrade() -> None:
+    """Renames tourist_services.max_capacity to party_size; every value stays (ADR-0002).
+
+    A rename, never a drop and an add: the deployed databases hold packages and the column is
+    NOT NULL. batch_alter_table emits ALTER TABLE ... RENAME on PostgreSQL; on SQLite, where the
+    suite runs this function, it rebuilds the table and copies its rows.
+    """
+    with op.batch_alter_table('tourist_services') as batch_op:
+        batch_op.alter_column('max_capacity', new_column_name='party_size')
+
+
+def downgrade() -> None:
+    """Renames party_size back to max_capacity; every value stays."""
+    with op.batch_alter_table('tourist_services') as batch_op:
+        batch_op.alter_column('party_size', new_column_name='max_capacity')
diff --git a/app/models/service.py b/app/models/service.py
--- a/app/models/service.py
+++ b/app/models/service.py
@@ -4,5 +4,5 @@
 
 from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
-from sqlalchemy.orm import Mapped, mapped_column, relationship
+from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym
 from sqlalchemy.sql import func
 
@@ -40,5 +40,8 @@
     )
     base_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
-    max_capacity: Mapped[int] = mapped_column()
+    party_size: Mapped[int] = mapped_column()
+    # Only until the next commit, which renames the key of the /servicios JSON (BE-19): the
+    # schemas and the service still read and write max_capacity.
+    max_capacity: Mapped[int] = synonym("party_size")
     is_available: Mapped[bool] = mapped_column(default=False)
     created_at: Mapped[datetime | None] = mapped_column(
diff --git a/tests/test_migration_party_size.py b/tests/test_migration_party_size.py
new file mode 100644
--- /dev/null
+++ b/tests/test_migration_party_size.py
@@ -0,0 +1,134 @@
+"""Tests for the BE-19 rename: tourist_services.max_capacity becomes party_size, values kept.
+
+The migration runs on a SQLite database of its own, as in test_migration_verification_sent_at.py:
+the packages are written with the full schema, the downgrade puts the old name back and the
+upgrade renames the column again, so the test reads what the rename leaves in existing rows. A
+drop and an add would lose them: ADR-0002 renames the column because its meaning changed, not
+its data. The SQL for PostgreSQL is checked too, written by Alembic without a database.
+"""
+
+import io
+import runpy
+from collections.abc import Iterator
+from decimal import Decimal
+from pathlib import Path
+
+import pytest
+from alembic.migration import MigrationContext
+from alembic.operations import Operations
+from sqlalchemy import Connection, create_engine, inspect, text
+from sqlalchemy.orm import Session
+
+from app.db.database import Base
+from app.models.service import ServiceImage, TouristService
+
+MIGRATION = (
+    Path(__file__).resolve().parents[1]
+    / "alembic"
+    / "versions"
+    / "b19a1c0f3e21_tourist_services_party_size.py"
+)
+STORED = [("Paquete Para Una Sola Persona", 1), ("Paquete Para Un Grupo Grande", 12)]
+
+
+def _migrate(connection: Connection, step: str) -> None:
+    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
+    migration = runpy.run_path(str(MIGRATION))
+    with Operations.context(MigrationContext.configure(connection)):
+        migration[step]()
+
+
+def _columns(connection: Connection) -> dict[str, bool]:
+    """Maps each column of tourist_services to whether it admits NULL."""
+    columns = inspect(connection).get_columns("tourist_services")
+    return {column["name"]: column["nullable"] for column in columns}
+
+
+def _sizes(connection: Connection, column: str) -> list[tuple[str, int]]:
+    """Reads each package's name and the value of the given column, in insertion order."""
+    rows = connection.execute(text(f"SELECT name, {column} FROM tourist_services ORDER BY id"))
+    return [(name, size) for name, size in rows]
+
+
+@pytest.fixture
+def pre_migration_db() -> Iterator[Connection]:
+    """A SQLite database of its own with two packages and one image, before the rename."""
+    engine = create_engine("sqlite://")
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            packages = [
+                TouristService(name=name, base_price=Decimal("50000.00"), party_size=size)
+                for name, size in STORED
+            ]
+            session.add_all(packages)
+            session.flush()
+            session.add(ServiceImage(service_id=packages[1].id, image_url="https://x.test/a.jpg"))
+            session.commit()
+        _migrate(connection, "downgrade")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_rename_keeps_every_value_under_the_new_name(pre_migration_db: Connection) -> None:
+    """Happy path: party_size holds each package's old max_capacity, and stays NOT NULL."""
+    assert _sizes(pre_migration_db, "max_capacity") == STORED
+
+    _migrate(pre_migration_db, "upgrade")
+
+    columns = _columns(pre_migration_db)
+    assert "max_capacity" not in columns
+    assert columns["party_size"] is False
+    assert _sizes(pre_migration_db, "party_size") == STORED
+
+
+def test_rename_keeps_each_image_on_its_package(pre_migration_db: Connection) -> None:
+    """Edge case: the rebuilt table keeps its ids, so the image still points at its package."""
+    _migrate(pre_migration_db, "upgrade")
+
+    rows = pre_migration_db.execute(
+        text(
+            "SELECT tourist_services.name FROM service_images "
+            "JOIN tourist_services ON tourist_services.id = service_images.service_id"
+        )
+    )
+    assert list(rows.scalars()) == ["Paquete Para Un Grupo Grande"]
+
+
+def test_downgrade_puts_the_old_name_back_with_the_same_values(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: the downgrade is a rename too, and loses nothing."""
+    _migrate(pre_migration_db, "upgrade")
+
+    _migrate(pre_migration_db, "downgrade")
+
+    columns = _columns(pre_migration_db)
+    assert "party_size" not in columns
+    assert columns["max_capacity"] is False
+    assert _sizes(pre_migration_db, "max_capacity") == STORED
+
+
+def _postgresql_sql(step: str) -> str:
+    """Returns the SQL the migration's upgrade() or downgrade() writes for PostgreSQL.
+
+    Alembic's offline mode: no database, the statements go to a buffer.
+    """
+    buffer = io.StringIO()
+    context = MigrationContext.configure(
+        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
+    )
+    with Operations.context(context):
+        runpy.run_path(str(MIGRATION))[step]()
+    return buffer.getvalue()
+
+
+def test_postgresql_gets_a_rename_and_never_a_drop() -> None:
+    """Edge case: on PostgreSQL each direction is one ALTER TABLE ... RENAME; nothing is dropped."""
+    upgrade, downgrade = _postgresql_sql("upgrade"), _postgresql_sql("downgrade")
+
+    assert "ALTER TABLE tourist_services RENAME max_capacity TO party_size;" in upgrade
+    assert "ALTER TABLE tourist_services RENAME party_size TO max_capacity;" in downgrade
+    assert "DROP COLUMN" not in upgrade + downgrade
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -87,5 +87,5 @@
         "category": FrozenColumn("servicecategory", default=ServiceCategory.otro),
         "base_price": FrozenColumn("NUMERIC(10, 2)"),
-        "max_capacity": FrozenColumn("INTEGER"),
+        "party_size": FrozenColumn("INTEGER"),
         "is_available": FrozenColumn("BOOLEAN", default=False),
         "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
diff --git a/tests/test_service_repository.py b/tests/test_service_repository.py
--- a/tests/test_service_repository.py
+++ b/tests/test_service_repository.py
@@ -30,5 +30,5 @@
         "name": "Paquete De Prueba Automatizada",
         "base_price": Decimal("50000.00"),
-        "max_capacity": 15,
+        "party_size": 15,
         "category": ServiceCategory.agroturismo,
         "is_available": True,
```

### Anexo C — fase C (contrato)

```diff
diff --git a/app/main.py b/app/main.py
--- a/app/main.py
+++ b/app/main.py
@@ -47,5 +47,5 @@
         "name": "nombre del paquete",
         "base_price": "precio base",
-        "max_capacity": "capacidad máxima",
+        "party_size": "tamaño del grupo",
     }
 
diff --git a/app/models/service.py b/app/models/service.py
--- a/app/models/service.py
+++ b/app/models/service.py
@@ -4,5 +4,5 @@
 
 from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
-from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym
+from sqlalchemy.orm import Mapped, mapped_column, relationship
 from sqlalchemy.sql import func
 
@@ -41,7 +41,4 @@
     base_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
     party_size: Mapped[int] = mapped_column()
-    # Only until the next commit, which renames the key of the /servicios JSON (BE-19): the
-    # schemas and the service still read and write max_capacity.
-    max_capacity: Mapped[int] = synonym("party_size")
     is_available: Mapped[bool] = mapped_column(default=False)
     created_at: Mapped[datetime | None] = mapped_column(
diff --git a/app/schemas/service.py b/app/schemas/service.py
--- a/app/schemas/service.py
+++ b/app/schemas/service.py
@@ -40,5 +40,5 @@
     )
 
-    max_capacity: int = Field(..., gt=0, le=30, description="Capacidad máxima de turistas")
+    party_size: int = Field(..., gt=0, le=30, description="Personas que cubre el paquete")
     is_available: bool = Field(default=False)
 
@@ -87,5 +87,5 @@
     category: ServiceCategory = ServiceCategory.otro
     base_price: Decimal
-    max_capacity: int
+    party_size: int
     is_available: bool = False
     id: int
@@ -104,5 +104,5 @@
     category: ServiceCategory = ServiceCategory.otro
     base_price: Decimal
-    max_capacity: int
+    party_size: int
     is_available: bool = False
     id: int
@@ -131,5 +131,5 @@
         None, ge=40000, max_digits=10, decimal_places=2
     )
-    max_capacity: Annotated[int | None, NoExplicitNull] = Field(None, gt=0, le=30)
+    party_size: Annotated[int | None, NoExplicitNull] = Field(None, gt=0, le=30)
     is_available: Annotated[bool | None, NoExplicitNull] = None
     image_urls: list[HttpUrl] | None = Field(None, max_length=10)
diff --git a/tests/test_audit.py b/tests/test_audit.py
--- a/tests/test_audit.py
+++ b/tests/test_audit.py
@@ -25,5 +25,5 @@
         "description": "Prueba con JSON puro sin multipart",
         "base_price": 50000,
-        "max_capacity": 10,
+        "party_size": 10,
         "is_available": True,
         "image_urls": [
diff --git a/tests/test_services.py b/tests/test_services.py
--- a/tests/test_services.py
+++ b/tests/test_services.py
@@ -62,5 +62,5 @@
         category=ServiceCategory.agroturismo,
         base_price=50000.00,
-        max_capacity=15,
+        party_size=15,
         is_available=True,
     )
@@ -142,5 +142,5 @@
     update_payload: dict[str, Any] = {
         "name": "Paquete Modificado Exitosamente",
-        "max_capacity": 25,
+        "party_size": 25,
         "image_urls": [
             "https://ecoturasopradocdn2026.blob.core.windows.net/ecotur-images/ejemplo.jpg"
@@ -157,5 +157,5 @@
     response_data = update_response.json()
     assert response_data["name"] == update_payload["name"]
-    assert response_data["max_capacity"] == update_payload["max_capacity"]
+    assert response_data["party_size"] == update_payload["party_size"]
     assert len(response_data["images"]) == 1
     assert response_data["images"][0]["image_url"] == update_payload["image_urls"][0]
@@ -164,5 +164,5 @@
     await db_session.refresh(test_package)
     assert test_package.name == "Paquete Modificado Exitosamente"
-    assert test_package.max_capacity == 25
+    assert test_package.party_size == 25
 
 
@@ -360,5 +360,5 @@
         "description": "Cuerpo valido para probar la clasificacion de URLs de imagen.",
         "base_price": 50000,
-        "max_capacity": 10,
+        "party_size": 10,
         "is_available": True,
         "image_urls": image_urls,
@@ -485,5 +485,5 @@
                 "category": "otro",
                 "base_price": "50000.00",
-                "max_capacity": 10,
+                "party_size": 10,
                 "is_available": True,
                 "image_urls": [PERMANENT_URL],
@@ -610,5 +610,5 @@
     "category",
     "base_price",
-    "max_capacity",
+    "party_size",
     "is_available",
     "id",
@@ -631,5 +631,5 @@
         "name": "Paquete De Prueba Automatizada",
         "base_price": Decimal("50000.00"),
-        "max_capacity": 15,
+        "party_size": 15,
         "category": ServiceCategory.agroturismo,
         "is_available": True,
@@ -649,5 +649,5 @@
         ("name", "Paquete " + "a" * 70),
         ("base_price", Decimal("1000.00")),
-        ("max_capacity", 50),
+        ("party_size", 50),
         ("description", "d" * 1001),
         ("name", "Ruta Cafetera DeLaCruz"),
@@ -696,5 +696,5 @@
 async def test_inactive_column_returns_off_rule_package(client, db_session, admin_headers):
     """The inactive Kanban column returns an off-rule package as stored."""
-    package = await _persist_package(db_session, is_available=False, max_capacity=50)
+    package = await _persist_package(db_session, is_available=False, party_size=50)
 
     response = await client.get("/servicios/admin/inactivos", headers=admin_headers)
@@ -704,5 +704,5 @@
     assert len(body) == 1
     assert body[0]["id"] == package.id
-    assert body[0]["max_capacity"] == 50
+    assert body[0]["party_size"] == 50
 
 
@@ -732,5 +732,5 @@
 
     response = await client.put(
-        f"/servicios/{package.id}", json={"max_capacity": 10}, headers=admin_headers
+        f"/servicios/{package.id}", json={"party_size": 10}, headers=admin_headers
     )
 
@@ -738,7 +738,7 @@
     body = response.json()
     assert body["name"] == "Tour corto"
-    assert body["max_capacity"] == 10
-    await db_session.refresh(package)
-    assert package.max_capacity == 10
+    assert body["party_size"] == 10
+    await db_session.refresh(package)
+    assert package.party_size == 10
     assert package.name == "Tour corto"
 
@@ -762,12 +762,12 @@
 
     response = await client.put(
-        f"/servicios/{package.id}", json={"max_capacity": 50}, headers=admin_headers
+        f"/servicios/{package.id}", json={"party_size": 50}, headers=admin_headers
     )
 
     assert response.status_code == 422
     body = response.json()
-    assert [error["raw_field"] for error in body["detalle"]] == ["max_capacity"]
-    await db_session.refresh(package)
-    assert package.max_capacity == 15
+    assert [error["raw_field"] for error in body["detalle"]] == ["party_size"]
+    await db_session.refresh(package)
+    assert package.party_size == 15
 
 
@@ -794,7 +794,5 @@
 
 
-@pytest.mark.parametrize(
-    "field", ["name", "category", "base_price", "max_capacity", "is_available"]
-)
+@pytest.mark.parametrize("field", ["name", "category", "base_price", "party_size", "is_available"])
 async def test_be37_null_on_not_null_package_field_returns_422_without_side_effects(
     client, db_session, admin_headers, storage_double, field
@@ -922,5 +920,5 @@
         package.category,
         package.base_price,
-        package.max_capacity,
+        package.party_size,
         package.is_available,
     )
@@ -1023,15 +1021,15 @@
     response = await client.put(
         f"/servicios/{package.id}",
-        json={"name": "Paquete De Prueba Automatizada", "max_capacity": 20},
+        json={"name": "Paquete De Prueba Automatizada", "party_size": 20},
         headers=admin_headers,
     )
 
     assert response.status_code == 200
-    assert response.json()["max_capacity"] == 20
-    await db_session.refresh(package)
-    assert package.max_capacity == 20
+    assert response.json()["party_size"] == 20
+    await db_session.refresh(package)
+    assert package.party_size == 20
     audits = await _audit_rows(db_session)
     assert [(a.action, a.entity_id, a.changes) for a in audits] == [
-        (AuditAction.UPDATE, str(package.id), {"max_capacity": {"old": 15, "new": 20}})
+        (AuditAction.UPDATE, str(package.id), {"party_size": {"old": 15, "new": 20}})
     ]
 
@@ -1186,5 +1184,5 @@
         "name": "Caminata por el sendero ecologico",
         "base_price": "50000.555",
-        "max_capacity": "10",
+        "party_size": "10",
     }
     for schema, payload in (
@@ -1322,2 +1320,49 @@
     ]
     assert sorted(schema["required"]) == ["UID", "message", "success"]
+
+
+# === BE-19: the package JSON says party_size, and max_capacity is gone (ADR-0002) ===
+# A breaking change: a client that still sends max_capacity cannot create a package, and on an
+# update the old key is ignored, like any unknown key.
+
+
+async def test_be19_create_with_the_old_key_is_422_and_stores_nothing(
+    client, db_session, admin_headers, storage_double
+):
+    """Unhappy path: a body with max_capacity and no party_size is a 422 with no side effect."""
+    payload = _create_payload([TEMP_URL])
+    payload["max_capacity"] = payload.pop("party_size")
+
+    response = await client.post("/servicios/", json=payload, headers=admin_headers)
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == ["party_size"]
+    await _assert_nothing_persisted(db_session)
+    storage_double.promote_to_permanent.assert_not_awaited()
+
+
+async def test_be19_update_with_only_the_old_key_changes_nothing(client, db_session, admin_headers):
+    """Edge case: an update with only max_capacity is ignored; nothing changes or is audited."""
+    package = await _persist_package(db_session)
+
+    response = await client.put(
+        f"/servicios/{package.id}", json={"max_capacity": 10}, headers=admin_headers
+    )
+
+    assert response.status_code == 200
+    body = response.json()
+    assert set(body) == DETAIL_RESPONSE_KEYS
+    assert body["party_size"] == 15
+    await db_session.refresh(package)
+    assert package.party_size == 15
+    assert await _audit_rows(db_session) == []
+
+
+async def test_be19_every_package_schema_publishes_party_size_only(client):
+    """Edge case: the OpenAPI of the four package schemas names party_size, never max_capacity."""
+    schemas = (await client.get("/openapi.json")).json()["components"]["schemas"]
+
+    for name in ("ServiceCreate", "ServiceUpdate", "ServiceListResponse", "ServiceDetailResponse"):
+        properties = schemas[name]["properties"]
+        assert ("party_size" in properties, "max_capacity" in properties) == (True, False), name
+    assert "party_size" in schemas["ServiceCreate"]["required"]
```

### Anexo D — fase D (README)

```diff
diff --git a/README.es.md b/README.es.md
--- a/README.es.md
+++ b/README.es.md
@@ -205,5 +205,5 @@
   "category": "recreacional",
   "base_price": 85000.00,
-  "max_capacity": 15,
+  "party_size": 15,
   "is_available": true,
   "image_urls": [
diff --git a/README.md b/README.md
--- a/README.md
+++ b/README.md
@@ -208,5 +208,5 @@
   "category": "recreacional",
   "base_price": 85000.00,
-  "max_capacity": 15,
+  "party_size": 15,
   "is_available": true,
   "image_urls": [
```

### Anexo E — fase E (claves foráneas en la suite)

```diff
diff --git a/tests/conftest.py b/tests/conftest.py
--- a/tests/conftest.py
+++ b/tests/conftest.py
@@ -8,4 +8,5 @@
 import pytest_asyncio
 from httpx import ASGITransport, AsyncClient
+from sqlalchemy import event
 from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
 from sqlalchemy.pool import StaticPool
@@ -25,4 +26,22 @@
     DATABASE_URL_TEST, poolclass=StaticPool, connect_args={"check_same_thread": False}
 )
+
+
+@event.listens_for(engine_test.sync_engine, "connect")
+def enforce_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
+    """Turns on foreign-key enforcement on each connection of the suite's SQLite engine.
+
+    SQLite ignores FOREIGN KEY clauses unless the connection asks for them; PostgreSQL always
+    enforces them. With this, a key that points at no row and an ON DELETE rule behave in the
+    suite as they do in production (BE-19).
+
+    Args:
+        dbapi_connection: The driver connection SQLAlchemy has just opened.
+        _connection_record: SQLAlchemy's pool record for that connection; unused.
+    """
+    cursor = dbapi_connection.cursor()
+    cursor.execute("PRAGMA foreign_keys=ON")
+    cursor.close()
+
 
 TestingSessionLocal = async_sessionmaker(
diff --git a/tests/test_fixtures_contract.py b/tests/test_fixtures_contract.py
--- a/tests/test_fixtures_contract.py
+++ b/tests/test_fixtures_contract.py
@@ -1,8 +1,11 @@
 """Contract tests for the shared doubles and sessions of tests/conftest.py."""
 
+from decimal import Decimal
 from typing import Any
 
 import pytest
-from sqlalchemy import func, select
+from sqlalchemy import delete, func, select
+from sqlalchemy.exc import IntegrityError
+from sqlalchemy.ext.asyncio import AsyncSession
 
 from app.api.dependencies import get_storage_client
@@ -12,4 +15,5 @@
 from app.db.database import get_db
 from app.main import app
+from app.models.service import ServiceImage, TouristService
 from app.models.user import User
 
@@ -108,2 +112,68 @@
     rows = result.scalars().all()
     assert [row.email for row in rows] == [user.email]
+
+
+# === BE-19: the suite's SQLite enforces foreign keys, as PostgreSQL does ===
+
+
+def _package() -> TouristService:
+    """Builds a transient package with valid values, not attached to any session."""
+    return TouristService(
+        name="Paquete De Prueba Automatizada", base_price=Decimal("50000.00"), party_size=15
+    )
+
+
+async def _image_count(db_session: AsyncSession) -> int:
+    """Counts the rows of service_images as the test's session sees them."""
+    result = await db_session.execute(select(func.count()).select_from(ServiceImage))
+    return result.scalar_one()
+
+
+async def test_be19_an_image_of_a_stored_package_is_accepted(db_session):
+    """Happy path: a row whose foreign key points at a stored package is stored."""
+    package = _package()
+    db_session.add(package)
+    await db_session.commit()
+
+    db_session.add(ServiceImage(service_id=package.id, image_url=PERM))
+    await db_session.commit()
+
+    assert await _image_count(db_session) == 1
+
+
+async def test_be19_the_test_session_refuses_an_image_of_a_missing_package(db_session):
+    """Unhappy path: the test's own session rejects a key that points at no row."""
+    db_session.add(ServiceImage(service_id=999, image_url=PERM))
+
+    with pytest.raises(IntegrityError):
+        await db_session.commit()
+
+    await db_session.rollback()
+    assert await _image_count(db_session) == 0
+
+
+async def test_be19_an_app_session_refuses_an_image_of_a_missing_package(client, db_session):
+    """Unhappy path: the session a request receives rejects it too (ADR-0011)."""
+    request = app.dependency_overrides[get_db]()
+    app_session = await anext(request)
+    app_session.add(ServiceImage(service_id=999, image_url=PERM))
+
+    with pytest.raises(IntegrityError):
+        await app_session.commit()
+
+    await request.aclose()
+    assert await _image_count(db_session) == 0
+
+
+async def test_be19_deleting_a_package_row_deletes_its_images_in_the_database(db_session):
+    """Edge case: ON DELETE CASCADE runs in the database, with no ORM cascade involved."""
+    package = _package()
+    db_session.add(package)
+    await db_session.commit()
+    db_session.add(ServiceImage(service_id=package.id, image_url=PERM))
+    await db_session.commit()
+
+    await db_session.execute(delete(TouristService).where(TouristService.id == package.id))
+    await db_session.commit()
+
+    assert await _image_count(db_session) == 0
```

### Anexo F — fase F (disponibilidad)

```diff
diff --git a/alembic/versions/b19b2d4e6a10_tourist_services_availability.py b/alembic/versions/b19b2d4e6a10_tourist_services_availability.py
new file mode 100644
--- /dev/null
+++ b/alembic/versions/b19b2d4e6a10_tourist_services_availability.py
@@ -0,0 +1,76 @@
+"""tourist_services: availability_mode and min_lead_days; service_availability_windows (BE-19)
+
+Revision ID: b19b2d4e6a10
+Revises: b19a1c0f3e21
+Create Date: 2026-12-01 14:10:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+import sqlalchemy as sa
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b19b2d4e6a10'
+down_revision: Union[str, Sequence[str], None] = 'b19a1c0f3e21'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+AVAILABILITY_MODE = sa.Enum('always', 'date_ranges', name='availability_mode')
+
+
+def upgrade() -> None:
+    """Adds when a package can be booked and how far ahead, and the table of its windows.
+
+    A package created from now on is born in date_ranges with no window, so nobody can book it
+    until its dates are registered (backlog BE-73); the packages this migration finds stay
+    bookable any day, so the UPDATE sets every one of them to always (ADR-0026).
+    min_lead_days is 1 in every row, old and new, and a CHECK keeps it from going
+    below 1. batch_alter_table emits plain ALTER TABLE statements on PostgreSQL; on SQLite,
+    where the suite runs this function, the CHECK makes it rebuild the table.
+    """
+    AVAILABILITY_MODE.create(op.get_bind())
+    with op.batch_alter_table('tourist_services') as batch_op:
+        batch_op.add_column(
+            sa.Column(
+                'availability_mode',
+                AVAILABILITY_MODE,
+                server_default='date_ranges',
+                nullable=False,
+            )
+        )
+        batch_op.add_column(
+            sa.Column('min_lead_days', sa.Integer(), server_default='1', nullable=False)
+        )
+        batch_op.create_check_constraint(
+            'ck_tourist_services_min_lead_days_at_least_one', 'min_lead_days >= 1'
+        )
+    op.execute("UPDATE tourist_services SET availability_mode = 'always'")
+    op.create_table(
+        'service_availability_windows',
+        sa.Column('id', sa.Integer(), nullable=False),
+        sa.Column('service_id', sa.Integer(), nullable=False),
+        sa.Column('start_date', sa.Date(), nullable=False),
+        sa.Column('end_date', sa.Date(), nullable=False),
+        sa.CheckConstraint(
+            'end_date >= start_date',
+            name='ck_service_availability_windows_end_not_before_start',
+        ),
+        sa.ForeignKeyConstraint(['service_id'], ['tourist_services.id'], ondelete='CASCADE'),
+        sa.PrimaryKeyConstraint('id'),
+    )
+    op.create_index(
+        'ix_service_availability_windows_id', 'service_availability_windows', ['id']
+    )
+
+
+def downgrade() -> None:
+    """Drops the windows, the two columns, their CHECK and the availability_mode type."""
+    op.drop_index('ix_service_availability_windows_id', table_name='service_availability_windows')
+    op.drop_table('service_availability_windows')
+    with op.batch_alter_table('tourist_services') as batch_op:
+        batch_op.drop_constraint('ck_tourist_services_min_lead_days_at_least_one', type_='check')
+        batch_op.drop_column('min_lead_days')
+        batch_op.drop_column('availability_mode')
+    AVAILABILITY_MODE.drop(op.get_bind())
diff --git a/app/models/__init__.py b/app/models/__init__.py
--- a/app/models/__init__.py
+++ b/app/models/__init__.py
@@ -6,6 +6,12 @@
 
 from app.models.audit import AuditLog
-from app.models.service import ServiceImage, TouristService
+from app.models.service import ServiceAvailabilityWindow, ServiceImage, TouristService
 from app.models.user import User
 
-__all__ = ["AuditLog", "ServiceImage", "TouristService", "User"]
+__all__ = [
+    "AuditLog",
+    "ServiceAvailabilityWindow",
+    "ServiceImage",
+    "TouristService",
+    "User",
+]
diff --git a/app/models/service.py b/app/models/service.py
--- a/app/models/service.py
+++ b/app/models/service.py
@@ -1,7 +1,7 @@
 import enum
-from datetime import datetime
+from datetime import date, datetime
 from decimal import Decimal
 
-from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
+from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Numeric, String, Text
 from sqlalchemy.orm import Mapped, mapped_column, relationship
 from sqlalchemy.sql import func
@@ -22,4 +22,18 @@
 
 
+class AvailabilityMode(str, enum.Enum):  # noqa: UP042 (backlog D2)
+    """Enumeration of the days on which a tourist service can be booked (ADR-0002).
+
+    Stored in PostgreSQL as the native ENUM type ``availability_mode``.
+
+    Attributes:
+        always: Any day, once the minimum lead time has passed.
+        date_ranges: Only the days that one of its availability windows covers.
+    """
+
+    always = "always"
+    date_ranges = "date_ranges"
+
+
 class TouristService(Base):
     """SQLAlchemy domain model for a tourist service offered on the platform.
@@ -29,7 +43,16 @@
     They load in the order they were stored (by id), so the first one is the primary
     image and the same list reads the same on every database (ADR-0021).
+
+    A new package is born in ``date_ranges`` with no window, so it cannot be booked until its
+    dates are registered (backlog BE-73); the packages stored before BE-19 were migrated to
+    ``always``. The minimum lead time is at least one day, and the database enforces it.
     """
 
     __tablename__ = "tourist_services"
+    __table_args__ = (
+        CheckConstraint(
+            "min_lead_days >= 1", name="ck_tourist_services_min_lead_days_at_least_one"
+        ),
+    )
 
     id: Mapped[int] = mapped_column(primary_key=True, index=True)
@@ -41,4 +64,9 @@
     base_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
     party_size: Mapped[int] = mapped_column()
+    availability_mode: Mapped[AvailabilityMode] = mapped_column(
+        Enum(AvailabilityMode, name="availability_mode"),
+        server_default=AvailabilityMode.date_ranges.value,
+    )
+    min_lead_days: Mapped[int] = mapped_column(server_default="1")
     is_available: Mapped[bool] = mapped_column(default=False)
     created_at: Mapped[datetime | None] = mapped_column(
@@ -68,2 +96,24 @@
 
     service: Mapped[TouristService] = relationship(back_populates="images")
+
+
+class ServiceAvailabilityWindow(Base):
+    """SQLAlchemy domain model for a span of days on which a tourist service can be booked.
+
+    Read only when the service is in ``date_ranges`` (ADR-0002). Both ends are included, so a
+    single date is a window whose first and last days are the same; windows of one service may
+    overlap, and a day is open if any of them covers it. Deleting the service deletes its
+    windows in the database (``ON DELETE CASCADE``), as it does its images.
+    """
+
+    __tablename__ = "service_availability_windows"
+    __table_args__ = (
+        CheckConstraint(
+            "end_date >= start_date", name="ck_service_availability_windows_end_not_before_start"
+        ),
+    )
+
+    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="CASCADE"))
+    start_date: Mapped[date] = mapped_column()
+    end_date: Mapped[date] = mapped_column()
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -10,8 +10,8 @@
 
 import pytest
-from sqlalchemy import Column, ColumnDefault, DefaultClause, Enum, inspect
+from sqlalchemy import CheckConstraint, Column, ColumnDefault, DefaultClause, Enum, inspect
 from sqlalchemy.dialects import postgresql
 
-import app.models  # noqa: F401  # registers the four tables on Base.metadata
+import app.models  # noqa: F401  # registers every table on Base.metadata
 from app.db.database import Base
 from app.models.service import ServiceCategory, ServiceImage, TouristService
@@ -88,4 +88,6 @@
         "base_price": FrozenColumn("NUMERIC(10, 2)"),
         "party_size": FrozenColumn("INTEGER"),
+        "availability_mode": FrozenColumn("availability_mode", server_default="date_ranges"),
+        "min_lead_days": FrozenColumn("INTEGER", server_default="1"),
         "is_available": FrozenColumn("BOOLEAN", default=False),
         "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
@@ -98,4 +100,10 @@
         "is_primary": FrozenColumn("BOOLEAN", nullable=True, default=False),
         "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
+    },
+    "service_availability_windows": {
+        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "CASCADE")),
+        "start_date": FrozenColumn("DATE"),
+        "end_date": FrozenColumn("DATE"),
     },
     "audit_logs": {
@@ -113,5 +121,16 @@
     "user_role": ["superadmin", "admin", "tourist"],
     "servicecategory": ["agroturismo", "recreacional", "metalmecanico", "otro"],
+    "availability_mode": ["always", "date_ranges"],
     "audit_action_enum": ["CREATE", "UPDATE", "SOFT_DELETE", "RECOVER", "ACTIVATE", "DEACTIVATE"],
+}
+
+# The CHECK constraints, by table: alembic check does not compare them (ADR-0016), so this test
+# and pg_constraint on PostgreSQL are what notice one that goes missing.
+EXPECTED_CHECKS: dict[str, dict[str, str]] = {
+    "users": {"ck_users_email_lowercase": "email = lower(email)"},
+    "tourist_services": {"ck_tourist_services_min_lead_days_at_least_one": "min_lead_days >= 1"},
+    "service_availability_windows": {
+        "ck_service_availability_windows_end_not_before_start": "end_date >= start_date"
+    },
 }
 
@@ -138,4 +157,14 @@
 
     assert found == EXPECTED_ENUMS
+
+
+def test_check_constraints_keep_their_names_and_conditions() -> None:
+    found: dict[str, dict[str, str]] = {}
+    for table in Base.metadata.tables.values():
+        for constraint in table.constraints:
+            if isinstance(constraint, CheckConstraint):
+                found.setdefault(table.name, {})[str(constraint.name)] = str(constraint.sqltext)
+
+    assert found == EXPECTED_CHECKS
 
 
diff --git a/tests/test_service_availability_schema.py b/tests/test_service_availability_schema.py
new file mode 100644
--- /dev/null
+++ b/tests/test_service_availability_schema.py
@@ -0,0 +1,290 @@
+"""Tests for the BE-19 availability schema: when a package can be booked, and its windows.
+
+Two databases. The suite's own (db_session) is built from the models, so it shows what the
+models declare. A SQLite database of its own runs the migration, as in
+test_migration_verification_sent_at.py: two packages are written with the full schema, the
+downgrade removes what the migration adds and the upgrade adds it back, so the test reads what
+the upgrade leaves in the packages it finds and what a package inserted afterwards gets. And
+the migration's SQL for PostgreSQL is written without a database (Alembic's offline mode), so the
+type, the CHECKs and the fill are checked as PostgreSQL would receive them.
+"""
+
+import io
+import runpy
+from collections.abc import Iterator
+from datetime import date
+from decimal import Decimal
+from pathlib import Path
+from typing import Any
+
+import pytest
+from alembic.migration import MigrationContext
+from alembic.operations import Operations
+from sqlalchemy import Connection, create_engine, delete, func, inspect, select, text
+from sqlalchemy.exc import IntegrityError
+from sqlalchemy.ext.asyncio import AsyncSession
+from sqlalchemy.orm import Session
+
+from app.db.database import Base
+from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
+
+MIGRATION = (
+    Path(__file__).resolve().parents[1]
+    / "alembic"
+    / "versions"
+    / "b19b2d4e6a10_tourist_services_availability.py"
+)
+FOUND = ["Paquete Que Ya Existia Uno", "Paquete Que Ya Existia Dos"]
+JUNE_7, JUNE_12, JUNE_15, JUNE_16 = (date(2027, 6, day) for day in (7, 12, 15, 16))
+
+
+def _package(name: str = "Paquete De Prueba Automatizada", **overrides: Any) -> TouristService:
+    """Builds a transient package with valid values, not attached to any session."""
+    return TouristService(name=name, base_price=Decimal("50000.00"), party_size=2, **overrides)
+
+
+async def _stored_package(db_session: AsyncSession) -> TouristService:
+    """Commits a package with no availability value given and returns it."""
+    package = _package()
+    db_session.add(package)
+    await db_session.commit()
+    return package
+
+
+async def _count(db_session: AsyncSession, model: type[Base]) -> int:
+    """Counts the rows of a model's table as the test's session sees them."""
+    result = await db_session.execute(select(func.count()).select_from(model))
+    return result.scalar_one()
+
+
+# === What the models declare, on the suite's database ===
+
+
+async def test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead(db_session):
+    """Happy path: with no value given, the database fills date_ranges and 1, and no window."""
+    package = await _stored_package(db_session)
+
+    await db_session.refresh(package)
+
+    assert (package.availability_mode, package.min_lead_days) == (AvailabilityMode.date_ranges, 1)
+    assert await _count(db_session, ServiceAvailabilityWindow) == 0
+
+
+@pytest.mark.parametrize("lead", [0, -1])
+async def test_a_lead_time_below_one_day_is_refused(db_session, lead):
+    """Unhappy path: the CHECK refuses 0 and a negative lead time, and nothing is stored."""
+    db_session.add(_package(min_lead_days=lead))
+
+    with pytest.raises(IntegrityError):
+        await db_session.commit()
+
+    await db_session.rollback()
+    assert await _count(db_session, TouristService) == 0
+
+
+async def test_a_window_that_ends_before_it_starts_is_refused(db_session):
+    """Unhappy path: the CHECK refuses a window whose last day comes before its first."""
+    package = await _stored_package(db_session)
+    db_session.add(
+        ServiceAvailabilityWindow(service_id=package.id, start_date=JUNE_16, end_date=JUNE_7)
+    )
+
+    with pytest.raises(IntegrityError):
+        await db_session.commit()
+
+    await db_session.rollback()
+    assert await _count(db_session, ServiceAvailabilityWindow) == 0
+
+
+async def test_a_window_of_a_missing_package_is_refused(db_session):
+    """Unhappy path: a window must belong to a stored package."""
+    db_session.add(ServiceAvailabilityWindow(service_id=999, start_date=JUNE_7, end_date=JUNE_16))
+
+    with pytest.raises(IntegrityError):
+        await db_session.commit()
+
+    await db_session.rollback()
+    assert await _count(db_session, ServiceAvailabilityWindow) == 0
+
+
+async def test_single_dates_and_overlapping_windows_are_stored(db_session):
+    """Edge case: a single date is a one-day window, and two windows of a package may overlap."""
+    package = await _stored_package(db_session)
+    spans = [(JUNE_12, JUNE_12), (JUNE_15, JUNE_15), (JUNE_7, JUNE_16)]
+    db_session.add_all(
+        ServiceAvailabilityWindow(service_id=package.id, start_date=start, end_date=end)
+        for start, end in spans
+    )
+    await db_session.commit()
+
+    window = ServiceAvailabilityWindow
+    result = await db_session.execute(
+        select(window.start_date, window.end_date).order_by(window.id)
+    )
+    assert [tuple(row) for row in result] == spans
+
+
+async def test_deleting_a_package_row_deletes_its_windows(db_session):
+    """Edge case: ON DELETE CASCADE removes the windows in the database, as with the images."""
+    package = await _stored_package(db_session)
+    db_session.add(
+        ServiceAvailabilityWindow(service_id=package.id, start_date=JUNE_7, end_date=JUNE_16)
+    )
+    await db_session.commit()
+
+    await db_session.execute(delete(TouristService).where(TouristService.id == package.id))
+    await db_session.commit()
+
+    assert await _count(db_session, ServiceAvailabilityWindow) == 0
+
+
+# === What the migration does, on a SQLite database of its own ===
+
+
+def _migrate(connection: Connection, step: str) -> None:
+    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
+    migration = runpy.run_path(str(MIGRATION))
+    with Operations.context(MigrationContext.configure(connection)):
+        migration[step]()
+
+
+def _availability(connection: Connection) -> list[tuple[str, str, int]]:
+    """Reads each package's name, availability mode and lead time, in insertion order."""
+    rows = connection.execute(
+        text("SELECT name, availability_mode, min_lead_days FROM tourist_services ORDER BY id")
+    )
+    return [(name, mode, lead) for name, mode, lead in rows]
+
+
+def _columns(connection: Connection) -> set[str]:
+    """Names the columns of tourist_services."""
+    return {column["name"] for column in inspect(connection).get_columns("tourist_services")}
+
+
+@pytest.fixture
+def pre_migration_db() -> Iterator[Connection]:
+    """A SQLite database of its own with two packages, on the schema before the migration."""
+    engine = create_engine("sqlite://")
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            session.add_all(_package(name) for name in FOUND)
+            session.commit()
+        _migrate(connection, "downgrade")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_migration_leaves_the_packages_it_finds_in_always(pre_migration_db: Connection) -> None:
+    """Happy path: every package stored before BE-19 stays bookable any day, one day ahead."""
+    assert {"availability_mode", "min_lead_days"} & _columns(pre_migration_db) == set()
+
+    _migrate(pre_migration_db, "upgrade")
+
+    assert _availability(pre_migration_db) == [(name, "always", 1) for name in FOUND]
+
+
+def test_migration_gives_a_package_inserted_later_date_ranges(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: a package inserted after the upgrade, naming neither column, has no dates."""
+    _migrate(pre_migration_db, "upgrade")
+
+    pre_migration_db.execute(
+        text(
+            "INSERT INTO tourist_services (name, category, base_price, party_size, is_available) "
+            "VALUES ('Paquete Creado Despues', 'otro', 50000, 2, 0)"
+        )
+    )
+
+    assert _availability(pre_migration_db) == [
+        *[(name, "always", 1) for name in FOUND],
+        ("Paquete Creado Despues", "date_ranges", 1),
+    ]
+
+
+def test_migration_refuses_a_lead_time_below_one_day(pre_migration_db: Connection) -> None:
+    """Unhappy path: after the upgrade the CHECK is in the table the migration built."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(IntegrityError):
+        pre_migration_db.execute(text("UPDATE tourist_services SET min_lead_days = 0"))
+
+
+def test_migration_refuses_a_window_that_ends_before_it_starts(
+    pre_migration_db: Connection,
+) -> None:
+    """Unhappy path: the windows table is born with its CHECK."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(IntegrityError):
+        pre_migration_db.execute(
+            text(
+                "INSERT INTO service_availability_windows (service_id, start_date, end_date) "
+                "VALUES (1, '2027-06-16', '2027-06-07')"
+            )
+        )
+
+
+def test_migration_downgrade_drops_what_it_added_and_keeps_the_packages(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: the downgrade removes the table, both columns and the CHECK; packages stay."""
+    _migrate(pre_migration_db, "upgrade")
+
+    _migrate(pre_migration_db, "downgrade")
+
+    inspector = inspect(pre_migration_db)
+    assert "service_availability_windows" not in inspector.get_table_names()
+    assert {"availability_mode", "min_lead_days"} & _columns(pre_migration_db) == set()
+    assert inspector.get_check_constraints("tourist_services") == []
+    names = pre_migration_db.execute(text("SELECT name FROM tourist_services ORDER BY id"))
+    assert list(names.scalars()) == FOUND
+
+
+# === The migration's SQL for PostgreSQL, written without a database ===
+
+
+def _postgresql_sql(step: str) -> str:
+    """Returns the SQL the migration's upgrade() or downgrade() writes for PostgreSQL.
+
+    Alembic's offline mode: no database, the statements go to a buffer.
+    """
+    buffer = io.StringIO()
+    context = MigrationContext.configure(
+        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
+    )
+    with Operations.context(context):
+        runpy.run_path(str(MIGRATION))[step]()
+    return buffer.getvalue()
+
+
+def test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always() -> None:
+    """Edge case: the type and both CHECKs reach PostgreSQL; the fill runs after the column."""
+    sql = _postgresql_sql("upgrade")
+
+    add_column = (
+        "ALTER TABLE tourist_services ADD COLUMN availability_mode availability_mode "
+        "DEFAULT 'date_ranges' NOT NULL;"
+    )
+    fill = "UPDATE tourist_services SET availability_mode = 'always';"
+    assert "CREATE TYPE availability_mode AS ENUM ('always', 'date_ranges');" in sql
+    assert sql.index(add_column) < sql.index(fill)
+    assert (
+        "ALTER TABLE tourist_services ADD CONSTRAINT "
+        "ck_tourist_services_min_lead_days_at_least_one CHECK (min_lead_days >= 1);" in sql
+    )
+    assert (
+        "CONSTRAINT ck_service_availability_windows_end_not_before_start "
+        "CHECK (end_date >= start_date)" in sql
+    )
+
+
+def test_postgresql_downgrade_drops_the_availability_mode_type() -> None:
+    """Edge case: the downgrade leaves no availability_mode type behind (ADR-0010)."""
+    sql = _postgresql_sql("downgrade")
+
+    assert "DROP TABLE service_availability_windows;" in sql
+    assert "DROP TYPE availability_mode;" in sql
```

### Anexo G — fase G (reservas)

```diff
diff --git a/alembic/versions/b19c3f5a7b32_reservations.py b/alembic/versions/b19c3f5a7b32_reservations.py
new file mode 100644
--- /dev/null
+++ b/alembic/versions/b19c3f5a7b32_reservations.py
@@ -0,0 +1,70 @@
+"""reservations: one service, one date, one live reservation (BE-19)
+
+Revision ID: b19c3f5a7b32
+Revises: b19b2d4e6a10
+Create Date: 2026-12-01 14:20:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+import sqlalchemy as sa
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b19c3f5a7b32'
+down_revision: Union[str, Sequence[str], None] = 'b19b2d4e6a10'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+RESERVATION_STATUS = sa.Enum(
+    'pending', 'confirmed', 'cancelled', 'expired', name='reservation_status'
+)
+HOLDS_ITS_DATE = "status IN ('pending', 'confirmed')"
+
+
+def upgrade() -> None:
+    """Creates reservations, its status type and the partial unique index of ADR-0002.
+
+    The index holds a service and a date while a reservation is pending or confirmed; it has
+    the same WHERE on PostgreSQL and on SQLite, where the suite runs this function (BE-31).
+    Both foreign keys are ON DELETE RESTRICT: deleting a service or a user never deletes its
+    reservations. The table is born empty; nothing writes it until backlog BE-70.
+    """
+    op.create_table(
+        'reservations',
+        sa.Column('id', sa.Integer(), nullable=False),
+        sa.Column('service_id', sa.Integer(), nullable=False),
+        sa.Column('user_id', sa.Integer(), nullable=False),
+        sa.Column('reservation_date', sa.Date(), nullable=False),
+        sa.Column('status', RESERVATION_STATUS, nullable=False),
+        sa.Column('total_amount', sa.Numeric(precision=10, scale=2), nullable=False),
+        sa.Column('party_size_snapshot', sa.Integer(), nullable=False),
+        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
+        sa.Column(
+            'created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
+        ),
+        sa.Column(
+            'updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
+        ),
+        sa.ForeignKeyConstraint(['service_id'], ['tourist_services.id'], ondelete='RESTRICT'),
+        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='RESTRICT'),
+        sa.PrimaryKeyConstraint('id'),
+    )
+    op.create_index('ix_reservations_id', 'reservations', ['id'])
+    op.create_index(
+        'uq_reservation_active_service_date',
+        'reservations',
+        ['service_id', 'reservation_date'],
+        unique=True,
+        postgresql_where=sa.text(HOLDS_ITS_DATE),
+        sqlite_where=sa.text(HOLDS_ITS_DATE),
+    )
+
+
+def downgrade() -> None:
+    """Drops the index, the table and the reservation_status type."""
+    op.drop_index('uq_reservation_active_service_date', table_name='reservations')
+    op.drop_index('ix_reservations_id', table_name='reservations')
+    op.drop_table('reservations')
+    RESERVATION_STATUS.drop(op.get_bind())
diff --git a/app/models/__init__.py b/app/models/__init__.py
--- a/app/models/__init__.py
+++ b/app/models/__init__.py
@@ -6,4 +6,5 @@
 
 from app.models.audit import AuditLog
+from app.models.reservation import Reservation
 from app.models.service import ServiceAvailabilityWindow, ServiceImage, TouristService
 from app.models.user import User
@@ -11,4 +12,5 @@
 __all__ = [
     "AuditLog",
+    "Reservation",
     "ServiceAvailabilityWindow",
     "ServiceImage",
diff --git a/app/models/reservation.py b/app/models/reservation.py
new file mode 100644
--- /dev/null
+++ b/app/models/reservation.py
@@ -0,0 +1,70 @@
+import enum
+from datetime import date, datetime
+from decimal import Decimal
+
+from sqlalchemy import DateTime, Enum, ForeignKey, Index, Numeric, text
+from sqlalchemy.orm import Mapped, mapped_column
+from sqlalchemy.sql import func
+
+from app.db.database import Base
+
+# A reservation holds its service and date while it is pending or confirmed (ADR-0002). The same
+# text goes to both dialects, so the suite on SQLite enforces what PostgreSQL does (BE-31).
+_HOLDS_ITS_DATE = "status IN ('pending', 'confirmed')"
+
+
+class ReservationStatus(str, enum.Enum):  # noqa: UP042 (backlog D2)
+    """Enumeration of the states of a reservation (ADR-0002).
+
+    Stored in PostgreSQL as the native ENUM type ``reservation_status``.
+
+    Attributes:
+        pending: Created and waiting for its payment until ``expires_at``.
+        confirmed: Paid.
+        cancelled: Cancelled by its tourist or by ASOPRADO.
+        expired: Its payment window passed without a payment.
+    """
+
+    pending = "pending"
+    confirmed = "confirmed"
+    cancelled = "cancelled"
+    expired = "expired"
+
+
+class Reservation(Base):
+    """SQLAlchemy domain model for one tourist service booked on one date by one user.
+
+    ADR-0002: a service can be booked at most once per date. The partial unique index
+    ``uq_reservation_active_service_date`` lets the database refuse a second pending or
+    confirmed reservation of the same service and date, while cancelled and expired ones free
+    the date. The price and the party size are copied when booking, so a later change to the
+    service does not change the reservation. Deleting a service or a user never deletes its
+    reservations: both foreign keys are ``ON DELETE RESTRICT`` (BE-19).
+    """
+
+    __tablename__ = "reservations"
+    __table_args__ = (
+        Index(
+            "uq_reservation_active_service_date",
+            "service_id",
+            "reservation_date",
+            unique=True,
+            postgresql_where=text(_HOLDS_ITS_DATE),
+            sqlite_where=text(_HOLDS_ITS_DATE),
+        ),
+    )
+
+    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="RESTRICT"))
+    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
+    reservation_date: Mapped[date] = mapped_column()
+    status: Mapped[ReservationStatus] = mapped_column(
+        Enum(ReservationStatus, name="reservation_status")
+    )
+    total_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
+    party_size_snapshot: Mapped[int] = mapped_column()
+    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
+    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
+    updated_at: Mapped[datetime] = mapped_column(
+        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
+    )
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -11,5 +11,6 @@
 import pytest
 from sqlalchemy import CheckConstraint, Column, ColumnDefault, DefaultClause, Enum, inspect
-from sqlalchemy.dialects import postgresql
+from sqlalchemy.dialects import postgresql, sqlite
+from sqlalchemy.schema import CreateIndex
 
 import app.models  # noqa: F401  # registers every table on Base.metadata
@@ -34,4 +35,5 @@
     default: object = None
     foreign_key: tuple[str, str | None] | None = None
+    onupdate: str | None = None
 
 
@@ -48,4 +50,5 @@
     default = column.default
     foreign_key = next(iter(column.foreign_keys), None)
+    onupdate = column.onupdate
     return FrozenColumn(
         sql_type=column.type.compile(dialect=PG),
@@ -61,4 +64,5 @@
             (foreign_key.target_fullname, foreign_key.ondelete) if foreign_key is not None else None
         ),
+        onupdate=str(onupdate.arg) if isinstance(onupdate, ColumnDefault) else None,
     )
 
@@ -107,4 +111,16 @@
         "end_date": FrozenColumn("DATE"),
     },
+    "reservations": {
+        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "RESTRICT")),
+        "user_id": FrozenColumn("INTEGER", foreign_key=("users.id", "RESTRICT")),
+        "reservation_date": FrozenColumn("DATE"),
+        "status": FrozenColumn("reservation_status"),
+        "total_amount": FrozenColumn("NUMERIC(10, 2)"),
+        "party_size_snapshot": FrozenColumn("INTEGER"),
+        "expires_at": FrozenColumn(TZ),
+        "created_at": FrozenColumn(TZ, server_default="now()"),
+        "updated_at": FrozenColumn(TZ, server_default="now()", onupdate="now()"),
+    },
     "audit_logs": {
         "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
@@ -122,4 +138,5 @@
     "servicecategory": ["agroturismo", "recreacional", "metalmecanico", "otro"],
     "availability_mode": ["always", "date_ranges"],
+    "reservation_status": ["pending", "confirmed", "cancelled", "expired"],
     "audit_action_enum": ["CREATE", "UPDATE", "SOFT_DELETE", "RECOVER", "ACTIVATE", "DEACTIVATE"],
 }
@@ -135,4 +152,11 @@
 }
 
+# ADR-0002: one live reservation per service and date. Both dialects get the same WHERE, so the
+# suite on SQLite enforces the index PostgreSQL has (BE-31).
+EXPECTED_LIVE_RESERVATION_INDEX = (
+    "CREATE UNIQUE INDEX uq_reservation_active_service_date ON reservations "
+    "(service_id, reservation_date) WHERE status IN ('pending', 'confirmed')"
+)
+
 
 def test_metadata_holds_exactly_the_frozen_tables() -> None:
@@ -157,4 +181,13 @@
 
     assert found == EXPECTED_ENUMS
+
+
+@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
+def test_live_reservation_index_compiles_with_its_where(dialect: Any) -> None:
+    indexes = {str(index.name): index for index in Base.metadata.tables["reservations"].indexes}
+
+    ddl = CreateIndex(indexes["uq_reservation_active_service_date"]).compile(dialect=dialect)
+
+    assert str(ddl) == EXPECTED_LIVE_RESERVATION_INDEX
 
 
diff --git a/tests/test_reservations_schema.py b/tests/test_reservations_schema.py
new file mode 100644
--- /dev/null
+++ b/tests/test_reservations_schema.py
@@ -0,0 +1,294 @@
+"""Tests for the BE-19 reservations table: one service, one date, one live reservation.
+
+Three views. The suite's own database (db_session, foreign keys on) is built from the models, so
+it shows what they declare: the partial unique index of ADR-0002 and the RESTRICT keys. A SQLite
+database of its own runs the migration, as in test_migration_verification_sent_at.py. And the
+migration's SQL for PostgreSQL is written without a database (Alembic's offline mode), so the
+WHERE of the index and the reservation_status type are checked as PostgreSQL would receive them.
+"""
+
+import io
+import runpy
+from collections.abc import Iterator
+from datetime import UTC, date, datetime
+from decimal import Decimal
+from pathlib import Path
+
+import pytest
+from alembic.migration import MigrationContext
+from alembic.operations import Operations
+from sqlalchemy import Connection, create_engine, delete, func, inspect, select, text
+from sqlalchemy.exc import IntegrityError
+from sqlalchemy.ext.asyncio import AsyncSession
+from sqlalchemy.orm import Session
+
+from app.db.database import Base
+from app.models.reservation import Reservation, ReservationStatus
+from app.models.service import TouristService
+from app.models.user import User
+
+MIGRATION = (
+    Path(__file__).resolve().parents[1] / "alembic" / "versions" / "b19c3f5a7b32_reservations.py"
+)
+JUNE_20, JUNE_21 = date(2027, 6, 20), date(2027, 6, 21)
+LIVE = [ReservationStatus.pending, ReservationStatus.confirmed]
+FREED = [ReservationStatus.cancelled, ReservationStatus.expired]
+
+
+def _package() -> TouristService:
+    """Builds a transient package with valid values, not attached to any session."""
+    return TouristService(
+        name="Paquete De Prueba Automatizada", base_price=Decimal("50000.00"), party_size=2
+    )
+
+
+def _reservation(
+    service_id: int,
+    user_id: int,
+    *,
+    day: date = JUNE_20,
+    status: ReservationStatus = ReservationStatus.pending,
+) -> Reservation:
+    """Builds a transient reservation with valid values for the given service and user."""
+    return Reservation(
+        service_id=service_id,
+        user_id=user_id,
+        reservation_date=day,
+        status=status,
+        total_amount=Decimal("50000.00"),
+        party_size_snapshot=2,
+        expires_at=datetime(2027, 6, 1, 12, 30, tzinfo=UTC),
+    )
+
+
+async def _stored_package(db_session: AsyncSession) -> TouristService:
+    """Commits a package and returns it."""
+    package = _package()
+    db_session.add(package)
+    await db_session.commit()
+    return package
+
+
+async def _count(db_session: AsyncSession, model: type[Base]) -> int:
+    """Counts the rows of a model's table as the test's session sees them."""
+    result = await db_session.execute(select(func.count()).select_from(model))
+    return result.scalar_one()
+
+
+async def _refused(db_session: AsyncSession, row: Reservation) -> None:
+    """Asserts the database refuses the row, and leaves the session usable."""
+    db_session.add(row)
+    with pytest.raises(IntegrityError):
+        await db_session.commit()
+    await db_session.rollback()
+
+
+# === What the models declare, on the suite's database ===
+
+
+async def test_a_pending_reservation_is_stored_with_both_timestamps(db_session, persist_user):
+    """Happy path: the database fills created_at and updated_at."""
+    user = await persist_user()
+    package = await _stored_package(db_session)
+    reservation = _reservation(package.id, user.id)
+    db_session.add(reservation)
+    await db_session.commit()
+
+    await db_session.refresh(reservation)
+
+    assert reservation.status is ReservationStatus.pending
+    assert reservation.created_at is not None
+    assert reservation.updated_at is not None
+
+
+@pytest.mark.parametrize("held_by", LIVE)
+@pytest.mark.parametrize("second", LIVE)
+async def test_a_second_live_reservation_of_the_same_service_and_date_is_refused(
+    db_session, persist_user, held_by, second
+):
+    """Unhappy path: while one is pending or confirmed, the index refuses another one."""
+    user = await persist_user()
+    package = await _stored_package(db_session)
+    db_session.add(_reservation(package.id, user.id, status=held_by))
+    await db_session.commit()
+
+    await _refused(db_session, _reservation(package.id, user.id, status=second))
+
+    assert await _count(db_session, Reservation) == 1
+
+
+@pytest.mark.parametrize("freed_by", FREED)
+async def test_a_cancelled_or_expired_reservation_frees_its_date(
+    db_session, persist_user, freed_by
+):
+    """Edge case: the index only covers live states, so the date can be booked again."""
+    user = await persist_user()
+    package = await _stored_package(db_session)
+    db_session.add_all(
+        [
+            _reservation(package.id, user.id, status=freed_by),
+            _reservation(package.id, user.id, status=freed_by),
+        ]
+    )
+    await db_session.commit()
+
+    db_session.add(_reservation(package.id, user.id))
+    await db_session.commit()
+
+    assert await _count(db_session, Reservation) == 3
+
+
+async def test_another_date_or_another_service_is_independent(db_session, persist_user):
+    """Edge case: the index is on the pair; the same date of another service is free too."""
+    user = await persist_user()
+    package = await _stored_package(db_session)
+    other = await _stored_package(db_session)
+    db_session.add_all(
+        [
+            _reservation(package.id, user.id),
+            _reservation(package.id, user.id, day=JUNE_21),
+            _reservation(other.id, user.id),
+        ]
+    )
+    await db_session.commit()
+
+    assert await _count(db_session, Reservation) == 3
+
+
+async def test_a_reservation_of_a_missing_service_or_user_is_refused(db_session, persist_user):
+    """Unhappy path: both foreign keys point at stored rows."""
+    user_id = (await persist_user()).id
+    package_id = (await _stored_package(db_session)).id
+
+    await _refused(db_session, _reservation(999, user_id))
+    await _refused(db_session, _reservation(package_id, 999))
+
+    assert await _count(db_session, Reservation) == 0
+
+
+@pytest.mark.parametrize("owner", [TouristService, User])
+async def test_deleting_the_service_or_the_user_of_a_reservation_is_refused(
+    db_session, persist_user, owner
+):
+    """Unhappy path: ON DELETE RESTRICT; a reservation is never deleted with its owner."""
+    user = await persist_user()
+    package = await _stored_package(db_session)
+    db_session.add(_reservation(package.id, user.id))
+    await db_session.commit()
+    owner_id = package.id if owner is TouristService else user.id
+
+    with pytest.raises(IntegrityError):
+        await db_session.execute(delete(owner).where(owner.id == owner_id))
+    await db_session.rollback()
+
+    assert await _count(db_session, Reservation) == 1
+    assert await _count(db_session, owner) == 1
+
+
+# === What the migration does, on a SQLite database of its own ===
+
+
+def _migrate(connection: Connection, step: str) -> None:
+    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
+    migration = runpy.run_path(str(MIGRATION))
+    with Operations.context(MigrationContext.configure(connection)):
+        migration[step]()
+
+
+def _insert(connection: Connection, status: str) -> None:
+    """Inserts a reservation of service 1 by user 1 on 20 June 2027, in the given state."""
+    connection.execute(
+        text(
+            "INSERT INTO reservations (service_id, user_id, reservation_date, status, "
+            "total_amount, party_size_snapshot, expires_at) "
+            "VALUES (1, 1, '2027-06-20', :status, 50000, 2, '2027-06-01 12:30:00')"
+        ),
+        {"status": status},
+    )
+
+
+@pytest.fixture
+def pre_migration_db(make_user) -> Iterator[Connection]:
+    """A SQLite database of its own with a user and a package, before the reservations table."""
+    engine = create_engine("sqlite://")
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            session.add_all([make_user(), _package()])
+            session.commit()
+        _migrate(connection, "downgrade")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_migration_creates_the_table_with_its_partial_index(pre_migration_db: Connection) -> None:
+    """Happy path: after the upgrade a cancelled reservation and a pending one share a date."""
+    assert "reservations" not in inspect(pre_migration_db).get_table_names()
+
+    _migrate(pre_migration_db, "upgrade")
+    _insert(pre_migration_db, "cancelled")
+    _insert(pre_migration_db, "pending")
+
+    count = pre_migration_db.execute(text("SELECT count(*) FROM reservations")).scalar_one()
+    assert count == 2
+
+
+def test_migration_index_refuses_a_second_live_reservation(pre_migration_db: Connection) -> None:
+    """Unhappy path: the index the migration creates refuses a second live reservation."""
+    _migrate(pre_migration_db, "upgrade")
+    _insert(pre_migration_db, "pending")
+
+    with pytest.raises(IntegrityError):
+        _insert(pre_migration_db, "confirmed")
+
+
+def test_migration_downgrade_drops_the_table_and_keeps_the_rest(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: the downgrade removes only the reservations table."""
+    _migrate(pre_migration_db, "upgrade")
+
+    _migrate(pre_migration_db, "downgrade")
+
+    tables = set(inspect(pre_migration_db).get_table_names())
+    assert "reservations" not in tables
+    assert {"users", "tourist_services", "service_availability_windows"} <= tables
+
+
+# === The migration's SQL for PostgreSQL, written without a database ===
+
+
+def _postgresql_sql(step: str) -> str:
+    """Returns the SQL the migration's upgrade() or downgrade() writes for PostgreSQL."""
+    buffer = io.StringIO()
+    context = MigrationContext.configure(
+        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
+    )
+    with Operations.context(context):
+        runpy.run_path(str(MIGRATION))[step]()
+    return buffer.getvalue()
+
+
+def test_postgresql_upgrade_creates_the_status_type_and_the_where_of_the_index() -> None:
+    """Edge case: what SQLite cannot show, the type and the WHERE, is in the PostgreSQL SQL."""
+    sql = _postgresql_sql("upgrade")
+
+    assert (
+        "CREATE TYPE reservation_status AS ENUM ('pending', 'confirmed', 'cancelled', 'expired');"
+        in sql
+    )
+    assert (
+        "CREATE UNIQUE INDEX uq_reservation_active_service_date ON reservations "
+        "(service_id, reservation_date) WHERE status IN ('pending', 'confirmed');" in sql
+    )
+    assert sql.count("ON DELETE RESTRICT") == 2
+
+
+def test_postgresql_downgrade_drops_the_status_type() -> None:
+    """Edge case: the downgrade leaves no reservation_status type behind (ADR-0010)."""
+    sql = _postgresql_sql("downgrade")
+
+    assert "DROP TABLE reservations;" in sql
+    assert "DROP TYPE reservation_status;" in sql
```

## Enmiendas aprobadas

### E0 — 1 dic 2026 (decisiones de David a las 15:12 y a las 15:36 sobre la revisión de la sesión Mentor)

El plan queda **aprobado** con esta enmienda (David, 15:12: "si de p1 a p9, y sobre p10 vamos con b, por el nuevo
adr"). Cambia la fase A (dos archivos en vez de uno), el Anexo A, dos líneas de un docstring del Anexo F, un comando
de los pasos de David y el comando 13 de la Verificación final; ningún test, ninguna cifra de la compuerta y ningún
otro comando cambia. `progress.json` no se toca (la descripción de `Fase_A` nombra solo el addendum: es informativa).
Los cambios están hechos en el propio texto del plan, para que el ejecutor los lea donde busca; esta enmienda los
declara. Donde el plan y esta enmienda difieran, rige la enmienda.

1. **P1 a P9, aprobadas como las recomienda el plan.** P1 (a), P2 (a), P3, P4 (a), P5 (el segundo índice lo crea
   `(backlog BE-70)`), P6 (fase E), P7, P8 (el renombrado en dos fases) y P9 en bloque.
2. **P10: opción (b), un ADR nuevo** (David: "vamos con b, por el nuevo adr"). El addendum de ADR-0002 lleva los
   nombres y cómo vive en la base cada regla que ese ADR ya contenía (índice, antelación, franjas, `expires_at`). Las
   dos reglas que ADR-0002 no trataba salen del addendum y van a **ADR-0026**: un paquete nuevo nace en `date_ranges`
   y sin franjas mientras los existentes quedan en `always`, y borrar un paquete o un usuario nunca borra sus
   reservas. Razón: ADR-0009, punto 3 (un addendum no amplía el alcance), y el precedente de ADR-0018. Escrito por la
   sesión Mentor en el propio plan: el bloque "Fase A" (dos archivos, mensaje de commit nuevo), el Anexo A (cinco
   puntos en vez de siete) y el Anexo A2 (ADR-0026, que recoge además la observación de David de las 15:12 sobre lo
   que `RESTRICT` no hace). En el Anexo F, el docstring de `upgrade()` de la migración `b19b2d4e6a10` decía
   "(ADR-0002, addendum of BE-19)" y dice "(ADR-0026)": dos líneas, el mismo número de líneas del archivo. El
   comando 13 de la Verificación final pasa de 21 a 22 archivos. La viñeta propuesta en R5 nombra también ADR-0026.
3. **Fecha:** el addendum y ADR-0026 llevan `1 dic 2026` y la bitácora `2026-12-01`, ya escritas en los Anexos A y
   A2. La fase A no sustituye ningún marcador.
4. **Si Windows bloquea la librería de import-linter** `(backlog AF-17)`; el plan lo nombra en "No medido", punto 11.
   Solo si al correr la compuerta el paso import-linter falla con `ImportError: DLL load failed while importing
   _rustgrimp` (política de Application Control), y solo en esta máquina: la compuerta se corre con `--soft imports` y
   la fase se acepta si se cumplen las cuatro condiciones de la E1 de BE-50 (`docs/deuda/BE-50/plan.md`, E1): salida
   0; RESUMEN impreso; el único paso en rojo es import-linter; y su salida contiene ese `ImportError`. Si el paso
   llega a evaluar contratos, se exige `Contracts: 4 kept, 0 broken.` sin `--soft`. El handoff copia la salida
   literal. Los contratos del commit de esa fase los mide la sesión Mentor en Linux antes de la fase siguiente, y el
   CI del PR con la compuerta estricta. Si el bloqueo no aparece, este punto no aplica y la compuerta se corre como
   dice AGENTS §6.
5. **Paso M3 de David: el `DELETE` de comprobación sobre `tourist_services` va entre `BEGIN` y `ROLLBACK`.** Tal como
   venía, si la clave foránea no protegiera, el comando borraría un paquete de la base local de David con sus
   imágenes. Propuesto por la sesión Mentor a las 14:50 y **confirmado por David (1 dic, 16:32)**, tras leer esta
   enmienda. **Dicho de memoria, sin medir** (la sesión no tiene un PostgreSQL): `psql -c` con
   varias sentencias respeta un `BEGIN` y un `ROLLBACK` escritos en la cadena; con el error esperado, la transacción
   queda abortada y se deshace al cerrar la conexión.
6. **Contraste de la sesión Mentor (1 dic), sin correcciones de dictado:** en copias `git archive 01f8ca6` en Linux
   (CPython 3.14.10, dependencias de `constraints.txt`), con los Anexos B a G aplicados en orden con `git apply`:
   `pytest -q` tras B `870 passed`, tras C `873 passed`, tras E `877 passed`, tras F `893 passed`; compuerta final
   `912 passed` · 98,78 % · ruff 0 en 79 · mypy 0 en 74 · 4 kept; SQL de PostgreSQL fuera de línea con las líneas
   del Análisis, punto 4. Con los cambios de esta enmienda aplicados (el docstring del Anexo F y los dos archivos de
   la fase A), la compuerta final se volvió a correr: resultado en la bitácora `2026-12-01`. No medidos por la
   sesión Mentor: los RED de cada fase, los 25 mutantes, los `downgrade`, nada en Windows y nada contra PostgreSQL.
7. **El addendum va delimitado de forma explícita** (David, 15:36: "quiero que de aquí en adelante los addendum sean
   cuidadosamente delimitados, porque si no es una simple adición al ADR"). En el Anexo A: una línea horizontal antes
   del título; el título con la fecha, quién y la bitácora (ADR-0009, punto 1); un primer párrafo que dice que es un
   addendum, quién lo decidió y cuándo, dónde empieza y dónde termina, y que nada de lo que hay encima cambia; y una
   última línea, "Fin del addendum del 1 dic 2026.". La regla para los addenda que vengan se escribe como addendum de
   ADR-0009 **después de mezclar este ítem**, no en esta rama: el comando 13 de la Verificación final cuenta los
   archivos de `docs/adr` (lección de BE-64). ADR-0026 cita además la fila nueva `(backlog BE-79)` (mínimo privilegio
   en la base, decisión de David de las 15:36).

### E1 — 1 dic 2026 (decisión de David a las 16:33; antes de ejecutar ninguna fase)

David decide escribir ya, en esta rama, el addendum de ADR-0009 que E0 (punto 7) dejaba para después de mezclar
("el adendum al adr 009 escribamoslo ya"). No es de ninguna fase: lo escribió la sesión Mentor en
`docs/adr/0009-addenda-a-adr-aceptados.md` y lo commitea David antes de la fase A, en un commit que no es de ninguna
fase. Donde E0 y esta enmienda difieran, rige esta. `progress.json` no se toca.

1. **Comando 13 de la Verificación final: 23 archivos** (los 22 de E0 y
   `docs/adr/0009-addenda-a-adr-aceptados.md`). El comentario del comando ya lo dice.
2. **La fase A no cambia:** sus dos archivos siguen siendo ADR-0002 y ADR-0026, y su auditoría contrasta el commit
   de la fase, no el de este addendum.
3. **El addendum de ADR-0002 (Anexo A) ya tiene la forma que el de ADR-0009 fija** (línea horizontal, título, primer
   párrafo que lo declara, última línea): no cambia.
