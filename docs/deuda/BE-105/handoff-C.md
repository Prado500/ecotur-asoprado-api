# Handoff BE-105 · Fase C

Commit: `6951dfc` `feat(users): tell tourists the gateway gets the reservation number`

Siguiente: `Fase_D`. La fase C no lleva parada de David.

## Archivos tocados
```
 README.es.md                 | 2 +-
 README.md                    | 2 +-
 app/core/privacy_policy.py   | 7 ++++---
 tests/test_privacy_policy.py | 1 +
 4 files changed, 7 insertions(+), 5 deletions(-)
```

- `app/core/privacy_policy.py`: el punto 6 queda con el texto del plan, y la versión pasa a `borrador-2`. Los otros nueve puntos no cambian.
- `tests/test_privacy_policy.py`: `PUBLISHED_POLICIES` gana la línea de `borrador-2`, con la huella del plan. La de `borrador-1` no se toca.
- `README.md` y `README.es.md`: `borrador-2` en `accepted_privacy_policy_version` del cuerpo de ejemplo; `accepted_terms_version` sigue en `borrador-1`.

## Evidencia
Arranque: árbol limpio en `437cc0d`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `4a19778`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1977 passed, 0 failed | 1990 passed, 0 failed | 1990 passed, 0 failed |
| Cobertura | 99,55 % | 99,55 % | 99,55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 139 archivos | 0 errores en 139 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

El total de tests no sube: el plan no pide ningún test nuevo para esta fase.

RED, con el texto cambiado y la versión vieja: `1 failed, 3 passed in 0.52s`, en `test_the_current_text_is_the_one_its_version_published`:
```
E       AssertionError: assert 'a0a2200f3c3a...bb6a49ce35480' == 'a5a6ebab0dcb...ca4c7925ad4cb'
```
La huella que calcula el test sobre el texto nuevo ya es la del plan, copiada de él y no vuelta a calcular. GREEN, con la versión y la huella:
`4 passed in 0.22s`.

Por archivo (los dos `.py`): `ruff check`, `All checks passed!`; `mypy`, `Success: no issues found in 2 source files`.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
144 files already formatted
All checks passed!
Success: no issues found in 139 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2321      8    356      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
1990 passed, 129 warnings in 151.30s (0:02:31)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan, con el commit hecho: la 11 da una línea, con `borrador-2`; la 12, las dos huellas y ninguna línea quitada; la 13, dos
líneas por README. `"redirect-url"` no aparece todavía en `app/`: ningún commit envía el número antes de decirlo.

`test-sanitizer`, solo como checklist: la fase añade un dato a una tabla, sin mocks, usuarios ni aserciones nuevas.

## Residuales
Ninguno nuevo. Los documentos que siguen diciendo `borrador-1` ya están en los residuales 3 y 5 del plan.

## Dudas
Ninguna.
