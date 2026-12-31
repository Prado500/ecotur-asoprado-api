# Handoff BE-110 · Fase D

Commit: `ee11a09` `feat(config): add the lifespan and the wait of the password link`

Siguiente: `Fase_E`. La fase D no lleva parada de David.

## Archivos tocados
```
 .env.example         |  6 ++++++
 app/core/config.py   |  6 ++++++
 conftest.py          |  2 ++
 tests/test_config.py | 39 ++++++++++++++++++++++++++++++++++++++-
 4 files changed, 52 insertions(+), 1 deletion(-)
```

- `app/core/config.py`: `password_reset_token_expire_minutes: int = 15` y `password_reset_interval_seconds: int = 60`, junto a las dos de verificación y con su forma.
- `.env.example`: `PASSWORD_RESET_TOKEN_EXPIRE_MINUTES=15` y `PASSWORD_RESET_INTERVAL_SECONDS=60`. En los dos archivos, el comentario de la primera avisa de que el
  correo dice "15 minutos", y el de la segunda, de que la respuesta a quien pide el enlace dice "un minuto": otro valor pide otro texto.
- `conftest.py` (raíz): su valor de prueba (ADR-0013, punto 6).
- `tests/test_config.py`: `OPTIONAL_DEFAULTS` y `test_env_example_is_a_valid_configuration` ganan las dos; y dos tests nuevos, ocho casos: cada una se lee de su
  variable, y `1m`, `1.5` y vacío detienen la aplicación con un solo error que nombra el campo.

## Evidencia
Arranque: árbol limpio en `5658f49`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2092 passed, 0 failed | 2100 passed, 0 failed |
| Cobertura | 99,57 % | 99,57 % | 99,57 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores en 143 archivos | 0 errores en 143 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED (`pytest tests/test_config.py`), con los tests puestos y sin los campos: `10 failed, 74 passed in 2.61s`. Fallan los ocho casos nuevos,
`test_optional_variables_keep_their_current_defaults` y `test_env_example_is_a_valid_configuration`.
GREEN: `84 passed in 2.10s`.

Criterio de aceptación: `Settings(_env_file=None)`, en un proceso con solo las seis variables obligatorias, da `15 60`. Se construyó la configuración; no se levantó el
servidor. Lo mismo comprueba en la suite `test_optional_variables_keep_their_current_defaults`.

Nadie las usa todavía: en `app/`, sus nombres salen solo en `app/core/config.py:69` y `:72`.

`ruff check`, `ruff format --check` y `mypy` sobre los tres `.py` tocados: `All checks passed!`, `3 files already formatted` y
`Success: no issues found in 3 source files`.

`test-sanitizer`, como checklist: sin mocks; el entorno se arma con `_set_required`, que ya existía; nombres en inglés; ninguna aserción sobre texto en español.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
148 files already formatted
All checks passed!
Success: no issues found in 143 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2426      8    378      4  99.57%
Required test coverage of 92.0% reached. Total coverage: 99.57%
2100 passed, 143 warnings in 101.30s (0:01:41)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan, con el commit hecho: la 8, sin salida.

## Residuales
Ninguno que bloquee. Las dos aceptan cero y negativos, como sus dos vecinas de verificación, cuya forma pide el plan: con cero o menos minutos, el enlace nacería vencido.

## Dudas
Ninguna.
