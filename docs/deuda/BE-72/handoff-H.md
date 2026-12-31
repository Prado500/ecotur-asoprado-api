# Handoff BE-72 · Fase H

Commit: `4e277b0` `docs(adr): add ADR-0047, cancellations and refunds by hand`

Última fase: `current_target` queda en `null`. Siguiente: la auditoría de H.

## Archivos tocados
```
 README.es.md                                       |   8 +-
 README.md                                          |   8 +-
 ...reservas-solo-leen-y-muestran-el-estado-real.md |   3 +-
 ...leva-sus-pagos-y-las-consultas-ganan-filtros.md |   5 +-
 ...-y-la-devolucion-se-hace-a-mano-con-registro.md | 140 +++++++++++++++++++++
 5 files changed, 155 insertions(+), 9 deletions(-)
```

- `docs/adr/0047-el-turista-cancela-su-reserva-y-la-devolucion-se-hace-a-mano-con-registro.md` (nuevo): extraído del plan con un script, no copiado a mano, con `{fecha}` = 30 dic 2026.
- ADR-0031 y ADR-0042: solo la línea "Estado", con el texto del plan antes de "El resto sigue vigente.".
- `README.md` y `README.es.md`, lo mismo en su idioma: las dos rutas, con su cuerpo y sus códigos; las cuatro claves del detalle del turista; las tres del admin; y `refund_pending` entre los
  valores de `status`.

## Evidencia
Arranque: árbol limpio en `9162d6f`; `current_target` = `Fase_H`; `git fetch origin` sin error; `origin/develop` y `merge-base HEAD origin/develop` = `ce29502`, igual a `Base develop`.
La ronda, condición para empezar H: `ronda.md` registra 90 comprobaciones y 0 fallos, con los puntos 3, 4 y 5 en PASA. Aquí se leyó; no se repitió.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2000 passed, 0 failed | 2083 passed, 0 failed | 2083 passed, 0 failed |
| Cobertura | 99,55 % | 99,57 % | 99,57 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 142 archivos | 0 errores en 142 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED: no aplica, solo documentos. Por lo mismo no hay archivos `.py` tocados que pasar por ruff, mypy ni `test-sanitizer`.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
147 files already formatted
All checks passed!
Success: no issues found in 142 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2411      8    376      4  99.57%
2083 passed, 143 warnings in 99.54s (0:01:39)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

ADR-0047 contra el bloque del plan, con `diff`: una sola línea distinta, la de la fecha.
```
3c3
< - **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-72)
---
> - **Estado:** aceptado (David, 30 dic 2026, al aprobar el plan de BE-72)
```

"Verificación final" del plan, con el commit hecho:

| # | Resultado |
|---|---|
| 1 | 1 y 1; los cuatro archivos de tests, `118 passed` |
| 2 | 1 línea, `app/services/reservation_cancellation.py:16` |
| 3 | 2 líneas, `payment_service.py:92` y `reservation_service.py:237` |
| 4, 5, 7, 9 y 12 | sin salida |
| 6 | `pasarela`, 1; `borrador-2` y `borrador-3`, 1 en cada README |
| 8 | 25: los 24 del ítem y `AGENTS.md`, que ya lleva su texto (`9162d6f`) |
| 10 | ADR-0031, ADR-0042 y ADR-0047; `{fecha}`, sin salida |
| 11 | la compuerta de arriba, corrida antes del commit sobre el mismo contenido |

## Sin probar
Lo que dicen los README sale de leer las rutas, los DTO y el servicio, que la suite cubre; ningún test comprueba el texto de los README.

## Residuales
Ninguno nuevo. Quedan los del plan, entre ellos los documentos de la sesión Mentor (Residuales, 9).

## Dudas
Ninguna.
