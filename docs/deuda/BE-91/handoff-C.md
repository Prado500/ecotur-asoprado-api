# Handoff BE-91 · Fase C

Commit: `4f6f558` `feat(payments): find a stored gateway transaction from the repository`

## Archivos tocados
```
 app/repositories/payment_repository.py | 35 ++++++++++++++++----
 tests/test_payment_repository.py       | 60 ++++++++++++++++++++++++++++++++++
 2 files changed, 88 insertions(+), 7 deletions(-)
```

## Cómo se aplicó
Anexo C, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply` en dos pasos y sin error:
primero `tests/` (RED), después el repositorio (GREEN). Ninguna otra edición. Blobs iguales a los que nombra el Anexo:
`b568d50` y `67e8052`. E1 no cambia el Anexo C. El mensaje es el del plan; su `Co-Authored-By` dice `Claude Opus 5.6`,
el que dicta el sistema al ejecutar ("Fases").

## Evidencia
Arranque: árbol limpio en `945bfdc`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `d00dc57`, igual a `Base develop`.

Compuerta antes de tocar nada (exit 0): 1526 passed, `TOTAL 1950 10 298 6 99.29%`, todos los pasos en verde.

| Comprobación (`tests/test_payment_repository.py`) | Medido | Plan |
|---|---|---|
| RED | `4 failed, 13 passed in 0.77s` | `4 failed, 13 passed` |
| GREEN | `17 passed in 0.69s` | `17 passed` |

En RED ya pasa `test_lock_by_reference_reads_the_first_row_of_a_reference_with_several`, como avisa el plan: SQLite
devuelve las filas por id sin `ORDER BY`; el orden lo fija el test del SQL de PostgreSQL.

Compuerta tras la fase y antes del commit (exit 0; líneas extraídas de su salida y bloque RESUMEN literal):
```
121 files already formatted
All checks passed!
Success: no issues found in 116 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1953     10    298      6  99.29%
1531 passed, 61 warnings in 67.32s (0:01:07)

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

Archivos tocados: `ruff check`, `All checks passed!`; `ruff format --check`, `2 files already formatted`; `mypy`,
`Success: no issues found in 2 source files`.

`git grep holds_transaction -- app`: su definición y su mención en el docstring de `lock_by_reference`; ninguna llamada,
como pide el criterio de aceptación.

`test-sanitizer`, como checklist: sin mocks nuevos, nombres en inglés, ninguna aserción sobre texto en español, los
intentos salen del ayudante `_attempt` y del fixture `reservation` que ya tenía el archivo.

## Residuales y dudas
- El bloqueo y la lectura después de él no se ven en SQLite: aquí solo se fija el SQL que recibiría PostgreSQL. Lo
  concurrente es la ronda 1 de David.
- La conducta del webhook no cambia todavía: `_settle` sigue descartando por el estado del intento (fase D). R1 a R6
  siguen como los dejan el plan y E1.
