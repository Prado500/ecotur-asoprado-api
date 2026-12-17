# Handoff — BE-80 · Fase B (las otras cuatro tablas, la guarda y las fixtures de las migraciones viejas)

- **Commit de la fase:** `5747658` — `refactor(models): drop index=True from the package and reservation keys`
  (mensaje extraído de `plan.md:336-354` sin la sangría; el cuerpo crudo del commit, `git cat-file -p HEAD` tras la
  cabecera, comparado con `diff`: idéntico, con el trailer). Padre: `7dfd194`.
- **Rama:** `item/be-80`. Ejecutado el 17 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `7dfd194`.
- `current_target` = `Fase_B`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada, línea 321): `9d6f60a`. `git rev-parse --short origin/develop` → `9d6f60a`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `9d6f60a`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `99 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 94 source files` · `Analyzed 67 files, 224 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1247 passed, 60 warnings in 51.37s` ·
  `TOTAL 1626 10 250 6 99.15%`. Igual que la línea base de `verificacion.md` (líneas 320 a 346) y que la salida de A.

## Archivos tocados

- `app/models/service.py` (tres líneas: `id` sin `index=True` en `TouristService`, `ServiceImage` y
  `ServiceAvailabilityWindow`).
- `app/models/reservation.py` (una línea: `id` sin `index=True` en `Reservation`).
- `tests/test_models_schema.py` (cuatro líneas del esquema congelado sin `indexed=True`;
  `test_reservations_have_exactly_their_three_indexes` → `…_two_indexes`, sin `"ix_reservations_id",` y con docstring;
  test nuevo `test_no_index_repeats_a_primary_key`).
- `tests/test_reservations_schema.py` (`_add_the_index_on_id`, llamada tras `create_all` en `pre_migration_db` y en
  `before_one_pending_db`).
- `tests/test_service_availability_schema.py` (`_add_the_index_on_id`, llamada tras `create_all` en
  `pre_migration_db`).

Método: el bloque `~~~~diff` del Anexo B (`plan.md:794-970`, 177 líneas) extraído al scratchpad;
`git -c core.autocrlf=false apply --check` con `--include="tests/*"` y con `--exclude="tests/*"`, los dos sin error.
Primero `apply --include="tests/*"` (RED), después `apply --exclude="tests/*"` (GREEN). Las líneas `index` del
`git diff` resultante coinciden con las del Anexo (`1efbc4e..f1167d8`, `580580b..97404b7`, `df41a86..0f80361`,
`883bde9..9616e67`, `805a233..2240e33`), y `git show HEAD --format=` comparado con `diff` contra el bloque extraído:
idéntico. Ninguna edición a mano.

Las aserciones que el plan pide sin cambios (`tests/test_reservations_schema.py:336` y `:346` en la base) están ahora en
`:347` y `:357` por las once líneas añadidas encima; su contenido (`"ix_reservations_id",`) no aparece en el diff.

## RED (solo los tests del Anexo B aplicados)

`./venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`:

```
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[reservations]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[service_availability_windows]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[service_images]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]
FAILED tests/test_models_schema.py::test_reservations_have_exactly_their_two_indexes
FAILED tests/test_models_schema.py::test_no_index_repeats_a_primary_key - Ass...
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
6 failed, 1232 passed, 60 warnings, 10 errors in 51.88s
```

Causa de los 10 errores (conteo de la salida): `index ix_reservations_id already exists` (5) e
`index ix_service_availability_windows_id already exists` (5): el modelo aún creaba el índice. Lo esperado por el plan:
`6 failed, 1232 passed, 60 warnings, 10 errors`, con esa causa. Coincide.

## Diff del commit (`git show --stat --format= 5747658`)

```
 app/models/reservation.py                 |  2 +-
 app/models/service.py                     |  6 +++---
 tests/test_models_schema.py               | 25 +++++++++++++++++++------
 tests/test_reservations_schema.py         | 11 +++++++++++
 tests/test_service_availability_schema.py | 12 ++++++++++++
 5 files changed, 46 insertions(+), 10 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento, sin bloqueo de Application Control.
Cifras: `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files` ·
`Analyzed 67 files, 224 dependencies.` · `Capas: api | cli -> services -> repositories -> models KEPT` ·
`Los servicios no conocen el transporte HTTP KEPT` · `Los repositorios solo conocen SQLAlchemy y los modelos KEPT` ·
`Los modelos y los schemas no dependen de capas superiores KEPT` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`Required test coverage of 92.0% reached. Total coverage: 99.15%` · `1248 passed, 60 warnings in 52.37s`.

Bloque RESUMEN literal:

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

Cobertura: `TOTAL 1626 10 250 6 99.15%`. Líneas sin cubrir, las mismas diez de la línea base:

```
app\db\database.py                            13      4      0      0  69.23%   31-35
app\main.py                                   58      1     18      1  97.37%   88
app\repositories\user_repository.py           57      1      6      1  96.83%   95
app\schemas\user.py                           60      2      8      2  94.12%   112, 126
app\services\tourist_services_service.py     132      2     46      2  97.75%   76, 352
```

Sobre los archivos tocados (los cinco):
`python -m ruff check …` → `All checks passed!`; `python -m ruff format --check …` → `5 files already formatted`;
`python -m mypy …` → `Success: no issues found in 5 source files`.

Ratchet contra la línea base: tests 1247 → 1248 (0 fallidos; +1, la guarda); cobertura 99,15 % → 99,15 %; contratos
4 kept → 4 kept; ruff 0 → 0 (99 archivos); mypy 0 → 0 (94 archivos). Ninguna cifra baja. Es el criterio de aceptación
de la fase (`1248 passed, 60 warnings`, 99,15 %, 99 archivos, mypy 94).

## Mutantes del criterio de aceptación

Cada uno en una copia `git archive HEAD` (sobre `7dfd194`) con los cinco archivos de la fase encima, en
`C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\be80B_mut\{mb1,…,mb5}` (sin `.env`; en `mb1`,
`import app` imprime `…\scratchpad\be80B_mut\mb1\app\__init__.py`), con
`/c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rfE`, cwd = la copia, una
corrida a la vez. Nada sobre el árbol.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| MB1 | `Index("ix_users_id", "id")` explícito en `__table_args__` de `User` | `FAILED …test_no_index_repeats_a_primary_key` · `1 failed, 1247 passed, 60 warnings in 53.54s` — muerto |
| MB2 | `index=True` vuelve a `reservations.id` | `FAILED …[reservations]`, `…_two_indexes`, `…test_no_index_repeats_a_primary_key`; 5 `ERROR` en `tests/test_reservations_schema.py` · `3 failed, 1240 passed, 60 warnings, 5 errors in 51.05s` — muerto |
| MB3 | `index=True` vuelve a `service_availability_windows.id` | `FAILED …[service_availability_windows]`, `…test_no_index_repeats_a_primary_key`; 5 `ERROR` en `tests/test_service_availability_schema.py` · `2 failed, 1241 passed, 60 warnings, 5 errors in 51.37s` — muerto |
| MB4 | `index=True` vuelve a `tourist_services.id` | `FAILED …[tourist_services]`, `…test_no_index_repeats_a_primary_key` · `2 failed, 1246 passed, 60 warnings in 51.29s` — muerto |
| MB5 | `index=True` vuelve a `service_images.id` | `FAILED …[service_images]`, `…test_no_index_repeats_a_primary_key` · `2 failed, 1246 passed, 60 warnings in 51.02s` — muerto |

Las cinco cifras son las de la tabla de mutantes del plan.

## Verificación final, lo que mueve B (medido sobre `5747658`)

- 1: `grep -rn --include=*.py "primary_key=True, index=True" app/ | wc -l` → `0` (eran 6; en A, 4; en el corte, 0).
- 2: `grep -c 'primary_key=True, indexed=True' tests/test_models_schema.py` → `0` (eran 6).
- 3: el `grep` de los seis nombres → `18`: tests 6 (las dos aserciones viejas, y docstring y sentencia de cada
  `_add_the_index_on_id`), alembic 12. Eran 15 (0, 3 y 12); C suma los 12 de `b80a1d4c7e29` y llega a los 30 del plan.
- 4: `tests/test_reservations_schema.py:5`, `tests/test_service_availability_schema.py:3` (eran 4 y 2). Es lo del plan.
- 5: `grep -rn --include=*.py "index=True" app/ | wc -l` → `6` (A2: los otros seis, intactos).
- 6: `grep -c "def test_no_index_repeats_a_primary_key" tests/test_models_schema.py` → `1`.
- 8: `git diff --name-only 30ad787..HEAD -- alembic/versions | wc -l` → `0`.
- 9: `alembic/env.py` sin cambios (`0`) y `compare_server_default` → `0`.
- 15: `git log --format=%s 30ad787..HEAD | grep -c '!:'` → `0`.
- 16 (alcance hasta aquí, 7 archivos): `app/models/audit.py`, `app/models/reservation.py`, `app/models/service.py`,
  `app/models/user.py`, `tests/test_models_schema.py`, `tests/test_reservations_schema.py`,
  `tests/test_service_availability_schema.py`.

## test-sanitizer (solo como checklist)

Sin mocks; las fixtures siguen usando `make_user` de `conftest.py` y la preparación nueva es una función de una
sentencia por archivo (cada una crea un índice distinto); nombres, docstrings y aserciones en inglés; sin claves JSON
ni ABAC. Cumple; nada reescrito.

## Residuales y dudas

- Ninguno nuevo. Entre B y C el modelo ya no declara ningún `ix_<tabla>_id` y las bases migradas aún tienen los seis;
  es lo previsto por el plan (Análisis, punto 1) y lo cierra la migración de C.
- Sin dudas sobre el plan.
