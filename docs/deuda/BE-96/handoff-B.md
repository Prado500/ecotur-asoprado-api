# Handoff BE-96 · Fase B

Commit: `51711f9` `feat(services): count a view of an active package`

`current_target` queda en `Fase_C`.

## Archivos tocados
```
 app/core/exceptions.py                 |  21 ++++
 app/repositories/service_repository.py |  31 ++++-
 app/services/package_view_service.py   |  44 +++++++
 tests/test_package_view_service.py     | 220 +++++++++++++++++++++++++++++++++
 4 files changed, 315 insertions(+), 1 deletion(-)
```

- `app/core/exceptions.py`: `PackageNotActiveError`.
- `app/repositories/service_repository.py`: `add_view(service_id, day)`, una sola orden y sin `commit()`.
- `app/services/package_view_service.py`: `PackageViewService(service_repo, unit_of_work)`, con `record_view(service_id)`.
- `tests/test_package_view_service.py`: once tests, doce casos.

## Evidencia
Arranque: árbol limpio en `558e788`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1005c53`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1903 passed, 0 failed | 1913 passed, 0 failed | 1925 passed, 0 failed |
| Cobertura | 99.54 % | 99.54 % | 99.54 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 134 archivos | 0 errores en 135 archivos | 0 errores en 137 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED: sin el código, el módulo de tests no se importaba (`cannot import name 'PackageNotActiveError'`). Con la excepción creada y los
dos métodos vacíos: `12 failed`. Con el código: `12 passed`.

| Caso del plan | Test |
|---|---|
| El primer aviso guarda 1; el segundo, 2 en la misma fila | `test_the_first_view_of_a_day_stores_one_and_the_second_adds_to_it` |
| Un `rollback` posterior no los quita | `test_a_recorded_view_is_committed` |
| Sobre una fila de otro, con 7: 8 | `test_a_view_adds_to_the_row_another_notice_stored` |
| Una sola orden, sin leer antes; la suma, en la orden para PostgreSQL | `test_the_database_adds_the_view_in_a_single_statement` |
| Dos paquetes el mismo día no se mezclan | `test_two_packages_opened_the_same_day_keep_their_own_count` |
| 04:59 y 05:00 UTC: dos días, dos filas | `test_the_day_of_a_view_changes_at_midnight_in_colombia` |
| Inactivo | `test_a_view_of_an_inactive_package_is_refused` |
| En la papelera, también si sigue disponible | `test_a_package_in_the_recycle_bin_is_not_found` (2 casos) |
| El que no existe | `test_an_unknown_package_is_not_found` |
| Ninguna fila de auditoría | `test_a_view_leaves_no_audit_row` |

Uno que el plan no lista: `test_the_repository_leaves_the_commit_to_its_caller`. `add_view` no confirma, como piden los "Cambios
exactos", y ningún otro caso lo vigilaba.

Seis errores puestos a propósito en el código, uno por uno y deshechos antes del commit:

| Error | Resultado |
|---|---|
| El servicio no confirma | 1 failed, 11 passed |
| El repositorio confirma | 1 failed, 11 passed |
| El día en UTC, no en Colombia | 1 failed, 11 passed |
| El choque escribe 1 en vez de sumar | 4 failed, 8 passed |
| Se lee también la papelera | 2 failed, 10 passed |
| El inactivo cuenta | 1 failed, 11 passed |

Compuerta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
142 files already formatted
All checks passed!
Success: no issues found in 137 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2269      8    346      4  99.54%
Required test coverage of 92.0% reached. Total coverage: 99.54%
1925 passed, 125 warnings in 85.80s (0:01:25)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los cuatro archivos tocados: sin errores.

De la "Verificación final", lo que ya aplica: comando 3, 1 línea, en `service_repository.py`; comando 5, las dos últimas cuentas, 1 y 3
(ningún constructor cambió); comando 6, sin salida.

## Residuales
- **`PackageNotActiveError` no está en `_DOMAIN_ERROR_STATUS`:** el plan lo deja en C. Su docstring ya dice 409; hasta C, el handler
  global daría 500, pero ninguna ruta la lanza.
- **Sin comprobar en PostgreSQL:** la orden se compila para ese dialecto en un test, pero no se ha ejecutado contra una base real. Que
  dos avisos simultáneos no pierdan vistas lo prueba la ronda, después de E.
- **Para D:** el módulo de tests tiene una ayuda privada, `_store_views`, que hace lo que hará `persist_views` en `tests/conftest.py`. Este
  archivo no está entre los de D: unificarlas pediría tocarlo.
- **Context7 no conectó en esta sesión:** no se consultó.

## Dudas
Ninguna.
