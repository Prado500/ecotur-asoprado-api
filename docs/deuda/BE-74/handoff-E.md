# Handoff BE-74 · Fase E

Commit: `25e989a` `feat(auth): add the 409 for terms that are not the current ones`

## Archivos tocados
```
 app/core/exceptions.py             | 20 ++++++++++++++++++++
 app/main.py                        |  5 ++++-
 tests/test_domain_error_handler.py |  2 ++
 3 files changed, 26 insertions(+), 1 deletion(-)
```
- `app/core/exceptions.py`: `TermsVersionNotCurrentError`, subclase de `DomainError`.
- `app/main.py`: su import y su 409 en `_DOMAIN_ERROR_STATUS`; en `field_dict`, `data_consent` pasa a "tratamiento de datos
  personales" y entra `accepted_terms_version`, "términos y condiciones".
- `tests/test_domain_error_handler.py`: su import y un caso, `(TermsVersionNotCurrentError("terms"), 409)`.

## Cómo se aplicó
Bloque `diff` del Anexo E, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply`: primero solo el
test (RED), después `app/` (GREEN). Ninguna edición a mano: `git diff`, comparado con el bloque, es idéntico. El mensaje del
commit se extrajo del plan y es el mismo (`diff` vacío).

## Evidencia
Ritual de arranque: árbol limpio en `a14d6b1`; `current_target` = `Fase_E`; `git fetch origin` sin error;
`origin/develop` = `1609492` y `merge-base HEAD origin/develop` = `1609492`, igual a `Base develop`.

Compuerta antes de tocar nada (exit 0), igual a la salida de la fase D: 1557 passed, 99.29 % (`1969 10 300 6`), ruff format
125 archivos, ruff check 0, mypy 0 en 120, import-linter 4 kept / 0 broken. No es peor que `verificacion.md` (1548, 99.29 %).

RED (`tests/test_domain_error_handler.py` y `tests/test_main.py`, con el test y sin `app/`), el que dice el plan:
```
E   ImportError: cannot import name 'TermsVersionNotCurrentError' from 'app.core.exceptions'
1 error in 0.37s
```
GREEN, los mismos dos archivos: `37 passed in 0.77s`, el número del plan.

Etiqueta de `data_consent` (número 2 de la "Verificación final"):
`grep -rnE 'aceptaci.{1,3}n de t.{1,3}rminos' app --include=*.py | wc -l` da `0` (era 1).

Compuerta con la fase puesta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó,
al primer intento y sin `--soft`):

```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1972     10    300      6  99.30%
1558 passed, 61 warnings in 66.65s (0:01:06)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Por archivo, sobre los tres: `ruff check`, `All checks passed!`; `ruff format --check`, `3 files already formatted`; mypy,
`Success: no issues found in 3 source files`.

`test-sanitizer`, como lista de comprobación: el caso nuevo entra en la tabla que ya existía; sin mocks, usuarios ni tokens,
en inglés y sin afirmar sobre texto en español. No se reescribió ninguna prueba.

## Residuales
Ninguno nuevo. Siguen los del plan (R1 a R7). Nadie lanza la excepción todavía: es la fase F.

## Dudas
Ninguna.
