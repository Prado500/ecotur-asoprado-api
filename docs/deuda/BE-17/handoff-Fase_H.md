# Handoff — BE-17 · Fase H (`GET /reservas/`, para admin y superadmin)

- **Commit de la fase:** `6089f8c` — `feat(reservations): add GET /reservas/ for admins, with five filters`
  (mensaje exacto del plan, `plan.md:811-827` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a
  `git commit -F` desde un archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera,
  comparado con `cmp` contra ese archivo: idéntico, 898 bytes).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.
- **Pendiente de David:** el paso **PG3** contra PostgreSQL (después del commit de H; sección "Pasos de David contra
  PostgreSQL" del plan, `plan.md:1091-1125`: el listado del admin, el estado real y el día de creación de Colombia).
  No es parte de esta fase y no se corrió.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `f28764f` (auditoría de G, PASS).
- `current_target` = `Fase_H`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0; refrescado). `Base develop` de `verificacion.md`
  (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `94 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 89 source files` · `Analyzed 65 files, 209 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1203 passed, 53 warnings in 113.19s (0:01:53)` ·
  `TOTAL 1552 10 248 6 99.11%`. Igual que la salida de la fase G; frente a la línea base de `verificacion.md`
  (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/schemas/reservation.py`: import de `ReservationStatusFilter`; `ReservationFilters(PageQuery)` (`cedula`,
  `service_id` con `gt=0`, `status`, `date_from`, `date_to`, `created_from`, `created_to`, todos opcionales;
  `check_ranges` con `_check_order` para los dos rangos) y `AdminReservationResponse(OwnReservationResponse)` (`cedula`
  y `tourist_deleted_at` con `AliasPath("user", …)`; hereda `service_name`).
- `app/api/routers/reservation.py`: imports de `get_current_admin_user`, `AdminReservationResponse` y
  `ReservationFilters`; `list_reservations` en `GET /` con `response_model=list[AdminReservationResponse]` y
  `dependencies=[Depends(get_current_admin_user)]`, que delega en `matching_reservations` y arma cada fila con `_shown`.
- `app/main.py`: `field_dict` gana `status`, `created_from` y `created_to`.
- `tests/test_route_guards.py`: `ProtectedRoute("GET", "/reservas/", "admin")` en `PROTECTED_ROUTES`.
- `tests/test_reservation_listing.py`: import de `app`; `ANSWER_KEYS` y 6 funciones nuevas, 11 casos HTTP.

Método: el bloque `~~~~diff` del Anexo H (`plan.md:3763-4089`, 327 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los cinco archivos coincide con las líneas `index` del Anexo
(`54dd8a2`, `1934adc`, `16bdccb`, `2613af1`, `4be3f97`). `git -c core.autocrlf=false apply --check -v` con
`--include="tests/*"` y con `--exclude="tests/*"`, sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). Después, `git hash-object` de los cinco = las líneas `index` de destino (`f72ba32`,
`4a3b971`, `4b27bee`, `18cb2a2`, `3137970`), y `git diff HEAD~1 HEAD` del commit comparado con `diff` contra el bloque
extraído: idéntico. Ningún archivo tocado lleva `\r` (0 en los cinco). Ningún archivo de la fase se editó con
`Edit`/`Write`: el hook de `ruff` no los tocó.

## TDD

- **RED** (solo los dos archivos de `tests/`), `python -m pytest -q -p no:cacheprovider`:
  `15 failed, 1202 passed, 53 warnings in 108.15s (0:01:48)`. Lo que el plan espera (fila "H RED (E1)"). Los 11 HTTP
  fallan con `assert 405 == 200` / `assert 405 == 422` (`<Response [405 Method Not Allowed]>`: sin la ruta, `GET
  /reservas/` es 405); los otros cuatro: `test_every_route_is_listed_as_protected_or_public`,
  `test_protected_route_rejects_request_without_token[GET /reservas/]`,
  `test_protected_route_rejects_verification_token_as_bearer[GET /reservas/]` y
  `test_admin_route_rejects_tourist[GET /reservas/]`.
- **GREEN**, los dos módulos (`--no-cov`): `110 passed, 11 warnings in 3.58s`; `tests/test_reservation_listing.py`
  solo: `32 passed` (los 21 de G y los 11 de H).
- **Mutantes MH1–MH3** (criterio de aceptación), cada uno en su copia nueva fuera del repo
  (`%TEMP%\be17h\mut\<mutante>`: los archivos de `git ls-files -z -co --exclude-standard` con la fase aplicada, 503;
  sin `.env`, `venv` ni `.git`; el script se niega a copiar un `.env` y a reutilizar una carpeta, y no borra nada),
  suite completa con `pytest -q -p no:cacheprovider`, cwd y `PYTHONPATH` = la copia, uno tras otro. Antes, una sonda en
  otra copia (`assert False, app.__file__`) imprimió `C:\Users\dalde\AppData\Local\Temp\be17h\mut\probe\app\__init__.py`:
  la copia importa su propio `app`. `diff -r` de cada copia contra el repo: en `app/`, solo la línea mutada; `tests/`,
  idéntico.

| Mutante | Cambio | Resultado |
|---|---|---|
| MH1 | sin `dependencies=[Depends(get_current_admin_user)]` en `GET /reservas/` | muerto, `3 failed, 1214 passed, 58 warnings` (`test_protected_route_rejects_request_without_token[GET /reservas/]`, `test_protected_route_rejects_verification_token_as_bearer[GET /reservas/]`, `test_admin_route_rejects_tourist[GET /reservas/]`) |
| MH2 | sin el campo `tourist_deleted_at` en `AdminReservationResponse` | muerto, `2 failed, 1215 passed, 58 warnings` (`test_an_admin_or_a_superadmin_lists_every_reservation[admin]`, `[superadmin]`) |
| MH3 | sin `_check_order(self.created_from, self.created_to)` | muerto, `1 failed, 1216 passed, 57 warnings` (`test_a_malformed_filter_answers_422[creation-inverted]`) |

  Las tres cifras y los tests citados son los de la tabla del plan (Análisis, punto 10). Ningún cambio en el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock (el reloj sigue siendo el
  `monkeypatch` de `availability_rules.utc_now` del módulo); usuarios, tokens, paquetes y reservas salen de
  `persist_user`, `make_auth_headers`, `persist_package` y `persist_reservation` de `tests/conftest.py` y del fixture
  `platform` del módulo; nombres en inglés; ninguna aserción sobre texto en español (códigos HTTP, claves exactas,
  ids, enumerados, `raw_field` del 422 bajo `detalle`, la clave que define el handler de `app/main.py:111`, y los
  nombres de paquete que el propio test siembra). Caminos: feliz (admin y superadmin listan todo con las claves
  exactas, cada fila con su paquete, los filtros en la cadena de consulta), fallo (cinco 422; 401 sin token y con el
  token de verificación; 403 al turista, del inventario) y borde (la `pending` vencida como `expired`, la cuenta en la
  papelera con `tourist_deleted_at`, el nombre de un paquete inactivo y de uno en la papelera). El OpenAPI fija los
  nueve parámetros opcionales y `live`. No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `6089f8c`)

```
 app/api/routers/reservation.py    |  42 +++++++++-
 app/main.py                       |   3 +
 app/schemas/reservation.py        |  51 ++++++++++++-
 tests/test_reservation_listing.py | 157 ++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py        |   1 +
 5 files changed, 252 insertions(+), 2 deletions(-)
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

Cifras literales: `94 files already formatted` · `All checks passed!` · `Success: no issues found in 89 source files`
· `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1217 passed, 58 warnings in 108.91s (0:01:48)` · `TOTAL 1572 10 248 6 99.12%`. Las 10 líneas sin cubrir son las de
la línea base (`database.py` 31-35, `main.py` 88 —era 85: las tres líneas nuevas de `field_dict` la desplazan—,
`user_repository.py` 95, `user.py` 112 y 126, `tourist_services_service.py` 76 y 352); los dos archivos de `app` con
código nuevo (`reservation.py` del router y de los schemas), sin líneas sin cubrir (entre los
`41 files skipped due to complete coverage`). Avisos: 53 → 58, los cinco casos 422 nuevos (cada 422 emite el
`StarletteDeprecationWarning` de `HTTP_422_UNPROCESSABLE_ENTITY`, `app/main.py:110`; fila S5 del backlog, ya conocida).

Archivos tocados, aparte: `python -m ruff format --check` → `5 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 5 source files`.

Ratchet: tests 1203 → 1217 (+14: 11 HTTP y 3 del inventario), cobertura 99.11 % → 99.12 %, contratos 4 → 4 kept,
ruff 0 → 0, mypy 0 → 0 (89 archivos). Coincide con la fila "H GREEN (E1)" de "Qué medí" del plan (`94 files`, mypy `89`,
`209 dependencies`, `4 kept`, `TOTAL 1572 10 248 6 99.12%`, `1217 passed, 58 warnings`) y con el criterio de
aceptación.

Comandos de la Verificación final en el punto intermedio de H (para quien audite): 1 → `3` (al final, 4); 2 → `26`,
`1`, `4` (al final, 27, 1, 4); 3 → `2` (al final, 3); 4 → `7` (al final, 8); 5 → `1`; 6 → `11` y `6` (al final, 12 y
7); 7 → `41` (como al final); 8 → `0` y `0` (al final, 0 y 4); 9 → `5`; 10 → `1`; 11 → `10` y `0`; 12 → `16` y `0`
(como al final); 13 → `2` y `1`; 14 → `0`; 15 → `3` (al final, 4); 16 → `9` y `13`; 17 → `8` con el comando tal cual
(cuenta también los `.pyc` de `tests/__pycache__`), `4` con `--include=*.py` (el plan mide 5 al final); 21 → `1`, `2`
y `2`; 22 → `0` (la parte de `app/models` y `alembic`).

## Residuales y dudas

- Ninguno nuevo en el código.
- Entorno (no bloqueante): las copias de los mutantes y la sonda siguen en `%TEMP%\be17h\mut`, los registros de RED y
  de la compuerta en `%TEMP%\be17h`, y los dos scripts en `%TEMP%\be17h-scripts`; no se borró nada. Los puede borrar
  David.
- Siguiente fase: `Fase_I` (Anexo I: las cuentas por estado real de BE-18). Antes, el paso **PG3** de David contra
  PostgreSQL.

## PG3 — corrido por David contra PostgreSQL (15 dic 2026, 08:22–08:27)

Añadido por la sesión Mentor a las 08:28, como pide `plan.md:923-924`. David corrió los bloques en `cmd`; la sesión
transcribe las salidas de sus capturas, sin tokens ni claves. **Coincide con lo esperado en `plan.md:1091-1124`.**
`ID` es el paquete 80, `R1` la reserva 14 y `R2` la 15, de PG1 y PG2 (`handoff-Fase_D.md`, `handoff-Fase_F.md`).
Corrido un día después que PG1 y PG2: por eso el filtro de hoy trae solo `R3` y el de ayer, `R2` y `R1`. No probó el
borde del día de creación en Colombia: `hoy_colombia` y `hoy_utc` eran el mismo día.

~~~~
Ventana de cmd de ayer, con ID=80, R1=14 y R2=15; uvicorn reiniciado con el código de H.
Entrada del admin y de T1: [eyJ] y HTTP/1.1 200 OK cada uno.

Comprobación de la base, pedida por David antes de seguir (fuera del plan):

  docker ps --filter name=ecotur_postgres
  CONTAINER ID   IMAGE                COMMAND                  CREATED       STATUS        PORTS                                         NAMES
  605fd044b7e4   postgres:16-alpine   "docker-entrypoint.s…"   2 weeks ago   Up 45 hours   0.0.0.0:5432->5432/tcp, [::]:5432->5432/tcp   ecotur_postgres

  venv\Scripts\python.exe -c "%C%"
  localhost 5432 ecotur_db

  Q "SELECT id, status FROM reservations WHERE id IN (14, 15);"
   id | status
  ----+---------
   14 | expired
   15 | pending
  (2 rows)

  curl -s "http://127.0.0.1:8001/reservas/?service_id=%ID%" (admin)
  [{"id":15,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-11","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T23:12:52.590301Z","created_at":"2026-12-14T23:11:52.588911Z","cedula":"0000000021","tourist_deleted_at":null},{"id":14,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-10","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T22:06:50.833220Z","created_at":"2026-12-14T22:05:50.831956Z","cedula":"0000000011","tourist_deleted_at":null}]

PG3:

  Q "SELECT (now() AT TIME ZONE 'America/Bogota')::date AS hoy_colombia, (now() AT TIME ZONE 'UTC')::date AS hoy_utc;"
   hoy_colombia |  hoy_utc
  --------------+------------
   2026-12-15   | 2026-12-15
  (1 row)

set HOY=2026-12-15
set AYER=2026-12-14

La reserva (POST /reservas/, T1):
  HTTP/1.1 201 Created
  date: Tue, 15 Dec 2026 13:22:57 GMT
  {"id":16,"service_id":80,"cedula":"0000000011","reservation_date":"2027-03-12","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-15T13:23:58.277198Z"}

GET /reservas/?service_id=80&status=pending (admin):
  [{"id":16,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-12","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-15T13:23:58.277198Z","created_at":"2026-12-15T13:22:58.275806Z","cedula":"0000000011","tourist_deleted_at":null}]

GET /reservas/?service_id=80&created_from=2026-12-15&created_to=2026-12-15:
  [{"id":16,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-12","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-15T13:23:58.277198Z","created_at":"2026-12-15T13:22:58.275806Z","cedula":"0000000011","tourist_deleted_at":null}]

GET /reservas/?service_id=80&created_to=2026-12-14:
  [{"id":15,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-11","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T23:12:52.590301Z","created_at":"2026-12-14T23:11:52.588911Z","cedula":"0000000021","tourist_deleted_at":null},{"id":14,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-10","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T22:06:50.833220Z","created_at":"2026-12-14T22:05:50.831956Z","cedula":"0000000011","tourist_deleted_at":null}]

set R3=16
timeout /t 65 /nobreak

GET /reservas/?service_id=80&status=expired:
  [{"id":16,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-12","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-15T13:23:58.277198Z","created_at":"2026-12-15T13:22:58.275806Z","cedula":"0000000011","tourist_deleted_at":null},{"id":15,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-11","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T23:12:52.590301Z","created_at":"2026-12-14T23:11:52.588911Z","cedula":"0000000021","tourist_deleted_at":null},{"id":14,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-10","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T22:06:50.833220Z","created_at":"2026-12-14T22:05:50.831956Z","cedula":"0000000011","tourist_deleted_at":null}]

GET /reservas/?service_id=80&status=live:
  []
~~~~
