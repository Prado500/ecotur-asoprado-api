# Handoff BE-91 · Fase B

Commit: `a5bb602` `feat(db): let a payment reference keep one row per transaction`

## Archivos tocados
```
 ...d68_payment_attempts_one_row_per_transaction.py |  44 +++++
 app/models/payment.py                              |  11 +-
 tests/test_migration_payment_reference.py          | 210 +++++++++++++++++++++
 tests/test_models_schema.py                        |   8 +-
 tests/test_payment_repository.py                   |  26 ++-
 5 files changed, 288 insertions(+), 11 deletions(-)
```
El primero es `alembic/versions/b91e4a7c2d68_payment_attempts_one_row_per_transaction.py` (nuevo).

## Cómo se aplicó
Anexo B, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply` en dos pasos y sin error:
primero `tests/` (RED), después la migración y el modelo (GREEN). Ninguna otra edición. Blobs iguales a los que nombra
el Anexo: `98a02ca`, `c32d927`, `80dac5d`, `b6d6311` y `c8c6866`. El mensaje es el del plan; su `Co-Authored-By` dice
`Claude Opus 5.6`, el que dicta el sistema al ejecutar ("Fases").

## Evidencia
Arranque: árbol limpio en `eb6992e`; `current_target` = `Fase_B`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `d00dc57`, igual a `Base develop`.

Línea base (compuerta antes de tocar nada, exit 0): 1517 passed, `TOTAL 1950 10 298 6 99.29%`, todos los pasos en verde.

| Comprobación (los tres archivos de tests) | Medido | Plan |
|---|---|---|
| RED | `5 failed, 33 passed, 6 errors in 1.92s` | `5 failed, 33 passed, 6 errors` |
| GREEN | `44 passed in 1.24s` | `44 passed` |
| `alembic heads` | `b91e4a7c2d68 (head)` | igual |

Compuerta tras la fase y antes del commit (exit 0; líneas extraídas de su salida y bloque RESUMEN literal):
```
121 files already formatted
All checks passed!
Success: no issues found in 116 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1950     10    298      6  99.29%
1526 passed, 61 warnings in 62.74s (0:01:02)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
mypy no fue bloqueado por Application Control.

Archivos tocados: `mypy` sobre los cinco, `Success: no issues found in 5 source files`. `ruff check` y
`ruff format --check` con `--force-exclude`: `All checks passed!` y `4 files already formatted`. Sin esa opción, al
nombrar la migración por su ruta, `ruff` da en ella 5 avisos (UP007 ×3, UP035, I001) y pide reformatearla:
`pyproject.toml` excluye `alembic/versions`, pero una ruta explícita se salta la exclusión. La migración anterior,
`b16d2a7c4e91`, da los mismos 5. No la cambié: el texto es el del Anexo.

`test-sanitizer`, como checklist: sin mocks nuevos, nombres en inglés, ninguna aserción sobre texto en español. El
fixture `pre_migration_db` arma su reserva y su turista a mano, en su propia base SQLite síncrona, como el test de la
migración anterior; es el texto aprobado y no lo cambié.

## Residuales y dudas
- La migración no se aplicó a ninguna base real: es la ronda 1 de David. Hasta que la suba, `alembic current` en su
  base dará `b16d2a7c4e91`, sin `(head)`.
- Nadie escribe todavía una segunda fila de una referencia (fase D). R1 a R6 siguen como los dejan el plan y E1.
