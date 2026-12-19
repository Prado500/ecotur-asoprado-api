# Handoff BE-16 · Fase E

Commit: `95a1615` `feat(payments): add the payment gateway port and its fake adapter`

## Archivos tocados
`app/services/payment_gateway.py` (nuevo), `app/adapters/__init__.py` (nuevo), `app/adapters/fake_payment_gateway.py`
(nuevo), `pyproject.toml`, `tests/test_fake_payment_gateway.py` (nuevo): los cinco de la fase.

```
 app/adapters/__init__.py             |   5 +
 app/adapters/fake_payment_gateway.py | 153 +++++++++++++++++++++++++++++
 app/services/payment_gateway.py      |  85 +++++++++++++++++
 pyproject.toml                       |  10 +-
 tests/test_fake_payment_gateway.py   | 180 +++++++++++++++++++++++++++++++++++
 5 files changed, 429 insertions(+), 4 deletions(-)
```

## Cómo se aplicó
El bloque `diff` del Anexo E (líneas 2635-3113 de `plan.md`, sin las cercas) se extrajo con `sed -n` a un archivo del
scratchpad, fuera del repo. `git -c core.autocrlf=false apply --check` lo aceptó entero. RED:
`git apply --include='tests/*'`; GREEN: `git apply --exclude='tests/*'`. Ninguna otra edición. Byte a byte:
`git apply --reverse --check` del Anexo sobre el árbol de trabajo pasó antes del commit (`REVERSE_OK`); el commit tiene
429 líneas `+` y 4 `-`, las del Anexo. Ningún blob lleva `\r` (`git show HEAD | grep -c $'\r'` → 0).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_E`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a la salida de la fase D): 1291 passed, 60 warnings, 99.16 %
(`TOTAL 1664 10 250 6`), ruff format 104 files, ruff check 0, mypy 0 en 99, import-linter 4 kept / 0 broken.

RED (solo el test, `pytest -q`), igual al esperado por el plan:
```
tests\test_fake_payment_gateway.py:13: in <module>
    from app.adapters.fake_payment_gateway import CHECKSUM_HEADER, FakePaymentGateway
E   ModuleNotFoundError: No module named 'app.adapters'
=========================== short test summary info ===========================
ERROR tests/test_fake_payment_gateway.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.82s
```

Mutantes (uno por uno, restaurados desde una copia del scratchpad; `sha1sum -c` después →
`app/adapters/fake_payment_gateway.py: OK`, `app/services/payment_gateway.py: OK`):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| ME1 | `if False and not hmac.compare_digest(...)` (no se comprueba la firma) | `5 failed, 1313 passed, 60 warnings` | igual |
| ME2 | `amount=Decimal(transaction.amount_in_cents)` (centavos como pesos) | `7 failed, 1311 passed, 60 warnings` | igual |
| ME3 | `amount_in_cents: int = Field(gt=0)` (sin `StrictInt`) | `2 failed, 1316 passed, 60 warnings` | igual |
| ME4 | `app/services/payment_gateway.py` importa `app.adapters.fake_payment_gateway` (`--no-tests`) | `Capas: api \| cli -> adapters -> services -> repositories -> models BROKEN` · `Contracts: 3 kept, 1 broken.` · `Compuerta NO superada: import-linter` | igual |
| ME5 | el adaptador hace `import starlette` (`--no-tests`) | `Los servicios y los adaptadores no conocen el transporte HTTP BROKEN` · `Contracts: 3 kept, 1 broken.` · `Compuerta NO superada: import-linter` | igual |

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
108 files already formatted
All checks passed!
Success: no issues found in 103 source files
Analyzed 74 files, 246 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1720     10    252      6  99.19%
Required test coverage of 92.0% reached. Total coverage: 99.19%
1318 passed, 60 warnings in 52.72s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Sobre los archivos tocados: `python -m ruff check app/adapters app/services/payment_gateway.py
tests/test_fake_payment_gateway.py` → `All checks passed!`; `python -m mypy` sobre los mismos →
`Success: no issues found in 4 source files`.

Ratchet: pytest 1291 → 1318 (0 failed); cobertura 99.16 % → 99.19 % (1664 → 1720 sentencias, las mismas 10 sin
cubrir; ramas 250 → 252, 6 parciales); contratos 4 kept = 4 (dos cambian de nombre y de alcance, como pide el plan);
ruff 0 = 0; mypy 0 = 0 (99 → 103 archivos). Cifras iguales a las de "E GREEN" del plan.

`test-sanitizer` (solo checklist): pruebas unitarias del adaptador, sin base ni red, sin mocks; cada rechazo afirma el
tipo `InvalidPaymentEventError`, nunca su texto; los caminos felices afirman igualdad estricta del evento y del cuerpo
JSON; hay más de dos casos de fallo y de borde. Nada que corregir.

## Residuales
Ninguno.

## Dudas
Ninguna.
