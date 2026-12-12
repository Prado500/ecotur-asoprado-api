# Handoff — BE-70 · Fase H (el repositorio de reservas, sin `commit()`)

- **Commit de la fase:** `9ef117d` — `feat(reservations): add the reservation repository, without commit`
  (el mensaje exacto del plan, `plan.md:683-697`, con el trailer `Co-Authored-By`; comparado con `diff` contra el
  texto del plan: idéntico salvo la línea vacía final que añade `git log --format=%B`).
- **Rama:** `item/be-70`. Ejecutado el 12 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `82f1992` (auditoría de la fase G, PASS).
- `current_target` = `Fase_H`. La fase no tiene precondición "Antes de empezar".
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md`: `0f34c7c`.
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `84 files already formatted` ·
  `All checks passed!` · `Success: no issues found in 79 source files` · `Analyzed 61 files, 167 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `1032 passed, 40 warnings in 31.76s` · `TOTAL 1290 10 198 6 98.92%` ·
  `Compuerta superada.` Igual que la salida de la fase G (`handoff-Fase_G.md`); ruff 0 y mypy 0.

## Archivos tocados

- `app/repositories/reservation_repository.py` (nuevo): `_holds_its_date(now)` (la definición única de reserva viva,
  ADR-0028) y `ReservationRepository` con `add` (`flush`, sin `commit`), `expire_overdue` (`UPDATE … RETURNING`),
  `has_unpaid`, `holds_date`, `count_expired_unpaid` y `live_from` (con `selectinload` del turista).
- `tests/test_reservation_repository.py` (nuevo): los 16 tests de la fase (9 funciones, dos de ellas parametrizadas
  con 4 y 5 casos).

Método: el bloque `~~~~diff` del Anexo H (`plan.md:2637-3082`, 446 líneas) extraído a un archivo del scratchpad;
`git -c core.autocrlf=false apply --check` sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Antes de la compuerta, `apply -R --check` del mismo Anexo sin error: el árbol
era exactamente el Anexo. Ningún cambio fuera del Anexo.

`git show --stat 9ef117d`:

```
 app/repositories/reservation_repository.py | 157 ++++++++++++++++
 tests/test_reservation_repository.py       | 277 +++++++++++++++++++++++++++++
 2 files changed, 434 insertions(+)
```

## TDD

- RED, solo el archivo de tests aplicado, `pytest -q`: `E   ModuleNotFoundError: No module named
  'app.repositories.reservation_repository'` · `ERROR tests/test_reservation_repository.py` · `Interrupted: 1 error
  during collection` · `1 error in 0.45s`. Con `--continue-on-collection-errors`: `1032 passed, 40 warnings, 1 error in
  31.52s` (lo que espera el plan).
- GREEN: `tests/test_reservation_repository.py` → `16 passed in 0.36s`; la compuerta de abajo.
- **Mutantes del criterio**, uno a uno en el árbol de trabajo (antes del commit), con copia de respaldo en el
  scratchpad y restaurada después de cada uno; cada mutación es un reemplazo de texto que el script exige único
  (`count == 1`) en el archivo; `pytest -q -p no:cacheprovider` completo:

  | Mutante | Cambio aplicado | Resultado | Test que lo mata |
  |---|---|---|---|
  | MH1 | `_holds_its_date`: `expires_at > now` → `>=` | `2 failed, 1046 passed` | `test_holds_date_sees_only_live_reservations[pending-ended-now]`, `test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist` |
  | MH2 | `expire_overdue`: `expires_at <= now` → `<` | `2 failed, 1046 passed` | `test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else`, `test_expire_overdue_leaves_a_payable_pending_and_commits_nothing` |
  | MH3 | `expire_overdue`: `status == _PENDING` → `status.in_([_PENDING, confirmed])` | `1 failed, 1047 passed` | `test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else` |
  | MH4 | `has_unpaid` sin `expires_at > now` | `1 failed, 1047 passed` | `test_has_unpaid_sees_only_a_payable_pending[pending-ended-now]` |
  | MH5 | `count_expired_unpaid`: `expires_at > since` → `>=` | `1 failed, 1047 passed` | `test_count_expired_unpaid_counts_the_ended_windows_of_the_last_hours` |
  | MH6 | `count_expired_unpaid` cuenta también `confirmed` | `1 failed, 1047 passed` | `test_count_expired_unpaid_counts_the_ended_windows_of_the_last_hours` |
  | MH7 | `live_from` sin `.options(selectinload(Reservation.user))` | `1 failed, 1047 passed` | `test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist` |
  | MH8 | `live_from`: `reservation_date >= first_day` → `>` | `1 failed, 1047 passed` | `test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist` |

  Los ocho muertos, con los mismos tests y conteos de la tabla del plan (`plan.md:395-402`). Tras el último, `cmp`
  entre la copia de respaldo y el archivo: idénticos; `apply -R --check` del Anexo pasó.
- `test-sanitizer`, como checklist: sin mocks (sesión real de la suite); los usuarios salen de `persist_user`; nombres
  en inglés; las aserciones comparan ids, estados, conteos y booleanos con `is`, y la cédula del turista cargado;
  ningún texto en español afirmado. Caminos felices, de fallo (el índice rechaza en `add`) y de borde (`expires_at`
  igual a ahora, bordes de la ventana, estados que no cuentan), como fija el plan. Nada que reescribir.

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

Cifras literales: `86 files already formatted` · `All checks passed!` · `Success: no issues found in 81 source files`
· `Analyzed 62 files, 170 dependencies.` · `Contracts: 4 kept, 0 broken.` · `1048 passed, 40 warnings in 46.01s` ·
`TOTAL 1320 10 198 6 98.95%`.

Contra el criterio de aceptación del plan (`1048 passed`, 98,95 %, mypy 81): coincide. Ratchet: cobertura 98,95 % ≥
98,92 % (fase G) y ≥ 98,89 % (verificación); contratos 4 kept = 4; ruff 0 y mypy 0 en los totales.

`grep -rn "\.commit(" app/repositories | wc -l` → `7` (los mismos de la fase G); `reservation_repository.py` no tiene
ninguno.

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m mypy` sobre los dos →
`Success: no issues found in 2 source files`.

## Residuales

- Ninguno.

## Dudas y siguiente paso

- Ninguna duda. Siguiente fase: `Fase_I` (`current_target`).
