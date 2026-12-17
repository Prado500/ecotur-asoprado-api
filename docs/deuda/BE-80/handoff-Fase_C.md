# Handoff — BE-80 · Fase C (la migración `b80a1d4c7e29` borra los seis índices; punto de corte)

- **Commit de la fase:** `c3489c1` — `refactor(db): drop the six indexes that repeated a primary key` (mensaje extraído
  de `plan.md:372-388` sin la sangría; el cuerpo crudo del commit, `git cat-file -p HEAD` tras la cabecera, comparado
  con `diff`: idéntico, con el trailer). Padre: `e8dfc8a`.
- **Rama:** `item/be-80`. Ejecutado el 17 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `e8dfc8a`.
- `current_target` = `Fase_C`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada, línea 321): `9d6f60a`. `git rev-parse --short origin/develop` → `9d6f60a`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `9d6f60a`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `99 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 94 source files` · `Analyzed 67 files, 224 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1248 passed, 60 warnings in 49.53s` ·
  `TOTAL 1626 10 250 6 99.15%`. Igual que la salida de B; frente a la línea base de `verificacion.md` (1247), +1, la
  guarda de B. Nada peor.

## Archivos tocados

- `alembic/versions/b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py` (nuevo; `down_revision`
  `b70a4c1e2d93`; `upgrade()`, seis `op.drop_index`; `downgrade()`, seis `op.create_index(…, ['id'], unique=False)`).
- `tests/test_migration_primary_key_indexes.py` (nuevo; seis tests).

Método: el bloque `~~~~diff` del Anexo C (`plan.md:976-1158`, 183 líneas) extraído al scratchpad;
`git -c core.autocrlf=false apply --check` con `--include="tests/*"` y con `--exclude="tests/*"`, los dos sin error.
Primero `apply --include="tests/*"` (RED), después `apply --exclude="tests/*"` (GREEN). `git show --format= HEAD`
comparado con `diff` contra el bloque extraído: idéntico; blobs `57dfd44` y `8c3ab63`, los del Anexo. Ninguna edición a
mano.

## RED (solo el test del Anexo C aplicado)

`./venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`:

```
FAILED tests/test_migration_primary_key_indexes.py::test_postgresql_upgrade_drops_the_six_by_name_and_nothing_else
FAILED tests/test_migration_primary_key_indexes.py::test_postgresql_downgrade_creates_them_on_id
ERROR tests/test_migration_primary_key_indexes.py::test_upgrade_drops_the_six_indexes_on_id_and_keeps_the_rest
ERROR tests/test_migration_primary_key_indexes.py::test_downgrade_creates_each_index_on_id_and_not_unique
ERROR tests/test_migration_primary_key_indexes.py::test_upgrade_fails_on_a_database_that_lacks_them
ERROR tests/test_migration_primary_key_indexes.py::test_downgrade_fails_on_a_database_that_has_them
2 failed, 1248 passed, 60 warnings, 4 errors in 49.36s
```

Causa de los seis: `FileNotFoundError: [Errno 2] No such file or directory:
'C:\\projects\\ecotur-asoprado\\alembic\\versions\\b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py'`
(la migración aún no existía). Lo esperado por el plan: `2 failed, 1248 passed, 60 warnings, 4 errors`
(`FileNotFoundError`). Coincide.

## Diff del commit (`git show --stat --format= c3489c1`)

```
 ...rop_the_indexes_that_repeat_the_primary_keys.py |  44 +++++++
 tests/test_migration_primary_key_indexes.py        | 127 +++++++++++++++++++++
 2 files changed, 171 insertions(+)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento, sin bloqueo de Application Control.
Cifras: `100 files already formatted` · `All checks passed!` · `Success: no issues found in 95 source files` ·
`Analyzed 67 files, 224 dependencies.` · `Capas: api | cli -> services -> repositories -> models KEPT` ·
`Los servicios no conocen el transporte HTTP KEPT` · `Los repositorios solo conocen SQLAlchemy y los modelos KEPT` ·
`Los modelos y los schemas no dependen de capas superiores KEPT` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`Required test coverage of 92.0% reached. Total coverage: 99.15%` · `1254 passed, 60 warnings in 52.40s`.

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

- `tests/test_migration_primary_key_indexes.py`: `python -m ruff check` → sin hallazgos; `ruff format --check` →
  formateado.
- La migración: con la configuración del proyecto (`ruff check --force-exclude` y `ruff format --check
  --force-exclude` sobre los dos archivos) → `All checks passed!` y `1 file already formatted`, porque
  `alembic/versions` está en `extend-exclude` (`pyproject.toml:66`). Pasada a mano, sin `--force-exclude`: 5 hallazgos
  (UP035, I001, UP007 ×3) y `ruff format` la reformatearía (comillas simples). Son exactamente los mismos 5 que da
  `b70a4c1e2d93` pasada a mano (medido: `3 UP007`, `1 UP035`, `1 I001`, y también la reformatearía): el estilo de la
  plantilla `alembic/script.py.mako`. Es `(backlog BE-84)`, que el plan deja fuera de alcance ("ruff sobre las
  migraciones (BE-84)"); no se tocó el Anexo.
- `python -m mypy` sobre los dos archivos → `Success: no issues found in 2 source files`.

Ratchet contra la línea base: tests 1247 → 1254 (0 fallidos; +1 de B, +6 de C); cobertura 99,15 % → 99,15 %;
contratos 4 kept → 4 kept; ruff 0 → 0 (99 → 100 archivos, el test nuevo); mypy 0 → 0 (94 → 95 archivos). Ninguna cifra
baja. Es el criterio de aceptación de la fase (`1254 passed, 60 warnings`, 99,15 %, 100 archivos, mypy 95).

`./venv/Scripts/python.exe -m alembic heads` → `b80a1d4c7e29 (head)`.

## Mutantes del criterio de aceptación

Cada uno en una copia `git archive HEAD` (sobre `e8dfc8a`) con los dos archivos de la fase encima, en
`C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\be80C_mut\{mc1,…,mc7}` (sin `.env`; en la copia
base, `import app` imprime `…\scratchpad\be80C_mut\base\app\__init__.py`), con
`/c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rfE`, cwd = la copia, una
corrida a la vez. Cada mutación es un reemplazo exacto con un script del scratchpad que exige una sola aparición.
Nada sobre el árbol.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| MC1 | el `upgrade()` olvida `ix_reservations_id` | `FAILED …test_upgrade_drops_the_six_indexes_on_id_and_keeps_the_rest`, `…test_downgrade_creates_each_index_on_id_and_not_unique`, `…test_postgresql_upgrade_drops_the_six_by_name_and_nothing_else` · `3 failed, 1251 passed, 60 warnings in 53.94s` — muerto |
| MC2 | el `upgrade()` borra también `ix_users_email` | `FAILED …test_upgrade_drops_the_six_indexes_on_id_and_keeps_the_rest`, `…test_postgresql_upgrade_drops_the_six_by_name_and_nothing_else` · `2 failed, 1252 passed, 60 warnings in 50.45s` — muerto |
| MC3 | el `downgrade()` crea `ix_users_id` con `unique=True` | `FAILED …test_upgrade_drops_the_six_indexes_on_id_and_keeps_the_rest`, `…test_downgrade_creates_each_index_on_id_and_not_unique`, `…test_postgresql_downgrade_creates_them_on_id` · `3 failed, 1251 passed, 60 warnings in 51.67s` — muerto |
| MC4 | el `downgrade()` olvida `ix_reservations_id` | `FAILED …test_upgrade_drops_the_six_indexes_on_id_and_keeps_the_rest`, `…test_downgrade_creates_each_index_on_id_and_not_unique`, `…test_upgrade_fails_on_a_database_that_lacks_them`, `…test_postgresql_downgrade_creates_them_on_id` · `4 failed, 1250 passed, 60 warnings in 52.62s` — muerto |
| MC5 | `op.drop_index('ix_users_id', table_name='users', if_exists=True)` (un índice) | `FAILED …test_postgresql_upgrade_drops_the_six_by_name_and_nothing_else` · `1 failed, 1253 passed, 60 warnings in 53.47s` — muerto |
| MC6 | `down_revision` apunta a `b19c3f5a7b32` | `1254 passed, 60 warnings in 51.00s` — **vivo, declarado por el plan**; `alembic heads` en esa copia → `b70a4c1e2d93 (head)` y `b80a1d4c7e29 (head)`: dos cabezas. Lo cierra la fase G (E1, nota 3) |
| MC7 | `Index("ix_users_primary_key", "id")` explícito en `__table_args__` de `User` (con `Index` importado) | `FAILED tests/test_models_schema.py::test_no_index_repeats_a_primary_key` · `1 failed, 1253 passed, 60 warnings in 53.28s` — muerto |

Las siete cifras son las de la tabla de mutantes del plan.

## Verificación final, lo que vale en el corte (medido sobre `c3489c1`)

- 1: `grep -rn --include=*.py "primary_key=True, index=True" app/ | wc -l` → `0`.
- 2: `grep -c 'primary_key=True, indexed=True' tests/test_models_schema.py` → `0`.
- 3: el `grep` de los seis nombres → `30`: app `0`, tests `6`, alembic `24` (los 12 de las migraciones de origen y los
  12 de `b80a1d4c7e29`; el test nuevo los arma con `f"ix_{table}_id"`, que el patrón no ve). Es el "en el corte, 30".
- 4: `tests/test_reservations_schema.py:5`, `tests/test_service_availability_schema.py:3`.
- 5: `grep -rn --include=*.py "index=True" app/ | wc -l` → `6` (A2).
- 6: `grep -c "def test_no_index_repeats_a_primary_key" tests/test_models_schema.py` → `1`.
- 7: `ls alembic/versions/*.py | wc -l` → `14`; `alembic heads` → `b80a1d4c7e29 (head)`.
- 8: `git diff --name-only 30ad787..HEAD -- alembic/versions | grep -vc "b80a1d4c7e29\|b81a3e6f0c52"` → `0`.
- 9: `alembic/env.py` sin cambios (`0`) y `compare_server_default` → `0`.
- 15: `git log --format=%s 30ad787..HEAD | grep -c '!:'` → `0`.
- 16: `9` archivos: app 4 (`audit.py`, `reservation.py`, `service.py`, `user.py`), alembic 1 (`b80a1d4c7e29_…`),
  tests 4 (`test_migration_primary_key_indexes.py`, `test_models_schema.py`, `test_reservations_schema.py`,
  `test_service_availability_schema.py`). Es el "en el corte, 9" del plan.
- 17: la compuerta de arriba (`1254`, `100`, `95`).

## test-sanitizer (solo como checklist)

Sin mocks ni usuarios, tokens o fábricas que centralizar (el test arma su base con `create_all` y la migración, como
`tests/test_migration_verification_sent_at.py`); nombres, docstrings y aserciones en inglés; sin claves JSON ni ABAC.
Un camino feliz (el `upgrade()`), dos de fallo (un segundo `upgrade()` y un segundo `downgrade()`) y tres de borde (el
`downgrade()` y el SQL de PostgreSQL de cada sentido). Cumple; nada reescrito.

## Residuales y dudas

- **BE-84 (ya registrado):** la migración nueva, pasada a ruff a mano, da los mismos 5 hallazgos que `b70a4c1e2d93`; la
  compuerta no la mira (`extend-exclude`). Fuera de alcance por el plan; no se tocó.
- **MC6 vivo**, como declara el plan; lo cierra la fase G.
- **Punto de corte (B2):** con este commit el PR puede salir solo con BE-80. Si David corta aquí, el siguiente es G
  (E1, nota 3: "si el PR sale en el punto de corte, G va después de C"), y después sus pasos PG0, PG-80 y PG-fin.
  `current_target` queda en `Fase_D`, el orden del plan si BE-81 sigue.
- Sin dudas sobre el plan.
