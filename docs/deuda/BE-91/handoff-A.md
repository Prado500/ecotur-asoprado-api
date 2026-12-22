# Handoff BE-91 · Fase A

Commit: `abf1e7d` `docs(adr): add ADR-0036, one row per gateway transaction`

## Archivos tocados
`docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md` (nuevo),
`docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md`,
`docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md`.

```
 ...-por-un-puerto-y-cada-intento-queda-guardado.md |   5 +-
 ...pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md |   4 +-
 ...a-pasarela-queda-en-su-fila-y-cuenta-una-vez.md | 146 +++++++++++++++++++++
 3 files changed, 153 insertions(+), 2 deletions(-)
```

## Cómo se aplicó
En el orden de E1, nota 3, con los bloques `diff` extraídos de `plan.md` sin las cercas a archivos fuera del repo:
1. Anexo A con `git apply`: sin error. Blobs iguales a los que nombra el Anexo: `36e16a7` (ADR-0034), `75e1458`
   (ADR-0035) y `7725e3a` (ADR-0036).
2. Parche de la nota 3 de E1 con `git apply`: sin error. Blob de ADR-0036: `b60f91a`, el que nombra el parche.
3. `<fecha>` por `22 dic 2026` con `sed`: una aparición por archivo. Ninguna otra edición.

El mensaje del commit es el del plan; su línea `Co-Authored-By` dice `Claude Opus 5.6` y no `5.5`, porque el plan
("Fases") manda usar la que dicte el sistema al ejecutar.

## Evidencia
Ritual de arranque: árbol limpio en `30158e8`; `current_target` = `Fase_A`; `git fetch origin` sin error;
`origin/develop` = `d00dc57` y `merge-base HEAD origin/develop` = `d00dc57`, igual a `Base develop`.

| Comprobación | RED (antes) | GREEN (después) |
|---|---|---|
| `ls docs/adr/0036-*` | no existe | existe |
| `grep -c "ADR-0036"` en ADR-0034 y ADR-0035 | 0 y 0 | 1 y 2 |
| `grep -c "<fecha>"` en los tres | no aplica | 0, 0 y 0 |

De ADR-0034 y ADR-0035 solo cambia su línea de estado (leído en `git diff`).

Línea base (compuerta antes de tocar nada, exit 0), igual a `verificacion.md`: 1517 passed, 99.29 %, ruff format 120
archivos, ruff check 0, mypy 0 en 115, import-linter 4 kept / 0 broken.

Compuerta tras la fase y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; líneas extraídas de su
salida y bloque RESUMEN literal):
```
120 files already formatted
All checks passed!
Success: no issues found in 115 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1950     10    298      6  99.29%
1517 passed, 61 warnings in 61.27s (0:01:01)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
mypy no fue bloqueado por Application Control en ninguna de las dos corridas. Ningún `.py` tocado: `ruff` y `mypy` sobre
archivos tocados no aplican. Fase documental, sin tests de código: `test-sanitizer` no tiene nada que revisar.

## Residuales y dudas
- Ninguno nuevo. R1 a R6 siguen como los dejan el plan y E1 (nota 5).
