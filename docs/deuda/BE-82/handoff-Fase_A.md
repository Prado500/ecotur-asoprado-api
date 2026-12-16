# Handoff — BE-82 · Fase A (ADR-0032 y las líneas de estado de ADR-0002 y ADR-0028)

- **Commit de la fase:** `f2ae267` — `docs(adr): add ADR-0032 on the scheduled expiry of unpaid reservations`
  (mensaje extraído de `plan.md:265-278` sin la sangría; el del commit, comparado con `diff`: idéntico).
- **Rama:** `item/be-82`. Ejecutado el 16 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `064ca63`.
- `current_target` = `Fase_A`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada): `1c9aab2`. `git rev-parse --short origin/develop` → `1c9aab2`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `1c9aab2`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento):
  `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files` ·
  `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `1234 passed, 60 warnings in 125.59s` · `TOTAL 1592 10 248 6 99.13%`. Igual que la línea base de `verificacion.md`,
  también en las líneas sin cubrir.

## Archivos tocados

- `docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md` (nuevo, 104 líneas).
- `docs/adr/0002-modelo-de-reservas.md` (solo su línea de estado).
- `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md` (solo su línea de estado).

Método: el bloque `~~~~diff` del Anexo A (`plan.md:663-800`, 138 líneas; `cmp` sin diferencias) extraído a un archivo
del scratchpad; `git -c core.autocrlf=false apply --check -v` (los tres archivos) y `apply`, exit 0. Después, `<fecha>`
→ `16 dic 2026` (E1, nota 3), una vez en cada archivo. Comprobaciones:

- Antes de sustituir la fecha, `git hash-object` de los tres archivos → `42d8fb0`, `1306541` y `b2d192f`: los de las
  líneas `index` del Anexo.
- `grep -c "<fecha>" docs/adr/0032-*.md docs/adr/0002-*.md docs/adr/0028-*.md` → `0`, `0` y `0`.
- Verificación final, 11: `ls docs/adr/0032-* | wc -l` → `1` (era 0);
  `grep -c "ADR-0032" docs/adr/0002-*.md docs/adr/0028-*.md` → `1` y `1` (eran 0 y 0).
- ADR-0032 comparado con `diff` contra las líneas `+` del Anexo con la fecha sustituida: idéntico. Ningún `\r` en los
  tres archivos.
- ADR-0032, línea 3: `- **Estado:** aceptado (David, 16 dic 2026, al aprobar el plan de BE-82)`.

## Diff del commit (`git show --stat` sobre `f2ae267`)

```
 docs/adr/0002-modelo-de-reservas.md                |   3 +-
 ...va-y-el-sistema-vence-las-reservas-sin-pagar.md |   4 +-
 ...area-programada-vence-las-reservas-sin-pagar.md | 104 +++++++++++++++++++++
 3 files changed, 109 insertions(+), 2 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py --no-tests` (la comprobación que pide la fase): exit 0 ·
`95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files` ·
`Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`Compuerta superada.`

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento. Bloque RESUMEN literal:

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

Cifras literales: `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files`
· `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1234 passed, 60 warnings in 111.36s` · `TOTAL 1592 10 248 6 99.13%`.

| | Línea base | Tras A |
|---|---|---|
| Formato | 95 archivos, 0 por formatear | igual |
| ruff / mypy | 0 / 0 en 90 archivos | igual |
| Contratos | 4 kept, 0 broken (65 archivos, 209 dependencias) | igual |
| Tests | 1234 passed, 0 failed, 60 avisos | igual |
| Cobertura | 99,13 % (1592, 10; 248, 6) | igual |
| Sin cubrir | `database.py` 31-35 · `main.py` 88 · `user_repository.py` 95 · `schemas/user.py` 112, 126 · `tourist_services_service.py` 76, 352 | las mismas |

La fase no toca ningún `.py`: `ruff` y `mypy` sobre archivos tocados no aplican.

## Residuales y dudas

- TDD y `test-sanitizer` no aplican: la fase es documentación y no lleva tests.
- Entre esta fase y las siguientes, ADR-0032 ya está aceptado y describe `app/services/reservation_expiry.py` (B) y
  `app/cli/expire_reservations.py` (C), que todavía no existen. Es el orden del plan.
- Sin residuales nuevos: R1 a R5 del plan y R6 (E1, nota 4) siguen abiertos tal como están escritos.
- Siguiente fase: `Fase_B` (Anexo B: `stage_expiries` y `expire_overdue_reservations`, con sus 6 tests).
