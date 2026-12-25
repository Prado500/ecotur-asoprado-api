# Handoff BE-92 · Fase B

Commit: `73c64b1` `feat(services): add the domain error of a lead time with no bookable day`

## Archivos tocados
```
 app/core/exceptions.py             | 21 +++++++++++++++++++++
 app/main.py                        |  2 ++
 tests/test_domain_error_handler.py |  2 ++
 3 files changed, 25 insertions(+)
```

- `app/core/exceptions.py`: `NoBookableDayLeftError(DomainError)`, con la forma de sus vecinas, después de
  `PackageNotBookableError`.
- `app/main.py`: su import y su registro en `_DOMAIN_ERROR_STATUS` como 409, en el grupo de ADR-0029.
- `tests/test_domain_error_handler.py`: el caso `(NoBookableDayLeftError("no day left"), 409)`.

## Evidencia
Arranque: árbol limpio en `47c3a05`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `2353859`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1570 passed, 0 failed | 1585 passed, 0 failed | 1586 passed, 0 failed |
| Cobertura | 99.39 % | 99.39 % | 99.39 % |
| ruff format / check | 125 archivos / 0 errores | 125 archivos / 0 errores | 125 archivos / 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 120 archivos | 0 errores en 120 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, en dos pasos (`pytest tests/test_domain_error_handler.py`):
1. Sin la clase: `ImportError: cannot import name 'NoBookableDayLeftError'`, `1 error in 0.35s`.
2. Con la clase y sin registrarla: `assert 500 == 409` en `[exc17-409]`, `1 failed, 20 passed in 0.74s`.

Con el registro: `21 passed in 0.51s`.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó):
```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.39%
1586 passed, 75 warnings in 70.42s (0:01:10)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`ruff check` y `mypy` sobre los 3 archivos tocados: `All checks passed!` y `Success: no issues found in 3 source files`.

`test-sanitizer`, solo como checklist: sin cambios.

## Residuales
- Nadie lanza la excepción hasta la fase C, y su docstring cita ADR-0038, que se escribe en la D. Es lo que prevé el plan.

## Dudas
Ninguna.
