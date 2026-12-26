# Handoff BE-98 · Fase A

Commit: `7c23e70` `feat(auth): add the 409 for a data policy that is not the current one`

## Archivos tocados
```
 app/core/exceptions.py             | 21 +++++++++++++++++++++
 app/main.py                        |  3 +++
 tests/test_domain_error_handler.py |  2 ++
 3 files changed, 26 insertions(+)
```

- `app/core/exceptions.py`: `PrivacyPolicyVersionNotCurrentError`, junto a `TermsVersionNotCurrentError` y con su forma.
- `app/main.py`: 409 en `_DOMAIN_ERROR_STATUS`, y `accepted_privacy_policy_version` en `field_dict`. La entrada de `data_consent` se queda.
- `tests/test_domain_error_handler.py`: un caso nuevo en la tabla de códigos.

## Evidencia
Arranque: árbol limpio en `136ff4a`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1e51669`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1713 passed, 0 failed | 1713 passed, 0 failed | 1714 passed, 0 failed |
| Cobertura | 99.48 % | 99.48 % | 99.49 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 124 archivos | 0 errores en 124 archivos | 0 errores en 124 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED en dos pasos (`tests/test_domain_error_handler.py`, `--no-cov`). Con `app/` sin tocar, la colección falla:
```
E   ImportError: cannot import name 'PrivacyPolicyVersionNotCurrentError' from 'app.core.exceptions'
```
Con la clase escrita y sin su código en el handler:
```
E       assert 500 == 409
FAILED tests/test_domain_error_handler.py::test_known_domain_errors_map_to_documented_status[exc17-409]
1 failed, 21 passed in 0.71s
```
Con el código: `22 passed in 0.51s`.

`ruff check` y `mypy` sobre los tres archivos: `All checks passed!` y `Success: no issues found in 3 source files`.

Compuerta, con los tres archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
129 files already formatted
All checks passed!
Success: no issues found in 124 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2019      8    312      4  99.49%
Required test coverage of 92.0% reached. Total coverage: 99.49%
1714 passed, 98 warnings in 89.66s (0:01:29)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

## Residuales
- Ningún test cubre la entrada nueva de `field_dict`: el plan no pide uno y nadie envía aún el campo. Los casos de 422 de la fase E
  comprueban `raw_field`, no el nombre en español (AGENTS §5).
- El docstring de la excepción cita ADR-0040, que se escribe en la fase F (previsto en el plan).

## Dudas
Ninguna.
