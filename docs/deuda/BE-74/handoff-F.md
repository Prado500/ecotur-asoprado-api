# Handoff BE-74 · Fase F

Commit: `6b4b001` `feat(auth)!: require the accepted terms version to register`

**Rompe el contrato:** `POST /usuarios/registro` sin `accepted_terms_version` responde 422, y con una versión que no es la
vigente, 409.

## Archivos tocados
```
 app/api/routers/user.py      |   7 +--
 app/schemas/user.py          |  21 +++++++++
 app/services/user_service.py |  24 +++++++++--
 tests/test_auth.py           | 100 +++++++++++++++++++++++++++++++++++++++++++
 tests/test_user_service.py   |  27 ++++++++++--
 5 files changed, 169 insertions(+), 10 deletions(-)
```
- `app/schemas/user.py`: `TouristRegistration(UserCreate)`, con `accepted_terms_version`. `UserCreate` y `UserCreateByAdmin`,
  sin cambios.
- `app/services/user_service.py`: `register_tourist` rechaza la versión que no es la vigente antes de leer la base; guarda la
  versión y la hora en el `INSERT` de la cuenta; la fila `CREATE` lleva la versión en `changes`.
- `app/api/routers/user.py`: el registro recibe `TouristRegistration`.
- `tests/test_auth.py` (+11 casos) y `tests/test_user_service.py` (+1 caso, y la aserción de la fila `CREATE` con `changes`).

## Cómo se aplicó
Bloque `diff` del Anexo F, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply`: primero solo
`tests/` (RED), después `app/` (GREEN). Ninguna edición a mano: `git diff HEAD~1 HEAD`, comparado con el bloque, es idéntico.
El mensaje del commit se extrajo del plan y es el mismo (`diff` vacío).

## Evidencia
Ritual de arranque: árbol limpio en `7662ee6`; `current_target` = `Fase_F`; `git fetch origin` sin error;
`origin/develop` = `1609492` y `merge-base HEAD origin/develop` = `1609492`, igual a `Base develop`.

Compuerta antes de tocar nada (exit 0), igual a la salida de la fase E: 1558 passed, 99.30 % (`1972 10 300 6`), ruff format
125 archivos, ruff check 0, mypy 0 en 120, import-linter 4 kept / 0 broken. No es peor que `verificacion.md` (1548, 99.29 %).

RED (con los tests y sin `app/`), el que dice el plan:
```
tests/test_auth.py          6 failed, 41 passed, 3 warnings in 6.30s
tests/test_user_service.py  ImportError: cannot import name 'TouristRegistration' from 'app.schemas.user'
                            1 error in 0.31s
```
Los seis: la versión servida que se guarda; `accepted_terms_version` ausente, `null` y `false`; vacía; y otra versión.

GREEN, esos dos con `test_email_case.py`, `test_user_response.py`, `test_verification_resend.py` y `test_unit_of_work.py`:
`133 passed, 12 warnings in 10.98s`, el número del plan.

Los cinco archivos que el plan pide sin tocar y en verde (`test_config.py`, `test_superadmin_bootstrap.py`,
`test_bootstrap_superadmin_command.py`, `test_user_access_policy.py`, `test_unit_of_work.py`): `194 passed in 10.66s`.

Compuerta con la fase puesta, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; mypy no se bloqueó,
al primer intento y sin `--soft`):

```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1978      9    302      5  99.39%
1570 passed, 68 warnings in 64.87s (0:01:04)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Por archivo, sobre los cinco: `ruff check`, `All checks passed!`; `ruff format --check`, `5 files already formatted`; mypy,
`Success: no issues found in 5 source files`. `app\schemas\user.py` pasa de 94.12 % a 97.14 %: la línea 126 (el rechazo de
`data_consent` en falso) sale cubierta.

"Verificación final" del plan, los números que dependen de esta fase: 1 → 79; 3 → 9; 4 → 6; 5 → 0; 6 → 2; 7 → 6. Todos los
esperados.

`test-sanitizer`, como lista de comprobación: cumple. Fábricas y mocks de `conftest.py`, nombres en inglés, código, claves
del JSON, estado de la base y correo no enviado; sin afirmar sobre texto en español. No se reescribió ninguna prueba.

## Residuales
- Los avisos de pytest pasan de 61 a 68: los 7 nuevos son de `tests/test_auth.py`, que ahora provoca respuestas 422, y son el
  mismo aviso que ya daban otros archivos (`HTTP_422_UNPROCESSABLE_ENTITY` está obsoleto en Starlette). No es de esta fase.
- Siguen los del plan (R1 a R7).

## Dudas
Ninguna. Antes de la fase G va la ronda de David contra su PostgreSQL ("Pasos de David"): nada de esto se ha ejecutado
contra PostgreSQL.
