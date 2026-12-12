# Handoff — BE-70 · Fase K (`PUT /servicios/{id}` dice qué reservas vivas quedaron fuera)

- **Commit de la fase:** `b4ae22f` — `feat(services): tell which live reservations a package edit left outside`
  (el mensaje exacto del plan, `plan.md:805-821`, con el trailer `Co-Authored-By`, escrito a un archivo y pasado con
  `git commit -F`).
- **Contrato:** Fase K de `docs/deuda/BE-70/plan.md` (líneas 789-822) y su Anexo K (líneas 4393-4826), aprobado en E2.
- **Estado de los pasos de David:** P2 corrido antes de esta fase (bitácora `docs/bitacora/2026-12-12.md`, tramo
  "Paso P2 de David", commit `ea9a5cf`). **P3 va ahora, después de este commit, y lo corre David**; esta sesión no lo
  corrió.

## Ritual de arranque

- `git status --short` limpio; `git log --oneline -1` → `ea9a5cf`. `current_target` = `Fase_K`.
- Línea base: `Base develop` de `verificacion.md:193` = `0f34c7c`. `git fetch origin` correcto;
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Vigente.
- Compuerta antes de tocar nada: exit 0 · `91 files already formatted` · `All checks passed!` · mypy
  `Success: no issues found in 86 source files` · `Analyzed 65 files, 197 dependencies.` · `Contracts: 4 kept, 0
  broken.` · `Documentación coherente` · `TOTAL 1407 10 214 6 99.01%` · `1103 passed, 45 warnings` ·
  `Compuerta superada.` Igual que la fila "J GREEN" del plan y que el handoff de J.

## Cómo se aplicó

Bloque del Anexo K extraído de `plan.md` (líneas 4396-4825, sin las dos líneas `~~~~`) a
`…\scratchpad\be70-K.diff` (430 líneas). `git apply --check` de las dos mitades sin error.

1. **RED:** `git -c core.autocrlf=false apply --include="tests/*"` → `pytest -q -p no:cacheprovider`:
   `10 failed, 1101 passed, 45 warnings` (esperado por el plan: `10 failed, 1101 passed`). Los diez:
   - `test_shortening_a_window_tells_which_reservations_it_left_outside`
   - `test_a_confirmed_reservation_left_outside_is_listed_and_by_date`
   - `test_a_reservation_that_holds_no_date_ahead_of_this_package_is_not_listed[a-pending-whose-window-ended]`,
     `[expired]`, `[cancelled]`, `[a-day-before-today]`, `[of-another-package]`
   - `test_an_edit_that_keeps_the_windows_still_lists_what_was_left_outside`
   - `test_switching_to_always_leaves_no_reservation_outside`
   - `tests/test_services.py::test_be19_update_with_only_the_old_key_changes_nothing`
2. **GREEN:** `git -c core.autocrlf=false apply --exclude="tests/*"`. Después de los mutantes,
   `git apply -R --check` del Anexo sin error: el árbol es el Anexo, sin retoques.

## Archivos tocados (`git show --stat --format= b4ae22f`)

```
 app/api/routers/service.py          |  29 ++++--
 app/schemas/service.py              |  36 ++++++-
 app/services/reservation_service.py |  27 +++++
 tests/test_package_availability.py  | 196 +++++++++++++++++++++++++++++++-----
 tests/test_services.py              |   4 +-
 5 files changed, 261 insertions(+), 31 deletions(-)
```

Los cinco que nombra la fase; ninguno más.

- `app/schemas/service.py`: `ReservationLeftOutside` (`id`, `cedula` por `AliasPath("user", "cedula")`,
  `reservation_date`, `status`) y `ServiceUpdateResponse(ServiceDetailResponse)` con `reservations_left_outside`.
- `app/services/reservation_service.py`: `ReservationService.reservations_left_outside(package)`: `live_from` desde
  `colombia_today()` con `utc_now()`, filtrado por `not offers_day(...)`; no escribe.
- `app/api/routers/service.py`: `modificar_paquete` recibe `get_reservation_service`, declara
  `response_model=ServiceUpdateResponse` y arma la respuesta después de la edición (ADR-0024).
- Tests: el de `:395-427` reescrito (A10) más 8 casos nuevos con `_hold` y `_reservation_rows`; `UPDATE_KEYS` y
  `UPDATE_RESPONSE_KEYS`.

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, exit 0)

```
=== mypy ===
Success: no issues found in 86 source files
...
Analyzed 65 files, 200 dependencies.
...
Contracts: 4 kept, 0 broken.
...
TOTAL                                       1422     10    214      6  99.02%

41 files skipped due to complete coverage.
Required test coverage of 92.0% reached. Total coverage: 99.02%
1111 passed, 45 warnings in 47.96s
--- pytest + cobertura: OK en 51.1s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Además: `91 files already formatted`, `All checks passed!`, `Documentación coherente (...)`.

| Medida | Antes (J) | Después (K) | Plan (K GREEN) |
|---|---|---|---|
| pytest | 1103 passed, 45 warnings | **1111 passed, 45 warnings** | 1111 passed, 45 warnings |
| Cobertura | 99.01 % | **99.02 %** | 99.02 % |
| mypy | 0 en 86 | **0 en 86** | 86 |
| import-linter | 4 kept, 197 dependencies | **4 kept, 200 dependencies** | 4 kept, 200 |
| ruff format / check | 91 / 0 | **91 / 0** | 91 |

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `ruff format --check` →
`5 files already formatted`; `python -m mypy` de los tres de `app/` → `Success: no issues found in 3 source files`.

Criterio de aceptación: compuerta en 0 con `1111 passed`, 99,02 %, mypy 86 — cumplido.

## Mutantes del criterio

Uno a uno sobre el árbol de trabajo antes del commit, con copia de respaldo en el scratchpad restaurada después de
cada uno; cada mutación es un reemplazo que el script exige único (`count == 1`); `pytest -q -p no:cacheprovider`
completo. Al terminar, `git diff --stat` idéntico al de antes y `apply -R --check` del Anexo sin error.

| Mutante | Cambio aplicado | Resultado | Tests que lo matan |
|---|---|---|---|
| MK1 | `if not availability_rules.offers_day(` → `if True or not availability_rules.offers_day(` (lista todas las vivas) | `2 failed, 1109 passed` | `test_shortening_a_window_tells_which_reservations_it_left_outside`, `test_switching_to_always_leaves_no_reservation_outside` |
| MK2 | `live_from(package.id, availability_rules.colombia_today().replace(year=2000), now)` (también las de antes de hoy) | `1 failed, 1110 passed` | `test_a_reservation_that_holds_no_date_ahead_of_this_package_is_not_listed[a-day-before-today]` |

MK1 y MK2 muertos, con los tests que nombra el plan (Análisis, punto 8).

## `test-sanitizer` (solo como checklist)

Sin mocks (nada externo que simular); usuarios con `persist_user`; las reservas sembradas con el ayudante local
`_hold`, como dicta el Anexo; nombres en inglés; ninguna aserción sobre texto en español; código HTTP, estructura del
JSON (`set(answer) == UPDATE_KEYS` y la lista exacta) y estado (`_reservation_rows(db_session) == before`, ninguna
reserva tocada); por el camino feliz, cinco bordes parametrizados más dos de edición. No se reescribió nada.

## Residuales

- Ninguno nuevo.

## Dudas y siguiente paso

- Ninguna duda. **Después de este commit va el paso P3 de David contra PostgreSQL** (plan, "Pasos de David"); lo
  corre David, no esta sesión. Siguiente fase: `Fase_L` (`current_target`).
