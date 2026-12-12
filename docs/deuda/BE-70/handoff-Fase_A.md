# Handoff — BE-70 · Fase A (ADR-0029)

- **Commit de la fase:** `80037c8` — `docs(adr): add ADR-0029 on 409 for state and 400 for what is sent` (mensaje
  exacto del plan, con el trailer `Co-Authored-By`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `9a2a8b7`.
- `current_target` = `Fase_A`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Contracts: 4 kept, 0 broken.` ·
  `992 passed, 40 warnings` · `TOTAL 1247 10 192 6 98.89%`. Igual que la línea base de `verificacion.md`.

## Archivos tocados

- `docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md` (nuevo).

Método: el bloque `~~~~diff` del Anexo A, extraído de `plan.md` a un archivo del scratchpad (106 líneas: 6 de cabecera
y 100 del ADR), `git -c core.autocrlf=false apply --check` y `apply` sin error; después `<fecha>` → `11 dic 2026`
(E2, punto 1). `grep -c "<fecha>"` sobre el ADR: `1` antes de sustituir, `0` después. Línea 3 resultante:
`- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70)`. Las correcciones de dictado 1 y 2 de las
Enmiendas (alternativa 3, "addendum de ADR-0002") ya venían en el texto del Anexo A; no hizo falta tocar nada más.

## Diff del commit (`git show --stat HEAD` sobre `80037c8`)

```
 ...hazo-depende-del-estado-400-si-de-lo-enviado.md | 100 +++++++++++++++++++++
 1 file changed, 100 insertions(+)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py --no-tests` (la comprobación que pide la fase): exit 0, `Compuerta
superada.`

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0. Bloque RESUMEN literal:

```
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Cifras literales: `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source files`
· `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`992 passed, 40 warnings in 38.35s` · `TOTAL 1247 10 192 6 98.89%`.

Ratchet: tests 992 → 992, cobertura 98.89 % → 98.89 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0. Coincide con la
fila "A (ADR-0029)" de "Qué medí" del plan (82 files, 77 source files, 165 dependencies, 4 kept). La fase no toca
ningún `.py`: `ruff`/`mypy` sobre archivos tocados no aplican.

## Residuales y dudas

- Ninguno. TDD no aplica (documentación fuera de `check_docs`, según el plan); `test-sanitizer` no aplica (no hay
  tests en la fase).
- Siguiente fase: `Fase_B` (Anexo B: ADR-0028, ADR-0030 y la línea de estado de ADR-0002; tres `<fecha>` →
  `11 dic 2026`).
