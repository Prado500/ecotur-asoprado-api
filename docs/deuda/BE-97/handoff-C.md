# Handoff BE-97 · Fase C

Commit: `1a49bc5` `refactor(users): read both account listings with one filtered query`

**La parada de la fase B está cumplida.** Lo informó la sesión que encargó esta fase; el ejecutor no lo comprobó. David corrió el
25 dic 2026 los "Pasos de David" contra su PostgreSQL: las dos versiones en `b74c5e1d8a30` antes de migrar; 38 cuentas, 8 borradas;
la migración a `b97e2c5a1d40` sin error; las 38 filas con `search_text`; y `alembic check` sin operaciones nuevas.

## Archivos tocados
```
 app/repositories/user_repository.py |  41 +++++++++---
 app/services/user_service.py        |  22 ++-----
 tests/test_user_repository.py       | 124 +++++++++++++++++++++++++++++++++++-
 3 files changed, 160 insertions(+), 27 deletions(-)
```

- `user_repository.py`: `list_users`, con la firma del plan, sustituye a `get_all_users`. Los roles, el estado borrado, la búsqueda,
  el orden y la página van en una sola consulta.
- `user_service.py`: los dos listados le pasan `visible_roles(...)` y `deleted`. Desaparecen sus filtros en memoria.
- `test_user_repository.py`: 13 casos nuevos.
- **Añadido sobre la lista del plan:** `test_be97_list_users_ignores_a_blank_search` (sin búsqueda, vacía o de solo espacios), por la
  decisión bloqueada 3 y el "si queda algo" de los cambios exactos.

## Evidencia
Arranque: árbol limpio en `6458412`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `767b47b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1600 passed, 0 failed | 1620 passed, 0 failed | 1633 passed, 0 failed |
| Cobertura | 99.39 % | 99.40 % | 99.40 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 122 archivos | 0 errores en 122 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin el código (`pytest tests/test_user_repository.py --no-cov`):
```
E       AttributeError: 'UserRepository' object has no attribute 'list_users'
13 failed, 15 passed in 1.27s
```
**Alcance de ese RED:** se vio la traza de uno; los 13 llaman a `list_users`, que no existía. No se vio fallar cada aserción por
separado.

Los tres archivos, sin errores: `ruff check`, `All checks passed!`; `mypy`, `Success: no issues found in 3 source files`.

Compuerta, con los tres archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
127 files already formatted
All checks passed!
Success: no issues found in 122 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.40%
1633 passed, 76 warnings in 70.22s (0:01:10)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación: ningún archivo de tests HTTP cambia y todos pasan; `grep -rnE "\bget_all_users\b" app tests --include=*.py`,
sin salida.

Sonda fuera del repositorio: una consulta con las mismas piezas, compilada para PostgreSQL sin conectarse a ninguna base. Los
comodines salen escapados y, sin `limit`, no hay tope:
```
WHERE users.role IN ('tourist', 'superadmin', 'admin') AND (users.search_text LIKE '%%' || 'ana/_p/%%' || '%%' ESCAPE '/') ORDER BY users.id DESC
 LIMIT ALL OFFSET 0
```

## Residuales
- **No comprobado:** la consulta ejecutada contra PostgreSQL. La suite corre en SQLite `(backlog BE-31)`; aquí solo se compiló.
- Hasta la fase D, ninguna ruta pasa `search`, `limit` ni `offset`: solo los ejercitan los tests del repositorio.
- La fila de A8 en `docs/backlog.md` no se toca aquí: la pone al día la sesión Mentor en el cierre (plan, "Residuales").

## Dudas
Ninguna.
