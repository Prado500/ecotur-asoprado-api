# Gaps — BE-19

## Auditoría Fase A — 2026-12-03
**Veredicto Fase A: PASS (0 bloqueantes, 2 opcionales).**
[OPCIONAL] — Fase A — Árbol de trabajo sucio fuera de `docs/deuda/`: `docs/bitacora/2026-12-03.md` con 32 líneas añadidas sin commitear. No es del ejecutor ni de la fase (es la bitácora de la sesión Mentor: sección "Plan aprobado en Claude Code; fase A ejecutada; M0 de David", 11:46–11:56) y no entra en `1478ef8`; se reporta porque el protocolo lo exige. Lo commitea David — evidencia: `git status --short` → ` M docs/bitacora/2026-12-03.md`; `git diff --stat docs/bitacora/2026-12-03.md` → `1 file changed, 32 insertions(+)`.
[OPCIONAL] — Fase A — Application Control bloqueó una vez la librería compilada de mypy (`ImportError: DLL load failed while importing 6ec57f84c680d3a3778b__mypyc: An Application Control policy has blocked this file.`) en la compuerta de arranque del ejecutor. E0, punto 4, solo prevé el bloqueo de import-linter; si el de mypy se sostiene en una fase con código, el plan no dice cómo aceptarla. En esta auditoría no se reprodujo (mypy en verde a la primera, sin `--soft`). Candidato a sumarse a `(backlog AF-17)`; no exige corrección en la fase — evidencia: `handoff-Fase_A.md:15-20`; compuerta del auditor: `Success: no issues found in 70 source files`, exit 0.

### Evidencia

**Árbol y commits.** `git log --oneline -3`: `fe12db5 docs(progress): record BE-19 Fase_A completion`, `1478ef8
docs(adr): fix the names of the booking schema and add ADR-0026`, `21c5cb9 docs(bitacora): open 3 Dec and record the
failed payment attempts in BE-77`. `git status --short` → solo ` M docs/bitacora/2026-12-03.md` (antes y después de la
compuerta; hallazgo opcional 1).

**Base de la fase.** `git show -s --format=%P 1478ef8` → `21c5cb9…`. Desde la aprobación (`d956f63`) hasta la base,
`git diff --name-only d956f63 21c5cb9` toca solo `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md`, dos bitácoras,
`docs/deuda/BE-19/plan.md` (E1) y `docs/adr/0009-addenda-a-adr-aceptados.md` (el addendum de E1, `dc40043`, ajeno a la
fase por E1 punto 2): ningún archivo de código, así que la línea base de `verificacion.md` sigue vigente.

**Commit de la fase (`1478ef8`).** Hash real (`git cat-file -t` → `commit`). `git show --stat 1478ef8` → 2 archivos,
`docs/adr/0002-modelo-de-reservas.md` (+38) y `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`
(+71), `109 insertions(+)`, 0 borradas: exactamente los dos archivos de la fase A reescrita por E0 punto 2.
`git diff 21c5cb9 1478ef8 -- docs/adr/0002-modelo-de-reservas.md | grep -c '^-[^-]'` → `0`.

**Mensaje.** `plan.md:334-352` sin la sangría de dos espacios, comparado con `git log -1 --format=%B 1478ef8`: la única
diferencia es la línea vacía final que añade `%B` (`19a20 > `); sin ella, `diff` → idéntico.

**Cambios exactos (criterio de aceptación).** Con `plan.md` tal como estaba en `1478ef8` (no ha cambiado desde
`21c5cb9`): `git show 1478ef8:docs/adr/0026-… | cmp - <(sed -n '797,867p' plan.md)` → igual (Anexo A2, entre las vallas
de 796 y 868); `cat <(git show 21c5cb9:docs/adr/0002-…) <(sed -n '752,789p' plan.md) | cmp - <(git show
1478ef8:docs/adr/0002-…)` → igual (Anexo A, entre las vallas de 751 y 790, con la línea horizontal y el "Fin del
addendum" de E0 punto 7). Sin marcadores de fecha (E0 punto 3). Numeración: `docs/adr` termina en 0025 → 0026 no choca.

**Tests (RED primero).** No aplica (documentación). `check_docs`: `Documentación coherente`.

**Finales de línea (incidencia 2 del ejecutor).** `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los dos
ADR. El commit no cambia ningún byte previo de ADR-0002 (0 líneas borradas, `cmp` arriba). Sin hallazgo.

**Nombre del handoff (incidencia 3).** `handoff-Fase_A.md` sigue la clave de `progress.json` (`Fase_A`) y el precedente
de BE-64, BE-65 y S1 (`ls docs/deuda/BE-64` → `handoff-Fase_A.md` … `handoff-Fase_E.md`); `check_docs` lee
`handoff-*.md`. Sin hallazgo.

**`progress.json`.** JSON válido (`json.load` → OK). `git diff 1478ef8 fe12db5 -- progress.json`: `Fase_A` pasa a
`completed` con `commit: "1478ef8"`, `current_target` de `Fase_A` a `Fase_B`, `last_handoff` reescrito; `edit_rules`,
`allowed_statuses` y las demás fases intactos. La descripción de `Fase_A` sigue nombrando solo el addendum: E0 la
declara informativa.

**Compuerta del auditor** (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · **exit 0**:
`75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` · `Analyzed 57
files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1 comandos, R2 fechas
de cronograma, R3 bloques, R4 decisiones, R5 deadline).` · `TOTAL 1114 10 160 6 98.74%` · `866 passed, 29 warnings in
33.72s` · `Compuerta superada.` Igual que la línea base de `verificacion.md:133-137` (866 · 98,74 % · ruff 75 · mypy 70
· 4 kept) y que el arranque del ejecutor. E0 punto 4 no aplicó: `_rustgrimp` cargó. Sin bloqueo de mypy.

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

**Verificación final.** No aplica: la fase A no es la última del plan.

## Auditoría Fase B — 2026-12-03
**Veredicto Fase B: PASS (0 bloqueantes, 1 opcionales).**
[OPCIONAL] — Fase B — La migración nueva no pasa `ruff` si se le pasa por ruta explícita: 5 errores (UP035, I001, 3 × UP007) y `ruff format` la reformatearía. No es bloqueante: `alembic/versions` está excluido por configuración (`pyproject.toml:61`, `extend-exclude`), con `--force-exclude` (que respeta esa configuración) sale `All checks passed!`, la migración previa `a64d0c2e7f15` da los mismos 5 errores, el plan aprobado manda el texto del Anexo B byte a byte y la compuerta no mide ese directorio. Es la misma situación que `(backlog AF-18)` ya registra (opcional de la auditoría de la fase B de BE-50); no exige corrección en la fase — evidencia: `ruff check --output-format concise alembic/versions/b19a1c0f3e21_tourist_services_party_size.py` → `UP035` 8:1, `I001` 8:1, `UP007` 15:16, 16:16, 17:13; `ruff check --force-exclude <misma ruta>` → `All checks passed!`; `ruff check alembic/versions/a64d0c2e7f15_users_verification_sent_at.py` → `Found 5 errors.`; `handoff-Fase_B.md`, Residuales 1.

### Evidencia

**Árbol y commits.** `git log --oneline -3`: `a025fd2 docs(progress): record BE-19 Fase_B completion`, `2e9eb0f
refactor(services): rename the max_capacity column to party_size`, `32269b5 docs(bitacora): log phase A of BE-19,
David's M0 and the mypy block`. `git status --short` → sin salida, antes y después de la compuerta. Padre de la fase:
`git show -s --format=%P 2e9eb0f` → `32269b5…`. `git diff --name-only 32269b5 HEAD` → los 5 archivos de la fase más
`docs/deuda/BE-19/handoff-Fase_B.md` y `progress.json` (de `a025fd2`).

**`progress.json`.** JSON válido. `Fase_B`: `completed`, `commit` `2e9eb0f` (real: `git show --stat 2e9eb0f` → 5
archivos, 175 inserciones, 4 borrados). `current_target`: `Fase_B` → `Fase_C`. `last_handoff` actualizado. `edit_rules`
sin cambios (`git diff 32269b5 a025fd2 -- docs/deuda/BE-19/progress.json` solo toca esas tres claves).

**Mensaje de commit.** El bloque "Commit" de la Fase B del plan, sin la sangría de dos espacios, frente a
`git log -1 --format=%B 2e9eb0f`: idénticos (la única diferencia es la línea vacía final que añade `%B`).

**Diff = Anexo B.** El bloque ```` ```diff ```` del Anexo B, extraído del plan y aplicado con `git apply` sobre
`git archive 32269b5` en el scratchpad: los 5 parches se aplican limpios, y el `git hash-object` de cada archivo
resultante (LF) es igual a `git rev-parse 2e9eb0f:<archivo>` en los 5 (migración `a93b658`, modelo `fdcc994`, test de
migración `a98fe3c`, `test_models_schema.py` `1ca236f`, `test_service_repository.py` `217ec8e`). Archivos tocados = los
5 que nombra la Fase B; ninguno de la fase C (`app/schemas/service.py`, `app/main.py`, `tests/test_services.py`,
`tests/test_audit.py` sin cambios). `git ls-files --eol` → `i/lf w/lf`.

**Compuerta del auditor** (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · exit 0:
`76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` · `Analyzed 57
files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1115 10 160 6
98.75%` · `870 passed, 29 warnings in 37.03s` · `Compuerta superada.` Contra la línea base de `verificacion.md:133-137`
(866 passed · 98,74 % · ruff 0 en 75 · mypy 0 en 70 · 4 kept): sube en tests y cobertura, mismos contratos, ruff y mypy
en 0. Igual al criterio de aceptación y a lo que pegó el ejecutor. Sin bloqueo de Application Control (E0 punto 4 no
aplica). Archivos de la fase: `ruff check` y `ruff format --check` limpios en los 4 de `app/` y `tests/`; `mypy` sobre
los 5 → `Success: no issues found in 5 source files`.

**RED** (copia `git archive 32269b5` + solo `tests/*` del Anexo B; `import app` → la copia): `7 failed, 860 passed, 29
warnings, 3 errors`, con los mismos 7 `FAILED` y 3 `ERROR` que el handoff. Igual al plan.

**SQL de PostgreSQL fuera de línea** (Git Bash, URL ficticia, sin base): `alembic upgrade a64d0c2e7f15:b19a1c0f3e21
--sql` → exit 0, contiene `ALTER TABLE tourist_services RENAME max_capacity TO party_size;` y ningún `DROP COLUMN`;
`alembic downgrade b19a1c0f3e21:a64d0c2e7f15 --sql` → `ALTER TABLE tourist_services RENAME party_size TO
max_capacity;`. `alembic heads` → `b19a1c0f3e21 (head)`; solo `b19a1c0f3e21` desciende de `a64d0c2e7f15`.

**Mutantes** (copias `git archive 2e9eb0f`, suite completa, `import app` → la copia): MB1 (`upgrade()` con
`add_column` + `drop_column`) → `4 failed, 866 passed` (`NOT NULL constraint failed:
_alembic_tmp_tourist_services.party_size` en los tres de SQLite, más el test del SQL); MB2 (`downgrade()` vacío) →
`4 failed, 866 passed`. Los dos muertos, con las cifras del plan.

**AGENTS.** `party_size: Mapped[int] = mapped_column()` sin tipo SQL explícito: lo permite ADR-0010 punto 4 (el tipo
Python lo determina) y el plan lo declara. Ninguna excepción, ruta, DTO ni import de capa nuevos. El test de migración
no usa mocks, no afirma sobre texto en español (los nombres de `STORED` son datos comparados consigo mismos) y lleva
docstrings. M1 de David queda indicado en `handoff-Fase_B.md`, Residuales 2 (no es de la fase; no se cuenta).
