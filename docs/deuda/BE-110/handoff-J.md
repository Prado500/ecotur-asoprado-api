# Handoff BE-110 · Fase J

Commit: `1a9da28` `docs(adr): record how a password is recovered and who changes an email`

Siguiente: ninguna. J es la última fase del plan (`current_target` = `null`).

## Archivos tocados
```
 README.es.md                                       |   3 +
 README.md                                          |   3 +
 ...-marca-de-correo-verificado-decide-el-enlace.md |   3 +-
 ...lace-de-verificacion-se-puede-pedir-de-nuevo.md |   4 +-
 ...e-un-solo-uso-y-el-correo-lo-cambia-asoprado.md | 122 +++++++++++++++++++++
 5 files changed, 133 insertions(+), 2 deletions(-)
```

- `docs/adr/0048-…-asoprado.md`: el texto del plan, sacado con un script y no copiado a mano. Contra el bloque del plan, `diff` da una sola línea distinta: la de "Estado", con `31 dic 2026` donde decía `{fecha}`.
- ADR-0022 y ADR-0023: solo la línea "Estado", con el texto del plan, partido en renglones como en los demás ADR.
- `README.md` y `README.es.md`: `recuperar-contrasena` y `restablecer-contrasena` en las rutas públicas; `PATCH /usuarios/{cedula}` en las privadas, donde no estaba. No nombran la ruta del cliente.

## Evidencia
Arranque: árbol limpio en `bc20c45`; `current_target` = `Fase_J`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`. La ronda que pide el plan antes de J está en `ronda.md`: 121 de 121.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2254 passed, 0 failed | 2254 passed, 0 failed |
| Cobertura | 99,57 % | 99,66 % | 99,66 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores en 146 archivos | 0 errores en 146 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

Sin tests nuevos ni RED: la fase es documentación y el plan no pide ninguno. No se tocó ningún `.py`, así que `ruff` y `mypy` por archivo y `test-sanitizer` no aplican.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
151 files already formatted
All checks passed!
Success: no issues found in 146 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2544      7    408      3  99.66%
Required test coverage of 92.0% reached. Total coverage: 99.66%
2254 passed, 162 warnings in 117.86s (0:01:57)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

"Verificación final" del plan, después del commit:

| | Esperado | Salió |
|---|---|---|
| 1 | 1 y 1; tests en verde | 1 y 1; `116 passed` |
| 2 | 2 líneas | `app/core/email.py:9` y `app/api/routers/user.py:261` |
| 3 | 2 líneas | `app/core/security.py:81` y `app/adapters/fake_payment_gateway.py:98` |
| 4 | 1 línea | `app/repositories/user_repository.py:117` |
| 5 | alguna línea | `app/services/user_access_policy.py:128` y `:129` |
| 6 | sin salida | sin salida |
| 7 | 1 y 1; sin salida | 1 y 1; sin salida |
| 8 | sin salida | sin salida |
| 9 | 33 (sin el texto de `AGENTS.md`) | 33 |
| 10 | 2 | 2 |
| 11 | 3 archivos; sin salida | 0022, 0023 y 0048; sin salida |
| 12 | código 0, 2083 tests o más, 99,57 % o más | código 0, 2254, 99,66 % |

La 12 es la compuerta de arriba, corrida con estos mismos cambios antes del commit; no se repitió después.

## Dudas
Ninguna.

## Para tener en cuenta
- La línea de `PATCH /usuarios/{cedula}` de los README dice algo más que el mínimo del plan: que enviar el mismo correo pasa, y qué ocurre con una cuenta desactivada y con `is_active` en la misma petición. Sale de la
  tabla de la fase I y de `_must_verify_new_email`. No nombra el caso de la papelera.

## Residuales
Ninguno nuevo. Siguen los del plan: los documentos de la sesión Mentor y el texto para `AGENTS.md`.
