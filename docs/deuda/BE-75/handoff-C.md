# Handoff BE-75 · Fase C

Commit: `d005560` `docs(reservations): record the metrics by package in ADR-0043`

Es la última fase. `current_target` queda en `null`.

## Archivos tocados
```
 README.es.md                                       |  1 +
 README.md                                          |  1 +
 ...an-cada-reserva-en-el-periodo-en-que-se-creo.md | 69 ++++++++++++++++++++++
 3 files changed, 71 insertions(+)
```

- `docs/adr/0043-las-metricas-cuentan-cada-reserva-en-el-periodo-en-que-se-creo.md` (nuevo): el texto del plan, con `28 dic 2026` en `{fecha}`
  (E1, punto 5).
- `README.md:336` y `README.es.md:333`: la línea de la ruta, justo después de la de `por-estado`, que no cambia.

Los textos se copiaron del plan con un programa y se compararon después con `diff`: ADR-0043 difiere del plan solo en la línea de estado, por
la fecha; las dos líneas de los README son idénticas.

## Evidencia
Arranque: árbol limpio en `b7c9440`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `f011d2f`, igual a `Base develop`. `ronda-postgres.md` está commiteada (`b7c9440`).

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1871 passed, 0 failed | 1903 passed, 0 failed | 1903 passed, 0 failed |
| Cobertura | 99.53 % | 99.54 % | 99.54 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 133 archivos | 0 errores en 134 archivos | 0 errores en 134 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

La fase no lleva tests, como dice el plan. No toca ningún `.py`, así que no hay archivos que pasar por `ruff` y `mypy` aparte de la compuerta,
ni pruebas que revisar con `test-sanitizer`.

"Verificación final" del plan. Los comandos 1 a 8 se corrieron después del commit; la compuerta, antes:

| Comando | Esperado | Resultado |
|---|---|---|
| 1. La suma; la agrupación | 1; 1, en `reservation_repository.py` | 1 (`:681`); 1 (`:691`) |
| 2. `ROUND_HALF_UP` | 2, en `reservation_service.py` | 2 (`:4`, `:111`) |
| 3. El orden de las rutas | 2, `/por-paquete` primero | 2 (`:268`, `:310`) |
| 4. Lo que sigue igual | 4; 0; 2; 4 en 2 archivos; 2; 3 | 4; 0; 2; 4 en 2 archivos; 2; 3 |
| 5. Lo que no se toca | sin salida | sin salida |
| 6. Commits con `!` | sin salida | sin salida |
| 7. Los documentos | 1 y 1; el archivo; 0 | 1 y 1; el archivo; 0 |
| 8. Archivos del ítem | 11 | 11 |
| 9. Compuerta | 0; 1871 o más; 99,53 % o más; 4 KEPT | 0; 1903; 99.54 %; 4 KEPT |

Compuerta, con los tres archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
139 files already formatted
All checks passed!
Success: no issues found in 134 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2240      8    342      4  99.54%
Required test coverage of 92.0% reached. Total coverage: 99.54%
1903 passed, 125 warnings in 88.51s (0:01:28)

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
- **`AGENTS.md` §3:** el texto está en el plan ("Residuales", punto 1). No se tocó: lo lee David y lo coloca la sesión Mentor.
- **ADR-0043 ya está en el repositorio con "aceptado",** y E1, punto 2, dice que no consta que David leyera todo su texto. Conviene que lo
  lea en el diff, antes del PR.
- **`created_to=9999-12-31`:** `(backlog BE-99)`, ya en el plan. No se probó en la ruta nueva.
- **Context7 no conectó en esta sesión:** no se consultó y no hizo falta.

## Dudas
Ninguna.
