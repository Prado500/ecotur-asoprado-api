# Handoff BE-110 · Fase A

Commit: `d4586dc` `feat(users): tell people what recovering a password stores and sends`

Siguiente: `Fase_B`. La fase A no lleva parada de David.

## Archivos tocados
```
 README.es.md                 |  2 +-
 README.md                    |  2 +-
 app/core/privacy_policy.py   | 20 ++++++++++++--------
 tests/test_privacy_policy.py |  1 +
 4 files changed, 15 insertions(+), 10 deletions(-)
```

- `app/core/privacy_policy.py`: versión `borrador-4`; los puntos 2, 4 y 8, con los textos de D4. Los otros siete no cambian.
- `tests/test_privacy_policy.py`: la línea de `borrador-4` en `PUBLISHED_POLICIES`, con la huella del plan. Las tres que había no se tocan.
- `README.md` y `README.es.md`: `borrador-4` en `accepted_privacy_policy_version` del cuerpo de ejemplo del registro.

## Evidencia
Arranque: árbol limpio en `2b9d388`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2083 passed, 0 failed | 2083 passed, 0 failed |
| Cobertura | 99,57 % | 99,57 % | 99,57 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores en 142 archivos | 0 errores en 142 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con el texto nuevo y la versión vieja (`pytest tests/test_privacy_policy.py`):
```
E       AssertionError: assert '9298bd1a650c...9c552ad6f2c2f' == '2703e904a139...7777dc6580d1c'
FAILED tests/test_privacy_policy.py::test_the_current_text_is_the_one_its_version_published
1 failed, 3 passed in 0.46s
```
La huella que calcula el test sobre el texto nuevo es la del plan, que se copió de él y no de esta salida. GREEN, con la versión y la huella: `4 passed in 0.22s`.

Contra D4, leyendo sus tres líneas de `verificacion.md` y comparándolas enteras con los puntos del texto: los tres son iguales, y los puntos siguen siendo diez.

`ruff check` y `mypy` sobre los dos `.py` tocados: `All checks passed!` y `Success: no issues found in 2 source files`.

`test-sanitizer`, como checklist: la fase no añade tests ni mocks, solo una línea de datos a la tabla de huellas. Ninguna aserción cambia.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
147 files already formatted
All checks passed!
Success: no issues found in 142 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2411      8    376      4  99.57%
Required test coverage of 92.0% reached. Total coverage: 99.57%
2083 passed, 143 warnings in 102.57s (0:01:42)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan, con el commit hecho: la 6, sin salida; la 7, `README.md:1` y `README.es.md:1`, y sin salida en `tests/test_privacy_policy.py`.

## Residuales
Ninguno nuevo. Hasta la fase I, la política habla de enlaces, avisos y un cambio de correo que el código todavía no hace: es el orden del plan, y las diez fases van en el mismo PR.

## Dudas
Ninguna.
