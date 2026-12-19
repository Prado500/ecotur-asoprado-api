# Handoff BE-16 · Fase B

Commit: `099b061` `feat(config): add the payment gateway and the secret of its events`

## Archivos tocados
`app/core/config.py`, `.env.example`, `conftest.py`, `tests/test_config.py` (los cuatro de la fase; ninguno nuevo).

```
 .env.example         |  8 ++++++++
 app/core/config.py   | 10 ++++++++--
 conftest.py          |  2 ++
 tests/test_config.py | 33 +++++++++++++++++++++++++++++++++
 4 files changed, 51 insertions(+), 2 deletions(-)
```

## Cómo se aplicó
El bloque `diff` del Anexo B (líneas 1769-1900 de `plan.md`, sin las cercas) se extrajo con `sed -n` a un archivo del
scratchpad, fuera del repo. `git apply --check` lo aceptó entero. RED: `git apply --include=tests/test_config.py`;
GREEN: `git apply --exclude=tests/test_config.py`. Ninguna otra edición. Byte a byte: `git apply --reverse --check`
del Anexo sobre `HEAD` pasa, y el commit y el Anexo tienen las mismas 44 líneas `+`/`-`. Los blobs commiteados no
llevan `\r` (0 en los cuatro).

## Evidencia
Ritual de arranque: `git status --short` vacío (`docs/deuda/BE-16/gaps.md` está **commiteado** desde `465e62f`, no
sin seguimiento como decía el encargo; no se tocó); `current_target` = `Fase_B`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a la de `verificacion.md` y a la de la fase A): 1263 passed, 60 warnings,
99.15 %, ruff format 102 files, ruff check 0, mypy 0 en 97, import-linter 4 kept / 0 broken.

RED (solo el test, `pytest -q`), igual al esperado por el plan:
```
FAILED tests/test_config.py::test_missing_required_variable_fails_naming_it[payment_events_secret]
FAILED tests/test_config.py::test_empty_required_variable_is_rejected[payment_events_secret]
FAILED tests/test_config.py::test_optional_variables_keep_their_current_defaults
FAILED tests/test_config.py::test_payment_gateway_refuses_one_the_app_does_not_have[wompi]
FAILED tests/test_config.py::test_payment_gateway_refuses_one_the_app_does_not_have[FAKE]
FAILED tests/test_config.py::test_payment_gateway_refuses_one_the_app_does_not_have[]
FAILED tests/test_config.py::test_payment_settings_are_read_from_the_environment
FAILED tests/test_config.py::test_database_settings_need_only_the_database_url
8 failed, 1261 passed, 60 warnings in 52.30s
```

Mutantes (suite entera, cada archivo restaurado con `cp` y comprobado con `cmp` después):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MB1 | `payment_gateway: str = "fake"` | `3 failed, 1266 passed, 60 warnings` | igual |
| MB2 | `payment_events_secret: str = "change-me"` | `3 failed, 1266 passed, 60 warnings` | igual |
| MB2' | `Field(default="change-me", min_length=1)` | `2 failed, 1267 passed, 60 warnings` | (otra lectura; muerto) |
| MB3 | sin la línea `PAYMENT_EVENTS_SECRET=` en `.env.example` | `2 failed, 1267 passed, 60 warnings` | igual |

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
102 files already formatted
All checks passed!
Success: no issues found in 97 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1629     10    250      6  99.15%
Required test coverage of 92.0% reached. Total coverage: 99.15%
1269 passed, 60 warnings in 49.16s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Sobre lo tocado: `ruff check` → `All checks passed!`; `ruff format --check` → `3 files already formatted`;
`mypy app/core/config.py conftest.py tests/test_config.py` → `Success: no issues found in 3 source files`
(`.env.example` no es Python). Ratchet: 1263 → 1269 passed, 99.15 % → 99.15 %, 4 kept → 4 kept, ruff y mypy 0 → 0.

`test-sanitizer`, como checklist sobre los tests de la fase: sin mocks; la preparación va por `_set_required`; nombres
en inglés; las aserciones son sobre `type` y `loc` del error de Pydantic, nunca sobre texto. Nada que reescribir.

## Residuales y dudas
- **El `.env` de David (Residual R2; E2 nota 9).** El plan pide `PAYMENT_EVENTS_SECRET` en su `.env` antes de esta
  fase. No lo verifiqué: leer `.env` está prohibido (AGENTS §2). La suite no lo necesita (los valores salen de
  `TEST_ENVIRONMENT`), pero sin esa variable su aplicación local ya no arranca desde este commit. Cada entorno
  (`develop`, `staging`, `main`) la necesita antes de recibir el código.
- Ninguno nuevo de código.
