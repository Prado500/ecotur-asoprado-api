# Handoff — BE-17 · Fase F (`GET /reservas/mias`, solo para turistas)

- **Commit de la fase:** `a2d87a9` — `feat(reservations): add GET /reservas/mias for the tourist's reservations`
  (mensaje exacto del plan, `plan.md:730-747` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a
  `git commit -F` desde un archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera,
  comparado con `cmp` contra ese archivo: idéntico, 922 bytes).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.
- **Pendiente de David:** el paso **PG2** contra PostgreSQL (después del commit de F; sección "Pasos de David contra
  PostgreSQL" del plan). No es parte de esta fase y no se corrió.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `18403e0` (auditoría de E, PASS).
- `current_target` = `Fase_F`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0, refrescado). `Base develop` de `verificacion.md`
  (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `93 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 88 source files` · `Analyzed 65 files, 206 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1165 passed, 49 warnings in 105.58s (0:01:45)` ·
  `TOTAL 1491 10 228 6 99.07%`. Igual que la salida de la fase E; frente a la línea base de `verificacion.md`
  (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/schemas/reservation.py`: `PageQuery` (`limit` 20, de 1 a 100; `offset` ≥ 0), `OwnReservationsQuery(PageQuery)`
  (`group`, `upcoming` por defecto) y `OwnReservationResponse` (DTO de salida sobre `BaseModel`, `from_attributes`,
  con `created_at` y `service_name` leído con `AliasPath("service", "name")`; sin cédula ni id de la cuenta); import
  de `ReservationGroup`.
- `app/api/routers/reservation.py`: `_shown` (el DTO con el estado real de `ListedReservation` en lugar del de la
  columna, ADR-0024) y `GET /reservas/mias` (`list_own_reservations`) con `TouristDep` y
  `Annotated[OwnReservationsQuery, Query()]`; docstring del módulo; imports `Annotated`, `Query`,
  `ListedReservation`, los dos DTO nuevos.
- `app/main.py`: `field_dict` gana `"group": "grupo"`.
- `tests/test_route_guards.py`: `ProtectedRoute("GET", "/reservas/mias", "tourist")` en `PROTECTED_ROUTES` y
  `("GET", "/reservas/mias"): 200` en `_TOURIST_PAST_TOURIST_GUARD` (con su comentario).
- `tests/test_own_reservations.py`: 9 funciones HTTP nuevas (12 casos con el parametrizado de los 422) y
  `ANSWER_KEYS`, `CREATED`, `_instant`; import de `app`. 1165 → 1182 (+12 de este módulo, +5 del inventario).

Método: el bloque `~~~~diff` del Anexo F (`plan.md:2849-3239`, 391 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los cinco archivos coincide con las líneas `index` del Anexo
(`3ab306e`, `27b8f69`, `6934544`, `5200ad0`, `f65f8d2`). `git -c core.autocrlf=false apply --check -v` con
`--include="tests/*"` y con `--exclude="tests/*"`, sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). `git diff` de los cinco archivos comparado con `diff` contra el bloque extraído,
antes del commit: idéntico, líneas `index` incluidas (`54dd8a2`, `1934adc`, `16bdccb`, `7d72293`, `4be3f97`). Ningún
archivo tocado lleva `\r` (contado byte a byte: 0 en los cinco).

## TDD

- **RED** (solo los dos archivos de `tests/`), `python -m pytest -q`:
  `18 failed, 1164 passed, 49 warnings in 102.92s (0:01:42)`. Lo que el plan espera (fila "F RED (E1)"). Las 18 caen
  por la ruta inexistente: 16 con `assert 404 == …` (200, 401, 403, 422), `KeyError: '/reservas/mias'` (OpenAPI) y el
  inventario (`test_every_route_is_listed_as_protected_or_public`). Ningún error de fixture.
- **GREEN**, los dos módulos solos (`--no-cov`): `99 passed, 10 warnings in 2.65s`.
- **Mutantes MF1–MF3** (criterio de aceptación), cada uno en su copia fuera del repo (`%TEMP%\be17f-mut\<mutante>`,
  los archivos de `git ls-files -co --exclude-standard` con la fase aplicada: sin `.env`, sin `venv` ni `.git`; el
  script se negaba a copiar un `.env` y no borra nada), suite completa con `pytest -q`, uno tras otro. Antes, una sonda
  en otra copia (`assert False, app.__file__`) imprimió
  `C:\Users\dalde\AppData\Local\Temp\be17f-mut\probe\app\__init__.py`: la copia importa su propio `app`. `diff -r`
  de `app/` y `tests/` de cada copia contra el repo antes de mutar: idénticos; después, solo la línea mutada. (Al
  copiar, `tar` no encontró un HTML de `docs/archive/auditorias/` cuyo nombre lleva tilde y git lo cita; no lo lee
  ningún test.)

| Mutante | Cambio | Resultado |
|---|---|---|
| MF1 | `list_own_reservations` con `tourist: UserDep` (y `UserDep` importado) | muerto, `2 failed, 1180 passed, 53 warnings` (`test_tourist_route_rejects_admin_and_superadmin[GET /reservas/mias-admin]` y `[…-superadmin]`) |
| MF2 | `_shown` devuelve `answer.model_validate(row.reservation)` (el estado de la columna) | muerto, `1 failed, 1181 passed, 53 warnings` (`test_the_expired_group_shows_the_real_status`) |
| MF3 | `OwnReservationsQuery.group` por defecto `ReservationGroup.past` | muerto, `5 failed, 1177 passed, 53 warnings` (`test_a_tourist_reads_an_upcoming_reservation_with_its_creation`, `test_each_row_shows_the_name_of_its_own_package`, `test_an_inactive_package_or_one_in_the_recycle_bin_still_gives_its_name`, `test_without_a_group_the_upcoming_ones_answer`, `test_limit_and_offset_cut_the_page`) |

  Las tres cifras y los tests citados son los de la tabla del plan (Análisis, punto 10). Ningún cambio en el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock (el reloj es el
  `monkeypatch` de `availability_rules.utc_now` del módulo, de la fase E); turistas, paquetes, reservas y cabeceras
  salen de `persist_user`, `persist_package`, `persist_reservation` y `make_auth_headers` de `tests/conftest.py`, y del
  fixture `one_of_each` del módulo; nombres en inglés; ninguna aserción sobre texto en español (ids, enumerados,
  claves, códigos y los nombres de paquete que el propio test siembra); el 422 se afirma contra el contrato real de la
  app, `{"detalle": [{"raw_field": …}]}` (`app/main.py:101-108`), como el resto de la suite. Mutación de estado:
  `test_the_expired_group_shows_the_real_status` relee la fila con `db_session.refresh` y afirma que sigue `pending`.
  Autorización: 401 sin token y con el token de verificación, 403 a admin y superadmin y 200 al turista los da el
  inventario; el aislamiento por cuenta, `test_a_tourist_reads_only_their_own_whatever_the_query` en los cuatro
  grupos. No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `a2d87a9`)

```
 app/api/routers/reservation.py |  54 +++++++++++-
 app/main.py                    |   1 +
 app/schemas/reservation.py     |  61 ++++++++++++-
 tests/test_own_reservations.py | 189 +++++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py     |   4 +-
 5 files changed, 304 insertions(+), 5 deletions(-)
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
· `Analyzed 65 files, 208 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1182 passed, 53 warnings in 104.60s (0:01:44)` · `TOTAL 1507 10 228 6 99.08%`. Las 10 líneas sin cubrir son las de
la línea base (`database.py` 31-35, `main.py` 85 —era 84: `field_dict` gana una línea—, `user_repository.py` 95,
`user.py` 112 y 126, `tourist_services_service.py` 76 y 352); los tres archivos de `app` tocados, sin líneas sin
cubrir (entre los `41 files skipped due to complete coverage`, salvo `main.py` por su línea de siempre). Los 4 avisos
nuevos (49 → 53) son los `StarletteDeprecationWarning` de los cuatro 422 de `test_own_reservations.py`
(`tests/test_own_reservations.py: 4 warnings`; backlog S5), como en D.

Archivos tocados, aparte: `python -m ruff format --check` → `5 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 5 source files`.

Ratchet: tests 1165 → 1182 (+17), cobertura 99.07 % → 99.08 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (88
archivos). Coincide con la fila "F GREEN (E1)" de "Qué medí" del plan (`93 files`, mypy `88`, `208 dependencies`,
`4 kept`, `TOTAL 1507 10 228 6 99.08%`, `1182 passed, 53 warnings`) y con el criterio de aceptación.

Comandos de la Verificación final en el punto intermedio de F (para quien audite): 1 → `2` (al final, 4); 2 → `25`,
`1`, `4` (al final, 27, 1, 4); 3 → `1` (al final, 3); 4 → `6` (al final, 8); 7 → `27` (al final, 41); 10 → `1`, como
antes; 11 → `8` y `0`, como en E; 12 → `11` y `0` (al final, 16 y 0); 15 → `2` (al final, 4); 16 → `9` y `13`, como
antes; 17 → `3` con `grep -rl --include=*.py` (`conftest.py`, `test_reservation_availability.py`,
`test_own_reservations.py`; el plan mide 5 al final); 21 → `1`, `1` y `2` (al final, 1, 2 y 2); 22 → `0`.

## Residuales y dudas

- Ninguno nuevo en el código.
- Entorno (no bloqueante): al preparar las copias de los mutantes, mi primer script llevaba un `rm -r -f` de la
  carpeta temporal y el clasificador de permisos lo denegó (equivale al `rm -rf` prohibido). No se reintentó de otra
  forma: el script final crea una carpeta nueva y no borra nada. Las copias de `%TEMP%\be17f-mut` siguen ahí; las
  puede borrar David.
- Siguiente fase: `Fase_G` (Anexo G: `ReservationStatusFilter`, `list_matching` con cinco filtros y
  `matching_reservations`). Antes, el paso **PG2** de David contra PostgreSQL.

## PG2 — corrido por David contra PostgreSQL (14 dic 2026, 18:10–18:15)

Añadido por la sesión Mentor a las 18:15, como piden `plan.md:923-924` y el residual de arriba. David corrió los
bloques en `cmd`; la sesión transcribe las salidas de sus capturas, sin tokens ni claves. **Coincide con lo esperado
en `plan.md:1064-1089`.** `ID` es el paquete 80 y `R1` la reserva 14, de PG1 (`handoff-Fase_D.md`).

~~~~
Servidor reiniciado tras el commit de F. En la ventana 1: echo %ID% %R1%  ->  80 14

Entrada de T2:
  echo [%TOKEN:~0,3%]   ->  [eyJ]
  mi-perfil             ->  HTTP/1.1 200 OK

La reserva (POST /reservas/, T2) y sus reservas (GET /reservas/mias):
  HTTP/1.1 201 Created
  date: Mon, 14 Dec 2026 23:11:51 GMT
  {"id":15,"service_id":80,"cedula":"0000000021","reservation_date":"2027-03-11","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T23:12:52.590301Z"}
  [{"id":15,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-11","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T23:12:52.590301Z","created_at":"2026-12-14T23:11:52.588911Z"}]

set R2=15
timeout /t 65 /nobreak

GET /reservas/mias?group=expired:
  [{"id":15,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-11","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T23:12:52.590301Z","created_at":"2026-12-14T23:11:52.588911Z"},{"id":10,"service_id":78,"service_name":"Prueba De Reservas En Postgresql","reservation_date":"2027-02-14","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-12T20:59:01.680687Z","created_at":"2026-12-12T20:58:01.679596Z"},{"id":4,"service_id":78,"service_name":"Prueba De Reservas En Postgresql","reservation_date":"2027-02-10","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-12T20:51:26.907785Z","created_at":"2026-12-12T20:50:26.906340Z"}]

GET /reservas/mias:
  []

Q "SELECT id, status, expires_at <= now() AS vencio FROM reservations WHERE id = %R2%;"
   id | status  | vencio
  ----+---------+--------
   15 | pending | t
  (1 row)

Fuera del plan, añadido por la sesión Mentor:
Q "SELECT id, status FROM reservations WHERE id = %R1%;"
   id | status
  ----+---------
   14 | expired
  (1 row)
~~~~
