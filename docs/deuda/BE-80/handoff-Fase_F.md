# Handoff — BE-80 · Fase F (el modelo y la migración `b81a3e6f0c52`, sin valor por defecto)

- **Commit de la fase:** `20c995f` — `feat(services): refuse a package without a mode in the database` (mensaje
  extraído de `plan.md:471-490` sin la sangría de dos espacios; el cuerpo crudo del commit, `git cat-file -p HEAD`
  tras la cabecera, comparado con `diff`: idéntico, con el trailer). Padre: `13f404a`.
- **Rama:** `item/be-80`. Ejecutado el 17 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `13f404a`.
- `current_target` = `Fase_F`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada, línea 321): `9d6f60a`. `git rev-parse --short origin/develop` → `9d6f60a`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `9d6f60a`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `100 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 95 source files` · `Analyzed 67 files, 224 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1254 passed, 60 warnings in 51.56s` ·
  `TOTAL 1626 10 250 6 99.15%`. Igual que la salida de E; frente a la línea base de `verificacion.md` (1247, 99
  archivos, mypy 94), +7 tests y +1 archivo, los de B y C. Nada peor.

## Archivos tocados (los cinco de la fase, ninguno más)

- `app/models/service.py`
- `alembic/versions/b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py` (nuevo)
- `tests/test_migration_availability_mode_default.py` (nuevo)
- `tests/test_models_schema.py`
- `tests/test_service_availability_schema.py`

Método, sin ediciones a mano: el bloque `~~~~diff` del Anexo F (`plan.md:1437-1711`, 275 líneas) extraído al
scratchpad; `git hash-object` de los tres archivos existentes antes de aplicar → `97404b7` (`service.py`), `0f80361`
(`test_models_schema.py`), `888696e` (`test_service_availability_schema.py`), los blobs de partida del Anexo;
`git -c core.autocrlf=false apply --check` del parche entero sin error; aplicado primero con `--include="tests/*"`
(RED) y luego con `--exclude="tests/*"` (GREEN). Blobs en el commit (`git rev-parse HEAD:<ruta>`): `46666f0`,
`ab354b9`, `ab22ba1`, `51e4102` (migración), `c1c573a` (test nuevo), los blobs de destino del Anexo.

## Diff del commit (`git show --stat --format= 20c995f`)

```
 ...services_availability_mode_without_a_default.py |  36 +++++
 app/models/service.py                              |   7 +-
 tests/test_migration_availability_mode_default.py  | 152 +++++++++++++++++++++
 tests/test_models_schema.py                        |   2 +-
 tests/test_service_availability_schema.py          |  19 ++-
 5 files changed, 209 insertions(+), 7 deletions(-)
```

La primera línea es `alembic/versions/b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py`.

## RED (solo los tests del Anexo aplicados, en el árbol)

`./venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rfE` → exit 1,
`4 failed, 1253 passed, 60 warnings, 5 errors in 48.40s`:

```
FAILED tests/test_migration_availability_mode_default.py::test_postgresql_upgrade_only_drops_the_default
FAILED tests/test_migration_availability_mode_default.py::test_postgresql_downgrade_sets_date_ranges_again
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]
FAILED tests/test_service_availability_schema.py::test_a_package_that_names_no_mode_is_refused
ERROR tests/test_migration_availability_mode_default.py::test_upgrade_drops_the_default_and_keeps_the_column_not_null
ERROR tests/test_migration_availability_mode_default.py::test_upgrade_refuses_a_package_that_names_no_mode
ERROR tests/test_migration_availability_mode_default.py::test_upgrade_keeps_the_lead_time_check
ERROR tests/test_migration_availability_mode_default.py::test_upgrade_keeps_every_package_and_its_mode
ERROR tests/test_migration_availability_mode_default.py::test_downgrade_gives_a_package_without_a_mode_date_ranges
```

Motivos: los siete de la migración, `FileNotFoundError` (la migración no existía); `[tourist_services]`, el esquema
congelado esperaba `server_default=None` y el modelo daba `'date_ranges'`;
`test_a_package_that_names_no_mode_is_refused`, `Failed: DID NOT RAISE <class 'sqlalchemy.exc.IntegrityError'>`. Es
exactamente el RED del plan.

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento, sin bloqueo de Application Control.
Cifras: `Python 3.14.3` · `101 files already formatted` · `All checks passed!` ·
`Success: no issues found in 96 source files` · `Analyzed 67 files, 224 dependencies.` ·
`Capas: api | cli -> services -> repositories -> models KEPT` · `Los servicios no conocen el transporte HTTP KEPT` ·
`Los repositorios solo conocen SQLAlchemy y los modelos KEPT` ·
`Los modelos y los schemas no dependen de capas superiores KEPT` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`Required test coverage of 92.0% reached. Total coverage: 99.15%` · `1262 passed, 60 warnings in 48.96s`.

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

Sobre los archivos tocados:

- `app/models/service.py` y los tres tests: `python -m ruff check` → `All checks passed!`; `ruff format --check` →
  `4 files already formatted`.
- La migración, con la configuración del proyecto (`--force-exclude`): `warning: No Python files found under the given
  path(s)` y `All checks passed!`, porque `alembic/versions` está en `extend-exclude`. Pasada a mano, sin
  `--force-exclude`: `Found 5 errors.` (UP035, I001, UP007 ×3) y `1 file would be reformatted`; los mismos 5 que da
  `b80a1d4c7e29` pasada a mano (`Found 5 errors.`): el estilo de la plantilla `alembic/script.py.mako`, `(backlog
  BE-84)`, fuera de alcance por el plan. No se tocó el Anexo.
- `python -m mypy` sobre los cinco → `Success: no issues found in 5 source files`.

Ratchet contra la línea base: tests 1247 → 1262 (0 fallidos; +1 de B, +6 de C, +8 de F); cobertura 99,15 % → 99,15 %;
contratos 4 kept → 4 kept; ruff 0 → 0 (99 → 101 archivos, los dos tests de migración); mypy 0 → 0 (94 → 96 archivos).
Ninguna cifra baja. Es el criterio de aceptación de la fase (`1262 passed, 60 warnings`, 99,15 %, 101 archivos, mypy
96).

`./venv/Scripts/python.exe -m alembic heads` → `b81a3e6f0c52 (head)`.

## Mutantes del criterio de aceptación (MF1 a MF5)

Cada uno en una copia `git archive HEAD` (sobre `13f404a`) con los cinco archivos de la fase encima, en
`C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\be80F_mut\{mf1,…,mf5}`, sin `.env` (comprobado en
la copia base). Una sonda desechable en la base imprimió
`…\scratchpad\be80F_mut\base\app\__init__.py | …\scratchpad\be80F_mut\base\app\models\service.py` como los módulos
importados (borrada antes de copiar). Comando: `/c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p
no:cacheprovider -q -rfE`, cwd = la copia, una corrida a la vez. Cada mutación, un reemplazo exacto de una línea con
`…\scratchpad\be80F_tools\mutate.py`, que exige una sola aparición. Nada sobre el árbol.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| MF1 | `server_default=AvailabilityMode.date_ranges.value,` vuelve al modelo | `FAILED …test_table_columns_match_the_frozen_schema[tourist_services]`, `…test_a_package_that_names_no_mode_is_refused` · `2 failed, 1260 passed, 60 warnings in 49.92s` — muerto |
| MF2 | el `upgrade()` no hace nada (su `alter_column` pasa a `pass`) | `FAILED …test_upgrade_drops_the_default_and_keeps_the_column_not_null`, `…test_upgrade_refuses_a_package_that_names_no_mode`, `…test_postgresql_upgrade_only_drops_the_default` · `3 failed, 1259 passed, 60 warnings in 49.33s` — muerto |
| MF3 | el `downgrade()` no hace nada (su `alter_column` pasa a `pass`) | `FAILED …test_upgrade_drops_the_default_and_keeps_the_column_not_null`, `…test_downgrade_gives_a_package_without_a_mode_date_ranges`, `…test_postgresql_downgrade_sets_date_ranges_again` · `3 failed, 1259 passed, 60 warnings in 50.34s` — muerto |
| MF4 | el `upgrade()` además `nullable=True` | `FAILED …test_upgrade_drops_the_default_and_keeps_the_column_not_null`, `…test_upgrade_refuses_a_package_that_names_no_mode`, `…test_postgresql_upgrade_only_drops_the_default` · `3 failed, 1259 passed, 60 warnings in 48.98s` — muerto |
| MF5 | el `upgrade()` pone `server_default='always'` | `FAILED …test_upgrade_drops_the_default_and_keeps_the_column_not_null`, `…test_upgrade_refuses_a_package_that_names_no_mode`, `…test_postgresql_upgrade_only_drops_the_default` · `3 failed, 1259 passed, 60 warnings in 49.69s` — muerto |

Las cinco cifras son las de la tabla de mutantes del plan.

## Verificación final, lo que vale tras F (medido sobre `20c995f`)

- 1: `0`. 2: `0`. 3: `30`. 4: `tests/test_reservations_schema.py:5`, `tests/test_service_availability_schema.py:3`.
  5: `6`. 6: `1`.
- 7: `ls alembic/versions/*.py | wc -l` → `15`; `alembic heads` → `b81a3e6f0c52 (head)`.
- 8: `0`. 9: `0` y `0` (`alembic/env.py` sin cambios, sin `compare_server_default`).
- 10: `0` y `0` (eran `1` y `1`). 11: `grep -c "column's default" app/models/service.py` → `0` (era `1`).
- 12: `1` en cada uno de los cinco archivos. 13: `grep -c "SQLITE_CONSTRAINT_"` → `2` (el `CHECK` de E y el `NOTNULL`
  de F).
- 14: ADR-0033 → `1`; `ADR-0033` en las líneas de estado de ADR-0026 y ADR-0027 → `1` y `1`; `<fecha>` → `0`, `0` y
  `0`.
- 15: `git log --format=%s 30ad787..HEAD | grep -c '!:'` → `0`.
- 16: `17` archivos desde `30ad787`: alembic 2, app 4, docs/adr 3, tests 8. Es el "17" del plan antes de G; con G, 18.
- 17: la compuerta de arriba (`1262`, `101`, `96`).

## test-sanitizer (solo como checklist, "Ecotur Enterprise Test Standards")

1. Mocks: F no añade ninguno. 2. Fixtures DRY: no hay usuarios ni tokens; `pre_migration_db` arma su base con
`create_all` y el `downgrade()`, como `tests/test_migration_party_size.py`. 3. Inglés: nombres, variables, docstrings
y aserciones; los nombres de paquete (`Paquete Que Ya Existia Siempre`…) son datos guardados, como los de los tests que
ya existían, no texto que lee el usuario. 4. Contratos JSON y 5. ABAC: no aplican. AGENTS §5: la aserción nueva del
rincón 2 compara `sqlite_errorname` (`SQLITE_CONSTRAINT_NOTNULL`), un código, no un mensaje. El test de la migración
tiene un camino feliz (el `upgrade()`), dos de fallo (el `INSERT` sin modo y el `CHECK` tras la reconstrucción) y
cuatro de borde (las filas conservan su modo, la bajada devuelve `date_ranges` y el SQL de PostgreSQL de cada sentido).
Cumple; nada reescrito.

## Residuales y dudas

- **BE-84 (ya registrado):** la migración nueva, pasada a ruff a mano, da los mismos 5 hallazgos de plantilla que
  `b80a1d4c7e29`; la compuerta no la mira (`extend-exclude`). Fuera de alcance por el plan; no se tocó.
- **Pendiente de David, después de este commit:** su ronda PG0 a PG-fin contra PostgreSQL (plan, "Pasos de David
  contra PostgreSQL"). Este ejecutor no la corrió, no tocó ninguna base real ni leyó `.env`.
- Las copias del scratchpad (`…\scratchpad\be80F\`, `…\be80F_mut\`, `…\be80F_tools\`) quedan fuera del repositorio.
- Fuera de alcance, sin tocar: `alembic/env.py` y `compare_server_default` (B3, BE-87); `b19b2d4e6a10` y sus tests
  (B5); la API y los DTO (A3).
- Sin dudas sobre el plan. Siguiente: `Fase_G` (E1, nota 3).
