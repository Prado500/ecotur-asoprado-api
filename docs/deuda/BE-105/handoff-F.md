# Handoff BE-105 · Fase F

Commit: `e5f13d4` `docs(adr): add ADR-0046, the way back from Wompi and refused payments`

Siguiente: `Fase_G`. La fase F no lleva parada de David.

## Archivos tocados
```
 docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md                             |   4 +--
 docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md |   3 ++-
 docs/adr/0042-el-detalle-de-una-reserva-lleva-sus-pagos-y-las-consultas-ganan-filtros.md              |   4 ++-
 docs/adr/0046-el-turista-vuelve-de-wompi-a-sus-reservas-y-ve-los-pagos-que-no-se-aprobaron.md         | 122 +++
 4 files changed, 129 insertions(+), 4 deletions(-)
```

- ADR-0046, nuevo: el texto literal del plan, ya con el punto de evidencia que cambió E3, y `30 dic 2026` en el hueco de la fecha.
- ADR-0034, ADR-0035 y ADR-0042: solo cambia "Estado", con las frases del plan partidas en líneas como el resto del archivo.

## Evidencia
Arranque: árbol limpio en `247f86d`; `current_target` = `Fase_F`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `4a19778`, igual a `Base develop`. La ronda de David, que F esperaba, está en `ronda.md` (commit `f9bfa56`): 24 de 24.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1977 passed, 0 failed | 2000 passed, 0 failed | 2000 passed, 0 failed |
| Cobertura | 99,55 % | 99,55 % | 99,55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 139 archivos | 0 errores en 139 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED/GREEN y `test-sanitizer` no aplican: solo documentos, ningún `.py` tocado.

El ADR contra el plan, con la fecha puesta: `diff` entre las líneas 335 a 456 de `plan.md` y el archivo, sin diferencias.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
144 files already formatted
All checks passed!
Success: no issues found in 139 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2327      8    358      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
2000 passed, 129 warnings in 112.32s (0:01:52)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan, con el commit hecho: la 5, sin salida; la 6, 22 (con `AGENTS.md`, como dice E3); la 7, sin salida; la 8, los cuatro ADR
(0034, 0035, 0042 y 0046) y ningún `{fecha}`.

## Residuales
Ninguno nuevo.

## Dudas
Ninguna.
