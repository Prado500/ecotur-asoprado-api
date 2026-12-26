# Ronda de BE-98 contra PostgreSQL — 26 dic 2026

**Qué es.** Los seis "Pasos de David" del plan (`plan.md`, después de la auditoría de la fase B y antes de la C): la migración
`b98d4f1a7c63` contra el PostgreSQL local de David, que tiene 38 cuentas. La suite corre en SQLite, y el auditor de la fase B generó
el SQL de la migración sin ejecutarlo: esto es lo que dejó abierto.

**Quién hizo qué.** David pidió los pasos en un solo comando. El guion lo escribió la sesión Mentor (`build/be98/ronda.py`, fuera
de git) y lo probó antes en su contenedor, con CPython 3.14.6, contra un `docker` y un `alembic` simulados, en siete casos (el
feliz, la base ya migrada, sin el `CHECK`, filas que cambian, otra base, sin `docker` y sin la línea de alembic). David lo corrió
una vez, a las 12:24, con `venv\Scripts\python.exe build\be98\ronda.py`, sobre el commit `2ed1b78`. La sesión leyó la salida del
archivo que el guion deja.

**Cómo comprueba.** Llama a `alembic` con el intérprete del `venv` y a `psql` dentro del contenedor `ecotur_postgres`, como los pasos
del plan, y compara cada resultado con lo esperado. Añade una comprobación que el plan no traía: después de migrar, el contenedor
tiene que decir `b98d4f1a7c63`, lo que prueba que alembic migró esa base y no otra. Escribe en la base solo la migración; el
`UPDATE` del paso 5 va entre `BEGIN` y `ROLLBACK`.

**Resultado.** La ronda pasa entera, como está escrita en el plan. Antes y después de migrar: 38 cuentas, 38 con el booleano y 2
con términos; ninguna con fecha ni versión de la política. Cierra el único opcional de las seis auditorías (`gaps.md`, auditoría
de la fase C; E3 del plan), que la daba por no constante en el repositorio.

**Un fallo del guion, corregido.** La sesión dijo que no imprimía datos personales, y en el paso 5 copió la línea `DETAIL` que
PostgreSQL añade al error, con la fila entera de la cuenta de id 1 (correo, nombre, cédula, celular y el hash de su contraseña). Quedó
en la consola de David y en `build/be98/salida.txt`, fuera de git; no llegó a ningún commit. La sesión quitó la línea del archivo
y corrigió el guion, que desde entonces la descarta. En la salida de abajo esa línea está sustituida.

## Salida literal

```text
Ronda de BE-98 contra PostgreSQL - 2026-12-26 12:24:29
Python 3.14.3 | raiz: ecotur-asoprado

1. La base es la del contenedor, y esta en la migracion anterior
  alembic current (lo que dice alembic con tu configuracion): codigo 0
    | b97e2c5a1d40
    | INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
    | INFO  [alembic.runtime.migration] Will assume transactional DDL.
  alembic_version dentro del contenedor: b97e2c5a1d40
  PASA  los dos dicen b97e2c5a1d40

2. Tus cuentas antes de migrar
  cuentas: 38 | con booleano: 38 | con terminos: 2

3. La migracion
    | INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
    | INFO  [alembic.runtime.migration] Will assume transactional DDL.
    | INFO  [alembic.runtime.migration] Running upgrade b97e2c5a1d40 -> b98d4f1a7c63, users: when each account accepted the personal data policy and which version (BE-98)
  PASA  alembic upgrade head termino con codigo 0
  PASA  la salida nombra una sola migracion, b97e2c5a1d40 -> b98d4f1a7c63
  PASA  el contenedor dice ahora b98d4f1a7c63: alembic migro esa base y no otra

4. Las dos columnas
    | accepted_privacy_policy_version|character varying|40|YES
    | privacy_policy_accepted_at|timestamp with time zone||YES
  PASA  la version es character varying de 40, la fecha lleva zona, y las dos admiten nulo
  cuentas: 38 | con booleano: 38 | con terminos: 2 | con fecha: 0 | con version: 0
  PASA  los tres numeros son los del paso 2: la migracion no toco ninguna fila
  PASA  ninguna cuenta tiene fecha ni version de la politica: no consta

5. La base rechaza una fecha sin version
    | BEGIN
    | ERROR:  new row for relation "users" violates check constraint "ck_users_privacy_policy_accepted_with_version"
    | DETAIL:  (linea quitada por la sesion Mentor: PostgreSQL imprimia aqui la fila entera)
  PASA  ERROR, y nombra ck_users_privacy_policy_accepted_with_version
  PASA  despues del intento, los cinco numeros son los mismos

6. El modelo y la base dicen lo mismo
    | INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
    | INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
    | INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
    | INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
    | INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
    | INFO  [alembic.ddl.postgresql] Detected sequence named 'users_id_seq' as owned by integer column 'users(id)', assuming SERIAL and omitting
    | INFO  [alembic.ddl.postgresql] Detected sequence named 'service_availability_windows_id_seq' as owned by integer column 'service_availability_windows(id)', assuming SERIAL and omitting
    | INFO  [alembic.ddl.postgresql] Detected sequence named 'service_images_id_seq' as owned by integer column 'service_images(id)', assuming SERIAL and omitting
    | INFO  [alembic.ddl.postgresql] Detected sequence named 'reservations_id_seq' as owned by integer column 'reservations(id)', assuming SERIAL and omitting
    | INFO  [alembic.ddl.postgresql] Detected sequence named 'tourist_services_id_seq' as owned by integer column 'tourist_services(id)', assuming SERIAL and omitting
    | INFO  [alembic.ddl.postgresql] Detected sequence named 'payment_attempts_id_seq' as owned by integer column 'payment_attempts(id)', assuming SERIAL and omitting
    | INFO  [alembic.ddl.postgresql] Detected sequence named 'audit_logs_id_seq' as owned by integer column 'audit_logs(id)', assuming SERIAL and omitting
  PASA  alembic check: No new upgrade operations detected

RESULTADO: la ronda PASA, como esta escrita en el plan.
```

## El guion

`build/be98/ronda.py` no está en git. Su forma, para quien escriba otra ronda de una migración: un `subprocess.run` por paso, sin
shell y desde la raíz; `[sys.executable, "-m", "alembic", ...]` para alembic y `docker exec ecotur_postgres psql -U postgres -d
ecotur_db -t -A -F "|" -c` para las consultas; cada resultado, comparado con lo esperado, con `PASA` o `FALLA`, y la ronda se detiene
en el primer fallo; la salida, a un archivo que la sesión lee; y **toda línea que empiece por `DETAIL:` se descarta antes de
guardarla.** No lee `.env`: lo lee alembic.
