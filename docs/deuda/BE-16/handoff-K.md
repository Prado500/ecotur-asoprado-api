# Handoff BE-16 · Fase K

Commit: `20920a9` `feat(payments): add the payment webhook, POST /pagos/eventos`

## Archivos tocados
`app/api/routers/payment.py` (nuevo), `app/main.py`, `tests/test_route_guards.py`,
`tests/test_payment_webhook_route.py` (nuevo): los cuatro de la fase, ninguno más.

```
 app/api/routers/payment.py          |  36 ++++++
 app/main.py                         |   3 +-
 tests/test_payment_webhook_route.py | 225 ++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py          |   5 +-
 4 files changed, 267 insertions(+), 2 deletions(-)
```

## Cómo se aplicó
El scratchpad de las fases anteriores ya no existe; se usó un directorio temporal propio fuera del repo
(`%TEMP%\be16-faseK`). El bloque `diff` del Anexo K (líneas 5445-5768 de `plan.md`, sin las cercas) se extrajo con
`sed -n` a ese directorio; 0 `\r`. `git -c core.autocrlf=false apply --check` lo aceptó entero. RED:
`git apply --include='tests/*'`; GREEN: `git apply --exclude='tests/*'`. Ninguna otra edición.

Byte a byte: `git apply --reverse --check` del Anexo pasó antes del commit (`REVERSE_OK`) y tras restaurar los
mutantes; `git diff HEAD~1 HEAD` es idéntico byte a byte al Anexo, líneas `index` incluidas (`cmp` →
`BYTE_IDENTICAL_WITH_INDEX`: `0000000..55d8f37`, `1e6b8b6..4205713`, `0000000..568b9e6`, `479f010..901e9a1`).
Ningún blob del commit lleva `\r` (0 en los cuatro). El mensaje del commit es el del plan (líneas 1000-1013 de
`plan.md`, sin la sangría: `MSG_IDENTICAL`).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_K`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a "J GREEN" y a `handoff-J.md`): `115 files already formatted`,
`All checks passed!`, mypy `110 source files`, `Analyzed 77 files, 276 dependencies.`, `4 kept, 0 broken`,
`1402 passed, 61 warnings`, `TOTAL 1854 10 278 6 99.25%`, `Compuerta superada.`

RED (solo los tests), igual al esperado por el plan (`12 failed, 1401 passed, 61 warnings`):
```
12 failed, 1401 passed, 61 warnings in 110.16s (0:01:50)
```
Los 12: los 10 de `tests/test_payment_webhook_route.py` y 2 del inventario
(`test_every_route_is_listed_as_protected_or_public` y `test_public_route_answers_without_token[POST /pagos/eventos]`).
GREEN, los dos archivos de tests de la fase: `97 passed, 6 warnings`.

Mutantes (uno por uno, `pytest -q` completo, sobre `app/api/routers/payment.py`, restaurado desde una copia del
directorio temporal; al final `cmp` → `RESTORED_IDENTICAL`):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MK1 | `status_code=202` en `@router.post("/eventos", ...)` | `6 failed, 1407 passed, 61 warnings` (los seis del webhook que esperan 200) | igual |
| MK2 | `json.dumps(await request.json()).encode()` en vez de `await request.body()` | `2 failed, 1411 passed, 61 warnings` (`test_the_signature_covers_the_body_exactly_as_it_arrived` y `test_public_route_answers_without_token[POST /pagos/eventos]`) | igual |

`test-sanitizer`, solo como checklist (Ecotur Enterprise Test Standards): ningún mock (el adaptador falso real firma
cada aviso); fábricas de `conftest.py` (`persist_user`, `persist_package`, `make_auth_headers`); nombres y
aserciones en inglés; ninguna aserción sobre texto en español (el 400 se comprueba por código, claves y tipo de
`detail`); cada test comprueba código, estructura del JSON y estado guardado (intentos, reservas vía `/reservas/mias`,
filas de auditoría). El acceso (ruta pública) lo prueba el inventario. Ninguna prueba reescrita.

`ruff check`, `ruff format --check` y `mypy` sobre los cuatro archivos tocados: `All checks passed!`,
`4 files already formatted` y `Success: no issues found in 4 source files`.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0), salida literal:
```
117 files already formatted
All checks passed!
Success: no issues found in 112 source files
Analyzed 78 files, 281 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1866     10    278      6  99.25%
1413 passed, 61 warnings in 146.16s (0:02:26)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Igual a "K GREEN" del plan (`117` · `112` · `78, 281` · `4 kept` · `1413 passed, 61 warnings` ·
`TOTAL 1866 10 278 6 99.25%`) y al criterio de aceptación (`1413 passed`, 99,25 %, 117 archivos, mypy 112). Frente a
la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 · mypy 0 · 4 kept) ninguna cifra baja; frente a J, 12
sentencias más, todas cubiertas (siguen 10 sin cubrir y 6 parciales).

## Residuales
Ninguno nuevo. Ruff y mypy sin errores en todo el repo; nada fuera de la fase.

## Dudas
Ninguna. Lo siguiente es `/implementar BE-16 L`.
