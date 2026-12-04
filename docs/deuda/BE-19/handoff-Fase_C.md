# Handoff BE-19 · Fase C

Commit: `f0eeb44` `feat(services)!: call the package group size party_size in the API` (mensaje exacto del bloque
"Fase C" del plan: `sed -n '411,436p' plan.md | sed 's/^  //'` pasado a `git commit -F`; `git log -1 --format=%B
f0eeb44 | sed '$d' | diff - msgC.txt` → sin salida). Lleva `!` y el pie `BREAKING CHANGE`.

Plan de registro: encabezado de `plan.md` ("aprobado por David el 1 dic 2026, 15:12, con E0 y E1") y "Enmiendas
aprobadas" (E0, E1; ninguna cambia la fase C). Precondición M1 de David: registrada en `docs/bitacora/2026-12-03.md`,
sección "M1 de David" (seis filas iguales a M0 bajo `party_size`, `alembic check` → `No new upgrade operations
detected.`, `alembic current` → `b19a1c0f3e21 (head)`).

## Ritual de arranque
- `git status --short`: limpio. HEAD `ba88ba2` en `item/be-19`. `current_target` = `Fase_C`. `gaps.md`: fases A y B
  en PASS, 0 bloqueantes.
- `git fetch origin`: correcto. `Base develop` de `verificacion.md` = `aa60d86`; `git rev-parse --short origin/develop`
  = `aa60d86`; `git rev-parse --short $(git merge-base HEAD origin/develop)` = `aa60d86`. Línea base vigente.
- Compuerta completa antes de tocar nada, **exit 0** a la primera (sin bloqueo de Application Control):
  `76 files already formatted` · `All checks passed!` · `Success: no issues found in 71 source files` ·
  `Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` ·
  `TOTAL 1115 10 160 6 98.75%` · `870 passed, 29 warnings in 37.88s` · `Compuerta superada.` Igual que la salida
  de la fase B.

## Cómo se aplicó el Anexo C
- `sed -n '1100,1377p' docs/deuda/BE-19/plan.md` (el contenido de la valla ```` ```diff ```` de las líneas 1099 y 1378)
  a un archivo del scratchpad; `git apply --check -v` en verde para los 5 archivos.
- RED: `git apply --include='tests/*'`. GREEN: `git apply --exclude='tests/*'`. Nada se escribió con Edit/Write: el
  hook de formato no intervino; el `parametrize` de `tests/test_services.py:796-798` ya viene en una línea en el Anexo.
- Igualdad con el Anexo: `git apply -R --check anexoC.diff` sobre el árbol commiteado → en verde (el commit es
  exactamente el Anexo; `git diff HEAD~1` lo muestra con otro reparto de líneas de contexto en tres bloques donde la
  línea `await db_session.refresh(package)` no cambia).
- Finales de línea: `git ls-files --eol` → `i/lf w/lf attr/text=auto eol=lf` en los 5 archivos. `git diff --check`:
  sin salida.

## RED (solo tests, `./venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`)
```
FAILED tests/test_audit.py::test_audit_trail_creation_and_retrieval - assert ...
FAILED tests/test_services.py::test_update_package_details - KeyError: 'party...
FAILED tests/test_services.py::test_create_package_rejects_foreign_url - asse...
FAILED tests/test_services.py::test_create_package_rejects_permanent_url - as...
FAILED tests/test_services.py::test_create_package_missing_temporal_blob_returns_400
FAILED tests/test_services.py::test_create_package_promotion_outage_returns_503
FAILED tests/test_services.py::test_create_package_promotes_temporal_url - as...
FAILED tests/test_services.py::test_create_package_validates_all_urls_before_promoting
FAILED tests/test_services.py::test_public_catalog_returns_stored_package_verbatim[short_name]
FAILED tests/test_services.py::test_public_catalog_returns_stored_package_verbatim[long_name]
FAILED tests/test_services.py::test_public_catalog_returns_stored_package_verbatim[price_below_floor]
FAILED tests/test_services.py::test_public_catalog_returns_stored_package_verbatim[capacity_over_cap]
FAILED tests/test_services.py::test_public_catalog_returns_stored_package_verbatim[long_description]
FAILED tests/test_services.py::test_public_catalog_returns_stored_package_verbatim[mixed_case_name]
FAILED tests/test_services.py::test_inactive_column_returns_off_rule_package
FAILED tests/test_services.py::test_deleted_column_returns_off_rule_package
FAILED tests/test_services.py::test_update_on_off_rule_package_returns_200_with_persisted_change
FAILED tests/test_services.py::test_create_still_rejects_short_name - Asserti...
FAILED tests/test_services.py::test_update_still_rejects_capacity_over_limit
FAILED tests/test_services.py::test_create_still_title_cases_name - assert 42...
FAILED tests/test_services.py::test_be37_null_on_not_null_package_field_returns_422_without_side_effects[party_size]
FAILED tests/test_services.py::test_be38_partial_package_change_audits_only_the_changed_field
FAILED tests/test_services.py::test_be38_create_answers_the_price_with_two_decimals[integer]
FAILED tests/test_services.py::test_be38_create_answers_the_price_with_two_decimals[one-decimal]
FAILED tests/test_services.py::test_be38_create_answers_the_price_with_two_decimals[two-decimals]
FAILED tests/test_services.py::test_be38_schema_keeps_rejecting_a_third_decimal
FAILED tests/test_services.py::test_be61_create_audits_every_promoted_url_in_order
FAILED tests/test_services.py::test_be19_create_with_the_old_key_is_422_and_stores_nothing
FAILED tests/test_services.py::test_be19_update_with_only_the_old_key_changes_nothing
FAILED tests/test_services.py::test_be19_every_package_schema_publishes_party_size_only
30 failed, 843 passed, 39 warnings in 37.52s
```
Coincide con la tabla de mediciones del plan (`30 failed, 843 passed`: 26 de `test_services.py` y 1 de
`test_audit.py` que ya existían, más los 3 `test_be19_*`).

## Archivos tocados (`git show --stat f0eeb44`)
```
 app/main.py            |  2 +-
 app/models/service.py  |  5 +--
 app/schemas/service.py |  8 ++---
 tests/test_audit.py    |  2 +-
 tests/test_services.py | 97 ++++++++++++++++++++++++++++++++++++--------------
 5 files changed, 78 insertions(+), 36 deletions(-)
```

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, completa, sin `--soft`) · exit 0
```
76 files already formatted
All checks passed!
Success: no issues found in 71 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1114     10    160      6  98.74%
Required test coverage of 92.0% reached. Total coverage: 98.74%
873 passed, 30 warnings in 35.46s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Ratchet: 870 → 873 passed, 0 failed; cobertura 98,75 % → 98,74 % (≥ 98,74 %, la línea base de la verificación y el
valor medido por el plan para C; baja una sentencia del total, 1115 → 1114, por el sinónimo que se va); `4 kept` →
`4 kept`; ruff 0 en 76; mypy 0 en 71. Avisos 29 → 30: el nuevo es el `StarletteDeprecationWarning` de
`HTTP_422_UNPROCESSABLE_ENTITY` (backlog S5), previsto por el plan. E0 punto 4 no aplicó (import-linter evaluó contratos).

Archivos tocados, uno a uno: `python -m ruff check <los 5>` → `All checks passed!`; `ruff format --check <los 5>` →
`5 files already formatted`; `python -m mypy <los 5>` → `Success: no issues found in 5 source files`.

## `grep -rn "max_capacity" app`
Primera corrida (antes de la compuerta): solo tres `binary file matches` en `__pycache__/*.pyc` compilados antes del
cambio; ninguna línea de código. Tras la compuerta (que recompiló): `grep -rn "max_capacity" app` → sin salida, exit 1;
`grep -rnI` → 0 líneas; `git ls-files app | xargs grep -n max_capacity` → 0. `party_size` en `app`: `main.py:49`,
`models/service.py:42`, `schemas/service.py:42, 89, 106, 133`.

## Mutantes (copias `git archive HEAD` + Anexo C con `git apply` en el scratchpad; el árbol de trabajo no se tocó)
Comprobado en cada copia: `import app; app.__file__` → `…\scratchpad\be19C-mc1\app\__init__.py` (y `be19C-mc2`).
Suite completa `pytest -q -p no:cacheprovider` con cwd = la copia.

| Mutante | Cambio | Resultado | Veredicto |
|---|---|---|---|
| MC1 | `ServiceUpdate` conserva `max_capacity` (línea 133 sin renombrar) | `7 failed, 866 passed`: `test_update_package_details` (`assert 15 == 25`), `test_update_on_off_rule_package_returns_200_with_persisted_change`, `test_update_still_rejects_capacity_over_limit`, `test_be37_null_on_not_null_package_field_returns_422_without_side_effects[party_size]`, `test_be38_partial_package_change_audits_only_the_changed_field`, `test_be19_update_with_only_the_old_key_changes_nothing`, `test_be19_every_package_schema_publishes_party_size_only` | muerto (igual que el plan) |
| MC2 | el handler del 422 (`app/main.py:49`) sigue con `"max_capacity": "capacidad máxima"` | `873 passed, 30 warnings` | **vivo, declarado** (igual que el plan): solo cambia el texto en español de la etiqueta del campo, y AGENTS §5 prohíbe afirmar sobre texto humano en español. `raw_field` sí se afirma (`["party_size"]`) y no depende de esa tabla |

## test-sanitizer (solo checklist)
Los tres tests nuevos y los 27 editados son los del plan aprobado; no se reescribió ninguno. Nombres en inglés; usuarios
y cabeceras con `admin_headers`, paquetes con `_persist_package`/`_create_payload` (fábricas del módulo); el doble de
almacenamiento es el `storage_double` de `conftest.py` y se afirma con `assert_not_awaited()`; aserciones sobre código
HTTP, estructura (`raw_field`, `DETAIL_RESPONSE_KEYS`, OpenAPI), estado (`refresh` + valor; `_assert_nothing_persisted`;
auditoría vacía), ninguna sobre texto en español.

## Residuales
1. Fuera de alcance, sin tocar: el cliente Flutter `(backlog FE-21)`, los README (fase D), la versión (ADR-0025), las
   filas viejas de `audit_logs` con `max_capacity` (P7).
2. `max_capacity` sigue fuera de `app/` donde el plan lo prevé: la migración histórica, la del renombrado y su test, y
   los tests de C que envían la clave vieja a propósito; los README hasta la fase D.

## Dudas
Ninguna. Sin desviaciones respecto al plan.
