# Handoff — BE-70 · Fase J (`POST /reservas/`, solo para turistas)

- **Commit de la fase:** `77e8337` — `feat(reservations): add POST /reservas/ for tourist accounts only`
  (el mensaje exacto del plan, `plan.md:766-786`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico salvo la línea vacía final que añade `git log --format=%B`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `d0bede0` (auditoría de la fase I, PASS).
- `current_target` = `Fase_J`. La fase no tiene precondición "Antes de empezar".
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `89 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 84 source files` · `Analyzed 64 files, 188 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1077 passed, 40 warnings` · `TOTAL 1387 10 212 6 99.00%` · `Compuerta superada.`
  Igual que la salida de la fase I (`handoff-Fase_I.md`) y que la fila "I GREEN" del plan; ruff 0 y mypy 0.

## Archivos tocados

- `app/api/routers/reservation.py` (nuevo): `POST /` → `create_reservation`, `response_model=ReservationResponse`,
  201, con `TouristDep` y `get_reservation_service`.
- `app/api/dependencies.py`: `get_reservation_service` (una sesión para los tres repositorios y la `UnitOfWork`,
  `Settings` inyectados), `get_current_tourist_user` (403 a cualquier rol que no sea `tourist`) y `TouristDep`.
- `app/main.py`: `include_router(reservation.router, prefix="/reservas", tags=["Reservas"])` y `service_id` y
  `reservation_date` en `field_dict`.
- `tests/test_route_guards.py`: el guard `"tourist"` en `ProtectedRoute`, la fila `POST /reservas/`, `TOURIST_ROUTES`,
  `_TOURIST_PAST_TOURIST_GUARD` y dos tests (admin y superadmin → 403; turista → 422 con el cuerpo vacío).
- `tests/test_reservations.py` (nuevo): 21 casos HTTP (el 201 exacto con su fila y su auditoría, el plazo desde
  `Settings` sobrescritos, verificado y sin verificar, 11 rechazos, la papelera frente al id inexistente, 4 casos 422
  y el OpenAPI).

Método: el bloque `~~~~diff` del Anexo J (`plan.md:3833-4390`) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Antes del commit, `apply -R --check` del mismo Anexo sin error: el árbol era
exactamente el Anexo. Ningún cambio fuera del Anexo.

`git show --stat 77e8337`:

```
 app/api/dependencies.py        |  55 ++++++++
 app/api/routers/reservation.py |  32 +++++
 app/main.py                    |   5 +-
 tests/test_reservations.py     | 291 +++++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py     |  54 +++++++-
 5 files changed, 432 insertions(+), 5 deletions(-)
```

## TDD

- RED, solo los tests aplicados, `pytest -q -p no:cacheprovider`: `25 failed, 1078 passed, 40 warnings in 43.78s`
  (lo que espera el plan). Fallan los 19 casos de `test_reservations.py` que no esperan 404, y 6 de
  `test_route_guards.py`: `test_every_route_is_listed_as_protected_or_public`,
  `test_protected_route_rejects_request_without_token[POST /reservas/]`,
  `test_protected_route_rejects_verification_token_as_bearer[POST /reservas/]`,
  `test_tourist_route_rejects_admin_and_superadmin[POST /reservas/-admin]` y `[...-superadmin]`,
  `test_tourist_route_lets_tourist_through[POST /reservas/]`. Pasan sin la ruta `[unknown-package]` e
  `[in-the-recycle-bin]`, como dice el plan.
- GREEN: la compuerta de abajo.

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0 (corrida sobre el árbol que se commiteó: `apply -R
--check` del Anexo sin error después de los mutantes). Bloque RESUMEN literal:

```
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Cifras literales: `91 files already formatted` · `All checks passed!` · `Success: no issues found in 86 source files`
· `Analyzed 65 files, 197 dependencies.` · `Contracts: 4 kept, 0 broken.` · `1103 passed, 45 warnings in 45.11s` ·
`TOTAL 1407 10 214 6 99.01%`.

Contra el criterio de aceptación del plan (`1103 passed`, 99,01 %, mypy 86, `45 warnings`) y la fila "J GREEN" de
"Qué medí": coincide. Los 5 warnings nuevos son el `StarletteDeprecationWarning` de los 422 (`HTTP_422_UNPROCESSABLE_ENTITY`,
backlog S5). Ratchet: cobertura 99,01 % ≥ 99,00 % (fase I) y ≥ 98,89 % (verificación); contratos 4 kept = 4; ruff 0
y mypy 0 en los totales.

Sobre los cinco archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m ruff format --check` →
`5 files already formatted`; `python -m mypy` → `Success: no issues found in 5 source files`.

Medidas de la Verificación final del plan que esta fase completa:
- Punto 2: los seis archivos nuevos de código y migración → `6`.
- Punto 4: `grep -c "include_router" app/main.py` → `4`.
- Punto 6: `grep -c "^async def get_current\|Dep = Annotated" app/api/dependencies.py` → `8`.
- Punto 7: `grep -c "Literal\[\|_TOURIST_PAST" tests/test_route_guards.py` → `5`.

## Mutantes del criterio

Uno a uno en el árbol de trabajo (antes del commit), con copia de respaldo en el scratchpad restaurada después de
cada uno; cada mutación es un reemplazo de texto que el script exige único (`count == 1`); `pytest -q -p
no:cacheprovider` completo. Al terminar, `git diff --stat` idéntico al de antes y `apply -R --check` del Anexo sin
error.

| Mutante | Cambio aplicado | Resultado | Tests que lo matan |
|---|---|---|---|
| MJ1 | en `get_current_tourist_user`, `if current_user.role != UserRole.tourist:` → `if False:` | `2 failed, 1101 passed` | `test_tourist_route_rejects_admin_and_superadmin[POST /reservas/-admin]`, `[...-superadmin]` |
| MJ2 | la ruta con `UserDep` en vez de `TouristDep` (import y parámetro) | `2 failed, 1101 passed` | los mismos dos |
| MJ3 | la factoría pasa `get_settings()` en vez de los `Settings` inyectados | `1 failed, 1102 passed` | `test_the_payment_window_comes_from_the_settings` |
| MJ5 | sin los dos nombres nuevos de `field_dict` | **vivo**, `1103 passed, 45 warnings` | ninguno (declarado en el plan: solo cambia un texto en español del 422, que AGENTS §5 prohíbe afirmar) |
| MJ6 | el servicio busca con `include_deleted=True` y lanza un `NotFoundError` propio con otro texto para la papelera | `1 failed, 1102 passed` | `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist` |

MJ1–MJ3 y MJ6 muertos; MJ5 vivo y declarado: lo que pide el criterio de aceptación. MJ6 tocó
`app/services/reservation_service.py` solo durante su corrida; `git diff --quiet` de ese archivo, limpio antes del
commit.

## `test-sanitizer` (solo como checklist)

Sobre `tests/test_reservations.py` y lo nuevo de `tests/test_route_guards.py`: sin mocks (nada externo que simular);
usuarios y tokens con `persist_user` y `make_auth_headers` (los paquetes y las reservas sembradas usan ayudantes
locales del archivo, como dicta el Anexo); nombres en inglés; ninguna aserción sobre texto en español (`detail` se
comprueba como `str`; `detalle` es la clave del 422 que ya emite `app/main.py`); el 403 de admin y superadmin cubierto.
La sobrescritura de `get_settings` la limpia el `app.dependency_overrides.clear()` del fixture `client`. No se reescribió
nada.

## Residuales

- Ninguno nuevo. MJ5 vivo, declarado por el plan.

## Dudas y siguiente paso

- Ninguna duda. **Después de este commit va el paso P2 de David contra PostgreSQL** (plan, "Pasos de David",
  con las correcciones de E1 a P2.1, P2.5 y P2.6). Siguiente fase: `Fase_K` (`current_target`).
