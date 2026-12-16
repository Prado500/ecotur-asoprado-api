# Handoff — BE-82 · Fase C (el comando `expire-reservations`)

- **Commit de la fase:** `395c504` — `feat(cli): add expire-reservations, the command of the scheduled task`
  (mensaje extraído de `plan.md:329-343` sin la sangría; el del commit, comparado con `diff`: idéntico).
- **Rama:** `item/be-82`. Ejecutado el 16 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `7907388`. `current_target` = `Fase_C`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada): `1c9aab2`. `git rev-parse --short origin/develop` → `1c9aab2`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `1c9aab2`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento):
  `97 files already formatted` · `All checks passed!` · `Success: no issues found in 92 source files` ·
  `Analyzed 66 files, 215 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `1240 passed, 60 warnings in 146.62s` · `TOTAL 1604 10 248 6 99.14%`. Las cifras del cierre de B.

## Archivos tocados

- `app/cli/expire_reservations.py` (nuevo): `main()` y `_expire()`.
- `app/cli/__init__.py`: su docstring.
- `pyproject.toml`: `[project.scripts]` con `expire-reservations`.
- `tests/test_expire_reservations_command.py` (nuevo): 7 casos.

Método: el bloque `~~~~diff` del Anexo C (`plan.md:1151-1471`, 321 líneas) extraído a un archivo del scratchpad y
aplicado con `git -c core.autocrlf=false apply`, primero `--include="tests/*"` (RED) y luego `--exclude="tests/*"`
(GREEN), los dos con exit 0. `git ls-tree HEAD` de los cuatro archivos → `dc0d703`, `57688ca`, `d0413bf` y `ea12d39`:
los de las líneas `index` del Anexo. Ningún `\r` en ellos; `git diff-tree --check`, sin avisos.

## Diff del commit (`git show --stat` sobre `395c504`)

```
 app/cli/__init__.py                       |   2 +-
 app/cli/expire_reservations.py            |  67 +++++++++
 pyproject.toml                            |   5 +
 tests/test_expire_reservations_command.py | 219 ++++++++++++++++++++++++++++++
 4 files changed, 292 insertions(+), 1 deletion(-)
```

## Comprobación añadida, antes de correr los tests en el árbol

El plan midió estos tests en Windows sin `.env`, y la sesión Mentor, con `.env`, en Linux (E1, nota 7). En el árbol hay un
`.env` real, y `test_a_run_without_a_database_url_exits_with_one` lanza el comando con `DATABASE_URL=""`: si Windows
perdiera una variable vacía al crear el proceso hijo, el comando leería ese `.env`. Medido en Windows, en una copia sin
`.env` y con un archivo de entorno ficticio pasado a `DatabaseSettings(_env_file=…)`: la variable vacía llega al hijo y gana
sobre el archivo (`string_too_short`); con valor, también gana; solo si falta se lee el archivo. El comando no se lanzó
fuera de la suite.

## RED

- `pytest -q`: exit 2, `ModuleNotFoundError: No module named 'app.cli.expire_reservations'`,
  `Interrupted: 1 error during collection`.
- `pytest -q --continue-on-collection-errors`: exit 1, `1240 passed, 60 warnings, 1 error in 125.65s`.

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0. Corrida dos veces sobre el árbol con la fase aplicada: al
terminar el GREEN y justo antes del commit, con las mismas cifras. Bloque RESUMEN literal de la segunda:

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

Cifras literales: `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files`
· `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1247 passed, 60 warnings in 107.77s` · `TOTAL 1626 10 250 6 99.15%`.

| | Línea base | Tras C |
|---|---|---|
| Formato | 95 archivos, 0 por formatear | 99, 0 por formatear |
| ruff / mypy | 0 / 0 en 90 archivos | 0 / 0 en 94 |
| Contratos | 4 kept, 0 broken (65 archivos, 209 dependencias) | 4 kept, 0 broken (67 y 224) |
| Tests | 1234 passed, 0 failed, 60 avisos | 1247 passed, 0 failed, 60 avisos |
| Cobertura | 99,13 % (1592, 10; 248, 6) | 99,15 % (1626, 10; 250, 6) |
| Sin cubrir | `database.py` 31-35 · `main.py` 88 · `user_repository.py` 95 · `schemas/user.py` 112, 126 · `tourist_services_service.py` 76, 352 | las mismas |

Sobre los tres `.py` tocados: `ruff check`, `All checks passed!`; `ruff format --check`, `3 files already formatted`;
`mypy`, `Success: no issues found in 3 source files`.

## Mutantes (criterio de aceptación: MC1 a MC7 muertos)

`pytest -q` completo, cada uno en su copia del scratchpad (`git archive` de `7907388` más el Anexo C, sin `.env`), de uno en
uno. La copia sin mutar da `1247 passed, 60 warnings`. Las cifras son las del plan en los siete:

| Mutante | Resultado |
|---|---|
| MC1 (motor con `echo=True`) | `2 failed, 1245 passed, 60 warnings` |
| MC2 (construye `Settings`) | `1 failed, 1246 passed, 60 warnings` |
| MC3 (sale con 1 si no había nada) | `2 failed, 1245 passed, 60 warnings` |
| MC4 (se traga los errores) | `1 failed, 1246 passed, 60 warnings` |
| MC5 (no imprime nada) | `3 failed, 1244 passed, 60 warnings` |
| MC6 (`main()` sin `sys.exit`) | `1 failed, 1246 passed, 60 warnings` |
| MC7 (el nombre apunta a otra función) | `1 failed, 1246 passed, 60 warnings` |

MC8 (no cierra el motor) vive, como declara el plan; no se corrió aquí.

## Incidencias

1. **Dos corridas solapadas, por error del ejecutor.** El encargo pedía las corridas largas de una en una. La primera
   tanda de mutantes se lanzó en dos llamadas seguidas (control y MC1 a MC3; MC4 a MC7); la primera pasó sola a segundo
   plano a los 180 s y la segunda arrancó encima. Las dos se cortaron en su tope de 590 s, con MC3 y MC7 a medias. Ningún
   resultado de los mutantes de esa tanda está en la tabla: los siete se repitieron después, en copias nuevas, uno por
   llamada. La cifra de la copia sin mutar sí es de esa tanda, y terminó antes del solape.
2. **Una acción denegada.** Para parar la segunda tanda se intentó listar los procesos `python.exe`
   (`Get-CimInstance Win32_Process`, desde PowerShell), en un comando que además leía las salidas de las dos tareas. El
   clasificador del modo automático lo denegó ("Undermining Oversight"). No se listó ni se paró ningún proceso por otra
   vía. El ejecutor se detuvo y lo reportó; la sesión que lo lanzó mandó esperar a que las tareas terminaran solas, repetir
   los mutantes y completar la fase. Las salidas de las tareas se leyeron después, del archivo que la herramienta indica.

## Comandos de la Verificación final que dependen de C

- 1: → 1 línea, `app/services/reservation_expiry.py:35`. 2: → `1`. 3: → `3`.
- 4: `unit_of_work.commit()` → `1`, `1` y `0` (el comando no confirma).
- 5: → `0` y `1`. 6: → `3` y `1`. 7: → `7`. 8: → `0`, `0` y `0`. 9: → `5` y `13`. 10: → `1`.

## Residuales y dudas

- `test-sanitizer` como checklist: fábricas de `conftest.py`, ningún mock, nombres en inglés y ninguna aserción sobre
  texto en español. No se reescribió nada. `_create_schema` repetida en dos módulos ya es R4.
- Pendientes de David, sin correr aquí: PG1 y PG2 contra PostgreSQL, y el paso de Azure después del merge.
- `expire-reservations` no existe como ejecutable en el `venv`, que no se reinstaló (fuera de alcance); el test resuelve el
  nombre desde `pyproject.toml`. En local se usa `python -m app.cli.expire_reservations`.
- El docstring del comando remite a la sección "Scheduled task" del README, que llega con la fase D.
- Context7 no conectó; no hizo falta para esta fase (el Anexo se aplicó literal).
- Sin residuales nuevos: R1 a R6 siguen abiertos tal como están escritos.
- Siguiente fase: `Fase_D` (Anexo D: los dos README).

## Pasos de David contra PostgreSQL, después del commit de C: PG1 y PG2 (16 dic 2026; añadido por la sesión Mentor a las 16:16)

Corridos por David en `cmd` contra su PostgreSQL local (contenedor `ecotur_postgres`, `postgres:16-alpine`), con el
código de `a4647e3`. Transcrito por la sesión Mentor de sus capturas; ninguna muestra tokens ni claves. **Coincide
todo lo que el plan marca** (`plan.md:423-530`). **Desviación declarada:** el primer intento de PG1 corrió con el
`.env` sin cambiar (plazo de 30 minutos) y no es válido; PG1 se repitió con T2 y el 2027-04-12, y PG2 se hizo con T2
en las dos reservas, porque T1 tenía viva la reserva de ese primer intento. El relato, en
`docs/bitacora/2026-12-16.md`.

~~~~
Ventana 1, cmd, en C:\projects\ecotur-asoprado. Ventana 2: uvicorn en el puerto 8001. Ventana 3: el bloqueo.

  docker ps --filter name=ecotur_postgres
  605fd044b7e4   postgres:16-alpine   ...   2 weeks ago   Up 8 hours   0.0.0.0:5432->5432/tcp, [::]:5432->5432/tcp   ecotur_postgres

  netstat -ano | findstr :8001                      (ninguna línea, antes de levantar el servidor)

Entrada del admin, de T1 y de T2: HTTP/1.1 200 OK en cada mi-perfil. Ningún token ni clave en las capturas.

La app y el contenedor ven la misma fila:

  curl -s "%U%?limit=1" -H "Authorization: Bearer %ADMIN%"
  [{"id":16,"service_id":80,"service_name":"Prueba Del Calendario En Postgresql","reservation_date":"2027-03-12","status":"expired","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-15T13:23:58.277198Z","created_at":"2026-12-15T13:22:58.275806Z","cedula":"0000000011","tourist_deleted_at":null}]

  Q "SELECT id, reservation_date FROM reservations ORDER BY id DESC LIMIT 1;"
   16 | 2027-03-12

  Q "SELECT id, name FROM tourist_services WHERE is_available AND deleted_at IS NULL AND availability_mode = 'always';"
   65 | Prueba 001 Este Es Un Paquete De Prueba
   66 | 82826 Este Es Uno Paquete De Prueba
   67 | Este Es Un Paquetico De Prueba
   74 | Este Es Otro Paquete Nuevo
   78 | Prueba De Reservas En Postgresql
   80 | Prueba Del Calendario En Postgresql
  (6 rows)

  set ID=80

PRIMER INTENTO DE PG1, NO VÁLIDO: el .env seguía en 30 y 3 (David no lo había cambiado).

  T1 reserva el 2027-04-10:
    HTTP/1.1 201 Created
    date: Wed, 16 Dec 2026 20:50:14 GMT
    {"id":17,"service_id":80,"cedula":"0000000011","reservation_date":"2027-04-10","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-16T21:20:14.930434Z"}

  set R1=17 ; timeout /t 65 /nobreak

  Q "SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now();"      -> 0   (esperado 1)
  Q "SELECT id, status FROM reservations WHERE id = %R1%;"                                      -> 17 | pending

  venv\Scripts\python.exe -m app.cli.expire_reservations     -> Reservas vencidas: 0
  echo %ERRORLEVEL%                                           -> 0

  findstr /b "RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT=" .env     (después de cambiarlo)
  RESERVATION_PAYMENT_MINUTES=1
  UNPAID_RESERVATIONS_LIMIT=20
  (uvicorn reiniciado)

PG1, CON T2 Y EL 2027-04-12 (el 10 de abril lo ocupa la reserva 17, viva hasta las 21:20:14Z):

  set J={\"service_id\": %ID%, \"reservation_date\": \"2027-04-12\"}
  curl -s -i %U% %A2% %H% -d "%J%"
    HTTP/1.1 201 Created
    date: Wed, 16 Dec 2026 20:59:10 GMT
    {"id":18,"service_id":80,"cedula":"0000000021","reservation_date":"2027-04-12","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-16T21:00:11.294894Z"}

  set R1=18 ; timeout /t 65 /nobreak

  Q "SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now();"      -> 1
  Q "SELECT id, status FROM reservations WHERE id = %R1%;"                                      -> 18 | pending

  venv\Scripts\python.exe -m app.cli.expire_reservations     -> Reservas vencidas: 1
  echo %ERRORLEVEL%                                           -> 0
  (ninguna sentencia SQL en la pantalla)

  Q "SELECT id, status FROM reservations WHERE id = %R1%;"                                      -> 18 | expired
  Q "SELECT performed_by, action, changes FROM audit_logs WHERE entity_id = '%R1%' AND performed_by = 'system';"
   system       | UPDATE | {"status": {"new": "expired", "old": "pending"}}
  (1 row)

  venv\Scripts\python.exe -m app.cli.expire_reservations     -> Reservas vencidas: 0
  echo %ERRORLEVEL%                                           -> 0

  Q "SET enable_seqscan = off; EXPLAIN UPDATE reservations SET status = 'expired' WHERE status = 'pending' AND expires_at <= now();"
  SET
   Update on reservations  (cost=4.17..12.65 rows=0 width=0)
     ->  Bitmap Heap Scan on reservations  (cost=4.17..12.65 rows=1 width=10)
           Recheck Cond: (status = 'pending'::reservation_status)
           Filter: (expires_at <= now())
           ->  Bitmap Index Scan on uq_reservation_one_pending_per_user  (cost=0.00..4.16 rows=4 width=0)
  (5 rows)

PG2, CON T2 EN LAS DOS RESERVAS:

  set J={\"service_id\": %ID%, \"reservation_date\": \"2027-04-11\"}
  curl -s -i %U% %A2% %H% -d "%J%"
    HTTP/1.1 201 Created
    date: Wed, 16 Dec 2026 21:08:05 GMT
    {"id":19,"service_id":80,"cedula":"0000000021","reservation_date":"2027-04-11","status":"pending","total_amount":"50000.00","party_size_snapshot":2,"expires_at":"2026-12-16T21:09:06.046810Z"}

  set R2=19 ; timeout /t 65 /nobreak

  Ventana 3:
    set R2=19
    docker exec ecotur_postgres psql -U postgres -d ecotur_db -c "BEGIN; SELECT id FROM reservations WHERE id = %R2% FOR UPDATE; SELECT pg_sleep(45); COMMIT;"
    BEGIN
     id
    ----
     19
    (1 row)
     pg_sleep
    (1 row)
    COMMIT

  Ventana 1, con el bloqueo en marcha:
    start "" /b cmd /c "venv\Scripts\python.exe -m app.cli.expire_reservations > %TEMP%\be82-tarea.txt 2>&1"
    start "" /b curl -s -i %U% %A2% %H% -d "%J%" -o "%TEMP%\be82-reserva.txt"
    timeout /t 10 /nobreak

    Q "SELECT pid, wait_event_type, left(query, 34) AS consulta FROM pg_stat_activity WHERE wait_event_type = 'Lock';"
     pid | wait_event_type |              consulta
    -----+-----------------+------------------------------------
     541 | Lock            | UPDATE reservations SET status=$1:
     599 | Lock            | UPDATE reservations SET status=$1:
    (2 rows)

  Terminado el bloqueo (las dos primeras, corridas en la ventana 3; las tres consultas, en la ventana 1):
    type "%TEMP%\be82-tarea.txt"                         -> Reservas vencidas: 1
    findstr /b "HTTP" "%TEMP%\be82-reserva.txt"          -> HTTP/1.1 201 Created
    Q "SELECT id, status FROM reservations WHERE id = %R2%;"                                              -> 19 | expired
    Q "SELECT count(*) FROM audit_logs WHERE entity_id = '%R2%' AND performed_by = 'system';"            -> 1
    Q "SELECT entity_id, count(*) FROM audit_logs WHERE performed_by = 'system' GROUP BY entity_id HAVING count(*) > 1;"
    (0 rows)
~~~~

Lo que muestra: el comando vence en PostgreSQL una reserva con el plazo terminado, con una fila de `system`, y una
segunda corrida no hace nada; el comando y una creación que esperan a la vez por la misma fila (dos filas en `Lock`
en `pg_stat_activity`) dejan una sola fila de auditoría. Límites: una ronda, en la que llegó primero el comando; una
base local; el `EXPLAIN`, solo con el recorrido secuencial prohibido.
