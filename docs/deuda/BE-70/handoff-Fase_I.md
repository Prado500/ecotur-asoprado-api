# Handoff — BE-70 · Fase I (el servicio: vencer, insertar y auditar en una transacción)

- **Commit de la fase:** `c96c213` — `feat(reservations): book a package for a tourist in one transaction`
  (el mensaje exacto del plan, `plan.md:720-744`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico salvo la línea vacía final que añade `git log --format=%B`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `1da7d95` (auditoría de la fase H, PASS).
- `current_target` = `Fase_I`. La fase no tiene precondición "Antes de empezar".
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `86 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 81 source files` · `Analyzed 62 files, 170 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1048 passed, 40 warnings in 44.69s` · `TOTAL 1320 10 198 6 98.95%` ·
  `Compuerta superada.` Igual que la salida de la fase H (`handoff-Fase_H.md`); ruff 0 y mypy 0.

## Archivos tocados

- `app/schemas/reservation.py` (nuevo): `ReservationCreate` (`service_id > 0`, `reservation_date`) y
  `ReservationResponse` (DTO de salida sobre `BaseModel`, `from_attributes`, `cedula` leída con
  `AliasPath("user", "cedula")`; P5).
- `app/services/reservation_service.py` (nuevo): `ReservationService.create_reservation` en el orden de P4 (404 →
  400 → 409 del paquete → 409 de la espera → vencer e insertar → 409 de su reserva sin pagar → 409 de la fecha), con
  la transacción de P2 (`UnitOfWork`, `stage_transaction`) y la traducción de la colisión tras `rollback()`. El
  paquete se busca con `get_service_by_id(data.service_id)`, sin `include_deleted=True` (P3 b).
- `tests/test_reservation_service.py` (nuevo): los 29 tests de la fase (16 funciones; cuatro parametrizadas con 8, 5,
  2 y 2 casos, y doce sin parametrizar), sobre la base de la suite y sin dobles.

Método: el bloque `~~~~diff` del Anexo I (`plan.md:3088-3827`, 740 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Antes de la compuerta, `apply -R --check` del mismo Anexo sin error: el árbol
era exactamente el Anexo. Ningún cambio fuera del Anexo.

`git show --stat c96c213`:

```
 app/schemas/reservation.py          |  52 ++++
 app/services/reservation_service.py | 164 ++++++++++++
 tests/test_reservation_service.py   | 506 ++++++++++++++++++++++++++++++++++++
 3 files changed, 722 insertions(+)
```

## TDD

- RED, solo el archivo de tests aplicado, `pytest -q`: `E   ModuleNotFoundError: No module named
  'app.schemas.reservation'` · `ERROR tests/test_reservation_service.py` · `Interrupted: 1 error during collection` ·
  `1 error in 0.63s`. Con `--continue-on-collection-errors`: `1048 passed, 40 warnings, 1 error in 43.17s` (lo que
  espera el plan).
- GREEN: `tests/test_reservation_service.py` → `29 passed in 0.79s`; la compuerta de abajo.
- **Mutantes del criterio**, uno a uno en el árbol de trabajo (antes del commit), con copia de respaldo en el
  scratchpad restaurada después de cada uno; cada mutación es un reemplazo de texto que el script exige único
  (`count == 1`) en `app/services/reservation_service.py`; `pytest -q -p no:cacheprovider` completo. Columna
  "Fallan": los tests que cayeron, contados de las líneas `FAILED`:

  | Mutante | Cambio aplicado | Fallan | Tests que lo matan |
  |---|---|---|---|
  | MI1 | el bucle del barrido recorre `()` en vez de `expire_overdue(now)` | 3 | `test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires`, `test_a_failed_audit_write_stores_neither_the_reservation_nor_the_expiries[with-an-expiry]` |
  | MI2 | `continue` antes de `stage_transaction` en el barrido | 2 | `test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires` |
  | MI3 | `performed_by=SYSTEM_ACTOR` → `cedula` | 2 | los dos de MI2 |
  | MI4 | `unit_of_work.commit()` antes de auditar el `CREATE` | 1 | `test_a_failed_audit_write_stores_neither_the_reservation_nor_the_expiries[alone]` |
  | MI5 | `rollback()` → `pass` | 5 | `test_a_tourist_with_a_payable_pending_cannot_book_another`, `test_the_tourist_own_pending_answers_before_a_taken_date`, `test_a_date_held_by_another_tourist_cannot_be_booked[by-a-payable-pending]`, `[by-a-confirmed-one]`, `test_a_refusal_the_service_cannot_name_rolls_back_and_is_raised` |
  | MI6 | pregunta primero por la fecha (`not holds_date(...) and has_unpaid(...)`) | 1 | `test_the_tourist_own_pending_answers_before_a_taken_date` |
  | MI7 | `expired_unpaid >= limit` → `>` | 3 | `test_a_tourist_who_let_reservations_expire_unpaid_waits[three-in-the-last-hours]`, `[a-limit-of-one]`, `test_an_ended_pending_that_nobody_expired_counts_for_the_wait` |
  | MI8 | ventana de la espera fija, `timedelta(hours=24)` | 1 | `test_a_tourist_who_let_reservations_expire_unpaid_waits[a-window-of-one-hour]` |
  | MI9 | `get_service_by_id(..., include_deleted=True)` | 1 | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[in-the-recycle-bin]` |
  | MI10 | `if not package.is_available:` → `if False:` | 1 | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[inactive]` |
  | MI11 | `if not offers_day(...)` → `if False:` | 3 | `[outside-the-windows]`, `[date-ranges-without-windows]`, `[always-with-windows]` |
  | MI12 | `check_reservation_day(...)` → `pass` | 3 | `[today]`, `[past]`, `[horizon-plus-one]` |
  | MI13 | `include_deleted=True` y `or package.deleted_at is not None` en la condición del inactivo | 1 | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[in-the-recycle-bin]` |
  | MI14 | plazo fijo, `timedelta(minutes=30)` | 1 | `test_the_payment_window_is_a_setting` |
  | MI15 | `now = datetime.now(UTC)` (el reloj real) | 8 | `test_a_tourist_books_a_package_for_tomorrow`, `test_the_payment_window_is_a_setting`, `test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `…_waits[three-in-the-last-hours]`, `…_waits[a-limit-of-one]`, `test_an_ended_pending_that_nobody_expired_counts_for_the_wait`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires`, `test_a_failed_audit_write_…[with-an-expiry]` |
  | MI16 | `today = utc_now().date()` (hoy en UTC) | 1 | `test_today_is_the_date_in_colombia` |
  | MI17 | `performed_by=cedula` del `CREATE` → `SYSTEM_ACTOR` | 3 | `test_a_tourist_books_a_package_for_tomorrow`, `test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires` |
  | MI18 | `if holds_date(...)` → `if True:` | 1 | `test_a_refusal_the_service_cannot_name_rolls_back_and_is_raised` |

  Los dieciocho muertos, con los mismos conteos y tests que la tabla del plan (`plan.md:403-420`). El script corrió
  pytest con `-q` dos veces (`-qq`), y esa salida no trae la línea de resumen (`N failed, M passed`): los conteos son
  las líneas `FAILED` únicas de cada corrida. Tras el último, `cmp` entre la copia de respaldo y el archivo:
  idénticos; `apply -R --check` del Anexo pasó.
- `test-sanitizer`, como checklist: sin mocks (repositorios reales sobre la sesión del test; la auditoría falla de
  verdad con `DROP TABLE audit_logs` y el rechazo sin índice lo da un disparador de SQLite); los usuarios salen de
  `persist_user`; nombres en inglés; las aserciones comparan el JSON del DTO, estados por id, filas de auditoría
  completas (entidad, id, acción, autor, cambios) y el tipo de cada excepción; ningún texto en español afirmado.
  Caminos felices, de fallo y de borde, como fija el plan. Nada que reescribir.

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0. Bloque RESUMEN literal:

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

Cifras literales: `89 files already formatted` · `All checks passed!` · `Success: no issues found in 84 source files`
· `Analyzed 64 files, 188 dependencies.` · `Contracts: 4 kept, 0 broken.` · `1077 passed, 40 warnings in 42.77s` ·
`TOTAL 1387 10 212 6 99.00%`.

Contra el criterio de aceptación del plan (`1077 passed`, 99,00 %, mypy 84) y la fila "I GREEN" de "Qué medí":
coincide. Ratchet: cobertura 99,00 % ≥ 98,95 % (fase H) y ≥ 98,89 % (verificación); contratos 4 kept = 4; ruff 0 y
mypy 0 en los totales.

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m mypy` sobre los tres →
`Success: no issues found in 3 source files`.

Medidas de la Verificación final del plan que esta fase completa:
- `grep -rn "\.commit(" app/repositories | wc -l` → `7` (sin cambio); en `app/services`, una línea:
  `reservation_service.py:163`, `await self.unit_of_work.commit()` (punto 13).
- `rollback(` en `app/` → 3 líneas: la definición y su cuerpo en `unit_of_work.py` y la llamada del servicio,
  `reservation_service.py:140` (punto 14).
- `include_deleted` en `reservation_service.py` → `0` (punto 25, P3 b).
- `ReservationStatus.pending` en `app/` fuera del repositorio de reservas → una línea,
  `app/services/reservation_service.py:132` (el alta), la misma que midió la sesión Mentor (E1, P1).

## Residuales

- Ninguno.

## Dudas y siguiente paso

- Ninguna duda. Siguiente fase: `Fase_J` (`current_target`).
