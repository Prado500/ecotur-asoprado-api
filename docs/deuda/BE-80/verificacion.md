# Verificación — BE-80: índice redundante `ix_<tabla>_id` sobre cada clave primaria (con BE-81, fila hija: `server_default` de `availability_mode`)

**Veredicto:** confirmada (BE-80 y BE-81, las dos partes)
**Fuente del ítem:** `docs/backlog.md:138` (BE-80) y `docs/backlog.md:139` (BE-81, fila hija desde el 17 dic, "dentro de
BE-80, sin plan propio"); origen en `docs/deuda/BE-19/plan.md:715-717` (residual R4) y `docs/deuda/BE-73/plan.md:171`
(propuesta P7); contexto en la bitácora `2026-12-17` (decisión de David de las 11:13) y la `2026-12-05:83-90` (la medida
de BE-81 del 5 dic).
**Fecha:** 2026-12-17 (verificación escrita a las 11:28, hora de `date`)

## Qué describe el ítem
**BE-80:** las seis tablas declaran `index=True` junto a `primary_key=True` en su `id`, y eso crea un índice
`ix_<tabla>_id` que repite el de la clave primaria. Contiene quitar ese `index=True` de los seis modelos y una migración
que borre los seis índices; no contiene los demás `index=True` (cédula, correo, columnas de `audit_logs`).
**BE-81 (hija):** `tourist_services.availability_mode` tiene `server_default` `date_ranges` en el modelo y en la base,
aunque la API ya no crea un paquete sin modo. Contiene una migración que quite el valor por defecto, el modelo sin
`server_default` y que cada test que inserta un paquete diga su modo. David pidió dos medidas a esta verificación, en
copias: (1) BE-81 sobre la suite de hoy; (2) qué líneas de tests cambian al quitar `index=True` de las seis claves.

## Evidencia en el código

### BE-80: las seis claves primarias con `index=True` (las seis líneas que cita la fila, confirmadas)
- `app/models/audit.py:33` — `id: Mapped[int] = mapped_column(primary_key=True, index=True)`
- `app/models/service.py:59` — ídem (`TouristService`, `tourist_services`)
- `app/models/service.py:94` — ídem (`ServiceImage`, `service_images`)
- `app/models/service.py:122` — ídem (`ServiceAvailabilityWindow`, `service_availability_windows`)
- `app/models/user.py:40` — ídem (`User`, `users`)
- `app/models/reservation.py:114` — ídem (`Reservation`, `reservations`)

No hay ninguna otra `primary_key=True` en `app/`, `tests/` ni `alembic/` fuera de estas seis y de las seis de
`tests/test_models_schema.py` (abajo). El nombre `ix_<tabla>_id` sale del nombre por defecto de SQLAlchemy: no hay
`naming_convention` ni `MetaData(` propio en `app/` ni en `alembic/` (grep vacío).

### BE-80: las cinco migraciones de origen (confirmadas) y sus `downgrade()`
| Índice | Lo crea (`upgrade`) | Lo borra (`downgrade`) |
|---|---|---|
| `ix_tourist_services_id` | `alembic/versions/a0f621304d75_init_esquema_inicial_limpio.py:36` | `:62` |
| `ix_users_id` | `alembic/versions/a0f621304d75_init_esquema_inicial_limpio.py:52` | `:59` |
| `ix_service_images_id` | `alembic/versions/c48e057bd4cd_creacion_tabla_service_images_y_.py:33` | `:40` |
| `ix_audit_logs_id` | `alembic/versions/2cc4b57c136c_add_ddl_for_audit_logs.py:36` | `:47` |
| `ix_service_availability_windows_id` | `alembic/versions/b19b2d4e6a10_tourist_services_availability.py:63-65` (nombre en `:64`) | `:70` |
| `ix_reservations_id` | `alembic/versions/b19c3f5a7b32_reservations.py:54` | `:68` |

Cadena de revisiones leída de los `down_revision`: `a0f621304d75` → `c48e057bd4cd` → `22d7d68f4844` → `4b3a83d69833` →
`9d54a65f0971` → `2cc4b57c136c` → `b51f3c9e2a64` → `e50a7c3d9b12` → `a64d0c2e7f15` → `b19a1c0f3e21` → `b19b2d4e6a10` →
`b19c3f5a7b32` → `b70a4c1e2d93` (cabeza: ningún archivo tiene `down_revision = 'b70a4c1e2d93'`). Ninguna migración
posterior a las de origen toca un `ix_<tabla>_id`.

### BE-80: tests que fijan el índice (lo que la fila pide confirmar)
- `tests/test_models_schema.py:58` — `indexed=bool(column.index),` (la comparación).
- `tests/test_models_schema.py:73`, `:89`, `:102`, `:109`, `:115`, `:127` — `"id": FrozenColumn("INTEGER", primary_key=True, indexed=True),` en `users`, `tourist_services`, `service_images`, `service_availability_windows`, `reservations` y `audit_logs`.
- `tests/test_models_schema.py:214` — `"ix_reservations_id",` en `test_reservations_have_exactly_their_three_indexes` (`:210-217`).
- `tests/test_reservations_schema.py:336` y `:346` — `"ix_reservations_id",` en las dos aserciones de `test_one_pending_migration_downgrade_drops_only_its_index` (`:331-348`).
- Fixture `pre_migration_db` de `tests/test_reservations_schema.py:248-261`: `Base.metadata.create_all(connection)` en `:253` y `_migrate(connection, "downgrade")` en `:258`, que corre el `downgrade()` de `b19c3f5a7b32` (`MIGRATION`, `:32`), cuya `:68` borra `ix_reservations_id`.
- Fixture `pre_migration_db` de `tests/test_service_availability_schema.py:168-181`: `create_all` en `:173` y `downgrade` en `:178`, con `b19b2d4e6a10` (`MIGRATION`, `:31-36`), cuya `:70` borra `ix_service_availability_windows_id`.

### BE-81: el valor por defecto
- `app/models/service.py:67-70` — `availability_mode: Mapped[AvailabilityMode] = mapped_column(Enum(AvailabilityMode, name="availability_mode"), server_default=AvailabilityMode.date_ranges.value,)`; la línea del `server_default` es la `:69` (confirmada).
- `alembic/versions/b19b2d4e6a10_tourist_services_availability.py:35-41` — `add_column` con `server_default='date_ranges'` (`:39`) y `nullable=False` (`:40`); `:49` pone en `always` los paquetes que encuentra.
- `tests/test_models_schema.py:95` — `"availability_mode": FrozenColumn("availability_mode", server_default="date_ranges"),` (la fija).
- La API siempre manda el modo: `app/schemas/service.py:128-133` (`availability_mode: AvailabilityMode = Field(..., ...)`, obligatorio) y `app/services/tourist_services_service.py:83-86` (`TouristService(**tourist_service_data)` con ese campo). En la medida (1) ningún test de la API falla.
- Constructores de paquete **sin modo** en tests (son la causa de los 45 `IntegrityError` de la medida 1):
  - `tests/test_reservations_schema.py:39-43` (`_package()`), usado en `:67` (`_stored_package`), `:256` y `:306` (fixtures).
  - `tests/test_service_availability_schema.py:41-43` (`_package()`), usado en `:48` (`_stored_package`), `:76` y `:176` (fixture).
  - `tests/test_service_repository.py:32-42` (`_package()`, el diccionario `values` no lleva `availability_mode`).
  - `tests/test_fixtures_contract.py:119-123` (`_package()`).
  - `tests/test_migration_party_size.py:62` (`TouristService(...)` en la fixture `:53-72`).
- Constructores que **ya dan el modo** (no fallan): `tests/conftest.py:344-348`, `tests/test_package_availability.py:340-345`, `tests/test_reservations.py:53-57`, `tests/test_reservation_repository.py:26-30`, `tests/test_reservation_service.py:82-86`, `tests/test_services.py:58-68` y `:645-652`.
- El único `INSERT` por SQL en tests sin modo: `tests/test_service_availability_schema.py:199-204`, contra la migración `b19b2d4e6a10` (no contra el modelo).

## Ficheros afectados (mapa completo)
**BE-80**
- `app/models/audit.py`, `app/models/service.py`, `app/models/user.py`, `app/models/reservation.py` — las seis claves con `index=True`.
- `alembic/versions/` — no existe la migración que borre los seis índices; los crean `a0f621304d75`, `c48e057bd4cd`, `2cc4b57c136c`, `b19b2d4e6a10` y `b19c3f5a7b32` (historia: sus `upgrade`/`downgrade` describen el esquema de su momento).
- `tests/test_models_schema.py` — siete líneas de aserción (`:73`, `:89`, `:102`, `:109`, `:115`, `:127`, `:214`).
- `tests/test_reservations_schema.py` — dos líneas de aserción (`:336`, `:346`) y la fixture `:248-261` (3 tests en error).
- `tests/test_service_availability_schema.py` — la fixture `:168-181` (5 tests en error).

**BE-81**
- `app/models/service.py:69` — el `server_default`.
- `alembic/versions/` — no existe la migración que quite el valor por defecto en la base.
- `tests/test_models_schema.py:95`; `tests/test_reservations_schema.py`; `tests/test_service_availability_schema.py`; `tests/test_service_repository.py`; `tests/test_fixtures_contract.py`; `tests/test_migration_party_size.py` — los seis archivos que mueve la medida (1).

## Rincones no mencionados por la fuente
1. **BE-81 deja un test verde por la razón equivocada.** `test_a_lead_time_below_one_day_is_refused[0]` y `[-1]`
   (`tests/test_service_availability_schema.py:73-82`) esperan `IntegrityError` del CHECK de `min_lead_days`, con un
   paquete de `_package()` sin modo (`:76`). En la medida (1) **pasan**, pero el error ya no es el CHECK: sonda
   síncrona sobre el mismo SQLite (`create_all` del modelo de cada copia, `PRAGMA foreign_keys=ON`), salida literal:
   ```
   # copia BE-81
   sin modo -> NOT NULL constraint failed: tourist_services.availability_mode
   con modo -> CHECK constraint failed: ck_tourist_services_min_lead_days_at_least_one
   --- base
   sin modo -> CHECK constraint failed: ck_tourist_services_min_lead_days_at_least_one
   con modo -> CHECK constraint failed: ck_tourist_services_min_lead_days_at_least_one
   ```
   Contar fallos no lo detecta: la cifra de la medida (1) no lo incluye.
2. **Un test cuya premisa es lo que BE-81 quita:** `test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead`
   (`tests/test_service_availability_schema.py:63-70`, docstring "with no value given, the database fills date_ranges
   and 1") comprueba el valor por defecto del modelo. No basta con darle el modo a su paquete.
3. **`tests/test_models_schema.py:95`** fija el `server_default` de `availability_mode`. No inserta ningún paquete: la
   fila BE-81 ("cada test que inserta un paquete diga su modo") no lo cubre.
4. **Las dos fixtures son de los dos ítems.** `tests/test_reservations_schema.py:248-261` y
   `tests/test_service_availability_schema.py:168-181` fallan con BE-80 (en el `downgrade`, `:258` y `:178`) y con BE-81
   (antes, en el `commit` del paquete sin modo, `:257` y `:177`). Lo mismo, solo con BE-81, la fixture
   `before_one_pending_db` (`tests/test_reservations_schema.py:298-311`, `commit` en `:307`).
5. **Lo que sigue verdadero tras BE-81, porque prueba la migración vieja y no el modelo:**
   `test_migration_gives_a_package_inserted_later_date_ranges` (`tests/test_service_availability_schema.py:193-209`) y
   `test_postgresql_upgrade_creates_the_type_the_checks_and_fills_always` (`:268-286`, espera
   `DEFAULT 'date_ranges' NOT NULL` en el SQL de `b19b2d4e6a10`). El primero da error en la medida (1) solo por la
   fixture (`:177`); el segundo pasa.
6. **Autogenerate no ve el cambio de BE-81.** `alembic/env.py:52-54` y `:64` llaman a `context.configure` sin
   `compare_server_default`, cuyo valor por defecto es `False` en Alembic 1.18.4 (`constraints.txt:9`;
   `venv/Lib/site-packages/alembic/runtime/environment.py:435`). Los índices sí los compara.
7. **Despliegue:** el CD corre `alembic upgrade head` en `develop`, `staging` y `main`
   (`.azure-pipelines/cd-pipeline.yml:62`, `:91`, `:120`); el CI corre `scripts/check.py`
   (`.azure-pipelines/ci-pipeline.yml:29`), es decir, la suite sobre SQLite y nunca una migración contra PostgreSQL.
8. **Ruido para los `grep`:** `alembic/versions/__pycache__/` guarda `.pyc` de migraciones que ya no existen
   (`176ffae5c36b_`, `de38ac76914a_`) y `tests/__pycache__/` los de los tests; un `grep -rn` sin `--include=*.py` da
   "binary file matches". No forman parte del ítem.

## Medidas pedidas por David (en copias, con el Python del `venv/` del repo real por ruta)

**Cómo se hicieron.** Tres copias `git archive HEAD` de la rama `item/be-80` en el scratchpad de la sesión
(`S=C:/Users/dalde/AppData/Local/Temp/claude/s/473336858291/scratchpad`); el diff de la rama contra `origin/develop`
solo toca `docs/` (`git diff --stat origin/develop HEAD`: `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md`,
`docs/bitacora/2026-12-17.md`, `docs/deuda/BE-82/plan.md`, `docs/sesiones/mentor.md`). Ninguna copia lleva `.env`; la
suite toma su configuración del `conftest.py` de la raíz. La copia importa su propio `app` (comprobado: el traceback de
un import directo desde `copy_be80` muestra `...\scratchpad\copy_be80\app\models\__init__.py`). Comando de la suite en
cada copia, sin cobertura:

```
cd "$S/<copia>" && /c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rfE
```

**Referencia (copia sin cambios, `copy_base`):** `1247 passed, 60 warnings in 51.76s` — la misma cifra que la compuerta
del repo real. Cada fallo de abajo es, por tanto, del cambio.

### Medida 1 — BE-81: quitar el `server_default` de `availability_mode` solo del modelo
Cambio (`copy_be81`): `sed -i '69{/server_default=AvailabilityMode.date_ranges.value,/d}' app/models/service.py`
```
@@ -66,7 +66,6 @@
     party_size: Mapped[int] = mapped_column()
     availability_mode: Mapped[AvailabilityMode] = mapped_column(
         Enum(AvailabilityMode, name="availability_mode"),
-        server_default=AvailabilityMode.date_ranges.value,
     )
     min_lead_days: Mapped[int] = mapped_column(server_default="1")
```
Salida literal (resumen corto y línea final):
```
FAILED tests/test_fixtures_contract.py::test_be19_an_image_of_a_stored_package_is_accepted
FAILED tests/test_fixtures_contract.py::test_be19_deleting_a_package_row_deletes_its_images_in_the_database
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]
FAILED tests/test_reservations_schema.py::test_a_pending_reservation_is_stored_with_both_timestamps
FAILED tests/test_reservations_schema.py::test_a_second_live_reservation_of_the_same_service_and_date_is_refused[pending-pending]
FAILED tests/test_reservations_schema.py::test_a_second_live_reservation_of_the_same_service_and_date_is_refused[pending-confirmed]
FAILED tests/test_reservations_schema.py::test_a_second_live_reservation_of_the_same_service_and_date_is_refused[confirmed-pending]
FAILED tests/test_reservations_schema.py::test_a_second_live_reservation_of_the_same_service_and_date_is_refused[confirmed-confirmed]
FAILED tests/test_reservations_schema.py::test_a_cancelled_or_expired_reservation_frees_its_date[cancelled]
FAILED tests/test_reservations_schema.py::test_a_cancelled_or_expired_reservation_frees_its_date[expired]
FAILED tests/test_reservations_schema.py::test_another_date_or_another_service_is_independent
FAILED tests/test_reservations_schema.py::test_a_second_pending_reservation_of_the_same_tourist_is_refused
FAILED tests/test_reservations_schema.py::test_a_tourist_keeps_one_pending_and_any_number_in_other_states
FAILED tests/test_reservations_schema.py::test_a_reservation_of_a_missing_service_or_user_is_refused
FAILED tests/test_reservations_schema.py::test_deleting_the_service_or_the_user_of_a_reservation_is_refused[TouristService]
FAILED tests/test_reservations_schema.py::test_deleting_the_service_or_the_user_of_a_reservation_is_refused[User]
FAILED tests/test_service_availability_schema.py::test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead
FAILED tests/test_service_availability_schema.py::test_a_window_that_ends_before_it_starts_is_refused
FAILED tests/test_service_availability_schema.py::test_single_dates_and_overlapping_windows_are_stored
FAILED tests/test_service_availability_schema.py::test_deleting_a_package_row_deletes_its_windows
FAILED tests/test_service_repository.py::test_save_service_commits_pending_changes_and_returns_the_row
FAILED tests/test_service_repository.py::test_save_service_raises_when_the_row_was_physically_deleted
FAILED tests/test_service_repository.py::test_save_service_returns_a_soft_deleted_row
FAILED tests/test_service_repository.py::test_save_service_returns_the_row_with_its_images_loaded
FAILED tests/test_service_repository.py::test_get_service_by_id_loads_the_windows_by_their_first_day
FAILED tests/test_service_repository.py::test_get_service_by_id_loads_only_the_windows_of_that_package
FAILED tests/test_service_repository.py::test_get_all_active_services_loads_their_windows
FAILED tests/test_service_repository.py::test_get_inactive_services_loads_their_windows
FAILED tests/test_service_repository.py::test_get_deleted_services_loads_their_windows
FAILED tests/test_service_repository.py::test_create_service_stores_the_windows_and_returns_them_loaded
FAILED tests/test_service_repository.py::test_create_service_returns_an_untouched_list_loaded_and_empty
FAILED tests/test_service_repository.py::test_save_service_returns_the_row_with_its_windows_loaded
FAILED tests/test_service_repository.py::test_save_service_replaces_the_windows_and_deletes_the_rows_that_left
ERROR tests/test_migration_party_size.py::test_rename_keeps_every_value_under_the_new_name
ERROR tests/test_migration_party_size.py::test_rename_keeps_each_image_on_its_package
ERROR tests/test_migration_party_size.py::test_downgrade_puts_the_old_name_back_with_the_same_values
ERROR tests/test_reservations_schema.py::test_migration_creates_the_table_with_its_partial_index
ERROR tests/test_reservations_schema.py::test_migration_index_refuses_a_second_live_reservation
ERROR tests/test_reservations_schema.py::test_migration_downgrade_drops_the_table_and_keeps_the_rest
ERROR tests/test_reservations_schema.py::test_one_pending_migration_refuses_a_second_pending_of_a_tourist
ERROR tests/test_reservations_schema.py::test_one_pending_migration_downgrade_drops_only_its_index
ERROR tests/test_service_availability_schema.py::test_migration_leaves_the_packages_it_finds_in_always
ERROR tests/test_service_availability_schema.py::test_migration_gives_a_package_inserted_later_date_ranges
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_lead_time_below_one_day
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_window_that_ends_before_it_starts
ERROR tests/test_service_availability_schema.py::test_migration_downgrade_drops_what_it_added_and_keeps_the_packages
33 failed, 1201 passed, 60 warnings, 13 errors in 67.57s (0:01:07)
```
Causas, contadas en la salida (`grep -E "^E +[a-zA-Z_.]+(Error|Exception)"`): 45 veces
`sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) NOT NULL constraint failed: tourist_services.availability_mode`
(32 + 13 por la sangría) y 1 `AssertionError` (`tests/test_models_schema.py:179`, la columna `availability_mode` de
`tourist_services`, por `:95`).

**Resultado: 33 fallan y 13 dan error, de 1247, en seis archivos** (el 5 dic: 76 y 20, de 975, en siete):

| Archivo | Hoy (F + E) | 5 dic |
|---|---|---|
| `tests/test_reservations_schema.py` | 13 + 5 = 18 | 14 |
| `tests/test_service_repository.py` | 13 + 0 = 13 | 11 |
| `tests/test_service_availability_schema.py` | 4 + 5 = 9 | 9 |
| `tests/test_migration_party_size.py` | 0 + 3 = 3 | 3 |
| `tests/test_fixtures_contract.py` | 2 + 0 = 2 | 2 |
| `tests/test_models_schema.py` | 1 + 0 = 1 | 1 |
| `tests/test_services.py` | 0 | 56 |
| **Total** | **33 + 13 = 46** | **76 + 20 = 96** |

`tests/test_services.py` ya no falla: sus dos constructores dan el modo (`tests/test_services.py:58-68` y `:645-652`).
Dentro de la cifra está el test del rincón 2 (su premisa desaparece); fuera de ella, los dos casos del rincón 1,
que pasan sin probar el CHECK.

### Medida 2 — BE-80: quitar `index=True` de las seis claves primarias
Cambio (`copy_be80`), en los cuatro modelos:
`sed -i 's/mapped_column(primary_key=True, index=True)/mapped_column(primary_key=True)/' app/models/{audit,service,user,reservation}.py`
(seis líneas: `audit.py:33`, `service.py:59`, `:94`, `:122`, `user.py:40`, `reservation.py:114`; `diff -u` contra
`copy_base` muestra exactamente esas seis, y nada más).

**2a — suite entera.** Salida literal (resumen corto y línea final):
```
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[audit_logs]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[reservations]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[service_availability_windows]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[service_images]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[users]
FAILED tests/test_models_schema.py::test_reservations_have_exactly_their_three_indexes
FAILED tests/test_reservations_schema.py::test_one_pending_migration_downgrade_drops_only_its_index
ERROR tests/test_reservations_schema.py::test_migration_creates_the_table_with_its_partial_index
ERROR tests/test_reservations_schema.py::test_migration_index_refuses_a_second_live_reservation
ERROR tests/test_reservations_schema.py::test_migration_downgrade_drops_the_table_and_keeps_the_rest
ERROR tests/test_service_availability_schema.py::test_migration_leaves_the_packages_it_finds_in_always
ERROR tests/test_service_availability_schema.py::test_migration_gives_a_package_inserted_later_date_ranges
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_lead_time_below_one_day
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_window_that_ends_before_it_starts
ERROR tests/test_service_availability_schema.py::test_migration_downgrade_drops_what_it_added_and_keeps_the_packages
8 failed, 1231 passed, 60 warnings, 8 errors in 51.13s
```
Lo que dice cada uno (literal de la salida):
- Los seis `test_table_columns_match_the_frozen_schema[...]`: en `tests\test_models_schema.py:179`, la única diferencia
  de cada tabla es su `id` (`Differing items: {'id': FrozenColumn(... primary_key=True, indexed=False, ...)} != {'id':
  FrozenColumn(... primary_key=True, indexed=True, ...)}`; el resto, "Omitting N identical items").
- `test_reservations_have_exactly_their_three_indexes`: `tests\test_models_schema.py:213`, `At index 0 diff:
  'uq_reservation_active_service_date' != 'ix_reservations_id'`.
- `test_one_pending_migration_downgrade_drops_only_its_index`: `tests\test_reservations_schema.py:335`, la misma
  diferencia (la primera aserción; la segunda no se alcanza).
- Los 3 + 5 errores, en el *setup*: `tests\test_reservations_schema.py:258` → `alembic\versions\b19c3f5a7b32_reservations.py:68: in downgrade` → `sqlite3.OperationalError: no such index: ix_reservations_id`; y `tests\test_service_availability_schema.py:178` → `alembic\versions\b19b2d4e6a10_tourist_services_availability.py:70: in downgrade` → `no such index: ix_service_availability_windows_id`.

**2b — qué líneas cambian (en la copia, solo los tres archivos de esquema).** Para saber si `:346` falla también, se
corrigieron en la copia las siete líneas de `tests/test_models_schema.py` (las seis `indexed=True` del `id` → sin el
argumento; `:214` borrada) y **solo** `tests/test_reservations_schema.py:336`:
```
cd "$S/copy_be80" && /c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rfE --tb=line tests/test_models_schema.py tests/test_reservations_schema.py tests/test_service_availability_schema.py
```
```
C:\Users\dalde\AppData\Local\Temp\claude\s\473336858291\scratchpad\copy_be80\tests\test_reservations_schema.py:344: AssertionError: assert ['uq_reservat...service_date'] == ['ix_reservat...service_date']
...
FAILED tests/test_reservations_schema.py::test_one_pending_migration_downgrade_drops_only_its_index
ERROR tests/test_reservations_schema.py::test_migration_creates_the_table_with_its_partial_index
ERROR tests/test_reservations_schema.py::test_migration_index_refuses_a_second_live_reservation
ERROR tests/test_reservations_schema.py::test_migration_downgrade_drops_the_table_and_keeps_the_rest
ERROR tests/test_service_availability_schema.py::test_migration_leaves_the_packages_it_finds_in_always
ERROR tests/test_service_availability_schema.py::test_migration_gives_a_package_inserted_later_date_ranges
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_lead_time_below_one_day
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_window_that_ends_before_it_starts
ERROR tests/test_service_availability_schema.py::test_migration_downgrade_drops_what_it_added_and_keeps_the_packages
1 failed, 43 passed, 8 errors in 1.01s
```
(La `:344` de la copia es la `:345` del repo, la aserción cuyo elemento está en `:346`.)

**2c — y borrada también la `:346`** (`diff` de la copia contra `copy_base`: `336d335` y `346d344`, las dos
`"ix_reservations_id",`), el mismo comando:
```
ERROR tests/test_reservations_schema.py::test_migration_creates_the_table_with_its_partial_index
ERROR tests/test_reservations_schema.py::test_migration_index_refuses_a_second_live_reservation
ERROR tests/test_reservations_schema.py::test_migration_downgrade_drops_the_table_and_keeps_the_rest
ERROR tests/test_service_availability_schema.py::test_migration_leaves_the_packages_it_finds_in_always
ERROR tests/test_service_availability_schema.py::test_migration_gives_a_package_inserted_later_date_ranges
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_lead_time_below_one_day
ERROR tests/test_service_availability_schema.py::test_migration_refuses_a_window_that_ends_before_it_starts
ERROR tests/test_service_availability_schema.py::test_migration_downgrade_drops_what_it_added_and_keeps_the_packages
44 passed, 8 errors in 0.97s
```

**Resultado de la medida 2 (corrige la fila):** cambian **nueve líneas de aserción, no tres**:
`tests/test_models_schema.py:73`, `:89`, `:102`, `:109`, `:115`, `:127` y `:214`, y `tests/test_reservations_schema.py:336`
y `:346` (confirmadas las nueve que leyó la sesión Mentor sin medir). Además, **dos fixtures** dejan **8 tests en error**
sin que se toque ninguna aserción: `tests/test_reservations_schema.py:248-261` (create_all `:253`, downgrade `:258`; 3
tests) y `tests/test_service_availability_schema.py:168-181` (create_all `:173`, downgrade `:178`; 5 tests) — las cuatro
líneas que citaba la fila, confirmadas. Fuera de esos tres archivos, nada se mueve (1231 pasan). La `:58` de
`tests/test_models_schema.py` no cambia: es la que compara.

## Patrones de detección (copiables)
```bash
# BE-80: las seis claves con índice de más (deben quedar 0 en app/)
grep -rn --include=*.py "primary_key=True, index=True" app/
# BE-80: los tests que fijan el índice (hoy 6 líneas)
grep -n 'primary_key=True, indexed=True' tests/test_models_schema.py
# BE-80: los seis nombres en tests y migraciones (hoy: 3 en tests; 12 en alembic/, create+drop de las cinco de origen)
grep -rnE --include=*.py "ix_(users|tourist_services|service_images|service_availability_windows|reservations|audit_logs)_id\b" app tests alembic
# BE-80: fixtures que construyen el estado anterior con create_all y corren un downgrade
grep -n 'create_all\|_migrate(connection, "downgrade"' tests/test_reservations_schema.py tests/test_service_availability_schema.py
# BE-81: el valor por defecto en el modelo (hoy 1) y en el test que lo fija (hoy 1)
grep -rn --include=*.py "server_default=AvailabilityMode" app/
grep -n 'availability_mode.*server_default' tests/test_models_schema.py
# BE-81: constructores de paquete en tests (revisar cuáles no dan availability_mode)
grep -rn --include=*.py "TouristService(" tests conftest.py
# Medida reproducible: suite en una copia, con el Python del venv del repo real
cd "<copia>" && /c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rfE
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `9d6f60a` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` = `git rev-parse
  origin/develop`: la rama cuelga del `develop` actual).
- Comando, en `C:\projects\ecotur-asoprado`, sin modificar nada: `./venv/Scripts/python.exe scripts/check.py` → exit 0.
  Python 3.14.3.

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
- pytest: `1247 passed, 60 warnings in 54.11s` (0 fallidos, 0 errores).
- Cobertura total: `99.15%` (`Required test coverage of 92.0% reached. Total coverage: 99.15%`).
- ruff format: `99 files already formatted`; ruff check: `All checks passed!`.
- mypy: `Success: no issues found in 94 source files` (en el primer intento; no hubo bloqueo de Application Control ni
  reintento).
- import-linter: `Contracts: 4 kept, 0 broken.` — `Capas: api | cli -> services -> repositories -> models KEPT`;
  `Los servicios no conocen el transporte HTTP KEPT`; `Los repositorios solo conocen SQLAlchemy y los modelos KEPT`;
  `Los modelos y los schemas no dependen de capas superiores KEPT`.
- docs: `Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).`
- La compuerta no falla antes de tocar nada.

## Conclusión para el planificador
- **BE-80** son seis líneas de modelo, una migración que borre seis índices creados por cinco migraciones (cabeza
  actual `b70a4c1e2d93`), nueve líneas de aserción en dos archivos y dos fixtures (`create_all` + `downgrade()` de
  `b19c3f5a7b32`/`b19b2d4e6a10`) que dejan 8 tests en error; qué hacen esas fixtures es una de las propuestas que la
  fila pide al plan. Nada más de la suite se mueve.
- **BE-81** son una línea de modelo, `tests/test_models_schema.py:95`, cinco constructores sin modo y uno en línea
  (46 tests de 1247, en seis archivos), un test cuya premisa desaparece (`test_service_availability_schema.py:63-70`) y
  dos que siguen verdes sin probar el CHECK (`:73-82`): pasar la compuerta no basta para ese caso.
- **Punto de corte:** las dos fixtures de BE-80 son también de BE-81 (fallan antes, en el `commit` sin modo); unas fases
  de BE-80 que las arreglen sin depender del modo de BE-81 permiten sacar el PR sin BE-81.
- **No tocar:** los otros `index=True` (cédula, correo, `audit_logs`), los `upgrade`/`downgrade` de las migraciones de
  origen (ya aplicadas en PostgreSQL: David vio `ix_reservations_id` en el paso M3 de BE-19, bitácora `2026-12-03`), ni los tests que prueban el `DEFAULT` de `b19b2d4e6a10` (`:193-209`, `:268-286`), que siguen siendo ciertos
  de esa migración; tampoco la API ni los DTO.
- **Riesgos:** autogenerate no detecta la retirada del `server_default` (`compare_server_default` sin activar en
  `alembic/env.py`); el CI nunca corre una migración contra PostgreSQL y el CD corre `alembic upgrade head` en los tres
  entornos (`cd-pipeline.yml:62`, `:91`, `:120`), así que, antes del merge, la ronda de David es la única que corre las
  migraciones nuevas contra PostgreSQL.

## Adenda — decisiones de David antes de planear (17 dic 2026, de las 11:13 a las 13:28; escrita el 17 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera alternativas
medidas y la elección la aprueba David en el plan; lo demás (fases, tests, commits) es suyo. Regla del verificador: no
reescribir, añadir. **Veredicto aceptado: confirmada, las dos partes. Línea base aceptada:** `9d6f60a`, con la
compuerta completa en verde (1247 passed · 99,15 % · ruff 0 en 99 · mypy 0 en 94 · 4 kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había decidido
en las filas BE-80 y BE-81 (`docs/backlog.md:138` y `:139`). La sección B son sus decisiones del 17 dic. El texto
literal de cada mensaje suyo está en `docs/bitacora/2026-12-17.md`.

Contraste de la sesión Mentor contra el código de `264b684` (solo lectura; no repitió las dos medidas, la compuerta ni
la sonda del rincón 1, y no abrió el `venv`): coinciden las seis claves primarias, los seis `create_index` y sus
`drop_index`, la cadena de revisiones, las nueve líneas de aserción, las dos fixtures, los constructores de paquete,
`alembic/env.py`, las líneas del CD y del CI y las citas de los planes de BE-19 y de BE-73; y las cifras de las dos
medidas suman lo que dicen sus tablas. **Una fe de erratas:** la línea 353 dice "cinco constructores sin modo y uno en
línea"; son cuatro `_package()` y uno en línea, cinco en total, los de las líneas 62 a 66.

### A. Decidido antes de esta adenda (David, 4 y 5 dic; transcrito de las filas BE-80 y BE-81)

- **A1. BE-80, qué contiene** (4 dic): quitar `index=True` de la clave primaria de los seis modelos y una migración
  que borre los seis índices `ix_<tabla>_id`.
- **A2. BE-80, qué no contiene:** los demás `index=True` de esos modelos (`app/models/audit.py:36`, `:39`, `:49` y
  `:52`; `app/models/user.py:41` y `:42`).
- **A3. BE-81, qué contiene** (5 dic): una migración que quite el valor por defecto de
  `tourist_services.availability_mode`, el modelo sin `server_default`, y que cada test que inserta un paquete diga
  su modo. **No contiene** cambios en la API ni en los DTO. Su razón: si un paquete no se puede crear sin modo, la
  columna no debe tener uno por defecto.
- **A4. Para qué sirve BE-81 además** (nota de la fila, del 10 dic): desde BE-73, un `INSERT` por SQL sin modo es la
  única vía a un paquete en `date_ranges` sin franjas. Sin el valor por defecto, la base rechaza ese `INSERT`: es el
  sitio donde una inserción manual sin modo falla de forma ruidosa.
- **A5.** Severidad Baja las dos (la de BE-81, "por la priorización de tiempos", no por ser algo menor); bloque
  `B-PAGOS`. Al cliente no le piden nada: ningún contrato cambia.

### B. Decidido por David el 17 dic

- **B1. Un solo ítem** (11:13): BE-80, con BE-81 como fila hija en fases propias (AGENTS §8): una carpeta, un plan,
  un PR y una ronda suya contra PostgreSQL. **Las fases de BE-80 van primero.**
- **B2. Punto de corte** (11:13; es su condición para el plan): el plan lo declara. Si BE-81 se complica, el PR sale
  con las fases de BE-80 y BE-81 vuelve a ser ítem propio; las fases van ordenadas para que eso sea posible sin
  deshacer nada. Consecuencia, que coincide con la conclusión del verificador: ninguna fase de BE-80 depende de algo
  que solo exista con BE-81, y lo que BE-80 arregle en las dos fixtures no depende del modo.
- **B3. `alembic check` y los valores por defecto** (13:17; rincón 6): `alembic/env.py` no se toca en este ítem. Que
  el valor por defecto de `availability_mode` se quitó de la base lo comprueba David en su paso contra PostgreSQL con
  una consulta directa al catálogo, antes y después de migrar, y no con `alembic check`, que para ese cambio responde
  lo mismo las dos veces. Activar la comparación de valores por defecto es la fila BE-87 del backlog, en `B-FUTURO`.
- **B4. BE-81 lleva un ADR nuevo, no un addendum** (13:28). Quitar el valor por defecto invierte una frase de
  ADR-0027, punto 1 ("El valor por defecto de la columna, `date_ranges`, se queda", en la línea 31 de su archivo), que
  repite su línea "Supersede parcialmente" (línea 9) y que venía de ADR-0026, punto 1 (línea 24 del suyo); ADR-0027 ya
  nombra BE-81 en su línea 85. Invertir un punto no cabe en un addendum (ADR-0009, punto 3). El ADR nuevo supersede
  parcialmente a ADR-0027 y toma el siguiente número libre (hoy, el 0033). **Lo escribe una fase de BE-81, no de
  BE-80** (B2). Antes de dictarlo, busca en ADR-0026 y en ADR-0027 cada frase que la decisión deja inexacta, no solo
  esas cuatro líneas, y di qué líneas de estado cambian.
- **B5. Las migraciones de origen no se editan** (13:24): ni el `upgrade()` ni el `downgrade()` de las cinco que
  crean los seis índices, ni los de `b19b2d4e6a10` por su valor por defecto. Ya están aplicadas en `develop`.
- **B6. Cómo se compara el estado final** (13:24; es su instrucción del 13 dic, que rigió BE-82, confirmada para este
  ítem): en "Qué medí y qué no", el estado final lado a lado con la línea base de las líneas 320 a 346 (formato, ruff,
  mypy, contratos, tests, cobertura y líneas sin cubrir), con archivo y línea para cada cifra que baje. Los tests no
  bajan y la cobertura no baja de 99,15 % en ninguna fase. **Y la compuerta se mide también en el punto de corte**
  (B2), no solo en el estado final.
- **B7. Ningún commit de este ítem lleva `!`** (13:24): no cambia ninguna ruta, código, cuerpo ni comando de
  `app/cli/` (ADR-0025, punto 1).

### C. Propón (alternativas medidas; la elección la aprueba David en el plan)

David decidió C6 a las 13:28 (es B4). Los demás siguen abiertos: donde la sesión Mentor recomienda o lee algo, es
suyo y no una decisión de David, salvo donde dice que él está de acuerdo.

- **C1. Una migración o dos encadenadas** (pedido por David, 11:13). Dato: con B2, lo de BE-81 tiene que poder no
  salir.
- **C2. Las dos fixtures que arman el estado anterior** (`tests/test_reservations_schema.py:248-261` y
  `tests/test_service_availability_schema.py:168-181`): cómo lo arman cuando el modelo ya no crea el índice que el
  `downgrade()` viejo borra. Las migraciones de origen no se editan (B5). Mide al menos dos formas: correr antes el
  `downgrade()` de la migración nueva, que devuelve los índices; y crear en la fixture el índice que falta. Di
  además por qué las otras fixtures con el mismo patrón no se mueven con BE-80 (`tests/test_email_case.py:89-90`,
  `tests/test_migration_email_verified_at.py:52` y `:63`, `tests/test_migration_party_size.py:58` y `:69`,
  `tests/test_migration_verification_sent_at.py:53` y `:64`, y `tests/test_reservations_schema.py:303` y `:308`).
- **C3. Que el índice de más no reaparezca:** un test sobre los modelos que falle si una clave primaria lleva
  `index=True`, y el texto de una regla para AGENTS §3. De BE-80 no habla ningún ADR (`grep` de `index=True`, `ix_` y
  "clave primaria" en `docs/adr/` y en `AGENTS.md`, vacío): di si hace falta uno.
- **C4. BE-81, qué modo declaran** los cuatro `_package()` y el constructor en línea (líneas 62 a 66). Dato de la
  sesión, con el que David está de acuerdo (13:24): `date_ranges` es lo que hoy reciben por defecto, y con él cada
  test sigue probando lo mismo. Si al medir encuentras una razón en contra, tráela.
- **C5. BE-81, los tests de los rincones 1 a 3:**
  `test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead` prueba lo que BE-81 quita, y qué pasa a probar es
  tuyo (lectura de la sesión, con A3 y A4, con la que David está de acuerdo, 13:24: sin modo, la base rechaza el
  paquete; la antelación sigue naciendo en 1);
  los dos casos de `test_a_lead_time_below_one_day_is_refused` tienen que volver a fallar por el CHECK y no por el
  modo, y si puede distinguirse sin afirmar sobre texto, mejor; y `tests/test_models_schema.py:95`.
- **C6.** Decidido por David: B4.
- **C7. Los pasos de David contra PostgreSQL,** una ronda, después de la última fase de código, separables por B2:
  para BE-80, los índices sobre `id` de las seis tablas antes y después (dos y uno), la ida y la vuelta de la
  migración y `alembic check`; para BE-81, el valor por defecto leído del catálogo antes y después (B3) y un `INSERT`
  sin modo que la base rechaza, entre `BEGIN` y `ROLLBACK`.

### D. Avisos para planear y ejecutar

- **Mide antes de entregar,** como en BE-17, BE-70 y BE-82: en copias `git archive` del `HEAD`, nunca sobre el árbol,
  con `./venv/Scripts/python.exe` por ruta; RED y GREEN de cada fase; la compuerta completa del estado final **y la
  del estado en el punto de corte** (B2); los mutantes de cada fase en su copia; y los comandos de la Verificación
  final. Declara qué mediste y qué no.
- **La tabla lado a lado y la compuerta en el punto de corte** son B6: decididas, no avisos.
- **Lo que no puedes medir:** nada contra la base de David. **No leas `.env`.** El ítem toca `app/models/` y
  `alembic/`: las migraciones se miden en SQLite, y su SQL para PostgreSQL, generado sin base, como hacen los tests
  de las migraciones que ya existen. Lo que escribas de PostgreSQL sin haberlo medido, márcalo "de memoria": en los
  pasos de David, solo lo que vaya en negrita detiene.
- **`alembic check`:** compara índices y no valores por defecto (rincón 6). Que reporta los seis índices cuando el
  modelo ya no los declara y la base los tiene lo dice la verificación y no lo midió nadie.
- **Ruff no mira las migraciones** (`pyproject.toml:66` excluye `alembic/versions`; fila BE-84 del backlog): no es un
  fallo de ninguna fase.
- **Los pasos de David** van para `cmd`: cada `set` en un bloque aparte, líneas cortas, lo esperado aparte, ninguna
  clave ni token en lo que se pega, y la ventana de cada bloque dicha en él. El primero comprueba a qué base está
  conectado antes de cambiar nada (`alembic current` tiene que dar `b70a4c1e2d93`). Una consulta sobre el catálogo
  filtra por tabla, y una cifra esperada se cuenta con un comando. En su Windows un PostgreSQL instalado escucha en
  el puerto 5433 y `docker-compose.yml` reserva el 8000; su contenedor es `ecotur_postgres`, en el 5432.
- **La viñeta de AGENTS §3** de este ítem la commitea David después de la última auditoría.

### Fuera de este ítem

Activar la comparación de valores por defecto en `alembic/env.py` (fila BE-87); los demás `index=True`; ruff sobre
las migraciones (fila BE-84); los índices de lectura de reservas (fila BE-86); los `.pyc` del rincón 8; y dónde vive
para los ítems siguientes la instrucción de David del 13 dic, que él no ha decidido.
