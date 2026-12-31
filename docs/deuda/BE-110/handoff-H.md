# Handoff BE-110 · Fase H

Commit: `b8d4542` `feat(users)!: stop tourists and admins from changing their own email`

Siguiente: `Fase_I`. La fase H no lleva parada de David; la I sí, después de su auditoría.

## Archivos tocados
```
 app/services/user_access_policy.py |  33 +++++++---
 tests/test_email_case.py           |   7 ++-
 tests/test_user_access_policy.py   | 123 +++++++++++++++++++++++++++++++++++++
 tests/test_user_search_text.py     |  15 +++--
 4 files changed, 163 insertions(+), 15 deletions(-)
```

- `app/services/user_access_policy.py`: `assert_can_update` rechaza, sobre la propia cuenta y para quien no es superadmin, un `email` distinto del guardado: T5 para un turista, T6
  para un admin. Es la última comprobación del método. Su docstring dice que mira el valor y no la clave, y el de la clase cuenta ahora tres excepciones sobre la propia cuenta.
- `tests/test_user_access_policy.py`: 21 casos nuevos, 8 de la política sola y 13 por la ruta.
- `tests/test_email_case.py` y `tests/test_user_search_text.py`: `test_patch_stores_a_new_email_in_lowercase` y el caso `email` de `test_be97_update_keeps_the_search_text_current`
  pasan a un superadmin sobre su cuenta. Ninguna aserción cambió; en el segundo, la variable `tourist` se llama ahora `user`.

## Evidencia
Arranque: árbol limpio en `e850024`; `current_target` = `Fase_H`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2191 passed, 0 failed | 2212 passed, 0 failed |
| Cobertura | 99,57 % | 99,66 % | 99,66 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores en 145 archivos | 0 errores en 145 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tres archivos de test y `tests/test_user_update_audit.py`, sin la regla: caen 8, los cuatro rechazos de la política sola y los cuatro por la ruta (con el correo libre y con
el correo ya tomado, que salía 409). Los otros 13 casos nuevos ya pasaban: dicen lo que no debe cambiar, y los sostienen las mutaciones de abajo.

GREEN, con `tests/test_auth.py` además: `232 passed`.

Criterio de aceptación: `test_patch_changing_only_the_case_keeps_the_email` y `test_be38_email_in_another_case_is_unchanged` pasan sin tocarlos.

T5 y T6, comparados por un script con la tabla del plan: iguales.

Mutaciones, en una copia fuera del repositorio (cada una con los tres archivos de test y `tests/test_user_update_audit.py`):
```
sin mutar -> 173 passed
sin la regla -> 8 failed, 165 passed
por clave -> 8 failed, 165 passed
solo turistas -> 4 failed, 169 passed
tambien el superadmin -> 4 failed, 169 passed
tambien a terceros -> 3 failed, 170 passed
```

`ruff check` y `mypy` sobre los cuatro archivos tocados: `All checks passed!` y `Success: no issues found in 4 source files`.

`test-sanitizer`, como checklist: las cuentas y los tokens salen de las fábricas de `conftest.py`; ningún doble nuevo; código, forma del JSON, fila y auditoría en cada caso por la ruta;
nombres en inglés; ninguna aserción sobre texto en español.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
150 files already formatted
All checks passed!
Success: no issues found in 145 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2521      7    396      3  99.66%
Required test coverage of 92.0% reached. Total coverage: 99.66%
2212 passed, 162 warnings in 114.88s (0:01:54)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan: la 5 da dos líneas; la 8, sin salida; la 10, `2`.

## Para tener en cuenta
- Quien envía sobre su propia cuenta un correo que ya tiene otra persona recibe 403, no 409: la política decide antes de guardar.
- `test_be108_whoever_may_change_an_email_still_does` mira solo `email` en la auditoría, y no `is_active`: con la fase I, el correo que un admin le cambia a un turista
  añade ese campo a la misma fila.
- El docstring de `UserService.update_user_account` enumera las reglas de la política y no nombra esta. `app/services/user_service.py` no es de esta fase; la I sí lo toca.

## Residuales
Ninguno nuevo.

## Dudas
Ninguna.
