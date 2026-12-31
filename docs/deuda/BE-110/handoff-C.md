# Handoff BE-110 · Fase C

Commit: `1adc589` `feat(users): store when the last password link was sent`

Siguiente: `Fase_D`. La fase C no lleva parada de David.

## Archivos tocados
```
 .../b110d7a3f258_users_password_reset_sent_at.py   |  38 ++++++++
 app/models/user.py                                 |   4 +
 tests/test_migration_password_reset_sent_at.py     | 106 +++++++++++++++++++++
 tests/test_models_schema.py                        |   1 +
 4 files changed, 149 insertions(+)
```

- `app/models/user.py`: `password_reset_sent_at`, `DateTime(timezone=True)`, admite vacío, con un comentario que dice por qué no es `verification_sent_at`.
- `alembic/versions/b110d7a3f258_users_password_reset_sent_at.py`: detrás de `b72f1c9e4a60`, con `batch_alter_table`; no llena ninguna fila, y `downgrade` quita solo
  esa columna.
- `tests/test_migration_password_reset_sent_at.py`: dos tests. Al subir, la columna llega vacía en las tres filas y las cuentas no cambian; al bajar se va solo esa
  columna, y quedan las cuentas y su `verification_sent_at`.
- `tests/test_models_schema.py`: `EXPECTED` la gana.

## Evidencia
Arranque: árbol limpio en `0debb55`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2090 passed, 0 failed | 2092 passed, 0 failed |
| Cobertura | 99,57 % | 99,57 % | 99,57 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores en 142 archivos | 0 errores en 143 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED (`pytest tests/test_migration_password_reset_sent_at.py tests/test_models_schema.py`): los dos de la migración, con `FileNotFoundError`, porque el archivo no existía;
el del esquema, porque faltaba la columna.
```
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[users]
ERROR tests/test_migration_password_reset_sent_at.py::test_migration_adds_the_column_empty_in_every_row
ERROR tests/test_migration_password_reset_sent_at.py::test_migration_downgrade_drops_only_its_column_and_keeps_the_rows
1 failed, 24 passed, 2 errors in 1.08s
```
GREEN, con `tests/test_migration_chain.py`: `28 passed in 1.08s`.

Criterio de aceptación: `ScriptDirectory('alembic').get_heads()` da `['b110d7a3f258']`, una sola cabeza; y en el código de `app/` el nombre sale solo en
`app/models/user.py:97`, así que ningún DTO la lleva.

`ruff check` y `mypy` sobre los cuatro archivos tocados: `All checks passed!` y `Success: no issues found in 4 source files`. El `ruff` del proyecto excluye
`alembic/versions`, pero lo mira cuando el archivo se le nombra, como aquí.

`test-sanitizer`, como checklist: sin mocks; las cuentas salen de `make_user`; nombres en inglés; ninguna aserción sobre texto en español.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
148 files already formatted
All checks passed!
Success: no issues found in 143 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2424      8    378      4  99.57%
Required test coverage of 92.0% reached. Total coverage: 99.57%
2092 passed, 143 warnings in 101.50s (0:01:41)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan, con el commit hecho: los tests de la 1 (inventario, cadena de migraciones y política), `114 passed`; la 8, sin salida.

## Residuales
Ninguno nuevo. **Sin comprobar aquí:** la migración contra PostgreSQL y `alembic check`; la suite la corre en SQLite, y lo otro es el punto 1 de la ronda. Hasta subirla,
una base local con el esquema anterior falla en toda consulta de cuentas, porque el modelo ya pide la columna.

## Dudas
Ninguna.
