# Handoff BE-27 · Fase D

Commit: `3c35957` `feat(config): add the three keys of Wompi`

## Archivos tocados
```
 .env.example         |  8 +++++++-
 app/core/config.py   |  8 +++++++-
 conftest.py          |  4 ++++
 tests/test_config.py | 26 ++++++++++++++++++++++++++
 4 files changed, 44 insertions(+), 2 deletions(-)
```

## Cómo se aplicó
Bloque `diff` del Anexo D extraído de `plan.md` sin las cercas (113 líneas), a un archivo del scratchpad fuera del repo, y
aplicado en dos pasos con `git -c core.autocrlf=false apply`: primero `tests/test_config.py` y `conftest.py`, después
`app/core/config.py` y `.env.example`. Los blobs del commit son los que nombra el Anexo: `7321852`, `372ccc7`, `b97f212` y
`6464d30`. Ninguna otra edición.

## Evidencia
Ritual de arranque: árbol limpio en `32a6a14`; `current_target` = `Fase_D`; `git fetch origin` OK; `origin/develop` =
`7c19516` y `merge-base HEAD origin/develop` = `7c19516`, igual a `Base develop` de `verificacion.md`.

Línea base antes (igual a la de cierre de la fase C): exit 0, 1498 passed, 99.28 %, import-linter 4 kept / 0 broken. La
de `verificacion.md` es 1413 passed y 99.25 %.

RED, con los tests y el `conftest.py` de la raíz y sin los campos (`pytest tests/test_config.py --no-cov -q`, exit 1).
Coincide con el que el plan dedujo: esos dos tests y ninguno más de ese archivo; el resto de la suite no se corrió en RED.
```
_____________ test_optional_variables_keep_their_current_defaults _____________
>       assert set(Settings.model_fields) == set(REQUIRED) | set(OPTIONAL_DEFAULTS)
E       AssertionError: assert {'access_toke...origins', ...} == {'access_toke...origins', ...}
E         Extra items in the right set:
E         'wompi_integrity_secret'
E         'wompi_public_key'
E         'wompi_events_secret'
tests\test_config.py:147: AssertionError
________________ test_wompi_keys_are_read_from_the_environment ________________
>       assert {name: getattr(settings, name) for name in WOMPI_KEYS} == WOMPI_KEYS
tests\test_config.py:247: 
E                   AttributeError: 'Settings' object has no attribute 'wompi_public_key'
venv\Lib\site-packages\pydantic\main.py:1026: AttributeError
FAILED tests/test_config.py::test_optional_variables_keep_their_current_defaults
FAILED tests/test_config.py::test_wompi_keys_are_read_from_the_environment - ...
2 failed, 51 passed in 1.84s
```
(líneas literales; se omiten las intermedias).

GREEN: ese archivo, 53 passed. `ruff check`, `ruff format --check` y `mypy` sobre los tres `.py` tocados: sin errores.

`PAYMENT_GATEWAY=wompi` sigue rechazado: `Settings(_env_file=None)`, con el entorno de prueba y ese valor, da
`[('literal_error', ('payment_gateway',))]`. El comando 7 de la "Verificación final" (llaves de Wompi en el repositorio),
sin resultados.

Compuerta tras la fase y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; líneas extraídas de su
salida y bloque RESUMEN literal):
```
119 files already formatted
All checks passed!
Success: no issues found in 114 source files
Analyzed 80 files, 292 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1937     10    292      6  99.28%
Required test coverage of 92.0% reached. Total coverage: 99.28%
1499 passed, 61 warnings in 67.13s (0:01:07)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`test-sanitizer` como checklist: sin mocks (solo `monkeypatch` del entorno), las llaves inventadas viven en una constante y
una función de ayuda del archivo, nombres en inglés y ninguna aserción sobre texto para el usuario; nada que reescribir.

## Residuales y dudas
- Ninguno nuevo. R1 a R7 siguen como los dejan el plan, E1 y E2.
- Nadie lee las tres llaves todavía, y vacías no detienen el arranque: exigirlas con `wompi` es de la fase E.
- Context7 no conectó en esta sesión; la fase no lo necesitó.
