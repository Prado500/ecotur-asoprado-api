# Handoff BE-98 · Fase E

Commit: `2d28f01` `feat(auth)!: require the accepted data policy version to register`

## Archivos tocados
```
 app/api/routers/user.py      |  2 +-
 app/schemas/user.py          | 48 ++++++++++++---------
 app/services/user_service.py | 29 ++++++++++---
 tests/test_auth.py           | 99 +++++++++++++++++++++++++++++++++++++-------
 tests/test_user_service.py   | 43 ++++++++++++++++++-
 5 files changed, 177 insertions(+), 44 deletions(-)
```

- `TouristRegistration` exige `accepted_privacy_policy_version`. `data_consent` y `check_consent` pasan, sin cambios, de `UserCreate`
  a `UserCreateByAdmin`.
- `register_tourist` compara la versión de la política después de la de los términos y antes de leer la base. En el mismo `INSERT`
  escribe las dos columnas, con el `now` de los términos, y `data_consent=True`. La fila `CREATE` lleva las dos versiones.
- `registrar_turista`: solo su docstring.
- Tests: 10 más que antes de la fase. Ninguno se borra. Los de las versiones (422, vacía, 409) corren ahora para los dos campos.

## Evidencia
Arranque: árbol limpio en `65a12c3`; `current_target` = `Fase_E`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1e51669`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1713 passed, 0 failed | 1723 passed, 0 failed | 1733 passed, 0 failed |
| Cobertura | 99.48 % | 99.49 % | 99.49 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 124 archivos | 0 errores | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

**RED**, sobre `tests/test_auth.py` y `tests/test_user_service.py`:
- Con los tests y `app/` sin tocar: `23 failed, 68 passed`.
- Con el schema y sin el servicio: `11 failed, 80 passed`.
- Con todo: `91 passed`.

Los tres casos nuevos de `POST /usuarios/admin` sin el booleano pasan desde el principio: protegen una regla que no debe cambiar.
El de las dos versiones vencidas falló en RED solo porque el cuerpo no se podía construir. Por eso se probaron con mutaciones, en
una copia fuera del repositorio:

| Mutación | Resultado |
|---|---|
| Comparar la política antes que los términos | 1 failed: el de las dos versiones vencidas |
| Otra hora para la política | 3 failed: los del camino feliz |
| `data_consent=False` en el registro | 3 failed: los del camino feliz |
| El booleano del admin sin su validador | 1 failed: el caso `false` |
| El booleano del admin opcional | 1 failed: el caso `absent` |

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Comandos 2 y 3 de la "Verificación final": dos líneas, las dos en `app/services/user_service.py`; y sin salida. Los cinco archivos de
tests que el criterio pide en verde lo están, y esta fase no los toca.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2035      8    314      4  99.49%
Required test coverage of 92.0% reached. Total coverage: 99.49%
1733 passed, 102 warnings in 80.46s (0:01:20)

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
- Hasta la fase F, el cuerpo de ejemplo de los dos README responde 422: lleva `data_consent` y no la versión de la política.
- Desde este commit, un cliente que no envíe `accepted_privacy_policy_version` no registra cuentas (previsto en el plan).

## Dudas
Ninguna.
