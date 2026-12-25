# Handoff BE-92 · Fase D (la última)

Commit: `0cb840a` `docs(services): record the configurable lead time in ADR-0038`

## Archivos tocados
```
 README.es.md                                       |  5 +-
 README.md                                          |  5 +-
 ...hazo-depende-del-estado-400-si-de-lo-enviado.md | 18 ++++++++
 ...antelacion-minima-de-un-paquete-se-configura.md | 54 ++++++++++++++++++++++
 4 files changed, 78 insertions(+), 4 deletions(-)
```

- `docs/adr/0038-…`: el Texto 1 del plan. `docs/adr/0029-…`: el addendum del Texto 2, al final. Los dos se copiaron del plan
  con un script; lo único que cambia es `<fecha>`, que es `24 dic 2026` (E1).
- Los dos README: `min_lead_days` en el cuerpo de ejemplo, las dos frases nuevas (con "sets it" y "lo fija", E1) y la antelación
  del párrafo de `POST /reservas/`.

## Evidencia
Arranque: árbol limpio en `5458769`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `2353859`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1570 passed, 0 failed | 1600 passed, 0 failed | 1600 passed, 0 failed |
| Cobertura | 99.39 % | 99.39 % | 99.39 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 120 archivos | 0 errores en 120 archivos | 0 errores en 120 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

Sin RED: el plan no pide tests en esta fase. Tampoco hay `.py` tocados, así que `ruff` y `mypy` por archivo y `test-sanitizer`
no aplican.

Compuerta, con los cuatro archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy
no se bloqueó):
```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Required test coverage of 92.0% reached. Total coverage: 99.39%
1600 passed, 75 warnings in 56.01s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

"Verificación final" del plan, sobre `0cb840a` (el 9 es la compuerta de arriba):

| # | Esperado | Obtenido |
|---|---|---|
| 1 | 4 | 4 |
| 2 | sin salida | sin salida |
| 3 | sin salida | sin salida |
| 4 | 1 | 1 |
| 5 | 1 en cada README | `README.md:1`, `README.es.md:1` |
| 6 | 3 líneas | 3: `availability_rules.py:178`, `tourist_services_service.py:92` y `:351` |
| 7 | el archivo; 1; sin salida; 0 quitadas | el archivo; 1; sin salida; `18 0` |
| 8 | sin salida | sin salida |
| 9 | exit 0, 99,39 % o más | exit 0, 99.39 % |
| 10 | 1 | 1 |

## Residuales
- `tests/test_availability_rules.py:175`: docstring que dejó de ser cierto en la fase A. Es el hallazgo opcional de la auditoría
  de la C, sin resolver: esta fase no toca tests.
- Los del plan ("Residuales"), sin cambios: la nota de `(backlog BE-83)`, el tope solo en el DTO y la línea de `AGENTS.md` §3.

## Dudas
Ninguna.
