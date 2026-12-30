# Handoff BE-105 · Fase E

Commit: `984a65d` `feat(reservations): show a tourist the payments not approved`

**Parada de David.** Falta su ronda ("Lo que tiene que mostrar la ronda", en el plan), después de la auditoría de E. `Fase_F` es la siguiente y no
empieza hasta que la ronda salga como está escrita.

## Archivos tocados
```
 app/api/routers/reservation.py             | 13 +++++--
 app/schemas/reservation_detail.py          | 22 +++++++++++-
 app/services/reservation_detail_service.py | 22 +++++++++---
 tests/test_reservation_detail.py           | 48 +++++++++++++++++++++----
 tests/test_reservation_detail_service.py   | 57 ++++++++++++++++++++++++------
 5 files changed, 138 insertions(+), 24 deletions(-)
```

- `app/services/reservation_detail_service.py`: `OwnReservationDetail` gana `unapproved_payments`, las filas `declined`, `voided` y `error` de las que ya
  se leían. Los tres estados están nombrados en una constante, `_NOT_APPROVED`: un estado nuevo no entra solo en la lista. Sin otra consulta.
- `app/schemas/reservation_detail.py`: DTO nuevo `UnapprovedPaymentResponse` (`gateway_transaction_id`, que admite nulo, y `status`), y la lista en
  `OwnReservationDetailResponse`, sin valor por defecto.
- `app/api/routers/reservation.py`: `get_own_reservation` arma la lista. En los tres archivos, los docstrings.
- `tests/test_reservation_detail_service.py`: dos tests nuevos y cuatro que ganan la lista, tres de ellos con otro nombre porque el suyo dejó de ser cierto:

  | Antes | Ahora |
  |---|---|
  | `test_a_confirmed_reservation_without_payments_has_an_empty_list` | `test_a_confirmed_reservation_without_payments_has_both_lists_empty` |
  | `test_a_tourist_sees_the_approval_and_not_the_refusal_of_the_same_reference` | `test_a_refusal_and_an_approval_of_the_same_reference_go_each_to_its_list` |
  | `test_a_tourist_sees_no_payment_that_was_not_approved` (`pending`, `voided`, `error`) | `test_a_payment_that_was_not_approved_is_only_in_its_own_list` (`declined`, `voided`, `error`); `pending` pasa a `test_an_attempt_without_a_result_is_in_neither_list` |

- `tests/test_reservation_detail.py`: un test nuevo (un rechazo guardado sin id de transacción sale como `null`, no como 500) y tres que ganan la lista.
  `ADMIN_KEYS` ya no sale de `OWN_KEYS`: las dos salen de `LISTED_KEYS`, y las claves del admin son las mismas de antes.

## Evidencia
Arranque: árbol limpio en `46b874d`; `current_target` = `Fase_E`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `4a19778`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1977 passed, 0 failed | 1997 passed, 0 failed | 2000 passed, 0 failed |
| Cobertura | 99,55 % | 99,55 % | 99,55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 139 archivos | 0 errores en 139 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y el código sin tocar:
```
FAILED tests/test_reservation_detail.py::test_a_refusal_and_an_approval_read_by_the_tourist_and_by_an_admin
FAILED tests/test_reservation_detail.py::test_an_attempt_without_a_result_shows_its_empty_fields_to_an_admin
FAILED tests/test_reservation_detail.py::test_a_refusal_stored_without_its_transaction_goes_out_as_null
FAILED tests/test_reservation_detail.py::test_the_contract_requires_the_lists_and_bounds_the_id
FAILED tests/test_reservation_detail_service.py::test_a_tourist_reads_their_reservation_with_its_package_and_themselves
FAILED tests/test_reservation_detail_service.py::test_a_confirmed_reservation_without_payments_has_both_lists_empty
FAILED tests/test_reservation_detail_service.py::test_a_refusal_and_an_approval_of_the_same_reference_go_each_to_its_list
FAILED tests/test_reservation_detail_service.py::test_a_payment_that_was_not_approved_is_only_in_its_own_list[declined]
FAILED tests/test_reservation_detail_service.py::test_a_payment_that_was_not_approved_is_only_in_its_own_list[voided]
FAILED tests/test_reservation_detail_service.py::test_a_payment_that_was_not_approved_is_only_in_its_own_list[error]
FAILED tests/test_reservation_detail_service.py::test_an_attempt_without_a_result_is_in_neither_list
FAILED tests/test_reservation_detail_service.py::test_the_payments_not_approved_come_by_id
12 failed, 23 passed, 2 warnings in 2.30s
```
Los del servicio, `AttributeError: 'OwnReservationDetail' object has no attribute 'unapproved_payments'`; los de la ruta, la clave que falta. GREEN:
`35 passed, 2 warnings in 1.84s`.

Por archivo (los cinco): `ruff check`, `All checks passed!`; `mypy`, `Success: no issues found in 5 source files`.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
144 files already formatted
All checks passed!
Success: no issues found in 139 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2327      8    358      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
2000 passed, 129 warnings in 106.49s (0:01:46)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Lo que ya cubrían tests que no cambian: la reserva ajena, en 404 y con el mismo cuerpo que la que no existe
(`test_another_tourist_reservation_answers_as_one_that_does_not_exist`), y una sola lectura de pagos por detalle, con su `ORDER BY`
(`test_both_details_ask_postgresql_for_the_payments_by_id`). `test_the_payments_not_approved_come_by_id` no prueba el orden por sí solo, porque SQLite
devuelve las filas por `id` sin pedírselo: lo prueba junto con ese último.

De la "Verificación final" del plan, con el commit hecho: la 4 da los tres archivos (el servicio, el schema y el router); la 5, sin salida; la 6, 21; la 7,
sin salida.

`test-sanitizer`, solo como checklist: sin mocks; usuarios, paquetes, reservas y cabeceras salen de las fábricas; nombres en inglés; ninguna aserción sobre
texto en español.

## Residuales
Ninguno nuevo. Siguen sin medir, para la ronda: el detalle contra el PostgreSQL de David, y que Wompi abra la dirección y añada `?id=…&env=test` detrás del
número.

## Dudas
Ninguna.
