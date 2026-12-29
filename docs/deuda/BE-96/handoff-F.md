# Handoff BE-96 · Fase F

Commit: `ddd72ef` `docs(services): record the package views in ADR-0044`

Es la última fase: `current_target` queda en `null`.

## Archivos tocados
```
 README.es.md                                       |  3 +-
 README.md                                          |  3 +-
 ...a-apertura-de-un-paquete-y-se-cuenta-por-dia.md | 91 ++++++++++++++++++++++
 3 files changed, 95 insertions(+), 2 deletions(-)
```

- `docs/adr/0044-una-vista-es-cada-apertura-de-un-paquete-y-se-cuenta-por-dia.md` (nuevo): el texto del plan, extraído por número de línea y
  no reescrito. `diff` contra el plan da una sola línea distinta, la del hueco `{fecha}`, que lleva `29 dic 2026` (enmienda E1, punto 4).
- `README.md` y `README.es.md`: la línea nueva del aviso, después de la del calendario (`:246` y `:243`), y la de `por-paquete`, reemplazada
  (`:337` y `:334`). También extraídas del plan. La del calendario no cambia.

## Evidencia
Arranque: árbol limpio en `3330320`; `current_target` = `Fase_F`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1005c53`, igual a `Base develop`. `ronda-postgres.md` estaba ya en el repositorio (`4c0ff7c`): 136
comprobaciones, todas pasan.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1903 passed, 0 failed | 1954 passed, 0 failed | 1954 passed, 0 failed |
| Cobertura | 99.54 % | 99.54 % | 99.54 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 134 archivos | 0 errores en 138 archivos | 0 errores en 138 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

No hay RED: el plan no pide tests para esta fase. `ruff check` y `mypy` por archivo no aplican: no se tocó ningún `.py`.

Compuerta con los tres documentos puestos, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
143 files already formatted
All checks passed!
Success: no issues found in 138 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2285      8    350      4  99.54%
Required test coverage of 92.0% reached. Total coverage: 99.54%
1954 passed, 129 warnings in 103.94s (0:01:43)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Verificación final del plan, sobre `ddd72ef` (el punto 10 es la compuerta de arriba, corrida sobre el mismo contenido):

| Punto | Esperado | Resultado |
|---|---|---|
| 1. Tablas; migración que sigue a `b98d4f1a7c63` | 8; `b96e4a2d7c15` | 8; `alembic/versions/b96e4a2d7c15_service_daily_views.py` |
| 2. Rutas de un solo paquete | 7, dos `public_router` | 7, dos `public_router` |
| 3. `on_conflict_do_update` | 1, en `service_repository.py` | 1, `service_repository.py:144` |
| 4. `func.sum` y `.group_by(` | 2 y 1, en `reservation_repository.py` | 2 (`:698`, `:723`) y 1 (`:734`) |
| 5. Lo que sigue igual | 0; 4 líneas en 2 archivos; 0; 2; 1; 1 y 3 | Lo mismo |
| 6. Lo que no se toca | sin salida | sin salida |
| 7. Commits con `!` | sin salida | sin salida |
| 8. `/vistas`, `total_views`, `por-paquete`; el ADR; `{fecha}` | 1 y 1, tres veces; el archivo; 0 | Lo mismo |
| 9. Archivos del ítem | 24 | 24 |

Contraste, de lectura, de lo que dice el ADR con lo que hay: la orden de `ServiceRepository.add_view`, los rechazos y el día de
`PackageViewService.record_view`, el 204 de la ruta, el `RESTRICT` del modelo y los 4000 avisos de la adenda. Coinciden.

## Residuales
- **Residual 1 del plan (`AGENTS.md` §3):** ya está colocado (`3330320`), fuera de las fases. Esta fase no lo tocó.
- **Residuales 2 y 3 del plan** (el límite de peticiones y los visitantes distintos, `Sale → B-FUTURO`): sus filas no están todavía en
  `docs/backlog.md`. Ese archivo está fuera de la regla de alcance.
- **El cliente todavía no avisa,** que se sepa: mientras no lo haga, `views` y `total_views` son 0.
- **Las fuentes de Etsy y Google que cita el ADR no se abrieron en esta fase:** van como las dejó el plan, que ya dice que se leyeron en los
  resultados de la búsqueda.

## Dudas
Ninguna que bloquee. La enmienda E1 (punto 3) anota que no consta que David leyera el texto del ADR; el archivo es ese texto, sin cambios.
