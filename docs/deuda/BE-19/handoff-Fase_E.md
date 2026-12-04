# Handoff BE-19 · Fase E

Commit: `7af048a` `test(fixtures): enforce foreign keys on the suite's SQLite engine` (mensaje exacto del bloque
"Fase E" del plan: `sed -n '466,485p' plan.md | sed 's/^  //'` pasado a `git commit -F`; `git log -1 --format=%B
7af048a | sed '$d' | diff - msgE.txt` → sin salida, exit 0).

Plan de registro: encabezado de `plan.md` ("aprobado por David el 1 dic 2026, 15:12, con E0 y E1") y "Enmiendas
aprobadas" (E0, E1; ninguna cambia la fase E; E0 punto 1 aprueba P6, que es esta fase). La fase E no tiene paso previo
de David.

## Ritual de arranque
- `git status --short`: limpio. HEAD `cf139f8` en `item/be-19`. `current_target` = `Fase_E`. `gaps.md`: fases A a D
  en PASS, 0 bloqueantes.
- `git fetch origin`: correcto. `Base develop` de `verificacion.md` = `aa60d86`; `git rev-parse --short origin/develop`
  = `aa60d86`; `git rev-parse --short $(git merge-base HEAD origin/develop)` = `aa60d86`. Línea base vigente.
- Compuerta completa antes de tocar nada, **exit 0** a la primera (sin bloqueo de Application Control; E0 punto 4 no
  aplica): `76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` ·
  `Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` ·
  `TOTAL 1114 10 160 6 98.74%` · `873 passed, 30 warnings in 35.48s` · `Compuerta superada.` Igual que la salida de
  la fase D; no peor que la verificación (866 passed, 98,74 %, 4 kept).

## Cómo se aplicó el Anexo E
- Las líneas 1408–1439 de `plan.md` (diff de `tests/conftest.py`) y 1440–1530 (diff de
  `tests/test_fixtures_contract.py`), dentro de la valla ```` ```diff ```` de las líneas 1407 y 1531, a dos archivos
  del scratchpad. `git apply --check -v` de los dos: limpio. Nada se escribió con Edit/Write.
- RED: `git apply -v` solo del diff de `tests/test_fixtures_contract.py` (`Applied patch ... cleanly.`).
- GREEN: `git apply -v` del diff de `tests/conftest.py` (`Applied patch tests/conftest.py cleanly.`).
- Igualdad con el Anexo: `git apply -R --check -v` de los dos diffs sobre el árbol commiteado → exit 0.
- Finales de línea: `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los dos archivos.
  `git diff --check HEAD~1 HEAD`: sin salida, exit 0.

## Tests
RED (`./venv/Scripts/python.exe -m pytest -q`, con solo el diff de `tests/test_fixtures_contract.py`):
```
E       Failed: DID NOT RAISE <class 'sqlalchemy.exc.IntegrityError'>
E       Failed: DID NOT RAISE <class 'sqlalchemy.exc.IntegrityError'>
E       assert 1 == 0
FAILED tests/test_fixtures_contract.py::test_be19_the_test_session_refuses_an_image_of_a_missing_package
FAILED tests/test_fixtures_contract.py::test_be19_an_app_session_refuses_an_image_of_a_missing_package
FAILED tests/test_fixtures_contract.py::test_be19_deleting_a_package_row_deletes_its_images_in_the_database
3 failed, 874 passed, 30 warnings in 36.96s
```
Coincide con lo esperado por el plan (`3 failed, 874 passed`). El cuarto test,
`test_be19_an_image_of_a_stored_package_is_accepted`, es el camino feliz y pasa en RED y en GREEN.

Mutante ME1 (copia nueva fuera del árbol, `scratchpad/be19-E-ME1`: `git archive HEAD` + los dos archivos de la fase,
y borrada la línea `cursor.execute("PRAGMA foreign_keys=ON")` de `tests/conftest.py`; `import app` →
`…\scratchpad\be19-E-ME1\app\__init__.py`; `pytest -q` con cwd = la copia):
```
FAILED tests/test_fixtures_contract.py::test_be19_the_test_session_refuses_an_image_of_a_missing_package
FAILED tests/test_fixtures_contract.py::test_be19_an_app_session_refuses_an_image_of_a_missing_package
FAILED tests/test_fixtures_contract.py::test_be19_deleting_a_package_row_deletes_its_images_in_the_database
3 failed, 874 passed, 30 warnings in 35.49s
```
**Muerto**, con los tres tests que nombra el plan (Análisis, punto 7).

Dónde vive cada cosa (comprobado con grep sobre el commit): el oyente `enforce_foreign_keys` está en
`tests/conftest.py:30-44`, decorado con `@event.listens_for(engine_test.sync_engine, "connect")`, y `engine_test` en
`tests/conftest.py:25`; los helpers `_package()` (`:119`) y `_image_count()` (`:126`) son locales de
`tests/test_fixtures_contract.py`, no fábricas de `conftest.py` (P9), y `PERM` ya existía en ese archivo (`:22`). Los
motores propios de los tests de migración (`create_engine("sqlite://")` en `test_email_case.py`,
`test_migration_email_verified_at.py`, `test_migration_party_size.py`, `test_migration_verification_sent_at.py`) y los
de `test_bootstrap_superadmin_command.py` (`create_async_engine(url)`) no se tocan: fuera de alcance (P6).

`test-sanitizer` como checklist: sin mocks (no hay infraestructura externa); el helper de paquete es local, como
aprueba P9; nombres y docstrings en inglés; ninguna aserción sobre texto en español (el `name` del paquete es dato de
entrada); aserciones sobre excepción y conteo de filas. Nada que reescribir.

## Diff del commit (`git show --stat 7af048a`)
```
 tests/conftest.py               | 19 +++++++++++
 tests/test_fixtures_contract.py | 72 ++++++++++++++++++++++++++++++++++++++++-
 2 files changed, 90 insertions(+), 1 deletion(-)
```
La única línea borrada es el import `from sqlalchemy import func, select`, que pasa a `delete, func, select`.

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, exit 0)
```
76 files already formatted
All checks passed!
Success: no issues found in 71 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1114     10    160      6  98.74%
877 passed, 30 warnings in 34.92s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Archivos tocados, por separado: `python -m ruff check` → `All checks passed!`; `python -m ruff format --check` →
`2 files already formatted`; `python -m mypy tests/conftest.py tests/test_fixtures_contract.py` → `Success: no issues
found in 2 source files`.

Criterio de aceptación del plan (compuerta en 0 con `877 passed`, ≥ 98,74 %; ME1 muerto): cumplido. Ratchet:
cobertura 98,74 % = línea base; 4 kept = línea base; ruff 0 y mypy 0 errores. Coincide con lo medido por el plan
(E GREEN: `76 files` · mypy 71 · `4 kept` · `877 passed, 30 warnings` · `98.74%`) y por la sesión Mentor (E0 punto 6).

## Residuales y dudas
- Ninguno. Sin desviaciones respecto al plan.
- La copia `scratchpad/be19-E-ME1` queda en el scratchpad de la sesión (`rm -rf` denegado); no está en el árbol.
