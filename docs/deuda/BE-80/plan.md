# PLAN — BE-80: Quitar el índice que repite cada clave primaria y, con BE-81, el valor por defecto de `availability_mode`

> Fuente: `docs/deuda/BE-80/verificacion.md` (confirmada, las dos partes; **rige su adenda del 17 dic**, de las 11:13 a
> las 13:28, donde difiera de la conclusión). Base medida: HEAD **`30ad787`** de `item/be-80`, árbol limpio. BE-81 es
> fila hija (AGENTS §8): una carpeta, un plan, un PR; sus fases (D a F) van después de las de BE-80 (A a C).
> **Estado: aprobado por David el 17 dic 2026 (15:35), con E1** (al final: P1 a P6 en la opción de los Anexos, dos
> frases de ADR-0033 y la fase G, nueva). Ninguna fase ejecutada.
> **Context7 no conectó** (`CONNECT_TIMEOUT`): ninguna API se contrastó con Context7. Lo que el plan usa de Alembic,
> SQLAlchemy y `sqlite3` se leyó en el código instalado del `venv/` y se midió en la suite y en sondas, sobre copias.
> ADR: **ADR-0033** (Anexo D, lo escribe la fase D), que supersede parcialmente a ADR-0027 y a ADR-0026 (B4).
> **Punto de corte (B2): después de la fase C.**

## Resumen para aprobación

Seis fases; el PR puede salir después de C solo con BE-80, sin deshacer nada. **BE-80:** (A) `users` y `audit_logs`
dejan de declarar `index=True` en su clave primaria; (B) lo mismo en las otras cuatro tablas, más un test que falla si
algún índice repite una clave primaria, y las tres fixtures que rehacen un esquema viejo crean el `ix_<tabla>_id` que
ese esquema tenía; (C) la migración `b80a1d4c7e29` borra los seis índices y su `downgrade()` los devuelve. **BE-81:**
(D) ADR-0033; (E) los cinco paquetes de prueba dicen su modo y el test de la antelación comprueba, por código, que lo
rechaza el `CHECK`; (F) el modelo y la migración `b81a3e6f0c52` sin valor por defecto. Medido: 1247 → 1254 (corte) →
1262 tests, 99,15 % en todas las fases, ninguna cifra baja; 20 mutantes, 18 muertos y 2 vivos declarados.
**Riesgo principal:** el CI nunca migra contra PostgreSQL y el CD sí, en los tres entornos: tu ronda es la única
prueba real, y `alembic check` no sirve antes de migrar (medido: no compara nada si la base no está en la cabeza).
**No se toca:** las migraciones aplicadas, `alembic/env.py`, los otros `index=True`, la API, los DTO ni `AGENTS.md`.
**Te toca decidir P1 a P6;** la de más peso es P2 (cómo arman las fixtures el esquema anterior).

## Qué medí y qué no

Cada dato lleva su origen: **medido** (lo corrí yo), **leído** (verificación, adenda o código) o **deducido**.

**Dónde.** Copias `git archive HEAD` de `30ad787` en
`C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\be80`: `s0` limpia; un estado por fase (`sA`,
`sB2`, `sC3`, `sD4`, `sE4`, `sF4`), cada uno el anterior más sus reemplazos exactos y `ruff format`; una copia por RED
(`r…`), una por mutante (`m-…`) y una por alternativa (`alt-…`). Nada sobre el árbol. Intérprete:
`C:\projects\ecotur-asoprado\venv\Scripts\python.exe` por ruta, cwd = la copia (CPython 3.14.3, SQLAlchemy 2.0.48,
Alembic 1.18.4, aiosqlite 0.22.1, SQLite 3.50.4). Una corrida a la vez, cada una con su `timeout`. **Comprobado antes
de medir:** un test desechable que falla con `app.__file__` imprime
`…\scratchpad\be80\probe\app\__init__.py` y `sqlite+aiosqlite:///:memory:`; ninguna copia tiene `.env`. **Ninguna
corrida llegó a una base que no fuera SQLite en el scratchpad;** el SQL de PostgreSQL se escribió en modo offline, con
una URL ficticia que nunca se conecta.

**Estado final y punto de corte contra la línea base** (B6; la línea base es la de `verificacion.md`, líneas 320 a 346,
repetida aquí sobre `s0` con las mismas cifras):

| | Línea base (`s0`) | Punto de corte (C) | Estado final (F) | |
|---|---|---|---|---|
| Formato (`ruff format --check`) | 99 archivos, 0 por formatear | 100, 0 | 101, 0 | +1 en C y +1 en F: los dos tests de migración (`alembic/versions` está excluido) |
| ruff | 0 errores | 0 | 0 | igual |
| mypy | 0 errores en 94 archivos | 0 en 95 | 0 en 96 | +1 y +1, los mismos |
| Contratos (import-linter) | 4 kept, 0 broken (67 archivos, 224 dependencias) | igual | igual | igual |
| `check_docs` | coherente | coherente | coherente | igual |
| Tests | 1247 passed, 0 failed, 60 avisos | 1254 passed, 60 avisos | 1262 passed, 60 avisos | +1 en B, +6 en C, +8 en F |
| Cobertura | 99,15 % (1626 sentencias, 10 sin cubrir; 250 ramas, 6 parciales) | igual | igual | igual |
| `app\db\database.py` sin cubrir | 31-35 | 31-35 | 31-35 | igual |
| `app\main.py` | 88 | 88 | 88 | igual |
| `app\repositories\user_repository.py` | 95 | 95 | 95 | igual |
| `app\schemas\user.py` | 112, 126 | 112, 126 | 112, 126 | igual |
| `app\services\tourist_services_service.py` | 76, 352 | 76, 352 | 76, 352 | igual |

**Ninguna cifra baja.** La cobertura es 99,15 % en todas las fases: la cobertura mide `app/`, y el ítem solo quita
argumentos de cinco sentencias de modelo; las migraciones no cuentan.

| Corrida | Comando | Resultado literal |
|---|---|---|
| Línea base (`s0`) | `scripts/check.py` | exit 0 · `99 files already formatted` · `All checks passed!` · mypy `94 source files` · `Analyzed 67 files, 224 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1247 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` · `Compuerta superada.` |
| A RED (solo sus tests) | `pytest -q` | `2 failed, 1245 passed, 60 warnings`: `[audit_logs]` y `[users]` del esquema congelado |
| A GREEN | `scripts/check.py` | exit 0 · las cifras de la línea base |
| B RED (solo sus tests) | `pytest -q` | `6 failed, 1232 passed, 60 warnings, 10 errors`: los cuatro `[tabla]` que quedan, `test_reservations_have_exactly_their_two_indexes`, `test_no_index_repeats_a_primary_key`; los 10 errores, en las fixtures: `index ix_reservations_id already exists` (5) e `index ix_service_availability_windows_id already exists` (5), porque el modelo aún los crea |
| B GREEN | `scripts/check.py` | exit 0 · `99 files` · mypy `94` · `4 kept` · `1248 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` |
| C RED (solo sus tests) | `pytest -q` | `2 failed, 1248 passed, 60 warnings, 4 errors`: los seis tests de la migración, `FileNotFoundError` (la migración no existe) |
| **C GREEN = punto de corte** | `scripts/check.py` | exit 0 · `100 files already formatted` · `All checks passed!` · mypy `95 source files` · `Analyzed 67 files, 224 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1254 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` · `Compuerta superada.` |
| D | `scripts/check.py --no-tests` | exit 0 · `100 files` · mypy `95` · `4 kept` · `Documentación coherente` · `Compuerta superada.` |
| E | `scripts/check.py` | exit 0 · `100 files` · mypy `95` · `4 kept` · `1254 passed, 60 warnings` · `99.15%` (medida sobre `sE3`, que solo difiere de E en la cifra de la Evidencia de ADR-0033) |
| E: lo que mueve el modelo de F aplicado solo | `pytest -q` | sobre D: `33 failed, 1208 passed, 60 warnings, 13 errors`, los mismos seis archivos que la medida 1 de la verificación; sobre E: `1 failed, 1253 passed, 60 warnings`, solo `[tourist_services]`, la línea que congela el valor y cambia en F |
| F RED (solo sus tests) | `pytest -q` | `4 failed, 1253 passed, 60 warnings, 5 errors`: `[tourist_services]`, `test_a_package_that_names_no_mode_is_refused` (`DID NOT RAISE`) y los siete de la migración (`FileNotFoundError`) |
| **F GREEN = estado final** | `scripts/check.py` | exit 0 · `101 files already formatted` · `All checks passed!` · mypy `96 source files` · `Analyzed 67 files, 224 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1262 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` · `Compuerta superada.` |
| Anexos aplicados | `git apply` A → F sobre una copia limpia y `scripts/check.py` | los seis, extraídos de este `plan.md`, son idénticos byte a byte a los generados, se aplican sin error y dejan la copia igual a `sF4` (`diff -r` vacío); A a C solos la dejan igual a `sC3`. Compuerta, con el borrador de este plan y el `progress.json` dentro: exit 0 · `101 files already formatted` · `All checks passed!` · mypy `96 source files` · `Analyzed 67 files, 224 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1262 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` · `Compuerta superada.` |
| Verificación final | comandos 1 a 7 y 10 a 14, sobre `sF4`, `sC3` y `s0` | los valores que se dan allí; 8, 9, 15 y 16 usan `git` y las copias no lo tienen: 16 sale de `diff -rq` entre `s0` y cada estado |

**Mutantes** (`pytest -q` completo, cada uno en su copia, sobre el estado de su fase):

| Mutante | Qué cambia | Resultado |
|---|---|---|
| MA1 | `index=True` vuelve a `users.id` (sobre A) | `1 failed, 1246 passed, 60 warnings` |
| MA2 | `index=True` vuelve a `audit_logs.id` (sobre A) | `1 failed, 1246 passed, 60 warnings` |
| MA3 | `Index("ix_users_id", "id")` explícito en `User` (sobre A) | `1247 passed, 60 warnings` — **vivo en A, a propósito:** el esquema congelado solo mira `column.index`. Es MB1 |
| MB1 | el mismo `Index` explícito (sobre B) | `1 failed, 1247 passed, 60 warnings`: lo mata `test_no_index_repeats_a_primary_key` |
| MB2 | `index=True` vuelve a `reservations.id` | `3 failed, 1240 passed, 60 warnings, 5 errors` |
| MB3 | `index=True` vuelve a `service_availability_windows.id` | `2 failed, 1241 passed, 60 warnings, 5 errors` |
| MB4 | `index=True` vuelve a `tourist_services.id` | `2 failed, 1246 passed, 60 warnings` |
| MB5 | `index=True` vuelve a `service_images.id` | `2 failed, 1246 passed, 60 warnings` |
| MC1 | el `upgrade()` olvida `ix_reservations_id` | `3 failed, 1251 passed, 60 warnings` |
| MC2 | el `upgrade()` borra también `ix_users_email` | `2 failed, 1252 passed, 60 warnings` |
| MC3 | el `downgrade()` crea `ix_users_id` único | `3 failed, 1251 passed, 60 warnings` |
| MC4 | el `downgrade()` olvida `ix_reservations_id` | `4 failed, 1250 passed, 60 warnings` |
| MC5 | `drop_index(…, if_exists=True)` | `1 failed, 1253 passed, 60 warnings` |
| MC6 | `down_revision` apunta a `b19c3f5a7b32` | `1254 passed, 60 warnings` — **vivo, declarado:** ningún test mira la cadena; `alembic heads` da dos cabezas (`b70a4c1e2d93` y `b80a1d4c7e29`), y lo ven la Verificación final (7) y tu ronda (R2) |
| MC7 | `Index("ix_users_primary_key", "id")` explícito (sobre C) | `1 failed, 1253 passed, 60 warnings`: la guarda; con la guarda de P3 (b), `1254 passed` |
| MF1 | el `server_default` vuelve al modelo | `2 failed, 1260 passed, 60 warnings` |
| MF2 | el `upgrade()` no hace nada | `3 failed, 1259 passed, 60 warnings` |
| MF3 | el `downgrade()` no hace nada | `3 failed, 1259 passed, 60 warnings` |
| MF4 | el `upgrade()` además deja la columna admitir vacío | `3 failed, 1259 passed, 60 warnings` |
| MF5 | el `upgrade()` pone `always` por defecto | `3 failed, 1259 passed, 60 warnings` |

**Alternativas y sondas:**

| Qué | Resultado |
|---|---|
| P1 (b): una sola migración para los dos ítems (sobre F) | `1262 passed, 60 warnings`, con las aserciones de SQL de los dos tests de migración rebajadas a "contiene". F tendría que editar la migración y el test de C: 6 archivos |
| P2 (a): las tres fixtures corren antes el `downgrade()` de `b80a1d4c7e29` (sobre C) | `1254 passed, 60 warnings` |
| P2 (b) mínima: solo las dos fixtures que fallan crean el índice; `:336` y `:346` se borran (sobre C) | `1254 passed, 60 warnings` |
| P3 (b): la guarda mira `column.index` (sobre C) | `18 passed` en su archivo; con MC7, `1254 passed`: vivo |
| P4 (b): `always` en los cinco constructores (sobre F) | `1 failed, 1261 passed, 60 warnings`: `test_a_new_package_is_born_with_a_one_day_lead_and_no_window`, que afirma el modo que el ayudante da. Además, 11 tests (3 + 8) guardarían franjas de un paquete en `always` |
| P5: el test de la antelación (2 casos) en sus tres formas, ante dos sondas (sobre F, solo ese test) | (a) solo el modo: pasa; si el paquete rechazado no dice su modo, **pasa** (por el `NOT NULL`); si el ayudante pierde el modo, **pasa**. (b) control con antelación 1: pasa; primera sonda, **pasa**; segunda, falla. (c) código `SQLITE_CONSTRAINT_CHECK`: pasa; las dos sondas, fallan |
| `alembic` en un SQLite propio con las tablas de `s0`, sellado en `b70a4c1e2d93`, con el código de F | `current` → `b70a4c1e2d93` · `check` → `FAILED: Target database is not up to date.` · `upgrade b80a1d4c7e29` → `Running upgrade b70a4c1e2d93 -> b80a1d4c7e29, primary keys: drop the six ix_<table>_id indexes that repeat them (BE-80)` · `check` → `Target database is not up to date.` · `upgrade head` → `Running upgrade b80a1d4c7e29 -> b81a3e6f0c52, tourist_services: availability_mode without a default (BE-81)` · `check` → `No new upgrade operations detected.` · `current` → `b81a3e6f0c52 (head)` · dos `downgrade -1` (`Running downgrade b81a3e6f0c52 -> b80a1d4c7e29, …` y `b80a1d4c7e29 -> b70a4c1e2d93, …`) · `upgrade head` · `heads` → `b81a3e6f0c52 (head)` |
| `alembic check` con la base en la cabeza pero con los seis índices dentro (tablas de `s0`, sellada sin migrar), con el código de F y con el de C | los dos: `Detected removed index` para los seis y `FAILED: New upgrade operations detected: [('remove_index', Index('ix_audit_logs_id', …)), …]`, seis `remove_index` y **nada del valor por defecto** (confirma B3) |
| SQL de PostgreSQL, offline (`alembic upgrade b70a4c1e2d93:head --sql`) | `BEGIN;` · los seis `DROP INDEX ix_<tabla>_id;` · `UPDATE alembic_version …` · `ALTER TABLE tourist_services ALTER COLUMN availability_mode DROP DEFAULT;` · `UPDATE alembic_version …` · `COMMIT;`. La bajada: `SET DEFAULT 'date_ranges'` y los seis `CREATE INDEX ix_<tabla>_id ON <tabla> (id);` |
| `alembic heads` | C: `b80a1d4c7e29 (head)`; F: `b81a3e6f0c52 (head)`; MC6: dos cabezas |
| El fragmento de PG0 que dice a qué base hablas, con una URL ficticia con clave centinela | `localhost 5432 ecotur_db`; la clave no aparece |

**No medido, y por qué:** (1) **Nada contra PostgreSQL:** los `DROP INDEX`, el `DROP DEFAULT`, el `INSERT` rechazado y
las consultas al catálogo los prueba tu ronda; las salidas de `psql` y `docker` de los pasos son de memoria y están
marcadas. (2) Los bloques de `cmd` (`doskey`, `set`, el reparto en bloques): repiten formas de BE-70 y BE-82, sin
correr. (3) Los comandos con `git` de la Verificación final (8, 9, 15 y 16): las copias no tienen `.git`. (4) La
sustitución de `<fecha>` de la fase D. (5) La skill `test-sanitizer` y el hook de formato: los Anexos salen ya
formateados con el `ruff` del `venv`. (6) Context7 (arriba).

## Objetivo y decisiones bloqueadas

Que ninguna tabla tenga un índice que repite su clave primaria, y que una fila de `tourist_services` sin modo la
rechace la base; sin cambiar ningún contrato y con BE-81 separable de BE-80.

Decidido por David; no se reabre:

1. **A1 y A2:** BE-80 quita `index=True` de las seis claves y una migración borra los seis `ix_<tabla>_id`; los demás
   `index=True` (`app/models/audit.py:36`, `:39`, `:49`, `:52`; `app/models/user.py:41`, `:42`) no se tocan.
2. **A3 y A4:** BE-81 es una migración que quita el valor por defecto, el modelo sin `server_default` y cada test que
   inserta un paquete diciendo su modo; ni la API ni los DTO cambian. Un `INSERT` por SQL sin modo falla en la base.
3. **B1:** un ítem, una carpeta, un plan, un PR y una ronda tuya contra PostgreSQL; las fases de BE-80 primero.
4. **B2:** el plan declara el punto de corte; ninguna fase de BE-80 depende de algo que solo exista con BE-81.
5. **B3:** `alembic/env.py` no se toca; el valor por defecto lo compruebas con una consulta al catálogo (BE-87 aparte).
6. **B4:** BE-81 lleva un ADR nuevo (ADR-0033) que supersede parcialmente a ADR-0027; lo escribe una fase de BE-81.
7. **B5:** las migraciones de origen no se editan, ni `b19b2d4e6a10` por su valor por defecto.
8. **B6:** el estado final y el punto de corte, lado a lado con la línea base; ni los tests ni la cobertura (99,15 %)
   bajan en ninguna fase.
9. **B7:** ningún commit lleva `!`.

## Propuestas

P1 a P6 son C1 a C5 y C7 de la adenda. Cada una, con lo medido; la recomendada es la de los Anexos.

### P1 — Una migración o dos encadenadas (C1)
- **(a) Recomendada — dos:** `b80a1d4c7e29` (BE-80, sobre `b70a4c1e2d93`) y `b81a3e6f0c52` (BE-81, sobre la anterior).
  Si BE-81 no sale, el PR lleva la primera y nada más se toca; si sale, cada una sube y baja por separado
  (`alembic downgrade -1` revierte solo BE-81) y cada una tiene su archivo de tests. *Medida:* `1262 passed`; F en 5
  archivos.
- **(b) Una sola,** que F amplía. *Medida:* `1262 passed`. A cambio, F edita la migración y el test de C (6 archivos,
  por encima del tope), las aserciones exactas del SQL de PostgreSQL de los dos tests pasan a "contiene", y ni tu ronda
  ni un entorno pueden bajar BE-81 sin bajar BE-80.
- **Si eliges (b):** cambian C, F, el Anexo D (punto 2 y alternativa 4 de ADR-0033) y tus pasos PG-80 y PG-81.

### P2 — Cómo arman el esquema anterior las fixtures, si el modelo ya no crea el índice que el `downgrade()` viejo borra (C2)
- **Caso:** `pre_migration_db` de `tests/test_reservations_schema.py:248-261` y de
  `tests/test_service_availability_schema.py:168-181` corren el `downgrade()` de `b19c3f5a7b32` y de `b19b2d4e6a10`,
  que borran `ix_reservations_id` e `ix_service_availability_windows_id` (B5: no se editan).
- **(b) Recomendada — la fixture crea el índice que ese esquema tenía,** con una función corta en cada
  archivo (`_add_the_index_on_id`), y también en `before_one_pending_db` (`:298-311`), cuyo esquema anterior a
  `b70a4c1e2d93` lo tenía. Así `:336` y `:346` siguen diciendo la verdad de ese esquema y no cambian: son siete las
  líneas de aserción que se mueven, no nueve. *Medida:* `1254 passed` en C. Cabe en B (5 archivos) y no depende de la
  migración nueva ni del modo (B2).
- **(b) mínima:** solo las dos fixtures que fallan crean el índice, y se borran `:336` y `:346`. *Medida:* `1254
  passed`. La lista de `:335-348` pasa a describir un esquema que ninguna base tuvo (`b19c3f5a7b32` sin
  `ix_reservations_id`).
- **(a) Correr antes el `downgrade()` de `b80a1d4c7e29`,** que devuelve los seis. *Medida:* `1254 passed`. Es la más
  fiel a la cadena, pero no cabe: las fixtures tienen que cambiar en la fase que quita `index=True` de `service.py` y
  `reservation.py` (sin eso, 10 errores, medido en el RED de B), y en esa fase tendría que estar ya la migración: 6
  archivos sin contar su test. Además ata dos tests de migraciones viejas al nombre de archivo de una nueva.
- **Por qué no se mueven las otras fixtures con el mismo patrón** (`tests/test_email_case.py:89-90`,
  `tests/test_migration_email_verified_at.py:52` y `:63`, `tests/test_migration_party_size.py:58` y `:69`,
  `tests/test_migration_verification_sent_at.py:53` y `:64`, `tests/test_reservations_schema.py:303` y `:308`): sus
  `downgrade()` (`b51f3c9e2a64`, `e50a7c3d9b12`, `b19a1c0f3e21`, `a64d0c2e7f15`, `b70a4c1e2d93`) no nombran ningún
  `ix_<tabla>_id`, y ninguno de sus tests lee los índices sobre `id`, salvo `:335-348`, que cubre (b). *Medido:* con
  el modelo de B, esas cinco fixtures pasan sin tocarse.

### P3 — Que el índice de más no reaparezca (C3)
- **(a) Recomendada — un test sobre todos los índices de todas las tablas,** `test_no_index_repeats_a_primary_key`
  (`tests/test_models_schema.py`, fase B): falla si algún índice cubre exactamente las columnas de la clave primaria,
  venga de `index=True` o de un `Index(...)` explícito. *Medida:* mata MB1 y MC7. **Sin ADR:** no es un patrón nuevo
  ni un contrato ni un trade-off, sino la corrección de un descuido; la regla del estilo de los modelos ya vive en
  AGENTS §3 sin ADR propio (S1). **Texto para AGENTS §3,** al final de la viñeta "Dominio unificado (ADR-0010)" (lo
  commiteas tú después de la última auditoría; ninguna fase toca `AGENTS.md`): "La clave primaria no lleva
  `index=True` ni otro índice sobre sus columnas: su restricción ya la indexa (BE-80; lo comprueba
  `test_no_index_repeats_a_primary_key`)."
- **(b) Un test sobre `column.index` de las claves.** *Medida:* MC7 vive (`1254 passed`).
- **(c) Sin test:** el esquema congelado ya ve `index=True` en las seis tablas de hoy, pero no un `Index` explícito
  (MA3 vive en A) ni una tabla nueva cuyo autor copie `indexed=True` en su entrada.

### P4 — Qué modo declaran los cuatro `_package()` y el constructor en línea (C4)
- **(a) Recomendada — `date_ranges`,** el que reciben hoy por defecto, como dijo la sesión Mentor y aceptaste:
  cada test guarda exactamente lo mismo. *Medida:* E sin cambios en la compuerta, y F mueve una sola línea.
- **(b) `always`.** *Medida:* `1 failed, 1261 passed`, el test que afirma el modo que el ayudante da; y 11 tests (3 de
  `tests/test_service_availability_schema.py`, 8 de `tests/test_service_repository.py`) guardarían franjas de un
  paquete en `always`, lo que ADR-0027 (punto 2) llama mal formado. **No encontré una razón en contra de (a):** sus
  paquetes sin franjas quedan en `date_ranges` sin franjas, como hoy; los tests de esquema no lo juzgan.

### P5 — Los tests de los rincones 1 a 3 (C5)
- **Rincón 2, `test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead`:** se parte en dos (F), con tu lectura
  del 13:24. `test_a_new_package_is_born_with_a_one_day_lead_and_no_window` (camino feliz: con su modo, la base pone la
  antelación en 1) y `test_a_package_that_names_no_mode_is_refused` (camino de fallo: un `INSERT` por SQL sin modo, el
  caso de A4, da `IntegrityError` con el código `SQLITE_CONSTRAINT_NOTNULL` y no deja nada). *Medida:* MF1 los mata.
- **Rincón 1, los dos casos de `test_a_lead_time_below_one_day_is_refused`:** con el modo que les da E, vuelven a fallar
  por el `CHECK`. **(c) Recomendada — afirmarlo por código,** `sqlite3.IntegrityError.sqlite_errorname ==
  "SQLITE_CONSTRAINT_CHECK"`, sin texto (E). *Medida:* la única forma que detecta las dos sondas (tabla de arriba).
  **(a) Solo el modo:** las dos sondas pasan por el `NOT NULL`. **(b) Un control** (el mismo paquete con antelación 1 sí
  se guarda): detecta la segunda sonda y no la primera. El código ata ese test a SQLite, como ya lo está la suite
  (BE-31); si un día corre en PostgreSQL, el código equivalente es `23514`.
- **Rincón 3, `tests/test_models_schema.py:95`:** pasa a `FrozenColumn("availability_mode")` (F).

### P6 — Tus pasos contra PostgreSQL (C7)
- **(a) Recomendada — una ronda en cuatro bloques,** después del commit de F: PG0 (a qué base hablas y `alembic current`
  → `b70a4c1e2d93`), PG-80 (índices sobre `id` antes, 12, y después, 6; `upgrade` hasta `b80a1d4c7e29`, ida y vuelta),
  PG-81 (el valor por defecto leído del catálogo antes y después; el `INSERT` sin modo entre `BEGIN` y `ROLLBACK`, que
  hoy entra y después no; ida y vuelta) y PG-fin (`alembic current` y `alembic check` en la cabeza). Si sale solo
  BE-80: PG0, PG-80 y PG-fin, después del commit de C. Las consultas filtran por tabla y cuentan con `count(*)`; ninguna
  usa `%`, que `cmd` podría leer como variable.
- **(b) Con `alembic check` antes de migrar,** para ver los seis índices: *medido,* no sirve: con la base detrás de la
  cabeza responde `Target database is not up to date.` sin comparar nada. Por eso los índices se cuentan en el catálogo
  y `alembic check` va solo en PG-fin.

## Análisis del redactor

1. **Orden y dependencias.** A y B quitan `index=True` (primero el modelo, como cuando se genera una migración); C, la
   migración. C va después de B porque su test arma el esquema anterior con `create_all` y su `downgrade()`, y eso
   exige los seis modelos limpios. Entre A y C el modelo ya no declara índices que una base migrada aún tiene: ninguna
   base se migra entre fases y la suite no lo ve. D no depende de nada; E va antes que F para que F mueva solo lo suyo
   (medido: sin E, quitar el valor por defecto mueve 46 tests; con E, 1); F depende de C (`down_revision`).
2. **El punto de corte es C.** Nada de A a C depende de BE-81: las fixtures de B crean un índice y no tocan el modo, y
   sus paquetes se guardan con el valor por defecto, que sigue existiendo. La compuerta de C está en verde (B6). Si
   cortas, abres el PR desde el commit de C (una rama nueva en ese commit, la creas tú); si D o E ya existían, quedan
   en `item/be-80` para el ítem propio de BE-81, y no se deshace nada.
3. **Qué congela qué.** `tests/test_models_schema.py` congela el esquema: seis líneas de `indexed=True`, la lista de
   índices de `reservations` y la línea `:95` del valor por defecto. Las fixtures de `tests/test_reservations_schema.py`
   y `tests/test_service_availability_schema.py` rehacen esquemas viejos con las migraciones aplicadas. Los tests de
   `b19b2d4e6a10` que esperan su `DEFAULT` (`:193-209` y `:268-286`, rincón 5) siguen ciertos y no cambian.
4. **Lo que la verificación no citaba** (leído y medido): el nombre de `test_reservations_have_exactly_their_three_indexes`
   (quedan dos: B lo renombra); el docstring de `TouristService` (`app/models/service.py:46-48`), que dice que
   `date_ranges` es el valor por defecto (F lo cambia); el de `_stored_package`
   (`tests/test_service_availability_schema.py:47`, "with no availability value given": E); y que `alembic check` no
   compara nada fuera de la cabeza (P6).
5. **Frases de ADR-0026 y ADR-0027 que deja inexactas BE-81** (B4; leídas enteras; ningún otro ADR habla del valor
   por defecto, medido con `grep` en `docs/adr/`):

   | Línea | Frase | Con BE-81 |
   |---|---|---|
   | ADR-0026 `:3-4` | línea de estado | **cambia:** añade ADR-0033 |
   | ADR-0026 `:23-24` | "`date_ranges` es el valor por defecto de la columna en la base" (punto 1) | **inexacta:** la supersede ADR-0033 |
   | ADR-0026 `:35-36` | "Hasta BE-73, un paquete nuevo no se puede reservar…" | sigue cierta: habla de antes de BE-73 |
   | ADR-0026 `:65-68` | "uno insertado después `('date_ranges', 1)`" (Evidencia) | sigue cierta: describe `b19b2d4e6a10`, que no cambia, y su test sigue |
   | ADR-0027 `:3` | línea de estado | **cambia:** añade ADR-0033 |
   | ADR-0027 `:8-9` | "Siguen vigentes … y el valor por defecto de la columna, `date_ranges`" | **inexacta en esa parte:** la supersede ADR-0033 |
   | ADR-0027 `:31-32` | "El valor por defecto de la columna, `date_ranges`, se queda…" (punto 1) | **inexacta:** la supersede ADR-0033 |
   | ADR-0027 `:76-77` | "después de BE-73 solo lo deja una fila escrita por SQL" | sigue cierta: un `INSERT` que dice `date_ranges` sin franjas |
   | ADR-0027 `:84-86` | "que la base rechace un `INSERT` sin modo es `(backlog BE-81)`" | se cumple; la remisión la recoge ADR-0033 |
   | ADR-0027 `:97-98` | alternativa 1, "`date_ranges` por defecto" en el alta | habla de la API, no de la columna: no cambia |

6. **Riesgos.** (a) El CI no migra contra PostgreSQL y el CD sí, en los tres entornos: tu ronda es la prueba. (b) Una
   cadena rota (MC6) no la ve la suite: la ven `alembic heads` (Verificación final, 7) y tu `upgrade`. (c) En SQLite el
   test de F reconstruye la tabla (`batch_alter_table`); en PostgreSQL es un solo `ALTER` (SQL offline, medido), y el
   test comprueba que la reconstrucción conserva las filas y el `CHECK`. (d) `DROP INDEX` sin `CONCURRENTLY` bloquea su
   tabla mientras corre (de memoria); las tablas de los tres entornos son pequeñas.
7. **Qué NO se toca:** las cinco migraciones de origen y `b19b2d4e6a10` (B5), con sus tests; `alembic/env.py` (B3);
   los otros `index=True` (A2); la API, los DTO y el cliente; `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md` y
   `docs/backlog.md` (los editan David o la sesión de cierre); el número de versión (ADR-0025).

## Regla de alcance

**Sí:** los 17 archivos de las fases (9 hasta el punto de corte): `app/models/` 4, `alembic/versions/` 2 nuevos,
`tests/` 8 (2 nuevos), `docs/adr/` 3 (1 nuevo). **No:** activar `compare_server_default` (BE-87); ruff sobre las
migraciones (BE-84); los índices de lectura de reservas (BE-86); los `.pyc` del rincón 8; un test de la cadena de
migraciones (R2). Lo que aparezca fuera va a Residuales.

## Fases

Cómo se aplica un Anexo: se copia el bloque entre `~~~~diff` y `~~~~` a un archivo fuera del repositorio, sin esas dos
líneas, y desde la raíz se aplica con `git -c core.autocrlf=false apply`. En A, B, C y F, primero con
`--include="tests/*"` (RED) y luego con `--exclude="tests/*"` (GREEN); D y E, enteros (D no tiene tests; E solo tiene
tests). La compuerta: `./venv/Scripts/python.exe scripts/check.py`. Los números esperados son los medidos.

**Autoverificación:** ninguna fase pasa de cinco archivos ni de un dominio (el esquema en A, B, C, E y F; los ADR en
D); A es la más pequeña (cuatro líneas cambiadas en tres archivos).

### Fase A — `users` y `audit_logs`: la clave primaria sin `index=True` (la más pequeña)
- **Archivos (3):** `app/models/user.py`, `app/models/audit.py`, `tests/test_models_schema.py`.
- **Cambios exactos:** Anexo A. `id: Mapped[int] = mapped_column(primary_key=True)` en los dos modelos; en el esquema
  congelado, `"id": FrozenColumn("INTEGER", primary_key=True)` en `users` y `audit_logs`.
- **Tests (RED primero):** las dos líneas del esquema congelado. Esperado: `2 failed, 1245 passed, 60 warnings`
  (`[audit_logs]` y `[users]`).
- **Criterio de aceptación:** compuerta en 0 con `1247 passed, 60 warnings`, 99,15 %, 99 archivos, mypy 94; MA1 y MA2
  muertos.
- **Fuera de alcance:** los otros `index=True` de los dos modelos (A2); las otras cuatro tablas (B); la migración (C).
- **Commit:**
  ```
  refactor(models): drop index=True from the users and audit_logs keys

  index=True next to primary_key=True on a model's id created an index
  ix_<table>_id on the column the primary key already indexes (backlog
  BE-80, residual R4 of BE-19). Every insert paid for it and no read
  needed it.

  - app/models/user.py, app/models/audit.py: the id is the primary key
    and nothing else.
  - tests/test_models_schema.py: the frozen schema says so.

  The other index=True of both models (cedula, email and four columns
  of audit_logs) stay. The databases keep the indexes until the
  migration of BE-80 drops all six.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — Las otras cuatro tablas, la guarda y las fixtures de las migraciones viejas
- **Archivos (5):** `app/models/service.py`, `app/models/reservation.py`, `tests/test_models_schema.py`,
  `tests/test_reservations_schema.py`, `tests/test_service_availability_schema.py`.
- **Cambios exactos:** Anexo B. Las cuatro `id` sin `index=True`; en el esquema congelado, sus cuatro líneas;
  `test_reservations_have_exactly_their_three_indexes` pasa a `…_two_indexes`, sin `"ix_reservations_id",`; el test
  nuevo `test_no_index_repeats_a_primary_key` (P3); `_add_the_index_on_id` en los dos archivos de fixtures, llamada
  después de `create_all` en `pre_migration_db` (los dos archivos) y en `before_one_pending_db` (P2).
- **Tests (RED primero):** los anteriores. Esperado: `6 failed, 1232 passed, 60 warnings, 10 errors` (los 10 errores:
  el índice ya existe, porque el modelo aún lo crea).
- **Criterio de aceptación:** compuerta en 0 con `1248 passed, 60 warnings`, 99,15 %, 99 archivos, mypy 94; MB1 a MB5
  muertos; `tests/test_reservations_schema.py:336` y `:346` sin cambios.
- **Fuera de alcance:** la migración (C); las migraciones de origen y sus `downgrade()` (B5); las fixtures de P2 que no
  se mueven.
- **Commit:**
  ```
  refactor(models): drop index=True from the package and reservation keys

  The same index=True on the primary key of tourist_services,
  service_images, service_availability_windows and reservations
  (backlog BE-80), and a test so that no model brings it back.

  - app/models/service.py, app/models/reservation.py: the id is the
    primary key and nothing else.
  - tests/test_models_schema.py: the frozen schema; reservations has
    two indexes; test_no_index_repeats_a_primary_key fails if an index
    of any table covers exactly its primary key, by index=True or by an
    explicit Index.
  - tests/test_reservations_schema.py and
    tests/test_service_availability_schema.py: the fixtures that rebuild
    the schema before an old migration create the ix_<table>_id that
    schema had. create_all no longer does, and the old downgrade drops
    it; the applied migrations stay as they are.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — La migración `b80a1d4c7e29` borra los seis índices (punto de corte)
- **Archivos (2):** `alembic/versions/b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py` (nuevo),
  `tests/test_migration_primary_key_indexes.py` (nuevo).
- **Cambios exactos:** Anexo C. `upgrade()`: seis `op.drop_index`, en el orden de las migraciones que los crearon;
  `downgrade()`: seis `op.create_index(…, ['id'], unique=False)`. Nada más.
- **Tests (RED primero):** 6. En un SQLite propio (`create_all` y el `downgrade()`): el `upgrade()` quita los seis y
  deja cualquier otro índice igual; el `downgrade()` los devuelve sobre `id` y no únicos; un segundo `upgrade()` y un
  segundo `downgrade()` fallan; el SQL de PostgreSQL de cada sentido, exacto. Esperado: `2 failed, 1248 passed, 60
  warnings, 4 errors` (`FileNotFoundError`).
- **Criterio de aceptación:** compuerta en 0 con `1254 passed, 60 warnings`, 99,15 %, 100 archivos, mypy 95;
  `./venv/Scripts/python.exe -m alembic heads` → `b80a1d4c7e29 (head)`; MC1 a MC5 y MC7 muertos; MC6 vivo y declarado.
- **Fuera de alcance:** BE-81; `alembic/env.py` (B3); las migraciones de origen (B5).
- **Después del commit: punto de corte (B2).** Si BE-81 no sigue: tus pasos PG0, PG-80 y PG-fin, y el PR.
- **Commit:**
  ```
  refactor(db): drop the six indexes that repeated a primary key

  The models stopped declaring ix_<table>_id in the two previous
  commits, but every database still has the six indexes the first
  migrations created (backlog BE-80).

  - alembic: b80a1d4c7e29 drops ix_users_id, ix_tourist_services_id,
    ix_service_images_id, ix_audit_logs_id,
    ix_service_availability_windows_id and ix_reservations_id, and its
    downgrade creates them again as they were. Each primary key keeps
    the index of its own constraint, so reading by id does not change.
    The five migrations that created them are applied and stay as they
    are.
  - tests/test_migration_primary_key_indexes.py: the migration both ways
    on a SQLite database of its own, and its SQL for PostgreSQL.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — ADR-0033 y las líneas de estado de ADR-0026 y ADR-0027
- **Archivos (3):** `docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md` (nuevo),
  `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`,
  `docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md`.
- **Cambios exactos:** Anexo D, y `<fecha>` (una vez en cada archivo) por la fecha de aprobación de la línea
  **Estado** de este plan. En los dos ADR aceptados cambia solo su línea de estado (Análisis, punto 5).
- **Tests (RED primero):** no aplica (documentación). Comprobación: `scripts/check.py --no-tests` en verde y
  `grep -c "<fecha>" docs/adr/0033-*.md docs/adr/0026-*.md docs/adr/0027-*.md` → `0`, `0` y `0`.
- **Criterio de aceptación:** los tres archivos son los del Anexo D con la fecha; nada más cambia.
- **Fuera de alcance:** `AGENTS.md` (R1), `docs/CONTEXT.md` y el backlog.
- **Commit:**
  ```
  docs(adr): add ADR-0033, availability_mode without a default

  ADR-0027 kept date_ranges as the default of availability_mode,
  although the API requires the mode: only a row inserted by SQL
  without one got it, and became a package in date_ranges with no
  window that nobody chose. David decided to drop the default (backlog
  BE-81), so the database refuses that row.

  Inverting a sentence is a new ADR, not an addendum (ADR-0009, point
  3). ADR-0033 supersedes that sentence of ADR-0027, point 1, what its
  "Supersede parcialmente" line says of the same default, and the last
  sentence of ADR-0026, point 1, which ADR-0027 had left in force. The
  status lines of both name it.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — Los cinco paquetes de prueba dicen su modo
- **Archivos (5):** `tests/test_reservations_schema.py`, `tests/test_service_availability_schema.py`,
  `tests/test_service_repository.py`, `tests/test_fixtures_contract.py`, `tests/test_migration_party_size.py`.
- **Cambios exactos:** Anexo E. Los cuatro `_package()` y el constructor de la fixture de
  `tests/test_migration_party_size.py` dan `availability_mode=AvailabilityMode.date_ranges` (P4); el docstring de
  `_stored_package`; `_broken_constraint`, que lee `sqlite_errorname`, y la aserción
  `"SQLITE_CONSTRAINT_CHECK"` en el test de la antelación (P5).
- **Tests (RED primero):** E no cambia lo que guarda ningún test; su RED se mide con el modelo de F aplicado solo (sin
  la línea del `server_default`): sobre D, `33 failed, 1208 passed, 60 warnings, 13 errors`; sobre E, `1 failed, 1253
  passed, 60 warnings`, solo `[tourist_services]`, que congela el valor y cambia en F.
- **Criterio de aceptación:** compuerta en 0 con `1254 passed, 60 warnings`, 99,15 %, 100 archivos, mypy 95; la medida
  de arriba.
- **Fuera de alcance:** el modelo y la migración (F); los siete constructores que ya dan el modo (verificación,
  línea 67).
- **Commit:**
  ```
  test(services): name the availability mode of every test package

  Four test helpers and one fixture stored a package without a mode, so
  the column default chose date_ranges for them (backlog BE-81,
  ADR-0033). They now name date_ranges, what they got, so each test
  keeps testing the same thing once the default is gone.

  Without the default, the CHECK test of the lead time passed for a
  wrong reason: the missing mode failed first. It now asserts the kind
  of constraint SQLite reports, SQLITE_CONSTRAINT_CHECK, which is a
  result code and not a message.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase F — El modelo y la migración `b81a3e6f0c52`, sin valor por defecto
- **Archivos (5):** `app/models/service.py`,
  `alembic/versions/b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py` (nuevo),
  `tests/test_migration_availability_mode_default.py` (nuevo), `tests/test_models_schema.py`,
  `tests/test_service_availability_schema.py`.
- **Cambios exactos:** Anexo F. Sin `server_default` y con su docstring al día; la migración, con
  `batch_alter_table` como `b19b2d4e6a10`: `alter_column('availability_mode', server_default=None)` y, al bajar,
  `server_default='date_ranges'`; `:95` del esquema congelado; el test del rincón 2, partido en dos (P5).
- **Tests (RED primero):** 7 de la migración (sube y baja en un SQLite propio con dos paquetes: el valor por defecto
  desaparece y la columna sigue sin admitir vacío, un `INSERT` sin modo da `IntegrityError`, el `CHECK` de la antelación
  sobrevive a la reconstrucción, cada paquete conserva su modo, al bajar vuelve `date_ranges`, y el SQL de PostgreSQL
  de cada sentido, exacto), los dos del rincón 2 y `[tourist_services]`. Esperado: `4 failed, 1253 passed, 60 warnings,
  5 errors`.
- **Criterio de aceptación:** compuerta en 0 con `1262 passed, 60 warnings`, 99,15 %, 101 archivos, mypy 96;
  `alembic heads` → `b81a3e6f0c52 (head)`; MF1 a MF5 muertos.
- **Fuera de alcance:** `alembic/env.py` y `compare_server_default` (B3, BE-87); `b19b2d4e6a10` y sus tests (B5); la
  API y los DTO (A3).
- **Después del commit:** tu ronda completa, PG0 a PG-fin.
- **Commit:**
  ```
  feat(services): refuse a package without a mode in the database

  tourist_services.availability_mode loses its default (backlog BE-81,
  ADR-0033): the database refuses a row that names no mode, from the
  application or from a manual INSERT. The API already required the
  mode, so no contract changes.

  - app/models/service.py: no server_default, and the docstring says so.
  - alembic: b81a3e6f0c52 drops the default and changes no row; its
    downgrade gives date_ranges back. b19b2d4e6a10, which created it,
    is applied and stays as it is.
  - tests: the frozen schema; a manual INSERT without a mode is refused
    with SQLite's NOT NULL code; the migration both ways on a SQLite
    database of its own keeps the rows and the CHECK of the lead time,
    and its SQL for PostgreSQL is one ALTER.

  alembic check does not compare defaults (backlog BE-87); a query on
  the catalog shows the change.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David contra PostgreSQL (`cmd`; una ronda, después del commit de F; si sale solo BE-80, después del de C)

Desde `C:\projects\ecotur-asoprado`, todo en la **ventana 1**, con el contenedor `ecotur_postgres` arriba (PostgreSQL
16, puerto 5432; el 5433 es el PostgreSQL instalado en tu Windows) y el `.env` apuntando a él. No hace falta uvicorn.
**Medido por este plan:** las salidas de `alembic` (en SQLite) y el SQL que recibe PostgreSQL (offline). **De
memoria:** las salidas de `psql` y de `docker`. Cada `set` va en su bloque. Cada salida, literal, a la bitácora;
ninguna clave. Solo lo que va en negrita detiene. Ningún paso deja datos: el `INSERT` va entre `BEGIN` y `ROLLBACK`.

**PG0 — a qué base hablas (ventana 1).**

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

```cmd
set C=from app.core.config import get_database_settings as s
```

```cmd
set C=%C%; from sqlalchemy.engine import make_url as m
```

```cmd
set C=%C%; u = m(s().database_url)
```

```cmd
set C=%C%; print(u.host, u.port, u.database)
```

```cmd
venv\Scripts\python.exe -c "%C%"
```

Esperado (medido con una URL ficticia): `localhost 5432 ecotur_db` (o `127.0.0.1`), sin la clave. **Si dice `5433` u otra
base, se detiene.**

```cmd
venv\Scripts\python.exe -m alembic current
```

Esperado (medido en SQLite; antes van dos líneas `INFO`): `b70a4c1e2d93`. **Si da otra revisión, se detiene.**

Tres atajos para las consultas, sin salida:

```cmd
set T='users','tourist_services','service_images'
```

```cmd
set T=%T%,'service_availability_windows','reservations','audit_logs'
```

```cmd
set W=tablename IN (%T%) AND right(indexdef, 4) = '(id)'
```

**PG-80 — los índices sobre `id` (ventana 1).**

```cmd
Q "SELECT count(*) FROM pg_indexes WHERE %W%;"
Q "SELECT tablename, indexname FROM pg_indexes WHERE %W% ORDER BY 1, 2;"
```

Esperado (de memoria): `12`, y doce filas, dos por tabla: `<tabla>_pkey` e `ix_<tabla>_id`. **Si no es 12, se
detiene:** la base no tiene el esquema que la migración espera.

```cmd
venv\Scripts\python.exe -m alembic upgrade b80a1d4c7e29
```

Esperado (medido en SQLite): `Running upgrade b70a4c1e2d93 -> b80a1d4c7e29, primary keys: drop the six ix_<table>_id
indexes that repeat them (BE-80)`. **Si sale un error, se detiene;** la migración corre en una transacción y no deja
nada a medias (SQL offline, medido).

```cmd
Q "SELECT count(*) FROM pg_indexes WHERE %W%;"
Q "SELECT tablename, indexname FROM pg_indexes WHERE %W% ORDER BY 1, 2;"
```

Esperado: **`6`**, y las seis `<tabla>_pkey`. **Si no es 6, se detiene.** Ida y vuelta:

```cmd
venv\Scripts\python.exe -m alembic downgrade -1
Q "SELECT count(*) FROM pg_indexes WHERE %W%;"
venv\Scripts\python.exe -m alembic upgrade b80a1d4c7e29
Q "SELECT count(*) FROM pg_indexes WHERE %W%;"
```

Esperado: `Running downgrade b80a1d4c7e29 -> b70a4c1e2d93, …` (medido), `12`, `Running upgrade b70a4c1e2d93 ->
b80a1d4c7e29, …` y `6`. **Si sale solo BE-80, sigue en PG-fin.**

**PG-81 — el valor por defecto (ventana 1; solo con BE-81).** Dos atajos más, sin salida:

```cmd
set D=table_name = 'tourist_services' AND column_name = 'availability_mode'
```

```cmd
set I=INSERT INTO tourist_services (name, category, base_price, party_size, is_available)
```

```cmd
set I=%I% VALUES ('Prueba Sin Modo', 'otro', 50000, 2, false)
```

Antes de migrar:

```cmd
Q "SELECT column_default FROM information_schema.columns WHERE %D%;"
Q "SELECT availability_mode, count(*) FROM tourist_services GROUP BY 1 ORDER BY 1;"
Q "BEGIN; %I%; ROLLBACK;"
```

Esperado (de memoria): `'date_ranges'::availability_mode`; los modos y sus cuentas, que se anotan; y `BEGIN`, `INSERT 0
1`, `ROLLBACK`: hoy la base acepta el paquete sin modo, y el `ROLLBACK` no deja nada.

```cmd
venv\Scripts\python.exe -m alembic upgrade head
```

Esperado (medido en SQLite): `Running upgrade b80a1d4c7e29 -> b81a3e6f0c52, tourist_services: availability_mode without
a default (BE-81)`.

```cmd
Q "SELECT column_default FROM information_schema.columns WHERE %D%;"
Q "SELECT availability_mode, count(*) FROM tourist_services GROUP BY 1 ORDER BY 1;"
Q "BEGIN; %I%; ROLLBACK;"
Q "SELECT count(*) FROM tourist_services WHERE name = 'Prueba Sin Modo';"
```

Esperado: el valor vacío (una fila en blanco, `(1 row)`); **los mismos modos y cuentas que antes**; **una línea
`ERROR:  null value in column "availability_mode" …` (de memoria): si sale `INSERT 0 1`, se detiene**; y `0`. Ida y
vuelta:

```cmd
venv\Scripts\python.exe -m alembic downgrade -1
Q "SELECT column_default FROM information_schema.columns WHERE %D%;"
venv\Scripts\python.exe -m alembic upgrade head
Q "SELECT column_default FROM information_schema.columns WHERE %D%;"
```

Esperado: `Running downgrade b81a3e6f0c52 -> b80a1d4c7e29, …` (medido), `'date_ranges'::availability_mode`, `Running
upgrade b80a1d4c7e29 -> b81a3e6f0c52, …` y el valor vacío.

**PG-fin — la base y el modelo coinciden (ventana 1).**

```cmd
venv\Scripts\python.exe -m alembic current
venv\Scripts\python.exe -m alembic check
```

Esperado (medido en SQLite): `b81a3e6f0c52 (head)` (si sale solo BE-80, `b80a1d4c7e29 (head)`) y `No new upgrade
operations detected.` **Si `check` lista operaciones, se detiene y se trae:** es hallazgo para la auditoría, no se
corrige de paso. (`check` no ve el valor por defecto, B3: eso lo dijo PG-81.)

## Verificación final

Desde la raíz, en Git Bash, con las seis fases hechas. Los números cuentan también el texto que este plan dicta. Medidos
con estos comandos sobre la copia final (`sF4`), la del corte (`sC3`) y, donde dice "era", la limpia (`s0`); el 14, con
la fecha sin sustituir, dio 1, 1 y 1; 8, 9, 15 y 16 usan `git` (16 sale de `diff -rq` entre las copias).

```bash
# 1. Claves primarias con index=True en app/ → 0 (eran 6; en el corte, 0)
grep -rn --include=*.py "primary_key=True, index=True" app/ | wc -l
# 2. El esquema congelado no indexa ningún id → 0 (eran 6; en el corte, 0)
grep -c 'primary_key=True, indexed=True' tests/test_models_schema.py
# 3. Los seis nombres → 30: app 0, tests 6, alembic 24 (eran 15: 0, 3 y 12; en el corte, 30). En tests, :336 y :346 y las dos _add_the_index_on_id (docstring y sentencia); en alembic, los 12 de las migraciones de origen y los 12 de b80a1d4c7e29
grep -rnE --include=*.py "ix_(users|tourist_services|service_images|service_availability_windows|reservations|audit_logs)_id\b" app tests alembic | wc -l
# 4. Fixtures con create_all o un downgrade → 5 y 3 (eran 4 y 2): el docstring de _add_the_index_on_id, una vez en cada archivo
grep -c 'create_all\|_migrate(connection, "downgrade"' tests/test_reservations_schema.py tests/test_service_availability_schema.py
# 5. A2: los demás index=True → 6, intactos (eran 12 con los de las claves)
grep -rn --include=*.py "index=True" app/ | wc -l
# 6. La guarda de P3 → 1 (era 0)
grep -c "def test_no_index_repeats_a_primary_key" tests/test_models_schema.py
# 7. Migraciones → 15 (eran 13; en el corte, 14); una sola cabeza → b81a3e6f0c52 (head) (en el corte, b80a1d4c7e29 (head))
ls alembic/versions/*.py | wc -l; ./venv/Scripts/python.exe -m alembic heads
# 8. B5: ninguna migración aplicada cambia → 0
git diff --name-only 30ad787..HEAD -- alembic/versions | grep -vc "b80a1d4c7e29\|b81a3e6f0c52"
# 9. B3: alembic/env.py no cambia y no compara valores por defecto → 0 y 0
git diff --name-only 30ad787..HEAD -- alembic/env.py | wc -l; grep -c "compare_server_default" alembic/env.py
# 10. BE-81: el valor por defecto en el modelo y en el esquema congelado → 0 y 0 (eran 1 y 1; en el corte, 1 y 1)
grep -rn --include=*.py "server_default=AvailabilityMode" app/ | wc -l; grep -c 'availability_mode.*server_default' tests/test_models_schema.py
# 11. El docstring del modelo ya no dice que la columna tiene uno → 0 (era 1)
grep -c "column's default" app/models/service.py
# 12. Los cinco paquetes de prueba dicen su modo → 1 en cada archivo (eran 0)
grep -c 'availability_mode=AvailabilityMode\|"availability_mode": AvailabilityMode' tests/test_reservations_schema.py tests/test_service_availability_schema.py tests/test_service_repository.py tests/test_fixtures_contract.py tests/test_migration_party_size.py
# 13. P5: los dos rechazos se distinguen por código → 2 (era 0)
grep -c "SQLITE_CONSTRAINT_" tests/test_service_availability_schema.py
# 14. ADR-0033 → 1; lo nombran las líneas de estado de ADR-0026 y ADR-0027 → 1 y 1 (eran 0 y 0); ningún <fecha> → 0, 0 y 0
ls docs/adr/0033-* | wc -l; grep -c "ADR-0033" docs/adr/0026-*.md docs/adr/0027-*.md; grep -c "<fecha>" docs/adr/0033-*.md docs/adr/0026-*.md docs/adr/0027-*.md
# 15. B7: ningún commit con ! → 0
git log --format=%s 30ad787..HEAD | grep -c '!:'
# 16. Alcance → 17 archivos: app 4, alembic 2, tests 8, docs/adr 3 (en el corte, 9: app 4, alembic 1, tests 4)
git diff --name-only 30ad787..HEAD -- app tests alembic docs/adr conftest.py pyproject.toml constraints.txt .env.example | wc -l
# 17. Compuerta → exit 0; 1262 passed; cobertura ≥ 99,15 % (medido 99,15 %); 101 files; mypy 0 en 96; 4 kept (en el corte: 1254, 100 y 95)
./venv/Scripts/python.exe scripts/check.py
```

Y tu ronda PG0 a PG-fin, con su salida en la bitácora.

## Residuales

- **R1 — AGENTS §3** (los commiteas tú tras la última auditoría; ninguna fase toca `AGENTS.md`). BE-80: el texto de P3.
  BE-81, en la viñeta "Franjas (ADR-0027)": "el modo es obligatorio al crear" pasa a "el modo es obligatorio al crear,
  y la base rechaza una fila sin él (`availability_mode` no tiene valor por defecto; ADR-0033)", y la viñeta nombra
  ADR-0033 en su título.
- **R2 — Nadie vigila la cadena de migraciones** (MC6 vive: un `down_revision` equivocado deja dos cabezas y la suite
  pasa). Un test que lea `alembic/versions` y compruebe una sola cabeza lo vería; lo ven hoy `alembic heads` y el
  `upgrade` del CD, que falla con dos cabezas (de memoria). Destino sugerido: fila nueva en `B-FUTURO`, Baja.
- **R3 — `alembic check` solo compara con la base en la cabeza** (medido: `Target database is not up to date.`, de
  `alembic/autogenerate/api.py:608`). Corrige el aviso D de la adenda ("reporta los seis índices cuando … la base los
  tiene"): lo hace solo con la base sellada en la cabeza. Destino: nota en la fila BE-87.
- **R4 — Datos de la verificación que el plan corrige** (para la bitácora): cambian siete líneas de aserción y no nueve
  (P2); el nombre `test_reservations_have_exactly_their_three_indexes`; los docstrings de `TouristService` y de
  `_stored_package`, que la verificación no citaba.
- **R5 — `docs/CONTEXT.md`** dirá, al cierre, que las claves no tienen índice propio y que la columna no tiene valor
  por defecto (la sesión de cierre).

## Referencias

Context7 no conectó en esta sesión: ninguna se contrastó con Context7. Versiones de `constraints.txt` y del `venv`; los
enlaces son de memoria y no se abrieron.

- Alembic · 1.18.4 · `batch_alter_table` y `alter_column(server_default=None)`, "Set to ``None`` to have the default
  removed" (`venv/Lib/site-packages/alembic/operations/ops.py:1910`) ·
  https://alembic.sqlalchemy.org/en/latest/ops.html · medido en el test de F y en el SQL offline
- Alembic · 1.18.4 · `alembic check`, que no compara si la base no está en la cabeza
  (`venv/Lib/site-packages/alembic/autogenerate/api.py:608`) · https://alembic.sqlalchemy.org/en/latest/api/commands.html ·
  medido
- Alembic · 1.18.4 · modo offline (`--sql`, `as_sql`) · https://alembic.sqlalchemy.org/en/latest/offline.html · medido
- SQLAlchemy · 2.0.48 · `Inspector.get_indexes`, `Table.indexes`, `Table.primary_key` ·
  https://docs.sqlalchemy.org/en/20/core/reflection.html · medido en la suite
- Python · 3.14.3 · `sqlite3.Error.sqlite_errorname` (desde 3.11; SQLite 3.50.4) ·
  https://docs.python.org/3/library/sqlite3.html#sqlite3.Error.sqlite_errorname · medido en la suite y en las sondas de P5
- PostgreSQL · 16 · `pg_indexes`, `information_schema.columns`, `DROP INDEX` ·
  https://www.postgresql.org/docs/16/view-pg-indexes.html · sin medir: tu ronda

## Anexos — parches exactos de cada fase

Generados con `git diff --no-index` entre los estados de dos fases seguidas, con las rutas relativas a la raíz.
Extraídos de este `plan.md` y aplicados en orden con `git -c core.autocrlf=false apply` sobre una copia limpia de
`30ad787`, dejan los archivos del estado final ("Qué medí"). ADR-0033 y las dos líneas de estado van con `<fecha>` por
sustituir.

### Anexo A — fase A

~~~~diff
diff --git a/app/models/audit.py b/app/models/audit.py
index c3ac6e3..2ec9f5c 100644
--- a/app/models/audit.py
+++ b/app/models/audit.py
@@ -30,7 +30,7 @@ class AuditLog(Base):
 
     __tablename__ = "audit_logs"
 
-    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    id: Mapped[int] = mapped_column(primary_key=True)
 
     # "User" or "TouristService"
     entity_name: Mapped[str] = mapped_column(String(50), index=True)
diff --git a/app/models/user.py b/app/models/user.py
index 48cd9d8..cc49d23 100644
--- a/app/models/user.py
+++ b/app/models/user.py
@@ -37,7 +37,7 @@ class User(Base):
     # the database refuses any other spelling, whatever path writes it.
     __table_args__ = (CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),)
 
-    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    id: Mapped[int] = mapped_column(primary_key=True)
     cedula: Mapped[str] = mapped_column(String(13), unique=True, index=True)
     email: Mapped[str] = mapped_column(String(150), unique=True, index=True)
     password_hash: Mapped[str] = mapped_column(String(255))
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
index c153c08..df41a86 100644
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -70,7 +70,7 @@ def _describe(column: Column[Any]) -> FrozenColumn:
 
 EXPECTED: dict[str, dict[str, FrozenColumn]] = {
     "users": {
-        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "id": FrozenColumn("INTEGER", primary_key=True),
         "cedula": FrozenColumn("VARCHAR(13)", indexed=True, unique=True),
         "email": FrozenColumn("VARCHAR(150)", indexed=True, unique=True),
         "password_hash": FrozenColumn("VARCHAR(255)"),
@@ -124,7 +124,7 @@ EXPECTED: dict[str, dict[str, FrozenColumn]] = {
         "updated_at": FrozenColumn(TZ, server_default="now()", onupdate="now()"),
     },
     "audit_logs": {
-        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "id": FrozenColumn("INTEGER", primary_key=True),
         "entity_name": FrozenColumn("VARCHAR(50)", indexed=True),
         "entity_id": FrozenColumn("VARCHAR(50)", indexed=True),
         "action": FrozenColumn("audit_action_enum"),
~~~~

### Anexo B — fase B

~~~~diff
diff --git a/app/models/reservation.py b/app/models/reservation.py
index 1efbc4e..f1167d8 100644
--- a/app/models/reservation.py
+++ b/app/models/reservation.py
@@ -111,7 +111,7 @@ class Reservation(Base):
         ),
     )
 
-    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    id: Mapped[int] = mapped_column(primary_key=True)
     service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="RESTRICT"))
     user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
     reservation_date: Mapped[date] = mapped_column()
diff --git a/app/models/service.py b/app/models/service.py
index 580580b..97404b7 100644
--- a/app/models/service.py
+++ b/app/models/service.py
@@ -56,7 +56,7 @@ class TouristService(Base):
         ),
     )
 
-    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    id: Mapped[int] = mapped_column(primary_key=True)
     name: Mapped[str] = mapped_column(String(150))
     description: Mapped[str | None] = mapped_column(Text)
     category: Mapped[ServiceCategory] = mapped_column(
@@ -91,7 +91,7 @@ class ServiceImage(Base):
 
     __tablename__ = "service_images"
 
-    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    id: Mapped[int] = mapped_column(primary_key=True)
     service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="CASCADE"))
     image_url: Mapped[str] = mapped_column(Text)
     is_primary: Mapped[bool | None] = mapped_column(default=False)
@@ -119,7 +119,7 @@ class ServiceAvailabilityWindow(Base):
         ),
     )
 
-    id: Mapped[int] = mapped_column(primary_key=True, index=True)
+    id: Mapped[int] = mapped_column(primary_key=True)
     service_id: Mapped[int] = mapped_column(ForeignKey("tourist_services.id", ondelete="CASCADE"))
     start_date: Mapped[date] = mapped_column()
     end_date: Mapped[date] = mapped_column()
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
index df41a86..0f80361 100644
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -86,7 +86,7 @@ EXPECTED: dict[str, dict[str, FrozenColumn]] = {
         "verification_sent_at": FrozenColumn(TZ, nullable=True),
     },
     "tourist_services": {
-        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "id": FrozenColumn("INTEGER", primary_key=True),
         "name": FrozenColumn("VARCHAR(150)"),
         "description": FrozenColumn("TEXT", nullable=True),
         "category": FrozenColumn("servicecategory", default=ServiceCategory.otro),
@@ -99,20 +99,20 @@ EXPECTED: dict[str, dict[str, FrozenColumn]] = {
         "deleted_at": FrozenColumn(TZ, nullable=True),
     },
     "service_images": {
-        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "id": FrozenColumn("INTEGER", primary_key=True),
         "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "CASCADE")),
         "image_url": FrozenColumn("TEXT"),
         "is_primary": FrozenColumn("BOOLEAN", nullable=True, default=False),
         "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
     },
     "service_availability_windows": {
-        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "id": FrozenColumn("INTEGER", primary_key=True),
         "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "CASCADE")),
         "start_date": FrozenColumn("DATE"),
         "end_date": FrozenColumn("DATE"),
     },
     "reservations": {
-        "id": FrozenColumn("INTEGER", primary_key=True, indexed=True),
+        "id": FrozenColumn("INTEGER", primary_key=True),
         "service_id": FrozenColumn("INTEGER", foreign_key=("tourist_services.id", "RESTRICT")),
         "user_id": FrozenColumn("INTEGER", foreign_key=("users.id", "RESTRICT")),
         "reservation_date": FrozenColumn("DATE"),
@@ -207,16 +207,29 @@ def test_unpaid_reservation_index_compiles_with_its_where(dialect: Any) -> None:
     assert str(ddl) == EXPECTED_UNPAID_RESERVATION_INDEX
 
 
-def test_reservations_have_exactly_their_three_indexes() -> None:
+def test_reservations_have_exactly_their_two_indexes() -> None:
+    """Both partial unique indexes, and none on id: the primary key has its own (BE-80)."""
     indexes = Base.metadata.tables["reservations"].indexes
 
     assert sorted(str(index.name) for index in indexes) == [
-        "ix_reservations_id",
         "uq_reservation_active_service_date",
         "uq_reservation_one_pending_per_user",
     ]
 
 
+def test_no_index_repeats_a_primary_key() -> None:
+    """A primary key is indexed by its own constraint; one more index on it is a copy (BE-80)."""
+    repeated = [
+        str(index.name)
+        for table in Base.metadata.tables.values()
+        for index in table.indexes
+        if [column.name for column in index.columns]
+        == [column.name for column in table.primary_key.columns]
+    ]
+
+    assert repeated == []
+
+
 def test_check_constraints_keep_their_names_and_conditions() -> None:
     found: dict[str, dict[str, str]] = {}
     for table in Base.metadata.tables.values():
diff --git a/tests/test_reservations_schema.py b/tests/test_reservations_schema.py
index 883bde9..9616e67 100644
--- a/tests/test_reservations_schema.py
+++ b/tests/test_reservations_schema.py
@@ -245,12 +245,22 @@ def _insert(connection: Connection, status: str, day: str = "2027-06-20") -> Non
     )
 
 
+def _add_the_index_on_id(connection: Connection) -> None:
+    """Creates ix_reservations_id, which the table had from b19c3f5a7b32 until BE-80.
+
+    The models no longer declare it (BE-80), so create_all leaves it out. The schema before
+    each migration under test had it, and the downgrade of b19c3f5a7b32 drops it.
+    """
+    connection.execute(text("CREATE INDEX ix_reservations_id ON reservations (id)"))
+
+
 @pytest.fixture
 def pre_migration_db(make_user) -> Iterator[Connection]:
     """A SQLite database of its own with a user and a package, before the reservations table."""
     engine = create_engine("sqlite://")
     with engine.connect() as connection:
         Base.metadata.create_all(connection)
+        _add_the_index_on_id(connection)
         connection.commit()
         with Session(connection) as session:
             session.add_all([make_user(), _package()])
@@ -301,6 +311,7 @@ def before_one_pending_db(make_user) -> Iterator[Connection]:
     engine = create_engine("sqlite://")
     with engine.connect() as connection:
         Base.metadata.create_all(connection)
+        _add_the_index_on_id(connection)
         connection.commit()
         with Session(connection) as session:
             session.add_all([make_user(), _package()])
diff --git a/tests/test_service_availability_schema.py b/tests/test_service_availability_schema.py
index 805a233..2240e33 100644
--- a/tests/test_service_availability_schema.py
+++ b/tests/test_service_availability_schema.py
@@ -165,12 +165,24 @@ def _columns(connection: Connection) -> set[str]:
     return {column["name"] for column in inspect(connection).get_columns("tourist_services")}
 
 
+def _add_the_index_on_id(connection: Connection) -> None:
+    """Creates ix_service_availability_windows_id, which the table had until BE-80.
+
+    The models no longer declare it (BE-80), so create_all leaves it out; the downgrade of the
+    migration under test drops it.
+    """
+    connection.execute(
+        text("CREATE INDEX ix_service_availability_windows_id ON service_availability_windows (id)")
+    )
+
+
 @pytest.fixture
 def pre_migration_db() -> Iterator[Connection]:
     """A SQLite database of its own with two packages, on the schema before the migration."""
     engine = create_engine("sqlite://")
     with engine.connect() as connection:
         Base.metadata.create_all(connection)
+        _add_the_index_on_id(connection)
         connection.commit()
         with Session(connection) as session:
             session.add_all(_package(name) for name in FOUND)
~~~~

### Anexo C — fase C

~~~~diff
diff --git a/alembic/versions/b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py b/alembic/versions/b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py
new file mode 100644
index 0000000..57dfd44
--- /dev/null
+++ b/alembic/versions/b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py
@@ -0,0 +1,44 @@
+"""primary keys: drop the six ix_<table>_id indexes that repeat them (BE-80)
+
+Revision ID: b80a1d4c7e29
+Revises: b70a4c1e2d93
+Create Date: 2026-12-17 15:00:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b80a1d4c7e29'
+down_revision: Union[str, Sequence[str], None] = 'b70a4c1e2d93'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+
+def upgrade() -> None:
+    """Drops the index on id of six tables; each primary key keeps the index of its constraint.
+
+    index=True on the models' id created ix_<table>_id next to the index that the primary key
+    already has, on the same column. Reading a row by id does not change, and no other index
+    is touched. The migrations that created the six are applied and stay as they are.
+    """
+    op.drop_index('ix_users_id', table_name='users')
+    op.drop_index('ix_tourist_services_id', table_name='tourist_services')
+    op.drop_index('ix_service_images_id', table_name='service_images')
+    op.drop_index('ix_audit_logs_id', table_name='audit_logs')
+    op.drop_index('ix_service_availability_windows_id', table_name='service_availability_windows')
+    op.drop_index('ix_reservations_id', table_name='reservations')
+
+
+def downgrade() -> None:
+    """Creates the six indexes again, on id and not unique, as the migrations that made them."""
+    op.create_index('ix_users_id', 'users', ['id'], unique=False)
+    op.create_index('ix_tourist_services_id', 'tourist_services', ['id'], unique=False)
+    op.create_index('ix_service_images_id', 'service_images', ['id'], unique=False)
+    op.create_index('ix_audit_logs_id', 'audit_logs', ['id'], unique=False)
+    op.create_index(
+        'ix_service_availability_windows_id', 'service_availability_windows', ['id'], unique=False
+    )
+    op.create_index('ix_reservations_id', 'reservations', ['id'], unique=False)
diff --git a/tests/test_migration_primary_key_indexes.py b/tests/test_migration_primary_key_indexes.py
new file mode 100644
index 0000000..8c3ab63
--- /dev/null
+++ b/tests/test_migration_primary_key_indexes.py
@@ -0,0 +1,127 @@
+"""Tests for the BE-80 migration: the index on id that repeated the primary key of six tables.
+
+The migration runs on a SQLite database of its own, as in test_migration_verification_sent_at.py:
+the tables are built from the models, which no longer declare those indexes; the downgrade
+creates them as the schema had them, and the upgrade drops them again. The SQL for PostgreSQL
+is checked too, written by Alembic without a database.
+"""
+
+import io
+import runpy
+from collections.abc import Iterator
+from pathlib import Path
+
+import pytest
+from alembic.migration import MigrationContext
+from alembic.operations import Operations
+from sqlalchemy import Connection, create_engine, inspect
+from sqlalchemy.exc import OperationalError
+
+from app.db.database import Base
+
+MIGRATION = (
+    Path(__file__).resolve().parents[1]
+    / "alembic"
+    / "versions"
+    / "b80a1d4c7e29_drop_the_indexes_that_repeat_the_primary_keys.py"
+)
+# In the order of the migrations that created them.
+TABLES = [
+    "users",
+    "tourist_services",
+    "service_images",
+    "audit_logs",
+    "service_availability_windows",
+    "reservations",
+]
+ON_ID = {f"ix_{table}_id": (table, ["id"], False) for table in TABLES}
+
+
+def _migrate(connection: Connection, step: str) -> None:
+    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
+    migration = runpy.run_path(str(MIGRATION))
+    with Operations.context(MigrationContext.configure(connection)):
+        migration[step]()
+
+
+def _indexes(connection: Connection) -> dict[str, tuple[str, list[str | None], bool]]:
+    """Maps each index of the database to its table, its columns and whether it is unique."""
+    inspector = inspect(connection)
+    return {
+        str(index["name"]): (table, list(index["column_names"]), bool(index["unique"]))
+        for table in inspector.get_table_names()
+        for index in inspector.get_indexes(table)
+    }
+
+
+@pytest.fixture
+def pre_migration_db() -> Iterator[Connection]:
+    """A SQLite database of its own, on the schema before the migration (its downgrade applied)."""
+    engine = create_engine("sqlite://")
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        _migrate(connection, "downgrade")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_upgrade_drops_the_six_indexes_on_id_and_keeps_the_rest(
+    pre_migration_db: Connection,
+) -> None:
+    """Happy path: the upgrade removes the six indexes on id, and every other index stays."""
+    before = _indexes(pre_migration_db)
+
+    _migrate(pre_migration_db, "upgrade")
+
+    assert {name: before[name] for name in ON_ID} == ON_ID
+    assert _indexes(pre_migration_db) == {
+        name: index for name, index in before.items() if name not in ON_ID
+    }
+
+
+def test_downgrade_creates_each_index_on_id_and_not_unique(pre_migration_db: Connection) -> None:
+    """Edge case: after an upgrade and a downgrade, each table has its index on id again."""
+    _migrate(pre_migration_db, "upgrade")
+
+    _migrate(pre_migration_db, "downgrade")
+
+    indexes = _indexes(pre_migration_db)
+    assert {name: index for name, index in indexes.items() if name in ON_ID} == ON_ID
+
+
+def test_upgrade_fails_on_a_database_that_lacks_them(pre_migration_db: Connection) -> None:
+    """Unhappy path: a second upgrade finds no index to drop, and fails instead of passing."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(OperationalError):
+        _migrate(pre_migration_db, "upgrade")
+
+
+def test_downgrade_fails_on_a_database_that_has_them(pre_migration_db: Connection) -> None:
+    """Unhappy path: a second downgrade finds the indexes already there, and fails."""
+    with pytest.raises(OperationalError):
+        _migrate(pre_migration_db, "downgrade")
+
+
+def _postgresql_statements(step: str) -> list[str]:
+    """Returns the statements a migration step writes for PostgreSQL, one per line."""
+    buffer = io.StringIO()
+    context = MigrationContext.configure(
+        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
+    )
+    with Operations.context(context):
+        runpy.run_path(str(MIGRATION))[step]()
+    return [line for line in buffer.getvalue().splitlines() if line]
+
+
+def test_postgresql_upgrade_drops_the_six_by_name_and_nothing_else() -> None:
+    """Edge case: on PostgreSQL the upgrade is six DROP INDEX, one per table, in order."""
+    assert _postgresql_statements("upgrade") == [f"DROP INDEX {name};" for name in ON_ID]
+
+
+def test_postgresql_downgrade_creates_them_on_id() -> None:
+    """Edge case: the downgrade creates each one on id and not unique, as the first ones were."""
+    assert _postgresql_statements("downgrade") == [
+        f"CREATE INDEX ix_{table}_id ON {table} (id);" for table in TABLES
+    ]
~~~~

### Anexo D — fase D

~~~~diff
diff --git a/docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md b/docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md
index ef6a061..5db6e59 100644
--- a/docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md
+++ b/docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md
@@ -2,6 +2,8 @@
 
 - **Estado:** aceptado (David, 1 dic 2026, al aprobar el plan de BE-19 con E0). **Superado parcialmente por ADR-0027**
   (7 dic 2026): el punto 1 (un paquete nuevo nace en `date_ranges` y sin franjas); los puntos 2, 3 y 4 siguen vigentes.
+  **Y por ADR-0033** (<fecha>): la columna ya no tiene valor por defecto, la última frase del punto 1, que
+  ADR-0027 había dejado vigente.
 - **Propuesta:** sesión Mentor (1 dic 2026), con los dos puntos que `plan-redactor` había escrito para el addendum de
   ADR-0002 y las decisiones 5 y 9 de David en la adenda de la verificación (30 nov 2026)
 - **Ubicación en el repo:** `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`
diff --git a/docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md b/docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md
index 68f13b3..26109b7 100644
--- a/docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md
+++ b/docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md
@@ -1,6 +1,8 @@
 # ADR-0027 — Un paquete nace con el modo y las franjas que elige quien lo crea, y ninguna petición abre una fecha pasada
 
-- **Estado:** aceptado (David, 7 dic 2026, al aprobar el plan de BE-73)
+- **Estado:** aceptado (David, 7 dic 2026, al aprobar el plan de BE-73). **Superado parcialmente por ADR-0033**
+  (<fecha>): la frase del punto 1 que deja el valor por defecto de la columna, y lo que dice de ese valor su
+  línea "Supersede parcialmente". El resto sigue vigente.
 - **Propuesta:** Claude, `plan-redactor` (5 dic 2026, enmendada dos veces el 7 dic), sobre la adenda de David a la
   verificación de BE-73 (4 dic, 17:03, 17:31 y 18:01), su Adenda 2 (5 dic, 17:20 a 19:04; 7 dic, 11:07 a 11:37) y su
   Adenda 3 (7 dic, 12:34 a 13:42)
diff --git a/docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md b/docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md
new file mode 100644
index 0000000..23fd07c
--- /dev/null
+++ b/docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md
@@ -0,0 +1,72 @@
+# ADR-0033 — La columna `availability_mode` no tiene valor por defecto: la base rechaza un paquete que no dice su modo
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-80)
+- **Propuesta:** Claude, `plan-redactor` (17 dic 2026), sobre las decisiones de David en la fila BE-81 del backlog (5 y
+  10 dic) y en la adenda de la verificación de BE-80 (17 dic: A3, A4 y B1 a B5), y las propuestas P1 a P6 del plan
+- **Ubicación en el repo:** `docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md`
+- **Supersede parcialmente:** ADR-0027, en la frase de su punto 1 "El valor por defecto de la columna, `date_ranges`,
+  se queda: solo lo recibe una fila insertada por SQL sin modo" y en lo que su línea "Supersede parcialmente" dice de
+  ese valor ("y el valor por defecto de la columna, `date_ranges`"); y ADR-0026, en la última frase de su punto 1
+  ("`date_ranges` es el valor por defecto de la columna en la base"), que ADR-0027 había dejado vigente. El resto de
+  los dos sigue vigente.
+- **Origen:** backlog BE-81, fila hija de BE-80; `docs/deuda/BE-80/verificacion.md` (medida 1, rincones 1 a 6 y la
+  adenda del 17 dic); `docs/deuda/BE-80/plan.md`. Relación: ADR-0009 (punto 3: invertir una frase es un ADR nuevo),
+  ADR-0002 (las invariantes críticas viven también en la base), ADR-0025 (ningún contrato cambia).
+
+## Contexto
+
+ADR-0026 hizo de `date_ranges` el valor por defecto de `tourist_services.availability_mode` para que un paquete nuevo
+naciera sin fechas. ADR-0027 cambió el punto de partida: quien crea un paquete elige su modo, y `POST /servicios/`
+responde 422 sin él. Dejó el valor por defecto porque solo lo recibía una fila insertada por SQL sin modo, y anotó que
+la base la rechace como `(backlog BE-81)`. Desde entonces ese `INSERT` es la única vía a un paquete en `date_ranges`
+que nadie eligió, sin franjas, que no se puede reservar ni activar (nota de David en la fila BE-81, 10 dic). Su razón
+para quitarlo (5 dic): si un paquete no se puede crear sin modo, la columna no debe tener uno por defecto.
+
+## Decisión
+
+1. **`tourist_services.availability_mode` no tiene valor por defecto,** ni en el modelo ni en la base, y sigue sin
+   admitir vacío. Una fila que no dice su modo la rechaza la base, venga de la aplicación o de un `INSERT` por SQL.
+2. **La migración `b81a3e6f0c52` quita el valor por defecto** y no toca ninguna fila: todas tienen ya su modo. Su
+   `downgrade()` lo devuelve, `date_ranges`.
+3. **La migración que creó la columna no se edita** (`b19b2d4e6a10`, aplicada en `develop`): sigue añadiéndola con
+   `DEFAULT 'date_ranges'`, y sus tests siguen probando lo que hizo.
+4. **Ni la API ni los DTO cambian** (fila BE-81): `POST /servicios/` ya exigía el modo. Ningún contrato cambia y ningún
+   commit lleva `!` (ADR-0025).
+5. **Cada test que guarda un paquete dice su modo:** `date_ranges`, el que recibía por defecto, para que cada uno siga
+   probando lo mismo.
+
+## Consecuencias
+
+- Un `INSERT` manual que olvida el modo falla en la base, en vez de dejar un paquete que nadie eligió. Uno que dice
+  `date_ranges` y no registra franjas sigue siendo posible por SQL: lo detienen la edición y `activar` (ADR-0027,
+  puntos 6 y 10).
+- `alembic check` no ve este cambio: `alembic/env.py` no compara valores por defecto (`compare_server_default`;
+  backlog BE-87). Que la base ya no lo tiene lo dice una consulta al catálogo, antes y después de migrar.
+- La antelación mínima, `min_lead_days`, conserva su valor por defecto, 1 (BE-19): no es parte de esta decisión.
+- El CI corre la suite sobre SQLite y nunca una migración contra PostgreSQL, y el CD corre `alembic upgrade head` en
+  los tres entornos: la migración se prueba contra PostgreSQL en la ronda de David, antes del PR.
+
+## Alternativas consideradas
+
+1. **Un addendum a ADR-0027.** Descartado por David (17 dic): invertir un punto no cabe en un addendum (ADR-0009,
+   punto 3).
+2. **Dejar el valor por defecto,** como decía ADR-0027. No elegida por David (5 dic): la columna tendría un modo por
+   defecto que la API ya no da.
+3. **Editar `b19b2d4e6a10` para que no cree el valor por defecto.** Descartada por David (17 dic): está aplicada en
+   `develop`, y la cadena dejaría de decir lo que hicieron las bases.
+4. **Quitarlo en la misma migración que borra los índices de BE-80** (P1 del plan). No elegida: BE-81 tiene que poder
+   no salir con BE-80 (decisión B2 de la adenda), y con dos migraciones cada una sube y baja por separado.
+5. **Que `alembic check` lo vea, activando `compare_server_default`.** Fuera de este ADR por decisión de David (17
+   dic): fila BE-87.
+
+## Evidencia
+
+- Medido en copias del repositorio (plan de BE-80, "Qué medí y qué no"): con el modelo sin valor por defecto y los
+  paquetes de prueba sin modo, 33 tests fallan y 13 dan error (verificación de BE-80, medida 1); con cada paquete de
+  prueba diciendo el suyo, la compuerta pasa con 1262 tests y 99,15 %. En la suite, un `INSERT` sin modo da
+  `IntegrityError` (`SQLITE_CONSTRAINT_NOTNULL`), y una antelación por debajo de 1 la rechaza el `CHECK`
+  (`SQLITE_CONSTRAINT_CHECK`), no el modo. La migración sube y baja en SQLite, y su SQL para PostgreSQL, escrito sin
+  base, es un solo `ALTER TABLE tourist_services ALTER COLUMN availability_mode DROP DEFAULT`.
+- `alembic check` en SQLite, con el modelo sin valor por defecto y la base con él: `No new upgrade operations
+  detected.`, antes y después de migrar.
+- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
~~~~

### Anexo E — fase E

~~~~diff
diff --git a/tests/test_fixtures_contract.py b/tests/test_fixtures_contract.py
index baafe1b..4921113 100644
--- a/tests/test_fixtures_contract.py
+++ b/tests/test_fixtures_contract.py
@@ -14,7 +14,7 @@ from app.core.email import send_verification_email as real_send_verification_ema
 from app.core.storage import AzureStorageClient
 from app.db.database import get_db
 from app.main import app
-from app.models.service import ServiceImage, TouristService
+from app.models.service import AvailabilityMode, ServiceImage, TouristService
 from app.models.user import User
 
 CDN_PREFIX = "https://ecoturasopradocdn2026.blob.core.windows.net/"
@@ -119,7 +119,10 @@ async def test_app_commit_is_visible_to_the_test(client, db_session, make_user):
 def _package() -> TouristService:
     """Builds a transient package with valid values, not attached to any session."""
     return TouristService(
-        name="Paquete De Prueba Automatizada", base_price=Decimal("50000.00"), party_size=15
+        name="Paquete De Prueba Automatizada",
+        base_price=Decimal("50000.00"),
+        party_size=15,
+        availability_mode=AvailabilityMode.date_ranges,
     )
 
 
diff --git a/tests/test_migration_party_size.py b/tests/test_migration_party_size.py
index a98fe3c..6b21e4b 100644
--- a/tests/test_migration_party_size.py
+++ b/tests/test_migration_party_size.py
@@ -20,7 +20,7 @@ from sqlalchemy import Connection, create_engine, inspect, text
 from sqlalchemy.orm import Session
 
 from app.db.database import Base
-from app.models.service import ServiceImage, TouristService
+from app.models.service import AvailabilityMode, ServiceImage, TouristService
 
 MIGRATION = (
     Path(__file__).resolve().parents[1]
@@ -59,7 +59,12 @@ def pre_migration_db() -> Iterator[Connection]:
         connection.commit()
         with Session(connection) as session:
             packages = [
-                TouristService(name=name, base_price=Decimal("50000.00"), party_size=size)
+                TouristService(
+                    name=name,
+                    base_price=Decimal("50000.00"),
+                    party_size=size,
+                    availability_mode=AvailabilityMode.date_ranges,
+                )
                 for name, size in STORED
             ]
             session.add_all(packages)
diff --git a/tests/test_reservations_schema.py b/tests/test_reservations_schema.py
index 9616e67..558ff9e 100644
--- a/tests/test_reservations_schema.py
+++ b/tests/test_reservations_schema.py
@@ -25,7 +25,7 @@ from sqlalchemy.orm import Session
 
 from app.db.database import Base
 from app.models.reservation import Reservation, ReservationStatus
-from app.models.service import TouristService
+from app.models.service import AvailabilityMode, TouristService
 from app.models.user import User
 
 VERSIONS = Path(__file__).resolve().parents[1] / "alembic" / "versions"
@@ -39,7 +39,10 @@ FREED = [ReservationStatus.cancelled, ReservationStatus.expired]
 def _package() -> TouristService:
     """Builds a transient package with valid values, not attached to any session."""
     return TouristService(
-        name="Paquete De Prueba Automatizada", base_price=Decimal("50000.00"), party_size=2
+        name="Paquete De Prueba Automatizada",
+        base_price=Decimal("50000.00"),
+        party_size=2,
+        availability_mode=AvailabilityMode.date_ranges,
     )
 
 
diff --git a/tests/test_service_availability_schema.py b/tests/test_service_availability_schema.py
index 2240e33..888696e 100644
--- a/tests/test_service_availability_schema.py
+++ b/tests/test_service_availability_schema.py
@@ -11,6 +11,7 @@ type, the CHECKs and the fill are checked as PostgreSQL would receive them.
 
 import io
 import runpy
+import sqlite3
 from collections.abc import Iterator
 from datetime import date
 from decimal import Decimal
@@ -39,12 +40,18 @@ JUNE_7, JUNE_12, JUNE_15, JUNE_16 = (date(2027, 6, day) for day in (7, 12, 15, 1
 
 
 def _package(name: str = "Paquete De Prueba Automatizada", **overrides: Any) -> TouristService:
-    """Builds a transient package with valid values, not attached to any session."""
-    return TouristService(name=name, base_price=Decimal("50000.00"), party_size=2, **overrides)
+    """Builds a transient package in date_ranges, not attached to any session."""
+    return TouristService(
+        name=name,
+        base_price=Decimal("50000.00"),
+        party_size=2,
+        availability_mode=AvailabilityMode.date_ranges,
+        **overrides,
+    )
 
 
 async def _stored_package(db_session: AsyncSession) -> TouristService:
-    """Commits a package with no availability value given and returns it."""
+    """Commits a package with no lead time given and returns it."""
     package = _package()
     db_session.add(package)
     await db_session.commit()
@@ -57,6 +64,13 @@ async def _count(db_session: AsyncSession, model: type[Base]) -> int:
     return result.scalar_one()
 
 
+def _broken_constraint(refused: pytest.ExceptionInfo[IntegrityError]) -> str:
+    """Names the kind of constraint a refused row broke, by SQLite's code and not its message."""
+    error = refused.value.orig
+    assert isinstance(error, sqlite3.IntegrityError)
+    return error.sqlite_errorname
+
+
 # === What the models declare, on the suite's database ===
 
 
@@ -75,10 +89,11 @@ async def test_a_lead_time_below_one_day_is_refused(db_session, lead):
     """Unhappy path: the CHECK refuses 0 and a negative lead time, and nothing is stored."""
     db_session.add(_package(min_lead_days=lead))
 
-    with pytest.raises(IntegrityError):
+    with pytest.raises(IntegrityError) as refused:
         await db_session.commit()
 
     await db_session.rollback()
+    assert _broken_constraint(refused) == "SQLITE_CONSTRAINT_CHECK"
     assert await _count(db_session, TouristService) == 0
 
 
diff --git a/tests/test_service_repository.py b/tests/test_service_repository.py
index f7907c5..2343a84 100644
--- a/tests/test_service_repository.py
+++ b/tests/test_service_repository.py
@@ -15,6 +15,7 @@ from sqlalchemy.exc import NoResultFound
 from sqlalchemy.ext.asyncio import AsyncSession
 
 from app.models.service import (
+    AvailabilityMode,
     ServiceAvailabilityWindow,
     ServiceCategory,
     ServiceImage,
@@ -37,6 +38,7 @@ def _package(**overrides: Any) -> TouristService:
         "party_size": 15,
         "category": ServiceCategory.agroturismo,
         "is_available": True,
+        "availability_mode": AvailabilityMode.date_ranges,
     }
     values.update(overrides)
     return TouristService(**values)
~~~~

### Anexo F — fase F

~~~~diff
diff --git a/alembic/versions/b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py b/alembic/versions/b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py
new file mode 100644
index 0000000..51e4102
--- /dev/null
+++ b/alembic/versions/b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py
@@ -0,0 +1,36 @@
+"""tourist_services: availability_mode without a default (BE-81)
+
+Revision ID: b81a3e6f0c52
+Revises: b80a1d4c7e29
+Create Date: 2026-12-17 15:10:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b81a3e6f0c52'
+down_revision: Union[str, Sequence[str], None] = 'b80a1d4c7e29'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+
+def upgrade() -> None:
+    """Drops the default of availability_mode, so the database refuses a package without a mode.
+
+    The API has required the mode since BE-73 (ADR-0027); the default only reached a row
+    inserted by SQL without one, which became a package in date_ranges with no window
+    (ADR-0033). The column stays NOT NULL and no row changes; b19b2d4e6a10, which created the
+    default, stays as it is. batch_alter_table emits a plain ALTER TABLE on PostgreSQL; on
+    SQLite, where the suite runs this function, it rebuilds the table.
+    """
+    with op.batch_alter_table('tourist_services') as batch_op:
+        batch_op.alter_column('availability_mode', server_default=None)
+
+
+def downgrade() -> None:
+    """Gives availability_mode its default back, date_ranges, as b19b2d4e6a10 created it."""
+    with op.batch_alter_table('tourist_services') as batch_op:
+        batch_op.alter_column('availability_mode', server_default='date_ranges')
diff --git a/app/models/service.py b/app/models/service.py
index 97404b7..46666f0 100644
--- a/app/models/service.py
+++ b/app/models/service.py
@@ -44,9 +44,9 @@ class TouristService(Base):
     image and the same list reads the same on every database (ADR-0021); the windows load by
     their first day.
 
-    ``date_ranges`` is the column's default, the mode of a row inserted without one; the
-    packages stored before BE-19 were migrated to ``always`` (ADR-0026). The minimum lead
-    time is at least one day, and the database enforces it.
+    ``availability_mode`` has no default, so the database refuses a row that does not name
+    its mode (ADR-0033); the packages stored before BE-19 were migrated to ``always``
+    (ADR-0026). The minimum lead time is at least one day, and the database enforces it.
     """
 
     __tablename__ = "tourist_services"
@@ -66,7 +66,6 @@ class TouristService(Base):
     party_size: Mapped[int] = mapped_column()
     availability_mode: Mapped[AvailabilityMode] = mapped_column(
         Enum(AvailabilityMode, name="availability_mode"),
-        server_default=AvailabilityMode.date_ranges.value,
     )
     min_lead_days: Mapped[int] = mapped_column(server_default="1")
     is_available: Mapped[bool] = mapped_column(default=False)
diff --git a/tests/test_migration_availability_mode_default.py b/tests/test_migration_availability_mode_default.py
new file mode 100644
index 0000000..c1c573a
--- /dev/null
+++ b/tests/test_migration_availability_mode_default.py
@@ -0,0 +1,152 @@
+"""Tests for the BE-81 migration: tourist_services.availability_mode loses its default.
+
+The migration runs on a SQLite database of its own, as in test_migration_party_size.py: two
+packages are written with the full schema, the downgrade gives the column its default back and
+the upgrade drops it again, so the test reads what a row that names no mode gets on each side
+(ADR-0033). The SQL for PostgreSQL is checked too, written by Alembic without a database.
+"""
+
+import io
+import runpy
+from collections.abc import Iterator
+from decimal import Decimal
+from pathlib import Path
+
+import pytest
+from alembic.migration import MigrationContext
+from alembic.operations import Operations
+from sqlalchemy import Connection, create_engine, inspect, text
+from sqlalchemy.exc import IntegrityError
+from sqlalchemy.orm import Session
+
+from app.db.database import Base
+from app.models.service import AvailabilityMode, TouristService
+
+MIGRATION = (
+    Path(__file__).resolve().parents[1]
+    / "alembic"
+    / "versions"
+    / "b81a3e6f0c52_tourist_services_availability_mode_without_a_default.py"
+)
+STORED = [
+    ("Paquete Que Ya Existia Siempre", AvailabilityMode.always),
+    ("Paquete Que Ya Existia Con Fechas", AvailabilityMode.date_ranges),
+]
+WITHOUT_A_MODE = text(
+    "INSERT INTO tourist_services (name, category, base_price, party_size, is_available) "
+    "VALUES ('Paquete Sin Modo', 'otro', 50000, 2, 0)"
+)
+
+
+def _migrate(connection: Connection, step: str) -> None:
+    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
+    migration = runpy.run_path(str(MIGRATION))
+    with Operations.context(MigrationContext.configure(connection)):
+        migration[step]()
+
+
+def _modes(connection: Connection) -> list[tuple[str, str]]:
+    """Reads each package's name and availability mode, in insertion order."""
+    rows = connection.execute(
+        text("SELECT name, availability_mode FROM tourist_services ORDER BY id")
+    )
+    return [(name, mode) for name, mode in rows]
+
+
+def _mode_column(connection: Connection) -> tuple[bool, str | None]:
+    """Says whether availability_mode admits NULL, and its default as SQLite keeps it."""
+    columns = inspect(connection).get_columns("tourist_services")
+    column = next(column for column in columns if column["name"] == "availability_mode")
+    return column["nullable"], column["default"]
+
+
+@pytest.fixture
+def pre_migration_db() -> Iterator[Connection]:
+    """A SQLite database of its own with two packages, on the schema before the migration."""
+    engine = create_engine("sqlite://")
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            session.add_all(
+                TouristService(
+                    name=name, base_price=Decimal("50000.00"), party_size=2, availability_mode=mode
+                )
+                for name, mode in STORED
+            )
+            session.commit()
+        _migrate(connection, "downgrade")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_upgrade_drops_the_default_and_keeps_the_column_not_null(
+    pre_migration_db: Connection,
+) -> None:
+    """Happy path: before the upgrade the column has date_ranges by default; after, nothing."""
+    assert _mode_column(pre_migration_db) == (False, "'date_ranges'")
+
+    _migrate(pre_migration_db, "upgrade")
+
+    assert _mode_column(pre_migration_db) == (False, None)
+
+
+def test_upgrade_refuses_a_package_that_names_no_mode(pre_migration_db: Connection) -> None:
+    """Unhappy path: after the upgrade, a row inserted without a mode is refused."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(IntegrityError):
+        pre_migration_db.execute(WITHOUT_A_MODE)
+
+
+def test_upgrade_keeps_the_lead_time_check(pre_migration_db: Connection) -> None:
+    """Unhappy path: SQLite rebuilds the table, and the CHECK of the lead time comes with it."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(IntegrityError):
+        pre_migration_db.execute(text("UPDATE tourist_services SET min_lead_days = 0"))
+
+
+def test_upgrade_keeps_every_package_and_its_mode(pre_migration_db: Connection) -> None:
+    """Edge case: no row changes; each package keeps the mode it was stored with."""
+    _migrate(pre_migration_db, "upgrade")
+
+    assert _modes(pre_migration_db) == [(name, mode.value) for name, mode in STORED]
+
+
+def test_downgrade_gives_a_package_without_a_mode_date_ranges(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: after an upgrade and a downgrade, a row without a mode gets date_ranges."""
+    _migrate(pre_migration_db, "upgrade")
+    _migrate(pre_migration_db, "downgrade")
+
+    pre_migration_db.execute(WITHOUT_A_MODE)
+
+    assert _modes(pre_migration_db)[-1] == ("Paquete Sin Modo", "date_ranges")
+
+
+def _postgresql_statements(step: str) -> list[str]:
+    """Returns the statements a migration step writes for PostgreSQL, one per line."""
+    buffer = io.StringIO()
+    context = MigrationContext.configure(
+        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
+    )
+    with Operations.context(context):
+        runpy.run_path(str(MIGRATION))[step]()
+    return [line for line in buffer.getvalue().splitlines() if line]
+
+
+def test_postgresql_upgrade_only_drops_the_default() -> None:
+    """Edge case: on PostgreSQL the upgrade is one ALTER; no table is rebuilt, no row is read."""
+    assert _postgresql_statements("upgrade") == [
+        "ALTER TABLE tourist_services ALTER COLUMN availability_mode DROP DEFAULT;"
+    ]
+
+
+def test_postgresql_downgrade_sets_date_ranges_again() -> None:
+    """Edge case: the downgrade gives the column back the default b19b2d4e6a10 gave it."""
+    assert _postgresql_statements("downgrade") == [
+        "ALTER TABLE tourist_services ALTER COLUMN availability_mode SET DEFAULT 'date_ranges';"
+    ]
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
index 0f80361..ab354b9 100644
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -92,7 +92,7 @@ EXPECTED: dict[str, dict[str, FrozenColumn]] = {
         "category": FrozenColumn("servicecategory", default=ServiceCategory.otro),
         "base_price": FrozenColumn("NUMERIC(10, 2)"),
         "party_size": FrozenColumn("INTEGER"),
-        "availability_mode": FrozenColumn("availability_mode", server_default="date_ranges"),
+        "availability_mode": FrozenColumn("availability_mode"),
         "min_lead_days": FrozenColumn("INTEGER", server_default="1"),
         "is_available": FrozenColumn("BOOLEAN", default=False),
         "created_at": FrozenColumn(TZ, nullable=True, server_default="now()"),
diff --git a/tests/test_service_availability_schema.py b/tests/test_service_availability_schema.py
index 888696e..ab22ba1 100644
--- a/tests/test_service_availability_schema.py
+++ b/tests/test_service_availability_schema.py
@@ -74,8 +74,8 @@ def _broken_constraint(refused: pytest.ExceptionInfo[IntegrityError]) -> str:
 # === What the models declare, on the suite's database ===
 
 
-async def test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead(db_session):
-    """Happy path: with no value given, the database fills date_ranges and 1, and no window."""
+async def test_a_new_package_is_born_with_a_one_day_lead_and_no_window(db_session):
+    """Happy path: the package keeps the mode it names, and the database fills a lead of 1."""
     package = await _stored_package(db_session)
 
     await db_session.refresh(package)
@@ -84,6 +84,21 @@ async def test_a_new_package_is_born_in_date_ranges_with_a_one_day_lead(db_sessi
     assert await _count(db_session, ServiceAvailabilityWindow) == 0
 
 
+async def test_a_package_that_names_no_mode_is_refused(db_session):
+    """Unhappy path: the column has no default (ADR-0033), so a row without a mode is refused."""
+    with pytest.raises(IntegrityError) as refused:
+        await db_session.execute(
+            text(
+                "INSERT INTO tourist_services (name, category, base_price, party_size, "
+                "is_available) VALUES ('Paquete Sin Modo', 'otro', 50000, 2, 0)"
+            )
+        )
+
+    await db_session.rollback()
+    assert _broken_constraint(refused) == "SQLITE_CONSTRAINT_NOTNULL"
+    assert await _count(db_session, TouristService) == 0
+
+
 @pytest.mark.parametrize("lead", [0, -1])
 async def test_a_lead_time_below_one_day_is_refused(db_session, lead):
     """Unhappy path: the CHECK refuses 0 and a negative lead time, and nothing is stored."""
~~~~

## Enmiendas aprobadas

### E1 — Aprobación: las decisiones de David sobre P1 a P6, dos frases de ADR-0033 y la fase G (17 dic 2026, 15:35)

Escrita por la sesión Mentor con lo que David decidió el 17 dic entre las 15:25 y las 15:35. **No vuelve al
planificador:** ningún Anexo de A a F cambia (extraídos de este archivo después de la enmienda, son idénticos a los
que llegaron). Lo que añade es un parche pequeño sobre el texto de ADR-0033 y una fase nueva, G; los dos los midió la
sesión en copias `git archive` de `30ad787`, en Linux (CPython 3.14.10, con las dependencias de `constraints.txt`).

**Texto de David, literal:**

~~~~
(15:25) ...sobre el stestq eu quedraria en verde haz lo que recomiendas y sobre los adrs de acuerdo

(15:30) ok, sobre 1: van 2 migraciones
sobre 2: se queda date ranges
sobre 3: ok, va 1
sobre 4: va la 1
sobre 5: va la 3

sobre p2:

entre la opcon 1 y la 3, cual me da menos dolores de cabeza si alogo sale mal?

(15:31) ok, va la ocpion 1 sobr ep2

(15:33) atorizo ese test

(15:35) diossssss APRUEBO
~~~~

La sesión le había presentado las opciones con números y no con las letras del plan. La correspondencia:

| Lo que David dijo | Propuesta de este plan | Opción elegida |
|---|---|---|
| "sobre 1: van 2 migraciones" | P1 | (a), dos migraciones encadenadas |
| "va la ocpion 1 sobr ep2" | P2 | (b) recomendada: las tres fixtures crean el índice que el esquema viejo tenía |
| "sobre 3: ok, va 1" | P3 | (a), el test sobre todos los índices de todas las tablas |
| "sobre 2: se queda date ranges" | P4 | (a), `date_ranges` |
| "haz lo que recomiendas" (el test que quedaría en verde) | P5 | (c), el código `SQLITE_CONSTRAINT_CHECK`; y lo demás de P5 como está |
| "sobre 4: va la 1" | P6 | (a), una ronda en cuatro bloques |
| "sobre los adrs de acuerdo" | Anexo D | las dos frases de la nota 2 |
| "sobre 5: va la 3" y "atorizo ese test" | residual R2 | se hace en este ítem: fase G (nota 3) |

**Las seis propuestas quedan en la opción de los Anexos.**

1. **Aprobación.** David aprueba el plan con esta enmienda a las 15:35. Con ella queda aceptado **ADR-0033**, que
   escribe la fase D. `<fecha>` es **`17 dic 2026`** en los tres archivos de la fase D.

2. **Dos frases de ADR-0033** (David, 15:25, con las dos delante). La primera atribuía a David una nota de la fila
   BE-81 que escribió la sesión Mentor al cerrar BE-73; la segunda decía de `alembic check` algo que este plan no
   midió así (ver su residual R3). **La fase D aplica el Anexo D, después este parche, y después sustituye `<fecha>`:**

~~~~diff
diff --git a/docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md b/docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md
index 23fd07c..dafdf5a 100644
--- a/docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md
+++ b/docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md
@@ -19,8 +19,8 @@ ADR-0026 hizo de `date_ranges` el valor por defecto de `tourist_services.availab
 naciera sin fechas. ADR-0027 cambió el punto de partida: quien crea un paquete elige su modo, y `POST /servicios/`
 responde 422 sin él. Dejó el valor por defecto porque solo lo recibía una fila insertada por SQL sin modo, y anotó que
 la base la rechace como `(backlog BE-81)`. Desde entonces ese `INSERT` es la única vía a un paquete en `date_ranges`
-que nadie eligió, sin franjas, que no se puede reservar ni activar (nota de David en la fila BE-81, 10 dic). Su razón
-para quitarlo (5 dic): si un paquete no se puede crear sin modo, la columna no debe tener uno por defecto.
+que nadie eligió, sin franjas, que no se puede reservar ni activar (nota del 10 dic en la fila BE-81). La razón de
+David para quitarlo (5 dic): si un paquete no se puede crear sin modo, la columna no debe tener uno por defecto.
 
 ## Decisión
 
@@ -67,6 +67,6 @@ para quitarlo (5 dic): si un paquete no se puede crear sin modo, la columna no d
   `IntegrityError` (`SQLITE_CONSTRAINT_NOTNULL`), y una antelación por debajo de 1 la rechaza el `CHECK`
   (`SQLITE_CONSTRAINT_CHECK`), no el modo. La migración sube y baja en SQLite, y su SQL para PostgreSQL, escrito sin
   base, es un solo `ALTER TABLE tourist_services ALTER COLUMN availability_mode DROP DEFAULT`.
-- `alembic check` en SQLite, con el modelo sin valor por defecto y la base con él: `No new upgrade operations
-  detected.`, antes y después de migrar.
+- `alembic check` no ve el valor por defecto. Con la base detrás de la cabeza no compara nada (`Target database is
+  not up to date.`); con la base en la cabeza y el valor todavía en la columna, no lo lista.
 - Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
~~~~

   *Medido por la sesión:* el parche aplica sobre el estado de D; con `<fecha>` sustituida,
   `grep -c "<fecha>"` da `0`, `0` y `0`; ninguna línea pasa de 120 columnas; `scripts/check.py --no-tests`,
   `Documentación coherente` y `Compuerta superada.` El comando 14 de la Verificación final no cambia.

3. **Fase G — Un test vigila que las migraciones tengan una sola cabeza** (residual R2, que David quiso dentro del
   ítem; leyó el test y lo autorizó a las 15:33).
   - **Archivos (1):** `tests/test_migration_chain.py` (nuevo). Parche exacto, abajo.
   - **Cuándo:** después de F. No depende de BE-81: **si el PR sale en el punto de corte, G va después de C.**
   - **Tests:** el test es una guarda y pasa con la cadena bien formada. Su RED es el mutante MC6 (el
     `down_revision` de `b80a1d4c7e29` apuntando a `b19c3f5a7b32`), medido sobre el estado de C con este test:
     `assert 2 == 1`, `1 failed`. **MC6 deja de estar vivo.**
   - **Criterio de aceptación:** compuerta en 0 con `1263 passed, 60 warnings`, 99,15 %, 102 archivos, mypy 97
     (medido sobre F más G). En el punto de corte: `1255 passed`, 101 archivos y mypy 96 (deducido de C más uno;
     sobre C la sesión midió solo este test, `1 passed`).
   - **Fuera de alcance:** cualquier otra comprobación de la cadena.
   - **Commit:**
     ```
     test(db): check that the migrations have a single head

     Each migration names the one before it. A wrong down_revision leaves
     two heads and alembic upgrade head fails on deployment, and no test
     read the chain: a mutant of b80a1d4c7e29 hanging from b19c3f5a7b32
     passed the whole suite (residual R2 of the plan of BE-80).

     - tests/test_migration_chain.py: fails if alembic/versions has more
       than one head.

     Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
     ```

### Anexo G — fase G

~~~~diff
diff --git a/tests/test_migration_chain.py b/tests/test_migration_chain.py
new file mode 100644
index 0000000..3f3c155
--- /dev/null
+++ b/tests/test_migration_chain.py
@@ -0,0 +1,18 @@
+"""Test for the chain of migrations: alembic/versions has exactly one head.
+
+Each migration names the one before it (down_revision). A wrong name leaves two heads, and
+``alembic upgrade head`` then fails on deployment; no other test reads the chain (BE-80, R2).
+"""
+
+from pathlib import Path
+
+from alembic.script import ScriptDirectory
+
+ALEMBIC = Path(__file__).resolve().parents[1] / "alembic"
+
+
+def test_the_migrations_have_a_single_head() -> None:
+    """Unhappy path guarded: a migration that hangs from the wrong one leaves two heads."""
+    heads = ScriptDirectory(str(ALEMBIC)).get_heads()
+
+    assert len(heads) == 1
~~~~

4. **Lo que G mueve en este plan.** `progress.json` gana `Fase_G` (añadida por la sesión). En la Verificación final:
   el comando 16 pasa de 17 a **18** archivos (`tests/`, 9; en el corte, de 9 a 10); el 17, a **1263 passed, 102
   files y mypy 96 → 97** (en el corte, 1255, 101 y 96); y se añade el **18:**
   `grep -c "def test_the_migrations_have_a_single_head" tests/test_migration_chain.py` → `1`. La regla de alcance
   pasa a 18 archivos. El residual R2 queda hecho por G.

5. **Contraste de la sesión Mentor, medido** (lo que este plan declara, repetido en Linux): los seis Anexos aplican en
   orden y dejan 9 archivos cambiados en C y 17 en F; la compuerta da las cifras del plan en la línea base y en A, B, C,
   E y F, y sin tests en D; los RED de A, B, C y F y las dos medidas de E coinciden; las líneas sin cubrir son las
   mismas diez en la línea base, en C y en F; los comandos 1 a 7 y 10 a 14 de la Verificación final dan sus valores; con
   un `.env` señuelo en la raíz, `1262 passed` y su base no se crea; MC5 (en un índice) y MF2, como dice el plan.
   **Sin correcciones de dictado.** No repetidos: los otros dieciocho mutantes ni las alternativas.

6. **Los pasos PG0 a PG-fin, corridos por la sesión en un PostgreSQL 16.2 de sondas** (`pgserver`, vacío, con la
   cadena entera aplicada desde cero): coinciden todas las salidas que este plan marca "de memoria": `12` y `6` índices
   sobre `id`, con sus nombres; `'date_ranges'::availability_mode` y el valor vacío; `BEGIN`, `INSERT 0 1` y `ROLLBACK`
   antes; el rechazo después; `0` filas; las dos idas y vueltas; y `No new upgrade operations detected.` en la cabeza,
   también con el código de C en `b80a1d4c7e29`. **Límites:** no es la base de David ni una de Azure; sin paquetes; los
   bloques de `cmd` (`doskey`, `set`) no los corrió nadie. **Tres cosas para su ronda:** (a) `alembic check` imprime
   antes una docena de líneas `INFO`; el resultado es la última; (b) el `INSERT` rechazado imprime `BEGIN`, la línea
   `ERROR` y una línea `DETAIL`, y los dos `INSERT` gastan dos números de la secuencia del `id` sin dejar filas; (c)
   la sesión le da las idas y vueltas con un comando por bloque, para poder parar si una salida no coincide.

7. **La aprobación se da también en Claude Code,** remitiendo al encabezado de este plan y a E1. Si Windows bloquea
   una librería compilada de la compuerta, se repite; `--soft`, solo con enmienda (backlog AF-17).
