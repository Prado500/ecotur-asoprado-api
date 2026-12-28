# Handoff BE-95 · Fase G

Commit: `a2bcbc3` `docs(reservations): record the reservation detail in ADR-0042`

Es la última fase. `current_target` queda en `null`.

## Archivos tocados
```
 README.es.md                                       |  8 +-
 README.md                                          |  8 +-
 ...reservas-solo-leen-y-muestran-el-estado-real.md |  5 +-
 ...leva-sus-pagos-y-las-consultas-ganan-filtros.md | 97 ++++++++++++++++++++++
 4 files changed, 111 insertions(+), 7 deletions(-)
```

- `docs/adr/0042-el-detalle-de-una-reserva-lleva-sus-pagos-y-las-consultas-ganan-filtros.md` (nuevo): el texto del plan.
- `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md`: solo su línea de estado, con el texto de E1, punto 6.
- `README.md` y `README.es.md`: las cuatro líneas de las consultas de reservas y la frase de los datos del turista.

Los textos se copiaron del plan con un programa, y otro los comparó después: ADR-0042 es idéntico byte a byte; las ocho líneas de los README
están una vez cada una; y el texto de E1 en ADR-0031 es el mismo, salvo dónde se parten sus líneas.

## Evidencia
Arranque: árbol limpio en `3bac60c`; `current_target` = `Fase_G`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `20cb784`, igual a `Base develop`. La constancia de la ronda está commiteada (`3bac60c`).

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1780 passed, 0 failed | 1870 passed, 0 failed | 1870 passed, 0 failed |
| Cobertura | 99.50 % | 99.53 % | 99.53 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 133 archivos | 0 errores en 133 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

La fase no lleva tests: la comprueba el comando 9, que antes de escribir daba 0 y 0, ningún archivo y 0. No toca ningún `.py`, así que no hay
archivos que pasar por `ruff` y `mypy` aparte de la compuerta.

"Verificación final" del plan, después del commit. Todos dan lo esperado:

| Comando | Esperado | Resultado |
|---|---|---|
| 1. Rutas con el id | 3, y la última `/{reservation_id}` | 3 (`:81`, `:153`, `:248`), y es la última del router |
| 2. Lecturas de pagos | 3, en `payment_repository.py` | 3 |
| 3. Datos del pago; datos del turista | 3; 3 | 3; 3 |
| 4. La búsqueda; el rango del turista | 1; 2 | 1; 2 |
| 5. Bloqueos | 2 | 2 |
| 6. `ReservationService(`; `AuditService(`; la regla | 3; 5; 3 | 3; 5; 3 |
| 7. Lo que no se toca | sin salida | sin salida |
| 8. Commits con `!` | sin salida | sin salida |
| 9. Los documentos | 2 y 2; el archivo; 1 | 2 y 2; el archivo; 1 |
| 10. Archivos del ítem | 23 | 23 |
| 11. La foto | 1; 2; 1 | 1 (`dependencies.py`); 2; 1 (`commit()`) |
| 12. Compuerta | 0; 1780 o más; 99,50 % o más; 4 KEPT | 0; 1870; 99.53 %; 4 KEPT |

Compuerta, con los cuatro archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0, al primer intento):
```
138 files already formatted
All checks passed!
Success: no issues found in 133 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2207      8    340      4  99.53%
Required test coverage of 92.0% reached. Total coverage: 99.53%
1870 passed, 123 warnings in 84.30s (0:01:24)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

## Residuales
- Los del plan siguen como están. El 1, el texto para `AGENTS.md` §3, lo lee David y lo coloca la sesión Mentor.
- En ADR-0042, una línea de "Origen" es más larga que las demás: es la que cambió con E2, y se copió tal cual.
- Siguen abiertos, a propósito, los opcionales de las fases A y E.

## Dudas
Ninguna.
