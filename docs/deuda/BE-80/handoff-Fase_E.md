# Handoff — BE-80 · Fase E (los cinco paquetes de prueba dicen su modo)

- **Commit de la fase:** `52f94e3` — `test(services): name the availability mode of every test package` (mensaje
  extraído de `plan.md:436-448` sin la sangría de dos espacios; el cuerpo crudo del commit, `git cat-file -p HEAD`
  tras la cabecera, comparado con `diff`: idéntico, con el trailer). Padre: `3ebf8e8`.
- **Rama:** `item/be-80`. Ejecutado el 17 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `3ebf8e8`.
- `current_target` = `Fase_E`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada, línea 321): `9d6f60a`. `git rev-parse --short origin/develop` → `9d6f60a`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `9d6f60a`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `100 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 95 source files` · `Analyzed 67 files, 224 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1254 passed, 60 warnings in 52.06s` ·
  `TOTAL 1626 10 250 6 99.15%`. Igual que la salida de D; frente a la línea base de `verificacion.md` (1247, 99
  archivos, mypy 94), +7 tests y +1 archivo, los de B y C. Nada peor.

## Archivos tocados (los cinco de la fase, ninguno más)

- `tests/test_fixtures_contract.py`
- `tests/test_migration_party_size.py`
- `tests/test_reservations_schema.py`
- `tests/test_service_availability_schema.py`
- `tests/test_service_repository.py`

Método, sin ediciones a mano: el bloque `~~~~diff` del Anexo E (`plan.md:1274-1431`, 158 líneas) extraído al
scratchpad; `git hash-object` de los cinco archivos antes de aplicar → `baafe1b`, `a98fe3c`, `9616e67`, `2240e33`,
`f7907c5` (los blobs de partida del Anexo); `git -c core.autocrlf=false apply --check` sin error; aplicado entero (E
solo tiene tests); `git hash-object` después → `4921113`, `6b21e4b`, `558ff9e`, `888696e`, `2343a84` (los blobs de
destino del Anexo).

## Diff del commit (`git show --stat --format= 52f94e3`)

```
 tests/test_fixtures_contract.py           |  7 +++++--
 tests/test_migration_party_size.py        |  9 +++++++--
 tests/test_reservations_schema.py         |  7 +++++--
 tests/test_service_availability_schema.py | 23 +++++++++++++++++++----
 tests/test_service_repository.py          |  2 ++
 5 files changed, 38 insertions(+), 10 deletions(-)
```

## RED y la medida del criterio (con el modelo de F aplicado solo, fuera del árbol)

E no cambia lo que guarda ningún test; el plan mide su RED con el modelo de F sin la línea del `server_default`. Para
no tocar `app/models/service.py` (archivo de F) en el árbol, las dos medidas se hicieron en copias `git archive HEAD`
del scratchpad (`…\scratchpad\be80E\sD-F` y `…\sE-F`), sin `.env`, con
`C:/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rfE` y cwd = la copia. En
cada copia se borró solo la línea 69 (`server_default=AvailabilityMode.date_ranges.value,`). Una sonda desechable en
`sD-F` imprimió `…\scratchpad\be80E\sD-F\app\models\service.py` como el módulo importado (borrada antes de medir).

- **Sobre D** (`sD-F`, HEAD `3ebf8e8` + modelo de F): `33 failed, 1208 passed, 60 warnings, 13 errors in 67.47s`,
  exit 1. Por archivo: `test_service_repository.py` 13 failed; `test_reservations_schema.py` 13 failed y 5 errores;
  `test_service_availability_schema.py` 4 failed y 5 errores; `test_migration_party_size.py` 3 errores;
  `test_fixtures_contract.py` 2 failed; `test_models_schema.py` 1 failed. Lo que dice el plan.
- **Sobre E** (`sE-F`, HEAD `3ebf8e8` + los cinco archivos de E + modelo de F): `1 failed, 1253 passed, 60 warnings in
  52.22s`, exit 1; el único:
  `FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[tourist_services]`, la línea que
  congela el valor y cambia en F. Lo que dice el plan.

## Compuerta de salida

`ruff` y `mypy` sobre los cinco archivos tocados: `5 files already formatted`, `All checks passed!`,
`Success: no issues found in 5 source files`.

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento, sin bloqueo de Application Control.
Cifras: `Python 3.14.3` · `100 files already formatted` · `All checks passed!` ·
`Success: no issues found in 95 source files` · `Analyzed 67 files, 224 dependencies.` ·
`Capas: api | cli -> services -> repositories -> models KEPT` · `Los servicios no conocen el transporte HTTP KEPT` ·
`Los repositorios solo conocen SQLAlchemy y los modelos KEPT` ·
`Los modelos y los schemas no dependen de capas superiores KEPT` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`Required test coverage of 92.0% reached. Total coverage: 99.15%` · `1254 passed, 60 warnings in 50.17s`.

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

Criterio de aceptación del plan (`1254 passed, 60 warnings`, 99,15 %, 100 archivos, mypy 95, y la medida de arriba):
cumplido. Ratchet contra la línea base: tests 1247 → 1254 (0 fallidos; los +7 son de B y C, E no añade); cobertura
99,15 % → 99,15 %; contratos 4 kept → 4 kept; ruff 0 → 0; mypy 0 → 0 (95 archivos). Ninguna cifra baja.

## Verificación final, lo que mueve E (medido sobre `52f94e3`)

- 12: `availability_mode=AvailabilityMode` / `"availability_mode": AvailabilityMode` → `1` en cada uno de los cinco
  archivos (su valor final).
- 13: `grep -c "SQLITE_CONSTRAINT_" tests/test_service_availability_schema.py` → `1` (el `CHECK`; F añade el
  `NOTNULL` y lo lleva a 2).
- 10: `1` y `1`, sin cambios: el valor por defecto lo quita F.
- 15: `git log --format=%s 30ad787..HEAD | grep -c '!:'` → `0`.
- 16: 15 archivos desde `30ad787` (alembic 1, app 4, docs/adr 3, tests 7): los 12 de D más
  `tests/test_fixtures_contract.py`, `tests/test_migration_party_size.py` y `tests/test_service_repository.py`; los
  otros dos de E ya estaban desde B. Con F (+1 migración, +1 test) quedan 17; con G, 18.

## test-sanitizer (solo como checklist, "Ecotur Enterprise Test Standards")

1. Mocks: E no añade ninguno. 2. Fixtures DRY: no hay preparación nueva de usuarios ni tokens; los cuatro `_package()` y
la fixture ya existían y solo reciben el modo. 3. Inglés: `_broken_constraint`, `refused`, `error`. 4. Contratos JSON:
no aplica. 5. ABAC: no aplica. AGENTS §5: la aserción nueva compara `sqlite_errorname`, un código de SQLite, no texto
en español. Nada que reescribir.

## Residuales y dudas

- Ninguno nuevo. Las copias del scratchpad (`…\scratchpad\be80E\`) quedan fuera del repositorio.
- Fuera de alcance, sin tocar: `app/models/service.py` y la migración (F); los siete constructores que ya daban el modo.
- Siguiente: `Fase_F`.
