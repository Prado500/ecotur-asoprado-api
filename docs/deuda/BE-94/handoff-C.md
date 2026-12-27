# Handoff BE-94 · Fase C

Commit: `a384b59` `feat(audit)!: show an admin no changes to administrative accounts`

**Parada de David: sí.** Después de la auditoría de esta fase viene la ronda contra su PostgreSQL local, y su constancia
(`ronda-postgres.md`) se commitea antes de la fase D.

## Archivos tocados
```
 app/api/dependencies.py              |   3 +-
 app/api/routers/audit.py             |  15 ++-
 app/repositories/audit_repository.py |  30 ++++-
 app/schemas/audit.py                 |  14 +-
 app/services/audit_service.py        |  29 +++-
 tests/test_audit.py                  | 248 ++++++++++++++++++++++++++++++++---
 6 files changed, 298 insertions(+), 41 deletions(-)
```

- `app/services/audit_service.py`: la política, segundo argumento opcional del constructor (E1); `retrieve_audit_history` recibe a quien
  consulta, pide los roles a la política y los entrega al repositorio.
- `app/api/dependencies.py`: `get_audit_service` recibe la política con `Depends(get_user_access_policy)`. Nada más cambia.
- `app/repositories/audit_repository.py`: `account_roles`, sin valor por defecto. Con `None` no añade nada; si no, trae las filas que no
  son de `User` y las de `User` cuyo `entity_id` está entre las cédulas de las cuentas con esos roles. No mira `deleted_at`.
- `app/api/routers/audit.py`: recibe a quien consulta con `AdminDep`; el guard del router sigue.
- `app/schemas/audit.py`: `entity_name` es `AuditedEntity`; `entity_id`, de 50 caracteres como máximo. `AuditLogResponse` no cambia.
- `tests/test_audit.py`: 14 casos nuevos, y los seis que el plan anuncia. Los cuatro del servicio ganan a quien consulta y
  `account_roles`, y `"Ghost"` pasa a `PaymentAttempt`; los dos por la ruta crean antes las cuentas `"1"` y `"2"`, con sus aserciones
  iguales. La fixture `read_trail` se apoya ahora en `read_trail_as`, que lee como la cuenta que se le dé.

## Evidencia
Arranque: árbol limpio en `78a127e`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `36b0c0b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1733 passed, 0 failed | 1766 passed, 0 failed | 1780 passed, 0 failed |
| Cobertura | 99.49 % | 99.50 % | 99.50 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 128 archivos | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin código de la fase: `15 failed, 36 passed` en `tests/test_audit.py`. Caen los cuatro del servicio y 11
de los 14 nuevos. Los otros 3 ya pasaban, porque fijan lo que no debe cambiar: un superadmin ve todas las filas, un admin ve paquetes,
reservas, pagos y cuentas de turista, y un `entity_id` de 50 caracteres. Con el código, `tests/test_audit.py`,
`tests/test_route_guards.py` (sin tocar) y `tests/test_user_access_policy.py`: `249 passed`.

`ruff check` y `mypy` sobre los seis archivos: `All checks passed!` y `Success: no issues found in 6 source files`.

Compuerta, con los seis archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2085      8    328      4  99.50%
Required test coverage of 92.0% reached. Total coverage: 99.50%
1780 passed, 115 warnings in 80.88s (0:01:20)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final": comando 1, 4 líneas; comando 2, sin salida; comando 3, 2 líneas y 3 líneas; comando 4, 3 `PaymentAttempt`,
3 `Reservation`, 5 `TouristService`, 7 `User`, y 5.

## Residuales
- Todo lo anterior es SQLite. La consulta de visibilidad contra PostgreSQL la mide la ronda.
- `AuditService(` pasa de 18 a 19 sitios en `tests/`: lo añade el caso del servicio construido sin política, que pide el plan.
- Las docstrings citan ADR-0041, que se escribe en la fase D (previsto en el plan).

## Dudas
Ninguna.
