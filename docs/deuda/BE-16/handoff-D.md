# Handoff BE-16 · Fase D

Commit: `f9e42b6` `feat(payments): add the domain errors of payments`

## Archivos tocados
`app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`: los tres de la fase.

```
 app/core/exceptions.py             | 43 ++++++++++++++++++++++++++++++++++++++
 app/main.py                        |  5 +++++
 tests/test_domain_error_handler.py |  4 ++++
 3 files changed, 52 insertions(+)
```

## Cómo se aplicó
El bloque `diff` del Anexo D (líneas 2518-2629 de `plan.md`, sin las cercas) se extrajo con `sed -n` a un archivo del
scratchpad, fuera del repo. `git apply --check` lo aceptó entero. RED: `git apply --include='tests/*'`; GREEN:
`git apply --exclude='tests/*'`. Ninguna otra edición. Byte a byte: `git apply --reverse --check` del Anexo sobre el
árbol de trabajo pasó antes del commit, y el commit tiene las mismas 52 líneas `+` del Anexo. Los blobs commiteados no
llevan `\r` (`git cat-file -p HEAD:app/main.py | grep -c $'\r'` → 0).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_D`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a la salida de la fase C): 1289 passed, 60 warnings, 99.16 %
(`TOTAL 1658 10 250 6`), ruff format 104 files, ruff check 0, mypy 0 en 99, import-linter 68 files / 231 dependencias,
4 kept / 0 broken.

RED (solo el test, `pytest -q`), igual al esperado por el plan:
```
E   ImportError: cannot import name 'InvalidPaymentEventError' from 'app.core.exceptions' (C:\projects\ecotur-asoprado\app\core\exceptions.py)
=========================== short test summary info ===========================
ERROR tests/test_domain_error_handler.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.81s
```

Mutantes (suite entera, uno por uno sobre `app/main.py`, restaurado desde una copia del scratchpad;
`sha1sum -c` después → `app/main.py: OK`):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MD1 | `ReservationNotPayableError` fuera de `_DOMAIN_ERROR_STATUS` | `1 failed, 1290 passed, 60 warnings` | igual |
| MD2 | `InvalidPaymentEventError` → `HTTP_401_UNAUTHORIZED` | `1 failed, 1290 passed, 60 warnings` | igual |

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
104 files already formatted
All checks passed!
Success: no issues found in 99 source files
Analyzed 68 files, 231 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1664     10    250      6  99.16%
Required test coverage of 92.0% reached. Total coverage: 99.16%
1291 passed, 60 warnings in 52.45s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m mypy` →
`Success: no issues found in 3 source files`.

Ratchet: pytest 1289 → 1291 (0 failed); cobertura 99.16 % → 99.16 % (1658 → 1664 sentencias, las mismas 10 sin
cubrir); contratos 4 kept = 4; ruff 0 = 0; mypy 0 = 0. Cifras iguales a las de "D GREEN" del plan.

`test-sanitizer` (solo checklist): la fase añade dos casos a un `parametrize` existente que afirma código HTTP y
estructura, sin texto en español ni mocks; nada que corregir.

## Residuales
Ninguno.

## Dudas
Ninguna.
