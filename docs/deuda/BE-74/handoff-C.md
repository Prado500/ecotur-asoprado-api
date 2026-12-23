# Handoff BE-74 · Fase C

Commit: `8d87a29` `feat(auth): serve the current terms and their version`

## Archivos tocados
```
 app/api/routers/user.py    | 17 +++++++++++++++-
 app/core/terms.py          | 45 ++++++++++++++++++++++++++++++++++++++++
 app/schemas/terms.py       | 16 +++++++++++++++
 tests/test_route_guards.py |  2 ++
 tests/test_terms.py        | 51 ++++++++++++++++++++++++++++++++++++++++++++++
 5 files changed, 130 insertions(+), 1 deletion(-)
```

## Cómo se aplicó
Bloque `diff` del Anexo C, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply` en dos pasos:
primero solo `tests/*` (RED), después `app/*` (GREEN). Ninguna edición a mano. Los cinco blobs son los que nombra el Anexo:
`05b8cec`, `2106abb`, `b742035`, `381eaee`, `9ad4913`. El mensaje del commit se extrajo del plan y es el mismo (`diff` vacío).

## Evidencia
Ritual de arranque: árbol limpio en `16cb8c5`; `current_target` = `Fase_C`; `git fetch origin` sin error;
`origin/develop` = `1609492` y `merge-base HEAD origin/develop` = `1609492`, igual a `Base develop`.

Compuerta antes de tocar nada (exit 0), igual a la salida de la fase B: 1552 passed, 99.29 % (`1959 10 300 6`), ruff format
122 archivos, ruff check 0, mypy 0 en 117, import-linter 4 kept / 0 broken. No es peor que `verificacion.md` (1548, 99.29 %).

RED, con solo los tests puestos:

```
tests/test_terms.py:        ModuleNotFoundError: No module named 'app.core.terms' · 1 error in 0.33s
tests/test_route_guards.py: 2 failed, 86 passed, 6 warnings in 2.94s
```

Los dos fallos del inventario son `test_every_route_is_listed_as_protected_or_public` y
`test_public_route_answers_without_token[GET /usuarios/terminos]`: la ruta no existía. El plan solo nombra el error de
importación.

GREEN, los dos archivos juntos: `92 passed, 6 warnings in 3.08s`.

El texto: `CURRENT_TERMS.text`, comparado con el bloque de C3 extraído de `plan.md`, es igual carácter por carácter; versión
`borrador-1`; SHA-256 `0b0044bfb068ef4b4b1a5f23bdfcf4f8d4770275881d0880a66bf6972f74eb79`, la huella de `tests/test_terms.py`.

Compuerta con la fase puesta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó,
al primer intento y sin `--soft`):

```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1969     10    300      6  99.29%
1557 passed, 61 warnings in 68.55s (0:01:08)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Por archivo, sobre los cinco: `ruff check`, `All checks passed!`; `ruff format --check`, `5 files already formatted`; mypy,
`Success: no issues found in 5 source files`.

`test-sanitizer`, como lista de comprobación: sin mocks ni usuarios construidos a mano; nombres en inglés; la ruta se afirma
por código y cuerpo exacto. La huella afirma sobre un texto en español: es la excepción que declara ADR-0037, punto 3. La
política de acceso no aplica. No se reescribió ninguna prueba.

## Residuales
Ninguno nuevo. Siguen los del plan (R1 a R7).

## Dudas
Ninguna. **Sin comprobar:** la ruta contra un servidor real con `curl`; es el paso 5 de la ronda de David, tras la auditoría
de la fase F. El registro todavía no exige la versión (fase F).
