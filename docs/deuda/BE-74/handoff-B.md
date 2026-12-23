# Handoff BE-74 · Fase B

Commit: `59b8526` `feat(db): store when an account accepted the terms and which version`

## Archivos tocados
```
 .../b74c5e1d8a30_users_terms_acceptance.py         |  47 ++++++++
 app/models/user.py                                 |  14 ++-
 tests/test_email_case.py                           |   4 +-
 tests/test_migration_terms_acceptance.py           | 124 +++++++++++++++++++++
 tests/test_models_schema.py                        |   9 +-
 5 files changed, 195 insertions(+), 3 deletions(-)
```

## Cómo se aplicó
Bloque `diff` del Anexo B, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply` en dos pasos:
primero solo `tests/*` (RED), después la migración y el modelo (GREEN). Ninguna edición a mano. Los cinco blobs son los que
nombra el Anexo: `f962371`, `9d744bc`, `116de56`, `5b7a5b8`, `a471039`. El mensaje del commit se extrajo del plan y es el
mismo.

## Evidencia
Ritual de arranque: árbol limpio en `fdb6944`; `current_target` = `Fase_B`; `git fetch origin` sin error;
`origin/develop` = `1609492` y `merge-base HEAD origin/develop` = `1609492`, igual a `Base develop`.

Línea base (compuerta antes de tocar nada, exit 0), igual a `verificacion.md`: 1548 passed, 99.29 %, ruff format 121
archivos, ruff check 0, mypy 0 en 116, import-linter 4 kept / 0 broken.

RED y GREEN, sobre `tests/test_migration_terms_acceptance.py`, `tests/test_models_schema.py`, `tests/test_email_case.py` y
`tests/test_migration_chain.py`:

```
RED:   2 failed, 40 passed, 4 errors in 2.57s
GREEN: 46 passed in 2.13s
```

El plan mide el RED en `2 failed, 39 passed, 4 errors`; el que falta es el único test de `tests/test_migration_chain.py`,
que aquí entró también en el RED. Los fallos son los previstos: las columnas y el `CHECK` de `users` en el esquema
congelado, y los cuatro casos de la migración, que no existía.

`./venv/Scripts/python.exe -m alembic heads`: `b74c5e1d8a30 (head)`.

Compuerta con la fase puesta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó,
al primer intento y sin `--soft`):

```
122 files already formatted
All checks passed!
Success: no issues found in 117 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1959     10    300      6  99.29%
1552 passed, 61 warnings in 66.62s (0:01:06)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Por archivo, sobre el modelo y los tres de `tests/`: mypy, `Success: no issues found in 4 source files`; `ruff format
--check`, `4 files already formatted`; `ruff check`, sin avisos.

La migración, nombrada por su ruta, da 5 avisos de `ruff check` (`UP007` ×3, `UP035`, `I001`). `pyproject.toml` excluye
`alembic/versions` (`extend-exclude`), así que la compuerta no los cuenta, y con `--force-exclude` no hay ninguno. Son los
de la cabecera de la plantilla: las 17 migraciones anteriores tienen los mismos, o más. No se corrigieron: el texto es el
del Anexo.

`test-sanitizer`, como lista de comprobación: sin mocks; las cuentas salen de `make_user`; nombres en inglés; ninguna
aserción sobre texto en español. Las claves JSON y la política de acceso no aplican. No se reescribió ninguna prueba.

## Residuales
Ninguno nuevo. Siguen los del plan (R1 a R7).

## Dudas
Ninguna. **Sin comprobar:** la migración contra PostgreSQL; es el paso 3 de la ronda de David, tras la auditoría de la fase
F. Nada escribe todavía las dos columnas (fase F).
