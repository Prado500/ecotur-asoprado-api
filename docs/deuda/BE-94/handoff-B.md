# Handoff BE-94 · Fase B

Commit: `b0ef8d4` `feat(audit): filter the audit trail by author, action and days`

**Parada de David: no.** Sigue la auditoría de esta fase y después la fase C, que sí la lleva.

## Archivos tocados
```
 app/api/routers/audit.py             |  33 ++---
 app/repositories/audit_repository.py |  38 ++++-
 app/schemas/audit.py                 |  42 +++++-
 app/services/audit_service.py        |  62 ++++++--
 tests/test_audit.py                  | 275 +++++++++++++++++++++++++++++++++--
 5 files changed, 400 insertions(+), 50 deletions(-)
```

- `app/schemas/audit.py`: `AuditHistoryQuery(PageQuery)`, con los seis filtros opcionales y el rango invertido en 422.
- `app/services/audit_service.py`: `retrieve_audit_history` recibe el DTO; `_day_bounds` convierte los días de Colombia en instantes UTC.
  `date.max` como último día no pone límite superior.
- `app/repositories/audit_repository.py`: cuatro `where` nuevos y el orden por `timestamp` e `id`, descendentes.
- `app/api/routers/audit.py`: recibe el DTO con `Annotated[AuditHistoryQuery, Query()]` y lo pasa entero.
- `tests/test_audit.py`: 29 casos nuevos por la ruta, como superadmin. Los cuatro de `TestAuditServiceHistory` pasan el DTO, y su llamada
  exacta gana los filtros nuevos; el primero fija además los instantes de los dos días. Ningún otro test existente cambia.

## Evidencia
Arranque: árbol limpio en `eb0378a`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `36b0c0b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1733 passed, 0 failed | 1737 passed, 0 failed | 1766 passed, 0 failed |
| Cobertura | 99.49 % | 99.49 % | 99.50 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 128 archivos | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, en dos pasos y sin código de la fase:

1. Los 29 casos por la ruta: `22 failed, 15 passed` en `tests/test_audit.py` (los 15 son 8 que ya existían y 7 nuevos). Los 7 nuevos que
   ya pasaban fijan lo que no debe cambiar: sin filtros, `entity_name`, `entity_id`, `entity_id` vacío, `performed_by` vacío, `offset`
   de 2**63 - 1, y el empate de hora sin filtros. Este último ya salía por `id` descendente en SQLite; el mismo caso con
   `entity_name=User` sí falló, y es el que prueba el desempate.
2. Los cuatro del servicio, con el DTO: el archivo no se pudo importar, así que cayeron en la recolección y no por su aserción:
   `ImportError: cannot import name 'AuditHistoryQuery' from 'app.schemas.audit'`.

Con el código: `37 passed`.

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2077      8    326      4  99.50%
Required test coverage of 92.0% reached. Total coverage: 99.50%
1766 passed, 111 warnings in 80.61s (0:01:20)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Comandos 1 y 2 de la "Verificación final": 4 líneas; y sin salida los dos `grep` del segundo.

## Residuales
- El carácter nulo, el `offset` y los extremos del rango están probados en SQLite; contra PostgreSQL los mide la ronda, después de C.
- La comprobación del rango invertido y su texto repiten `_check_order` (`app/schemas/reservation.py:12`), que es privada y está en un
  archivo que este ítem no toca. Puede unirse junto con las dos conversiones de días (BE-99).
- Los cuatro parámetros que ya existían pierden su descripción en español en `/docs`: iban en cada `Query(...)` suelto. El DTO no lleva
  descripciones, como los de los otros listados.
- Las docstrings citan ADR-0041, que se escribe en la fase D (previsto en el plan).

## Dudas
Ninguna.
