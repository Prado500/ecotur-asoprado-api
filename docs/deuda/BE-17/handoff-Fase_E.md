# Handoff — BE-17 · Fase E (las reservas del turista por grupos: modelo, repositorio y servicio)

- **Commit de la fase:** `fc15e20` — `feat(reservations): list a tourist's own reservations by group` (mensaje exacto
  del plan, `plan.md:689-707` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a `git commit -F`
  desde un archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera, comparado con
  `cmp` contra ese archivo: idéntico, 1000 bytes).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.
- **Precondición:** PG1 (después de D) corrido por David y registrado en `2e424fc`. La fase E no usa PostgreSQL; el
  paso siguiente de David es PG2, después de F.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `2e424fc` (PG1 de David).
- `current_target` = `Fase_E`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0, refrescado). `Base develop` de `verificacion.md`
  (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `92 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 87 source files` · `Analyzed 65 files, 204 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1153 passed, 49 warnings in 103.94s (0:01:43)` ·
  `TOTAL 1458 10 220 6 99.05%`. Igual que la salida de la fase D; frente a la línea base de `verificacion.md`
  (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/models/reservation.py`: `ReservationGroup` (`upcoming`, `past`, `cancelled`, `expired`; no se guarda) y la
  relación `service: Mapped[TouristService] = relationship()` (sin `back_populates`, sin columna, sin migración; E1);
  la docstring de `Reservation` la nombra; import de `TouristService`.
- `app/repositories/reservation_repository.py`: `ListedReservation(reservation, status)`; `_window_ended(now)` (escrita
  con `not_(_holds_its_date(now))`), `_expired_in_fact(now)`, `_in_group(group, today, now)`, `_group_order(group)`;
  `list_of_tourist(user_id, group, today, now, *, limit, offset)` con `selectinload(Reservation.service)`; `_listed`
  (una consulta: la fila y el booleano "su plazo terminó", y de ahí el estado real). Imports `NamedTuple`, `Select`,
  `UnaryExpression`, `not_`, `ReservationGroup`.
- `app/services/reservation_service.py`: `own_reservations(tourist, group, *, limit, offset)`, que lee
  `colombia_today()` y `utc_now()` de `availability_rules`; imports `ReservationGroup` y `ListedReservation`.
- `tests/test_own_reservations.py` (nuevo): 12 casos en 8 funciones, contra el servicio de `tests/conftest.py`, con
  las fábricas comunes y el reloj fijado en el 15 dic 2026, mediodía en Bogotá. 1153 → 1165.

Método: el bloque `~~~~diff` del Anexo E (`plan.md:2345-2843`, 499 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los tres archivos existentes coincide con las líneas `index` del
Anexo (`e1eeadb`, `60ca303`, `885a43f`); `tests/test_own_reservations.py` no existía. `git -c core.autocrlf=false
apply --check -v` con `--include="tests/*"` y con `--exclude="tests/*"`, sin error; después
`apply --include="tests/*"` (RED) y `apply --exclude="tests/*"` (GREEN). Con `git add -N` del test nuevo, `git diff`
de los cuatro archivos comparado con `diff` contra el bloque extraído, antes del commit: idéntico, líneas `index`
incluidas (`17c1e7b`, `bd5b7e3`, `5e1aab6`, `5200ad0`). Ningún archivo tocado lleva `\r` (contado byte a byte con
`od` y con Python: 0 en los cuatro; `git ls-files --eol`: `w/lf`).

## TDD

- **RED** (solo `tests/test_own_reservations.py`), `python -m pytest -q`:
  `ImportError: cannot import name 'ReservationGroup' from 'app.models.reservation'` →
  `Interrupted: 1 error during collection`. Con `--continue-on-collection-errors`:
  `1153 passed, 49 warnings, 1 error in 112.80s (0:01:52)`. Lo que el plan espera (fila "E RED (E1)").
- **GREEN**, el módulo solo (`--no-cov`): `12 passed in 0.91s`.
- **Mutantes ME1–ME8** (criterio de aceptación), cada uno en su copia fuera del repo (`%TEMP%\be17e-mut\<mutante>`,
  los archivos de `git ls-files -co --exclude-standard` con la fase aplicada: sin `.env`, sin `venv` ni `.git`; el
  script se negaba a copiar un `.env`), suite completa con `pytest -q`, de cuatro en cuatro en paralelo. Antes, una
  sonda en otra copia (`assert False, app.__file__`) imprimió
  `C:\Users\dalde\AppData\Local\Temp\be17e-mut\probe\app\__init__.py`: la copia importa su propio `app`. `diff -r`
  de cada copia contra `app/` del repo: solo la línea mutada; `tests/` sin diferencias.

| Mutante | Cambio | Resultado |
|---|---|---|
| ME1 (mi primera lectura) | en `_holds_its_date`, `Reservation.expires_at >= now` en vez de `>` | muerto, `8 failed, 1157 passed, 49 warnings` (4 de `test_own_reservations.py` y 4 de lectores anteriores de `_holds_its_date`: `test_package_availability.py` [a-pending-whose-window-ended], `test_reservation_availability.py` [pending-ended-now], `test_reservation_repository.py` `holds_date`[pending-ended-now] y `live_from`) |
| ME1 (la del plan, "ME1b") | en `_window_ended`, `Reservation.expires_at < now` en vez de `not_(_holds_its_date(now))` | muerto, `3 failed, 1162 passed, 49 warnings` (`test_each_reservation_is_in_one_group_and_only_one[expired]`, `test_an_ended_pending_reservation_shows_as_expired_and_stays_pending`, `test_a_pending_reservation_is_upcoming_while_payable[ended-now]`) |
| ME2 | el grupo `expired` por la columna (`Reservation.status == ReservationStatus.expired`) | muerto, `3 failed, 1162 passed, 49 warnings` (`[expired]`, `test_an_ended_pending_…`, `test_a_pending_…[ended-now]`) |
| ME3 | próximas `reservation_date > today`, pasadas `<= today` (hoy es pasada) | muerto, `4 failed, 1161 passed, 49 warnings` (`[upcoming]`, `[past]`, `test_pages_follow_the_order_without_repeating_or_skipping`, `test_today_is_the_date_in_colombia`) |
| ME4 | en `own_reservations`, `availability_rules.utc_now().date()` en vez de `colombia_today()` | muerto, `1 failed, 1164 passed, 49 warnings` (`test_today_is_the_date_in_colombia`) |
| ME5 | `_listed` devuelve `reservation.status` (el de la columna) | muerto, `2 failed, 1163 passed, 49 warnings` (`test_an_ended_pending_…`, `test_a_pending_…[ended-now]`) |
| ME6 | `list_of_tourist` sin `Reservation.user_id == user_id` | muerto, `2 failed, 1163 passed, 49 warnings` (`[upcoming]`, `test_a_tourist_never_reads_another_tourist_reservations`) |
| ME7 | `_group_order` siempre `reservation_date.asc(), id.asc()` | muerto, `4 failed, 1161 passed, 49 warnings` (`[cancelled]`, `[expired]`, `test_an_ended_pending_…`, `test_upcoming_come_soonest_first_and_the_rest_latest_first`) |
| ME8 | `list_of_tourist` sin `.options(selectinload(Reservation.service))` | muerto, `1 failed, 1164 passed, 49 warnings` (`test_each_row_comes_with_its_own_package_loaded`) |

  ME2–ME8 dan las cifras de la tabla del plan (Análisis, punto 10). El texto exacto de ME1 no está en el plan; mi
  primera lectura mutó `_holds_its_date` (código anterior a la fase, que comparten `held_days`, `holds_date` y
  `live_from`) y murió con 8; la variante en `_window_ended`, que es lo que la fase escribe ("`_window_ended(now)`
  escrita con `_holds_its_date`"), reproduce los `3 failed` del plan y los tests que cita. Las dos, muertas. Ningún
  cambio en el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock (el reloj es el
  `monkeypatch` de `availability_rules.utc_now`, como en los módulos de reservas); turistas, paquetes, reservas y el
  servicio salen de `persist_user`, `persist_package`, `persist_reservation` y `reservation_service` de
  `tests/conftest.py`; nombres en inglés; ninguna aserción sobre texto en español (se comparan ids, enumerados y los
  nombres de paquete que el propio test siembra); es un test de servicio, sin JSON. ABAC: no hay política en juego; el
  aislamiento por turista lo cubre `test_a_tourist_never_reads_another_tourist_reservations` (en los cuatro grupos).
  No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `fc15e20`)

```
 app/models/reservation.py                  |  25 +++-
 app/repositories/reservation_repository.py | 138 +++++++++++++++++-
 app/services/reservation_service.py        |  32 ++++-
 tests/test_own_reservations.py             | 222 +++++++++++++++++++++++++++++
 4 files changed, 412 insertions(+), 5 deletions(-)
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

Cifras literales: `93 files already formatted` · `All checks passed!` · `Success: no issues found in 88 source files`
· `Analyzed 65 files, 206 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1165 passed, 49 warnings in 111.73s (0:01:51)` · `TOTAL 1491 10 228 6 99.07%`. Las 10 líneas sin cubrir son las de
la línea base (`database.py` 31-35, `main.py` 84, `user_repository.py` 95, `user.py` 112 y 126,
`tourist_services_service.py` 76 y 352); los tres archivos de `app` tocados, al 100 %. Ningún aviso nuevo (49, como en
D).

Archivos tocados, aparte: `python -m ruff format --check` → `4 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 4 source files`.

Ratchet: tests 1153 → 1165 (+12), cobertura 99.05 % → 99.07 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (88
archivos). Coincide con la fila "E GREEN (E1)" de "Qué medí" del plan (`93 files`, mypy `88`, `206 dependencies`,
`4 kept`, `TOTAL 1491 10 228 6 99.07%`, `1165 passed, 49 warnings`) y con el criterio de aceptación.

Comandos de la Verificación final en el punto intermedio de E (para quien audite): 6 → repositorio `10`, servicio `5`
(al final, 12 y 7); 9 → `5`, como antes; 10 → `1`, como antes; 11 → `8` y `0` (al final, 10 y 0); 13 → `2` y `1`,
como antes; 14 → `0`; 16 → `9` y `13`, como antes; 17 → `6` con `grep -rl` en el árbol de trabajo, de los que 3 son
`.pyc` de `tests/__pycache__`: en fuentes, `conftest.py`, `test_reservation_availability.py` y
`test_own_reservations.py` (el plan mide 5 al final, en copias sin caché); 21 → `1`, `1` y `0` (`service_name` llega en
F); 22 → `0`.

## Residuales y dudas

- Ninguno nuevo en el código.
- Para el plan (no bloqueante): la tabla de mutantes describe ME1 solo por su efecto ("una `pending` que vence ahora
  sigue pagable (`<`)"). La versión que reproduce sus `3 failed` muta `_window_ended`; la que muta `_holds_its_date`
  mata 8. Arriba están las dos.
- Siguiente fase: `Fase_F` (Anexo F: `GET /reservas/mias`, `PageQuery`, `OwnReservationsQuery`,
  `OwnReservationResponse` con `service_name`); después, el paso PG2 de David contra PostgreSQL.
