# Handoff BE-16 · Fase H (punto de corte)

Commit: `4518d7d` `feat(payments): add POST /reservas/{reservation_id}/pagos for tourists`

## Archivos tocados
`app/schemas/payment.py` (nuevo), `app/api/dependencies.py`, `app/api/routers/reservation.py`,
`tests/test_route_guards.py`, `tests/test_payment_start_route.py` (nuevo): los cinco de la fase.

```
 app/api/dependencies.py           |  45 ++++++++
 app/api/routers/reservation.py    |  52 +++++++++-
 app/schemas/payment.py            |  30 ++++++
 tests/test_payment_start_route.py | 210 ++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py        |  11 +-
 5 files changed, 343 insertions(+), 5 deletions(-)
```

## Cómo se aplicó
El bloque `diff` del Anexo H (líneas 4007-4452 de `plan.md`, sin las cercas) se extrajo con `sed -n` a un archivo del
scratchpad, fuera del repo. `git -c core.autocrlf=false apply --check` lo aceptó entero. RED:
`git apply --include='tests/*'`; GREEN: `git apply --exclude='tests/*'`. Ninguna otra edición. Byte a byte:
`git apply --reverse --check` del Anexo pasó antes del commit (`REVERSE_OK`, también después de restaurar los
mutantes), y `git diff HEAD~1 HEAD` de los cinco archivos, sin las líneas `index`, es idéntico al Anexo sin ellas
(`diff` vacío → `IDENTICAL`). Ningún blob del commit lleva `\r` (`git cat-file -p HEAD:<archivo> | grep -c $CR` → 0 en
los cinco).

Commits entre G y H que no son de ninguna fase (`f3af857`, `21e9fee`, `7fef46a`): los de la enmienda E5. No tocan
ninguno de los cinco archivos de H; el Anexo aplicó encima sin cambios (E5, notas 4 y 6).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_H`; `git fetch origin` OK;
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a la salida de la fase G y a E5, nota 4): 1354 passed, 60 warnings,
99.22 % (`TOTAL 1792 10 264 6`), ruff format 112 files, ruff check 0, mypy 0 en 107, import-linter 76 files / 264
deps, 4 kept / 0 broken.

RED (solo los tests), igual al esperado por el plan (`15 failed, 1355 passed, 60 warnings`):
```
FAILED tests/test_payment_start_route.py::test_a_tourist_starts_paying_a_pending_reservation
FAILED tests/test_payment_start_route.py::test_a_second_call_answers_200_with_the_attempt_that_waits
FAILED tests/test_payment_start_route.py::test_after_a_result_the_next_call_answers_201_with_a_new_attempt
FAILED tests/test_payment_start_route.py::test_the_contract_documents_both_answers
FAILED tests/test_payment_start_route.py::test_a_reservation_that_cannot_be_paid_answers_409[window-ended]
FAILED tests/test_payment_start_route.py::test_a_reservation_that_cannot_be_paid_answers_409[paid]
FAILED tests/test_payment_start_route.py::test_a_reservation_that_cannot_be_paid_answers_409[inactive-package]
FAILED tests/test_payment_start_route.py::test_a_reservation_that_cannot_be_paid_answers_409[package-in-the-recycle-bin]
FAILED tests/test_payment_start_route.py::test_a_reservation_id_that_is_not_a_number_answers_422
FAILED tests/test_payment_start_route.py::test_the_amount_is_the_reservations_frozen_price
FAILED tests/test_route_guards.py::test_every_route_is_listed_as_protected_or_public
FAILED tests/test_route_guards.py::test_protected_route_rejects_request_without_token[POST /reservas/{reservation_id}/pagos]
FAILED tests/test_route_guards.py::test_protected_route_rejects_verification_token_as_bearer[POST /reservas/{reservation_id}/pagos]
FAILED tests/test_route_guards.py::test_tourist_route_rejects_admin_and_superadmin[POST /reservas/{reservation_id}/pagos-admin]
FAILED tests/test_route_guards.py::test_tourist_route_rejects_admin_and_superadmin[POST /reservas/{reservation_id}/pagos-superadmin]
15 failed, 1355 passed, 60 warnings in 40.14s
```
(10 de los 11 de la ruta y 5 del inventario; el de la reserva de otro turista pasa sin la ruta, como dice el plan.)
GREEN, los dos archivos de tests: `97 passed, 7 warnings in 2.01s`.

Mutantes (uno por uno, `pytest -q` completo, sobre `app/api/routers/reservation.py`, restaurado desde una copia del
scratchpad; `sha1sum -c` después → `app/api/routers/reservation.py: OK`):

| Mutante | Cambio | Medido | Plan |
|---|---|---|---|
| MH1 | `tourist: UserDep` (e importado) en lugar de `TouristDep` | `2 failed, 1368 passed, 61 warnings` (`test_tourist_route_rejects_admin_and_superadmin[...-admin]`, `[...-superadmin]`) | igual |
| MH2 | `status_code=status.HTTP_200_OK` en el decorador | `5 failed, 1365 passed, 61 warnings` | igual |
| MH3 | `if False:` en lugar de `if not started.created:` (201 siempre) | `1 failed, 1369 passed, 61 warnings` (`test_a_second_call_answers_200_with_the_attempt_that_waits`) | igual |

Archivos tocados (`./venv/Scripts/python.exe -m ruff check`, `ruff format --check`, `mypy` sobre los cinco):
`All checks passed!` · `5 files already formatted` · `Success: no issues found in 5 source files`.

`test-sanitizer`, solo como checklist ("Ecotur Enterprise Test Standards"): usuarios, paquetes, reservas y cabeceras
salen de las fábricas de `tests/conftest.py` (`persist_user`, `persist_package`, `persist_reservation`,
`make_auth_headers`); ningún mock (la ruta usa el adaptador falso real, sin red); commit antes de cada petición
(fábricas y `db_session.commit()`); aserciones sobre código HTTP, claves y valores del JSON, filas guardadas y
auditoría; ninguna sobre texto en español (el 409 solo comprueba que `detail` es `str`); nombres en inglés. Ninguna
prueba reescrita.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
114 files already formatted
All checks passed!
Success: no issues found in 109 source files
Analyzed 77 files, 274 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1813     10    266      6  99.23%
Required test coverage of 92.0% reached. Total coverage: 99.23%
1370 passed, 61 warnings in 44.99s
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Igual a "H GREEN = punto de corte" del plan (línea 95) y al criterio de aceptación (línea 880): `1370 passed, 61
warnings`, 99,23 %, 114 archivos, mypy 109. Frente a la fase G: +16 tests, cobertura 99,22 → 99,23 %, las 10
sentencias sin cubrir siguen siendo 10; ruff 0, mypy 0, 4 kept. El aviso de más (60 → 61) es S5, el 422 nuevo, como
anticipa el plan.

## Verificación final en el punto de corte
Comandos de la sección "Verificación final" del plan, sobre el árbol tras el commit de H:

| # | Medido | Plan (en el corte) |
|---|---|---|
| 1 | 535 | 535 (E5, nota 5; el cuerpo del plan dice 530) |
| 2 | 7 | 7 |
| 3 | 2 líneas (`reservation_repository.py:257` expired, `reservation_service.py:162` pending) | 2 |
| 4 | 1 línea (`reservation_service.py:162`) | 1 |
| 5 | 3 | 3 |
| 6 | 51 | 51 |
| 7 | 20 | 20 |
| 8 | `alembic/versions/b16d2a7c4e91_payment_attempts.py`; 0 | la migración nueva; 0 |
| 9 | 0 | 0 |
| 10 | 2 | 2 |
| 11 | 16 | 16 |
| 12 | 2 y 2 | 2 y 2 |
| 13 | 0 | 0 |
| 14 | 1 | 1 |
| 15 | 0 | 0 |
| 16 | 4 | 4 |
| 17 | 1 | 1 |
| 18 | la compuerta de arriba | 1370 passed, 99,23 %, 114, 109 |
| 19 | 30 (app 14, tests 10, alembic 1, docs 2, `.env.example`, `conftest.py`, `pyproject.toml`) | 30 |
| 20 | 0 | 0 |
| 21 | no corrido: `alembic heads` en el repo lee `DATABASE_URL` del `.env`, que no se toca | `b16d2a7c4e91 (head)` |
| 22 | 4 | 4 |

## Residuales
Ninguno nuevo. Sin excepciones de dominio nuevas ni cambios de esquema en esta fase.

## Dudas
Ninguna. Punto de corte (B8): el PR puede salir aquí (P10; pasos PG0 a PG3, los dos "Pagar" a la vez de PG4 y
PG-fin). Siguiente, si sigue el ítem: fase I.
