# Handoff — BE-17 · Fase J (BE-18: `GET /reservas/por-estado`)

- **Commit de la fase:** `98907cf` — `feat(reservations): add GET /reservas/por-estado (BE-18)` (mensaje exacto del
  plan, `plan.md:871-883` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a `git commit -F`
  desde un archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera, comparado con `cmp`
  contra ese archivo: idéntico, 550 bytes).
- **Rama:** `item/be-17`. Ejecutado el 15 dic 2026 por `fase-ejecutor`.
- **Pendiente de David después de este commit:** el paso **PG4** contra PostgreSQL (`plan.md:1127-1142`) y, al
  terminarlo, devolver las dos líneas del `.env` a sus valores. No es parte de la fase y no se corrió.
- **No aplicado:** el parche del docstring de la enmienda E3 (`plan.md:4830-4843`). E3 lo coloca después de la
  auditoría de J y solo por mensaje directo de David; `tests/test_reservation_counts.py` sigue diciendo "four
  tourists" en el docstring de `seven`, como dejó el Anexo I.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `ac6eb65` (E3 añadida al plan).
- `current_target` = `Fase_J`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0; refrescado). `Base develop` de `verificacion.md`
  (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `95 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 90 source files` · `Analyzed 65 files, 209 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1224 passed, 58 warnings in 109.47s (0:01:49)` ·
  `TOTAL 1580 10 248 6 99.12%`. Igual que la salida de la fase I; frente a la línea base de `verificacion.md`
  (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/schemas/reservation.py`: `CreationPeriod` (`created_from` y `created_to`, opcionales; `check_order` con
  `_check_order`, invertido → 422) y `ReservationCountsResponse` (`pending`, `confirmed`, `cancelled`, `expired`, las
  cuatro obligatorias).
- `app/api/routers/reservation.py`: imports de los dos DTO y la ruta `GET /reservas/por-estado`
  (`count_reservations_by_status`), con `dependencies=[Depends(get_current_admin_user)]`,
  `query: Annotated[CreationPeriod, Query()]` y `ReservationCountsResponse.model_validate(counts._asdict())`.
- `tests/test_route_guards.py`: `ProtectedRoute("GET", "/reservas/por-estado", "admin")`.
- `tests/test_reservation_counts.py`: imports de `app` y `UserRole`; 5 funciones nuevas, 7 casos HTTP/contrato
  (admin y superadmin leen las cuatro cuentas; el período en la cadena de consulta; sin reservas, cuatro ceros; dos
  422, `inverted` y `no-date`; el OpenAPI).

Método: el bloque `~~~~diff` del Anexo J (`plan.md:4317-4515`, 199 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los cuatro archivos coincide con las líneas `index` del Anexo
(`f72ba32`, `4b27bee`, `d0e8f5b`, `3137970`). `git -c core.autocrlf=false apply --check -v` con `--include="tests/*"`
y con `--exclude="tests/*"`, sin error; después `apply --include="tests/*"` (RED) y `apply --exclude="tests/*"`
(GREEN). Después, `git hash-object` de los cuatro = las líneas `index` de destino (`7de8df9`, `7efd924`, `9b83816`,
`0e92c9c`), sin `\r` en ninguno, y `git diff HEAD~1 HEAD` del commit comparado con `diff` contra el bloque extraído:
idéntico. Ningún archivo de la fase se editó con `Edit`/`Write`: el hook de `ruff` no los tocó.

## TDD

- **RED** (solo los dos archivos de `tests/`), `python -m pytest -q -p no:cacheprovider`:
  `11 failed, 1223 passed, 58 warnings in 102.87s (0:01:42)`. Lo que el plan espera (fila "J RED (E1)" y la fase J).
  Los once, por la ruta que no existe: `assert 404 == 200` (4), `assert 404 == 422` (2), `assert 404 == 401` (2),
  `assert 404 == 403` (1), `KeyError: '/reservas/por-estado'` (el OpenAPI) y el `AssertionError` del inventario
  (`test_every_route_is_listed_as_protected_or_public`).
- **GREEN**, los dos módulos tocados (`--no-cov`): `95 passed, 8 warnings in 2.90s`.
- **Mutantes MJ1 y MJ2** (criterio de aceptación), cada uno en su copia nueva fuera del repo
  (`%TEMP%\be17j\mut\<mutante>`: los archivos de `git ls-files -z -co --exclude-standard` con la fase aplicada, 507;
  sin `.env`, `venv` ni `.git`; el script, `%TEMP%\be17j-scripts\mutants.py`, se niega a copiar un `.env` y a
  reutilizar una carpeta, y no borra nada), suite completa con `pytest -q -p no:cacheprovider`, cwd y `PYTHONPATH` = la
  copia, uno tras otro. Antes, una sonda en otra copia (`assert False, app.__file__`) imprimió
  `C:\Users\dalde\AppData\Local\Temp\be17j\mut\probe\app\__init__.py`: la copia importa su propio `app`. `diff -r` de
  cada copia contra el repo: en `app/`, solo la línea mutada (`128d127` en MJ1, `217d216` en MJ2); `tests/`, idéntico;
  ningún `.env`.

| Mutante | Cambio | Resultado |
|---|---|---|
| MJ1 | sin `dependencies=[Depends(get_current_admin_user)]` en `GET /reservas/por-estado` | muerto, `3 failed, 1231 passed, 60 warnings` (`test_protected_route_rejects_request_without_token[GET /reservas/por-estado]`, `test_protected_route_rejects_verification_token_as_bearer[GET /reservas/por-estado]`, `test_admin_route_rejects_tourist[GET /reservas/por-estado]`) |
| MJ2 | sin `_check_order(self.created_from, self.created_to)` en `CreationPeriod.check_order` | muerto, `1 failed, 1233 passed, 59 warnings` (`test_a_malformed_period_answers_422[inverted]`) |

  Las dos cifras (`3 failed`, `1 failed`) y los tests citados son los de la tabla del plan (Análisis, punto 10).
  Ningún cambio en el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock; turistas, admins y
  reservas salen de `persist_user`, `persist_reservation` y `persist_package` (vía `seven`), y las cabeceras de
  `make_auth_headers`, todos de `tests/conftest.py`; nombres en inglés; ninguna aserción sobre texto en español (los
  422 afirman solo `raw_field` de cada error; la clave `detalle` es el contrato real del handler de validación,
  `app/main.py:111`, que ya afirman otros 16 tests). Caminos: feliz (admin y superadmin; el período), borde (sin
  reservas, cuatro ceros; el contrato del OpenAPI), fallo (rango invertido y fecha mal formada → 422) y, en el
  inventario, sin token y con token de verificación → 401 y turista → 403. No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `98907cf`)

```
 app/api/routers/reservation.py   | 28 +++++++++++++++
 app/schemas/reservation.py       | 41 +++++++++++++++++++++
 tests/test_reservation_counts.py | 77 ++++++++++++++++++++++++++++++++++++++++
 tests/test_route_guards.py       |  1 +
 4 files changed, 147 insertions(+)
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

Cifras literales: `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files`
· `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1234 passed, 60 warnings in 107.64s (0:01:47)` · `TOTAL 1592 10 248 6 99.13%` · `41 files skipped due to complete
coverage.` Las 10 líneas sin cubrir son las de la línea base (`database.py` 31-35, `main.py` 88, `user_repository.py`
95, `user.py` 112 y 126, `tourist_services_service.py` 76 y 352); los dos archivos de `app` tocados, sin líneas sin
cubrir. Avisos: 58 → 60.

Archivos tocados, aparte: `python -m ruff format --check` → `4 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 4 source files`.

Ratchet: tests 1224 → 1234 (+10), cobertura 99.12 % → 99.13 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (90
archivos). Coincide con la fila "J GREEN (E1)" de "Qué medí" del plan (`95 files`, mypy `90`, `209 dependencies`,
`4 kept`, `TOTAL 1592 10 248 6 99.13%`, `1234 passed, 60 warnings`) y con el criterio de aceptación.

Comandos de la Verificación final en el punto J (para quien audite): 1 → `4`; 2 → `27`, `1`, `4`; 3 → `3`; 4 → `8`;
5 → `1`; 6 → `12` y `7`; 7 → `41`; 8 → `0` y `4`; 9 → `5`; 10 → `1`; 11 → `10` y `0`; 12 → `16` y `0`; 13 → `2` y
`1`; 14 → `0`; 15 → `4`; 16 → `9` y `13`; 17 → `5` con `--include=*.py` (E3; sin el filtro, `10`); 18 → `1`, `0` y
`0`; 19 → `2` y `2` (al final, 6 y 6: los pone K); 20 → `17` (app 8, tests 7, docs/adr 2; al final, 19 con los dos
README); 21 → `1`, `2` y `2`; 22 → `0`, `0` y `0`. Todos los demás ya tienen su valor final.

## Residuales y dudas

- Ninguno nuevo en el código.
- Pendiente de David: **PG4** (`plan.md:1127-1142`) contra PostgreSQL, y al terminar, las dos líneas del `.env` a los
  valores que anotó antes de PG1. Después: la auditoría de J, el parche de E3 (por mensaje directo de David) y la
  fase K.
- Entorno (no bloqueante): las copias de los mutantes y la sonda siguen en `%TEMP%\be17j\mut`, los registros de RED,
  de los mutantes y de las dos compuertas en `%TEMP%\be17j`, y el script en `%TEMP%\be17j-scripts`; no se borró nada.
  Los puede borrar David.
- Siguiente fase: `Fase_K` (Anexo K: los README).

## PG4 — corrido por David contra PostgreSQL (15 dic 2026, hacia las 09:50)

Añadido por la sesión Mentor a las 09:52, como pide `plan.md:923-924`. David corrió los bloques en `cmd`; la sesión
transcribe las salidas de sus capturas, sin tokens ni claves. **Coincide con lo esperado en `plan.md:1127-1139`:**
`pending` de la API = `pending` de la tabla − `pending_vencidas` (0 = 1 − 1); `expired` de la API = `expired` de la
tabla + `pending_vencidas` (10 = 9 + 1); `confirmed` y `cancelled`, cero en los dos lados. En la base de David no hay
reservas confirmadas ni canceladas: esas dos claves solo se comprobaron en cero.

~~~~
Uvicorn reiniciado tras el commit de J. Entrada del admin: [eyJ]; echo %HOY% -> 2026-12-15

GET /reservas/por-estado (admin):
  {"pending":0,"confirmed":0,"cancelled":0,"expired":10}

GET /reservas/por-estado?created_from=2026-12-15:
  {"pending":0,"confirmed":0,"cancelled":0,"expired":1}

Q "SELECT status, count(*) FROM reservations GROUP BY status ORDER BY status;"
   status  | count
  ---------+-------
   pending |     1
   expired |     9
  (2 rows)

Q "SELECT count(*) AS pending_vencidas FROM reservations WHERE status = 'pending' AND expires_at <= now();"
   pending_vencidas
  ------------------
                  1
  (1 row)
~~~~
