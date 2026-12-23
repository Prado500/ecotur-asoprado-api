# Handoff BE-74 · Fase D

Commit: `8ad53c6` `test(auth): send the accepted terms version when registering`

## Archivos tocados
```
 tests/test_auth.py                | 2 ++
 tests/test_email_case.py          | 2 ++
 tests/test_user_response.py       | 2 ++
 tests/test_verification_resend.py | 2 ++
 4 files changed, 8 insertions(+)
```
En cada uno, el import de `CURRENT_TERMS` y la línea `"accepted_terms_version": CURRENT_TERMS.version` en su cuerpo de
registro. Ningún archivo de `app/` ni de `alembic/` cambia (`git diff --name-only HEAD~1 HEAD -- app alembic`, vacío).

## Cómo se aplicó
Bloque `diff` del Anexo D, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply`. Ninguna edición
a mano: `git diff`, comparado con el bloque, es idéntico. El mensaje del commit se extrajo del plan y es el mismo (`diff`
vacío).

## Evidencia
Ritual de arranque: árbol limpio en `22532ed`; `current_target` = `Fase_D`; `git fetch origin` sin error;
`origin/develop` = `1609492` y `merge-base HEAD origin/develop` = `1609492`, igual a `Base develop`.

Compuerta antes de tocar nada (exit 0), igual a la salida de la fase C: 1557 passed, 99.29 % (`1969 10 300 6`), ruff format
125 archivos, ruff check 0, mypy 0 en 120, import-linter 4 kept / 0 broken. No es peor que `verificacion.md` (1548, 99.29 %).

RED: no hay, como dice el plan. Es preparación: la aplicación todavía descarta el campo, así que estos tests pasan con y sin
él. Lo que comprueba que hacía falta es la fase F.

Los cuatro archivos juntos: `85 passed, 5 warnings in 6.88s`, el número del plan.

Compuerta con la fase puesta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó,
al primer intento y sin `--soft`):

```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1969     10    300      6  99.29%
1557 passed, 61 warnings in 69.05s (0:01:09)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Por archivo, sobre los cuatro: `ruff check`, `All checks passed!`; `ruff format --check`, `4 files already formatted`; mypy,
`Success: no issues found in 4 source files`.

`test-sanitizer`, como lista de comprobación: la fase no añade tests, mocks, usuarios ni aserciones. Los cuatro cuerpos
siguen separados: es la decisión C10. No se reescribió ninguna prueba.

## Residuales
Ninguno nuevo. Siguen los del plan (R1 a R7).

## Dudas
Ninguna.
