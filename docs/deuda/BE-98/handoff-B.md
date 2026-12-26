# Handoff BE-98 · Fase B

Commit: `1f4de5d` `feat(db): store when an account accepted the data policy, and which one`

**Parada de David: sí.** Después de la auditoría de esta fase y antes de la C: los pasos 1 a 6 de "Pasos de David" del plan.

## Archivos tocados
```
 ...b98d4f1a7c63_users_privacy_policy_acceptance.py |  48 +++++++
 app/models/user.py                                 |  12 +-
 tests/test_migration_privacy_policy_acceptance.py  | 147 +++++++++++++++++++++
 tests/test_migration_terms_acceptance.py           |   3 +-
 tests/test_models_schema.py                        |   5 +
 5 files changed, 213 insertions(+), 2 deletions(-)
```

- `alembic/versions/b98d4f1a7c63_users_privacy_policy_acceptance.py`: hija de `b97e2c5a1d40`; dos columnas que admiten nulo y el
  `CHECK`, sin tocar ninguna fila; `downgrade` quita las tres cosas.
- `app/models/user.py`: las mismas columnas y el mismo `CHECK`, con un comentario que dice quién las escribe y qué significa vacías.
- `tests/test_migration_privacy_policy_acceptance.py`: 4 casos sobre una tabla con tres cuentas.
- `tests/test_models_schema.py`: las dos columnas en `EXPECTED` y el `CHECK` en `EXPECTED_CHECKS`.
- `tests/test_migration_terms_acceptance.py`: compara los `CHECK` de antes y de después de bajar; falta el suyo y ningún otro.

## Evidencia
Arranque: árbol limpio en `e60c958`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1e51669`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1713 passed, 0 failed | 1714 passed, 0 failed | 1718 passed, 0 failed |
| Cobertura | 99.48 % | 99.49 % | 99.49 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 124 archivos | 0 errores | 0 errores en 125 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin modelo ni migración (los cuatro `ERROR` son del fixture, que no encuentra la migración):
```
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[users]
FAILED tests/test_models_schema.py::test_check_constraints_keep_their_names_and_conditions
ERROR tests/test_migration_privacy_policy_acceptance.py::test_migration_adds_the_columns_empty_in_every_row
ERROR tests/test_migration_privacy_policy_acceptance.py::test_migration_adds_a_check_that_refuses_half_an_acceptance[time-without-version]
ERROR tests/test_migration_privacy_policy_acceptance.py::test_migration_adds_a_check_that_refuses_half_an_acceptance[version-without-time]
ERROR tests/test_migration_privacy_policy_acceptance.py::test_migration_downgrade_drops_only_its_own_and_keeps_the_rows
2 failed, 27 passed, 4 errors in 1.67s
```
Con los dos: `33 passed in 0.85s`. El cambio de `tests/test_migration_terms_acceptance.py` no tiene RED: en ese momento ya pasaba.

Una sola cabeza (`alembic heads`): `b98d4f1a7c63 (head)`. `git diff --stat -- app/services`: sin salida.

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

SQL para PostgreSQL, generado con `alembic upgrade b97e2c5a1d40:b98d4f1a7c63 --sql` (sin conexión; **no se ejecutó en ninguna base**):
```
ALTER TABLE users ADD COLUMN privacy_policy_accepted_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE users ADD COLUMN accepted_privacy_policy_version VARCHAR(40);
ALTER TABLE users ADD CONSTRAINT ck_users_privacy_policy_accepted_with_version CHECK ((privacy_policy_accepted_at IS NULL) = (accepted_privacy_policy_version IS NULL));
```

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
130 files already formatted
All checks passed!
Success: no issues found in 125 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2021      8    312      4  99.49%
Required test coverage of 92.0% reached. Total coverage: 99.49%
1718 passed, 98 warnings in 99.38s (0:01:39)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

## Residuales
- El último criterio de aceptación, la ronda de David contra su PostgreSQL, está pendiente: la migración solo ha corrido en SQLite.
- Los comentarios y docstrings citan ADR-0040, que se escribe en la fase F (previsto en el plan).

## Dudas
Ninguna.
