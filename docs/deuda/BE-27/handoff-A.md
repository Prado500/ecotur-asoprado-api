# Handoff BE-27 · Fase A

Commit: `e886ccd` `docs(adr): add ADR-0035, the Wompi adapter`

## Archivos tocados
`docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md` (nuevo),
`docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md`.

```
 ...-por-un-puerto-y-cada-intento-queda-guardado.md |   4 +-
 ...pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md | 135 +++++++++++++++++++++
 2 files changed, 138 insertions(+), 1 deletion(-)
```

## Cómo se aplicó
Bloque `diff` del Anexo A extraído de `plan.md` sin las cercas (155 líneas), a un archivo del scratchpad fuera del repo, y
aplicado con `git -c core.autocrlf=false apply` (el repo tiene `core.autocrlf=true`): sin error. Antes de poner la fecha,
los blobs eran los que nombra el Anexo: `248365d` (ADR-0034) y `47dc263` (ADR-0035). Después, `<fecha>` → `21 dic 2026`
en los dos (E2, punto 1), con `sed`, una aparición por archivo. Ninguna otra edición.

## Evidencia
Ritual de arranque: árbol limpio en `09c85cb`; `current_target` = `Fase_A`; no existe `gaps.md`; `git fetch origin` OK;
`origin/develop` = `7c19516` y `merge-base HEAD origin/develop` = `7c19516`, igual a `Base develop` de `verificacion.md`.

RED (tras aplicar, antes de sustituir): `grep -c "<fecha>"` → ADR-0034 `1`, ADR-0035 `1`.
GREEN (tras sustituir): `0` y `0`. De ADR-0034 solo cambia su línea de estado (1 línea por 3).

Línea base antes (ritual de arranque, igual a la de `verificacion.md`): 1413 passed, 99.25 %, ruff format 117 files, ruff
check 0, mypy 0 en 112, import-linter 4 kept / 0 broken.

Compuerta tras la fase y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; líneas extraídas de su
salida y bloque RESUMEN literal):
```
117 files already formatted
All checks passed!
Success: no issues found in 112 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1866     10    278      6  99.25%
Required test coverage of 92.0% reached. Total coverage: 99.25%
1413 passed, 61 warnings in 59.93s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Ningún `.py` tocado: `ruff`/`mypy` sobre archivos tocados no aplica. Sin tests de código (fase documental); la skill
`test-sanitizer` no tiene nada que revisar.

## Residuales y dudas
- Ninguno nuevo. R1 a R7 siguen como los dejan el plan, E1 y E2.
- De `plan.md` no se leyeron los Anexos B a F, que son de otras fases.
