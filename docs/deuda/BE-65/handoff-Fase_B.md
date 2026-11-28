# Handoff — BE-65 · Fase B (rutas de paquetes)

- **Commit de la fase:** `14dfe06`, `refactor(services): build the package answers in the router, with schemas`
  (mensaje exacto del plan, fase B, más la línea `Co-Authored-By` de la convención de la rama).
- **Rama:** `item/be-65`. HEAD al arrancar: `fd210fe` (auditoría PASS de la fase A; árbol limpio). **Base develop:**
  `0911898` (`git fetch origin` correcto; `git rev-parse --short origin/develop` y
  `git rev-parse --short $(git merge-base HEAD origin/develop)` dan `0911898`, igual a `verificacion.md`).
- **Compuerta:** `./venv/Scripts/python.exe scripts/check.py`, sin `--soft`. Windows no bloqueó `_rustgrimp`
  (import-linter evaluó `Contracts: 4 kept, 0 broken.`), así que E0, punto 4, no aplicó.

## Archivos tocados
El Anexo B del plan (líneas 477-833 de `plan.md`), extraído con `sed` a un archivo del scratchpad y aplicado con
`git apply`, sin reescribirlo: `git apply --check` limpio; primero `--include='tests/*'` (RED) y luego
`--exclude='tests/*'` (GREEN), como manda la fase. Los cuatro archivos quedan en UTF-8 con LF.

- `app/schemas/service.py`: `ServiceMessageResponse(MessageResponse)` con `UID: int`.
- `app/services/tourist_services_service.py`: `toggle_package_status`, `soft_delete_package` y `recover_package`
  `-> None`, sin `estado`, sin `return {…}` y sin `Returns:`; la auditoría no se mueve.
- `app/api/routers/service.py`: imports de `MessageResponse` y `ServiceMessageResponse`; las cuatro constantes
  `PACKAGE_*_MESSAGE`; en los cuatro handlers `response_model`, retorno anotado y el cuerpo armado.
- `tests/test_services.py`: import `service_router` y los cinco tests `test_be65_*` (11 casos).

## Diff (`git show --stat 14dfe06`)
```
 app/api/routers/service.py               |  45 +++++++++-----
 app/schemas/service.py                   |  15 +++++
 app/services/tourist_services_service.py |  30 +---------
 tests/test_services.py                   | 100 +++++++++++++++++++++++++++++++
 4 files changed, 147 insertions(+), 43 deletions(-)
```

## RED (solo los tests aplicados, `pytest -q`)
`11 failed, 845 passed, 29 warnings in 30.74s`, igual al plan. Motivos (`pytest -k be65`, líneas `E`):

```
      2 E       AttributeError: module 'app.api.routers.service' has no attribute 'PACKAGE_ACTIVATED_MESSAGE'
      2 E       AttributeError: module 'app.api.routers.service' has no attribute 'PACKAGE_DEACTIVATED_MESSAGE'
      1 E       AttributeError: module 'app.api.routers.service' has no attribute 'PACKAGE_DELETED_MESSAGE'
      1 E       AttributeError: module 'app.api.routers.service' has no attribute 'PACKAGE_RECOVERED_MESSAGE'
      1 E       KeyError: 'ServiceMessageResponse'
```
y en los cuatro casos de `test_be65_package_route_declares_its_response_schema`:
`E       AssertionError: assert {} == {'$ref': '#/c...sageResponse'}`. Es decir, 6 `AttributeError`, 4 `assert {} == …`
y 1 `KeyError`, como en la tabla de mediciones.

## Compuerta de arranque (antes de tocar nada)
Exit 0. `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` ·
`Analyzed 57 files, 150 dependencies.` · `Contracts: 4 kept, 0 broken.` · `845 passed, 29 warnings in 30.66s` ·
`TOTAL 1098 10 160 6 98.73%` · `Compuerta superada.` Coincide con la línea base de `verificacion.md`.

## Compuerta de salida (literal)
Código de salida: `0`.

```
75 files already formatted
All checks passed!
Success: no issues found in 70 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1105     10    160      6  98.74%
Required test coverage of 92.0% reached. Total coverage: 98.74%
856 passed, 29 warnings in 31.75s
```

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

Ratchet frente a la línea base: tests 845 → 856 (0 failed), cobertura 98.73 % → 98.74 %, contratos 4 kept → 4 kept,
ruff 0 → 0, mypy 0 → 0 (70 archivos). Son las cifras de la fila "B GREEN" del plan, incluido `152 dependencies`.

Sobre lo tocado: `ruff check` de los 4 archivos → `All checks passed!`; `ruff format --check` → `4 files already
formatted`; `mypy` de los 3 de `app/` → `Success: no issues found in 3 source files`.

## Comprobaciones del criterio de aceptación
- `grep -hA1 -E "^@[a-z_]*router\.(get|post|put|patch|delete)\(" app/api/routers/service.py | grep -c response_model`
  → `10`, de `10` decoradores.
- `grep -nE "\) -> dict:" app/services/tourist_services_service.py` →
  `207:    async def image_uploader(self, images_files: list[StagedImage]) -> dict:` (solo `image_uploader`).
- `grep -cE '"success": True' app/services/tourist_services_service.py` → `0`.
- Comando 6 de la verificación final, solo para los cuatro textos de B → cuatro líneas `1 1 0 0`.
- `git diff -- tests/test_services.py | grep -c "^-[^-]"` (antes del commit) → `0`: los tests existentes no se editan.
- **MB1–MB7 muertos**, medidos con la suite completa (`pytest -q tests/`), cada mutante en su copia de los archivos
  versionados del árbol final, en el scratchpad (`import app` → `…\scratchpad\mbase\app\__init__.py`; la copia sin
  mutar da `81 passed` en `tests/test_services.py`):

| # | Resultado | Lo matan |
|---|---|---|
| MB1 | `2 failed, 854 passed` | `test_be65_status_route_answers_only_success_and_its_message[activate-inactive]`, `[activate-active]` |
| MB2 | `1 failed, 855 passed` | `test_be65_recover_answers_its_message_and_the_package_id` |
| MB3 | `1 failed, 855 passed` | `test_be65_package_route_declares_its_response_schema[delete]` |
| MB4 | `1 failed, 855 passed` | `test_be65_package_route_declares_its_response_schema[deactivate]` |
| MB5 | `1 failed, 855 passed` | `test_be65_service_message_response_documents_three_required_keys_in_order` |
| MB6 | `3 failed, 853 passed` | `…_soft_delete_answers_…`, `…_recover_answers_…`, `…_documents_three_required_keys_in_order` |
| MB7 | `3 failed, 853 passed` | los mismos tres de MB6 |

  Coinciden con la tabla de mutantes del plan. MB8 y MB9 (vivos por diseño) no se corrieron.

## `test-sanitizer` (solo checklist, "Ecotur Enterprise Test Standards")
1. Mocks con `spec`: los tests nuevos no usan mocks. 2. Fixtures DRY: usan `admin_headers` y el `_persist_package` que
ya existía en el archivo; nada construido a mano. 3. Inglés: nombres, variables y docstrings en inglés. 4. Contrato:
afirman sobre las claves `success`, `message`, `UID` y su orden, y sobre el texto a través de la constante del router,
nunca sobre un literal en español (AGENTS §5). 5. ABAC: no aplica; los guards de las cuatro rutas siguen en
`tests/test_route_guards.py`, que no se toca. Los caminos de fallo (404, 400, 403) de estas rutas ya los cubren los
tests existentes, que el plan congela. No se reescribió ninguna prueba.

## Residuales
Ninguno nuevo. Los R1-R5 del plan siguen como están.

## Dudas
Ninguna.
