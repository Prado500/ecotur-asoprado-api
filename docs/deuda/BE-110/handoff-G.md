# Handoff BE-110 · Fase G

Commit: `a354c65` `feat(users): add the routes to recover a forgotten password`

Siguiente: `Fase_H`. La fase G no lleva parada de David.

## Archivos tocados
```
 app/api/routers/user.py      |  90 +++++++-
 app/main.py                  |   5 +
 app/schemas/user.py          | 111 +++++++--
 tests/test_password_reset.py | 540 +++++++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py   |   4 +
 5 files changed, 726 insertions(+), 24 deletions(-)
```

- `app/schemas/user.py`: `StrongPassword` (8 caracteres, mayúscula, minúscula y número), que usan `UserCreate` y el cuerpo nuevo; `MAX_PASSWORD_BYTES` y su validador, solo en
  el cuerpo nuevo (T4); `PasswordRecoveryRequest` (`email`) y `PasswordResetRequest` (`token`, `new_password`), que no recorta espacios.
- `app/api/routers/user.py`: `request_password_reset` y `reset_password`; T1 y T2 en `PASSWORD_RESET_REQUESTED_MESSAGE` y `PASSWORD_CHANGED_MESSAGE`.
- `app/main.py`: `InvalidPasswordResetTokenError` → 400; `token` y `new_password` en el diccionario de campos.
- `tests/test_password_reset.py`: 37 casos. `tests/test_route_guards.py`: las dos rutas en el inventario.

## Evidencia
Arranque: árbol limpio en `62f3f28`; `current_target` = `Fase_G`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2152 passed, 0 failed | 2191 passed, 0 failed |
| Cobertura | 99,57 % | 99,58 % | 99,66 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores | 0 errores en 145 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con `tests/test_password_reset.py` y `tests/test_route_guards.py`:
- Sin código: `3 failed, 108 passed, 8 warnings, 37 errors`. Los 37 errores son del doble del correo, que el router todavía no importaba.
- Con las dos rutas puestas, el cuerpo sin reglas y la excepción sin registrar: `13 failed, 135 passed`. Caen los 400 (salían 500), las siete contraseñas que rompen una regla,
  y el token vacío o que no pasa a UTF-8. Los demás casos nuevos ya pasaban en ese punto: de ellos no se vio otro fallo que el primero.
- Un arreglo del test entre los dos: `httpx` no puede enviar con `json=` un carácter que no pasa a UTF-8 y fallaba él, no la aplicación. Esos casos envían el JSON escapado.

GREEN, con `tests/test_auth.py` además: `207 passed`.

El registro y el alta por un superadmin:
- Ningún test suyo se tocó.
- El `UserCreate` de antes y el de ahora dan lo mismo con 17 valores de contraseña y con el campo ausente: la contraseña guardada, o el tipo, el campo y el texto del error.
- Los esquemas de `TouristRegistration` y `UserCreateByAdmin` en el OpenAPI salen idénticos.

T1 a T4, comparados por un script con la tabla del plan: iguales.

Mutaciones, en una copia fuera del repositorio (cada una con `tests/test_password_reset.py`):
```
sin registrar la excepcion -> 4 failed, 33 passed
excepcion como 401 -> 4 failed, 33 passed
sin tope de bytes -> 2 failed, 35 passed
tope en caracteres -> 1 failed, 36 passed
tope de 71 -> 2 failed, 35 passed
token sin largo minimo -> 2 failed, 35 passed
recorta espacios -> 1 failed, 36 passed
sin aviso -> 4 failed, 33 passed
texto distinto si no sale enlace -> 2 failed, 35 passed
ruta con guard -> 25 failed, 12 passed
correo sin minusculas -> 1 failed, 36 passed
base con / final -> 1 failed, 36 passed
```

`ruff check` y `mypy` sobre los cinco archivos tocados: `All checks passed!` y `Success: no issues found in 5 source files`.

`test-sanitizer`, como checklist: todos los dobles llevan `autospec=True`; las cuentas y los tokens salen de las fábricas de `conftest.py` y de `create_password_reset_token`; nombres
en inglés; ninguna aserción sobre texto en español. `request_sessions` repite el fixture de `tests/test_verification_resend.py`: `tests/conftest.py` no es de esta fase.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
150 files already formatted
All checks passed!
Success: no issues found in 145 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2517      7    392      3  99.66%
Required test coverage of 92.0% reached. Total coverage: 99.66%
2191 passed, 162 warnings in 114.37s (0:01:54)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan: la 1 da `1` para `"/recuperar-contrasena"`; la 2, sus dos líneas; la 8, sin salida.

## Para tener en cuenta
- `token` en el diccionario de campos alcanza también a `GET /usuarios/verificar-email`: sin su parámetro, el 422 dice ahora "enlace" donde decía "token". `raw_field` no cambia.
- El choque de dos usos a la vez y los correos de verdad siguen siendo de la ronda, después de I.

## Residuales
Ninguno nuevo.

## Dudas
Ninguna.
