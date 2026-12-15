# Handoff — BE-17 · Fase D (`GET /servicios/{service_id}/disponibilidad`, pública)

- **Commit de la fase:** `62643e0` — `feat(services): add the public calendar of a package` (mensaje exacto del
  plan, `plan.md:648-664` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a `git commit -F`
  desde un archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera, comparado con
  `cmp` contra ese archivo: idéntico, 915 bytes).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `ef683b3` (auditoría de C).
- `current_target` = `Fase_D`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0, refrescado). `Base develop` de `verificacion.md`
  (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `92 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 87 source files` · `Analyzed 65 files, 200 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1143 passed, 45 warnings in 109.87s (0:01:49)` ·
  `TOTAL 1443 10 218 6 99.04%`. Igual que la salida de la fase C (fila "C GREEN (E1)" del plan); frente a la línea
  base de `verificacion.md` (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/schemas/reservation.py`: `_check_order(first, last)` (la reusan F, H y J) y `AvailabilityQuery` (`date_from`,
  `date_to`, obligatorios; rango invertido → `ValueError` en un `model_validator`); la docstring del módulo nombra
  BE-17; imports `Self` y `model_validator`.
- `app/api/routers/service.py`: `read_availability` en `public_router`,
  `@public_router.get("/{service_id}/disponibilidad", response_model=list[date])`, con
  `query: Annotated[AvailabilityQuery, Query()]`; delega en `ReservationService.available_days`. Imports `date`,
  `Annotated`, `Query` y `AvailabilityQuery`.
- `app/main.py`: `field_dict` gana `"date_from"` y `"date_to"`.
- `tests/test_route_guards.py`: la ruta en `PUBLIC_ROUTES` y `("GET", "/servicios/{service_id}/disponibilidad"): 422`
  en `_ANONYMOUS_ON_PUBLIC_ROUTE`.
- `tests/test_reservation_availability.py`: 9 casos nuevos en 7 funciones (`test_a_malformed_range_answers_422` con
  tres parámetros): 8 HTTP y el del OpenAPI; import `app.main.app`. Con el caso nuevo del inventario
  (`test_public_route_answers_without_token[GET /servicios/{service_id}/disponibilidad]`), 10: 1143 → 1153.

Método: el bloque `~~~~diff` del Anexo D (`plan.md:2068-2339`, 272 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los cinco archivos coincide con las líneas `index` del Anexo
(`6d1d5bf`, `ed870e4`, `18f3c8a`, `f7b0942`, `8c79741`). `git -c core.autocrlf=false apply --check -v` con
`--include="tests/*"` y con `--exclude="tests/*"`, sin error; después `apply --include="tests/*"` (RED) y
`apply --exclude="tests/*"` (GREEN). `git diff` del árbol comparado con `diff` contra el bloque extraído, antes del
commit: idéntico, líneas `index` incluidas. Ningún archivo tocado lleva `\r`.

## TDD

- **RED** (solo `tests/test_reservation_availability.py` y `tests/test_route_guards.py`), `python -m pytest -q`:
  `10 failed, 1143 passed, 45 warnings in 106.00s (0:01:46)`. Lo que el plan espera. Caen 7 de los 8 HTTP y el del
  OpenAPI de `test_reservation_availability.py` (404 de una ruta que no existe; `KeyError` en el OpenAPI) y, del
  inventario,
  `test_every_route_is_listed_as_protected_or_public` y
  `test_public_route_answers_without_token[GET /servicios/{service_id}/disponibilidad]`.
  `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist` pasa sin la ruta, como dice el plan (los dos
  reciben el 404 de una ruta inexistente).
- **GREEN**, los dos módulos solos (`--no-cov`): `98 passed, 9 warnings in 2.72s`.
- **Mutantes MD1–MD3** (criterio de aceptación), cada uno en su copia fuera del repo
  (`%TEMP%\be17d-mut\<mutante>`, los archivos de `git ls-files -co --exclude-standard` con la fase aplicada: sin
  `.env`, sin `venv` ni `.git`), suite completa con `pytest -q`, uno tras otro. Antes, una sonda en otra copia
  (`assert False, app.__file__`) imprimió `C:\Users\dalde\AppData\Local\Temp\be17d-mut\probe\app\__init__.py`: la
  copia importa su propio `app`. `diff -r` de cada copia contra `app/` del repo: solo la línea mutada.

| Mutante | Cambio | Resultado |
|---|---|---|
| MD1 | `@admin_router.get("/{service_id}/disponibilidad", …)` en vez de `@public_router` (la ruta detrás del guard de admin) | `9 failed, 1144 passed, 45 warnings` (los 8 HTTP de `test_reservation_availability.py`, la papelera incluida, y `test_public_route_answers_without_token[GET /servicios/{service_id}/disponibilidad]`) |
| MD2 | `AvailabilityQuery.check_order` sin `_check_order(self.date_from, self.date_to)` (un rango invertido se acepta) | `1 failed, 1152 passed, 48 warnings` (`test_a_malformed_range_answers_422[inverted]`) |
| MD3 | `field_dict` sin `"date_from"` ni `"date_to"` | **vivo**: `1153 passed, 49 warnings` |

  MD1 y MD2 muertos y MD3 vivo, con las cifras de la tabla del plan (Análisis, punto 10: `9 failed`, `1 failed` y
  `1153 passed, 49 warnings`). MD3 es el vivo declarado: solo cambia un texto en español del 422, que AGENTS §5
  prohíbe afirmar. Ningún cambio en el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock (el reloj es el
  `monkeypatch` de `availability_rules.utc_now` del módulo, de la fase C); paquetes, reservas y usuarios salen de las
  fábricas de `tests/conftest.py` y la petición del fixture `client`, sin token; nombres en inglés; ninguna aserción
  sobre texto en español: el 404 compara los cuerpos de la papelera y del id desconocido entre sí y sus claves
  (`{"detail"}`), y los 422 afirman `raw_field` dentro de `detalle`, la clave del handler de validación
  (`app/main.py`); `tourist.cedula not in response.text` busca un número, no un texto. Camino feliz, el B1 por HTTP,
  inactivo, papelera e id desconocido, tres 422, quince años y el contrato OpenAPI. No aplica ABAC (ruta pública, sin
  política de acceso). No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `62643e0`)

```
 app/api/routers/service.py             |  30 ++++++++-
 app/main.py                            |   2 +
 app/schemas/reservation.py             |  41 +++++++++++-
 tests/test_reservation_availability.py | 111 +++++++++++++++++++++++++++++++++
 tests/test_route_guards.py             |   2 +
 5 files changed, 183 insertions(+), 3 deletions(-)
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
· `Analyzed 65 files, 204 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1153 passed, 49 warnings in 137.13s (0:02:17)` · `TOTAL 1458 10 220 6 99.05%`. Las 10 líneas sin cubrir son las
de la línea base (`database.py` 31-35, `main.py` 84 —era 82: `field_dict` crece dos líneas—, `user_repository.py`
95, `user.py` 112 y 126, `tourist_services_service.py` 76 y 352). Los 4 avisos nuevos son el
`StarletteDeprecationWarning` de `HTTP_422_UNPROCESSABLE_ENTITY` (`backlog S5`): `test_reservation_availability.py`
3 (era 0) y `test_route_guards.py` 6 (eran 5), según el resumen de avisos de las dos corridas.

Archivos tocados, aparte: `python -m ruff format --check` → `5 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 5 source files`.

Ratchet: tests 1143 → 1153 (+10), cobertura 99.04 % → 99.05 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (87
archivos). Coincide con la fila "D GREEN (E1)" de "Qué medí" del plan (`92 files`, mypy `87`, `204 dependencies`,
`4 kept`, `TOTAL 1458 10 220 6 99.05%`, `1153 passed, 49 warnings`) y con el criterio de aceptación.

Comandos de la Verificación final en el punto intermedio de D (para quien audite): 2 → `24` decoradores de ruta en los
routers (eran 23); 4 → `4` líneas del inventario (eran 2); 5 → `1`; 15 → `1` modelo de consulta; 12 → `8`, como
antes (D no añade cédula ni id); 13 → `2` y `1`, como antes; 16 → `9`, como antes.

## Residuales y dudas

- Ninguno nuevo. MD3 vivo, como declara el plan (solo cambia un texto en español del 422, que AGENTS §5 prohíbe
  afirmar).
- **Después del commit: paso PG1 de David** contra PostgreSQL (`plan.md`, "Pasos de David"), con `ecotur_postgres`
  encendido y su salida literal a la bitácora del día y a este handoff (`plan.md:923-924`; E2, nota 7). No lo corre
  esta sesión.
- Siguiente fase: `Fase_E` (Anexo E: `ReservationGroup`, la relación de la reserva con su paquete, `list_of_tourist` y
  `own_reservations`).

## PG1 — corrido por David contra PostgreSQL (14 dic 2026, 16:55–17:09)

Añadido por la sesión Mentor a las 17:11, como piden `plan.md:923-924` y el residual de arriba. David corrió los
bloques en `cmd`; la sesión transcribe las salidas de sus capturas, sin tokens ni claves. **Coincide con lo esperado
en `plan.md:1016-1063`.** Lo que falló antes de esta corrida (el login sin `CORREO` definida y una primera pasada sin
`set ID` ni `set R1`) y por qué está en `docs/bitacora/2026-12-14.md`.

~~~~
Preparación (ventana 1):

  venv\Scripts\python.exe -c "%C%"
  localhost 5432 ecotur_db

  venv\Scripts\python.exe -m alembic current
  b70a4c1e2d93 (head)

  findstr /b "RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT=" .env
  RESERVATION_PAYMENT_MINUTES=30
  UNPAID_RESERVATIONS_LIMIT=3

Servidor (ventana 2): netstat -ano | findstr :8001, ninguna línea;
  Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)

Entrada: admin y T1, cada uno con
  echo [%TOKEN:~0,3%]   ->  [eyJ]
  mi-perfil             ->  HTTP/1.1 200 OK

El paquete (POST /servicios/, admin):
  HTTP/1.1 201 Created
  date: Mon, 14 Dec 2026 22:02:06 GMT
  {"name":"Prueba Del Calendario En Postgresql","description":null,"category":"otro","base_price":"50000.00","party_size":2,"is_available":true,"availability_mode":"always","availability_windows":[],"id":80,"created_at":"2026-12-14T22:02:07.062094Z","deleted_at":null,"images":[]}

set ID=80

La reserva (POST /reservas/, T1) y el calendario, en el mismo bloque:
  HTTP/1.1 201 Created
  date: Mon, 14 Dec 2026 22:05:50 GMT
  {"id":14,"service_id":80,"cedula":"0000000011","reservation_date":"2027-03-10","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-14T22:06:50.833220Z"}
  ["2027-03-08","2027-03-09","2027-03-11","2027-03-12"]

set R1=14
timeout /t 65 /nobreak

El calendario otra vez y las dos consultas:
  ["2027-03-08","2027-03-09","2027-03-10","2027-03-11","2027-03-12"]

   id | status  | vencio
  ----+---------+--------
   14 | pending | t
  (1 row)

   count
  -------
       0
  (1 row)

El rango invertido:
  HTTP/1.1 422 Unprocessable Content
  date: Mon, 14 Dec 2026 22:09:34 GMT
  {"detalle":[{"raw_field":"query","message":"El rango de fechas termina antes de empezar."}]}
~~~~
