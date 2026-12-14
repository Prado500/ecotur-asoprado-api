# Handoff — BE-17 · Fase C (el calendario en el servicio, sin escribir)

- **Commit de la fase:** `623d716` — `feat(reservations): compute the open days of a package without writing`
  (mensaje exacto del plan, `plan.md:608-627` sin la sangría de dos espacios, con el trailer `Co-Authored-By`;
  `git log -1 --format=%B` comparado con `diff`: solo difiere la línea vacía final que añade `git log`).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `7bed502`.
- `current_target` = `Fase_C`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0, refrescado). `Base develop` de `verificacion.md`
  (única entrada): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `91 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1124 passed, 45 warnings in 118.04s (0:01:58)` ·
  `TOTAL 1430 10 214 6 99.03%`. Igual que la salida de la fase B (handoff B, fila "B GREEN (E1)" del plan); frente a
  la línea base de `verificacion.md` (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/repositories/reservation_repository.py`: `held_days(service_id, first_day, last_day, now)`, solo las fechas que
  ocupa una reserva viva (`_holds_its_date`), sin cargar ningún turista.
- `app/services/reservation_service.py`: `available_days(service_id, date_from, date_to)`; la docstring del módulo
  nombra BE-17 y ADR-0031; el import gana `date`. No llama a `expire_overdue`, no confirma, no audita.
- `tests/conftest.py`: fixtures `persist_package` (con `name` opcional, E1), `persist_reservation` (B16) y
  `reservation_service` (el servicio sobre la sesión del test), con sus imports.
- `tests/test_reservation_availability.py` (nuevo): 19 casos.

Método: el bloque `~~~~diff` del Anexo C (`plan.md:1632-2062`, 431 líneas) extraído a un archivo fuera del repo;
`git -c core.autocrlf=false apply --check` con `--include="tests/*"` y con `--exclude="tests/*"`, sin error; después
`apply --include="tests/*"` (RED) y `apply --exclude="tests/*"` (GREEN). `git diff` del árbol (con
`git add -N` para el archivo nuevo) comparado con `diff` contra el bloque extraído, antes del commit: idéntico, líneas
`index` incluidas (`e0bd775..60ca303`, `925a708..885a43f`, `3f9dea2..82e15d7`, `0000000..f7b0942`). Ningún archivo
lleva `\r`.

## TDD

- **RED** (solo `tests/conftest.py` y `tests/test_reservation_availability.py`), `python -m pytest -q`:
  `19 failed, 1124 passed, 45 warnings in 124.25s (0:02:04)`. Los 19 caen por
  `AttributeError: 'ReservationService' object has no attribute 'available_days'` (19 líneas `E`, ninguna otra
  causa). Lo que el plan espera.
- **GREEN**, el módulo solo: `19 passed in 0.38s`.
- **Mutantes MC1–MC7** (criterio de aceptación), cada uno en su copia fuera del repo
  (`%TEMP%\be17c-mut\<mutante>`, los archivos de `git ls-files -co --exclude-standard`: sin `.env`, sin `venv` ni
  `.git`), suite completa con `pytest -q`, uno tras otro. Antes, una sonda en otra copia (`assert False, app.__file__`)
  imprimió `C:\Users\dalde\AppData\Local\Temp\be17c-mut\probe\app\__init__.py`: la copia importa su propio `app`.

| Mutante | Cambio | Resultado |
|---|---|---|
| MC1 | `held_days` sin `_holds_its_date(now)` (cualquier reserva ocupa) | `4 failed, 1139 passed` (`[pending-ended-now]`, `[expired]`, `[cancelled]` y `test_the_query_marks_nothing_and_audits_nothing`) |
| MC2 | `held_days` por la columna: `Reservation.status.in_([_PENDING, ReservationStatus.confirmed])` | `2 failed, 1141 passed` (`[pending-ended-now]` y `test_the_query_marks_nothing_and_audits_nothing`) |
| MC3 | `available_days` sin `if not package.is_available: return []` | `1 failed, 1142 passed` (`test_an_inactive_or_malformed_package_has_no_open_day[inactive]`) |
| MC4 | `get_service_by_id(service_id, include_deleted=True)` | `1 failed, 1142 passed` (`test_a_package_in_the_recycle_bin_is_not_found_as_one_that_does_not_exist`) |
| MC5 | `expire_overdue(utc_now())` y `unit_of_work.commit()` antes de `held_days` | `1 failed, 1142 passed` (`test_the_query_marks_nothing_and_audits_nothing`) |
| MC6 | `held_days` sin `Reservation.service_id == service_id` | `1 failed, 1142 passed` (`test_a_reservation_of_another_package_holds_nothing_here`) |
| MC7 | `bookable_span(utc_now().date(), …)` en vez de `colombia_today()` | `1 failed, 1142 passed` (`test_today_is_the_date_in_colombia`) |

  Todos muertos, con las cifras y los tests de la tabla del plan (Análisis, punto 10). Ningún cambio en el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock (el reloj es el
  `monkeypatch` de `availability_rules.utc_now`, como en los demás módulos de reservas); paquetes, reservas, usuarios y
  servicio salen de las fábricas de `tests/conftest.py`; nombres en inglés; ninguna aserción sobre texto en español (la
  papelera compara el `detail` de dos excepciones entre sí, no contra un literal); camino feliz, cinco estados, tres
  rangos fuera, quince años, inactivo y dos mal formados, papelera e id desconocido, y el hoy de Colombia. No aplica
  ABAC (el calendario no pasa por una política de acceso). No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `623d716`)

```
 app/repositories/reservation_repository.py |  23 ++++
 app/services/reservation_service.py        |  41 +++++-
 tests/conftest.py                          | 116 ++++++++++++++++-
 tests/test_reservation_availability.py     | 203 +++++++++++++++++++++++++++++
 4 files changed, 380 insertions(+), 3 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento (sin `DLL load failed` ni bloqueo de
Application Control; mypy sin `--soft`). Bloque RESUMEN literal:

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

Cifras literales: `92 files already formatted` · `All checks passed!` · `Success: no issues found in 87 source files`
· `Analyzed 65 files, 200 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1143 passed, 45 warnings in 132.61s (0:02:12)` · `TOTAL 1443 10 218 6 99.04%`. Las 10 líneas sin cubrir son las
de la línea base (`database.py` 31-35, `main.py` 82, `user_repository.py` 95, `user.py` 112 y 126,
`tourist_services_service.py` 76 y 352).

Archivos tocados, aparte: `python -m ruff format --check` → `4 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 4 source files`.

Ratchet: tests 1124 → 1143 (+19), cobertura 99.03 % → 99.04 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (87
archivos). Coincide con la fila "C GREEN (E1)" de "Qué medí" del plan (`92 files`, mypy `87`, `200 dependencies`,
`4 kept`, `TOTAL 1443 10 218 6 99.04%`, `1143 passed, 45 warnings`).

## Residuales y dudas

- Ninguno. `available_days` no la llama ninguna ruta todavía (fuera de alcance: fase D).
- Los cinco archivos de tests con fábrica propia no se tocaron (B16).
- Siguiente fase: `Fase_D` (Anexo D: `GET /servicios/{service_id}/disponibilidad`, pública).
