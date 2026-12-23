# Handoff BE-74 · Fase A

Commit: `e56ddfb` `docs(adr): add ADR-0037, a tourist accepts a version of the terms`

## Archivos tocados
`docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md` (nuevo).

```
 ...a-version-de-los-terminos-al-crear-su-cuenta.md | 99 ++++++++++++++++++++++
 1 file changed, 99 insertions(+)
```

## Cómo se aplicó
1. Bloque `diff` del Anexo A, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply`: sin
   error. Blob `4dc9684`, el que nombra el Anexo.
2. `<fecha>` por `23 dic 2026` (E1) con `sed`: una aparición, en la línea de estado. Ninguna otra edición.

El mensaje del commit se extrajo del plan y es el mismo.

## Evidencia
Ritual de arranque: árbol limpio en `83b1865`; `current_target` = `Fase_A`; `git fetch origin` sin error;
`origin/develop` = `1609492` y `merge-base HEAD origin/develop` = `1609492`, igual a `Base develop`.

| Comprobación | RED (antes) | GREEN (después) |
|---|---|---|
| `ls docs/adr/0037-*` | no existe | existe |
| `grep -c "<fecha>"` | no aplica | 0 |

Línea base (compuerta antes de tocar nada, exit 0), igual a `verificacion.md`: 1548 passed, 99.29 %, ruff format 121
archivos, ruff check 0, mypy 0 en 116, import-linter 4 kept / 0 broken.

Compuerta con el ADR puesto, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó):

```
121 files already formatted
All checks passed!
Success: no issues found in 116 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1957     10    300      6  99.29%
1548 passed, 61 warnings in 67.88s (0:01:07)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

`ruff` y `mypy` por archivo, y la skill `test-sanitizer`: no aplican, la fase no toca ningún `.py`.

## Residuales
Ninguno nuevo. Siguen los del plan (R1 a R7).

## Dudas
Ninguna. El ADR describe en presente lo que traen las fases B a F: hasta entonces, las dos columnas, la ruta y el 409 no
existen en el código.
