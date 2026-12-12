# Handoff — BE-70 · Fase B (ADR-0028, ADR-0030 y la línea de estado de ADR-0002)

- **Commit de la fase:** `d0bc041` — `docs(adr): add ADR-0028 on who books and ADR-0030 on who commits` (mensaje
  exacto del plan, `plan.md:496-513`, con el trailer `Co-Authored-By`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `791d45d` (auditoría de la fase A, PASS).
- `current_target` = `Fase_B`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `992 passed, 40 warnings in 37.93s` · `TOTAL 1247 10 192 6 98.89%`. Igual que la
  línea base de `verificacion.md`.

## Archivos tocados

- `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md` (nuevo, 133 líneas).
- `docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md` (nuevo, 70 líneas).
- `docs/adr/0002-modelo-de-reservas.md` (solo la línea de estado).

Método: el bloque `~~~~diff` del Anexo B (`plan.md:1335-1563`, 229 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` y `apply` sin error; después `<fecha>` → `11 dic 2026` (E2, punto 1).
`grep -c "<fecha>"` antes de sustituir: `1`, `1`, `1`; después: `0`, `0`, `0` (0028, 0030, 0002). Líneas resultantes:

- ADR-0028:3 `- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70)`
- ADR-0030:3 `- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70)`
- ADR-0002:4 `  parcialmente por ADR-0028** (11 dic 2026): una reserva la hace una cuenta de turista, no cualquier usuario; el resto`

Lo que E1 movió ya venía en el texto del Anexo B: ADR-0028 punto 3 (papelera → 404), punto 8 (el vencimiento solo
queda escrito si la creación se confirma; `rollback()`) y alternativa 4 (nombra `(backlog BE-82)`). No hizo falta
tocar nada más. Finales de línea LF en los tres archivos, como ADR-0029.

## Diff del commit (`git show --stat d0bc041`)

```
 docs/adr/0002-modelo-de-reservas.md                |   4 +-
 ...va-y-el-sistema-vence-las-reservas-sin-pagar.md | 133 +++++++++++++++++++++
 ...l-servicio-que-escribe-cierra-su-transaccion.md |  70 +++++++++++
 3 files changed, 206 insertions(+), 1 deletion(-)
```

ADR-0002: 3 líneas añadidas y 1 quitada, como exige la comprobación de la fase.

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
· `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` · `992 passed, 40 warnings in 40.25s` ·
`TOTAL 1247 10 192 6 98.89%`.

Ratchet: tests 992 → 992, cobertura 98.89 % → 98.89 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0. Coincide con la
fila "B (ADR-0028, ADR-0030, ADR-0002)" de "Qué medí" del plan (82 files, 77 source files, 165 dependencies, 4 kept).
La fase no toca ningún `.py`: `ruff`/`mypy` sobre archivos tocados no aplican.

## Residuales y dudas

- Ninguno. TDD no aplica (el plan: "Tests (RED primero): no aplica"); `test-sanitizer` no aplica (no hay tests en la
  fase).
- Siguiente fase: `Fase_C` (Anexo C: tres campos de `Settings`, `.env.example`, `conftest.py` de la raíz y
  `tests/test_config.py`).
