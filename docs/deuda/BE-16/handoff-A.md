# Handoff BE-16 · Fase A

Commit: `2791930` `docs(adr): add ADR-0034, the payment of a reservation through a port`

## Archivos tocados
`docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md` (nuevo),
`docs/adr/0002-modelo-de-reservas.md`.

```
 docs/adr/0002-modelo-de-reservas.md                |   4 +-
 ...-por-un-puerto-y-cada-intento-queda-guardado.md | 223 +++++++++++++++++++++
 2 files changed, 226 insertions(+), 1 deletion(-)
```

## Cómo se aplicó
Bloques extraídos de `plan.md` sin las cercas (`sed -n`), a archivos del scratchpad fuera del repo, y aplicados en el
orden de E4, nota 3, con `git -c core.autocrlf=false apply` (el repo tiene `core.autocrlf=true`):

| Orden | Bloque | Líneas de `plan.md` | Resultado |
|---|---|---|---|
| 1 | Anexo A | 1541-1763 | aplica |
| 2 | Parche de E2 (nota 3) | 5948-5998 | aplica |
| 3 | Parche de E3 (nota 2) | 6080-6119 | aplica |
| 4 | Parche de E4 (nota 3) | 6182-6203 | aplica |

Después, `<fecha>` → `18 dic 2026` en los dos archivos (E2, nota 1; E3 y E4 lo confirman), con `sed`, una aparición
por archivo. Ninguna otra edición: ADR-0034 es el texto del Anexo con los tres parches y la fecha.

## Evidencia
Ritual de arranque: árbol limpio; `current_target` = `Fase_A`; `git fetch origin` OK; `origin/develop` = `ad3f764` y
`merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de `verificacion.md`.

RED (tras los cuatro parches, antes de sustituir): `grep -c "<fecha>"` → ADR-0034 `1`, ADR-0002 `1`; ADR-0034 con
`223` líneas; `scripts/check_docs.py` → `Documentación coherente (...)`, exit 0.

GREEN (tras sustituir): `grep -c "<fecha>"` → `0` y `0`. ADR-0034, línea 3: `- **Estado:** aceptado (David, 18 dic 2026,
al aprobar el plan de BE-16)`. ADR-0002: solo cambia su línea de estado (diff de 1 línea por 3, la del Anexo con la
fecha).

Línea base antes (ritual de arranque, igual a la de `verificacion.md`): 1263 passed, 99.15 %, ruff format 102 files,
ruff check 0, mypy 0 en 97, import-linter 4 kept / 0 broken.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
102 files already formatted
All checks passed!
Success: no issues found in 97 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1626     10    250      6  99.15%
Required test coverage of 92.0% reached. Total coverage: 99.15%
1263 passed, 60 warnings in 46.28s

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
- Ninguno nuevo. Lo que el cuerpo del plan deja viejo (P9 (a), R7, la línea de Wompi de "Referencias") lo declaran
  E2 nota 8 y E4 nota 5; no se tocó.
- Antes de la fase B: `PAYMENT_EVENTS_SECRET` en el `.env` de David (E2 nota 9, E4 nota 6; Residual R2).
