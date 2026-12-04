# Handoff BE-19 · Fase D

Commit: `2ce1e2b` `docs(readme): show party_size in the /servicios payload example` (mensaje exacto del bloque
"Fase D" del plan: `sed -n '448,453p' plan.md | sed 's/^  //'` pasado a `git commit -F`; `git log -1 --format=%B
2ce1e2b | sed '$d' | diff - msgD.txt` → sin salida, exit 0).

Plan de registro: encabezado de `plan.md` ("aprobado por David el 1 dic 2026, 15:12, con E0 y E1") y "Enmiendas
aprobadas" (E0, E1; ninguna cambia la fase D). La fase D no tiene paso previo de David.

## Ritual de arranque
- `git status --short`: limpio. HEAD `7932225` en `item/be-19`. `current_target` = `Fase_D`. `gaps.md`: fases A, B y
  C en PASS, 0 bloqueantes.
- `git fetch origin`: correcto. `Base develop` de `verificacion.md` = `aa60d86`; `git rev-parse --short origin/develop`
  = `aa60d86`; `git rev-parse --short $(git merge-base HEAD origin/develop)` = `aa60d86`. Línea base vigente.
- Compuerta completa antes de tocar nada, **exit 0** a la primera (sin bloqueo de Application Control; E0 punto 4 no
  aplica): `76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` ·
  `Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` ·
  `TOTAL 1114 10 160 6 98.74%` · `873 passed, 30 warnings in 35.40s` · `Compuerta superada.` Igual que la salida de
  la fase C.

## Cómo se aplicó el Anexo D
- `sed -n '1383,1402p' docs/deuda/BE-19/plan.md` (el contenido de la valla ```` ```diff ```` de las líneas 1382 y
  1403) a un archivo del scratchpad; `git apply --check -v` y `git apply -v`: `Applied patch README.es.md cleanly.` ·
  `Applied patch README.md cleanly.` Nada se escribió con Edit/Write.
- Igualdad con el Anexo: `git apply -R --check -v anexo-d.diff` sobre el árbol commiteado → exit 0.
- Finales de línea: `git ls-files --eol README.md README.es.md` → `i/lf w/lf attr/text=auto eol=lf` en los dos, antes
  y después. `git diff --check HEAD~1 HEAD`: sin salida. El commit cambia una línea por archivo y nada más.

## Tests
No aplica (documentación fuera de `check_docs`). Comprobación del plan:

```
$ grep -n "max_capacity" README.md README.es.md
(sin salida; exit 1; conteo README.md:0 README.es.md:0)
```

Antes del cambio, el mismo grep daba `README.md:210:  "max_capacity": 15,` y `README.es.md:207:  "max_capacity": 15,`.

## Diff del commit (`git show --stat 2ce1e2b`)
```
 README.es.md | 2 +-
 README.md    | 2 +-
 2 files changed, 2 insertions(+), 2 deletions(-)
```
En cada archivo: `-  "max_capacity": 15,` → `+  "party_size": 15,` (README.es.md línea 207, README.md línea 210).

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, exit 0)
```
Raíz del repo: C:\projects\ecotur-asoprado · Python 3.14.3
76 files already formatted
All checks passed!
Success: no issues found in 71 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1114     10    160      6  98.74%
873 passed, 30 warnings in 34.74s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Criterio de aceptación del plan (compuerta en 0 con `873 passed`, sin cambios respecto a C): cumplido. Ratchet:
cobertura 98,74 % = línea base; 4 kept = línea base; ruff 0 y mypy 0 errores (no se tocó ningún `.py`).

## Residuales y dudas
- Ninguno. Sin desviaciones respecto al plan. `test-sanitizer`: no aplica (la fase no tiene tests).
