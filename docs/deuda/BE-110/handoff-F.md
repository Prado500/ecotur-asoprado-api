# Handoff BE-110 · Fase F

Commit: `6f749c5` `feat(users): let an account replace a forgotten password`

Siguiente: `Fase_G`. La fase F no lleva parada de David.

## Archivos tocados
```
 app/core/exceptions.py               |  20 ++
 app/core/security.py                 |  28 ++
 app/repositories/user_repository.py  |  54 +++-
 app/services/user_service.py         | 115 +++++++
 tests/test_password_reset_service.py | 595 +++++++++++++++++++++++++++++++++++
 5 files changed, 811 insertions(+), 1 deletion(-)
```

- `app/core/security.py`: `PASSWORD_RESET_SCOPE` y `create_password_reset_token(email, password_hash)`.
- `app/core/exceptions.py`: `InvalidPasswordResetTokenError`.
- `app/repositories/user_repository.py`: `get_user_due_a_password_reset_link(email, sent_before)` y `replace_password(user, password_hash) -> bool`, un `UPDATE` con `RETURNING`
  que exige el mismo id, el mismo correo, el mismo hash y que la cuenta no esté borrada.
- `app/services/user_service.py`: `request_password_reset(email) -> PasswordResetLink | None` (`user`, `reset_token`) y `reset_password(token, new_password) -> User`. T3 vive en
  una sola constante, `_INVALID_PASSWORD_RESET_LINK`.
- `tests/test_password_reset_service.py`: 38 casos. El servicio corre en una sesión propia, aparte de la del test.

## Evidencia
Arranque: árbol limpio en `12290a2`; `current_target` = `Fase_F`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2114 passed, 0 failed | 2152 passed, 0 failed |
| Cobertura | 99,57 % | 99,58 % | 99,58 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores | 0 errores en 144 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED:
- Con los tests puestos y sin el código: `ImportError: cannot import name 'InvalidPasswordResetTokenError'`.
- Con el token y la excepción, y los dos métodos del servicio en `NotImplementedError`: `36 failed, 2 passed in 3.99s`. Los dos que pasaban prueban solo el token (lo que lleva,
  y que no abre una sesión ni verifica un correo); de esos dos no se vio otro fallo que el de importación.

GREEN: `38 passed in 7.05s`.

Mutaciones, en una copia fuera del repositorio (cada una con el archivo de tests de la fase):
```
update sin email -> 1 failed, 37 passed
update sin hash -> 1 failed, 37 passed
update sin deleted_at -> 1 failed, 37 passed
update sin id -> 38 passed
pedir: incluye borradas -> 1 failed, 37 passed
pedir: sin soltar -> 5 failed, 33 passed
usar: sin soltar -> 1 failed, 37 passed
usar: en el bucle -> 4 failed, 34 passed, 3 errors
usar: hilo por defecto -> 1 failed, 37 passed
usar: sin scope -> 3 failed, 35 passed
usar: sin marca -> 16 failed, 22 passed
usar: ignora el resultado del update -> 3 failed, 35 passed
usar: activa la cuenta -> 2 failed, 36 passed
usar: commit entre las dos escrituras -> 1 failed, 37 passed
```
La que ningún test ve es quitar el id del `UPDATE`: el correo es único, así que con la condición del correo no cambia nada. El id se queda porque el plan lo pide.

`ruff check` y `mypy` sobre los cinco archivos tocados: `All checks passed!` y `Success: no issues found in 5 source files`.

`test-sanitizer`, como checklist: todos los dobles llevan `autospec=True`; las cuentas y los tokens salen de las fábricas de `conftest.py`, salvo el firmado con otra clave, que
`sign_claims` no hace; nombres en inglés; ninguna aserción sobre texto en español (el detalle se compara con el de un token corrupto).

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
149 files already formatted
All checks passed!
Success: no issues found in 144 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2496      8    388      4  99.58%
Required test coverage of 92.0% reached. Total coverage: 99.58%
2152 passed, 143 warnings in 112.41s (0:01:52)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan: la 3 da sus dos líneas; la 4, una, en `app/repositories/user_repository.py`; la 8, sin salida.

## Para tener en cuenta
- `InvalidPasswordResetTokenError` todavía no está en `_DOMAIN_ERROR_STATUS`: el plan lo pone en la fase G, con `app/main.py`. Hasta entonces ninguna ruta la lanza.
- Un token con un carácter que no pasa a UTF-8 sale de `reset_password` como `UnicodeEncodeError` (punto 5 de la primera sección del plan, no medido aquí): lo cierra el `min_length=1` del
  campo, en G.
- Dos usos a la vez del mismo enlace no los ve la suite. Lo que muestra es un cambio hecho por otra sesión mientras se calcula; el choque de verdad es el punto 3 de la ronda.

## Residuales
Ninguno.

## Dudas
Ninguna.
