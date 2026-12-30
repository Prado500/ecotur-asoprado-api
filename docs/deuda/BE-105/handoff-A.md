# Handoff BE-105 · Fase A

Commit: `b5178da` `feat(payments): set where the tourist returns to after paying`

Siguiente: `Fase_B`. La fase A no lleva parada de David.

## Archivos tocados
```
 .env.example         | 10 ++++--
 app/core/config.py   | 44 +++++++++++++++++++++++
 conftest.py          |  2 ++
 tests/test_config.py | 99 ++++++++++++++++++++++++++++++++++++++++++++++++++++
 4 files changed, 153 insertions(+), 2 deletions(-)
```

- `app/core/config.py`: `Settings.payment_return_enabled` (`True` por defecto); la propiedad `payment_return_url`; y el validador
  `_wompi_does_not_return_to_a_local_client`, detrás del de las llaves (C4). El valor por defecto de `frontend_url` no cambia.
- `.env.example`: `FRONTEND_URL=http://localhost:3000/#` y `PAYMENT_RETURN_ENABLED=false`, cada una con su comentario. Leído con
  `dotenv_values`: `'http://localhost:3000/#'` y `false`.
- `conftest.py`: `"PAYMENT_RETURN_ENABLED": "false"`.
- `tests/test_config.py`: una línea en `OPTIONAL_DEFAULTS` y cinco tests nuevos (13 casos). Ningún otro test cambia.

## Evidencia
Arranque: árbol limpio en `05a06d0`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `4a19778`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1977 passed, 0 failed | 1977 passed, 0 failed | 1990 passed, 0 failed |
| Cobertura | 99,55 % | 99,55 % | 99,55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 139 archivos | 0 errores en 139 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, `tests/test_config.py` con los tests y sin el código: `14 failed, 62 passed in 2.55s`. Fallan los 13 casos nuevos y
`test_optional_variables_keep_their_current_defaults`, por la línea de `OPTIONAL_DEFAULTS`. GREEN: `76 passed in 1.77s`.

Por archivo (`app/core/config.py conftest.py tests/test_config.py`): `ruff check`, `All checks passed!`; `mypy`,
`Success: no issues found in 3 source files`.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
144 files already formatted
All checks passed!
Success: no issues found in 139 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2321      8    356      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
1990 passed, 129 warnings in 98.68s (0:01:38)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

`test-sanitizer`, solo como checklist: no hay mocks ni usuarios o tokens a mano; los tests están en inglés y no afirman sobre texto en español.
Las aserciones sobre el error comprueban los nombres de las dos variables y que el host no aparece.

## Residuales
- **C4 no detecta un `localhost` escrito sin `http://`:** sin esquema no hay host que leer. Está previsto (ADR-0046, consecuencias) y ningún test
  lo fija.
- **Context7 no conectó en esta sesión.** No hizo falta: el validador, la propiedad y `BaseSettings` ya se usaban en el archivo, y `urlsplit` es de
  la biblioteca estándar.

## Dudas
Ninguna.
