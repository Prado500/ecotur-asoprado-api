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

## Auditoría Fase C — 2026-12-03
**Veredicto Fase C: PASS (0 bloqueantes, 1 opcionales).**
[OPCIONAL] — Fase C — El handoff atribuye el doble de almacenamiento a `conftest.py`; vive en el propio módulo de tests. Imprecisión del relato, sin efecto en el código ni en los tests (el doble es `create_autospec(AzureStorageClient, instance=True)`, como exige AGENTS §5); no exige corrección — evidencia: `handoff-Fase_C.md:128` ("el `storage_double` de `conftest.py`"); `tests/test_services.py:369-374` (`def storage_double()` … `create_autospec(AzureStorageClient, instance=True)`); `grep "def storage_double" tests/conftest.py` → sin coincidencias.

**Árbol y commits.** `git status --short` limpio. `f0eeb44` (fase) y `bbea736` (progreso + handoff) sobre `ba88ba2`.
`git diff --name-only ba88ba2 bbea736` → los 5 archivos de la Fase C más `handoff-Fase_C.md` y `progress.json`; ninguno
de otra fase (los README, de la D, sin tocar).

**`progress.json`.** JSON válido. `Fase_C`: `completed`, `commit` `f0eeb44` (real: `git show --stat f0eeb44` → 5
archivos, 78 inserciones, 36 borrados). `current_target`: `Fase_C` → `Fase_D`. `last_handoff` actualizado. `edit_rules`
sin cambios (`git diff ba88ba2 bbea736 -- docs/deuda/BE-19/progress.json` solo toca esas tres claves).

**Mensaje de commit.** Plan líneas 411-436 sin la sangría de dos espacios frente a `git log -1 --format=%B f0eeb44`:
idénticos (única diferencia, la línea vacía final que añade `%B`). Lleva `feat(services)!` y el pie `BREAKING CHANGE:`
(AGENTS §9, ADR-0025). Versión intacta: `git diff --stat ba88ba2 f0eeb44 -- pyproject.toml constraints.txt` vacío;
`pyproject.toml:7` y `app/main.py:26` siguen en `0.4.0.dev0`.

**Diff = Anexo C.** Plan líneas 1100-1377 (la valla ```` ```diff ````) aplicadas con `git apply -v` sobre
`git archive ba88ba2` en el scratchpad: los 5 parches limpios; `diff -rq --strip-trailing-cr` contra `git archive
f0eeb44` → sin diferencias. Cada punto de "Cambios exactos" está: sinónimo e import de `synonym` fuera
(`app/models/service.py`), las 4 líneas de `app/schemas/service.py` (42, 89, 106, 133), la etiqueta de `app/main.py:49`,
el renombrado en `tests/test_audit.py:27` y en `tests/test_services.py`, el `parametrize` en una línea y los tres
`test_be19_*` al final. `git ls-files --eol` → `i/lf w/lf` en los 5; `git diff --check ba88ba2 f0eeb44` sin salida.

**Compuerta del auditor** (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · exit 0:
`76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` · `Analyzed 57
files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1114 10 160 6
98.74%` · `873 passed, 30 warnings in 37.62s` · `Compuerta superada.` Sin bloqueo de Application Control (E0 punto 4 no
aplica). Igual a lo que pegó el ejecutor y al criterio de aceptación (873 passed, ≥ 98,74 %, mypy 71). El aviso nuevo
(29 → 30) es el `StarletteDeprecationWarning` de `HTTP_422_UNPROCESSABLE_ENTITY` que el plan prevé (backlog S5).

**Cobertura 98,75 % (B) → 98,74 % (C): no es hallazgo.** La línea base del ítem es la de `verificacion.md:134`
(98,74 %), y el plan aprobó para C "≥ 98,74 % (medido 98,74 %)". La bajada es aritmética: sale una sentencia cubierta
(el sinónimo, 1115 → 1114) y las no cubiertas siguen siendo 10 en las mismas líneas; ninguna línea nueva queda sin
cubrir. AGENTS §6 compara el PR contra su base (`develop`, 98,74 %), no fase contra fase.

**RED** (copia `git archive ba88ba2` + solo `tests/*` del Anexo C; `import app` → la copia): `30 failed, 843 passed`,
los mismos 30 `FAILED` que el handoff (27 que ya existían + los 3 `test_be19_*`). Igual al plan.

**Mutantes** (copias `git archive f0eeb44`, suite completa, `import app` → la copia): MC1 (`ServiceUpdate` con
`max_capacity` en la línea 133) → `7 failed, 866 passed`, los mismos 7 del handoff: muerto. MC2 (`app/main.py:49` con
`"max_capacity": "capacidad máxima"`) → `873 passed`: vivo, declarado por el plan (solo cambia un texto en español,
AGENTS §5).

**`max_capacity` tras C.** `git ls-files app | xargs grep -n max_capacity` → 0. Fuera de `docs/`: `README.md:210` y
`README.es.md:207` (fase D), `a0f621304d75` (1, histórica), `b19a1c0f3e21` (5), `tests/test_migration_party_size.py`
(8) y `tests/test_services.py` (8, líneas 1324-1367: comentario, docstrings y los payloads que envían la clave vieja a
propósito). `grep -rn "max_capacity" app tests alembic --include=*.py | wc -l` → 22, la cifra del comando 1 de la
Verificación final. En `docs/` quedan menciones históricas (ADR-0020 aceptado, bitácoras, planes de otros ítems).

**AGENTS.** Ninguna excepción, ruta, repositorio ni import de capa nuevos; DTO de salida siguen sobre `BaseModel` sin
heredar de los de entrada (A9). Tests nuevos: nombres y docstrings en inglés; aserciones sobre código HTTP, `raw_field`,
conjunto de claves, estado (`refresh` + valor, `_assert_nothing_persisted`, auditoría vacía) y el doble con
`assert_not_awaited()`; ninguna sobre texto en español. M1 de David registrado en `docs/bitacora/2026-12-03.md:155`
(precondición de C).

## Auditoría Fase D — 2026-12-03
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

**Árbol y commits.** `git status --short` limpio, antes y después de la compuerta. `2ce1e2b` (fase) y `def42df`
(progreso + handoff) sobre `7932225`. `git diff --stat 7932225 2ce1e2b` → `README.es.md | 2 +-` · `README.md | 2 +-`;
`git diff --stat 2ce1e2b def42df` → `handoff-Fase_D.md` y `progress.json`. Ningún archivo de otra fase.

**`progress.json`.** JSON válido (`json.load` sin error). `Fase_D`: `pending`/`null` → `completed`/`2ce1e2b` (real:
`git show --stat 2ce1e2b` → 2 archivos, 2 inserciones, 2 borrados). `current_target`: `Fase_D` → `Fase_E`.
`last_handoff` actualizado. `edit_rules` igual que en `7932225` (`git show def42df -- docs/deuda/BE-19/progress.json`
solo toca esas tres claves).

**Mensaje de commit.** Plan líneas 448-453 sin la sangría de dos espacios frente a `git log -1 --format=%B 2ce1e2b`
sin las líneas vacías finales: `diff` sin salida (idénticos). Sin `!`: la fase no cambia contrato (el cambio fue C).

**Diff = Anexo D.** Plan líneas 1383-1402 (la valla ```` ```diff ````) aplicadas con `git apply --check -v` y
`git apply` sobre `git archive 7932225 README.md README.es.md` en el scratchpad: los dos parches limpios; con los CR
que añade `git archive` (autocrlf) quitados, `cmp` contra `git show 2ce1e2b:<archivo>` → idénticos en los dos.
`"party_size": 15,` en `README.md:210` y `README.es.md:207`. `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf`
en los dos (0 líneas con CR antes y después); `git diff --check 7932225 2ce1e2b` sin salida.

**Comprobación del plan.** `grep -n "max_capacity" README.md README.es.md` → sin salida, exit 1 (0 líneas).
`grep -n -i "capacity\|capacidad\|party" README.md README.es.md` → solo las dos líneas de `party_size`.

**Compuerta del auditor** (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · exit 0:
`76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` · `Analyzed 57
files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1114 10 160 6
98.74%` · `873 passed, 30 warnings in 34.42s` · `Compuerta superada.` Sin bloqueo de Application Control (E0 punto 4
no aplica). Igual a lo que pegó el ejecutor, a la fase C y al criterio de aceptación (873 passed, sin cambios); frente a
la línea base de `verificacion.md` (866 · 98,74 % · 4 kept · ruff 0 · mypy 0), cobertura y contratos iguales.

**AGENTS.** La fase no toca ningún `.py`: sin capas, excepciones, rutas ni tests que revisar. No es la última fase
(quedan E, F y G): la "Verificación final" del plan no se ejecuta aquí.

## Auditoría Fase E — 2026-12-03
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

**Árbol y commits.** `git status --short` limpio, antes y después de la compuerta. `7af048a` (fase) y `3a3d1b1`
(progreso + handoff) sobre `cf139f8`. `git diff --name-only cf139f8 7af048a` → `tests/conftest.py`,
`tests/test_fixtures_contract.py` (los 2 del bloque "Fase E"); `git diff --name-only 7af048a 3a3d1b1` →
`handoff-Fase_E.md` y `progress.json`. Ningún archivo de otra fase; `app/` y los motores de los tests de migración sin
tocar (fuera de alcance).

**`progress.json`.** JSON válido (`json.load` sin error). `Fase_E`: `pending`/`null` → `completed`/`7af048a` (real:
`git show --stat 7af048a` → 2 archivos, 90 inserciones, 1 borrado). `current_target`: `Fase_E` → `Fase_F`.
`last_handoff` actualizado. `edit_rules` igual que en `cf139f8` (`git show 3a3d1b1 -- docs/deuda/BE-19/progress.json`
solo toca esas tres claves).

**Mensaje de commit.** Plan líneas 466-485 sin la sangría de dos espacios frente a `git log -1 --format=%B 7af048a`:
idénticos (única diferencia, la línea vacía final que añade `%B`). Sin `!`: solo cambia la suite, ningún contrato.

**Diff = Anexo E.** Plan líneas 1408-1530 (dentro de la valla ```` ```diff ```` de 1407/1531) aplicadas con
`git apply -v` sobre `git archive cf139f8` en el scratchpad: los dos parches limpios; `diff --strip-trailing-cr`
contra `git show 7af048a:<archivo>` → idénticos en los dos (los CR los añade `git archive`). `git ls-files --eol` →
`i/lf w/lf attr/text=auto eol=lf` en los dos; `git diff --check cf139f8 7af048a` sin salida. Cada punto de "Cambios
exactos" está: oyente `@event.listens_for(engine_test.sync_engine, "connect")` con `PRAGMA foreign_keys=ON`
(`tests/conftest.py:30-44`; `engine_test` en `:25`) y los cuatro tests `test_be19_*` en
`tests/test_fixtures_contract.py`.

**Ubicación de los helpers (lo que el handoff afirma).** Comprobado: `_package()` en
`tests/test_fixtures_contract.py:119` y `_image_count()` en `:126`, locales del módulo; `git grep -n -E "def
_package\b|def _image_count" 7af048a -- tests/conftest.py` → sin coincidencias (exit 1). `PERM` ya existía en `:22`.
El handoff acierta (a diferencia del doble de la fase C).

**Compuerta del auditor** (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · exit 0:
`76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` · `Analyzed 57
files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1114 10 160 6
98.74%` · `877 passed, 30 warnings in 33.74s` · `Compuerta superada.` Sin bloqueo de Application Control (E0 punto 4
no aplica). Igual a lo que pegó el ejecutor y al criterio de aceptación (877 passed, ≥ 98,74 %, mypy 71, 76 files,
4 kept); frente a la línea base de `verificacion.md` (866 · 98,74 % · 4 kept · ruff 0 · mypy 0), cobertura y
contratos iguales. Archivos tocados por separado: `ruff check` → `All checks passed!`; `ruff format --check` →
`2 files already formatted`; `mypy` → `Success: no issues found in 2 source files`.

**Aviso 5 (0 de 866 caen con el `PRAGMA`).** Se sostiene sobre el estado de la fase: los 873 tests previos a E pasan
todos con el `PRAGMA` activo (877 = 873 + los 4 nuevos); no cae ninguno.

**RED** (copia `git archive cf139f8` + solo el diff de `tests/test_fixtures_contract.py` del Anexo; `import app` → la
copia): `3 failed, 874 passed`, con `Failed: DID NOT RAISE <class 'sqlalchemy.exc.IntegrityError'>` (×2) y
`assert 1 == 0`; los tres `FAILED` son `test_be19_the_test_session_refuses_an_image_of_a_missing_package`,
`test_be19_an_app_session_refuses_an_image_of_a_missing_package` y
`test_be19_deleting_a_package_row_deletes_its_images_in_the_database`. Igual al plan y al handoff. El cuarto (camino
feliz) pasa en RED y en GREEN, como corresponde.

**Mutante ME1** (copia `git archive 7af048a`, borrada la línea `cursor.execute("PRAGMA foreign_keys=ON")`; `grep -c`
1 → 0; `import app` → la copia; suite completa): `3 failed, 874 passed`, los mismos tres tests. Muerto.

**Alcance del oyente.** `grep -rn "foreign_keys" --include=*.py` (sin `venv`) → solo `tests/conftest.py:31` y `:43`
(más `column.foreign_keys` de `test_models_schema.py:49`, que no es el `PRAGMA`): comando 11 de la Verificación final
en 1. Sonda en una copia de `7af048a` (test temporal fuera del repo): `PRAGMA foreign_keys` = 1 en `engine_test`, 0 en
un `create_engine("sqlite://")` nuevo y 0 en un `create_async_engine("sqlite+aiosqlite:///:memory:")` nuevo. El
oyente está atado a la instancia `engine_test.sync_engine`, no a la clase `Engine`: los motores propios de los tests de
migración siguen sin claves foráneas, como pide P6 y el Análisis, punto 5 (c).

**AGENTS.** Ninguna excepción, ruta, capa ni archivo de `app/`. Tests nuevos: sin mocks (no hay infraestructura
externa); usan los fixtures `db_session` y `client` de `conftest.py` y el override de `get_db` (sesión de la app ≠
sesión del test, ADR-0011), con `commit()` antes de leer; no construyen usuarios ni tokens; el paquete con el helper
local que el propio Anexo define (P9: fábricas de paquete locales a sus tests). Aserciones sobre el tipo de excepción
(`IntegrityError`) y el conteo de filas en la base; ninguna sobre texto en español (el `name` del paquete es dato de
entrada). Nombres, docstrings y comentarios en inglés; el oyente lleva docstring Google con `Args`. El reparto 1 feliz
+ 2 de fallo + 1 de borde es el que fija el Anexo E aprobado ("cuatro tests de contrato", P6). No es la última fase
(quedan F y G): la "Verificación final" del plan no se ejecuta aquí.

## Auditoría Fase F — 2026-12-03
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. (La migración nueva da los mismos 5 errores de `ruff` por ruta explícita que el opcional de la fase B;
`alembic/versions` está en `extend-exclude`, `pyproject.toml:61`, y con `--force-exclude` sale limpia. Ya registrado en
la fase B y en `(backlog AF-18)`; no se repite.) El paso M2 de David (PostgreSQL, después del commit) no es de la fase.

**Árbol y commits.** `git status --short` limpio, antes y después de la compuerta. `63badab` (fase) y `7049200`
(progreso + handoff) sobre `191014d`. `git diff --stat 191014d 63badab` → 5 archivos, `457 insertions(+), 6
deletions(-)`: la migración `b19b2d4e6a10`, `app/models/__init__.py`, `app/models/service.py`,
`tests/test_models_schema.py`, `tests/test_service_availability_schema.py` (los 5 del bloque "Fase F");
`git diff --name-only 63badab 7049200` → `handoff-Fase_F.md` y `progress.json`. Ningún archivo de otra fase.

**`progress.json`.** JSON válido (`json.load` sin error). `Fase_F`: `pending`/`null` → `completed`/`63badab` (real:
`git show --stat 63badab` → los 5 archivos). `current_target`: `Fase_F` → `Fase_G`. `last_handoff` actualizado.
`edit_rules` igual que en `191014d` (`git show 7049200 -- docs/deuda/BE-19/progress.json` solo toca esas tres claves).

**Mensaje de commit.** Plan líneas 507-530 sin la sangría de dos espacios frente a `git log -1 --format=%B 63badab`
sin la línea vacía final: `diff` sin salida (idénticos). Sin `!`: ninguna ruta ni DTO cambia (fuera de alcance, BE-73).

**Diff = Anexo F.** Plan líneas 1536-2077 (dentro de la valla ```` ```diff ```` de 1535/2078) aplicadas con
`git apply -v` sobre `git archive 191014d` en el scratchpad: los 5 parches limpios; `diff -r --strip-trailing-cr`
contra `git archive 63badab` → sin diferencias en todo el árbol. `git apply -R --check` del Anexo sobre el árbol de
trabajo → exit 0. `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los 5; `git diff --check 191014d
63badab` sin salida. Incluye el docstring de `upgrade()` con "(ADR-0026)" que fija E0, punto 2.

**SQL de PostgreSQL fuera de línea** (`DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x … alembic upgrade
b19a1c0f3e21:b19b2d4e6a10 --sql`, exit 0): `CREATE TYPE availability_mode AS ENUM ('always', 'date_ranges');` →
`ADD COLUMN availability_mode availability_mode DEFAULT 'date_ranges' NOT NULL;` → `ADD COLUMN min_lead_days INTEGER
DEFAULT '1' NOT NULL;` → `ADD CONSTRAINT ck_tourist_services_min_lead_days_at_least_one CHECK (min_lead_days >= 1);`
→ `UPDATE tourist_services SET availability_mode = 'always';` → `CREATE TABLE service_availability_windows (…
CONSTRAINT ck_service_availability_windows_end_not_before_start CHECK (end_date >= start_date), FOREIGN
KEY(service_id) REFERENCES tourist_services (id) ON DELETE CASCADE)`. Igual al Análisis, punto 4, y al handoff. El
`downgrade … --sql` termina en `DROP TYPE availability_mode;`. `alembic heads` → `b19b2d4e6a10 (head)`; una sola
migración desciende de `b19a1c0f3e21`.

**Paridad modelo ↔ migración (SQLite).** Base creada con los modelos de `191014d` y sellada en `b19a1c0f3e21`
(`alembic check` → `No new upgrade operations detected.`); con el código de `63badab`: `check` → `FAILED: Target
database is not up to date.`; `upgrade head` → `Running upgrade b19a1c0f3e21 -> b19b2d4e6a10`; `current` →
`b19b2d4e6a10 (head)`; `check` → `No new upgrade operations detected.`; `downgrade b19a1c0f3e21` → `Running
downgrade …`.

**Compuerta del auditor** (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · exit 0:
`77 files already formatted` · `All checks passed!` · `Success: no issues found in 72 source files` · `Analyzed 57
files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1127 10 160 6
98.76%` · `893 passed, 30 warnings in 38.92s` · `Compuerta superada.` Sin bloqueo de Application Control ni en mypy
ni en import-linter (E0 punto 4 y la decisión del 3 dic sobre mypy no aplican). Igual a lo que pegó el ejecutor y al
criterio de aceptación (893 passed, ≥ 98,74 % (98,76 %), mypy 72, 77 files, 4 kept); frente a la línea base de
`verificacion.md` (866 · 98,74 % · 4 kept · ruff 0 · mypy 0), cobertura sube y contratos iguales. Archivos tocados
por separado: `ruff check --force-exclude` → `All checks passed!`; `ruff format --check --force-exclude` → `4 files
already formatted` (la migración, excluida); `mypy` de los 5 → `Success: no issues found in 5 source files`.

**RED** (copia `git archive 191014d` + solo el diff de tests del Anexo; `import app` → la copia;
`pytest -q --continue-on-collection-errors`): `5 failed, 874 passed, 30 warnings, 1 error`; los 5 `FAILED` de
`test_models_schema.py` (tablas, columnas de `service_availability_windows` y de `tourist_services`, enums, CHECK) y
`ERROR tests/test_service_availability_schema.py` por `ImportError: cannot import name 'AvailabilityMode'`. Igual al
plan y al handoff.

**Mutantes re-medidos** (una copia `git archive 63badab` por mutante, reemplazo exacto con ancla única, `import app`
→ la copia, suite completa): MF1 (sin el `UPDATE`) `3 failed, 890 passed`; MF2 (`server_default='always'` y
`alter_column(… server_default='date_ranges')` en el mismo `batch_alter_table`, sin `UPDATE`) `3 failed, 890
passed`; MF5 (sin la `CHECK` en la migración) `3 failed, 890 passed`; MF9 (sin `AVAILABILITY_MODE.create`) `1
failed, 892 passed`. Los tests que caen son los que nombra el plan (Análisis, punto 7) en los cuatro. MF3, MF4, MF6,
MF7 y MF8 no se re-midieron; los da el handoff con los conteos del plan.

**Alcance.** `grep -rnE "availability_mode|min_lead_days|AvailabilityWindow|AvailabilityMode"` en `app/schemas`,
`app/services`, `app/repositories`, `app/api`, `app/core`, `app/cli` y `app/main.py` → 0 líneas: ningún DTO ni ruta
los conoce (BE-73). Sin relación ORM a las franjas (`relationship` solo en `images`/`service`). `app.models.__all__`
→ `['AuditLog', 'ServiceAvailabilityWindow', 'ServiceImage', 'TouristService', 'User']`. `noqa: UP042` en `app` → 5
(4 → 5; 6 tras G, R3).

**AGENTS.** Invariantes en la base (ADR-0002): `CHECK` de `min_lead_days`, `CHECK` de las franjas y `ON DELETE
CASCADE`, en modelo y migración, congelados por `test_models_schema.py`. Modelos en estilo 2.0: nulabilidad solo por
anotación (ningún `nullable=` en `app/models/service.py`), `Enum` con `name=`, sin tipo SQL donde el tipo Python lo
determina (ADR-0010 punto 4; P9). Modelo nuevo exportado en `__all__` (`test_models_registry.py` en verde). Sin
excepciones, rutas ni capas nuevas. Tests: sin mocks (no hay infraestructura externa), sin usuarios ni tokens,
fábricas de paquete locales (P9); aserciones sobre `IntegrityError`, valores, conteos y líneas del SQL generado;
ninguna sobre texto en español. No es la última fase (queda G): la "Verificación final" del plan no se ejecuta aquí.

## Auditoría Fase G — 2026-12-03
**Veredicto Fase G: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase G — El comando 13 de la Verificación final da 22 archivos y el plan espera 23: la cifra del plan está
mal sumada, no falta ni sobra ningún archivo. El comentario del comando dice "los 20 del diff entre copias" más tres de
`docs/adr` (E0 punto 2, E1 punto 1), pero los Anexos B–G nombran 19 archivos distintos — evidencia: `sed -n
'870,2626p' docs/deuda/BE-19/plan.md | grep -o "^diff --git a/[^ ]*" | sort -u | wc -l` → `19`; `git diff --name-only
01f8ca6 HEAD -- app alembic tests README.md README.es.md docs/adr` → `22` = esos 19 + `docs/adr/0002`, `0009` y `0026`;
`git log --oneline 01f8ca6..HEAD -- app alembic tests README.md README.es.md docs/adr` → solo los seis commits de fase
(`2e9eb0f`, `f0eeb44`, `2ce1e2b`, `7af048a`, `63badab`, `4b6caba`), `1478ef8` (fase A) y `dc40043` (E1). El ejecutor
lo declaró como desviación en `handoff-Fase_G.md:264-279` y no tocó nada. Destino: anotarlo al cerrar el ítem
(bitácora o cierre); `plan.md` no se edita.

Nota, sin hallazgo: la migración `b19c3f5a7b32` da 5 errores de `ruff` por ruta explícita (UP035, I001, 3 × UP007) y
con `--force-exclude` sale limpia; es el opcional de la fase B, ya en `(backlog AF-18)`, y no se repite. Los pasos M3 y
M4 de David (PostgreSQL, después del commit de G y antes del PR) no son de la fase.

**Árbol y commits.** `git status --short` limpio antes y después de todo lo que corrió el auditor. `4b6caba` (fase) y
`0242c64` (progreso + handoff) sobre `b0295c1`. `git show --stat 4b6caba` → 5 archivos, `470 insertions(+), 1
deletion(-)`: `alembic/versions/b19c3f5a7b32_reservations.py`, `app/models/__init__.py`, `app/models/reservation.py`,
`tests/test_models_schema.py`, `tests/test_reservations_schema.py` (los 5 del bloque "Fase G"); `git show --stat
0242c64` → `handoff-Fase_G.md` y `progress.json`. Ningún archivo de otra fase.

**Precondición M2.** `docs/bitacora/2026-12-03.md:236-285` (commiteada en `b0295c1`, antes de la fase): los pasos 1–5,
7 y 8 coinciden con `plan.md:611-622`, incluidos los dos en negrita (`always | 1 | 6` y `76 | date_ranges | 1`), el
`ERROR` de `ck_tourist_services_min_lead_days_at_least_one` y `No new upgrade operations detected.`. El paso 6 dio cinco
filas y no tres; la consulta de las 14:20 (`conrelid::regclass`, `contypid::regtype`) mide que las dos de más son
dominios de `information_schema` (`cardinal_number`, `yes_or_no`) sin tabla, y las tres `CHECK` del proyecto están cada
una en su tabla con la condición esperada. El "3 filas" del plan contaba solo las de tablas. **Se cumple.**

**`progress.json`.** JSON válido. `git diff b0295c1 0242c64 -- docs/deuda/BE-19/progress.json`: `Fase_G`
`pending`/`null` → `completed`/`4b6caba` (hash real, ver arriba); `current_target` `Fase_G` → `null` (última fase);
`last_handoff` actualizado; `edit_rules` y las fases A–F sin cambios.

**Mensaje de commit.** `plan.md:551-574` sin la sangría de dos espacios frente a `git log -1 --format=%B 4b6caba` sin
las líneas vacías finales: `diff` sin salida (idénticos), con la línea `Co-Authored-By`.

**Diff = Anexo G.** `plan.md:2083-2624` (dentro de la valla ```` ```diff ```` de 2082/2625) aplicado con `git apply -v`
sobre `git archive b0295c1`: los 5 parches limpios; `diff -rq --strip-trailing-cr` contra `git archive 4b6caba` → sin
diferencias en todo el árbol (exit 0). `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los 5; `git diff
--check b0295c1 4b6caba` sin salida. Cubre cada punto de "Cambios exactos": `ReservationStatus` y `Reservation`, índice
con la constante `_HOLDS_ITS_DATE` en `postgresql_where` y `sqlite_where`, claves `RESTRICT`, `Reservation` en
`__all__`, `FrozenColumn.onupdate` y el DDL del índice congelado en `[postgresql]` y `[sqlite]`.

**Compuerta del auditor** (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · exit 0:
`79 files already formatted` · `All checks passed!` · `Success: no issues found in 74 source files` · `Analyzed 58
files, 158 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1154 10 160 6
98.78%` · `912 passed, 30 warnings in 39.27s` · `Compuerta superada.` Sin bloqueo de Application Control ni en mypy ni
en import-linter (E0 punto 4 y la decisión de David del 3 dic sobre mypy no aplican; no hubo reintento). Igual a lo que
pegó el ejecutor y al criterio de aceptación (912 passed, ≥ 98,74 % (98,78 %), mypy 74, 79 files, 4 kept); frente a la
línea base de `verificacion.md` (866 · 98,74 % · 4 kept · ruff 0 en 75 · mypy 0 en 70), cobertura sube, contratos
iguales, ruff y mypy en 0. Archivos tocados por separado: `ruff check --force-exclude` de los 5 → `All checks passed!`;
`ruff format --check --force-exclude` → `4 files already formatted` (la migración, excluida); `mypy` de los 5 →
`Success: no issues found in 5 source files`.

**RED** (copia `git archive b0295c1` + solo el diff de tests del Anexo; `import app` → la copia; `pytest -q
--continue-on-collection-errors`): `5 failed, 891 passed, 30 warnings, 1 error`; los 5 `FAILED` de
`test_models_schema.py` (tablas, columnas de `reservations`, enums, DDL del índice `[postgresql]` y `[sqlite]`) y
`ERROR tests/test_reservations_schema.py`. Igual al plan y al handoff.

**Mutantes re-medidos** (una copia `git archive 4b6caba` por mutante, reemplazo exacto con ancla única, `import app` →
la copia, suite completa): MG1 (modelo sin `sqlite_where`) `3 failed, 909 passed` (`[sqlite]` del DDL y
`test_a_cancelled_or_expired_reservation_frees_its_date[cancelled]`/`[expired]`); MG4 (migración sin `sqlite_where`)
`1 failed, 911 passed` (`test_migration_creates_the_table_with_its_partial_index`); MG6 (`user_id` sin `ondelete` en
el modelo) `1 failed, 911 passed` (`test_table_columns_match_the_frozen_schema[reservations]`); MG8 (`downgrade` sin
`RESERVATION_STATUS.drop`) `1 failed, 911 passed` (`test_postgresql_downgrade_drops_the_status_type`). Los mismos que
el plan (Análisis, punto 7). MG2, MG3, MG5, MG7, MG9, ME1G y MREG no se re-midieron; los da el handoff con los conteos
del plan.

**SQL de PostgreSQL fuera de línea** (`DATABASE_URL=postgresql+asyncpg://x:x@localhost:1/x … alembic upgrade
a64d0c2e7f15:head --sql`, exit 0): `RENAME max_capacity TO party_size;` → las líneas de F → `CREATE TYPE
reservation_status AS ENUM ('pending', 'confirmed', 'cancelled', 'expired');` → `CREATE TABLE reservations (…` con
`FOREIGN KEY(service_id) … ON DELETE RESTRICT` y `FOREIGN KEY(user_id) … ON DELETE RESTRICT` → `CREATE INDEX
ix_reservations_id` → `CREATE UNIQUE INDEX uq_reservation_active_service_date ON reservations (service_id,
reservation_date) WHERE status IN ('pending', 'confirmed');`. `downgrade head:a64d0c2e7f15 --sql` (exit 0): `DROP INDEX
uq_reservation_active_service_date;` · `DROP INDEX ix_reservations_id;` · `DROP TABLE reservations;` · `DROP TYPE
reservation_status;` (uno solo) · … · `DROP TYPE availability_mode;` · `RENAME party_size TO max_capacity;`. Igual al
Análisis, punto 4, y al handoff.

**Paridad modelo ↔ migración (SQLite).** Base creada con los modelos de `01f8ca6` y sellada en `a64d0c2e7f15`; con el
código de `4b6caba`: `check` → `FAILED: Target database is not up to date.`; `upgrade head` → tres `Running upgrade …`
(B, F, G); `current` → `b19c3f5a7b32 (head)`; `check` → `No new upgrade operations detected.`; `downgrade
a64d0c2e7f15` → tres `Running downgrade …`; `upgrade head` otra vez → 3, y `check` → `No new upgrade operations
detected.`. Igual a la fila de paridad de la tabla de mediciones del plan.

**Verificación final** (última fase; Git Bash, desde la raíz, sobre `0242c64`; esperado → medido):
1. `max_capacity` en `app tests alembic` → 22 → `22`; en `app` → 0 → `0`; en los README → 0 → `0`.
2. `postgresql_where|sqlite_where` → 4 → `4`.
3. `commit()` en `app/repositories` → 6 → `6`.
4. `_DOMAIN_ERROR_STATUS\|HTTP_409` en `app/main.py` → 3 (107, 121, 153) → `3` (`107:`, `121:`, `153:`); clases en
   `app/core/exceptions.py` → 11 → `11`.
5. `include_router` → 3 → `3`.
6. Lo nuevo en schemas/services/repositories/api/core → 0 → `0`.
7. `party_size` en `app` → 7 → `7` (main.py 1, reservation.py 1, models/service.py 1, schemas 4).
8. `app.models.__all__` → los seis → `['AuditLog', 'Reservation', 'ServiceAvailabilityWindow', 'ServiceImage',
   'TouristService', 'User']`.
9. `alembic heads` → `b19c3f5a7b32 (head)` → igual; descendientes de `a64d0c2e7f15` → 1 → `1`.
10. `git diff 01f8ca6 HEAD -- alembic/versions/a0f621304d75_init_esquema_inicial_limpio.py` → sin salida → sin salida
    (exit 0).
11. `PRAGMA foreign_keys` → 1 → `1` (`tests/conftest.py:43`).
12. `noqa: UP042` en `app` → 6 → `6`.
13. Alcance → 23 → **`22`** (opcional de arriba).
14. Compuerta → exit 0; 912 passed; ≥ 98,74 %; ruff 0 en 79; mypy 0 en 74; 4 kept → la compuerta del auditor de
    arriba, exit 0, cifra por cifra.
Los pasos M0–M2 de David están en la bitácora; M3 y M4 son posteriores al commit de la fase y no se auditan aquí.

**AGENTS.** Invariante de ADR-0002 en la base: índice único parcial con la misma condición en los dos dialectos y
claves `ON DELETE RESTRICT`, en modelo y migración, congelados por `test_models_schema.py` y comprobados en el SQL
de PostgreSQL. Modelo en estilo 2.0: ningún `nullable=` en `app/models/reservation.py`, `Enum` con
`name="reservation_status"`, `Numeric(10, 2)` y `DateTime(timezone=True)` explícitos, `date`/`int` sin tipo SQL (ADR-0010
punto 4; P9 aprobada); `Reservation` en `__all__` (`test_models_registry.py` en verde). Sin excepciones, rutas, DTO,
servicios ni capas nuevas (comandos 4, 5 y 6). Tests: sin mocks (no hay infraestructura externa), usuarios con
`persist_user`/`make_user`, fábricas de paquete y reserva locales (P9); aserciones sobre `IntegrityError`, conteos,
estado, DDL y SQL generado; ninguna sobre texto en español; nombres, docstrings y comentarios en inglés.
