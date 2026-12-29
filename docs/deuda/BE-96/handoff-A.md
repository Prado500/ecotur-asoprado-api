# Handoff BE-96 · Fase A

Commit: `431fc96` `feat(db): store the views of each package by day`

`current_target` queda en `Fase_B`.

## Archivos tocados
```
 .../versions/b96e4a2d7c15_service_daily_views.py   |  42 ++++
 app/models/__init__.py                             |   8 +-
 app/models/service.py                              |  18 ++
 tests/test_migration_service_daily_views.py        | 255 +++++++++++++++++++++
 tests/test_models_schema.py                        |   7 +
 5 files changed, 329 insertions(+), 1 deletion(-)
```

- `app/models/service.py` y `app/models/__init__.py`: `ServiceDailyViews`, exportado. `TouristService` no cambia.
- `alembic/versions/b96e4a2d7c15_service_daily_views.py`: hija de `b98d4f1a7c63`; crea la tabla vacía, y `downgrade` la borra.
- `tests/test_migration_service_daily_views.py`: nueve tests. `tests/test_models_schema.py`: la tabla en `EXPECTED`, un caso más.

## Evidencia
Arranque: árbol limpio en `831979b`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1005c53`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1903 passed, 0 failed | 1903 passed, 0 failed | 1913 passed, 0 failed |
| Cobertura | 99.54 % | 99.54 % | 99.54 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 134 archivos | 0 errores | 0 errores en 135 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED: sin migración ni modelo, `4 failed, 23 passed, 7 errors` (los siete errores, en el fixture: el archivo no existía). Con la
migración creada y sus dos pasos vacíos, los nueve de la migración fallaron uno por uno: `9 failed`. Con el código: verde.

| Caso del plan | Test |
|---|---|
| Antes no existe; tras `upgrade`, vacía y las demás filas iguales | `test_upgrade_creates_the_table_empty_and_changes_no_other_row` |
| Tres columnas NOT NULL, sin valor por defecto; la clave de dos; sin más índices | `test_upgrade_creates_three_required_columns_and_no_index` |
| Rechaza repetir un paquete y un día | `test_upgrade_refuses_a_package_and_a_day_twice` |
| Admite el mismo día de otro paquete y otro día del mismo | `test_upgrade_admits_the_day_of_another_package_and_another_day` |
| Rechaza una vista de un paquete que no existe | `test_upgrade_refuses_the_views_of_an_unknown_package` |
| Rechaza borrar un paquete con vistas | `test_upgrade_refuses_to_delete_a_package_with_views` |
| `downgrade` con vistas: se va solo la tabla | `test_downgrade_drops_only_the_table` |
| El SQL para PostgreSQL, subir y bajar | `test_postgresql_upgrade_creates_the_composite_key_and_the_restrict`, `test_postgresql_downgrade_drops_the_table` |
| La tabla y sus columnas congeladas | `test_table_columns_match_the_frozen_schema[service_daily_views]` |

El fixture guarda dos paquetes, no uno: el plan pide probar "otro paquete", y el borrado se prueba sobre el que no tiene reserva. Sobre el
otro, el `RESTRICT` de `reservations` rechazaría el `DELETE` aunque la tabla nueva no lo hiciera.

Dos pruebas de los tests, deshechas antes del commit. Con `CASCADE` en lugar de `RESTRICT` en la migración: `2 failed, 7 passed`. Con la
clave primaria solo en `service_id`: `3 failed, 6 passed`.

El `CREATE TABLE` que SQLAlchemy compila del modelo para PostgreSQL dice lo mismo que el de la migración. `ScriptDirectory.get_heads()`:
`['b96e4a2d7c15']`.

Compuerta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
140 files already formatted
All checks passed!
Success: no issues found in 135 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2245      8    342      4  99.54%
Required test coverage of 92.0% reached. Total coverage: 99.54%
1913 passed, 125 warnings in 85.67s (0:01:25)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los cinco archivos tocados: sin errores.

De la "Verificación final", lo que ya aplica: comando 1, 8 tablas y el archivo `b96e4a2d7c15`; comando 6, sin salida.

## Residuales
- **Sin comprobar en PostgreSQL:** la migración no se ha corrido contra una base real, ni `alembic check`. Lo hace la ronda, después de E.
- **ADR-0044 todavía no existe:** el modelo, la migración y el test lo citan; se escribe en F, como dice el plan.
- **Context7 no conectó en esta sesión:** no se consultó.

## Dudas
Ninguna.
