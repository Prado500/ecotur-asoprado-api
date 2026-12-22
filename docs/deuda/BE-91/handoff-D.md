# Handoff BE-91 · Fase D

Commit: `37fcdd9` `fix(payments): count a payment made again on a refused reference`

## Archivos tocados
```
 app/services/payment_service.py     |  72 ++++++---
 tests/test_payment_settlement.py    | 295 +++++++++++++++++++++++++++++++++++-
 tests/test_payment_webhook_route.py |  88 ++++++++++-
 3 files changed, 431 insertions(+), 24 deletions(-)
```

## Cómo se aplicó
Anexo D, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply` en dos pasos y sin error:
primero `tests/` (RED), después el servicio (GREEN). Ninguna otra edición. Blobs iguales a los que nombra el Anexo:
`e5bad0d`, `29a7445` y `fabc934`. E1 no cambia el Anexo D. El mensaje es el del plan, sin `!` (E1); su `Co-Authored-By`
dice `Claude Opus 5.6`, el que dicta el sistema al ejecutar ("Fases").

## Evidencia
Arranque: árbol limpio en `19f63fc`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `d00dc57`, igual a `Base develop`.

Compuerta antes de tocar nada (exit 0): 1531 passed, `TOTAL 1953 10 298 6 99.29%`, todos los pasos en verde.

| Comprobación (los dos archivos de tests de la fase) | Medido | Plan |
|---|---|---|
| RED | `16 failed, 36 passed in 3.09s` | `16 failed, 36 passed` |
| GREEN | `52 passed in 2.28s` | `52 passed` |

En RED ya pasa `test_the_same_notice_of_another_transaction_twice_counts_once`, como avisa el plan. Los dos tests de la
deduplicación (`test_the_same_notice_twice_counts_once` y su gemelo de la ruta) no están en el diff y siguen en verde.

Compuerta tras la fase y antes del commit (exit 0; líneas extraídas de su salida y bloque RESUMEN literal):
```
121 files already formatted
All checks passed!
Success: no issues found in 116 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1957     10    300      6  99.29%
1548 passed, 61 warnings in 63.27s (0:01:03)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
mypy no fue bloqueado por Application Control. `payment_service.py` no sale en la tabla de cobertura, que solo lista los
archivos por debajo del 100 %.

Archivos tocados: `ruff check`, `All checks passed!`; `ruff format --check`, `3 files already formatted`; `mypy`,
`Success: no issues found in 3 source files`.

Mutantes: los nueve que describe el plan, reescritos aquí a partir de su descripción (el plan no trae su código), en una
copia `git archive` fuera del repo, con los dos archivos de tests de la fase. Control sin mutar: `52 passed`.

| Mutante | Fallan | Plan |
|---|---|---|
| El corte viejo, por el estado del intento | 16 | 13 |
| Una transacción posterior no confirma | 7 | 7 |
| Sin búsqueda de la transacción | 6 | 6 |
| Búsqueda antes del bloqueo | 1 | 1 |
| Comparar solo con la fila bloqueada | 4 | 4 |
| El monto cobrado en la fila nueva | 1 | 1 |
| La fila nueva, nunca por devolver | 4 | 4 |
| La fila nueva, auditada como `UPDATE` | 5 | 5 |
| La fila nueva, con otra referencia | 6 | 6 |

El primero difiere del plan: el mío quita además la búsqueda (es la condición de antes de la fase, y por eso da los 16
del RED). Que el del plan la conserve es una suposición; no lo medí.

`test-sanitizer`, como checklist: sin mocks nuevos, nombres en inglés, ninguna aserción sobre texto en español; usuarios,
reservas y cabeceras salen de las fábricas que ya usaban los archivos.

## Residuales y dudas
- Lo concurrente (dos avisos iguales a la vez, la lectura después del bloqueo) no se ve en SQLite: aquí solo se fija el
  orden del SQL que recibiría PostgreSQL. Es la ronda 1 de David.
- La fase E tiene precondición: las rondas 1 y 2 en la bitácora y ninguna detenida. Hasta E, los README y el docstring
  del webhook siguen con la frase vieja del 200.
- R1 a R6 siguen como los dejan el plan y E1.
