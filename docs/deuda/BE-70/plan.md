# PLAN — BE-70: Dejar que un turista cree una reserva pendiente y que el recorte de franjas diga qué reservas deja fuera

> Fuente: `docs/deuda/BE-70/verificacion.md` (confirmada; **rige su adenda del 11 dic, 10:02 y 10:53**, donde difiera
> de la conclusión; sobre las dos rige E1, al final). Base medida: HEAD **`3ded87a`** de `item/be-70`. El encargo
> nombra `cdedb66`; entre los dos solo cambian `docs/backlog.md`, `docs/bitacora/2026-12-11.md` y la adenda de la
> verificación (`git diff --stat cdedb66 3ded87a`: 3 archivos, ninguno de `app/`, `tests/`, `alembic/` ni
> `docs/adr/`), así que el código medido es el mismo. **La enmienda de E1 se midió sobre `1416a05`:** desde `3ded87a`
> solo cambian `docs/PLAN.md`, `docs/backlog.md`, la bitácora, este plan y su `progress.json` (`git diff --stat
> 3ded87a 1416a05`: 5 archivos, ninguno de `app/`, `tests/`, `alembic/` ni `docs/adr/`).
> **Estado: aprobado por David el 11 dic 2026, 18:04, con E2** (al final). David eligió en las nueve propuestas
> (P1–P9) el 11 dic (E1, al final), y este plan está enmendado en sitio para implementar lo elegido y medido otra vez.
> **Context7 no conectó** (`CONNECT_TIMEOUT`, ni al escribir el plan ni en la enmienda): ninguna API se contrastó con
> Context7. Lo que el plan usa
> de SQLAlchemy, Pydantic, FastAPI y Alembic se midió en las copias, y las cinco fuentes que citan los ADR se leyeron
> enteras descargándolas con `curl` (Referencias).
> ADR: **ADR-0029** (Anexo A), **ADR-0028** y **ADR-0030** (Anexo B); ADR-0028 supersede parcialmente ADR-0002.

## Qué medí y qué no

Todo en copias `git archive HEAD` en el scratchpad de cada sesión, una carpeta por estado, nunca sobre el árbol de
trabajo: la primera medición, sobre `3ded87a`, en
`C:\Users\dalde\AppData\Local\Temp\claude\s\991126351223\scratchpad\be70`; la de la enmienda E1, sobre `1416a05`, en
`C:\Users\dalde\AppData\Local\Temp\claude\s\128324950989\scratchpad\be70`. Intérprete:
`C:\projects\ecotur-asoprado\venv\Scripts\python.exe` por ruta, cwd = la copia
(CPython 3.14.3; SQLAlchemy 2.0.48, Pydantic 2.12.5, FastAPI 0.135.1, Starlette 1.3.1, Alembic 1.18.4, SQLite 3.50.4).
**Comprobado antes de medir, en las dos sesiones:** en una copia con un test roto a propósito, `app.__file__` →
`…\scratchpad\be70\probe\app\__init__.py`, y `scripts/check.py` imprime `Raíz del repo: …\scratchpad\be70\probe` y
sale con 1 (`1 failed, 992 passed`). El `venv/` no viaja en el archivo: se invoca por ruta absoluta; `check.py` y
pytest no pidieron nada más (`pythonpath = "."` y `check.py` hace `chdir` a su raíz).

**Cómo se generaron los Anexos:** cada fase se escribió como reemplazos exactos sobre la copia del estado anterior,
con `ruff format` después, y el Anexo es `git diff --no-index` entre las dos copias, con las rutas relativas a la raíz
del repo. **En la enmienda,** cada estado es el anterior más el Anexo viejo de su fase y los reemplazos de E1 (en A, B,
F, I, J y L; K cambia solo en su cabecera, porque el servicio de I cambió); el mismo método, aplicado a la cadena vieja,
reproduce byte a byte los doce Anexos de la versión anterior. Cambian los Anexos A, B, F, I, J, K y L; C, D, E, G y H
son idénticos. Toda la cadena (A → L) se reconstruyó desde la copia limpia, y las cifras de abajo son de esa
reconstrucción. **Comprobado:** los doce Anexos, extraídos de este mismo `plan.md`, se aplican en orden A → L sobre una
copia limpia de `1416a05` con `git -c core.autocrlf=false apply` (los de código, primero con `--include="tests/*"` y
luego con `--exclude="tests/*"`), sin error, y dejan los archivos idénticos byte a byte a la copia final (`diff -r`
vacío); la compuerta sobre esa copia es la fila "Anexos aplicados".

| Corrida | Comando | Resultado literal |
|---|---|---|
| Línea base (copia limpia de `1416a05`) | `scripts/check.py` | exit 0 · `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `992 passed, 40 warnings` · `TOTAL 1247 10 192 6 98.89%` · `Compuerta superada.` (igual que la verificación y que la primera medición, sobre `3ded87a`) |
| Sonda de la copia | test `assert False` añadido, `scripts/check.py` | exit 1 · `1 failed, 992 passed` · `Compuerta NO superada: ruff check, pytest + cobertura` |
| A (ADR-0029) | `scripts/check.py --no-tests` | exit 0 · `82 files already formatted` · mypy `77 source files` · `Analyzed 60 files, 165 dependencies.` · `4 kept` · `Compuerta superada.` |
| B (ADR-0028, ADR-0030, ADR-0002) | `scripts/check.py --no-tests` | exit 0 · `82 files already formatted` · mypy `77 source files` · `Analyzed 60 files, 165 dependencies.` · `4 kept` · `Compuerta superada.` |
| C RED (solo sus tests) | `pytest -q` | `10 failed, 991 passed, 40 warnings` |
| C GREEN | `scripts/check.py` | exit 0 · `82 files already formatted` · mypy `77 source files` · `Analyzed 60 files, 165 dependencies.` · `4 kept` · `TOTAL 1250 10 192 6 98.89%` · `1001 passed, 40 warnings` · `Compuerta superada.` |
| D RED (solo sus tests) | `pytest -q` | `6 failed, 1002 passed, 40 warnings, 2 errors` |
| D GREEN | `scripts/check.py` | exit 0 · `82 files already formatted` · mypy `77 source files` · `Analyzed 60 files, 166 dependencies.` · `4 kept` · `TOTAL 1253 10 192 6 98.89%` · `1010 passed, 40 warnings` · `Compuerta superada.` |
| E RED (solo sus tests) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `988 passed, 40 warnings, 1 error` |
| E GREEN | `scripts/check.py` | exit 0 · `82 files already formatted` · mypy `77 source files` · `Analyzed 60 files, 166 dependencies.` · `4 kept` · `TOTAL 1262 10 198 6 98.90%` · `1024 passed, 40 warnings` · `Compuerta superada.` |
| F RED (solo sus tests) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1011 passed, 40 warnings, 1 error` |
| F GREEN | `scripts/check.py` | exit 0 · `82 files already formatted` · mypy `77 source files` · `Analyzed 60 files, 166 dependencies.` · `4 kept` · `TOTAL 1274 10 198 6 98.91%` · `1028 passed, 40 warnings` · `Compuerta superada.` |
| G RED (solo sus tests) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1028 passed, 40 warnings, 1 error` |
| G GREEN | `scripts/check.py` | exit 0 · `84 files already formatted` · mypy `79 source files` · `Analyzed 61 files, 167 dependencies.` · `4 kept` · `TOTAL 1290 10 198 6 98.92%` · `1032 passed, 40 warnings` · `Compuerta superada.` |
| H RED (solo sus tests) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1032 passed, 40 warnings, 1 error` |
| H GREEN | `scripts/check.py` | exit 0 · `86 files already formatted` · mypy `81 source files` · `Analyzed 62 files, 170 dependencies.` · `4 kept` · `TOTAL 1320 10 198 6 98.95%` · `1048 passed, 40 warnings` · `Compuerta superada.` |
| I RED (solo sus tests) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1048 passed, 40 warnings, 1 error` |
| I GREEN | `scripts/check.py` | exit 0 · `89 files already formatted` · mypy `84 source files` · `Analyzed 64 files, 188 dependencies.` · `4 kept` · `TOTAL 1387 10 212 6 99.00%` · `1077 passed, 40 warnings` · `Compuerta superada.` |
| J RED (solo sus tests) | `pytest -q` | `25 failed, 1078 passed, 40 warnings` (sin la ruta pasan `[unknown-package]` e `[in-the-recycle-bin]`, que esperan 404 y reciben el de una ruta que no existe) |
| J GREEN | `scripts/check.py` | exit 0 · `91 files already formatted` · mypy `86 source files` · `Analyzed 65 files, 197 dependencies.` · `4 kept` · `TOTAL 1407 10 214 6 99.01%` · `1103 passed, 45 warnings` · `Compuerta superada.` |
| K RED (solo sus tests) | `pytest -q` | `10 failed, 1101 passed, 45 warnings` |
| K GREEN | `scripts/check.py` | exit 0 · `91 files already formatted` · mypy `86 source files` · `Analyzed 65 files, 200 dependencies.` · `4 kept` · `TOTAL 1422 10 214 6 99.02%` · `1111 passed, 45 warnings` · `Compuerta superada.` |
| **L = estado final** | `scripts/check.py` | exit 0 · `91 files already formatted` · mypy `86 source files` · `Analyzed 65 files, 200 dependencies.` · `4 kept` · `TOTAL 1422 10 214 6 99.02%` · `1111 passed, 45 warnings` · `Compuerta superada.` |
| Paridad modelo ↔ migraciones (fase D), SQLite (primera medición; el Anexo D no cambia y no se repitió) | tablas de los modelos de `3ded87a` en un archivo SQLite, `alembic stamp b19c3f5a7b32`, `alembic upgrade head`, `alembic check`, `downgrade -1`, `upgrade head`, `check` | `Running upgrade b19c3f5a7b32 -> b70a4c1e2d93, reservations: one unpaid reservation per tourist (BE-70)` · `b70a4c1e2d93 (head)` · `No new upgrade operations detected.` · `Running downgrade b70a4c1e2d93 -> b19c3f5a7b32` · de nuevo `No new upgrade operations detected.` La cadena entera no corre en SQLite (`a0f621304d75` usa `::text`, de PostgreSQL), por eso se parte de `b19c3f5a7b32` sellada |
| P2: `get_db` como frontera (primera medición, no repetida) | app FastAPI mínima con dos dependencias con `yield` que fallan después del `yield` (`probe_yield.py`) | alcance por defecto: el cliente recibe **`201 {"ok":true}`** y el fallo ocurre después; `Depends(…, scope="function")`: **`500 Internal Server Error`** |
| P3: rutas de paquetes ante un id en la papelera y uno inexistente (primera medición, no repetida: el código de paquetes no cambia) | test sonda sobre la copia limpia | papelera: `PUT` 404, `activar` 404, `desactivar` 404, `DELETE` 404, `recuperar` **200**, el catálogo no lo lista · inexistente: los cuatro primeros 404, `recuperar` **400** |
| P5: cédula leída por la relación (primera medición, no repetida) | `AliasPath("user", "cedula")` con `from_attributes=True`, sonda de Pydantic | `cedula='1000000001'`; el esquema publica `cedula` como `string` obligatorio |
| P1 (a): vencer solo las de ese paquete y fecha y las del turista | copia de la final, `pytest -q` | `3 failed, 1108 passed, 45 warnings`: `test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else`, `test_expire_overdue_leaves_a_payable_pending_and_commits_nothing`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires` |
| P2 (d): dos transacciones (confirmar tras vencer) | copia de la final, `pytest -q` | `1 failed, 1110 passed, 45 warnings`: `test_a_refusal_the_service_cannot_name_rolls_back_and_is_raised` |
| P3 (a), no elegida: papelera → 409 | copia de la final con `include_deleted=True` y la papelera en la condición del inactivo, `pytest -q` | `3 failed, 1108 passed, 45 warnings`: `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[in-the-recycle-bin]`, `test_a_rejection_answers_its_code_and_shows_nobody_else[in-the-recycle-bin]`, `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist` |
| P4 (b): comprobar antes de insertar | copia de la final, `pytest -q` | `1111 passed, 45 warnings` |
| P4 (b) sin la traducción de la colisión | copia de la final, `pytest -q` | `1111 passed, 45 warnings` |
| P4/P7: sin el índice del turista (en el modelo) | copia de la final, `pytest -q` | `7 failed, 1102 passed, 45 warnings, 2 errors`: `test_unpaid_reservation_index_compiles_with_its_where[postgresql]`, `test_unpaid_reservation_index_compiles_with_its_where[sqlite]`, `test_reservations_have_exactly_their_three_indexes` … |
| Mutantes | `pytest -q` completo, una copia por mutante, sobre el estado de su fase | 49 mutantes, 48 muertos y 1 vivo declarado (MJ5); tabla en el Análisis, punto 8. **En la enmienda se repitieron los 27 de las fases que cambian** (F, I, J y K, con MJ6 nuevo), cada uno sobre el estado de su fase tal como lo dejan los Anexos de este plan. Los 22 de C, D, E, G y H son de la primera medición: sus Anexos no cambian. En ella, MH3 sobrevivió a la primera versión del test del barrido, que sembraba la reserva pagada con un `expires_at` futuro; el test se reforzó (una pagada conserva el `expires_at` de su plazo, ya pasado) y MH3 se volvió a medir sobre el estado de su fase con el test nuevo |
| Anexos aplicados (copia limpia + A → L extraídos de este `plan.md`) | `scripts/check.py` | 12 bloques extraídos, idénticos byte a byte a los generados; `git apply` en orden, sin error; `diff -r` con la copia final: ninguna diferencia. Compuerta, con este `plan.md` dentro de la copia para que `check_docs` lo lea: exit 0 · `91 files already formatted` · `All checks passed!` · mypy `86 source files` · `Analyzed 65 files, 200 dependencies.` · `4 kept` · `Documentación coherente` · `1111 passed, 45 warnings` · `TOTAL 1422 10 214 6 99.02%` · `Compuerta superada.` |
| Verificación final | comandos 1–22 y 25 sobre la copia final y la limpia; el 24 es la fila L | los valores que se dan abajo; el 23 (`git`) no: las copias no tienen `.git`, y su cifra sale de `diff -rq` entre la copia limpia y la final |
| Fuentes de los ADR (primera sesión) | `curl` de RFC 9110, RFC 6585, FastAPI "Dependencies with yield", SQLAlchemy "Session Basics" y OWASP "Logging Cheat Sheet"; leídas enteras | lo citado en los Anexos A y B es literal de esas páginas. La versión de FastAPI en que llegó `scope` (0.121.0, fuente 2 de la adenda) **no** está en la página: no se cita. La enmienda no cita fuentes nuevas |

**No medido, y por qué:** (1) **Nada contra un PostgreSQL real**: el índice parcial, el `UPDATE … RETURNING` de dos
creaciones a la vez, dos peticiones simultáneas por la misma fecha y las comparaciones de hora en SQL los prueban los
pasos P0–P3 de David. La parte de los pasos que no toca la API (`docker`, `psql`, `netstat`, `start /b`) es de
memoria y está marcada; los bloques de `set`, `set /p` y `curl` repiten los que el plan de BE-73 midió en `cmd`, con
otra ruta y otro cuerpo, y **no** se corrieron en ninguna de las dos sesiones, como tampoco lo que E1 corrige en P2.1,
P2.5 y P2.6 (bloques separados, `/nobreak`, `cls` y la consulta de P2.6). (2) Context7 (arriba). (3) Los comandos con
`git` de la Verificación final. (4) La skill `test-sanitizer` y el hook de formato (los Anexos ya salen formateados).
(5) El cliente (FE-13). (6) `import-linter` cargó en todas las corridas (sin el bloqueo de `AF-17`). (7) Las
alternativas marcadas "no medida" en Propuestas. (8) **Corridas colgadas, en la primera sesión:** dos tandas de
`pytest` lanzadas a la vez en copias distintas (11 mutantes a las 11:34 y 6 a las 11:40, más 5 RED) se quedaron
detenidas sin terminar; no se pudo ver dónde (listar procesos no estaba permitido en aquella sesión). Se repitieron una
a una, con su propio `--basetemp` y un `timeout` de 300 s, y todas terminaron en menos de un minuto; las cifras de este
plan son solo de corridas que terminaron. Las corridas colgadas son procesos `python.exe -m pytest -q -p
no:cacheprovider` con el directorio de trabajo en aquel scratchpad (`…\be70\m-*`, `…\be70\m2-*`, `…\be70\red2-*`); no
tocan el repositorio. **En la enmienda,** antes de empezar `tasklist` no mostraba ningún `python.exe`; cada corrida fue
sola, con `timeout 600`, y al terminar tampoco quedaba ninguno. (9) **No repetido en la enmienda:** la paridad de la
migración en SQLite, las sondas de P2, P3 (copia limpia) y P5, los 22 mutantes de C, D, E, G y H, y la lectura de las
fuentes.

## Resumen para aprobación

Doce fases. Primero los tres ADR: (A) **ADR-0029**, el criterio de David (409 si el rechazo depende del estado, 400 si
de lo enviado; un paquete en la papelera, 404, como uno que no existe), que no es retroactivo; (B) **ADR-0028**
(solo una cuenta de turista reserva, una sin pagar a la vez,
la espera tras tres vencidas, y el sistema da por vencidas las reservas con autor `system`; supersede ADR-0002 en
"hecha por un usuario") y **ADR-0030** (el servicio que escribe cierra su transacción). Después el código, por capas:
(C) tres campos de `Settings`; (D) el índice único parcial "una `pending` por turista" y su migración; (E) las reglas
puras del día que se puede reservar; (F) cuatro excepciones → 409; (G) la unidad de trabajo y la auditoría sin
`commit()`; (H) el repositorio; (I) el servicio, que vence, inserta y audita en una sola transacción y traduce el
índice que choque sin leer el texto del error; (J) `POST /reservas/` con su guard de solo turista; (K) `PUT
/servicios/{id}` dice qué reservas vivas quedaron fuera; (L) los README. Medido: 992 → 1111 tests, 98,89 % → 99,02 %;
49 mutantes, 48 muertos y 1 vivo declarado (MJ5). **Riesgo principal:** lo que SQLite no ve (dos peticiones a la vez, el `UPDATE … RETURNING`
concurrente y las horas comparadas en SQL), que solo prueban los pasos de David contra PostgreSQL. **No se toca:** los
seis `commit()` existentes (la fila A3 sigue abierta para ellos), cancelaciones, pagos, disponibilidad e historial, IP,
cliente y versión. **Las nueve propuestas (P1–P9) las eligió David (E1):** ocho como las recomendaba el plan (P1 y
P6, con añadidos de texto); en P3 eligió la otra: un paquete en la papelera responde 404, igual que uno que no existe,
y el inactivo sigue en 409.

## Objetivo y decisiones bloqueadas

Que un turista reserve un paquete en una fecha por la API, con las reglas de David garantizadas por el servicio y,
donde se puede, por la base, auditadas y en una sola transacción; y que el recorte de franjas deje de ser provisional.

Decidido por David y transcrito de la adenda (A: del 30 nov al 10 dic; B: 11 dic) y de E1 (11 dic). No se reabre en
este plan:

1. **Alcance (A1):** crear la reserva `pending` con precio y tamaño congelados; el guard de solo turista; BE-13 y A3
   dentro. Fuera: cancelaciones (BE-71, BE-72), pagos (BE-16), disponibilidad e historial (BE-17), IP (BE-76),
   cliente (FE-13, A16).
2. **Solo una cuenta de turista reserva (A2):** guard nuevo (ADR-0012) y ADR nuevo que supersede ADR-0002 en "hecha
   por un usuario" (ADR-0009), no un addendum.
3. **Hoy es la fecha de Colombia; nadie reserva para el mismo día (A3); la regla lee `min_lead_days`** (corrección 2
   de la adenda).
4. **La ruta va en español (A4).**
5. **Una fecha con una `pending` viva de otra persona → 409 (A5).**
6. **Una reserva sin pagar a la vez por turista en toda la plataforma, con índice único en la migración de este ítem
   (A6).**
7. **La espera tras 3 vencidas en 24 h (A7):** dos campos de `Settings`; se cuenta por la hora de vencimiento pasada
   y sin pago, no por el estado; límite declarado (varias cuentas).
8. **Vencer, insertar y auditar van juntas, con su ADR; la colisión del índice → excepción de dominio → 409 sin leer
   el texto del error, registrada en `_DOMAIN_ERROR_STATUS` (A8).**
9. **Registro (A9):** el alta, en la reserva y en una fila de auditoría; una reserva que vence sola deja su fila; la
   hora real es `expires_at`; quien dispara el vencimiento no figura como autor.
10. **La respuesta del recorte (A10)** dice qué reservas quedaron en fechas que ya no se ofrecen, sin tocar ninguna;
    `tests/test_package_availability.py:395-427` cambia.
11. **Un paquete mal formado no se reserva (A11); BE-13: el inactivo se rechaza con su motivo, 409 (A12); el que está
    en la papelera responde 404, con el código y el cuerpo de un id que no existe (E1, P3 b).**
12. **La cédula, nunca el id del turista (A13); `total_amount` y `party_size_snapshot` instantáneas; `expires_at` no
    admite vacío (A14).**
13. **SQLite no ve concurrencia ni las horas en SQL: David lo prueba en PostgreSQL antes del PR (A15).**
14. **B1:** los seis `commit()` existentes se quedan; solo el código nuevo va sin `commit()`; un test hace fallar la
    escritura de auditoría y comprueba que la reserva no quedó.
15. **B2:** nadie reserva más allá de hoy + 365 (Colombia), con `OFFER_HORIZON_DAYS` y sin otro 365.
16. **B3:** el plazo para pagar es un campo de `Settings` (30 min), que rechaza cero y negativos al arrancar; ningún
    texto dice "30 minutos".
17. **B4:** el autor del vencimiento es `system`, constante con nombre; el ADR lo recoge como primer autor que no es
    una persona; se corrige el comentario de `app/models/audit.py:46`.
18. **B5:** 409 por estado, 400 por lo enviado (lista de la adenda; la papelera, 404 por E1), 403 no turista; un solo
    400 para la antelación;
    un ADR propio y corto que complementa ADR-0003; ningún texto nombra a otra persona, con un test por rechazo; 429
    como alternativa no elegida, leída antes de citarla.
19. **B6:** un turista activo sin correo verificado reserva; el ADR declara el riesgo y cita ADR-0022, BE-62 y BE-63.
20. **B7:** solo la respuesta del recorte; `desactivar` y la papelera no.
21. **Avisos D:** pasos de David en `cmd`; rutas en el inventario; campos con `.env.example` y `conftest.py`;
    excepciones registradas en su commit; la suite no depende de la fecha real; ningún agente cambia la versión; la
    viñeta de AGENTS la commitea David; ninguna fuente citada de memoria.

## Propuestas (lo que la adenda marca "propón"; las eligió David en E1, 11 dic)

Cada una con su caso, sus alternativas, lo medido y la decisión de David (E1, al final del plan; su texto rige). Los
Anexos implementan la opción elegida: en ocho, la que el plan recomendaba (en P1 y P6, con añadidos de texto); en P3,
la otra. C5 de la adenda ya no es propuesta (B5: un solo 400 para la antelación).

### P1 — Dónde se decide el estado real de una `pending` vencida (C1)
- **Caso (David):** la reserva vence a las 10:30; nadie más pide ese paquete y esa fecha; la fila sigue `pending`.
  Criterio: ningún lector tiene que acordarse de vencerla. Lectores: crear otra, disponibilidad, mis reservas, listado
  del admin, métricas, pago y el conteo de la espera. Choque con A6: con el índice por turista, una `pending` suya
  vencida que nadie venció le impide reservar cualquier otra cosa.
- **(a) ADR-0002 al pie de la letra, más las del turista:** antes de insertar, vencer las de ese paquete y esa fecha
  y las del propio turista. *Medida* (copia de la final con el filtro): `3 failed, 1108 passed`: el caso de las 10:30
  (la reserva de otro paquete sigue `pending` y sin fila de auditoría) y los dos tests del repositorio que fijan el
  barrido global. Resuelve el choque con A6, no el caso de David.
- **(b) Recomendación — barrido global en cada creación, y "viva" por tiempo para todo lector:** cada creación vence,
  en su transacción, todas las `pending` caducadas de la plataforma (`UPDATE … RETURNING`), cada una con su fila de
  `system`; y toda lectura decide con una sola definición, `_holds_its_date(now)` (`confirmed`, o `pending` con
  `expires_at` > ahora). *Medida:* la suite final, `1111 passed`; el caso de las 10:30 es
  `test_an_ended_pending_frees_its_date_and_every_ended_one_expires`. Ningún lector de este ítem vence nada: la
  espera, la fecha tomada y el recorte leen por tiempo, así que aciertan aunque la tabla aún diga `pending`. Lo que
  no resuelve: si nadie crea ninguna reserva en la plataforma, la fila del vencimiento no se escribe hasta la
  siguiente creación (la lectura sigue siendo correcta).
- **(c) No escribir nunca `expired`; solo la definición por tiempo:** *medida* como mutante MI1 (sin barrido): muerto, `3 failed, 1074 passed, 40 warnings` (`test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires` …).
  Sin barrido, la `pending` vencida del propio turista choca con su índice y el alta se rompe.
- **(d) Tarea programada** (`python -m app.cli…` cada pocos minutos): *no medida*: ningún entorno tiene dónde
  programarla ADR-0002 escogió no tener scheduler, y entre dos corridas la
  tabla sigue diciendo `pending`: los lectores necesitarían igual la definición de (b).
- **Dónde lo dice:** ADR-0028, puntos 7 a 9, y su alternativa 3.
- **Decisión (E1):** (b), con tres añadidos: R4 nombra también BE-71, BE-75 y BE-77 y gana un patrón de detección;
  y ADR-0028, punto 8, dice que el vencimiento solo queda escrito cuando la creación se confirma. La (d) no entra en
  BE-70: es la fila BE-82 del backlog (R12; ADR-0028, alternativa 4).

### P2 — Cómo se guardan juntas las tres escrituras, con su ADR (C2)
- **Caso:** vencer, insertar y auditar en una sola transacción (A8), con el `commit()` de
  `audit_repository.py:16` intocable (B1).
- **(a) Recomendación — `UnitOfWork` en el servicio y auditoría sin `commit()`** (ADR-0030): *medida*: con
  `audit_logs` borrada, ni la reserva ni el vencimiento quedan (dos tests); mutantes MG1–MG3 y MI4 (confirmar antes de
  auditar) muertos.
- **(b) Confirmar en `get_db` después del `yield`:** *medida* con una app mínima: el cliente recibe **201** y la
  confirmación falla después. Además la suite sustituye `get_db` y no ejecutaría la frontera (rincón 6).
- **(c) `get_db` con `Depends(scope="function")`:** *medida*: **500** si la confirmación falla. No recomendada:
  cambia cuándo confirman todas las rutas, y la suite seguiría sin ejecutarla.
- **(d) Dos transacciones (vencer y confirmar; después insertar y auditar):** *medida* (copia de la final con un
  `commit()` tras el barrido): `1 failed, 1110 passed`: con un rechazo que no es de ningún índice, el vencimiento queda
  aunque la reserva falle. Rompe A8.
- **Qué queda guardado en una colisión** (la pregunta de C2): **nada** — ni la reserva, ni los vencimientos que hizo
  esa petición, ni sus filas; la siguiente creación los repite. Medido en
  `test_a_date_held_by_another_tourist_cannot_be_booked` (estados y filas de auditoría sin cambios) y en el test del
  disparador.
- **Dónde lo dice:** ADR-0030; ADR-0028, punto 11.
- **Decisión (E1):** (a).

### P3 — Paquete en la papelera: 409 o 404 (C3)
- **Lo que responde hoy cada ruta de paquetes** (medido, copia limpia): a un id en la papelera, `PUT`, `activar`,
  `desactivar` y `DELETE` responden 404, `recuperar` 200 y el catálogo no lo lista; a un id que no existe, los cuatro
  primeros 404 y `recuperar` **400** (el dato de la adenda: `tourist_services_service.py:231-232`).
- **(a) La que recomendaba el plan, no elegida — 409 (`PackageNotBookableError`, como el inactivo):** la papelera es
  reversible (`recuperar`), así que sería estado (criterio B5), y lo dice la fila BE-13. *Medida* (copia de la final
  con `include_deleted=True` y la papelera en la condición del inactivo; es el mutante MI13): `3 failed, 1108 passed`,
  los dos casos `[in-the-recycle-bin]` (servicio y HTTP) y el test que compara la papelera con un id que no existe.
- **(b) Elegida — 404 (`NotFoundError`), como `PUT`, `activar`, `desactivar` y `DELETE`, sin revelar que existió:** el
  servicio busca el paquete con el alcance por defecto del repositorio, sin `include_deleted=True`, y un id en la
  papelera recibe la misma respuesta, código y cuerpo, que uno que no existe. *Medida:* la suite final, `1111 passed`;
  `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist` compara las dos respuestas y mata a MJ6 (un
  404 con otro texto).
- **Decisión (E1):** (b), contra la opción medida, por las tres razones de David: con 409 la ruta del turista diría más
  de ese paquete que las del admin; el 409 pide código de más (`include_deleted=True`) solo para distinguirlo; y 409
  para la papelera con 404 para el que nunca existió deja ver qué ids existieron. El inactivo sigue en 409. La fila
  BE-13 del backlog dice 409 para el eliminado: la corrige el cierre (R7).
- **Dónde lo dice:** ADR-0029, punto 3 y alternativa 5; ADR-0028, punto 3.

### P4 — Varios rechazos a la vez, y qué índice chocó (C4)
- **Caso (sesión Mentor):** una turista con una `pending` viva pide una fecha que otra persona ya tomó.
- **(a) Recomendación — los índices deciden las dos reglas, y el servicio pregunta en orden:** orden completo: 404 →
  400 → 409 del paquete → 409 de la espera → [vencer e insertar] → 409 de su reserva sin pagar → 409 de la fecha
  tomada. Responde su reserva sin pagar: es lo que ella puede resolver (pagar o esperar), y no habla de otra persona.
  *Medida:* `test_the_tourist_own_pending_answers_before_a_taken_date` (por el tipo de la excepción); MI6 (preguntar
  primero por la fecha): muerto, `1 failed, 1076 passed, 40 warnings` (`test_the_tourist_own_pending_answers_before_a_taken_date`); MI5 (sin `rollback()` antes de preguntar): muerto, `5 failed, 1072 passed, 40 warnings` (`test_a_tourist_with_a_payable_pending_cannot_book_another`, `test_the_tourist_own_pending_answers_before_a_taken_date` …). Como la colisión es el camino
  normal, cada test de esos dos 409 recorre la traducción.
- **(b) Comprobar antes de insertar, y traducir solo una carrera:** *medida:* mismas respuestas (`1111 passed`); pero
  con esas comprobaciones y **sin** la traducción, la suite sigue en verde (`1111 passed`): el camino que solo recorre
  una carrera no lo ve SQLite, y quedaría probado solo a mano.
- **Sin índice del turista** (para medir cuánto lo sostiene): `7 failed, 1102 passed, 2 errors` (el esquema, la
  migración, el repositorio, el servicio y la ruta).
- **Dónde lo dice:** ADR-0028, puntos 11 y 12, y su alternativa 5.
- **Decisión (E1):** (a).

### P5 — La forma de la petición y de la respuesta del alta (C6)
- **(a) Recomendación:** `POST /reservas/` con `{"service_id": 12, "reservation_date": "2027-01-10"}` →
  `201 {"id", "service_id", "cedula", "reservation_date", "status", "total_amount", "party_size_snapshot",
  "expires_at"}`. La cédula se lee por la relación `Reservation.user` con `AliasPath("user", "cedula")` en el DTO
  (el addendum de ADR-0002: "mostrar y buscar por cédula es cosa de los DTO"), y la respuesta del recorte la reutiliza.
  *Medida:* el test del 201 y el de OpenAPI. Una primera versión llevaba además `validate_by_name=True` en los dos
  DTO con la cédula; los mutantes que lo quitaban sobrevivían (la suite responde igual sin él), y se quitó.
- **(b) Anidada, `POST /servicios/{id}/reservas`:** *no medida*. Las rutas futuras de reservas (BE-72, BE-71) no
  cuelgan de un paquete ("mis reservas"); un router propio las agrupa.
- **(c) Sin relación: el router pone la cédula del usuario actual:** *no medida*. Sirve solo para la reserva propia;
  el recorte (P6) y los listados de BE-71/BE-72 muestran cédulas ajenas.
- **(d) `party_size` en vez de `party_size_snapshot`:** *no medida*; un alias más. Se recomienda el nombre de la
  columna: dice que es la del momento de reservar.
- **Decisión (E1):** (a).

### P6 — La respuesta del recorte (C7)
- **(a) Recomendación:** la respuesta de `PUT /servicios/{id}` gana `reservations_left_outside` (las de más siguen
  igual): reservas **vivas por tiempo** (una `pending` cuyo plazo pasó no), de hoy en adelante, en fechas que el
  paquete ya no ofrece, por fecha, cada una con `id`, `cedula`, `reservation_date` y `status` (ni precio ni
  `expires_at`: el admin necesita saber cuál y de quién para actuar en BE-71). Es el estado después de la edición, no
  lo que cambió esta petición. Añade una clave y no quita ninguna; commit sin `!` (la razón, en la decisión). *Medida:*
  los 9 tests de K; en RED solo caen los dos tests existentes que comparaban el conjunto exacto de claves (lo que
  vería un cliente estricto).
- **(b) Solo las que dejó fuera esta petición:** *no medida*; necesita las franjas de antes y no deja ver las de una
  edición anterior.
- **(c) Envolver la respuesta (`{"package": …, "reservations": …}`):** *no medida*; rompe el contrato del `PUT`.
- **(d) La misma clave, con `!`:** sin diferencia de código; solo el commit. La precedente BE-73 nombró las claves
  nuevas dentro de un `BREAKING CHANGE` que ya existía por otra razón.
- **Decisión (E1):** (a), sin `!`, con la razón como lectura de David y no como cita: añadir una clave no rompe a un
  cliente que ignora las que no conoce. ADR-0025, punto 8, no es el fundamento: dice que lo que rompe un contrato
  lleva `!`, pero no define qué lo rompe; y AGENTS §9 (`AGENTS.md:165-166`) pide `!` a un commit que *cambia* un
  contrato, cuerpo incluido, que al pie de la letra sería la (d). Esa frase va a Residuales (R11). Para el número de
  versión da igual (ADR-0025, línea 30: en los dos casos sube la cifra del medio).

### P7 — El índice por turista (C8)
- **(a) Recomendación:** `uq_reservation_one_pending_per_user` en `user_id` con `WHERE status = 'pending'`, el mismo
  texto en `postgresql_where` y `sqlite_where`, en la migración `b70a4c1e2d93`. *Medida:* el DDL en los dos dialectos,
  la migración en SQLite (sube, rechaza, baja) y su SQL de PostgreSQL; paridad con `alembic check`. MD1 (`IN
  ('pending', 'confirmed')`, que impediría tener una pagada y una sin pagar): muerto.
- **(b) Solo en el servicio, sin índice:** *medida* arriba (P4): sin el índice la regla desaparece con la
  recomendación de P4, y con comprobaciones previas quedaría sin garantía ante dos peticiones a la vez (A6 pide el
  índice).
- **Antes de migrar:** el paso P0 comprueba que ningún turista tiene ya dos `pending` (solo una fila escrita a mano
  podría).
- **Decisión (E1):** (a).

### P8 — `colombia_today` y `utc_now` (C9)
- **(a) Recomendación — importarlos de `availability_rules` por el módulo:** las reglas de reservas viven allí (fase
  E) y el reloj sigue siendo uno. *Medida:* MI15 (el servicio con `datetime.now`) y MI16 (hoy en UTC) muertos.
- **(b) Moverlos a un módulo común (`app/core/clock.py`):** *no medida*. Toca `availability_rules.py`, quien los
  importa y los cuatro módulos de tests que fijan el reloj (`grep` de `availability_rules, "utc_now"`); no gana nada
  mientras el único lector sea este módulo y el servicio de reservas.
- **Decisión (E1):** (a).

### P9 — Qué dice ADR-0029 de las respuestas que ya existen y de ADR-0027 (C10)
- **Medido:** `grep -rn "raise BusinessRuleViolationError" app/` → 7 líneas antes de BE-70 (todas 400) y 9 después
  (las dos nuevas, la antelación y el horizonte, son 400 por B5).
- **(a) Recomendación — la propuesta de la otra sesión Mentor, con una frase sobre ADR-0027:** el ADR rige para las
  rutas que nacen desde BE-70, trae la lista medida como dato (no como promesa) y dice que ADR-0027, punto 6, sigue
  rigiendo las rutas de paquetes; las dos clasificaciones conviven hasta un ítem que las alinee (Residual R2).
- **(b) Lista cerrada de excepciones:** no elegida por David el 11 dic, al elegir P9 (a).
- **(c) Retroactivo ya:** cambia el contrato de cuatro rutas que BE-70 no pide.
- **(d) Supersede ya el punto 6 de ADR-0027 sin tocar el código:** dejaría un ADR vigente que el código no cumple.
- **Dónde lo dice:** ADR-0029, puntos 2 y 5, Consecuencias y alternativas 3 y 4.
- **Decisión (E1):** (a); R2 queda como sugerencia de fila.

## Análisis del redactor

1. **Qué cambia y por qué.** Nada escribe `reservations` (verificación). El ítem añade, de abajo arriba: tres campos de
   `Settings` (B3, A7); el índice `uq_reservation_one_pending_per_user` y la relación `Reservation.user` (A6, A13);
   dos funciones puras en `app/services/availability_rules.py`, `offers_day` y `check_reservation_day`, junto a las de
   ADR-0027, porque son la parte "disponible si y solo si" de ADR-0002 que BE-17 reutilizará para el calendario;
   cuatro excepciones → 409 (B5); una `UnitOfWork` y `AuditService.stage_transaction` sin `commit()` (B1, ADR-0030);
   `ReservationRepository` (sin `commit()`, con la definición única de "viva", `_holds_its_date`); el DTO y el
   servicio; la ruta con su guard; y la clave `reservations_left_outside` en la respuesta de `PUT /servicios/{id}`.
2. **Cómo cumple el servicio lo de "van juntas" (P2, P4).** Todas las comprobaciones de lectura van antes de escribir
   (existe y no está en la papelera, por el alcance por defecto de `get_service_by_id`, P3; fecha; paquete; espera).
   Después, en la sesión de la petición y sin confirmar: un `UPDATE … RETURNING` que
   vence todas las `pending` caducadas, una fila `UPDATE` por cada una con autor `system`, el `INSERT` de la reserva
   con `flush()` (los dos índices la juzgan ahí) y su fila `CREATE`; al final, `UnitOfWork.commit()`. Si un índice
   rechaza el `INSERT`: `rollback()`, y dos consultas con la definición de "viva" deciden cuál fue (primero la del
   turista). Lo que la petición había vencido se deshace y lo repite la siguiente creación. Un `rollback()` expira
   todas las filas cargadas y una sesión asíncrona no las recarga sola, por eso el servicio lee antes `tourist.id`,
   `tourist.cedula` y `package.id`.
3. **El reloj (P8).** El servicio llama a `availability_rules.utc_now()` y `availability_rules.colombia_today()` por
   el módulo, no con `from … import`, para que el único `monkeypatch` de la suite (el de BE-73) fije también la fecha
   de las reservas. La suite sigue sin depender de la fecha real: los cuatro módulos de tests que leen "hoy" lo fijan
   en el 15 dic 2026 (mutante MI15: con el reloj real, los tests caen).
4. **Orden de fases y dependencias.** A y B (documentación) no dependen de nada; van primero porque fijan lo que el
   código cumple. C, D, E y F son independientes entre sí. G antes de I (el servicio usa `UnitOfWork` y
   `stage_transaction`). H depende de D (la relación `user`, que `live_from` carga). I depende de C, E, F, G y H. J de
   I (construye el servicio y su schema). K de J (`get_reservation_service`) y de H/I. L describe J y K.
5. **Tests que congelan comportamiento relacionado.**
   - `tests/test_reservations_schema.py`: dos tests guardaban varias `pending` de un mismo usuario
     (`test_a_second_live_reservation_…` y `test_another_date_or_another_service_is_independent`); con el índice del
     turista el segundo fallaría. Pasan a usar usuarios distintos (fase D): siguen probando el índice de fecha y no el
     del turista. Su fixture de migración crea las tablas desde los modelos y baja `b19c3f5a7b32`; en SQLite
     `DROP TABLE` se lleva también el índice nuevo, así que no cambia.
   - `tests/test_package_availability.py:395-427` (A10) se reescribe en K, y `DETAIL_KEYS` deja de describir la
     respuesta del `PUT`. `tests/test_services.py:1367` comparaba las claves del `PUT` con `DETAIL_RESPONSE_KEYS`
     (fase K, `UPDATE_RESPONSE_KEYS`). Ningún otro test compara las claves del `PUT`.
   - `tests/test_route_guards.py`: el inventario gana el tipo `"tourist"`, `TOURIST_ROUTES` y
     `_TOURIST_PAST_TOURIST_GUARD`; `ADMIN_ROUTES` (filtro `admin`/`superadmin`) no la incluye, y el docstring del test
     del token de verificación se corrige (un superadmin ya no pasa todos los guards).
   - `tests/test_domain_error_handler.py` y `tests/test_config.py` (`OPTIONAL_DEFAULTS`) ganan sus filas.
   - `tests/test_models_schema.py` congela el índice nuevo y la relación.
6. **Lo que se prueba sin mocks.** Ningún test nuevo usa un doble: la escritura de auditoría falla de verdad
   (`DROP TABLE audit_logs` sobre la base de la suite) y un rechazo que no es de ningún índice lo produce un
   disparador de SQLite (`RAISE(ABORT, …)`), que llega como `IntegrityError`. La colisión de los índices es el camino
   normal (P4), así que no hace falta simular una carrera.
7. **Riesgos.** (a) PostgreSQL: el índice parcial, el `UPDATE … RETURNING` concurrente y las horas en SQL solo los ve
   David (P0–P3). (b) SQLite guarda fechas con hora como texto sin zona; la aplicación escribe siempre UTC, y las
   comparaciones de texto equivalen a las de tiempo mientras todas las horas estén en UTC (los tests siembran UTC).
   (c) Cambio de contrato: ruta nueva y una clave más en el `PUT`; ninguno rompe a un cliente que ignore claves
   desconocidas (P6). (d) Toda reserva vence mientras no haya pagos: la cuarta de un turista en 24 h choca con la
   espera; en las pruebas a mano se cambia en `.env` (pasos de David). (e) El servicio importa `IntegrityError` de
   SQLAlchemy (ADR-0030, consecuencias). (f) Un turista bloqueado por su propia `pending` espera a que venza (no hay
   cancelación hasta BE-72).
8. **Mutantes** (cada uno en su copia, suite completa, sobre el estado de su fase):

| Mutante | Fase · archivo | Cambio | Resultado | Lo mata (entre otros) |
|---|---|---|---|---|
| MC1 | C · config | `reservation_payment_minutes` sin `gt=0` | muerto, `2 failed` | `test_reservation_settings_reject_zero_and_negatives[RESERVATION_PAYMENT_MINUTES-reservation_payment_minutes-0]`, `test_reservation_settings_reject_zero_and_negatives[RESERVATION_PAYMENT_MINUTES-reservation_payment_minutes--5]` |
| MC2 | C · `.env.example` | sin la línea `UNPAID_RESERVATIONS_LIMIT` | muerto, `1 failed` | `test_env_example_documents_every_setting` |
| MD1 | D · modelo | índice del turista con `status IN ('pending', 'confirmed')` | muerto, `3 failed` | `test_unpaid_reservation_index_compiles_with_its_where[postgresql]`, `test_unpaid_reservation_index_compiles_with_its_where[sqlite]` … |
| MD2 | D · migración | la misma condición, en la migración | muerto, `2 failed` | `test_one_pending_migration_refuses_a_second_pending_of_a_tourist`, `test_postgresql_one_pending_migration_writes_the_where_and_drops_only_the_index` |
| MD3 | D · migración | `downgrade` no borra el índice | muerto, `3 failed` | `test_one_pending_migration_refuses_a_second_pending_of_a_tourist`, `test_one_pending_migration_downgrade_drops_only_its_index` … |
| MD4 | D · modelo | sin la relación `user` | muerto, `1 failed` | `test_reservation_reads_its_tourist_without_cascading_to_it` |
| ME1 | E · reglas | `always` ofrece todo día aunque tenga franjas | muerto, `1 failed` | `test_a_package_offers_the_days_of_its_mode_and_windows[always-with-windows]` |
| ME2 | E · reglas | el primer día de una franja no cuenta (`<`) | muerto, `1 failed` | `test_a_package_offers_the_days_of_its_mode_and_windows[first]` |
| ME3 | E · reglas | la antelación con `<=` (mañana no se puede) | muerto, `2 failed` | `test_a_day_from_tomorrow_to_the_horizon_may_be_booked[tomorrow]`, `test_the_lead_time_is_the_package_own` |
| ME4 | E · reglas | el horizonte con `>=` (el día 365 no se puede) | muerto, `1 failed` | `test_a_day_from_tomorrow_to_the_horizon_may_be_booked[up-to-the-horizon]` |
| ME5 | E · reglas | antelación fija de 1 día, sin leer `min_lead_days` | muerto, `1 failed` | `test_the_lead_time_is_the_package_own` |
| MF1 | F · `main.py` | `PackageNotBookableError` → 400 | muerto, `1 failed` | `test_known_domain_errors_map_to_documented_status[exc10-409]` |
| MF2 | F · `main.py` | la espera sin registrar (cae a 500) | muerto, `1 failed` | `test_known_domain_errors_map_to_documented_status[exc13-409]` |
| MG1 | G · repositorio de auditoría | `add_audit_log` no añade la fila | muerto, `1 failed` | `test_a_staged_audit_row_is_stored_by_the_commit` |
| MG2 | G · unidad de trabajo | `rollback()` no hace nada | muerto, `1 failed` | `test_a_staged_audit_row_is_gone_after_a_rollback` |
| MG3 | G · unidad de trabajo | `commit()` no hace nada | muerto, `1 failed` | `test_a_staged_audit_row_is_stored_by_the_commit` |
| MH1 | H · repositorio | una `pending` que vence ahora sigue viva (`>=`) | muerto, `2 failed` | `test_holds_date_sees_only_live_reservations[pending-ended-now]`, `test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist` |
| MH2 | H · repositorio | el barrido no vence la que termina justo ahora (`<`) | muerto, `2 failed` | `test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else`, `test_expire_overdue_leaves_a_payable_pending_and_commits_nothing` |
| MH3 | H · repositorio | el barrido vence también las confirmadas | muerto, `1 failed` | `test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else` |
| MH4 | H · repositorio | `has_unpaid` sin mirar la hora | muerto, `1 failed` | `test_has_unpaid_sees_only_a_payable_pending[pending-ended-now]` |
| MH5 | H · repositorio | la ventana de la espera incluye su borde (`>=`) | muerto, `1 failed` | `test_count_expired_unpaid_counts_the_ended_windows_of_the_last_hours` |
| MH6 | H · repositorio | la espera cuenta también las confirmadas | muerto, `1 failed` | `test_count_expired_unpaid_counts_the_ended_windows_of_the_last_hours` |
| MH7 | H · repositorio | `live_from` sin cargar el turista | muerto, `1 failed` | `test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist` |
| MH8 | H · repositorio | `live_from` excluye el primer día | muerto, `1 failed` | `test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist` |
| MI1 | I · servicio | sin barrido (P1 c) | muerto, `3 failed` | `test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires` … |
| MI2 | I · servicio | barre pero no audita los vencimientos | muerto, `2 failed` | `test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires` |
| MI3 | I · servicio | autor del vencimiento: la cédula del turista | muerto, `2 failed` | `test_an_ended_pending_of_the_tourist_expires_and_frees_her`, `test_an_ended_pending_frees_its_date_and_every_ended_one_expires` |
| MI4 | I · servicio | confirma la reserva antes de auditarla | muerto, `1 failed` | `test_a_failed_audit_write_stores_neither_the_reservation_nor_the_expiries[alone]` |
| MI5 | I · servicio | sin `rollback()` antes de preguntar qué índice chocó | muerto, `5 failed` | `test_a_tourist_with_a_payable_pending_cannot_book_another`, `test_the_tourist_own_pending_answers_before_a_taken_date` … |
| MI6 | I · servicio | pregunta primero por la fecha (P4) | muerto, `1 failed` | `test_the_tourist_own_pending_answers_before_a_taken_date` |
| MI7 | I · servicio | la espera con `>` (hace falta una vencida más) | muerto, `3 failed` | `test_a_tourist_who_let_reservations_expire_unpaid_waits[three-in-the-last-hours]`, `test_a_tourist_who_let_reservations_expire_unpaid_waits[a-limit-of-one]` … |
| MI8 | I · servicio | ventana de la espera fija en 24 h | muerto, `1 failed` | `test_a_tourist_who_let_reservations_expire_unpaid_waits[a-window-of-one-hour]` |
| MI9 | I · servicio | busca el paquete con `include_deleted=True` (la papelera se reserva) | muerto, `1 failed` | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[in-the-recycle-bin]` |
| MI10 | I · servicio | sin mirar si está activo | muerto, `1 failed` | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[inactive]` |
| MI11 | I · servicio | sin `offers_day` | muerto, `3 failed` | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[outside-the-windows]`, `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[date-ranges-without-windows]` … |
| MI12 | I · servicio | sin `check_reservation_day` | muerto, `3 failed` | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[today]`, `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[past]` … |
| MI13 | I · servicio | la papelera → 409 (P3 a): `include_deleted=True` y la papelera en la condición del inactivo | muerto, `1 failed` | `test_a_day_or_a_package_that_cannot_be_booked_stores_nothing[in-the-recycle-bin]` |
| MI14 | I · servicio | plazo fijo de 30 minutos | muerto, `1 failed` | `test_the_payment_window_is_a_setting` |
| MI15 | I · servicio | el reloj real (`datetime.now`) | muerto, `8 failed` | `test_a_tourist_books_a_package_for_tomorrow`, `test_the_payment_window_is_a_setting` … |
| MI16 | I · servicio | hoy en UTC | muerto, `1 failed` | `test_today_is_the_date_in_colombia` |
| MI17 | I · servicio | autor del `CREATE`: `system` | muerto, `3 failed` | `test_a_tourist_books_a_package_for_tomorrow`, `test_an_ended_pending_of_the_tourist_expires_and_frees_her` … |
| MI18 | I · servicio | un rechazo de ningún índice se responde como fecha tomada | muerto, `1 failed` | `test_a_refusal_the_service_cannot_name_rolls_back_and_is_raised` |
| MJ1 | J · guard | el guard deja pasar a cualquiera | muerto, `2 failed` | `test_tourist_route_rejects_admin_and_superadmin[POST /reservas/-admin]`, `test_tourist_route_rejects_admin_and_superadmin[POST /reservas/-superadmin]` |
| MJ2 | J · router | la ruta con `UserDep` | muerto, `2 failed` | `test_tourist_route_rejects_admin_and_superadmin[POST /reservas/-admin]`, `test_tourist_route_rejects_admin_and_superadmin[POST /reservas/-superadmin]` |
| MJ3 | J · factoría | `get_settings()` en vez de los `Settings` inyectados | muerto, `1 failed` | `test_the_payment_window_comes_from_the_settings` |
| MJ5 | J · `main.py` | sin los dos nombres de `field_dict` | **vivo** (`1103 passed, 45 warnings`) | ninguno: solo cambia un texto en español del 422, que AGENTS §5 prohíbe afirmar |
| MJ6 | J · servicio | la papelera → 404 con otro texto (`include_deleted=True` y un `NotFoundError` propio) | muerto, `1 failed` | `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist` |
| MK1 | K · servicio | lista todas las vivas, ofrecidas o no | muerto, `2 failed` | `test_shortening_a_window_tells_which_reservations_it_left_outside`, `test_switching_to_always_leaves_no_reservation_outside` |
| MK2 | K · servicio | lista también las de antes de hoy | muerto, `1 failed` | `test_a_reservation_that_holds_no_date_ahead_of_this_package_is_not_listed[a-day-before-today]` |

9. **Qué NO se toca.** Los seis `commit()` de `app/repositories/` y `AuditService.log_transaction` (B1); `get_db`;
   `tourist_services_service.py` (el recorte lo calcula `ReservationService` y lo arma el router); `desactivar`, la
   papelera y `recuperar` (B7); las respuestas 400 existentes (ADR-0029, punto 5); `min_lead_days` (nadie la escribe);
   la consulta de disponibilidad (BE-17); el número de versión; AGENTS.md (R1); CONTEXT, PLAN y backlog (cierre, R7).

## Regla de alcance

**Sí:** los tres ADR y la línea de estado de ADR-0002; los tres campos de `Settings` con `.env.example` y el
`conftest.py` de la raíz; el índice, la relación y la migración; `offers_day` y `check_reservation_day`; cuatro
excepciones y su registro; `UnitOfWork`, `AuditRepository.add_audit_log`, `AuditService.stage_transaction` y
`SYSTEM_ACTOR`; el comentario de `app/models/audit.py`; el repositorio, los schemas, el servicio y la ruta de reservas,
con su guard y su factoría; la respuesta del `PUT`; dos nombres en `field_dict`; los README; los tests de todo eso.
**No:** lo del punto 9. Lo que aparezca fuera va a Residuales.

## Fases

Cómo se aplica cada Anexo: se copia el bloque entre `~~~~diff` y `~~~~` a un archivo fuera del repositorio (p. ej.
`%TEMP%\be70-C.diff`), sin esas dos líneas, y desde la raíz del repo se aplica con `git apply`. En las fases de código,
primero `git apply --include="tests/*" <archivo>` (RED) y después `git apply --exclude="tests/*" <archivo>` (GREEN).
En A y B, `git apply <archivo>` y después se sustituye `<fecha>` por la fecha de aprobación de la línea **Estado** de
la cabecera. Medido así en una copia limpia ("Qué medí"). La compuerta, como dice AGENTS §6:
`./venv/Scripts/python.exe scripts/check.py`. Los números esperados son los medidos.

### Fase A — ADR-0029: el criterio de los códigos de rechazo (la más pequeña)
- **Archivos (1):** `docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md` (nuevo).
- **Cambios exactos:** Anexo A, y `<fecha>` (una vez) por la fecha de aprobación.
- **Tests (RED primero):** no aplica (documentación fuera de `check_docs`). Comprobación:
  `./venv/Scripts/python.exe scripts/check.py --no-tests` en verde y `grep -c "<fecha>" docs/adr/0029-*.md` → `0`.
- **Criterio de aceptación:** el archivo es el del Anexo A con la fecha; nada más cambia.
- **Fuera de alcance:** ADR-0027 (no se toca: ADR-0029, Consecuencias), AGENTS.md, CONTEXT, PLAN y backlog.
- **Commit:**
  ```
  docs(adr): add ADR-0029 on 409 for state and 400 for what is sent

  BE-70 brings rejections of two kinds: some no equal request would ever
  pass (booking for today, or more than 365 days ahead) and some the same
  request passes once the system changes (a date held by another live
  reservation, an inactive package, the wait after unpaid reservations).
  David decided that the first kind answers 400 and the second 409, so
  the client knows whether to fix what it sends or to try again later.

  A package in the recycle bin answers 404, with the same body as an id
  that names no package, so no answer tells which ids existed; 409 for
  it is recorded as the option David did not take.

  ADR-0029 complements ADR-0003 and is not retroactive: it rules the
  routes born from BE-70 and every new rejection, and lists, measured
  with grep, the earlier answers it would classify otherwise (the
  package rules of ADR-0027, recovering a package out of the recycle
  bin, the duplicates of backlog BE-23). 429 is recorded as the option
  not taken for the wait, quoting RFC 6585 as read.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — ADR-0028 y ADR-0030, y la línea de estado de ADR-0002
- **Archivos (3):** `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md` (nuevo),
  `docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md` (nuevo), `docs/adr/0002-modelo-de-reservas.md`.
- **Cambios exactos:** Anexo B; `<fecha>` (una vez en cada archivo) por la fecha de aprobación. En ADR-0002 solo cambia
  la línea de estado (precedente: ADR-0026 respecto de ADR-0027).
- **Tests (RED primero):** no aplica. Comprobación: `scripts/check.py --no-tests` en verde;
  `grep -c "<fecha>" docs/adr/0028-*.md docs/adr/0030-*.md docs/adr/0002-*.md` → `0`, `0`, `0`; `git diff --stat`
  de ADR-0002: 3 líneas añadidas y 1 quitada.
- **Criterio de aceptación:** los tres archivos son los del Anexo B con la fecha.
- **Fuera de alcance:** el addendum de ADR-0002 (no cambia), AGENTS.md (R1), CONTEXT, PLAN y backlog.
- **Commit:**
  ```
  docs(adr): add ADR-0028 on who books and ADR-0030 on who commits

  ADR-0028 records what David decided for BE-70: only a tourist account
  books (it narrows "made by a user" of ADR-0002, so it supersedes that
  point), from tomorrow in Colombia to the offer horizon, with one unpaid
  reservation per tourist kept by a partial unique index and a wait for
  whoever let several expire. A reservation is live while confirmed or
  pending within its payment window; every booking expires the ended
  ones of the whole platform in its own transaction, and the author of
  those audit rows is "system", the first one that is not a person. It
  also declares the risk of booking with an unverified email.

  ADR-0030 is the unit of work of backlog A3 for new code: repositories
  born from now on add and flush, and the service that writes commits,
  so expiring, inserting and auditing are stored together or not at
  all. The six existing commit() calls stay, as David decided.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — Los tres campos de `Settings` de las reservas
- **Archivos (4):** `app/core/config.py`, `.env.example`, `conftest.py` (raíz), `tests/test_config.py`.
- **Cambios exactos:** Anexo C. `reservation_payment_minutes` (30), `unpaid_reservations_limit` (3) y
  `unpaid_reservations_window_hours` (24), los tres `Field(…, gt=0)`; sus líneas en `.env.example` y sus valores en
  `TEST_ENVIRONMENT` (ADR-0013, punto 6).
- **Tests (RED primero):** `OPTIONAL_DEFAULTS` gana los tres; 3 casos de lectura y 6 de "cero o negativo detiene el
  arranque nombrando el campo" (`greater_than`). Esperado: `10 failed, 991 passed`.
- **Criterio de aceptación:** compuerta en 0 con `1001 passed`, 98,89 % (≥ línea base), mypy 77; MC1 y MC2 muertos.
- **Fuera de alcance:** quién los lee (I, J).
- **Commit:**
  ```
  feat(config): add the payment window and the wait after unpaid reservations

  A pending reservation waits RESERVATION_PAYMENT_MINUTES for its
  payment (30 by default), and a tourist who let
  UNPAID_RESERVATIONS_LIMIT reservations expire unpaid within the last
  UNPAID_RESERVATIONS_WINDOW_HOURS hours (3 and 24) waits before booking
  again (decisions A7 and B3 of the BE-70 addendum). The window is a
  setting so manual tests and demos need not wait half an hour.

  All three refuse zero and negatives at startup: a zero window would
  give birth to expired reservations. Each has its line in .env.example
  and its value in the suite's environment (ADR-0013, point 6). Nothing
  reads them yet.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — Una reserva sin pagar por turista: índice, relación y migración
- **Antes de empezar:** el paso P0 de David está en la bitácora y coincide con lo esperado.
- **Archivos (4):** `app/models/reservation.py`, `alembic/versions/b70a4c1e2d93_reservations_one_pending_per_user.py`
  (nuevo), `tests/test_models_schema.py`, `tests/test_reservations_schema.py`.
- **Cambios exactos:** Anexo D. Índice `uq_reservation_one_pending_per_user` (`user_id`, `unique`, `WHERE status =
  'pending'` en los dos dialectos); relación `user: Mapped[User] = relationship()` (sin `back_populates`, sin
  cascada propia: P5); la migración crea y borra solo el índice.
- **Tests (RED primero):** el índice compilado en los dos dialectos, los tres índices de la tabla, la relación;
  segunda `pending` del mismo turista rechazada y una `pending` con cualquier número de otras; la migración en un
  SQLite propio (sube, rechaza, baja y deja los otros dos índices) y su SQL de PostgreSQL. Los dos tests que
  guardaban varias `pending` de un usuario pasan a usuarios distintos (Análisis, punto 5). Esperado:
  `6 failed, 1002 passed, 2 errors` (los 2 errores: la migración aún no existe).
- **Criterio de aceptación:** compuerta en 0 con `1010 passed`, 98,89 %, mypy 77; paridad en SQLite (`alembic check`
  → `No new upgrade operations detected.`); MD1–MD4 muertos.
- **Fuera de alcance:** quién escribe reservas (I); los otros índices y claves (BE-19).
- **Después del commit:** paso P1 de David.
- **Commit:**
  ```
  feat(reservations): let a tourist hold one pending reservation at a time

  David decided that a tourist has at most one unpaid reservation in the
  whole platform (decision A6 of the BE-70 addendum): whoever opens five
  and pays one takes the dates from others during the payment window.
  The database keeps it, as it keeps one live reservation per date
  (ADR-0002, ADR-0028).

  - app/models/reservation.py: partial unique index
    uq_reservation_one_pending_per_user on user_id where status is
    pending, with the same WHERE on PostgreSQL and SQLite (BE-31), and
    the user relationship, read to show the tourist's cedula.
  - alembic: b70a4c1e2d93 creates and drops only that index.
  - tests: the frozen schema, the index on the suite's database, the
    migration on a SQLite of its own and its PostgreSQL SQL; two tests
    that stored several pending reservations of one user now use one
    user each, so they still test the index of the date.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — Las reglas puras del día que se puede reservar
- **Archivos (2):** `app/services/availability_rules.py`, `tests/test_availability_rules.py`.
- **Cambios exactos:** Anexo E. `offers_day(mode, windows, day)` (un paquete mal formado no ofrece ningún día) y
  `check_reservation_day(day, today, min_lead_days)` (`BusinessRuleViolationError`: antes de la antelación o después
  de `OFFER_HORIZON_DAYS`; ningún 365 nuevo, B2).
- **Tests (RED primero):** 14 casos unitarios (los dos extremos de una franja, el hueco, los dos mal formados;
  mañana y el horizonte entran; hoy, ayer y el horizonte + 1 no; la antelación es la del paquete). Esperado: `1 error
  during collection` (`ImportError`); con `--continue-on-collection-errors`: `988 passed, 40 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1024 passed`, 98,90 %, mypy 77; ME1–ME5 muertos.
- **Fuera de alcance:** usarlas (I, K); mover el reloj (P8).
- **Commit:**
  ```
  feat(services): add the rules of the day a reservation may take

  ADR-0002 says when a package is available on a date; two of its
  conditions are pure and join the availability rules of ADR-0027:

  - offers_day: a package in always offers every day, one in
    date_ranges the days of its windows, and a malformed one none
    (addendum 3 of BE-73: such a package is not bookable);
  - check_reservation_day: the day comes after today plus the package's
    lead time and no later than today plus OFFER_HORIZON_DAYS, the same
    edge as ADR-0027 (decision B2), with today in Colombia.

  The calendar of backlog BE-17 can reuse both. Nothing calls them yet.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase F — Cuatro excepciones de dominio → 409
- **Archivos (3):** `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`.
- **Cambios exactos:** Anexo F. `PackageNotBookableError`, `DateAlreadyReservedError`,
  `PendingReservationExistsError`, `UnpaidReservationsCooldownError`, las cuatro registradas en
  `_DOMAIN_ERROR_STATUS` → 409 en el mismo commit (ADR-0003, ADR-0029). Un paquete en la papelera no lanza
  `PackageNotBookableError` sino `NotFoundError` (P3 b): lo dice su docstring.
- **Tests (RED primero):** cuatro filas más en la tabla del handler. Esperado: `1 error during collection`; con
  `--continue-on-collection-errors`: `1011 passed, 40 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1028 passed`, 98,91 %, mypy 77; MF1 y MF2 muertos.
- **Fuera de alcance:** quién las lanza (I).
- **Commit:**
  ```
  feat(reservations): add the domain errors of a refused reservation

  Four rejections of BE-70 depend on the state of the system, not on what
  was sent, so they answer 409 (ADR-0029): the package cannot be booked
  on that date, another live reservation holds the date, the tourist
  already holds an unpaid reservation, and the wait after letting
  reservations expire unpaid. Each is registered in _DOMAIN_ERROR_STATUS
  in this commit, so none degrades to 500 (ADR-0003).

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase G — Unidad de trabajo y auditoría que se confirma con lo demás
- **Archivos (5):** `app/repositories/unit_of_work.py` (nuevo), `app/repositories/audit_repository.py`,
  `app/services/audit_service.py`, `app/models/audit.py`, `tests/test_unit_of_work.py` (nuevo).
- **Cambios exactos:** Anexo G. `UnitOfWork.commit()`/`rollback()`; `AuditRepository.add_audit_log` (sin
  `commit()`); `AuditService.stage_transaction` y `SYSTEM_ACTOR = "system"` (B4); el comentario de `performed_by`
  (B4: ya no dice "administrator"). `log_transaction` y `create_audit_log` no cambian (B1).
- **Tests (RED primero):** 4: lo preparado se guarda con el `commit()`; tras un `rollback()` ni un `commit()` lo
  guarda; `log_transaction` sigue confirmando solo; `system` no puede ser una cédula. Esperado: `1 error during
  collection`; con `--continue-on-collection-errors`: `1028 passed, 40 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1032 passed`, 98,92 %, mypy 79; MG1–MG3 muertos;
  `grep -rn "\.commit(" app/repositories | wc -l` → `7` (los seis de siempre y el de la unidad de trabajo).
- **Fuera de alcance:** los seis `commit()` existentes (B1); `get_db`.
- **Commit:**
  ```
  feat(audit): store an audit row with the writes it describes

  Every audit row is committed on its own today, so a create and its
  row are two transactions (backlog A3). New code needs them together:
  a reservation, the reservations it expires and their rows are stored
  as one or not at all (ADR-0030, decision B1).

  - app/repositories/unit_of_work.py: commit and rollback of the
    request's session, for the service that writes.
  - audit_repository.py, audit_service.py: add_audit_log and
    stage_transaction add the row without committing; log_transaction
    keeps its own commit for the code that predates ADR-0030.
  - SYSTEM_ACTOR, "system": the author of a row no person caused, which
    no cedula can be (ADR-0028, decision B4); the comment of
    performed_by no longer says it is an administrator's cedula.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase H — El repositorio de reservas, sin `commit()`
- **Archivos (2):** `app/repositories/reservation_repository.py` (nuevo), `tests/test_reservation_repository.py`
  (nuevo).
- **Cambios exactos:** Anexo H. `_holds_its_date(now)` (la definición única de viva, ADR-0028 punto 7); `add`
  (`flush`), `expire_overdue` (`UPDATE … RETURNING`, de toda la plataforma), `has_unpaid`, `holds_date`,
  `count_expired_unpaid` y `live_from` (con `selectinload` del turista).
- **Tests (RED primero):** 16 sobre la base de la suite: que no confirma (un `rollback()` lo deshace), que el índice
  rechaza en `add`, los bordes de `expires_at` igual a ahora y de la ventana, qué estados cuentan y la carga del
  turista sin consulta perezosa. Esperado: `1 error during collection`; con `--continue-on-collection-errors`:
  `1032 passed, 40 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1048 passed`, 98,95 %, mypy 81; MH1–MH8 muertos.
- **Fuera de alcance:** las reglas (I).
- **Commit:**
  ```
  feat(reservations): add the reservation repository, without commit

  The first repository born under ADR-0030: it adds and flushes, and the
  service commits. It holds the one definition of a live reservation
  (confirmed, or pending within its payment window), so a pending one
  whose window ended holds nothing whether or not anybody marked it
  expired yet (ADR-0028).

  - expire_overdue marks expired every ended pending reservation of the
    platform with one UPDATE ... RETURNING, so on PostgreSQL two
    concurrent bookings do not expire the same row twice;
  - has_unpaid, holds_date and count_expired_unpaid read by time, and
    live_from loads each reservation's tourist for the cedula.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase I — El servicio: vencer, insertar y auditar en una transacción
- **Archivos (3):** `app/schemas/reservation.py` (nuevo), `app/services/reservation_service.py` (nuevo),
  `tests/test_reservation_service.py` (nuevo).
- **Cambios exactos:** Anexo I. `ReservationCreate` (`service_id > 0`, `reservation_date`) y `ReservationResponse`
  (P5). `ReservationService.create_reservation` en el orden de P4, con la transacción de P2 y la traducción de la
  colisión. El paquete se busca con el alcance por defecto del repositorio, sin `include_deleted=True`: uno en la
  papelera es `NotFoundError`, con el texto del que no existe (P3 b).
- **Tests (RED primero):** 29 sobre la base de la suite, sin dobles: el alta y sus filas de auditoría exactas; el plazo
  de `Settings`; el precio congelado; hoy en Colombia a las 23:30; 8 rechazos previos que no escriben nada (tampoco
  vencen; la papelera, `NotFoundError`); el paquete inexistente; los dos extremos de una franja; la reserva sin
  pagar del turista; P4 (la del
  turista responde antes que la fecha de otro); su `pending` vencida se vence y lo libera; la espera (5 casos, con los
  dos campos de `Settings`) y una `pending` vencida sin marcar que cuenta; la fecha de otro (viva y confirmada); el caso
  de las 10:30 (P1); B1 (con `audit_logs` borrada, ni la reserva ni el vencimiento quedan; dos casos); un rechazo que
  no es de ningún índice (disparador) se re-lanza sin dejar nada. Esperado: `1 error during collection`; con
  `--continue-on-collection-errors`: `1048 passed, 40 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1077 passed`, 99,00 %, mypy 84; MI1–MI18 muertos.
- **Fuera de alcance:** la ruta (J); el recorte (K).
- **Commit:**
  ```
  feat(reservations): book a package for a tourist in one transaction

  ReservationService.create_reservation checks, in this order, that the
  package exists and is out of the recycle bin (404: one in the bin gets
  the answer of an id that names none, BE-13), that the date is past its
  lead time and within the offer horizon in Colombia (400), that the
  package is active and offers the date (409, BE-13), and the wait after
  unpaid reservations (409). Then, in one transaction (ADR-0030), it
  expires every ended pending reservation of the platform with a
  "system" audit row each, inserts the reservation with the package's
  price and party size and the configured payment window, and audits it
  as stored, by the tourist.

  The two partial unique indexes decide the last two rules. When one
  refuses the insert, everything rolls back and the service asks the
  database which rule it was, the tourist's own first, without reading
  the error text (SQLite names the columns, PostgreSQL the index).

  - app/schemas/reservation.py: the booking body and the answer, with the
    tourist's cedula and never the id.
  - tests: the rules on the suite's database, with no double: the audit
    table dropped proves the writes go together (decision B1), and a
    SQLite trigger stands for a refusal no index explains.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase J — `POST /reservas/`, solo para turistas
- **Archivos (5):** `app/api/routers/reservation.py` (nuevo), `app/api/dependencies.py`, `app/main.py`,
  `tests/test_route_guards.py`, `tests/test_reservations.py` (nuevo).
- **Cambios exactos:** Anexo J. `get_current_tourist_user` y `TouristDep` (403 a admin y superadmin, antes de validar
  el cuerpo); `get_reservation_service` (una sesión para todo, `Settings` inyectados); el router; `include_router`
  con el prefijo `/reservas`; `field_dict` gana `service_id` y `reservation_date`.
- **Tests (RED primero):** inventario (`"tourist"`, `TOURIST_ROUTES`, `_TOURIST_PAST_TOURIST_GUARD`, admin y
  superadmin → 403, turista → 422 con cuerpo vacío); HTTP: el 201 exacto y su fila, el plazo desde `Settings`
  sobrescritos, turista verificado y sin verificar (B6), 11 rechazos con su código, solo `detail` y sin la cédula, el
  correo ni el nombre de otro turista (B5); un id en la papelera recibe el código y el cuerpo de uno que no existe, y
  el mismo turista reserva después un paquete fuera de ella (P3); 4 casos 422 y el OpenAPI. Esperado: `25 failed,
  1078 passed`: sin la ruta pasan los dos casos que esperan 404 (`[unknown-package]` e `[in-the-recycle-bin]`), que
  reciben el 404 de una ruta que no existe; el test de la papelera no, porque su tercera petición espera 201.
- **Criterio de aceptación:** compuerta en 0 con `1103 passed`, 99,01 %, mypy 86, `45 warnings` (los 5 nuevos son el
  `StarletteDeprecationWarning` de los 422, `(backlog S5)`); MJ1–MJ3 y MJ6 muertos; MJ5 vivo y declarado.
- **Fuera de alcance:** el recorte (K); los README (L).
- **Después del commit:** paso P2 de David.
- **Commit:**
  ```
  feat(reservations): add POST /reservas/ for tourist accounts only

  A tourist books a package on a date and gets the pending reservation,
  with the cedula of whoever booked and the instant its payment window
  ends; no text names the window's length, which is a setting (decision
  B3).

  - app/api/dependencies.py: get_current_tourist_user and TouristDep, a
    role-only rule in a guard (ADR-0012): an admin or a superadmin gets
    403 before the body is validated (ADR-0028). An active tourist books
    whether or not the email was verified (decision B6).
    get_reservation_service gives one session to the repositories and
    the unit of work.
  - app/main.py: the router under /reservas, and the Spanish names of
    the two new fields for the 422 messages.
  - tests: the route inventory knows the tourist guard; every rejection
    answers its ADR-0029 code with only a detail, and none shows the
    data of another tourist (decision B5); an id in the recycle bin gets
    the code and the body of an id that names no package.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase K — `PUT /servicios/{id}` dice qué reservas vivas quedaron fuera
- **Archivos (5):** `app/schemas/service.py`, `app/services/reservation_service.py`, `app/api/routers/service.py`,
  `tests/test_package_availability.py`, `tests/test_services.py`.
- **Cambios exactos:** Anexo K. `ReservationLeftOutside` y `ServiceUpdateResponse(ServiceDetailResponse)` con
  `reservations_left_outside`; `ReservationService.reservations_left_outside(package)` (vivas por tiempo, desde hoy en
  Colombia, que el paquete no ofrece; no escribe); `modificar_paquete` la llama después de la edición y arma la
  respuesta (ADR-0024).
- **Tests (RED primero):** el test de `:395-427` se reescribe (A10) y se añaden 8: confirmada listada y por fecha, hoy
  cuenta, 5 que no se listan (vencida sin marcar, `expired`, `cancelled`, antes de hoy, de otro paquete), una edición
  que no toca franjas también lista y pasar a `always` no deja ninguna; `tests/test_services.py:1367` compara con
  `UPDATE_RESPONSE_KEYS`. Esperado: `10 failed, 1101 passed`.
- **Criterio de aceptación:** compuerta en 0 con `1111 passed`, 99,02 %, mypy 86; MK1 y MK2 muertos.
- **Fuera de alcance:** `desactivar` y la papelera (B7); qué hace ASOPRADO con esas reservas (BE-71).
- **Después del commit:** paso P3 de David.
- **Commit:**
  ```
  feat(services): tell which live reservations a package edit left outside

  The answer of PUT /servicios/{id} was provisional since BE-73: a
  shortened window left reservations on dates the package no longer
  offers, and nobody was told. It now carries reservations_left_outside:
  the live reservations of the package, from today in Colombia on, on
  dates it does not offer, by date, with id, cedula, date and status. It
  touches none and writes nothing; what ASOPRADO does with them is
  backlog BE-71.

  It is the state after the edit, not what this request changed, so a
  reservation left outside earlier shows again. A pending reservation
  whose window ended is not live and is not listed. The key is added to
  the answer and none is removed, so no client that ignores unknown keys
  breaks.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase L — Los README muestran cómo se reserva
- **Archivos (2):** `README.md`, `README.es.md`.
- **Cambios exactos:** Anexo L: la ruta, su cuerpo de ejemplo y un párrafo con sus reglas (la papelera, 404) y la
  clave nueva del `PUT`.
- **Tests (RED primero):** no aplica. Comprobación: `grep -c "/reservas/" README.md README.es.md` → `2` y `2`.
- **Criterio de aceptación:** compuerta en 0 con `1111 passed` (sin cambios).
- **Fuera de alcance:** las notas de versión (PR `chore(release)`, ADR-0025).
- **Commit:**
  ```
  docs(readme): show how a tourist books a package

  POST /reservas/ is new in BE-70. Both READMEs list it with an example
  body and say what it answers: the pending reservation and the instant
  its payment window ends, 400 for a date out of range, 404 for a
  package in the recycle bin as for one that does not exist, 409 for
  what depends on the state (ADR-0029), and the new key of PUT
  /servicios/{id}.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David contra PostgreSQL (`cmd`; aviso D1 de la adenda)

Desde `C:\projects\ecotur-asoprado`, con el contenedor `ecotur_postgres` (PostgreSQL 16, puerto **5432**; en este
Windows un PostgreSQL instalado escucha en el 5433) y el `.env` apuntando a él. **Medido por este plan:** las salidas
de `alembic` (en SQLite) y el comportamiento de la API (en la suite). **De memoria, sin medir:** las salidas de
`docker`, `psql` (macro `Q`), `netstat` y `timeout`, y que `start /b` lance las dos peticiones a la vez; los bloques
de `set`, `set /p` y `curl` repiten los que el plan de BE-73 midió en `cmd`, con otra ruta y otro cuerpo, sin correr
en ninguna de las dos sesiones del plan (tampoco las correcciones de E1 a P2.1, P2.5 y P2.6). Cada salida, literal,
a la bitácora y al handoff de la fase, salvo la del login y los tokens (P2.1). Si una no coincide, se detiene y se
avisa.
Ningún paso borra datos: lo que se crea queda como prueba.

La macro de `psql` (la usó David el 7 dic) y la comprobación de la base, en la ventana 1:

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

```cmd
set C=from app.core.config import get_database_settings as s
set C=%C%; from sqlalchemy.engine import make_url as m
set C=%C%; u = m(s().database_url)
set C=%C%; print(u.host, u.port, u.database)
venv\Scripts\python.exe -c "%C%"
```

Esperado: `localhost 5432 ecotur_db` (o `127.0.0.1`), sin la contraseña. **Si dice `5433` u otra base, se detiene.**

**P0 — antes de la fase D:**

```cmd
venv\Scripts\python.exe -m alembic current
```

Esperado: `b19c3f5a7b32 (head)`.

```cmd
Q "SELECT user_id, count(*) FROM reservations WHERE status = 'pending' GROUP BY user_id HAVING count(*) > 1;"
```

Esperado (de memoria): `(0 rows)`. **Si sale alguna fila, se detiene:** el índice de la fase D no se podría crear.

**P1 — después del commit de D:**

```cmd
venv\Scripts\python.exe -m alembic upgrade head
```

Esperado (medido en SQLite): una línea `Running upgrade b19c3f5a7b32 -> b70a4c1e2d93, reservations: one unpaid
reservation per tourist (BE-70)`.

```cmd
venv\Scripts\python.exe -m alembic current
venv\Scripts\python.exe -m alembic check
```

Esperado: `b70a4c1e2d93 (head)` y `No new upgrade operations detected.`

```cmd
Q "SELECT indexdef FROM pg_indexes WHERE indexname = 'uq_reservation_one_pending_per_user';"
```

Esperado (de memoria; PostgreSQL reescribe la condición): `CREATE UNIQUE INDEX uq_reservation_one_pending_per_user ON
public.reservations USING btree (user_id) WHERE (status = 'pending'::reservation_status)`.

**P2 — después del commit de J: una reserva en PostgreSQL, el índice por turista, la fecha tomada, el vencimiento con
su fila de `system` y dos peticiones a la vez.**

Antes, David cambia **él mismo** tres líneas de su `.env` (ningún agente lo lee) y las devuelve a su valor al terminar
(aviso D7: sin pagos toda reserva vence, y la cuarta en 24 h chocaría con la espera):

```
RESERVATION_PAYMENT_MINUTES=1
UNPAID_RESERVATIONS_LIMIT=20
UNPAID_RESERVATIONS_WINDOW_HOURS=24
```

Hacen falta una cuenta de admin y dos de turista activas (T1 y T2); si no las hay, se crean desde `/docs`. El puerto
8000 lo reserva `docker-compose.yml`; se usa el 8001:

```cmd
netstat -ano | findstr :8001
```

Esperado (de memoria): ninguna línea. Ventana 2 (abierta hasta el final de P3):

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

Esperado: `Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)`.

P2.1 — Entrar como admin (la clave se escribe en la pregunta y no queda en el historial; si lleva `"` o `%`, se entra
desde `/docs`):

Cada `set /p` va solo en su bloque: pegadas juntas, la segunda línea responde a la primera.

```cmd
set /p CORREO=Correo del admin: 
```

```cmd
set /p CLAVE=Su clave: 
```

```cmd
set J={\"email\": \"%CORREO%\", \"password\": \"%CLAVE%\"}
curl -s http://127.0.0.1:8001/usuarios/login -H "Content-Type: application/json" -d "%J%"
set CLAVE=
```

Esperado: `{"access_token":"eyJ…","token_type":"bearer"}`. Se copia el valor, sin comillas: `set ADMIN=pegue-aqui`.
Igual para T1 (`set T1=…`) y para T2 (`set T2=…`), cada uno con su correo y su clave, y `set CLAVE=` después de cada
uno. **La salida del login y el `set` del token no se capturan ni se pegan en ninguna parte** (ni bitácora ni
handoff). Después de los tres tokens, `cls`.

P2.2 — Un paquete en `always`, activo:

```cmd
set J={\"name\": \"Prueba De Reservas En Postgresql\",
set J=%J% \"base_price\": 50000, \"party_size\": 2,
set J=%J% \"is_available\": true, \"availability_mode\": \"always\"}
curl -s -i http://127.0.0.1:8001/servicios/ ^
 -H "Authorization: Bearer %ADMIN%" ^
 -H "Content-Type: application/json" -d "%J%"
```

Esperado: `HTTP/1.1 201 Created` y `"id":` con el número que se anota: `set ID=pegue-aqui`.

P2.3 — T1 reserva el 10 feb 2027 (vale hasta el 9 feb 2027; después, cámbiese el año):

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-02-10\"}
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T1%" ^
 -H "Content-Type: application/json" -d "%J%"
```

Esperado: `HTTP/1.1 201 Created`, `"status":"pending"`, `"cedula":` la de T1 y `"expires_at":` un minuto después de
ahora, en UTC (termina en `Z`). Se anota el `"id"`: `set R1=pegue-aqui`.

P2.4 — Lo que rechaza ahora mismo (dentro del minuto): T1 otra fecha → su reserva sin pagar; T2 la misma fecha → la
fecha tomada:

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-02-11\"}
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T1%" ^
 -H "Content-Type: application/json" -d "%J%"
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-02-10\"}
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T2%" ^
 -H "Content-Type: application/json" -d "%J%"
```

Esperado: dos `HTTP/1.1 409 Conflict` con `{"detail":"…"}`; ninguno con la cédula ni el nombre de T1 en el segundo.

P2.5 — Pasado el minuto, T2 toma la fecha; la de T1 vence con fila de `system`. `timeout` va solo en su bloque y con
`/nobreak`: pegado con las líneas que le siguen, la primera tecla lo interrumpe y la petición saldría antes del minuto.

```cmd
timeout /t 65 /nobreak
```

```cmd
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T2%" ^
 -H "Content-Type: application/json" -d "%J%"
Q "SELECT id, status, expires_at < now() AS paso FROM reservations WHERE service_id = %ID% ORDER BY id;"
Q "SELECT entity_id, action, performed_by, changes FROM audit_logs WHERE entity_name = 'Reservation' ORDER BY id;"
```

Esperado: `HTTP/1.1 201 Created`; en `reservations` (de memoria), la de `R1` con `expired | t` y la nueva con
`pending | f`; en `audit_logs`, `CREATE` de `R1` con la cédula de T1, `UPDATE` de `R1` con `system` y
`{"status": {"new": "expired", "old": "pending"}}`, y `CREATE` de la nueva con la cédula de T2. Es la comparación de
horas en SQL de A15: el `UPDATE … WHERE expires_at <= now` de PostgreSQL vio vencida la de T1.

P2.6 — Dos peticiones a la vez por la misma fecha (A15). Pasado otro minuto, para que no quede ninguna viva:

```cmd
timeout /t 65 /nobreak
```

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-02-12\"}
start "" /b cmd /c curl -s -i http://127.0.0.1:8001/reservas/ -H "Authorization: Bearer %T1%" -H "Content-Type: application/json" -d "%J%" ^> %TEMP%\be70-t1.txt
start "" /b cmd /c curl -s -i http://127.0.0.1:8001/reservas/ -H "Authorization: Bearer %T2%" -H "Content-Type: application/json" -d "%J%" ^> %TEMP%\be70-t2.txt
```

Tras unos segundos:

```cmd
findstr /b "HTTP" %TEMP%\be70-t1.txt %TEMP%\be70-t2.txt
```

Esperado (de memoria; nada garantiza que las dos lleguen a la vez): un `201 Created` y un `409 Conflict`, en
cualquier orden, y nunca dos 201 ni un 500. Se repite dos veces con `2027-02-13` y `2027-02-14` (esperando el minuto
entre medias, con el mismo `timeout /t 65 /nobreak` en su bloque). Si sale un 500, se detiene: es el camino de la
traducción en PostgreSQL.

Después de las tres repeticiones, una consulta de solo lectura: ninguna reserva tiene dos filas de vencimiento, que es
lo que el `UPDATE … RETURNING` promete con dos creaciones a la vez:

```cmd
Q "SELECT entity_id, count(*) FROM audit_logs WHERE entity_name = 'Reservation' AND action = 'UPDATE' GROUP BY entity_id HAVING count(*) > 1;"
```

Esperado (de memoria): `(0 rows)`. **Si sale alguna fila, se detiene.**

**P3 — después del commit de K: el recorte responde las reservas que deja fuera.** Con la ventana 2 abierta y
`RESERVATION_PAYMENT_MINUTES=10` en el `.env` (reiniciar uvicorn):

```cmd
set J={\"name\": \"Prueba Del Recorte En Postgresql\",
set J=%J% \"base_price\": 50000, \"party_size\": 2, \"is_available\": true,
set J=%J% \"availability_mode\": \"date_ranges\", \"availability_windows\":
set J=%J% [{\"start_date\": \"2027-03-01\", \"end_date\": \"2027-03-31\"}]}
curl -s -i http://127.0.0.1:8001/servicios/ ^
 -H "Authorization: Bearer %ADMIN%" ^
 -H "Content-Type: application/json" -d "%J%"
```

Se anota el id: `set ID2=pegue-aqui`. T1 reserva el 25 mar 2027 (si T1 tiene una viva, se usa T2):

```cmd
set J={\"service_id\": %ID2%, \"reservation_date\": \"2027-03-25\"}
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T1%" ^
 -H "Content-Type: application/json" -d "%J%"
set J={\"availability_windows\": [{\"start_date\": \"2027-03-01\", \"end_date\": \"2027-03-20\"}]}
curl -s -i -X PUT http://127.0.0.1:8001/servicios/%ID2% ^
 -H "Authorization: Bearer %ADMIN%" ^
 -H "Content-Type: application/json" -d "%J%"
Q "SELECT id, status, reservation_date FROM reservations WHERE service_id = %ID2%;"
```

Esperado: `201` de la reserva; `HTTP/1.1 200 OK` del `PUT` con `"reservations_left_outside":[{"id":` …,
`"cedula":` la de T1, `"reservation_date":"2027-03-25","status":"pending"}]`; y en la tabla la reserva sigue
`pending` (no se tocó). Después: `Ctrl+C` en la ventana 2 y las tres líneas del `.env` a su valor (30, 3 y 24).

## Verificación final

Desde la raíz del repo, en Git Bash, con todas las fases hechas. Los números cuentan también el texto que este plan
dicta (docstrings, comentarios, nombres de tests). Medidos en la copia final (y, donde se da "eran", en la limpia),
salvo el 23, de `git`.

```bash
# 1. Código de app/ que nombra las reservas → 217 líneas (eran 20)
grep -rniE "reserv" app --include=*.py | wc -l
# 2. Los seis archivos nuevos de código y migración → 6 (eran 0)
ls app/repositories/reservation_repository.py app/repositories/unit_of_work.py app/schemas/reservation.py app/services/reservation_service.py app/api/routers/reservation.py alembic/versions/b70a4c1e2d93_reservations_one_pending_per_user.py | wc -l
# 3. Quién construye una Reservation en app/ → 2 líneas: la clase y el servicio (era 1, la clase)
grep -rn "Reservation(" app --include=*.py
# 4. Routers incluidos → 4 (eran 3)
grep -c "include_router" app/main.py
# 5. Índices de reservas en el modelo y las migraciones → 16 líneas (eran 14); el del turista, 5
grep -rn "Index(\|create_index" app/models/reservation.py alembic/versions/ | wc -l; grep -rn "uq_reservation_one_pending_per_user" app alembic --include=*.py | wc -l
# 6. Guards y alias → 8 (eran 6: el de turista y TouristDep)
grep -c "^async def get_current\|Dep = Annotated" app/api/dependencies.py
# 7. El inventario conoce el tipo "tourist" → 5 líneas (eran 3)
grep -c "Literal\[\|_TOURIST_PAST" tests/test_route_guards.py
# 8. Relojes: datetime.now en app/ → 9, como antes (el código nuevo lee availability_rules.utc_now)
grep -rn "datetime.now" app --include=*.py | wc -l
# 9. Hoy en Colombia y la antelación → 16 líneas (eran 9; la columna min_lead_days ya se lee)
grep -rn "colombia_today\|COLOMBIA_TZ\|min_lead_days" app --include=*.py | wc -l
# 10. Excepciones de dominio y su registro → 14 y 14 (eran 10 y 10); 409 en main.py → 5 (era 1, el de IntegrityError)
grep -c "(DomainError):" app/core/exceptions.py; sed -n '/_DOMAIN_ERROR_STATUS: dict/,/^}/p' app/main.py | grep -c "Error:"; grep -c "HTTP_409_CONFLICT" app/main.py
# 11. Settings y .env.example → 13 líneas (eran 0)
grep -niE "reserv|pending|unpaid|expired" app/core/config.py .env.example | wc -l
# 12. ReservationStatus.expired en app/ → 2 líneas (era 0), las dos del repositorio: el UPDATE del barrido y el conteo de la espera
grep -rn "ReservationStatus.expired" app --include=*.py | wc -l
# 13. A3: commit() en repositorios → 7 (los seis de siempre y unit_of_work.py); en servicios → 1 (reservation_service.py, por la unidad de trabajo)
grep -rn "\.commit(" app/repositories --include=*.py | wc -l; grep -rn "\.commit(" app/services --include=*.py | wc -l
# 14. rollback → 3 líneas (eran 0): la definición, su cuerpo y la llamada del servicio
grep -rn "rollback(\|begin()\|begin_nested" app --include=*.py | wc -l
# 15. BE-70 en app, tests y alembic → 25 (eran 2, los provisionales de BE-73)
grep -rn "BE-70" app tests alembic --include=*.py | wc -l
# 16. Ningún texto dice la duración del plazo (B3) → 0
grep -rniE "30 minutos|30 minutes|treinta" app --include=*.py | wc -l
# 17. Ningún 365 nuevo (B2) → 2, los de antes
grep -rn "365" app --include=*.py | wc -l
# 18. El autor "system" (B4) → 2 líneas y 3 archivos con SYSTEM_ACTOR; el comentario del administrador → 0 (era 1)
grep -rn '"system"' app --include=*.py | wc -l; grep -rln "SYSTEM_ACTOR" app --include=*.py | wc -l; grep -c "administrator who triggered" app/models/audit.py
# 19. Migraciones → 13 (eran 12) y una sola cabeza, `b70a4c1e2d93 (head)` (medido en la copia con DATABASE_URL de SQLite; en el repo lo da el .env)
ls alembic/versions/*.py | wc -l; ./venv/Scripts/python.exe -m alembic heads
# 20. Rechazos 400 de regla (ADR-0029, punto 5) → 9 (eran 7; los dos nuevos, la antelación y el horizonte)
grep -rn "raise BusinessRuleViolationError" app --include=*.py | wc -l
# 21. Los tres ADR nuevos → 3; ningún <fecha> sin sustituir → 0 en los cuatro (en las copias medidas, 1 en cada uno: la fecha la pone la fase)
ls docs/adr/0028-* docs/adr/0029-* docs/adr/0030-* | wc -l; grep -c "<fecha>" docs/adr/0002-*.md docs/adr/0028-*.md docs/adr/0029-*.md docs/adr/0030-*.md
# 22. Los README → 2 y 2
grep -c "/reservas/" README.md README.es.md
# 23. Alcance → 37 archivos: app 16, tests 12, alembic 1, docs/adr 4, README 2, conftest.py 1, .env.example 1 (medido con diff -rq entre la copia limpia y la final)
git diff --name-only 3ded87a..HEAD -- app tests alembic docs/adr README.md README.es.md conftest.py .env.example | wc -l
# 24. Compuerta → exit 0; 1111 passed; cobertura ≥ 98,89 % (medido 99,02 %); 91 files; mypy 0 en 86; 4 kept
./venv/Scripts/python.exe scripts/check.py
# 25. P3 (b): el servicio de reservas busca el paquete sin la papelera → 0 (el archivo no existía)
grep -c "include_deleted" app/services/reservation_service.py
```

## Residuales

- **R1 — AGENTS.md §3** (aviso D8: la viñeta la commitea David después de la última auditoría). Sugerencia de dos
  cambios: en "Inventario de rutas", añadir "Una ruta de turista (`TouristDep`) entra en `TOURIST_ROUTES` (admin y
  superadmin → 403) y anota su código en `_TOURIST_PAST_TOURIST_GUARD`."; y una viñeta nueva: "**Reservas que crea un
  turista (ADR-0028, ADR-0029, ADR-0030):** solo una cuenta de turista reserva; una reserva viva es `confirmed`, o
  `pending` con `expires_at` posterior a ahora, y todo lector decide con esa definición
  (`app/repositories/reservation_repository.py`); cada creación vence antes, en su transacción, las `pending`
  caducadas de la plataforma, con autor `system`; un repositorio nuevo no hace `commit()`: el servicio cierra su
  transacción con `UnitOfWork`; un rechazo que depende del estado es 409, uno que depende de lo enviado, 400."
- **R2 — ADR-0027, punto 6, y ADR-0029 clasifican distinto** (ADR-0029, Consecuencias). Sugerencia: fila nueva en el
  backlog, junto a BE-23: "Alinear con ADR-0029 los rechazos de las rutas de paquetes que dependen del estado
  (`check_availability` en `POST`/`PUT`/`activar`, `recuperar` fuera de la papelera): 400 → 409, cambio de contrato".
- **R3 — El cliente** `(backlog FE-13)`: `POST /reservas/` y su cuerpo; distinguir 400/422 (corregir) de 409
  (esperar o elegir otra fecha); mostrar `expires_at` en hora local; el panel de auditoría muestra `system` donde
  espera una cédula; y el admin lee `reservations_left_outside` tras editar un paquete. Sugerencia: nota en FE-13 y
  en la fila del panel de auditoría.
- **R4 — Los lectores futuros deciden con la definición de "viva"** (BE-16 pagos, BE-17 disponibilidad, BE-71 y
  BE-72 cancelaciones, BE-75 métricas con pagos, BE-77 consulta completa de una reserva, métricas):
  `_holds_its_date` vive en el repositorio; un pago sobre una `pending` cuyo `expires_at` pasó tiene que rechazarse
  aunque la tabla diga `pending`, y la consulta de BE-77 tiene que decir "vencida" por la hora aunque la fila de
  `system` aún no exista. **Patrón de detección para sus verificaciones** (E1), con cada aparición justificada:
  `grep -rn "ReservationStatus.pending" app --include=*.py | grep -v app/repositories/reservation_repository.py`;
  medido en la copia final: 1 línea, `app/services/reservation_service.py:133` (el alta guarda la reserva `pending`).
  Sugerencia: nota en BE-16, BE-17, BE-71, BE-72, BE-75 y BE-77.
- **R5 — El texto de la espera no dice cuándo podrá reservar de nuevo** (no se calcula: haría falta la más antigua de
  las vencidas). Sugerencia: nota en FE-13; si el cliente lo pide, se añade sin cambiar el código de respuesta.
- **R6 — `AuditService.log_transaction` y `stage_transaction` construyen la fila igual** (siete líneas repetidas): se
  deja así para no tocar el camino que confirma solo (B1). Cuando A3 migre los repositorios, `log_transaction`
  desaparece. Sugerencia: nota en la fila A3.
- **R7 — Cierre del ítem** (CONTEXT, PLAN §2b, backlog: BE-70, BE-13 y A3 parcial —"código nuevo con UoW, hecho;
  repos existentes, abierto"—; la nota "provisional hasta BE-70" de BE-73): los escribe la sesión de cierre. La fila
  BE-13 dice "paquete inactivo o eliminado → 409": con E1 (P3 b) el inactivo responde 409 y el que está en la
  papelera 404, como uno que no existe; el cierre la corrige.
- **R8 — Los avisos de la suite pasan de 40 a 45:** el `StarletteDeprecationWarning` de
  `HTTP_422_UNPROCESSABLE_ENTITY` de los 5 casos 422 nuevos; ya es `(backlog S5)`.
- **R9 — Un turista no puede soltar su propia `pending`** hasta que vence (sin cancelación hasta BE-72). Sugerencia:
  nota en BE-72.
- **R10 — `_package` y `_seed` se repiten** en `tests/test_reservation_service.py` y `tests/test_reservations.py`
  (siembran por el ORM, como `_stored_package` en `tests/test_package_availability.py`). Si un tercer módulo los
  necesita (BE-71, BE-72), pasan a fábricas de `tests/conftest.py` (AGENTS §5). Sugerencia: nota en BE-72.
- **R11 — AGENTS §9 y ADR-0025 no dicen lo mismo del `!`** (E1, P6): `AGENTS.md:165-166` pide `!` o `BREAKING
  CHANGE` a "un commit que cambia un contrato (ruta, código, cuerpo, …)"; ADR-0025, punto 8, a lo que "rompe un
  contrato". La fase K añade una clave sin `!`, por lectura de David. Sugerencia: alinear la frase de AGENTS §9 con
  ADR-0025 ("cambia" → "rompe"); la edita David, porque AGENTS se revisa como código.
- **R12 — Si nadie crea una reserva, nadie escribe el vencimiento** (E1, P1 d): la tabla sigue diciendo `pending` y
  la fila de `system` no existe hasta la siguiente creación confirmada; la lectura sigue siendo correcta (ADR-0028,
  punto 7). Es la fila `(backlog BE-82)` (`Sale → B-FUTURO`, decisión de David del 11 dic): una tarea programada
  que ejecuta cada pocos minutos el mismo barrido (`expire_overdue`), con su ADR, porque ADR-0002 dice que no hay
  scheduler. La fila ya existe; ADR-0028 la nombra en su alternativa 4.

## Referencias

- SQLAlchemy · 2.0.48 · `update().returning()` en una sesión ORM, `relationship()` sin `back_populates`,
  `selectinload`, `Session.rollback()` expira lo cargado ·
  https://docs.sqlalchemy.org/en/20/orm/queryguide/dml.html ·
  https://docs.sqlalchemy.org/en/20/orm/session_basics.html (leída entera: ADR-0030)
- Pydantic · 2.12.5 · `AliasPath` con `from_attributes`, `ConfigDict(validate_by_name=True)` ·
  https://docs.pydantic.dev/2.12/concepts/alias/ · https://docs.pydantic.dev/2.12/api/config/
- FastAPI · 0.135.1 · dependencias con `yield` y `Depends(scope=…)` ·
  https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/ (leída entera: ADR-0030)
- Alembic · 1.18.4 · `op.create_index(…, postgresql_where=…, sqlite_where=…)`, modo `as_sql` ·
  https://alembic.sqlalchemy.org/en/latest/ops.html
- SQLite · 3.50.4 · `RAISE(ABORT, …)` en un disparador (lo usa un test) · https://www.sqlite.org/lang_createtrigger.html
- RFC 9110 (§15.5.1, §15.5.5, §15.5.10) y RFC 6585 (§4), leídos enteros: https://www.rfc-editor.org/rfc/rfc9110 ·
  https://www.rfc-editor.org/rfc/rfc6585 (ADR-0029)
- OWASP Logging Cheat Sheet, "Event attributes", leída entera:
  https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html (ADR-0028)
- **Context7 no conectó** (`CONNECT_TIMEOUT`): los enlaces de las librerías son de memoria; su comportamiento se midió
  en las copias (filas P2 y P5 de "Qué medí", y la suite).

## Anexos — parches exactos de cada fase

Generados con `git diff --no-index` entre las copias de dos fases seguidas (rutas relativas a la raíz del repo) y
comprobados con `git apply`, en orden, sobre una copia limpia de `1416a05` ("Qué medí"). Los textos de los ADR
(A y B) van dentro de su parche, con `<fecha>` por sustituir al ejecutar la fase.

### Anexo A — fase A (ADR-0029)

~~~~diff
diff --git a/docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md b/docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md
new file mode 100644
index 0000000..0d16765
--- /dev/null
+++ b/docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md
@@ -0,0 +1,100 @@
+# ADR-0029 — Un rechazo que depende del estado del sistema responde 409; uno que depende de lo enviado, 400
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-70)
+- **Propuesta:** Claude, `plan-redactor` (11 dic 2026), sobre la decisión B5 de David en la adenda de la verificación
+  de BE-70 (11 dic, 10:02 y 10:53) y las propuestas P3 y P9 del plan
+- **Ubicación en el repo:** `docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md`
+- **Complementa:** ADR-0003 (un rechazo es una excepción de dominio y su código vive solo en `_DOMAIN_ERROR_STATUS`).
+  No supersede ningún ADR.
+- **Origen:** backlog BE-70; `docs/deuda/BE-70/verificacion.md` (adenda: B5, C3 y C10); `docs/deuda/BE-70/plan.md`
+  (P3 y P9). Relación: ADR-0027 (su punto 6 clasifica de otro modo los rechazos de las rutas de paquetes; ver
+  Consecuencias), ADR-0012 (401 y 403 los decide el guard), ADR-0028 (las reglas de una reserva).
+
+## Contexto
+
+ADR-0003 dice cómo viaja un rechazo, no qué código le toca. Hasta BE-70 casi toda regla rota salía 400
+(`BusinessRuleViolationError`), dependiera de lo enviado o de lo guardado, y ADR-0027, punto 6, lo escribió así para
+las franjas de un paquete. Crear una reserva trae rechazos de dos clases. Unos no los pasaría nunca la misma
+petición: reservar para hoy, o a más de 365 días. Otros los pasaría la misma petición con otro estado del sistema: la
+fecha la tiene otra reserva y queda libre si vence; el paquete inactivo se puede activar; la espera termina sola. El
+cliente (FE-13) tiene que distinguirlos: en el primer caso corrige lo que envía; en el segundo, la misma petición
+puede valer más tarde.
+
+RFC 9110 define 409 como "the request could not be completed due to a conflict with the current state of the target
+resource", usado "in situations where the user might be able to resolve the conflict and resubmit the request"
+(§15.5.10), y 400 como "something that is perceived to be a client error" (§15.5.1).
+
+## Decisión
+
+1. **409 cuando el rechazo depende del estado del sistema y no de lo que se envía; 400 cuando lo que se envía viola
+   una regla, esté como esté el sistema.** Lo fija quien crea la excepción, al registrarla en
+   `_DOMAIN_ERROR_STATUS` (ADR-0003).
+2. **Rige para las rutas que nacen desde BE-70 y para todo rechazo nuevo de una ruta existente.** No es retroactivo:
+   ver el punto 5.
+3. **En `POST /reservas/`:**
+   - **409:** la fecha la tiene otra reserva viva (`DateAlreadyReservedError`); el paquete está inactivo, no
+     ofrece la fecha o está mal formado (`PackageNotBookableError`); el turista tiene una reserva sin
+     pagar (`PendingReservationExistsError`); el turista dejó vencer sin pagar las reservas que fija `Settings` en las
+     horas que fija `Settings` (`UnpaidReservationsCooldownError`).
+   - **400:** la fecha es hoy, pasada o posterior a hoy más 365 días (`BusinessRuleViolationError`). Un solo 400
+     para la fecha que no cumple la antelación (punto 6).
+   - **404:** el id no es de ningún paquete, o es de uno que está en la papelera: los dos reciben la misma
+     respuesta, código y cuerpo (`NotFoundError`), porque el repositorio deja fuera la papelera por defecto, y la
+     respuesta no deja ver qué ids existieron; un test lo comprueba. **401** sin token y **403** si quien llama
+     no es turista (el guard, ADR-0012). **422** si el cuerpo está mal formado (el DTO).
+4. **Ningún rechazo nombra a otra persona ni muestra datos de otra reserva.** El cuerpo es `{"detail": texto}`, y el
+   texto dice qué regla rompe la petición, no quién tiene la fecha. Un test por rechazo lo comprueba.
+5. **Lo que ya existe no cambia.** Respuestas anteriores a BE-70 que este criterio clasificaría distinto, medidas con
+   `grep -rn "raise BusinessRuleViolationError" app/` (7 líneas antes de BE-70, todas 400) y el registro de
+   `app/main.py`:
+   - dependen solo de lo enviado, y coinciden: las tres de más de 10 imágenes (`tourist_services_service.py`);
+   - dependen de lo guardado o de hoy, y serían 409: las tres de `check_availability` (el modo y las franjas que no
+     van juntos; un día fuera del rango), que responden en `POST /servicios/`, `PUT /servicios/{id}` y
+     `PATCH /servicios/{id}/activar` (ADR-0027, puntos 6 y 10), y `PATCH /servicios/{id}/recuperar` sobre un
+     paquete que no está en la papelera, que tampoco envía nada;
+   - los duplicados de correo y de cédula (`AlreadyExistsError` → 400): `(backlog BE-23)`.
+   Cambiar cualquiera es un cambio de contrato con su propio ítem.
+6. **Límite declarado: la antelación.** La regla lee `min_lead_days`, que es estado del paquete; con un paquete al
+   que alguien pusiera 3 por SQL, una fecha a dos días se rechazaría por lo guardado y no por lo enviado. Ninguna ruta
+   escribe esa columna y vale 1 en todos los paquetes (addendum de ADR-0002, punto 3), así que la fecha que no
+   cumple la antelación responde 400. Si una ruta llega a escribirla, este punto se revisa.
+
+## Consecuencias
+
+- **ADR-0027, punto 6, y este ADR clasifican distinto** lo que depende de hoy o de lo guardado en las rutas de
+  paquetes: allí 400, aquí sería 409. Este ADR no lo supersede: ADR-0027 sigue rigiendo esas rutas, y las dos
+  clasificaciones conviven hasta un ítem que las alinee (sugerido en el plan de BE-70, Residuales). Quien lea los
+  dos sabe cuál rige dónde: las rutas de paquetes, ADR-0027; las nacidas desde BE-70, este.
+- Cuatro excepciones de dominio nuevas, las cuatro → 409, registradas en el mismo commit que las crea.
+- El cliente distingue "corrige lo que envías" (400, 422) de "el estado no lo permite ahora" (409); el texto del
+  `detail` no hace falta para decidir.
+- Un test HTTP no puede distinguir dos 409 sin leer el texto (AGENTS §5): qué regla respondió lo comprueban los tests
+  del servicio, por el tipo de la excepción.
+
+## Alternativas consideradas
+
+1. **400 para todo, como ADR-0027, punto 6.** No elegida (David, B5): el cliente no podría saber si reintentar.
+2. **429 Too Many Requests para la espera.** RFC 6585, §4: "the user has sent too many requests in a given amount of
+   time ('rate limiting')", y la respuesta "MAY include a Retry-After header". La espera no cuenta peticiones sino
+   reservas que vencieron sin pagar: quien pide una sola vez y la recibe no envió demasiadas peticiones. No elegida:
+   depende del estado (sus reservas vencidas) y termina sola, que es 409.
+3. **Una lista cerrada de excepciones a la regla.** No elegida por David el 11 dic, al elegir P9 (a) del plan, la
+   propuesta de la otra sesión Mentor: el ADR rige desde BE-70 y trae la lista medida como dato, no como promesa.
+4. **Retroactivo: reclasificar ya las respuestas del punto 5.** No elegida: cambia el contrato de cuatro rutas de
+   paquetes que BE-70 no pide.
+5. **409 para un paquete en la papelera, como el inactivo** (`PackageNotBookableError`): la papelera se puede
+   deshacer (`recuperar`), así que sería estado. No elegida por David el 11 dic (P3 del plan), por tres razones:
+   `PUT`, `activar`, `desactivar` y `DELETE` ya responden 404 a un id en la papelera, y con 409 la ruta del turista
+   diría más de ese paquete que las del admin; el 409 pide código de más (`include_deleted=True`) solo para
+   distinguirlo, cuando el alcance por defecto del repositorio ya dice que un paquete en la papelera no se
+   encuentra; y 409 para la papelera con 404 para el que nunca existió deja ver qué ids existieron.
+6. **422 para una fecha fuera de rango.** No elegida: 422 queda para lo que el DTO rechaza por su forma (ADR-0027,
+   punto 6); una fecha bien escrita que no se puede reservar la juzga el servicio, que conoce hoy.
+
+## Evidencia
+
+- Medido en copias del repositorio (plan de BE-70, "Qué medí y qué no"): los códigos de cada rechazo, uno por test, y
+  que ningún cuerpo trae la cédula, el correo ni el nombre de otro turista; el `grep` del punto 5 antes y después de
+  BE-70 (7 y 9 líneas: las dos nuevas son la antelación y el horizonte, 400).
+- RFC 9110, §15.5.1, §15.5.5 y §15.5.10 (https://www.rfc-editor.org/rfc/rfc9110), y RFC 6585, §4
+  (https://www.rfc-editor.org/rfc/rfc6585), leídos enteros el 11 dic 2026.
~~~~

### Anexo B — fase B (ADR-0028, ADR-0030 y la línea de estado de ADR-0002)

~~~~diff
diff --git a/docs/adr/0002-modelo-de-reservas.md b/docs/adr/0002-modelo-de-reservas.md
index 19d7aea..b7579f4 100644
--- a/docs/adr/0002-modelo-de-reservas.md
+++ b/docs/adr/0002-modelo-de-reservas.md
@@ -1,6 +1,8 @@
 # ADR-0002 — Modelo de reservas del MVP: un paquete, una fecha, una reserva
 
-- **Estado:** aceptado (David, oct 23, validado verbalmente con la gerencia de ASOPRADO el 23 oct 2026)
+- **Estado:** aceptado (David, oct 23, validado verbalmente con la gerencia de ASOPRADO el 23 oct 2026). **Superado
+  parcialmente por ADR-0028** (<fecha>): una reserva la hace una cuenta de turista, no cualquier usuario; el resto
+  sigue vigente.
 - **Ubicación en el repo:** `docs/adr/0002-modelo-de-reservas.md`
 
 ## Decisión (resumen)
diff --git a/docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md b/docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md
new file mode 100644
index 0000000..8233151
--- /dev/null
+++ b/docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md
@@ -0,0 +1,133 @@
+# ADR-0028 — Solo una cuenta de turista reserva, con una reserva sin pagar a la vez, y la reserva que vence la da por vencida el sistema
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-70)
+- **Propuesta:** Claude, `plan-redactor` (11 dic 2026), sobre las decisiones de David en la fila BE-70 del backlog
+  (30 nov a 10 dic) y en la adenda de la verificación (11 dic, 10:02 y 10:53), y las propuestas P1 a P8 del plan
+- **Ubicación en el repo:** `docs/adr/0028-solo-un-turista-reserva-y-el-sistema-vence-las-reservas-sin-pagar.md`
+- **Supersede parcialmente:** ADR-0002, en "hecha por un usuario" (su "Decisión (resumen)"): una reserva la hace una
+  cuenta de turista. El resto de ADR-0002 y su addendum siguen vigentes; el punto 8 de abajo dice cómo se cumple aquí
+  su expiración perezosa.
+- **Origen:** backlog BE-70 (con BE-13 y A3, sin plan propio); `docs/deuda/BE-70/verificacion.md` (adenda,
+  decisiones A1 a A16 y B2 a B7; propuestas C1 a C9); `docs/deuda/BE-70/plan.md`. Relación: ADR-0002 y su addendum,
+  ADR-0009 (punto 3: estrechar una decisión es un ADR nuevo), ADR-0012 (un guard por regla de solo rol), ADR-0013
+  (tres campos de `Settings`), ADR-0021 (qué se audita), ADR-0022 y ADR-0023 (la marca de correo verificado),
+  ADR-0024 (el router arma la respuesta), ADR-0026 (borrar no borra reservas), ADR-0027 (hoy en Colombia y el
+  horizonte de 365 días), ADR-0029 (los códigos), ADR-0030 (la transacción).
+
+## Contexto
+
+ADR-0002 fijó el modelo: un paquete en una fecha, una reserva viva por fecha, el precio congelado y una ventana de
+pago tras la cual una `pending` vence de forma perezosa, "antes de crear una reserva [...] para ese paquete y fecha".
+BE-19 creó la tabla y nada la escribía. BE-70 es la ruta que la escribe, y David decidió, del 30 nov al 11 dic:
+quién reserva (solo un turista, A2), desde cuándo y hasta cuándo (A3, B2), cuántas sin pagar a la vez (A6), qué pasa
+con quien deja vencer varias (A7), qué se registra y quién figura como autor de un vencimiento (A9, B4), y que las
+escrituras van juntas (A8, B1). Le quedó al plan un hueco que él mismo señaló: con la expiración perezosa de ADR-0002,
+una reserva que vence a las 10:30 sigue diciendo `pending` si nadie vuelve a pedir ese paquete y esa fecha, y cada
+lector tendría que acordarse de vencerla. Y un choque: con un índice que da a cada turista una sola `pending`, una
+suya vencida que nadie venció le impediría reservar cualquier otra cosa.
+
+## Decisión
+
+1. **Solo una cuenta de turista activa reserva.** El guard `get_current_tourist_user` (alias `TouristDep`) responde
+   403 a un admin o a un superadmin: no reservan con su cuenta administrativa. Estrecha "hecha por un usuario" de
+   ADR-0002. La única puerta es `is_active`, como en el login: un turista activo que nunca verificó su correo reserva
+   (B6). **Riesgo declarado:** un aviso sobre su reserva (las cancelaciones de BE-71 y BE-72) puede ir a un correo que
+   nadie probó. Por el registro normal nadie llega a ese estado (ADR-0022: el enlace activa la cuenta); solo una cuenta
+   activada a mano por un admin `(backlog BE-63)` o una anterior a BE-50, que son de prueba. Exigir la marca al
+   reservar es la mitad de `(backlog BE-62)`, que está en `B-FUTURO`, y su rechazo no tendría salida en el cliente
+   hasta FE-18.
+2. **La fecha:** desde hoy más `min_lead_days` del paquete (hoy, 1 en todos) hasta hoy más `OFFER_HORIZON_DAYS`
+   (365, el mismo borde que ADR-0027), con hoy la fecha de Colombia (`colombia_today`, UTC−5 fijo). Nadie reserva
+   para el mismo día, ni congela el precio de hoy en una fecha a más de un año.
+3. **El paquete:** existe y no está en la papelera (uno en la papelera responde 404, igual que un id que no es de
+   ningún paquete: ADR-0029, punto 3); está activo (guardia de BE-13); y ofrece la fecha: en `always` sin
+   franjas, cualquier día; en `date_ranges`, los días de sus franjas. Un paquete mal formado (`always` con franjas,
+   `date_ranges` sin ellas) no ofrece ninguno.
+4. **Lo que se guarda:** `pending`; `total_amount` y `party_size_snapshot` copiados del paquete; `expires_at`, ahora
+   más `RESERVATION_PAYMENT_MINUTES` (campo de `Settings`, 30 por defecto, mayor que cero). La respuesta da la hora de
+   vencimiento y ningún texto dice la duración.
+5. **Una reserva sin pagar a la vez por turista, en toda la plataforma** (A6). Lo garantiza la base con el índice
+   único parcial `uq_reservation_one_pending_per_user` (`user_id` donde `status = 'pending'`), con la misma
+   condición en PostgreSQL y en SQLite (BE-31), creado en la migración `b70a4c1e2d93`.
+6. **La espera** (A7): quien dejó vencer `UNPAID_RESERVATIONS_LIMIT` reservas sin pagar (3) en las últimas
+   `UNPAID_RESERVATIONS_WINDOW_HOURS` horas (24) no crea otra, y vuelve a poder cuando la más antigua sale de esa
+   ventana. Se cuenta por `expires_at` dentro de (ahora − ventana, ahora] y estado `pending` o `expired`, no por el
+   estado `expired`. **Límite declarado:** no frena a quien abre varias cuentas.
+7. **Una reserva viva** es la `confirmed`, o la `pending` cuyo `expires_at` es posterior a ahora. Es la única
+   definición (`_holds_its_date`, en `app/repositories/reservation_repository.py`): una `pending` cuyo plazo terminó
+   no tiene ninguna fecha, la haya marcado alguien `expired` o no. Todo lector decide con ella.
+8. **Quién vence (P1):** no hay tarea programada. Cada creación de una reserva marca `expired`, en su transacción y
+   antes de insertar, **todas** las `pending` de la plataforma cuyo plazo terminó, de cualquier turista y paquete
+   (un `UPDATE … RETURNING`). Así se cumple, y se amplía, la expiración perezosa de ADR-0002: vence también las del
+   propio turista, que de otro modo chocarían con el índice del punto 5. Entre el vencimiento y la siguiente creación
+   la tabla dice `pending` con un `expires_at` pasado: la aplicación lo lee con el punto 7, y quien consulte la tabla
+   a mano, también. El vencimiento solo queda escrito cuando la creación que lo hizo se confirma: una que termina en
+   rechazo lo deshace con su `rollback()` (punto 11).
+9. **El autor de un vencimiento es `system`** (`SYSTEM_ACTOR`, B4), el primer autor de auditoría que no es una
+   persona; ninguna cédula puede ser ese texto (solo dígitos). Cada reserva vencida deja una fila `UPDATE` con
+   `{"status": {"old": "pending", "new": "expired"}}` (ADR-0021). La fila se escribe cuando una creación la descubre,
+   que puede ser horas después; la hora real del vencimiento es el `expires_at` de la reserva. OWASP distingue las dos
+   ("the event timestamp may be different to the time of logging") y admite como autor "human or machine user".
+10. **El alta deja una fila `CREATE`** con la cédula del turista como autor y la reserva tal como se guardó
+    (ADR-0021, punto 6): `service_id`, `reservation_date`, `status`, `total_amount`, `party_size_snapshot` y
+    `expires_at`. La reserva guarda quién (`user_id`) y cuándo (`created_at`, que llena la base).
+11. **Vencer, insertar y auditar van en una transacción** (A8, ADR-0030). Los dos índices deciden las dos últimas
+    reglas. Si uno rechaza la inserción, se deshace todo, también los vencimientos de esa petición (se repiten en la
+    siguiente), y se pregunta a la base cuál fue, sin leer el texto del error (SQLite nombra las columnas y
+    PostgreSQL el índice): primero si el turista tiene una reserva sin pagar viva, después si la fecha está tomada. Si
+    no es ninguna de las dos, el error sigue hasta el handler genérico (409).
+12. **Orden de las comprobaciones (P4):** el paquete existe (404) → la fecha (400) → el estado del paquete (409) → la
+    espera (409) → [vencer e insertar] → la reserva sin pagar del turista (409) → la fecha tomada (409). Con dos
+    reglas rotas a la vez, responde la primera; en particular, la del propio turista antes que la de otra persona.
+13. **Cómo se muestra una reserva (P5):** con la cédula de su turista, nunca con su id (A13). `POST /reservas/`
+    recibe `{"service_id", "reservation_date"}` y responde 201 con `id`, `service_id`, `cedula`,
+    `reservation_date`, `status`, `total_amount`, `party_size_snapshot` y `expires_at`.
+14. **El recorte de franjas (A10, P6):** `PUT /servicios/{id}` responde además `reservations_left_outside`: las
+    reservas vivas del paquete, de hoy en adelante, en fechas que ya no ofrece, por fecha, con `id`, `cedula`,
+    `reservation_date` y `status`. No toca ninguna ni escribe nada; es el estado después de la edición, así que una
+    reserva que dejó fuera una edición anterior sale otra vez. Qué hace ASOPRADO con ellas es `(backlog BE-71)`.
+15. **Fuera de este ADR:** cancelaciones (BE-71, BE-72), pagos (BE-16), la consulta de disponibilidad y el historial
+    (BE-17), la dirección IP (BE-76) y el cliente (FE-13).
+
+## Consecuencias
+
+- **Contrato nuevo:** `POST /reservas/` (201, 400, 401, 403, 404, 409, 422) y una clave más en la respuesta de
+  `PUT /servicios/{id}`; ninguna respuesta existente pierde nada.
+- **Lo que solo ve PostgreSQL** lo prueba David a mano antes del PR (BE-31): dos peticiones simultáneas por la misma
+  fecha, el `UPDATE … RETURNING` de dos creaciones a la vez y las comparaciones de hora en SQL (SQLite guarda las
+  fechas con hora como texto sin zona; la aplicación escribe siempre UTC).
+- **Mientras exista `B-PAGOS` sin hacer, toda reserva vence.** En las pruebas a mano, la cuarta reserva de un turista
+  en 24 horas choca con la espera: los tres campos de `Settings` se cambian en el `.env` local.
+- La tabla puede decir `pending` de una reserva que ya venció. Métricas, listados y pagos (BE-16, BE-17, BE-72)
+  deciden con el punto 7; un informe hecho con SQL a mano, también.
+- Un turista que no paga queda bloqueado por su propia reserva hasta que vence (punto 5). Sin cancelaciones
+  (BE-72), no puede liberarla antes.
+- El panel de auditoría muestra `system` donde espera una cédula (FE).
+
+## Alternativas consideradas
+
+1. **El guard de usuario y una regla en el servicio** (`if role != tourist`). Rechazada: es una regla de solo rol y
+   va en un guard (ADR-0012, punto 1).
+2. **Exigir el correo verificado para reservar** (B6). No elegida por David: es la mitad de BE-62 y el cliente no
+   tendría cómo resolverlo hasta FE-18.
+3. **Vencer solo las de ese paquete y esa fecha, y las del propio turista** (ADR-0002 al pie de la letra, más lo que
+   pide el índice del punto 5). Medida (P1): falla el caso de las 10:30, donde la reserva vencida de otro paquete
+   sigue `pending` y sin fila de auditoría, y los dos tests del repositorio que fijan el barrido de toda la
+   plataforma; el punto 7 la lee bien, pero su fila de vencimiento puede no escribirse nunca.
+4. **Una tarea programada** (un comando `python -m app.cli…` que corre cada pocos minutos). No elegida: ningún
+   entorno tiene dónde programarla, ADR-0002 escogió no tener scheduler, y entre dos corridas la tabla sigue
+   diciendo `pending`: los lectores necesitarían el punto 7 igual. No entra en BE-70: es la fila
+   `(backlog BE-82)`, en `B-FUTURO`, que pedirá un ADR nuevo, porque ADR-0002 dice que no hay scheduler.
+5. **Comprobar en el servicio la reserva sin pagar y la fecha tomada antes de insertar**, y traducir la colisión solo
+   en carrera (P4). Medida: mismas respuestas, pero el camino de la traducción solo lo recorre una carrera, que la
+   suite sobre SQLite no produce; con las comprobaciones previas, quitar la traducción entera deja la suite en verde.
+6. **429 para la espera:** ver ADR-0029.
+7. **El id del turista en la respuesta.** Rechazada por David (A13).
+
+## Evidencia
+
+- Medido en copias del repositorio (plan de BE-70, "Qué medí y qué no"): la suite con los casos de este ADR, los
+  mutantes de cada regla y las alternativas 3 y 5.
+- OWASP, Logging Cheat Sheet, "Event attributes"
+  (https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), leída entera el 11 dic 2026.
+- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
diff --git a/docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md b/docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md
new file mode 100644
index 0000000..c463e65
--- /dev/null
+++ b/docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md
@@ -0,0 +1,70 @@
+# ADR-0030 — El servicio que escribe cierra su transacción: unidad de trabajo para el código nuevo
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-70)
+- **Propuesta:** Claude, `plan-redactor` (11 dic 2026), sobre la decisión B1 de David en la adenda de la verificación
+  de BE-70 (11 dic, 10:02) y la propuesta P2 del plan
+- **Ubicación en el repo:** `docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md`
+- **Origen:** backlog A3 (dentro de BE-70, sin plan propio) y BE-70; `docs/deuda/BE-70/verificacion.md` (A3, rincones
+  5 y 6; adenda: A8, B1 y C2); `docs/deuda/BE-70/plan.md` (P2). Relación: ADR-0003, ADR-0011 (la suite sustituye
+  `get_db`), ADR-0021 (un alta se audita después de guardar), ADR-0028 (las tres escrituras de una reserva). AGENTS §3
+  ("Repositorios [...] nunca `commit()`; el código nuevo nace así").
+
+## Contexto
+
+Los repositorios confirman: hay seis `commit()` en `app/repositories/`, uno de ellos el de cada fila de auditoría
+(`AuditRepository.create_audit_log`). Crear algo y auditarlo son dos transacciones, y si la segunda falla la primera
+queda; en dos caminos la auditoría se escribe antes de guardar y su `commit()` confirma también la edición pendiente.
+Crear una reserva escribe tres cosas que tienen que quedar juntas o no quedar: los vencimientos, la reserva y su fila
+`CREATE` (ADR-0028, punto 11). David decidió que los seis `commit()` existentes se quedan, porque quitarlos cambia
+cuándo se confirma una edición en dos caminos con 992 tests encima y el corte de código nuevo el 18 dic, y que solo
+el código nuevo nace sin `commit()` (B1).
+
+## Decisión
+
+1. **Un repositorio nacido desde BE-70 añade y vuelca (`add`, `flush`) y nunca confirma.**
+2. **El servicio que escribe cierra su transacción con una `UnitOfWork`** (`app/repositories/unit_of_work.py`), que
+   envuelve la sesión de la petición: `commit()` al final del camino feliz, y `rollback()` cuando tiene que seguir
+   usando la sesión después de un error (por ejemplo, para preguntar qué índice rechazó una fila). Si sale por una
+   excepción sin confirmar, `get_db` cierra la sesión y lo no confirmado se descarta.
+3. **Su auditoría se confirma con lo demás:** `AuditService.stage_transaction` añade la fila por
+   `AuditRepository.add_audit_log`, sin `commit()`.
+4. **Una sesión por petición:** la dependencia que construye el servicio da la misma sesión a sus repositorios y a su
+   `UnitOfWork` (`get_reservation_service`).
+5. **Lo que existe se queda** (B1): los seis `commit()` de los repositorios y `AuditService.log_transaction`, que
+   confirma solo. La fila A3 del backlog sigue abierta para ellos.
+
+## Consecuencias
+
+- Si la fila de auditoría no se puede escribir, la reserva y los vencimientos tampoco quedan: lo prueban dos tests
+  (con la tabla `audit_logs` borrada, la reserva sola y con un vencimiento).
+- La frontera vive en el servicio, que la suite ejecuta; `get_db` no cambia, y la suite lo sustituye (ADR-0011).
+- Dos estilos conviven hasta que A3 migre los repositorios existentes: quien escriba código nuevo usa este; quien
+  toque uno viejo, el suyo.
+- Una sesión que se deshace expira todas las filas cargadas, y una sesión asíncrona no puede recargarlas sin que se
+  lo pidan: el servicio lee antes del `rollback()` los valores que va a necesitar.
+- El servicio importa `IntegrityError` de SQLAlchemy para traducir la colisión (los contratos de capas lo permiten:
+  solo prohíben FastAPI y Starlette).
+
+## Alternativas consideradas
+
+1. **Confirmar en `get_db`, después del `yield`.** Medida: con el alcance por defecto (`"request"`), el código
+   posterior al `yield` corre después de enviar la respuesta, y el cliente recibe 201 aunque la confirmación falle.
+   La documentación de FastAPI lo dice: "Normally the exit code of dependencies with yield is executed after the
+   response is sent to the client". Además, la suite no ejecuta `get_db` (ADR-0011).
+2. **`get_db` con `Depends(scope="function")`.** Medida: el cliente recibe 500 si la confirmación falla. No elegida:
+   confirmaría en toda petición que usa la sesión, también en las rutas que hoy confirman por su cuenta, y la suite
+   seguiría sin ejecutarlo.
+3. **Confirmar en el router.** No elegida: el router solo orquesta (AGENTS §3).
+4. **Dos transacciones: los vencimientos primero, la reserva y su fila después.** Medida: un vencimiento queda aunque
+   la reserva falle; rompe "van juntas" (A8).
+5. **Quitar ya los seis `commit()` existentes.** No elegida por David (B1).
+
+## Evidencia
+
+- Medido en copias del repositorio (plan de BE-70): las alternativas 1, 2 y 4, y los mutantes de la `UnitOfWork`.
+- FastAPI, "Dependencies with yield", sección "Early exit and scope"
+  (https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), leída entera el 11 dic 2026.
+- SQLAlchemy 2.0, "Session Basics", "When do I construct a Session, when do I commit it, and when do I close it?"
+  (https://docs.sqlalchemy.org/en/20/orm/session_basics.html), leída entera el 11 dic 2026: "Keep the lifecycle of the
+  session (and usually the transaction) separate and external", y en una aplicación web "call the Session.commit()
+  method at the end of web requests that do POST, PUT, or DELETE".
~~~~

### Anexo C — fase C (`Settings`)

~~~~diff
diff --git a/.env.example b/.env.example
index 4000dc2..a85c19e 100644
--- a/.env.example
+++ b/.env.example
@@ -52,6 +52,16 @@ FRONTEND_URL=http://localhost:3000
 # Wildcards are rejected at startup. Each deployment sets only its own frontend here.
 CORS_ORIGINS=http://localhost:3000
 
+# ==========================================
+# Reservations (BE-70, ADR-0028); whole numbers, at least 1
+# ==========================================
+# Minutes a tourist has to pay a pending reservation.
+RESERVATION_PAYMENT_MINUTES=30
+# A tourist who let UNPAID_RESERVATIONS_LIMIT reservations expire unpaid within the last
+# UNPAID_RESERVATIONS_WINDOW_HOURS hours creates no other until the oldest leaves that window.
+UNPAID_RESERVATIONS_LIMIT=3
+UNPAID_RESERVATIONS_WINDOW_HOURS=24
+
 # ==========================================
 # First superadmin (read only by: python -m app.cli.bootstrap_superadmin; ADR-0015)
 # ==========================================
diff --git a/app/core/config.py b/app/core/config.py
index 35cd82a..435994d 100644
--- a/app/core/config.py
+++ b/app/core/config.py
@@ -51,6 +51,13 @@ class Settings(DatabaseSettings):
     verification_token_expire_minutes: int = 15
     # Minimum wait between two verification links to one account (BE-64, ADR-0023).
     verification_resend_interval_seconds: int = 60
+    # How long a pending reservation waits for its payment (BE-70, ADR-0028). Zero or less
+    # would give birth to expired reservations, so the app refuses to start.
+    reservation_payment_minutes: int = Field(default=30, gt=0)
+    # A tourist who let this many reservations expire unpaid within the window creates no
+    # other until the oldest of them leaves it (BE-70, ADR-0028).
+    unpaid_reservations_limit: int = Field(default=3, gt=0)
+    unpaid_reservations_window_hours: int = Field(default=24, gt=0)
 
     mail_username: str = Field(min_length=1)
     mail_password: str = Field(min_length=1)
diff --git a/conftest.py b/conftest.py
index 7a65482..0a0c0ff 100644
--- a/conftest.py
+++ b/conftest.py
@@ -14,6 +14,9 @@ TEST_ENVIRONMENT = {
     "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
     "VERIFICATION_TOKEN_EXPIRE_MINUTES": "15",
     "VERIFICATION_RESEND_INTERVAL_SECONDS": "60",
+    "RESERVATION_PAYMENT_MINUTES": "30",
+    "UNPAID_RESERVATIONS_LIMIT": "3",
+    "UNPAID_RESERVATIONS_WINDOW_HOURS": "24",
     "MAIL_USERNAME": "smtp-account@test.com",
     "MAIL_PASSWORD": "test-mail-password",
     "MAIL_FROM": "sender@test.com",
diff --git a/tests/test_config.py b/tests/test_config.py
index de1c8ab..d4cb49d 100644
--- a/tests/test_config.py
+++ b/tests/test_config.py
@@ -37,6 +37,9 @@ OPTIONAL_DEFAULTS = {
     "access_token_expire_minutes": 30,
     "verification_token_expire_minutes": 15,
     "verification_resend_interval_seconds": 60,
+    "reservation_payment_minutes": 30,
+    "unpaid_reservations_limit": 3,
+    "unpaid_reservations_window_hours": 24,
     "mail_from": None,
     "mail_port": 465,
     "mail_server": "smtp.gmail.com",
@@ -151,6 +154,40 @@ def test_verification_resend_interval_rejects_a_non_integer(
     ]
 
 
+# The three reservation settings (BE-70, ADR-0028): the variable and the field it fills.
+RESERVATION_SETTINGS = [
+    ("RESERVATION_PAYMENT_MINUTES", "reservation_payment_minutes"),
+    ("UNPAID_RESERVATIONS_LIMIT", "unpaid_reservations_limit"),
+    ("UNPAID_RESERVATIONS_WINDOW_HOURS", "unpaid_reservations_window_hours"),
+]
+
+
+@pytest.mark.parametrize(("variable", "field"), RESERVATION_SETTINGS)
+def test_reservation_settings_are_read_from_the_environment(
+    monkeypatch: pytest.MonkeyPatch, variable: str, field: str
+) -> None:
+    """Happy path: each reservation setting comes from its own variable."""
+    _set_required(monkeypatch)
+    monkeypatch.setenv(variable, "7")
+
+    assert getattr(Settings(_env_file=None), field) == 7
+
+
+@pytest.mark.parametrize("value", ["0", "-5"])
+@pytest.mark.parametrize(("variable", "field"), RESERVATION_SETTINGS)
+def test_reservation_settings_reject_zero_and_negatives(
+    monkeypatch: pytest.MonkeyPatch, variable: str, field: str, value: str
+) -> None:
+    """Unhappy path: zero or a negative stops the app at startup, naming the field."""
+    _set_required(monkeypatch)
+    monkeypatch.setenv(variable, value)
+
+    with pytest.raises(ValidationError) as exc_info:
+        Settings(_env_file=None)
+
+    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [("greater_than", (field,))]
+
+
 def test_mail_sender_defaults_to_mail_username(monkeypatch: pytest.MonkeyPatch) -> None:
     """Edge case: with no mail_from, the sender is the SMTP account."""
     _set_required(monkeypatch)
~~~~

### Anexo D — fase D (índice, relación y migración)

~~~~diff
diff --git a/alembic/versions/b70a4c1e2d93_reservations_one_pending_per_user.py b/alembic/versions/b70a4c1e2d93_reservations_one_pending_per_user.py
new file mode 100644
index 0000000..8061c47
--- /dev/null
+++ b/alembic/versions/b70a4c1e2d93_reservations_one_pending_per_user.py
@@ -0,0 +1,43 @@
+"""reservations: one unpaid reservation per tourist (BE-70)
+
+Revision ID: b70a4c1e2d93
+Revises: b19c3f5a7b32
+Create Date: 2026-12-11 12:00:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+import sqlalchemy as sa
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b70a4c1e2d93'
+down_revision: Union[str, Sequence[str], None] = 'b19c3f5a7b32'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+UNPAID = "status = 'pending'"
+
+
+def upgrade() -> None:
+    """Creates the partial unique index that lets a tourist hold one pending reservation.
+
+    A tourist has at most one unpaid reservation at a time, in the whole platform (ADR-0028).
+    The index has the same WHERE on PostgreSQL and on SQLite, where the suite runs this
+    function (BE-31). It fails if a tourist already has two pending reservations; nothing wrote
+    the table before BE-70, so only a row inserted by hand could make it fail.
+    """
+    op.create_index(
+        'uq_reservation_one_pending_per_user',
+        'reservations',
+        ['user_id'],
+        unique=True,
+        postgresql_where=sa.text(UNPAID),
+        sqlite_where=sa.text(UNPAID),
+    )
+
+
+def downgrade() -> None:
+    """Drops the index; the table and its other indexes stay."""
+    op.drop_index('uq_reservation_one_pending_per_user', table_name='reservations')
diff --git a/app/models/reservation.py b/app/models/reservation.py
index 067216b..e1eeadb 100644
--- a/app/models/reservation.py
+++ b/app/models/reservation.py
@@ -3,15 +3,19 @@ from datetime import date, datetime
 from decimal import Decimal
 
 from sqlalchemy import DateTime, Enum, ForeignKey, Index, Numeric, text
-from sqlalchemy.orm import Mapped, mapped_column
+from sqlalchemy.orm import Mapped, mapped_column, relationship
 from sqlalchemy.sql import func
 
 from app.db.database import Base
+from app.models.user import User
 
 # A reservation holds its service and date while it is pending or confirmed (ADR-0002). The same
 # text goes to both dialects, so the suite on SQLite enforces what PostgreSQL does (BE-31).
 _HOLDS_ITS_DATE = "status IN ('pending', 'confirmed')"
 
+# A tourist has at most one unpaid reservation at a time, in the whole platform (ADR-0028).
+_UNPAID = "status = 'pending'"
+
 
 class ReservationStatus(str, enum.Enum):  # noqa: UP042 (backlog D2)
     """Enumeration of the states of a reservation (ADR-0002).
@@ -37,9 +41,12 @@ class Reservation(Base):
     ADR-0002: a service can be booked at most once per date. The partial unique index
     ``uq_reservation_active_service_date`` lets the database refuse a second pending or
     confirmed reservation of the same service and date, while cancelled and expired ones free
-    the date. The price and the party size are copied when booking, so a later change to the
-    service does not change the reservation. Deleting a service or a user never deletes its
-    reservations: both foreign keys are ``ON DELETE RESTRICT`` (BE-19).
+    the date. The partial unique index ``uq_reservation_one_pending_per_user`` lets a tourist
+    hold one pending reservation at a time (ADR-0028). The price and the party size are copied
+    when booking, so a later change to the service does not change the reservation. Deleting a
+    service or a user never deletes its reservations: both foreign keys are
+    ``ON DELETE RESTRICT`` (BE-19). ``user`` is its tourist, read to show the cedula and never
+    the id (BE-70).
     """
 
     __tablename__ = "reservations"
@@ -52,6 +59,13 @@ class Reservation(Base):
             postgresql_where=text(_HOLDS_ITS_DATE),
             sqlite_where=text(_HOLDS_ITS_DATE),
         ),
+        Index(
+            "uq_reservation_one_pending_per_user",
+            "user_id",
+            unique=True,
+            postgresql_where=text(_UNPAID),
+            sqlite_where=text(_UNPAID),
+        ),
     )
 
     id: Mapped[int] = mapped_column(primary_key=True, index=True)
@@ -68,3 +82,5 @@ class Reservation(Base):
     updated_at: Mapped[datetime] = mapped_column(
         DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
     )
+
+    user: Mapped[User] = relationship()
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
index afe832e..c153c08 100644
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -15,8 +15,9 @@ from sqlalchemy.schema import CreateIndex
 
 import app.models  # noqa: F401  # registers every table on Base.metadata
 from app.db.database import Base
+from app.models.reservation import Reservation
 from app.models.service import ServiceCategory, ServiceImage, TouristService
-from app.models.user import UserRole
+from app.models.user import User, UserRole
 
 PG = postgresql.dialect()
 
@@ -158,6 +159,12 @@ EXPECTED_LIVE_RESERVATION_INDEX = (
     "(service_id, reservation_date) WHERE status IN ('pending', 'confirmed')"
 )
 
+# ADR-0028: one unpaid reservation per tourist, with the same WHERE on both dialects.
+EXPECTED_UNPAID_RESERVATION_INDEX = (
+    "CREATE UNIQUE INDEX uq_reservation_one_pending_per_user ON reservations (user_id) "
+    "WHERE status = 'pending'"
+)
+
 
 def test_metadata_holds_exactly_the_frozen_tables() -> None:
     assert set(Base.metadata.tables) == set(EXPECTED)
@@ -191,6 +198,25 @@ def test_live_reservation_index_compiles_with_its_where(dialect: Any) -> None:
     assert str(ddl) == EXPECTED_LIVE_RESERVATION_INDEX
 
 
+@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
+def test_unpaid_reservation_index_compiles_with_its_where(dialect: Any) -> None:
+    indexes = {str(index.name): index for index in Base.metadata.tables["reservations"].indexes}
+
+    ddl = CreateIndex(indexes["uq_reservation_one_pending_per_user"]).compile(dialect=dialect)
+
+    assert str(ddl) == EXPECTED_UNPAID_RESERVATION_INDEX
+
+
+def test_reservations_have_exactly_their_three_indexes() -> None:
+    indexes = Base.metadata.tables["reservations"].indexes
+
+    assert sorted(str(index.name) for index in indexes) == [
+        "ix_reservations_id",
+        "uq_reservation_active_service_date",
+        "uq_reservation_one_pending_per_user",
+    ]
+
+
 def test_check_constraints_keep_their_names_and_conditions() -> None:
     found: dict[str, dict[str, str]] = {}
     for table in Base.metadata.tables.values():
@@ -222,6 +248,15 @@ def test_service_relationships_keep_target_direction_and_cascade() -> None:
     assert set(service.cascade) == {"save-update", "merge"}
 
 
+def test_reservation_reads_its_tourist_without_cascading_to_it() -> None:
+    user = inspect(Reservation).relationships["user"]
+
+    assert user.mapper.class_ is User
+    assert user.uselist is False
+    assert user.back_populates is None
+    assert set(user.cascade) == {"save-update", "merge"}
+
+
 def test_service_images_load_in_stored_order() -> None:
     """The images load by id, so a package lists them as stored on any database (BE-38, R1)."""
     order_by = inspect(TouristService).relationships["images"].order_by
diff --git a/tests/test_reservations_schema.py b/tests/test_reservations_schema.py
index a24d28b..883bde9 100644
--- a/tests/test_reservations_schema.py
+++ b/tests/test_reservations_schema.py
@@ -1,4 +1,5 @@
-"""Tests for the BE-19 reservations table: one service, one date, one live reservation.
+"""Tests for the reservations table: one service, one date, one live reservation (BE-19), and one
+pending reservation per tourist (BE-70, ADR-0028).
 
 Three views. The suite's own database (db_session, foreign keys on) is built from the models, so
 it shows what they declare: the partial unique index of ADR-0002 and the RESTRICT keys. A SQLite
@@ -27,9 +28,9 @@ from app.models.reservation import Reservation, ReservationStatus
 from app.models.service import TouristService
 from app.models.user import User
 
-MIGRATION = (
-    Path(__file__).resolve().parents[1] / "alembic" / "versions" / "b19c3f5a7b32_reservations.py"
-)
+VERSIONS = Path(__file__).resolve().parents[1] / "alembic" / "versions"
+MIGRATION = VERSIONS / "b19c3f5a7b32_reservations.py"
+ONE_PENDING_MIGRATION = VERSIONS / "b70a4c1e2d93_reservations_one_pending_per_user.py"
 JUNE_20, JUNE_21 = date(2027, 6, 20), date(2027, 6, 21)
 LIVE = [ReservationStatus.pending, ReservationStatus.confirmed]
 FREED = [ReservationStatus.cancelled, ReservationStatus.expired]
@@ -107,12 +108,12 @@ async def test_a_second_live_reservation_of_the_same_service_and_date_is_refused
     db_session, persist_user, held_by, second
 ):
     """Unhappy path: while one is pending or confirmed, the index refuses another one."""
-    user = await persist_user()
+    user, other = await persist_user(), await persist_user()
     package = await _stored_package(db_session)
     db_session.add(_reservation(package.id, user.id, status=held_by))
     await db_session.commit()
 
-    await _refused(db_session, _reservation(package.id, user.id, status=second))
+    await _refused(db_session, _reservation(package.id, other.id, status=second))
 
     assert await _count(db_session, Reservation) == 1
 
@@ -140,14 +141,14 @@ async def test_a_cancelled_or_expired_reservation_frees_its_date(
 
 async def test_another_date_or_another_service_is_independent(db_session, persist_user):
     """Edge case: the index is on the pair; the same date of another service is free too."""
-    user = await persist_user()
+    users = [await persist_user() for _ in range(3)]
     package = await _stored_package(db_session)
     other = await _stored_package(db_session)
     db_session.add_all(
         [
-            _reservation(package.id, user.id),
-            _reservation(package.id, user.id, day=JUNE_21),
-            _reservation(other.id, user.id),
+            _reservation(package.id, users[0].id),
+            _reservation(package.id, users[1].id, day=JUNE_21),
+            _reservation(other.id, users[2].id),
         ]
     )
     await db_session.commit()
@@ -155,6 +156,43 @@ async def test_another_date_or_another_service_is_independent(db_session, persis
     assert await _count(db_session, Reservation) == 3
 
 
+async def test_a_second_pending_reservation_of_the_same_tourist_is_refused(
+    db_session, persist_user
+):
+    """Unhappy path: a tourist holds one pending reservation, of any service and date."""
+    user = await persist_user()
+    package = await _stored_package(db_session)
+    other = await _stored_package(db_session)
+    db_session.add(_reservation(package.id, user.id))
+    await db_session.commit()
+
+    await _refused(db_session, _reservation(other.id, user.id, day=JUNE_21))
+
+    assert await _count(db_session, Reservation) == 1
+
+
+async def test_a_tourist_keeps_one_pending_and_any_number_in_other_states(db_session, persist_user):
+    """Edge case: the tourist's index covers pending only; the other states do not count."""
+    user = await persist_user()
+    package = await _stored_package(db_session)
+    db_session.add_all(
+        [
+            _reservation(package.id, user.id, day=date(2027, 6, day), status=status)
+            for day, status in [
+                (1, ReservationStatus.confirmed),
+                (2, ReservationStatus.confirmed),
+                (3, ReservationStatus.cancelled),
+                (4, ReservationStatus.expired),
+                (5, ReservationStatus.expired),
+                (6, ReservationStatus.pending),
+            ]
+        ]
+    )
+    await db_session.commit()
+
+    assert await _count(db_session, Reservation) == 6
+
+
 async def test_a_reservation_of_a_missing_service_or_user_is_refused(db_session, persist_user):
     """Unhappy path: both foreign keys point at stored rows."""
     user_id = (await persist_user()).id
@@ -188,22 +226,22 @@ async def test_deleting_the_service_or_the_user_of_a_reservation_is_refused(
 # === What the migration does, on a SQLite database of its own ===
 
 
-def _migrate(connection: Connection, step: str) -> None:
-    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
-    migration = runpy.run_path(str(MIGRATION))
+def _migrate(connection: Connection, step: str, migration: Path = MIGRATION) -> None:
+    """Runs upgrade() or downgrade() of a migration, with its own op."""
+    functions = runpy.run_path(str(migration))
     with Operations.context(MigrationContext.configure(connection)):
-        migration[step]()
+        functions[step]()
 
 
-def _insert(connection: Connection, status: str) -> None:
-    """Inserts a reservation of service 1 by user 1 on 20 June 2027, in the given state."""
+def _insert(connection: Connection, status: str, day: str = "2027-06-20") -> None:
+    """Inserts a reservation of service 1 by user 1 on the given day, in the given state."""
     connection.execute(
         text(
             "INSERT INTO reservations (service_id, user_id, reservation_date, status, "
             "total_amount, party_size_snapshot, expires_at) "
-            "VALUES (1, 1, '2027-06-20', :status, 50000, 2, '2027-06-01 12:30:00')"
+            "VALUES (1, 1, :day, :status, 50000, 2, '2027-06-01 12:30:00')"
         ),
-        {"status": status},
+        {"status": status, "day": day},
     )
 
 
@@ -257,17 +295,70 @@ def test_migration_downgrade_drops_the_table_and_keeps_the_rest(
     assert {"users", "tourist_services", "service_availability_windows"} <= tables
 
 
+@pytest.fixture
+def before_one_pending_db(make_user) -> Iterator[Connection]:
+    """A SQLite database of its own with a user and a package, before the per-tourist index."""
+    engine = create_engine("sqlite://")
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            session.add_all([make_user(), _package()])
+            session.commit()
+        _migrate(connection, "downgrade", ONE_PENDING_MIGRATION)
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def _index_names(connection: Connection) -> list[str]:
+    """Returns the names of the indexes of reservations, sorted."""
+    return sorted(str(index["name"]) for index in inspect(connection).get_indexes("reservations"))
+
+
+def test_one_pending_migration_refuses_a_second_pending_of_a_tourist(
+    before_one_pending_db: Connection,
+) -> None:
+    """Unhappy path: after the upgrade, the same tourist cannot hold two pending reservations."""
+    _migrate(before_one_pending_db, "upgrade", ONE_PENDING_MIGRATION)
+    _insert(before_one_pending_db, "pending")
+    _insert(before_one_pending_db, "confirmed", day="2027-06-21")
+
+    with pytest.raises(IntegrityError):
+        _insert(before_one_pending_db, "pending", day="2027-06-22")
+
+
+def test_one_pending_migration_downgrade_drops_only_its_index(
+    before_one_pending_db: Connection,
+) -> None:
+    """Edge case: before the upgrade, and after a downgrade, two pending of one tourist fit."""
+    assert _index_names(before_one_pending_db) == [
+        "ix_reservations_id",
+        "uq_reservation_active_service_date",
+    ]
+    _migrate(before_one_pending_db, "upgrade", ONE_PENDING_MIGRATION)
+    _migrate(before_one_pending_db, "downgrade", ONE_PENDING_MIGRATION)
+
+    _insert(before_one_pending_db, "pending")
+    _insert(before_one_pending_db, "pending", day="2027-06-21")
+
+    assert _index_names(before_one_pending_db) == [
+        "ix_reservations_id",
+        "uq_reservation_active_service_date",
+    ]
+
+
 # === The migration's SQL for PostgreSQL, written without a database ===
 
 
-def _postgresql_sql(step: str) -> str:
-    """Returns the SQL the migration's upgrade() or downgrade() writes for PostgreSQL."""
+def _postgresql_sql(step: str, migration: Path = MIGRATION) -> str:
+    """Returns the SQL a migration's upgrade() or downgrade() writes for PostgreSQL."""
     buffer = io.StringIO()
     context = MigrationContext.configure(
         dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
     )
     with Operations.context(context):
-        runpy.run_path(str(MIGRATION))[step]()
+        runpy.run_path(str(migration))[step]()
     return buffer.getvalue()
 
 
@@ -292,3 +383,16 @@ def test_postgresql_downgrade_drops_the_status_type() -> None:
 
     assert "DROP TABLE reservations;" in sql
     assert "DROP TYPE reservation_status;" in sql
+
+
+def test_postgresql_one_pending_migration_writes_the_where_and_drops_only_the_index() -> None:
+    """Edge case: the WHERE SQLite cannot show is in the PostgreSQL SQL, both ways."""
+    upgrade = _postgresql_sql("upgrade", ONE_PENDING_MIGRATION)
+    downgrade = _postgresql_sql("downgrade", ONE_PENDING_MIGRATION)
+
+    assert (
+        "CREATE UNIQUE INDEX uq_reservation_one_pending_per_user ON reservations (user_id) "
+        "WHERE status = 'pending';" in upgrade
+    )
+    assert "DROP INDEX uq_reservation_one_pending_per_user;" in downgrade
+    assert "DROP TABLE" not in downgrade
~~~~

### Anexo E — fase E (reglas puras)

~~~~diff
diff --git a/app/services/availability_rules.py b/app/services/availability_rules.py
index 9e931f5..2fc84b5 100644
--- a/app/services/availability_rules.py
+++ b/app/services/availability_rules.py
@@ -1,4 +1,4 @@
-"""Availability rules of a package: which windows go with each mode, and which days may open.
+"""Availability rules of a package: its windows, the days it may open and the day it books.
 
 The rules work on spans of dates, (first day, last day) with both ends included, so they are
 tested without a database or a request (ADR-0027). Today is the date in Colombia, on a fixed
@@ -80,6 +80,53 @@ def check_availability(
         )
 
 
+def offers_day(mode: AvailabilityMode, windows: Sequence[Span], day: date) -> bool:
+    """Tells whether a package offers a day, by its mode and its windows (ADR-0002).
+
+    A package in always offers every day, and one in date_ranges the days its windows cover. A
+    malformed package offers none: one in always that keeps windows, or one in date_ranges
+    without them, which only SQL leaves (ADR-0027). Lead time and horizon are judged apart, by
+    check_reservation_day.
+
+    Args:
+        mode: The package's mode.
+        windows: The package's windows.
+        day: The day asked for.
+
+    Returns:
+        True if the package offers the day.
+    """
+    if mode is AvailabilityMode.always:
+        return not windows
+    return any(start <= day <= end for start, end in windows)
+
+
+def check_reservation_day(day: date, today: date, min_lead_days: int) -> None:
+    """Checks that a day may be booked today: past the lead time and within the horizon.
+
+    The lead time is the package's own (ADR-0002); no route writes it, so it is 1 in every
+    package (ADR-0029). The horizon is the one of ADR-0027, so no reservation freezes today's
+    price on a day more than a year away (ADR-0028).
+
+    Args:
+        day: The day asked for.
+        today: Today's date in Colombia.
+        min_lead_days: The package's minimum lead time, in days; at least 1.
+
+    Raises:
+        BusinessRuleViolationError: If the day comes before today plus min_lead_days, or after
+            today plus OFFER_HORIZON_DAYS.
+    """
+    if day < today + timedelta(days=min_lead_days):
+        raise BusinessRuleViolationError(
+            detail="La fecha de la reserva no cumple la antelación mínima del paquete."
+        )
+    if day > today + timedelta(days=OFFER_HORIZON_DAYS):
+        raise BusinessRuleViolationError(
+            detail=f"La fecha de la reserva no puede estar a más de {OFFER_HORIZON_DAYS} días."
+        )
+
+
 def _merged(spans: Sequence[Span]) -> list[Span]:
     """Joins the spans that overlap or touch, so every covered day lies in exactly one block.
 
diff --git a/tests/test_availability_rules.py b/tests/test_availability_rules.py
index c2b8308..8929249 100644
--- a/tests/test_availability_rules.py
+++ b/tests/test_availability_rules.py
@@ -1,4 +1,4 @@
-"""Unit tests of the availability rules of a package (ADR-0027, BE-73).
+"""Unit tests of the availability rules of a package (ADR-0027, BE-73; ADR-0028, BE-70).
 
 Pure functions over spans of dates: no database and no request. Today is 15 Dec 2026, the day
 of the table David decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
@@ -11,7 +11,13 @@ import pytest
 from app.core.exceptions import BusinessRuleViolationError
 from app.models.service import AvailabilityMode
 from app.services import availability_rules
-from app.services.availability_rules import Span, check_availability, colombia_today
+from app.services.availability_rules import (
+    Span,
+    check_availability,
+    check_reservation_day,
+    colombia_today,
+    offers_day,
+)
 
 TODAY = date(2026, 12, 15)
 HORIZON = date(2027, 12, 15)  # today plus 365 days, written out so the number is pinned
@@ -127,3 +133,62 @@ def test_today_is_the_date_in_colombia(
 def test_the_clock_is_utc() -> None:
     """Edge case: the clock the rules read carries its time zone, UTC."""
     assert availability_rules.utc_now().tzinfo is UTC
+
+
+# === Which day a package offers, and which day may be booked (BE-70, ADR-0028) ===
+
+ALWAYS, DATE_RANGES = AvailabilityMode.always, AvailabilityMode.date_ranges
+JANUARY: Span = (date(2027, 1, 5), date(2027, 1, 10))
+
+
+@pytest.mark.parametrize(
+    ("mode", "windows", "day", "expected"),
+    [
+        pytest.param(ALWAYS, [], date(2027, 3, 1), True, id="always-any-day"),
+        pytest.param(ALWAYS, [JANUARY], date(2027, 1, 6), False, id="always-with-windows"),
+        pytest.param(DATE_RANGES, [], date(2027, 1, 6), False, id="date-ranges-without-windows"),
+        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 5), True, id="first"),
+        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 10), True, id="last"),
+        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 1), False, id="gap"),
+        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2027, 1, 11), False, id="after"),
+        pytest.param(DATE_RANGES, [LATE_DECEMBER, JANUARY], date(2026, 12, 19), False, id="before"),
+    ],
+)
+def test_a_package_offers_the_days_of_its_mode_and_windows(
+    mode: AvailabilityMode, windows: list[Span], day: date, expected: bool
+) -> None:
+    """Happy path and edges: both ends of a window count; a malformed package offers nothing."""
+    assert offers_day(mode, windows, day) is expected
+
+
+@pytest.mark.parametrize(
+    "day",
+    [
+        pytest.param(date(2026, 12, 16), id="tomorrow"),
+        pytest.param(HORIZON, id="up-to-the-horizon"),
+    ],
+)
+def test_a_day_from_tomorrow_to_the_horizon_may_be_booked(day: date) -> None:
+    """Happy path and edges: with the lead time of 1 day every package has, tomorrow is open."""
+    check_reservation_day(day, TODAY, 1)
+
+
+@pytest.mark.parametrize(
+    "day",
+    [
+        pytest.param(TODAY, id="today"),
+        pytest.param(date(2026, 12, 14), id="yesterday"),
+        pytest.param(HORIZON + timedelta(days=1), id="one-day-past-the-horizon"),
+    ],
+)
+def test_today_a_past_day_or_one_past_the_horizon_may_not_be_booked(day: date) -> None:
+    """Unhappy path: nobody books for today (decision A3) nor beyond 365 days (decision B2)."""
+    with pytest.raises(BusinessRuleViolationError):
+        check_reservation_day(day, TODAY, 1)
+
+
+def test_the_lead_time_is_the_package_own() -> None:
+    """Edge case: the rule reads the package's lead time; with 3 days, the third is the first."""
+    with pytest.raises(BusinessRuleViolationError):
+        check_reservation_day(date(2026, 12, 17), TODAY, 3)
+    check_reservation_day(date(2026, 12, 18), TODAY, 3)
~~~~

### Anexo F — fase F (excepciones)

~~~~diff
diff --git a/app/core/exceptions.py b/app/core/exceptions.py
index 9ad28c7..b434a83 100644
--- a/app/core/exceptions.py
+++ b/app/core/exceptions.py
@@ -210,6 +210,85 @@ class UnsupportedMediaTypeError(DomainError):
         super().__init__(detail)
 
 
+class PackageNotBookableError(DomainError):
+    """Signals that a package cannot be booked on the requested date as it stands.
+
+    Raised when the package is inactive, does not offer the date, or is malformed (date_ranges
+    without windows, always with windows). The answer depends on the package's state, not on
+    what was sent, so the global handler maps it to an HTTP 409 Conflict response (ADR-0029).
+    A package in the recycle bin is not found instead (NotFoundError), as an unknown id is.
+
+    Attributes:
+        detail (str): Human-readable explanation of why the package cannot be booked.
+    """
+
+    def __init__(self, detail: str):
+        """Initializes the error with a human-readable failure explanation.
+
+        Args:
+            detail (str): Reason exposed to the API consumer.
+        """
+        super().__init__(detail)
+
+
+class DateAlreadyReservedError(DomainError):
+    """Signals that a live reservation already holds the package on the requested date.
+
+    Raised when the partial unique index of ADR-0002 refuses the reservation. The detail never
+    names who holds the date. The global handler maps it to an HTTP 409 Conflict response.
+
+    Attributes:
+        detail (str): Human-readable explanation of the taken date.
+    """
+
+    def __init__(self, detail: str):
+        """Initializes the error with a human-readable failure explanation.
+
+        Args:
+            detail (str): Reason exposed to the API consumer.
+        """
+        super().__init__(detail)
+
+
+class PendingReservationExistsError(DomainError):
+    """Signals that the tourist already holds an unpaid reservation that has not expired.
+
+    A tourist has at most one at a time, in the whole platform (ADR-0028); the partial unique
+    index uq_reservation_one_pending_per_user enforces it. The global handler maps it to an
+    HTTP 409 Conflict response.
+
+    Attributes:
+        detail (str): Human-readable explanation of the pending reservation.
+    """
+
+    def __init__(self, detail: str):
+        """Initializes the error with a human-readable failure explanation.
+
+        Args:
+            detail (str): Reason exposed to the API consumer.
+        """
+        super().__init__(detail)
+
+
+class UnpaidReservationsCooldownError(DomainError):
+    """Signals that the tourist let too many reservations expire unpaid in the recent window.
+
+    The limit and the window are settings (ADR-0013, ADR-0028). The global handler maps it to
+    an HTTP 409 Conflict response.
+
+    Attributes:
+        detail (str): Human-readable explanation of the wait.
+    """
+
+    def __init__(self, detail: str):
+        """Initializes the error with a human-readable failure explanation.
+
+        Args:
+            detail (str): Reason exposed to the API consumer.
+        """
+        super().__init__(detail)
+
+
 class InvalidImageUrlError(DomainError):
     """Signals that an image URL is not an acceptable blob of the own storage account.
 
diff --git a/app/main.py b/app/main.py
index 44922aa..b74c158 100644
--- a/app/main.py
+++ b/app/main.py
@@ -11,12 +11,16 @@ from app.core.exceptions import (
     AlreadyExistsError,
     AuthorizationError,
     BusinessRuleViolationError,
+    DateAlreadyReservedError,
     DomainError,
     InvalidCredentialsError,
     InvalidImageUrlError,
     InvalidVerificationTokenError,
     NotFoundError,
+    PackageNotBookableError,
+    PendingReservationExistsError,
     StorageUnavailableError,
+    UnpaidReservationsCooldownError,
     UnsupportedMediaTypeError,
 )
 
@@ -133,6 +137,11 @@ _DOMAIN_ERROR_STATUS: dict[type[DomainError], int] = {
     StorageUnavailableError: status.HTTP_503_SERVICE_UNAVAILABLE,
     UnsupportedMediaTypeError: status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
     InvalidImageUrlError: status.HTTP_400_BAD_REQUEST,
+    # Rejections that depend on the state of the system, not on what was sent (ADR-0029)
+    PackageNotBookableError: status.HTTP_409_CONFLICT,
+    DateAlreadyReservedError: status.HTTP_409_CONFLICT,
+    PendingReservationExistsError: status.HTTP_409_CONFLICT,
+    UnpaidReservationsCooldownError: status.HTTP_409_CONFLICT,
 }
 
 
diff --git a/tests/test_domain_error_handler.py b/tests/test_domain_error_handler.py
index e94addd..08caaa9 100644
--- a/tests/test_domain_error_handler.py
+++ b/tests/test_domain_error_handler.py
@@ -10,12 +10,16 @@ from app.core.exceptions import (
     AlreadyExistsError,
     AuthorizationError,
     BusinessRuleViolationError,
+    DateAlreadyReservedError,
     DomainError,
     InvalidCredentialsError,
     InvalidImageUrlError,
     InvalidVerificationTokenError,
     NotFoundError,
+    PackageNotBookableError,
+    PendingReservationExistsError,
     StorageUnavailableError,
+    UnpaidReservationsCooldownError,
     UnsupportedMediaTypeError,
 )
 from app.main import domain_error_handler
@@ -41,6 +45,10 @@ class UnknownDomainError(DomainError):
         (StorageUnavailableError("outage"), 503),
         (UnsupportedMediaTypeError("mime"), 415),
         (InvalidImageUrlError("url"), 400),
+        (PackageNotBookableError("package"), 409),
+        (DateAlreadyReservedError("date"), 409),
+        (PendingReservationExistsError("pending"), 409),
+        (UnpaidReservationsCooldownError("cooldown"), 409),
     ],
 )
 async def test_known_domain_errors_map_to_documented_status(exc, expected_status):
~~~~

### Anexo G — fase G (unidad de trabajo y auditoría)

~~~~diff
diff --git a/app/models/audit.py b/app/models/audit.py
index 7a575fc..c3ac6e3 100644
--- a/app/models/audit.py
+++ b/app/models/audit.py
@@ -43,7 +43,9 @@ class AuditLog(Base):
     # UPDATE: {field: {"old", "new"}}; CREATE: the values of the new row (ADR-0021)
     changes: Mapped[dict[str, Any] | None] = mapped_column(JSON().with_variant(JSONB, "postgresql"))
 
-    # The 'cedula' of the administrator who triggered the transaction
+    # Who acted: the cedula of the person whose request made the change, or SYSTEM_ACTOR
+    # ("system", app/services/audit_service.py) when no person did, as for a reservation that
+    # expired unpaid (ADR-0028)
     performed_by: Mapped[str] = mapped_column(String(50), index=True)
 
     timestamp: Mapped[datetime | None] = mapped_column(
diff --git a/app/repositories/audit_repository.py b/app/repositories/audit_repository.py
index 3411ba9..817fb62 100644
--- a/app/repositories/audit_repository.py
+++ b/app/repositories/audit_repository.py
@@ -17,6 +17,17 @@ class AuditRepository:
         await self.db.refresh(audit_log)
         return audit_log
 
+    def add_audit_log(self, audit_log: AuditLog) -> None:
+        """Adds an audit record to the session's open transaction, without committing it.
+
+        The service that writes stores it together with its other writes, through its
+        UnitOfWork (ADR-0030): if any of them fails, none is stored.
+
+        Args:
+            audit_log: The record to store.
+        """
+        self.db.add(audit_log)
+
     async def get_all_audit_logs(
         self,
         limit: int = 20,
diff --git a/app/repositories/unit_of_work.py b/app/repositories/unit_of_work.py
new file mode 100644
index 0000000..8778917
--- /dev/null
+++ b/app/repositories/unit_of_work.py
@@ -0,0 +1,30 @@
+"""The transaction of one request, ended by the service that writes (ADR-0030)."""
+
+from sqlalchemy.ext.asyncio import AsyncSession
+
+
+class UnitOfWork:
+    """Commits or rolls back, as one, every write a service made through its repositories.
+
+    The repositories born under ADR-0030 add and flush, and never commit: the service that
+    writes decides when its writes end, so several of them (expire, insert, audit) are stored
+    together or not at all. It wraps the session the request's repositories share (get_db).
+
+    Attributes:
+        db: The request's session.
+    """
+
+    def __init__(self, db: AsyncSession) -> None:
+        self.db = db
+
+    async def commit(self) -> None:
+        """Stores every write made in the session since its last commit or rollback."""
+        await self.db.commit()
+
+    async def rollback(self) -> None:
+        """Discards every write made since the last commit, and expires every loaded row.
+
+        A row the caller still holds reloads on its next access, which an async session cannot
+        do implicitly: read the values you need before calling it.
+        """
+        await self.db.rollback()
diff --git a/app/services/audit_service.py b/app/services/audit_service.py
index 80b07c4..c7b1f35 100644
--- a/app/services/audit_service.py
+++ b/app/services/audit_service.py
@@ -9,6 +9,12 @@ from app.repositories.audit_repository import AuditRepository
 # Dumps any column or validated value to its JSON form: Decimal and enum members become text.
 _JSON_VALUE: TypeAdapter[Any] = TypeAdapter(Any)
 
+SYSTEM_ACTOR = "system"
+"""Author of an audit row that no person caused, such as a reservation that expired (ADR-0028).
+
+A cedula is digits only, so no account's cedula can be this text.
+"""
+
 
 def audit_value(value: Any) -> Any:
     """Returns a value in the JSON form an audit row stores.
@@ -76,6 +82,40 @@ class AuditService:
         )
         return await self.audit_repo.create_audit_log(new_log)
 
+    def stage_transaction(
+        self,
+        entity_name: str,
+        entity_id: str,
+        action: AuditAction,
+        performed_by: str,
+        changes: dict[str, Any] | None = None,
+    ) -> AuditLog:
+        """Adds an audit row to the caller's open transaction, which the caller commits.
+
+        For the services that end their own transaction with a UnitOfWork (ADR-0030), so the
+        row is stored with the writes it describes, or not at all. log_transaction commits on
+        its own, and keeps doing so for the code that predates ADR-0030 (backlog A3).
+
+        Args:
+            entity_name: Class name of the entity, e.g. "Reservation".
+            entity_id: Identifier of the entity, as text.
+            action: What happened to it.
+            performed_by: The cedula of the person who acted, or SYSTEM_ACTOR.
+            changes: What the row records (ADR-0021); None for no detail.
+
+        Returns:
+            The row, added to the session and not yet stored.
+        """
+        new_log = AuditLog(
+            entity_name=entity_name,
+            entity_id=entity_id,
+            action=action,
+            changes=changes,
+            performed_by=performed_by,
+        )
+        self.audit_repo.add_audit_log(new_log)
+        return new_log
+
     async def retrieve_audit_history(
         self,
         limit: int = 20,
diff --git a/tests/test_unit_of_work.py b/tests/test_unit_of_work.py
new file mode 100644
index 0000000..6f29c31
--- /dev/null
+++ b/tests/test_unit_of_work.py
@@ -0,0 +1,87 @@
+"""Tests of the unit of work of ADR-0030 and of the audit rows it stores with the rest (BE-70).
+
+The suite's sessions share one connection (ADR-0011, StaticPool), so a second session would see
+what the first has not committed. What a rollback leaves is what shows that nothing was
+committed before it.
+"""
+
+from typing import Any
+
+import pytest
+from pydantic import ValidationError
+from sqlalchemy import func, select
+
+from app.models.audit import AuditAction, AuditLog
+from app.repositories.audit_repository import AuditRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.schemas.user import UserCreate
+from app.services.audit_service import SYSTEM_ACTOR, AuditService
+
+STAGED: dict[str, Any] = {
+    "entity_name": "Reservation",
+    "entity_id": "7",
+    "action": AuditAction.UPDATE,
+    "performed_by": SYSTEM_ACTOR,
+    "changes": {"status": {"old": "pending", "new": "expired"}},
+}
+
+
+async def _stored_rows(db_session) -> list[tuple]:
+    """Returns every audit row as (entity, id, action, author, changes), by id."""
+    result = await db_session.execute(
+        select(
+            AuditLog.entity_name,
+            AuditLog.entity_id,
+            AuditLog.action,
+            AuditLog.performed_by,
+            AuditLog.changes,
+        ).order_by(AuditLog.id)
+    )
+    return [tuple(row) for row in result]
+
+
+async def test_a_staged_audit_row_is_stored_by_the_commit(db_session):
+    """Happy path: the row the service staged is stored, as staged, when its unit commits."""
+    AuditService(AuditRepository(db_session)).stage_transaction(**STAGED)
+
+    await UnitOfWork(db_session).commit()
+    await db_session.rollback()
+
+    assert await _stored_rows(db_session) == [tuple(STAGED.values())]
+
+
+async def test_a_staged_audit_row_is_gone_after_a_rollback(db_session):
+    """Unhappy path: staging does not commit; after a rollback, not even a commit stores it."""
+    AuditService(AuditRepository(db_session)).stage_transaction(**STAGED)
+    unit_of_work = UnitOfWork(db_session)
+
+    await unit_of_work.rollback()
+    await unit_of_work.commit()
+
+    count = await db_session.execute(select(func.count()).select_from(AuditLog))
+    assert count.scalar_one() == 0
+
+
+async def test_log_transaction_still_commits_on_its_own(db_session):
+    """Edge case: the code before ADR-0030 keeps its own commit (backlog A3, decision B1)."""
+    await AuditService(AuditRepository(db_session)).log_transaction(**STAGED)
+
+    await UnitOfWork(db_session).rollback()
+
+    assert await _stored_rows(db_session) == [tuple(STAGED.values())]
+
+
+def test_no_account_can_take_the_system_actor_as_its_cedula():
+    """Edge case: "system" is no cedula, so a row by the system never names a person."""
+    with pytest.raises(ValidationError) as exc_info:
+        UserCreate(
+            cedula=SYSTEM_ACTOR,
+            email="turista@example.com",
+            first_name="Juan",
+            last_name="Perez",
+            password="passwordSegura123",
+            data_consent=True,
+        )
+
+    assert SYSTEM_ACTOR == "system"
+    assert [error["loc"] for error in exc_info.value.errors()] == [("cedula",)]
~~~~

### Anexo H — fase H (repositorio)

~~~~diff
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
new file mode 100644
index 0000000..e0bd775
--- /dev/null
+++ b/app/repositories/reservation_repository.py
@@ -0,0 +1,157 @@
+"""Data access of reservations: it adds and flushes, and never commits (ADR-0030)."""
+
+from datetime import date, datetime
+
+from sqlalchemy import ColumnElement, and_, func, or_, select, update
+from sqlalchemy.ext.asyncio import AsyncSession
+from sqlalchemy.orm import selectinload
+
+from app.models.reservation import Reservation, ReservationStatus
+
+_PENDING = ReservationStatus.pending
+
+
+def _holds_its_date(now: datetime) -> ColumnElement[bool]:
+    """Selects the live reservations: confirmed, or pending within their payment window.
+
+    It is the one definition of a live reservation (ADR-0028): a pending one whose expires_at
+    has passed holds nothing, whether or not a request has marked it expired yet.
+
+    Args:
+        now: The current instant, in UTC.
+
+    Returns:
+        The SQL condition.
+    """
+    return or_(
+        Reservation.status == ReservationStatus.confirmed,
+        and_(Reservation.status == _PENDING, Reservation.expires_at > now),
+    )
+
+
+class ReservationRepository:
+    """Handles data access regarding the Reservation entity; the service commits (ADR-0030)."""
+
+    def __init__(self, db: AsyncSession) -> None:
+        self.db = db
+
+    async def add(self, reservation: Reservation) -> Reservation:
+        """Adds a reservation and flushes it, so it gets its id and the indexes judge it now.
+
+        Args:
+            reservation: The new reservation.
+
+        Returns:
+            The same reservation, with its id.
+
+        Raises:
+            IntegrityError: An index or a key refused it. The session must be rolled back
+                before it is used again; the service does it.
+        """
+        self.db.add(reservation)
+        await self.db.flush()
+        return reservation
+
+    async def expire_overdue(self, now: datetime) -> list[int]:
+        """Marks expired every pending reservation whose payment window ended, of anyone.
+
+        One UPDATE with RETURNING: on PostgreSQL a concurrent request that already expired a
+        row is not counted twice, since the WHERE is checked again on the locked row.
+
+        Args:
+            now: The current instant, in UTC.
+
+        Returns:
+            The ids of the reservations it marked expired, in ascending order.
+        """
+        result = await self.db.execute(
+            update(Reservation)
+            .where(Reservation.status == _PENDING, Reservation.expires_at <= now)
+            .values(status=ReservationStatus.expired)
+            .returning(Reservation.id)
+        )
+        return sorted(result.scalars().all())
+
+    async def has_unpaid(self, user_id: int, now: datetime) -> bool:
+        """Tells whether a tourist holds a pending reservation still within its payment window.
+
+        Args:
+            user_id: The tourist's id.
+            now: The current instant, in UTC.
+
+        Returns:
+            True if the tourist has one.
+        """
+        stmt = select(Reservation.id).where(
+            Reservation.user_id == user_id,
+            Reservation.status == _PENDING,
+            Reservation.expires_at > now,
+        )
+        return (await self.db.execute(stmt.limit(1))).first() is not None
+
+    async def holds_date(self, service_id: int, day: date, now: datetime) -> bool:
+        """Tells whether a live reservation holds a package on a date.
+
+        Args:
+            service_id: The package's id.
+            day: The date.
+            now: The current instant, in UTC.
+
+        Returns:
+            True if one does.
+        """
+        stmt = select(Reservation.id).where(
+            Reservation.service_id == service_id,
+            Reservation.reservation_date == day,
+            _holds_its_date(now),
+        )
+        return (await self.db.execute(stmt.limit(1))).first() is not None
+
+    async def count_expired_unpaid(self, user_id: int, since: datetime, now: datetime) -> int:
+        """Counts a tourist's reservations whose payment window ended in (since, now], unpaid.
+
+        Counted by expires_at and not by status, so a pending one that no request has marked
+        expired yet counts as well (ADR-0028). Confirmed and cancelled ones do not count.
+
+        Args:
+            user_id: The tourist's id.
+            since: The start of the window, excluded.
+            now: The current instant, in UTC; the end of the window, included.
+
+        Returns:
+            How many there are.
+        """
+        stmt = (
+            select(func.count())
+            .select_from(Reservation)
+            .where(
+                Reservation.user_id == user_id,
+                Reservation.status.in_([_PENDING, ReservationStatus.expired]),
+                Reservation.expires_at > since,
+                Reservation.expires_at <= now,
+            )
+        )
+        return (await self.db.execute(stmt)).scalar_one()
+
+    async def live_from(self, service_id: int, first_day: date, now: datetime) -> list[Reservation]:
+        """Returns a package's live reservations from a date on, with their tourist loaded.
+
+        Args:
+            service_id: The package's id.
+            first_day: The first date to return.
+            now: The current instant, in UTC.
+
+        Returns:
+            The reservations, by date.
+        """
+        stmt = (
+            select(Reservation)
+            .options(selectinload(Reservation.user))
+            .where(
+                Reservation.service_id == service_id,
+                Reservation.reservation_date >= first_day,
+                _holds_its_date(now),
+            )
+            .order_by(Reservation.reservation_date, Reservation.id)
+        )
+        return list((await self.db.execute(stmt)).scalars().all())
diff --git a/tests/test_reservation_repository.py b/tests/test_reservation_repository.py
new file mode 100644
index 0000000..5128aad
--- /dev/null
+++ b/tests/test_reservation_repository.py
@@ -0,0 +1,277 @@
+"""Tests of ReservationRepository on the suite's database (BE-70, ADR-0028, ADR-0030).
+
+Rows are seeded through the ORM, bypassing every rule. The clock is a parameter here: NOW is 15
+Dec 2026, noon in Bogotá. What a rollback leaves shows what the repository did not commit.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
+
+import pytest
+from sqlalchemy import select
+from sqlalchemy.exc import IntegrityError
+
+from app.models.reservation import Reservation, ReservationStatus
+from app.models.service import AvailabilityMode, TouristService
+from app.repositories.reservation_repository import ReservationRepository
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)
+DAY = date(2027, 1, 20)
+PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
+CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
+
+
+async def _package(db_session) -> TouristService:
+    """Commits a package in always and returns it."""
+    package = TouristService(
+        name="Ruta De Las Reservas Del Prado",
+        base_price=Decimal("50000.00"),
+        party_size=4,
+        availability_mode=AvailabilityMode.always,
+    )
+    db_session.add(package)
+    await db_session.commit()
+    return package
+
+
+def _reservation(
+    service_id: int,
+    user_id: int,
+    *,
+    day: date = DAY,
+    status: ReservationStatus = PENDING,
+    expires_at: datetime = NOW + timedelta(minutes=10),
+) -> Reservation:
+    """Builds a reservation with valid values; by default, pending and still payable."""
+    return Reservation(
+        service_id=service_id,
+        user_id=user_id,
+        reservation_date=day,
+        status=status,
+        total_amount=Decimal("50000.00"),
+        party_size_snapshot=4,
+        expires_at=expires_at,
+    )
+
+
+async def _seed(db_session, *rows: Reservation) -> list[int]:
+    """Commits the rows and returns their ids, in the order given."""
+    db_session.add_all(rows)
+    await db_session.commit()
+    return [row.id for row in rows]
+
+
+async def _states(db_session) -> dict[int, ReservationStatus]:
+    """Returns the status of every stored reservation, by id."""
+    rows = await db_session.execute(select(Reservation.id, Reservation.status))
+    return dict(rows.tuples().all())
+
+
+async def test_add_flushes_the_reservation_without_committing_it(db_session, persist_user):
+    """Happy path: the reservation gets its id at once; a rollback leaves no row."""
+    user = await persist_user()
+    package = await _package(db_session)
+    repository = ReservationRepository(db_session)
+
+    reservation = await repository.add(_reservation(package.id, user.id))
+    assert reservation.id is not None
+    await db_session.rollback()
+
+    assert await _states(db_session) == {}
+
+
+async def test_add_lets_the_tourist_index_refuse_a_second_pending(db_session, persist_user):
+    """Unhappy path: the flush meets the index, so the refusal comes from add itself."""
+    user = await persist_user()
+    package = await _package(db_session)
+    await _seed(db_session, _reservation(package.id, user.id))
+
+    with pytest.raises(IntegrityError):
+        await ReservationRepository(db_session).add(
+            _reservation(package.id, user.id, day=DAY + timedelta(days=1))
+        )
+    await db_session.rollback()
+
+    assert list((await _states(db_session)).values()) == [PENDING]
+
+
+async def test_expire_overdue_marks_every_ended_pending_of_anyone_and_nothing_else(
+    db_session, persist_user
+):
+    """Happy path and edges: expires_at equal to now has ended; a paid or cancelled one keeps
+    the expires_at of its window, already past, and stays as it is."""
+    first, second = await persist_user(), await persist_user()
+    package, other = await _package(db_session), await _package(db_session)
+    past = NOW - timedelta(hours=1)
+    ids = await _seed(
+        db_session,
+        _reservation(package.id, first.id, expires_at=NOW - timedelta(hours=3)),
+        _reservation(other.id, second.id, day=DAY + timedelta(days=1), expires_at=NOW),
+        _reservation(
+            package.id, second.id, day=DAY + timedelta(days=2), status=CONFIRMED, expires_at=past
+        ),
+        _reservation(
+            package.id, first.id, day=DAY + timedelta(days=3), status=CANCELLED, expires_at=past
+        ),
+    )
+
+    expired = await ReservationRepository(db_session).expire_overdue(NOW)
+    await db_session.commit()
+
+    assert expired == ids[:2]
+    assert await _states(db_session) == {
+        ids[0]: EXPIRED,
+        ids[1]: EXPIRED,
+        ids[2]: CONFIRMED,
+        ids[3]: CANCELLED,
+    }
+
+
+async def test_expire_overdue_leaves_a_payable_pending_and_commits_nothing(
+    db_session, persist_user
+):
+    """Edge case: a window that ends after now is untouched; a rollback undoes the rest."""
+    first, second = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    ids = await _seed(
+        db_session,
+        _reservation(package.id, first.id, expires_at=NOW + timedelta(microseconds=1)),
+        _reservation(package.id, second.id, day=DAY + timedelta(days=1), expires_at=NOW),
+    )
+
+    expired = await ReservationRepository(db_session).expire_overdue(NOW)
+    await db_session.rollback()
+
+    assert expired == [ids[1]]
+    assert await _states(db_session) == {ids[0]: PENDING, ids[1]: PENDING}
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at", "expected"),
+    [
+        pytest.param(PENDING, NOW + timedelta(minutes=1), True, id="pending-payable"),
+        pytest.param(PENDING, NOW, False, id="pending-ended-now"),
+        pytest.param(EXPIRED, NOW + timedelta(minutes=1), False, id="expired"),
+        pytest.param(CONFIRMED, NOW + timedelta(minutes=1), False, id="confirmed"),
+    ],
+)
+async def test_has_unpaid_sees_only_a_payable_pending(
+    db_session, persist_user, status, expires_at, expected
+):
+    """Edges: an ended window is no longer unpaid, even while its status still says pending."""
+    user, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    await _seed(db_session, _reservation(package.id, user.id, status=status, expires_at=expires_at))
+    repository = ReservationRepository(db_session)
+
+    assert await repository.has_unpaid(user.id, NOW) is expected
+    assert await repository.has_unpaid(other.id, NOW) is False
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at", "expected"),
+    [
+        pytest.param(PENDING, NOW + timedelta(minutes=1), True, id="pending-payable"),
+        pytest.param(CONFIRMED, NOW - timedelta(days=1), True, id="confirmed"),
+        pytest.param(PENDING, NOW, False, id="pending-ended-now"),
+        pytest.param(EXPIRED, NOW + timedelta(minutes=1), False, id="expired"),
+        pytest.param(CANCELLED, NOW + timedelta(minutes=1), False, id="cancelled"),
+    ],
+)
+async def test_holds_date_sees_only_live_reservations(
+    db_session, persist_user, status, expires_at, expected
+):
+    """Edges: a confirmed one holds its date whatever its expires_at; an ended pending, none."""
+    user = await persist_user()
+    package, other = await _package(db_session), await _package(db_session)
+    await _seed(db_session, _reservation(package.id, user.id, status=status, expires_at=expires_at))
+    repository = ReservationRepository(db_session)
+
+    assert await repository.holds_date(package.id, DAY, NOW) is expected
+    assert await repository.holds_date(package.id, DAY + timedelta(days=1), NOW) is False
+    assert await repository.holds_date(other.id, DAY, NOW) is False
+
+
+async def test_count_expired_unpaid_counts_the_ended_windows_of_the_last_hours(
+    db_session, persist_user
+):
+    """Edges: (since, now] by expires_at; pending and expired count, paid or cancelled do not."""
+    user, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    since = NOW - timedelta(hours=24)
+    days = iter(DAY + timedelta(days=n) for n in range(10))
+    await _seed(
+        db_session,
+        _reservation(package.id, user.id, day=next(days), status=EXPIRED, expires_at=since),
+        _reservation(
+            package.id,
+            user.id,
+            day=next(days),
+            status=EXPIRED,
+            expires_at=since + timedelta(microseconds=1),
+        ),
+        _reservation(package.id, user.id, day=next(days), status=EXPIRED, expires_at=NOW),
+        _reservation(package.id, user.id, day=next(days), expires_at=NOW - timedelta(hours=1)),
+        _reservation(
+            package.id,
+            user.id,
+            day=next(days),
+            status=CONFIRMED,
+            expires_at=NOW - timedelta(hours=1),
+        ),
+        _reservation(
+            package.id,
+            user.id,
+            day=next(days),
+            status=CANCELLED,
+            expires_at=NOW - timedelta(hours=1),
+        ),
+        _reservation(
+            package.id,
+            other.id,
+            day=next(days),
+            status=EXPIRED,
+            expires_at=NOW - timedelta(hours=1),
+        ),
+    )
+    repository = ReservationRepository(db_session)
+
+    assert await repository.count_expired_unpaid(user.id, since, NOW) == 3
+    assert await repository.count_expired_unpaid(other.id, since, NOW) == 1
+
+
+async def test_a_payable_pending_is_not_counted_as_expired(db_session, persist_user):
+    """Edge case: a window that has not ended yet is not an unpaid expiry."""
+    user = await persist_user()
+    package = await _package(db_session)
+    await _seed(
+        db_session, _reservation(package.id, user.id, expires_at=NOW + timedelta(seconds=1))
+    )
+
+    since = NOW - timedelta(hours=24)
+    assert await ReservationRepository(db_session).count_expired_unpaid(user.id, since, NOW) == 0
+
+
+async def test_live_from_returns_the_live_ones_of_the_package_by_date_with_their_tourist(
+    db_session, persist_user
+):
+    """Happy path and edges: from first_day on, live only, this package only, by date."""
+    first, second, third = [await persist_user() for _ in range(3)]
+    package, other = await _package(db_session), await _package(db_session)
+    late, early, before, ended, freed, elsewhere = await _seed(
+        db_session,
+        _reservation(package.id, first.id, day=DAY + timedelta(days=5), status=CONFIRMED),
+        _reservation(package.id, second.id, day=DAY),
+        _reservation(package.id, third.id, day=DAY - timedelta(days=1), status=CONFIRMED),
+        _reservation(package.id, third.id, day=DAY + timedelta(days=1), expires_at=NOW),
+        _reservation(package.id, first.id, day=DAY + timedelta(days=2), status=EXPIRED),
+        _reservation(other.id, first.id, day=DAY + timedelta(days=3), status=CONFIRMED),
+    )
+    db_session.expunge_all()
+
+    live = await ReservationRepository(db_session).live_from(package.id, DAY, NOW)
+
+    assert [(row.id, row.user.cedula) for row in live] == [
+        (early, second.cedula),
+        (late, first.cedula),
+    ]
~~~~

### Anexo I — fase I (servicio)

~~~~diff
diff --git a/app/schemas/reservation.py b/app/schemas/reservation.py
new file mode 100644
index 0000000..18f3c8a
--- /dev/null
+++ b/app/schemas/reservation.py
@@ -0,0 +1,52 @@
+"""Bodies of the reservation routes (BE-70)."""
+
+from datetime import date, datetime
+from decimal import Decimal
+
+from pydantic import AliasPath, BaseModel, ConfigDict, Field
+
+from app.models.reservation import ReservationStatus
+
+
+class ReservationCreate(BaseModel):
+    """What a tourist sends to book a package on a date (BE-70).
+
+    The tourist is whoever calls, never a field. Whether the date may be booked is the
+    service's to judge, since it knows today and the package (ADR-0028).
+
+    Attributes:
+        service_id: The package to book.
+        reservation_date: The day of the service.
+    """
+
+    service_id: int = Field(..., gt=0)
+    reservation_date: date
+
+
+class ReservationResponse(BaseModel):
+    """A stored reservation, shown with the cedula of its tourist and never with its id.
+
+    An output DTO on BaseModel, with no input rule (backlog A9). The cedula is read from the
+    reservation's tourist, which the service has loaded.
+
+    Attributes:
+        id: The reservation's id.
+        service_id: The package booked.
+        cedula: The cedula of the tourist who booked it.
+        reservation_date: The day of the service.
+        status: pending until paid or expired (ADR-0002).
+        total_amount: The package's price when booked.
+        party_size_snapshot: The package's party size when booked.
+        expires_at: When the payment window of a pending reservation ends, in UTC.
+    """
+
+    model_config = ConfigDict(from_attributes=True)
+
+    id: int
+    service_id: int
+    cedula: str = Field(validation_alias=AliasPath("user", "cedula"))
+    reservation_date: date
+    status: ReservationStatus
+    total_amount: Decimal
+    party_size_snapshot: int
+    expires_at: datetime
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
new file mode 100644
index 0000000..c0e078c
--- /dev/null
+++ b/app/services/reservation_service.py
@@ -0,0 +1,164 @@
+"""Reservations: a tourist books a package on a date (BE-70; ADR-0028, ADR-0029, ADR-0030)."""
+
+from datetime import timedelta
+from typing import Any
+
+from sqlalchemy.exc import IntegrityError
+
+from app.core.config import Settings
+from app.core.exceptions import (
+    DateAlreadyReservedError,
+    NotFoundError,
+    PackageNotBookableError,
+    PendingReservationExistsError,
+    UnpaidReservationsCooldownError,
+)
+from app.models.audit import AuditAction
+from app.models.reservation import Reservation, ReservationStatus
+from app.models.user import User
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.service_repository import ServiceRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.schemas.reservation import ReservationCreate
+from app.services import availability_rules
+from app.services.audit_service import SYSTEM_ACTOR, AuditService, audit_value
+
+# The columns the CREATE row records: the reservation as stored (ADR-0021, point 6).
+_AUDITED_COLUMNS = (
+    "service_id",
+    "reservation_date",
+    "status",
+    "total_amount",
+    "party_size_snapshot",
+    "expires_at",
+)
+
+
+def _expired_change() -> dict[str, Any]:
+    """Returns what the UPDATE row of a reservation that expired records (ADR-0021)."""
+    return {"status": {"old": "pending", "new": "expired"}}
+
+
+class ReservationService:
+    """Business rules of reservations. It ends its own transaction (ADR-0030)."""
+
+    def __init__(
+        self,
+        reservation_repo: ReservationRepository,
+        service_repo: ServiceRepository,
+        audit_service: AuditService,
+        unit_of_work: UnitOfWork,
+        settings: Settings,
+    ) -> None:
+        self.reservation_repo = reservation_repo
+        self.service_repo = service_repo
+        self.audit_service = audit_service
+        self.unit_of_work = unit_of_work
+        self.settings = settings
+
+    async def create_reservation(self, data: ReservationCreate, tourist: User) -> Reservation:
+        """Books a package on a date for a tourist: a pending reservation with a frozen price.
+
+        It checks, in this order: the package exists and is not in the recycle bin; the date
+        is past the package's lead time and within the offer horizon, from today in Colombia;
+        the package is active and offers the date; the tourist has not let too many
+        reservations expire unpaid lately. Then, in one transaction (ADR-0030), it marks
+        expired every pending reservation of the platform whose payment window ended, each
+        with an audit row by SYSTEM_ACTOR; inserts the reservation, with the price and the
+        party size of the package and its payment window; and audits it as stored, by the
+        tourist.
+
+        Two indexes decide the last two rules: one pending reservation per tourist, and one
+        live reservation per package and date. When one refuses the insert, everything rolls
+        back and the database is asked which rule it was, the tourist's first, without
+        reading the text of the error (ADR-0028).
+
+        Args:
+            data: The package and the date.
+            tourist: The tourist who books, as the tourist guard resolved them.
+
+        Returns:
+            The stored reservation, with its tourist.
+
+        Raises:
+            NotFoundError: If no package has that id, or the package is in the recycle bin.
+            BusinessRuleViolationError: If the date is before the lead time or past the horizon.
+            PackageNotBookableError: If the package is inactive, malformed, or does not offer
+                the date.
+            UnpaidReservationsCooldownError: If the tourist let the configured number of
+                reservations expire unpaid within the configured hours.
+            PendingReservationExistsError: If the tourist holds a payable pending reservation.
+            DateAlreadyReservedError: If a live reservation holds the package on that date.
+        """
+        now = availability_rules.utc_now()
+        today = availability_rules.colombia_today()
+        day = data.reservation_date
+        # A rollback expires every loaded row, and an async session cannot reload one implicitly.
+        tourist_id, cedula = tourist.id, tourist.cedula
+
+        # The repository leaves the recycle bin out, so a package there is not found (ADR-0029).
+        package = await self.service_repo.get_service_by_id(data.service_id)
+        if package is None:
+            raise NotFoundError(detail="Paquete no encontrado.")
+        package_id = package.id
+        availability_rules.check_reservation_day(day, today, package.min_lead_days)
+        if not package.is_available:
+            raise PackageNotBookableError(detail="El paquete no está disponible para reservas.")
+        windows = [(window.start_date, window.end_date) for window in package.availability_windows]
+        if not availability_rules.offers_day(package.availability_mode, windows, day):
+            raise PackageNotBookableError(detail="El paquete no se ofrece en la fecha elegida.")
+        since = now - timedelta(hours=self.settings.unpaid_reservations_window_hours)
+        expired_unpaid = await self.reservation_repo.count_expired_unpaid(tourist_id, since, now)
+        if expired_unpaid >= self.settings.unpaid_reservations_limit:
+            raise UnpaidReservationsCooldownError(
+                detail=(
+                    "Dejó vencer varias reservas sin pagar en las últimas horas; "
+                    "podrá reservar de nuevo más tarde."
+                )
+            )
+
+        for expired_id in await self.reservation_repo.expire_overdue(now):
+            self.audit_service.stage_transaction(
+                entity_name="Reservation",
+                entity_id=str(expired_id),
+                action=AuditAction.UPDATE,
+                performed_by=SYSTEM_ACTOR,
+                changes=_expired_change(),
+            )
+        reservation = Reservation(
+            service_id=package_id,
+            user=tourist,
+            reservation_date=day,
+            status=ReservationStatus.pending,
+            total_amount=package.base_price,
+            party_size_snapshot=package.party_size,
+            expires_at=now + timedelta(minutes=self.settings.reservation_payment_minutes),
+        )
+        try:
+            await self.reservation_repo.add(reservation)
+        except IntegrityError:
+            await self.unit_of_work.rollback()
+            if await self.reservation_repo.has_unpaid(tourist_id, now):
+                raise PendingReservationExistsError(
+                    detail=(
+                        "Ya tiene una reserva sin pagar: páguela o espere a que venza "
+                        "antes de hacer otra."
+                    )
+                ) from None
+            if await self.reservation_repo.holds_date(package_id, day, now):
+                raise DateAlreadyReservedError(
+                    detail="La fecha elegida ya está reservada para este paquete."
+                ) from None
+            raise
+
+        self.audit_service.stage_transaction(
+            entity_name="Reservation",
+            entity_id=str(reservation.id),
+            action=AuditAction.CREATE,
+            performed_by=cedula,
+            changes={
+                column: audit_value(getattr(reservation, column)) for column in _AUDITED_COLUMNS
+            },
+        )
+        await self.unit_of_work.commit()
+        return reservation
diff --git a/tests/test_reservation_service.py b/tests/test_reservation_service.py
new file mode 100644
index 0000000..048288e
--- /dev/null
+++ b/tests/test_reservation_service.py
@@ -0,0 +1,506 @@
+"""Tests of ReservationService on the suite's database (BE-70; ADR-0028, ADR-0029, ADR-0030).
+
+The service runs over the real repositories and the test's own session, which stands for the
+request's. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá. A failed call is followed
+by the rollback the end of a request does, and then the test reads what was stored.
+"""
+
+from collections.abc import Callable
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
+from typing import Any
+
+import pytest
+from sqlalchemy import select, text
+from sqlalchemy.exc import IntegrityError, OperationalError
+
+from app.core.config import Settings, get_settings
+from app.core.exceptions import (
+    BusinessRuleViolationError,
+    DateAlreadyReservedError,
+    NotFoundError,
+    PackageNotBookableError,
+    PendingReservationExistsError,
+    UnpaidReservationsCooldownError,
+)
+from app.models.audit import AuditAction, AuditLog
+from app.models.reservation import Reservation, ReservationStatus
+from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
+from app.models.user import User
+from app.repositories.audit_repository import AuditRepository
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.service_repository import ServiceRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.schemas.reservation import ReservationCreate, ReservationResponse
+from app.services import availability_rules
+from app.services.audit_service import SYSTEM_ACTOR, AuditService
+from app.services.reservation_service import ReservationService
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+TOMORROW = date(2026, 12, 16)
+JANUARY = (date(2027, 1, 5), date(2027, 1, 10))
+PENDING, CONFIRMED, EXPIRED = (
+    ReservationStatus.pending,
+    ReservationStatus.confirmed,
+    ReservationStatus.expired,
+)
+EXPIRED_CHANGE = {"status": {"old": "pending", "new": "expired"}}
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+@pytest.fixture
+def service_for(db_session) -> Callable[..., ReservationService]:
+    """Builds the service over the test's session, with the suite's settings or overrides."""
+
+    def _build(**overrides: Any) -> ReservationService:
+        settings: Settings = get_settings().model_copy(update=overrides)
+        return ReservationService(
+            ReservationRepository(db_session),
+            ServiceRepository(db_session),
+            AuditService(AuditRepository(db_session)),
+            UnitOfWork(db_session),
+            settings,
+        )
+
+    return _build
+
+
+async def _package(
+    db_session,
+    *,
+    mode: AvailabilityMode = AvailabilityMode.always,
+    windows: list[tuple[date, date]] | None = None,
+    is_available: bool = True,
+    deleted_at: datetime | None = None,
+) -> TouristService:
+    """Commits a package, through the ORM and bypassing every rule, and returns it."""
+    package = TouristService(
+        name="Ruta De Las Reservas Del Prado",
+        base_price=Decimal("50000.00"),
+        party_size=4,
+        availability_mode=mode,
+        is_available=is_available,
+        deleted_at=deleted_at,
+    )
+    package.availability_windows = [
+        ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in windows or []
+    ]
+    db_session.add(package)
+    await db_session.commit()
+    return package
+
+
+async def _seed(
+    db_session,
+    package: TouristService,
+    user: User,
+    *,
+    day: date = TOMORROW,
+    status: ReservationStatus = PENDING,
+    expires_at: datetime = NOW + timedelta(minutes=10),
+) -> int:
+    """Commits a reservation, bypassing every rule, and returns its id."""
+    reservation = Reservation(
+        service_id=package.id,
+        user_id=user.id,
+        reservation_date=day,
+        status=status,
+        total_amount=Decimal("50000.00"),
+        party_size_snapshot=4,
+        expires_at=expires_at,
+    )
+    db_session.add(reservation)
+    await db_session.commit()
+    return reservation.id
+
+
+def _booking(package_id: int, day: date = TOMORROW) -> ReservationCreate:
+    """The body of a booking."""
+    return ReservationCreate(service_id=package_id, reservation_date=day)
+
+
+async def _reservations(db_session) -> dict[int, ReservationStatus]:
+    """Returns the status of every stored reservation, by id."""
+    rows = await db_session.execute(select(Reservation.id, Reservation.status))
+    return dict(rows.tuples().all())
+
+
+async def _audit_rows(db_session) -> list[tuple[str, str, AuditAction, str, Any]]:
+    """Returns every audit row as (entity, id, action, author, changes), by id."""
+    rows = await db_session.execute(
+        select(
+            AuditLog.entity_name,
+            AuditLog.entity_id,
+            AuditLog.action,
+            AuditLog.performed_by,
+            AuditLog.changes,
+        ).order_by(AuditLog.id)
+    )
+    return [tuple(row) for row in rows]
+
+
+# === The reservation is stored with its frozen price and its payment window ===
+
+
+async def test_a_tourist_books_a_package_for_tomorrow(db_session, persist_user, service_for):
+    """Happy path: pending, the package's price and size, 30 minutes to pay, one CREATE row."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+
+    reservation = await service_for().create_reservation(_booking(package.id), tourist)
+
+    answer = ReservationResponse.model_validate(reservation).model_dump(mode="json")
+    assert answer == {
+        "id": reservation.id,
+        "service_id": package.id,
+        "cedula": tourist.cedula,
+        "reservation_date": "2026-12-16",
+        "status": "pending",
+        "total_amount": "50000.00",
+        "party_size_snapshot": 4,
+        "expires_at": "2026-12-15T17:30:00Z",
+    }
+    assert await _reservations(db_session) == {reservation.id: PENDING}
+    assert await _audit_rows(db_session) == [
+        (
+            "Reservation",
+            str(reservation.id),
+            AuditAction.CREATE,
+            tourist.cedula,
+            {
+                "service_id": package.id,
+                "reservation_date": "2026-12-16",
+                "status": "pending",
+                "total_amount": "50000.00",
+                "party_size_snapshot": 4,
+                "expires_at": "2026-12-15T17:30:00Z",
+            },
+        )
+    ]
+
+
+async def test_the_payment_window_is_a_setting(db_session, persist_user, service_for):
+    """Edge case: the window comes from the settings, not from a fixed 30 (decision B3)."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+
+    reservation = await service_for(reservation_payment_minutes=1).create_reservation(
+        _booking(package.id), tourist
+    )
+
+    assert reservation.expires_at == NOW + timedelta(minutes=1)
+
+
+async def test_the_price_and_the_party_size_stay_frozen(db_session, persist_user, service_for):
+    """Edge case: changing the package later does not change the reservation (ADR-0002)."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+    reservation = await service_for().create_reservation(_booking(package.id), tourist)
+
+    package.base_price, package.party_size = Decimal("90000.00"), 8
+    await db_session.commit()
+    await db_session.refresh(reservation)
+
+    assert (reservation.total_amount, reservation.party_size_snapshot) == (Decimal("50000.00"), 4)
+
+
+async def test_today_is_the_date_in_colombia(
+    db_session, persist_user, service_for, monkeypatch: pytest.MonkeyPatch
+):
+    """Edge case: at 23:30 in Bogotá it is already the 16th in UTC, and the 16th is tomorrow."""
+    monkeypatch.setattr(
+        availability_rules, "utc_now", lambda: datetime(2026, 12, 16, 4, 30, tzinfo=UTC)
+    )
+    tourist = await persist_user()
+    package = await _package(db_session)
+
+    reservation = await service_for().create_reservation(_booking(package.id), tourist)
+
+    assert reservation.reservation_date == TOMORROW
+
+
+# === Rejections before any write: nothing is stored ===
+
+
+@pytest.mark.parametrize(
+    ("package_state", "day", "error"),
+    [
+        pytest.param({}, TOMORROW - timedelta(days=1), BusinessRuleViolationError, id="today"),
+        pytest.param({}, date(2026, 12, 1), BusinessRuleViolationError, id="past"),
+        pytest.param({}, date(2027, 12, 16), BusinessRuleViolationError, id="horizon-plus-one"),
+        pytest.param({"is_available": False}, TOMORROW, PackageNotBookableError, id="inactive"),
+        pytest.param({"deleted_at": NOW}, TOMORROW, NotFoundError, id="in-the-recycle-bin"),
+        pytest.param(
+            {"mode": AvailabilityMode.date_ranges, "windows": [JANUARY]},
+            TOMORROW,
+            PackageNotBookableError,
+            id="outside-the-windows",
+        ),
+        pytest.param(
+            {"mode": AvailabilityMode.date_ranges},
+            TOMORROW,
+            PackageNotBookableError,
+            id="date-ranges-without-windows",
+        ),
+        pytest.param(
+            {"windows": [JANUARY]},
+            date(2027, 1, 6),
+            PackageNotBookableError,
+            id="always-with-windows",
+        ),
+    ],
+)
+async def test_a_day_or_a_package_that_cannot_be_booked_stores_nothing(
+    db_session, persist_user, service_for, package_state, day, error
+):
+    """Unhappy path: 400 for the date sent, 409 for the package's state, 404 in the bin."""
+    tourist, other = await persist_user(), await persist_user()
+    package = await _package(db_session, **package_state)
+    overdue = await _seed(
+        db_session, package, other, day=date(2027, 2, 1), expires_at=NOW - timedelta(hours=1)
+    )
+
+    with pytest.raises(error):
+        await service_for().create_reservation(_booking(package.id, day), tourist)
+    await db_session.rollback()
+
+    assert await _reservations(db_session) == {overdue: PENDING}
+    assert await _audit_rows(db_session) == []
+
+
+async def test_a_package_that_does_not_exist_is_not_found(db_session, persist_user, service_for):
+    """Unhappy path: an id that names no package, deleted or not, is a 404."""
+    tourist = await persist_user()
+
+    with pytest.raises(NotFoundError):
+        await service_for().create_reservation(_booking(999), tourist)
+
+    assert await _reservations(db_session) == {}
+
+
+async def test_a_date_inside_a_window_is_booked(db_session, persist_user, service_for):
+    """Happy path: in date_ranges, both ends of a window may be booked."""
+    first, second = await persist_user(), await persist_user()
+    package = await _package(db_session, mode=AvailabilityMode.date_ranges, windows=[JANUARY])
+
+    one = await service_for().create_reservation(_booking(package.id, JANUARY[0]), first)
+    other = await service_for().create_reservation(_booking(package.id, JANUARY[1]), second)
+
+    assert await _reservations(db_session) == {one.id: PENDING, other.id: PENDING}
+
+
+# === The tourist's own state ===
+
+
+async def test_a_tourist_with_a_payable_pending_cannot_book_another(
+    db_session, persist_user, service_for
+):
+    """Unhappy path: one unpaid reservation at a time, in the whole platform (decision A6)."""
+    tourist = await persist_user()
+    package, other = await _package(db_session), await _package(db_session)
+    held = await _seed(db_session, other, tourist, day=date(2027, 2, 1))
+
+    with pytest.raises(PendingReservationExistsError):
+        await service_for().create_reservation(_booking(package.id), tourist)
+
+    assert await _reservations(db_session) == {held: PENDING}
+    assert await _audit_rows(db_session) == []
+
+
+async def test_the_tourist_own_pending_answers_before_a_taken_date(
+    db_session, persist_user, service_for
+):
+    """Edge case (C4): with both rules broken, the answer is about the tourist, not the other."""
+    tourist, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    await _seed(db_session, package, tourist, day=date(2027, 2, 1))
+    await _seed(db_session, package, other)
+
+    with pytest.raises(PendingReservationExistsError):
+        await service_for().create_reservation(_booking(package.id), tourist)
+
+
+async def test_an_ended_pending_of_the_tourist_expires_and_frees_her(
+    db_session, persist_user, service_for
+):
+    """Edge case: her pending that nobody expired yet expires now, by the system, and she books."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+    ended = await _seed(db_session, package, tourist, day=date(2027, 2, 1), expires_at=NOW)
+
+    reservation = await service_for().create_reservation(_booking(package.id), tourist)
+
+    assert await _reservations(db_session) == {ended: EXPIRED, reservation.id: PENDING}
+    rows = await _audit_rows(db_session)
+    assert [row[:4] for row in rows] == [
+        ("Reservation", str(ended), AuditAction.UPDATE, SYSTEM_ACTOR),
+        ("Reservation", str(reservation.id), AuditAction.CREATE, tourist.cedula),
+    ]
+    assert rows[0][4] == EXPIRED_CHANGE
+
+
+@pytest.mark.parametrize(
+    ("expired_ago", "settings", "refused"),
+    [
+        pytest.param([1, 2, 3], {}, True, id="three-in-the-last-hours"),
+        pytest.param([1, 2], {}, False, id="two"),
+        pytest.param([1, 2, 24], {}, False, id="the-oldest-just-left-the-window"),
+        pytest.param([1], {"unpaid_reservations_limit": 1}, True, id="a-limit-of-one"),
+        pytest.param(
+            [2, 3, 4], {"unpaid_reservations_window_hours": 1}, False, id="a-window-of-one-hour"
+        ),
+    ],
+)
+async def test_a_tourist_who_let_reservations_expire_unpaid_waits(
+    db_session, persist_user, service_for, expired_ago, settings, refused
+):
+    """Unhappy path and edges: counted by expires_at in the last 24 hours (decision A7)."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+    for n, hours in enumerate(expired_ago):
+        await _seed(
+            db_session,
+            package,
+            tourist,
+            day=date(2027, 2, 1 + n),
+            status=EXPIRED,
+            expires_at=NOW - timedelta(hours=hours),
+        )
+    service = service_for(**settings)
+
+    if refused:
+        with pytest.raises(UnpaidReservationsCooldownError):
+            await service.create_reservation(_booking(package.id), tourist)
+    else:
+        await service.create_reservation(_booking(package.id), tourist)
+
+    assert len(await _reservations(db_session)) == len(expired_ago) + (0 if refused else 1)
+
+
+async def test_an_ended_pending_that_nobody_expired_counts_for_the_wait(
+    db_session, persist_user, service_for
+):
+    """Edge case: three ended windows, one of them still pending in the table, are three."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+    for n, status in enumerate([EXPIRED, EXPIRED, PENDING]):
+        await _seed(
+            db_session,
+            package,
+            tourist,
+            day=date(2027, 2, 1 + n),
+            status=status,
+            expires_at=NOW - timedelta(hours=n + 1),
+        )
+
+    with pytest.raises(UnpaidReservationsCooldownError):
+        await service_for().create_reservation(_booking(package.id), tourist)
+    await db_session.rollback()
+
+    assert sorted((await _reservations(db_session)).values()) == [EXPIRED, EXPIRED, PENDING]
+
+
+# === The date of the package ===
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at"),
+    [
+        pytest.param(PENDING, NOW + timedelta(minutes=1), id="by-a-payable-pending"),
+        pytest.param(CONFIRMED, NOW - timedelta(days=1), id="by-a-confirmed-one"),
+    ],
+)
+async def test_a_date_held_by_another_tourist_cannot_be_booked(
+    db_session, persist_user, service_for, status, expires_at
+):
+    """Unhappy path: the index of ADR-0002 refuses it; the service says which rule it was."""
+    tourist, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    held = await _seed(db_session, package, other, status=status, expires_at=expires_at)
+
+    with pytest.raises(DateAlreadyReservedError):
+        await service_for().create_reservation(_booking(package.id), tourist)
+
+    assert await _reservations(db_session) == {held: status}
+    assert await _audit_rows(db_session) == []
+
+
+async def test_an_ended_pending_frees_its_date_and_every_ended_one_expires(
+    db_session, persist_user, service_for
+):
+    """Happy path (C1): the 10:30 case; the request expires every ended pending, of anyone."""
+    tourist, other, third = [await persist_user() for _ in range(3)]
+    package, elsewhere = await _package(db_session), await _package(db_session)
+    on_the_date = await _seed(db_session, package, other, expires_at=NOW - timedelta(minutes=30))
+    far_away = await _seed(
+        db_session, elsewhere, third, day=date(2027, 3, 1), expires_at=NOW - timedelta(days=2)
+    )
+
+    reservation = await service_for().create_reservation(_booking(package.id), tourist)
+
+    assert await _reservations(db_session) == {
+        on_the_date: EXPIRED,
+        far_away: EXPIRED,
+        reservation.id: PENDING,
+    }
+    rows = await _audit_rows(db_session)
+    assert [row[1:4] for row in rows] == [
+        (str(on_the_date), AuditAction.UPDATE, SYSTEM_ACTOR),
+        (str(far_away), AuditAction.UPDATE, SYSTEM_ACTOR),
+        (str(reservation.id), AuditAction.CREATE, tourist.cedula),
+    ]
+    assert [row[4] for row in rows[:2]] == [EXPIRED_CHANGE, EXPIRED_CHANGE]
+
+
+# === The three writes go together (decision B1) ===
+
+
+@pytest.mark.parametrize("with_an_ended_pending", [False, True], ids=["alone", "with-an-expiry"])
+async def test_a_failed_audit_write_stores_neither_the_reservation_nor_the_expiries(
+    db_session, persist_user, service_for, with_an_ended_pending
+):
+    """Unhappy path: with the audit table gone, the commit fails and nothing is stored."""
+    tourist, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    stored = {}
+    if with_an_ended_pending:
+        ended = await _seed(db_session, package, other, expires_at=NOW - timedelta(minutes=30))
+        stored = {ended: PENDING}
+    await db_session.execute(text("DROP TABLE audit_logs"))
+    await db_session.commit()
+
+    with pytest.raises(OperationalError):
+        await service_for().create_reservation(_booking(package.id), tourist)
+    await db_session.rollback()
+
+    assert await _reservations(db_session) == stored
+
+
+async def test_a_refusal_the_service_cannot_name_rolls_back_and_is_raised(
+    db_session, persist_user, service_for
+):
+    """Edge case: a constraint that is neither index is raised as it is, and nothing stays."""
+    tourist, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    ended = await _seed(
+        db_session, package, other, day=date(2027, 2, 1), expires_at=NOW - timedelta(minutes=30)
+    )
+    await db_session.execute(
+        text(
+            "CREATE TRIGGER refuse_reservations BEFORE INSERT ON reservations "
+            "BEGIN SELECT RAISE(ABORT, 'refused'); END"
+        )
+    )
+    await db_session.commit()
+
+    with pytest.raises(IntegrityError):
+        await service_for().create_reservation(_booking(package.id), tourist)
+    await db_session.rollback()
+
+    assert await _reservations(db_session) == {ended: PENDING}
+    assert await _audit_rows(db_session) == []
~~~~

### Anexo J — fase J (ruta y guard)

~~~~diff
diff --git a/app/api/dependencies.py b/app/api/dependencies.py
index 4ad5f68..a1d6282 100644
--- a/app/api/dependencies.py
+++ b/app/api/dependencies.py
@@ -11,10 +11,13 @@ from app.core.storage import AzureStorageClient
 from app.db.database import get_db
 from app.models.user import User, UserRole
 from app.repositories.audit_repository import AuditRepository
+from app.repositories.reservation_repository import ReservationRepository
 from app.repositories.service_repository import ServiceRepository
+from app.repositories.unit_of_work import UnitOfWork
 from app.repositories.user_repository import UserRepository
 from app.schemas.token import TokenData
 from app.services.audit_service import AuditService
+from app.services.reservation_service import ReservationService
 from app.services.tourist_services_service import TouristServicesService
 from app.services.user_access_policy import UserAccessPolicy
 from app.services.user_service import UserService
@@ -85,6 +88,32 @@ def get_service_service(
     return TouristServicesService(service_repo, audit_service, storage_client)
 
 
+def get_reservation_service(
+    db: AsyncSession = Depends(get_db),
+    settings: Settings = Depends(get_settings),
+) -> ReservationService:
+    """Builds the reservation service over the request's session.
+
+    Every repository and the unit of work share that one session, so the service stores its
+    writes together or not at all (ADR-0030). The payment window and the wait after unpaid
+    reservations come from the injected settings (ADR-0013).
+
+    Args:
+        db (AsyncSession): The request's session.
+        settings (Settings): Application settings.
+
+    Returns:
+        ReservationService: The service, ready for one request.
+    """
+    return ReservationService(
+        ReservationRepository(db),
+        ServiceRepository(db),
+        AuditService(AuditRepository(db)),
+        UnitOfWork(db),
+        settings,
+    )
+
+
 # --- ENDPOINT ACCESS CONTROL ---
 
 
@@ -190,6 +219,31 @@ async def get_current_superadmin_user(current_user: User = Depends(get_current_u
     return current_user
 
 
+async def get_current_tourist_user(current_user: User = Depends(get_current_user)) -> User:
+    """Lets only tourists through: the role guard of the routes where a tourist books.
+
+    An admin or a superadmin does not book with an administrative account (ADR-0028). Built
+    on get_current_user, so an active tourist passes whether or not they verified their email
+    (ADR-0028). As a route dependency it runs before body validation: any other role gets 403
+    whatever the body.
+
+    Args:
+        current_user (User): The active user resolved from the JWT session.
+
+    Returns:
+        User: The same user, once known to be a tourist.
+
+    Raises:
+        HTTPException: 403 Forbidden if the user's role is not 'tourist'.
+    """
+    if current_user.role != UserRole.tourist:
+        raise HTTPException(
+            status_code=status.HTTP_403_FORBIDDEN,
+            detail="Solo una cuenta de turista puede hacer esta acción.",
+        )
+    return current_user
+
+
 # --- IDENTITY ALIASES (ADR-0012, point 5) ---
 # The single way a handler receives the caller under a guard: the alias names the guard, so
 # the signature says with which right the route acts.
@@ -197,3 +251,4 @@ async def get_current_superadmin_user(current_user: User = Depends(get_current_u
 UserDep = Annotated[User, Depends(get_current_user)]
 AdminDep = Annotated[User, Depends(get_current_admin_user)]
 SuperadminDep = Annotated[User, Depends(get_current_superadmin_user)]
+TouristDep = Annotated[User, Depends(get_current_tourist_user)]
diff --git a/app/api/routers/reservation.py b/app/api/routers/reservation.py
new file mode 100644
index 0000000..3ab306e
--- /dev/null
+++ b/app/api/routers/reservation.py
@@ -0,0 +1,32 @@
+"""Reservation routes (BE-70): a tourist books a package on a date."""
+
+from fastapi import APIRouter, Depends, status
+
+from app.api.dependencies import TouristDep, get_reservation_service
+from app.models.reservation import Reservation
+from app.schemas.reservation import ReservationCreate, ReservationResponse
+from app.services.reservation_service import ReservationService
+
+router = APIRouter()
+
+
+@router.post("/", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
+async def create_reservation(
+    booking: ReservationCreate,
+    tourist: TouristDep,
+    reservation_service: ReservationService = Depends(get_reservation_service),
+) -> Reservation:
+    """Protected endpoint: a tourist books a package on a date.
+
+    The answer is the pending reservation with the instant its payment window ends; the
+    window's length is a setting, so the answer gives the instant and no text names a length.
+
+    Args:
+        booking (ReservationCreate): The package and the date.
+        tourist (User): The tourist who books, resolved by the tourist guard.
+        reservation_service (ReservationService): Injected business-logic service.
+
+    Returns:
+        ReservationResponse: The stored reservation, with the cedula of its tourist.
+    """
+    return await reservation_service.create_reservation(booking, tourist)
diff --git a/app/main.py b/app/main.py
index b74c158..ed870e4 100644
--- a/app/main.py
+++ b/app/main.py
@@ -4,7 +4,7 @@ from fastapi.middleware.cors import CORSMiddleware
 from fastapi.responses import JSONResponse
 from sqlalchemy.exc import IntegrityError
 
-from app.api.routers import audit, service, user
+from app.api.routers import audit, reservation, service, user
 from app.core.config import get_settings
 from app.core.exceptions import (
     AccountNotActiveError,
@@ -55,6 +55,8 @@ async def validation_exception_handler(request: Request, exc: RequestValidationE
         "availability_windows": "franjas de fechas",
         "start_date": "fecha de inicio",
         "end_date": "fecha final",
+        "service_id": "paquete",
+        "reservation_date": "fecha de la reserva",
     }
 
     for error in exc.errors():
@@ -213,6 +215,7 @@ app.add_middleware(
 app.include_router(user.router, prefix="/usuarios", tags=["Usuarios"])
 app.include_router(service.router, prefix="/servicios", tags=["Servicios Turísticos"])
 app.include_router(audit.router, prefix="/auditoria", tags=["Auditoría"])
+app.include_router(reservation.router, prefix="/reservas", tags=["Reservas"])
 
 
 @app.get("/", tags=["Health Check"])
diff --git a/tests/test_reservations.py b/tests/test_reservations.py
new file mode 100644
index 0000000..c5055e6
--- /dev/null
+++ b/tests/test_reservations.py
@@ -0,0 +1,291 @@
+"""Integration tests of POST /reservas/ (BE-70; ADR-0028, ADR-0029).
+
+A tourist books a package on a date. The rules' clock is fixed at 15 Dec 2026, noon in Bogotá.
+Each rejection answers {"detail": text} with the code of ADR-0029, stores nothing, and never
+shows anything of another tourist or of another reservation (decision B5).
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
+from typing import Any
+
+import pytest
+from sqlalchemy import select
+
+from app.core.config import get_settings
+from app.main import app
+from app.models.audit import AuditAction, AuditLog
+from app.models.reservation import Reservation, ReservationStatus
+from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
+from app.models.user import User
+from app.services import availability_rules
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+TOMORROW = date(2026, 12, 16)
+JANUARY = (date(2027, 1, 5), date(2027, 1, 10))
+ANSWER_KEYS = {
+    "id",
+    "service_id",
+    "cedula",
+    "reservation_date",
+    "status",
+    "total_amount",
+    "party_size_snapshot",
+    "expires_at",
+}
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the reservation service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+async def _package(
+    db_session,
+    *,
+    mode: AvailabilityMode = AvailabilityMode.always,
+    windows: list[tuple[date, date]] | None = None,
+    is_available: bool = True,
+    deleted_at: datetime | None = None,
+) -> TouristService:
+    """Commits a package, through the ORM and bypassing every rule, and returns it."""
+    package = TouristService(
+        name="Ruta De Las Reservas Del Prado",
+        base_price=Decimal("50000.00"),
+        party_size=4,
+        availability_mode=mode,
+        is_available=is_available,
+        deleted_at=deleted_at,
+    )
+    package.availability_windows = [
+        ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in windows or []
+    ]
+    db_session.add(package)
+    await db_session.commit()
+    return package
+
+
+async def _seed(
+    db_session,
+    package: TouristService,
+    user: User,
+    *,
+    day: date = TOMORROW,
+    status: ReservationStatus = ReservationStatus.pending,
+    expires_at: datetime = NOW + timedelta(minutes=10),
+) -> int:
+    """Commits a reservation, bypassing every rule, and returns its id."""
+    reservation = Reservation(
+        service_id=package.id,
+        user_id=user.id,
+        reservation_date=day,
+        status=status,
+        total_amount=Decimal("50000.00"),
+        party_size_snapshot=4,
+        expires_at=expires_at,
+    )
+    db_session.add(reservation)
+    await db_session.commit()
+    return reservation.id
+
+
+async def _book(client, headers: dict[str, str], body: dict[str, Any]):
+    """Sends a booking."""
+    return await client.post("/reservas/", json=body, headers=headers)
+
+
+def _body(package_id: int, day: date = TOMORROW) -> dict[str, Any]:
+    """The JSON of a booking."""
+    return {"service_id": package_id, "reservation_date": day.isoformat()}
+
+
+async def _reservation_ids(db_session) -> list[int]:
+    """Returns the id of every stored reservation."""
+    return list(
+        (await db_session.execute(select(Reservation.id).order_by(Reservation.id))).scalars()
+    )
+
+
+async def test_a_tourist_books_and_reads_the_end_of_the_payment_window(
+    client, db_session, persist_user, make_auth_headers
+):
+    """Happy path: 201 with the reservation, the tourist's cedula and the instant to pay by."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+
+    response = await _book(client, make_auth_headers(tourist), _body(package.id))
+
+    assert response.status_code == 201
+    answer = response.json()
+    assert answer == {
+        "id": answer["id"],
+        "service_id": package.id,
+        "cedula": tourist.cedula,
+        "reservation_date": "2026-12-16",
+        "status": "pending",
+        "total_amount": "50000.00",
+        "party_size_snapshot": 4,
+        "expires_at": "2026-12-15T17:30:00Z",
+    }
+    assert await _reservation_ids(db_session) == [answer["id"]]
+    audit = (await db_session.execute(select(AuditLog))).scalars().all()
+    assert [(row.entity_id, row.action, row.performed_by) for row in audit] == [
+        (str(answer["id"]), AuditAction.CREATE, tourist.cedula)
+    ]
+
+
+async def test_the_payment_window_comes_from_the_settings(
+    client, db_session, persist_user, make_auth_headers
+):
+    """Edge case: with a one-minute window, the answer says one minute from now (decision B3)."""
+    tourist = await persist_user()
+    package = await _package(db_session)
+    short = get_settings().model_copy(update={"reservation_payment_minutes": 1})
+    app.dependency_overrides[get_settings] = lambda: short
+
+    response = await _book(client, make_auth_headers(tourist), _body(package.id))
+
+    assert response.status_code == 201
+    assert response.json()["expires_at"] == "2026-12-15T17:01:00Z"
+
+
+@pytest.mark.parametrize(
+    "verified_at",
+    [pytest.param(None, id="never-verified"), pytest.param(NOW, id="verified")],
+)
+async def test_an_active_tourist_books_whether_or_not_the_email_was_verified(
+    client, db_session, persist_user, make_auth_headers, verified_at
+):
+    """Edge case (decision B6): the only door is is_active, as in the login."""
+    tourist = await persist_user(email_verified_at=verified_at)
+    package = await _package(db_session)
+
+    response = await _book(client, make_auth_headers(tourist), _body(package.id))
+
+    assert response.status_code == 201
+    assert set(response.json()) == ANSWER_KEYS
+
+
+async def _other_tourist_holding(db_session, persist_user, package: TouristService) -> User:
+    """Persists a tourist with a payable pending reservation of the package, tomorrow."""
+    other: User = await persist_user(first_name="Otraturista", last_name="Ajena")
+    await _seed(db_session, package, other)
+    return other
+
+
+@pytest.mark.parametrize(
+    ("case", "expected"),
+    [
+        pytest.param("unknown-package", 404, id="unknown-package"),
+        pytest.param("today", 400, id="today"),
+        pytest.param("past-the-horizon", 400, id="past-the-horizon"),
+        pytest.param("inactive", 409, id="inactive"),
+        pytest.param("in-the-recycle-bin", 404, id="in-the-recycle-bin"),
+        pytest.param("outside-the-windows", 409, id="outside-the-windows"),
+        pytest.param("malformed", 409, id="malformed"),
+        pytest.param("unpaid-expired", 409, id="three-expired-unpaid"),
+        pytest.param("own-pending", 409, id="own-pending"),
+        pytest.param("taken", 409, id="date-taken-by-another"),
+        pytest.param("taken-and-own-pending", 409, id="both"),
+    ],
+)
+async def test_a_rejection_answers_its_code_and_shows_nobody_else(
+    client, db_session, persist_user, make_auth_headers, case, expected
+):
+    """Unhappy path: the code of ADR-0029, only a detail, and no data of another reservation."""
+    tourist = await persist_user()
+    states: dict[str, dict[str, Any]] = {
+        "inactive": {"is_available": False},
+        "in-the-recycle-bin": {"is_available": False, "deleted_at": NOW},
+        "outside-the-windows": {"mode": AvailabilityMode.date_ranges, "windows": [JANUARY]},
+        "malformed": {"mode": AvailabilityMode.date_ranges},
+    }
+    state = states.get(case, {})
+    package = await _package(db_session, **state)
+    elsewhere = await _package(db_session)
+    other = await _other_tourist_holding(
+        db_session, persist_user, package if case.startswith("taken") else elsewhere
+    )
+    if case in ("own-pending", "taken-and-own-pending"):
+        await _seed(db_session, elsewhere, tourist, day=date(2027, 2, 1))
+    if case == "unpaid-expired":
+        for n in range(3):
+            await _seed(
+                db_session,
+                elsewhere,
+                tourist,
+                day=date(2027, 2, 2 + n),
+                status=ReservationStatus.expired,
+                expires_at=NOW - timedelta(hours=n + 1),
+            )
+    day = {"today": NOW.date(), "past-the-horizon": date(2027, 12, 16)}.get(case, TOMORROW)
+    package_id = 999 if case == "unknown-package" else package.id
+    stored = await _reservation_ids(db_session)
+
+    response = await _book(client, make_auth_headers(tourist), _body(package_id, day))
+
+    assert response.status_code == expected
+    body = response.json()
+    assert set(body) == {"detail"}
+    assert isinstance(body["detail"], str)
+    for private in (other.cedula, other.email, other.first_name, other.last_name):
+        assert private not in response.text
+    assert await _reservation_ids(db_session) == stored
+
+
+async def test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist(
+    client, db_session, persist_user, make_auth_headers
+):
+    """Edge case (P3): an id in the recycle bin gets the code and the body of an unknown id, so
+    the answer does not tell which ids existed; the route books a package out of the bin."""
+    tourist = await persist_user()
+    binned = await _package(db_session, is_available=False, deleted_at=NOW)
+    live = await _package(db_session)
+    headers = make_auth_headers(tourist)
+
+    in_the_bin = await _book(client, headers, _body(binned.id))
+    unknown = await _book(client, headers, _body(999))
+    booked = await _book(client, headers, _body(live.id))
+
+    assert in_the_bin.status_code == 404
+    assert (unknown.status_code, unknown.json()) == (in_the_bin.status_code, in_the_bin.json())
+    assert booked.status_code == 201
+    assert await _reservation_ids(db_session) == [booked.json()["id"]]
+
+
+@pytest.mark.parametrize(
+    ("body", "fields"),
+    [
+        pytest.param({}, ["service_id", "reservation_date"], id="empty"),
+        pytest.param({"service_id": 1}, ["reservation_date"], id="no-date"),
+        pytest.param(
+            {"service_id": 1, "reservation_date": "2026-13-40"}, ["reservation_date"], id="bad-date"
+        ),
+        pytest.param(
+            {"service_id": 0, "reservation_date": "2026-12-16"}, ["service_id"], id="service-zero"
+        ),
+    ],
+)
+async def test_a_malformed_booking_is_422_and_stores_nothing(
+    client, db_session, persist_user, make_auth_headers, body, fields
+):
+    """Unhappy path: the DTO rejects the body before the service is called."""
+    tourist = await persist_user()
+
+    response = await _book(client, make_auth_headers(tourist), body)
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == fields
+    assert await _reservation_ids(db_session) == []
+
+
+async def test_the_openapi_publishes_the_route_and_its_bodies(client):
+    """Edge case: the contract the client reads: what it sends and what it gets back."""
+    spec = (await client.get("/openapi.json")).json()
+
+    post = spec["paths"]["/reservas/"]["post"]
+    schemas = spec["components"]["schemas"]
+    assert set(post["responses"]) == {"201", "422"}
+    assert sorted(schemas["ReservationCreate"]["required"]) == ["reservation_date", "service_id"]
+    assert set(schemas["ReservationResponse"]["properties"]) == ANSWER_KEYS
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index 039299b..8c79741 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -23,13 +23,14 @@ class ProtectedRoute(NamedTuple):
         method: HTTP method, upper case.
         path: Path template as declared in app.routes (e.g. "/servicios/{service_id}").
         guard: "superadmin" for get_current_superadmin_user, "admin" for
-            get_current_admin_user, "user" for get_current_user.
+            get_current_admin_user, "user" for get_current_user, "tourist" for
+            get_current_tourist_user.
         body: JSON body sent with the request; None sends no body.
     """
 
     method: str
     path: str
-    guard: Literal["superadmin", "admin", "user"]
+    guard: Literal["superadmin", "admin", "user", "tourist"]
     body: dict[str, Any] | None = None
 
 
@@ -54,6 +55,7 @@ PROTECTED_ROUTES: tuple[ProtectedRoute, ...] = (
     ProtectedRoute("GET", "/usuarios/mi-perfil", "user"),
     ProtectedRoute("DELETE", "/usuarios/{cedula}", "user"),
     ProtectedRoute("PATCH", "/usuarios/{cedula}", "user", _EMPTY_BODY),
+    ProtectedRoute("POST", "/reservas/", "tourist", _EMPTY_BODY),
 )
 
 # Every route a tourist may not enter: the admin ones and the superadmin ones.
@@ -67,6 +69,11 @@ SUPERADMIN_ROUTES: tuple[ProtectedRoute, ...] = tuple(
 
 USER_ROUTES: tuple[ProtectedRoute, ...] = tuple(r for r in PROTECTED_ROUTES if r.guard == "user")
 
+# Every route only a tourist may enter (ADR-0028): an admin and a superadmin get 403.
+TOURIST_ROUTES: tuple[ProtectedRoute, ...] = tuple(
+    r for r in PROTECTED_ROUTES if r.guard == "tourist"
+)
+
 # What each user route answers a tourist once its guard lets them through, with _PATH_PARAMS and
 # the table's body: the tourist's own profile, and 404 for a cedula that names no account.
 _TOURIST_PAST_USER_GUARD: dict[tuple[str, str], int] = {
@@ -75,6 +82,12 @@ _TOURIST_PAST_USER_GUARD: dict[tuple[str, str], int] = {
     ("PATCH", "/usuarios/{cedula}"): 404,
 }
 
+# What each tourist route answers a tourist once its guard lets them through, with the table's
+# body: validation's 422 for the empty body.
+_TOURIST_PAST_TOURIST_GUARD: dict[tuple[str, str], int] = {
+    ("POST", "/reservas/"): 422,
+}
+
 PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
     {
         ("POST", "/usuarios/registro"),
@@ -159,8 +172,8 @@ async def test_protected_route_rejects_verification_token_as_bearer(
 ) -> None:
     """An email verification token gets 401 from every protected route, Bearer challenge included.
 
-    It belongs to an active superadmin, who passes every role guard: only the token's scope
-    can stop the request (BE-42).
+    It belongs to an active superadmin, who passes every role guard but the tourist's, and the
+    scope is read before any role: only the token's scope can stop the request (BE-42).
     """
     superadmin = await persist_user(role=UserRole.superadmin)
     token = create_verification_token(superadmin.email)
@@ -229,6 +242,39 @@ async def test_user_route_lets_tourist_through(
     assert response.status_code == _TOURIST_PAST_USER_GUARD.get((route.method, route.path))
 
 
+@pytest.mark.parametrize("role", [UserRole.admin, UserRole.superadmin])
+@pytest.mark.parametrize("route", TOURIST_ROUTES, ids=_route_id)
+async def test_tourist_route_rejects_admin_and_superadmin(
+    client, persist_user, make_auth_headers, route: ProtectedRoute, role: UserRole
+) -> None:
+    """An administrative account gets 403 from every tourist route, before body validation."""
+    account = await persist_user(role=role)
+
+    response = await client.request(
+        route.method, _url(route), json=route.body, headers=make_auth_headers(account)
+    )
+
+    assert response.status_code == 403
+    assert "www-authenticate" not in response.headers
+    body = response.json()
+    assert set(body) == {"detail"}
+    assert isinstance(body["detail"], str)
+
+
+@pytest.mark.parametrize("route", TOURIST_ROUTES, ids=_route_id)
+async def test_tourist_route_lets_tourist_through(
+    client, persist_user, make_auth_headers, route: ProtectedRoute
+) -> None:
+    """A tourist's valid token passes the guard of every tourist route, so the handler answers."""
+    tourist = await persist_user(role=UserRole.tourist)
+
+    response = await client.request(
+        route.method, _url(route), json=route.body, headers=make_auth_headers(tourist)
+    )
+
+    assert response.status_code == _TOURIST_PAST_TOURIST_GUARD.get((route.method, route.path))
+
+
 def test_route_tables_have_no_repeated_or_shared_entries() -> None:
     """Each protected (method, path) is listed once, and never in PUBLIC_ROUTES as well.
 
~~~~

### Anexo K — fase K (respuesta del recorte)

~~~~diff
diff --git a/app/api/routers/service.py b/app/api/routers/service.py
index f1d5d05..6d1d5bf 100644
--- a/app/api/routers/service.py
+++ b/app/api/routers/service.py
@@ -1,6 +1,11 @@
 from fastapi import APIRouter, Depends, File, UploadFile, status
 
-from app.api.dependencies import AdminDep, get_current_admin_user, get_service_service
+from app.api.dependencies import (
+    AdminDep,
+    get_current_admin_user,
+    get_reservation_service,
+    get_service_service,
+)
 from app.core.storage import StagedImage
 from app.schemas.message import MessageResponse
 from app.schemas.service import (
@@ -10,7 +15,9 @@ from app.schemas.service import (
     ServiceListResponse,
     ServiceMessageResponse,
     ServiceUpdate,
+    ServiceUpdateResponse,
 )
+from app.services.reservation_service import ReservationService
 from app.services.tourist_services_service import TouristServicesService
 
 # -------------------------------------------------------------------
@@ -147,28 +154,38 @@ async def listar_eliminados(service_service: TouristServicesService = Depends(ge
     return await service_service.list_deleted_packages()
 
 
-@admin_router.put("/{service_id}", response_model=ServiceDetailResponse)
+@admin_router.put("/{service_id}", response_model=ServiceUpdateResponse)
 async def modificar_paquete(
     service_id: int,
     update_payload: ServiceUpdate,
     usuario_actual: AdminDep,
     service_service: TouristServicesService = Depends(get_service_service),
-):
+    reservation_service: ReservationService = Depends(get_reservation_service),
+) -> ServiceUpdateResponse:
     """Protected Endpoint: Modifies existing attributes of a target package.
 
     Expects a partial or full JSON payload. Image URL lists are handled through
-    absolute replacement (destructive update).
+    absolute replacement (destructive update). The answer also lists the live reservations
+    left on dates the package no longer offers, without touching any (BE-70).
 
     Args:
         service_id (int): The unique identifier of the package to update.
         update_payload (ServiceUpdate): Partial DTO containing only modified fields.
         usuario_actual (User): Authenticated administrator executing the mutation.
         service_service (TouristServicesService): Injected business-logic service.
+        reservation_service (ReservationService): Injected service that reads the reservations.
 
     Returns:
-        ServiceDetailResponse: JSON representation of the refreshed package.
+        ServiceUpdateResponse: The refreshed package and the reservations it left outside.
     """
-    return await service_service.update_package_details(service_id, update_payload, usuario_actual)
+    package = await service_service.update_package_details(
+        service_id, update_payload, usuario_actual
+    )
+    left_outside = await reservation_service.reservations_left_outside(package)
+    detail = ServiceDetailResponse.model_validate(package)
+    return ServiceUpdateResponse.model_validate(
+        {**dict(detail), "reservations_left_outside": left_outside}
+    )
 
 
 @admin_router.patch("/{service_id}/activar", response_model=MessageResponse)
diff --git a/app/schemas/service.py b/app/schemas/service.py
index 47421b1..686fb97 100644
--- a/app/schemas/service.py
+++ b/app/schemas/service.py
@@ -3,8 +3,9 @@ from decimal import Decimal
 from itertools import pairwise
 from typing import Annotated
 
-from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator
+from pydantic import AliasPath, BaseModel, ConfigDict, Field, HttpUrl, field_validator
 
+from app.models.reservation import ReservationStatus
 from app.models.service import AvailabilityMode, ServiceCategory
 from app.schemas.message import MessageResponse
 from app.schemas.partial_update import NoExplicitNull
@@ -191,6 +192,39 @@ class ServiceDetailResponse(BaseModel):
     model_config = ConfigDict(from_attributes=True)
 
 
+class ReservationLeftOutside(BaseModel):
+    """A live reservation on a date its package no longer offers (BE-70).
+
+    The admin who edited the package reads which reservation and whose, to act on it
+    (backlog BE-71); the tourist is shown by the cedula and never by the id.
+
+    Attributes:
+        id: The reservation's id.
+        cedula: The cedula of its tourist.
+        reservation_date: The day of the service, which the package no longer offers.
+        status: pending or confirmed.
+    """
+
+    model_config = ConfigDict(from_attributes=True)
+
+    id: int
+    cedula: str = Field(validation_alias=AliasPath("user", "cedula"))
+    reservation_date: date
+    status: ReservationStatus
+
+
+class ServiceUpdateResponse(ServiceDetailResponse):
+    """Answer of PUT /servicios/{id}: the package, and the live reservations it left outside.
+
+    Extends ServiceDetailResponse, another output DTO (backlog A9). The list holds the live
+    reservations, from today in Colombia on, on dates the package no longer offers, by date;
+    empty when there is none. It is the state after the edit and not what this request
+    changed, so a reservation left outside by an earlier edit is listed again (BE-70).
+    """
+
+    reservations_left_outside: list[ReservationLeftOutside]
+
+
 class ServiceImageOutput(BaseModel):
     image_urls: list[HttpUrl] = Field(default_factory=list, max_length=10)
 
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
index c0e078c..925a708 100644
--- a/app/services/reservation_service.py
+++ b/app/services/reservation_service.py
@@ -15,6 +15,7 @@ from app.core.exceptions import (
 )
 from app.models.audit import AuditAction
 from app.models.reservation import Reservation, ReservationStatus
+from app.models.service import TouristService
 from app.models.user import User
 from app.repositories.reservation_repository import ReservationRepository
 from app.repositories.service_repository import ServiceRepository
@@ -162,3 +163,29 @@ class ReservationService:
         )
         await self.unit_of_work.commit()
         return reservation
+
+    async def reservations_left_outside(self, package: TouristService) -> list[Reservation]:
+        """Returns a package's live reservations, from today on, on dates it does not offer.
+
+        Live means confirmed, or pending within its payment window: one whose window ended
+        holds nothing and is not listed, marked expired or not (ADR-0028). It writes nothing
+        and touches no reservation; what ASOPRADO does with them is backlog BE-71.
+
+        Args:
+            package: The package as stored, with its windows loaded.
+
+        Returns:
+            The reservations, by date, with their tourist loaded.
+        """
+        now = availability_rules.utc_now()
+        windows = [(window.start_date, window.end_date) for window in package.availability_windows]
+        live = await self.reservation_repo.live_from(
+            package.id, availability_rules.colombia_today(), now
+        )
+        return [
+            reservation
+            for reservation in live
+            if not availability_rules.offers_day(
+                package.availability_mode, windows, reservation.reservation_date
+            )
+        ]
diff --git a/tests/test_package_availability.py b/tests/test_package_availability.py
index 7442696..38d13a2 100644
--- a/tests/test_package_availability.py
+++ b/tests/test_package_availability.py
@@ -21,7 +21,7 @@ from app.main import app
 from app.models.audit import AuditAction, AuditLog
 from app.models.reservation import Reservation, ReservationStatus
 from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
-from app.models.user import UserRole
+from app.models.user import User, UserRole
 from app.services import availability_rules
 
 TEMP_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/cover.jpg"
@@ -34,7 +34,7 @@ DEC_31 = date(2026, 12, 31)
 JAN_5 = date(2027, 1, 5)
 JAN_10 = date(2027, 1, 10)
 
-# Keys of ServiceDetailResponse, the answer of POST and PUT /servicios.
+# Keys of ServiceDetailResponse, the answer of POST /servicios; PUT adds one (BE-70).
 DETAIL_KEYS = {
     "name",
     "description",
@@ -49,6 +49,7 @@ DETAIL_KEYS = {
     "deleted_at",
     "images",
 }
+UPDATE_KEYS = DETAIL_KEYS | {"reservations_left_outside"}
 
 
 @pytest.fixture(autouse=True)
@@ -393,39 +394,188 @@ async def test_update_replaces_the_list_and_audits_the_old_and_the_new(
     ]
 
 
-async def test_shortening_a_window_leaves_its_reservations_as_they_are(
+async def _hold(
+    db_session,
+    package: TouristService,
+    user: User,
+    day: date,
+    *,
+    status: ReservationStatus = ReservationStatus.pending,
+    expires_at: datetime = datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
+) -> int:
+    """Seeds a reservation through the ORM; by default pending and payable until 18:00 UTC."""
+    reservation = Reservation(
+        service_id=package.id,
+        user_id=user.id,
+        reservation_date=day,
+        status=status,
+        total_amount=Decimal("50000.00"),
+        party_size_snapshot=4,
+        expires_at=expires_at,
+    )
+    db_session.add(reservation)
+    await db_session.commit()
+    return reservation.id
+
+
+async def _reservation_rows(db_session) -> list[tuple[int, date, ReservationStatus]]:
+    """Returns every stored reservation as (id, date, status), by id."""
+    rows = await db_session.execute(
+        select(Reservation.id, Reservation.reservation_date, Reservation.status).order_by(
+            Reservation.id
+        )
+    )
+    return [tuple(row) for row in rows]
+
+
+async def test_shortening_a_window_tells_which_reservations_it_left_outside(
     client, db_session, admin_headers, persist_user
 ):
-    """Edge case: a reservation left outside the windows is not touched, and the answer is
-    only the package (decision 9; what to tell about it comes with backlog BE-70)."""
+    """Happy path (BE-70): the reservations stay as they were, and the answer names the one
+    left outside, by its tourist's cedula (decision 9 of BE-73, decision A10 of BE-70)."""
     package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
-    tourist = await persist_user()
+    tourist, other = await persist_user(), await persist_user()
     christmas = date(2026, 12, 25)
-    expires_at = datetime(2026, 12, 15, 18, 0, tzinfo=UTC)
-    db_session.add(
-        Reservation(
-            service_id=package.id,
-            user_id=tourist.id,
-            reservation_date=christmas,
-            status=ReservationStatus.pending,
-            total_amount=Decimal("50000.00"),
-            party_size_snapshot=4,
-            expires_at=expires_at,
-        )
-    )
-    await db_session.commit()
+    outside = await _hold(db_session, package, tourist, christmas)
+    await _hold(db_session, package, other, DEC_20)
+    before = await _reservation_rows(db_session)
 
     response = await _put(
         client, admin_headers, package.id, {"availability_windows": [_window(DEC_1, DEC_20)]}
     )
 
     assert response.status_code == 200
-    assert set(response.json()) == DETAIL_KEYS
+    answer = response.json()
+    assert set(answer) == UPDATE_KEYS
+    assert answer["reservations_left_outside"] == [
+        {
+            "id": outside,
+            "cedula": tourist.cedula,
+            "reservation_date": "2026-12-25",
+            "status": "pending",
+        }
+    ]
     assert await _stored_windows(db_session) == [(package.id, DEC_1, DEC_20)]
-    rows = await db_session.execute(
-        select(Reservation.service_id, Reservation.reservation_date, Reservation.status)
+    assert await _reservation_rows(db_session) == before
+
+
+async def test_a_confirmed_reservation_left_outside_is_listed_and_by_date(
+    client, db_session, admin_headers, persist_user
+):
+    """Happy path: confirmed ones count whatever their expires_at; today counts; by date."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
+    first, second = await persist_user(), await persist_user()
+    late = await _hold(
+        db_session,
+        package,
+        first,
+        DEC_31,
+        status=ReservationStatus.confirmed,
+        expires_at=datetime(2026, 12, 1, tzinfo=UTC),
+    )
+    today = await _hold(db_session, package, second, DEC_15)
+
+    response = await _put(
+        client, admin_headers, package.id, {"availability_windows": [_window(DEC_20, DEC_20)]}
     )
-    assert [tuple(row) for row in rows] == [(package.id, christmas, ReservationStatus.pending)]
+
+    assert response.status_code == 200
+    assert [
+        (item["id"], item["cedula"], item["status"])
+        for item in response.json()["reservations_left_outside"]
+    ] == [(today, second.cedula, "pending"), (late, first.cedula, "confirmed")]
+
+
+@pytest.mark.parametrize(
+    ("day", "status", "expires_at", "elsewhere"),
+    [
+        pytest.param(
+            date(2026, 12, 25),
+            ReservationStatus.pending,
+            datetime(2026, 12, 15, 17, 0, tzinfo=UTC),
+            False,
+            id="a-pending-whose-window-ended",
+        ),
+        pytest.param(
+            date(2026, 12, 25),
+            ReservationStatus.expired,
+            datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
+            False,
+            id="expired",
+        ),
+        pytest.param(
+            date(2026, 12, 25),
+            ReservationStatus.cancelled,
+            datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
+            False,
+            id="cancelled",
+        ),
+        pytest.param(
+            date(2026, 12, 14),
+            ReservationStatus.confirmed,
+            datetime(2026, 12, 1, tzinfo=UTC),
+            False,
+            id="a-day-before-today",
+        ),
+        pytest.param(
+            date(2026, 12, 25),
+            ReservationStatus.confirmed,
+            datetime(2026, 12, 1, tzinfo=UTC),
+            True,
+            id="of-another-package",
+        ),
+    ],
+)
+async def test_a_reservation_that_holds_no_date_ahead_of_this_package_is_not_listed(
+    client, db_session, admin_headers, persist_user, day, status, expires_at, elsewhere
+):
+    """Edge case: only live reservations, from today on, of this package are listed."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
+    other = await _stored_package(db_session, AvailabilityMode.always, [])
+    tourist = await persist_user()
+    await _hold(
+        db_session,
+        other if elsewhere else package,
+        tourist,
+        day,
+        status=status,
+        expires_at=expires_at,
+    )
+
+    response = await _put(
+        client, admin_headers, package.id, {"availability_windows": [_window(DEC_15, DEC_20)]}
+    )
+
+    assert response.status_code == 200
+    assert response.json()["reservations_left_outside"] == []
+
+
+async def test_an_edit_that_keeps_the_windows_still_lists_what_was_left_outside(
+    client, db_session, admin_headers, persist_user
+):
+    """Edge case: the list is the state after the edit; a price change shows it again."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_20)])
+    tourist = await persist_user()
+    outside = await _hold(db_session, package, tourist, date(2026, 12, 25))
+
+    response = await _put(client, admin_headers, package.id, {"base_price": 60000})
+
+    assert response.status_code == 200
+    assert [item["id"] for item in response.json()["reservations_left_outside"]] == [outside]
+
+
+async def test_switching_to_always_leaves_no_reservation_outside(
+    client, db_session, admin_headers, persist_user
+):
+    """Edge case: a package in always offers every day, so nothing is left outside."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_20)])
+    tourist = await persist_user()
+    await _hold(db_session, package, tourist, date(2026, 12, 25))
+
+    response = await _put(client, admin_headers, package.id, {"availability_mode": "always"})
+
+    assert response.status_code == 200
+    assert response.json()["reservations_left_outside"] == []
 
 
 async def test_switching_to_always_deletes_the_windows(client, db_session, admin_headers):
diff --git a/tests/test_services.py b/tests/test_services.py
index 89a3b07..55d8ea6 100644
--- a/tests/test_services.py
+++ b/tests/test_services.py
@@ -623,6 +623,8 @@ LIST_RESPONSE_KEYS = {
     "images",
 }
 DETAIL_RESPONSE_KEYS = LIST_RESPONSE_KEYS | {"created_at", "deleted_at"}
+# PUT answers the package and the reservations it left outside (BE-70).
+UPDATE_RESPONSE_KEYS = DETAIL_RESPONSE_KEYS | {"reservations_left_outside"}
 
 
 async def _persist_package(db_session, **overrides) -> TouristService:
@@ -1364,7 +1366,7 @@ async def test_be19_update_with_only_the_old_key_changes_nothing(client, db_sess
 
     assert response.status_code == 200
     body = response.json()
-    assert set(body) == DETAIL_RESPONSE_KEYS
+    assert set(body) == UPDATE_RESPONSE_KEYS
     assert body["party_size"] == 15
     await db_session.refresh(package)
     assert package.party_size == 15
~~~~

### Anexo L — fase L (README)

~~~~diff
diff --git a/README.es.md b/README.es.md
index 8106da7..a00499c 100644
--- a/README.es.md
+++ b/README.es.md
@@ -221,6 +221,19 @@ docker-compose exec web alembic upgrade head
 
 `availability_mode` es obligatorio: `always` (cualquier día, sin franjas) o `date_ranges` (solo los días de sus franjas, al menos una). Una franja incluye sus dos extremos, una fecha suelta es una franja de un día y dos franjas nunca comparten un día. Una petición no puede añadir un día anterior a hoy ni a más de 365 días, en hora de Colombia. `PUT /servicios/{id}` recibe la lista completa como debe quedar (ADR-0027).
 
+* **`POST /reservas/`**: Un turista reserva un paquete en una fecha (Solo Turistas: un admin o un superadmin recibe 403).
+
+**Ejemplo de Payload (`/reservas/`):**
+
+```json
+{
+  "service_id": 12,
+  "reservation_date": "2027-01-10"
+}
+```
+
+La respuesta (201) es la reserva `pending`, con la `cedula` del turista, el precio y el tamaño del grupo del paquete congelados y `expires_at`, el instante (UTC) en que vence su plazo para pagar; la duración del plazo es el ajuste `RESERVATION_PAYMENT_MINUTES`. La fecha debe cumplir la antelación del paquete (1 día) y estar como mucho a 365 días, en hora de Colombia (400). Un paquete en la papelera responde 404, igual que uno que no existe. El paquete debe estar activo y ofrecer la fecha; un turista tiene una sola reserva sin pagar a la vez; quien dejó vencer `UNPAID_RESERVATIONS_LIMIT` reservas sin pagar en las últimas `UNPAID_RESERVATIONS_WINDOW_HOURS` horas espera; una fecha que ocupa otra reserva viva está tomada (todos 409, ADR-0029). `PUT /servicios/{id}` responde además `reservations_left_outside`: las reservas vivas, de hoy en adelante, en fechas que el paquete ya no ofrece (ADR-0028).
+
 ---
 
 ## Seguridad y Notas Críticas
diff --git a/README.md b/README.md
index 1e826d0..63935ab 100644
--- a/README.md
+++ b/README.md
@@ -224,6 +224,19 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 
 `availability_mode` is required: `always` (any day, no windows) or `date_ranges` (only the days of its windows, at least one). A window includes both ends, a single date is a one-day window, and two windows never share a day. A request cannot add a day before today or more than 365 days ahead, in Colombian time. `PUT /servicios/{id}` takes the whole list as it must stay (ADR-0027).
 
+* **`POST /reservas/`**: A tourist books a package on a date (Tourists Only: an admin or a superadmin gets 403).
+
+**Payload Example (`/reservas/`):**
+
+```json
+{
+  "service_id": 12,
+  "reservation_date": "2027-01-10"
+}
+```
+
+The answer (201) is the `pending` reservation, with the tourist's `cedula`, the package's price and party size frozen, and `expires_at`, the instant (UTC) its payment window ends; the window's length is the `RESERVATION_PAYMENT_MINUTES` setting. The date must be past the package's lead time (1 day) and at most 365 days ahead, in Colombian time (400). A package in the recycle bin answers 404, as one that does not exist. The package must be active and offer the date; a tourist holds one unpaid reservation at a time; one who let `UNPAID_RESERVATIONS_LIMIT` reservations expire unpaid within `UNPAID_RESERVATIONS_WINDOW_HOURS` hours waits; a date held by another live reservation is taken (all 409, ADR-0029). `PUT /servicios/{id}` also answers `reservations_left_outside`: the live reservations, from today on, on dates the package no longer offers (ADR-0028).
+
 ---
 
 ##  Security & Critical Notes
~~~~

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador: las 4751 líneas
> de arriba no se han tocado. **E1 no aprueba el plan:** recoge lo que David eligió en las nueve propuestas. El
> planificador enmienda en sitio lo que E1 mueve y vuelve a medir (regla del retoque, README de sesiones); la
> aprobación va después, en su propia enmienda. E1 rige sobre el cuerpo del plan y sobre la adenda de la
> verificación donde difieran.

### E1 — Decisiones de David sobre las propuestas P1 a P9 (11 dic 2026, 15:47; recibidas por la sesión Mentor a las 16:28)

El número lo puso David. Es su texto, pasado a tercera persona y sin cambiar nada más, con la línea de la tarea
programada de P1 ya sustituida como él mismo pidió en ese mensaje. Las notas entre corchetes son de la sesión Mentor.

- **P1 — (b), aceptada:** barrido global en cada creación y "viva" por tiempo para todo lector. Con tres añadidos:
  - R4 sugiere nota en BE-16, BE-17 y BE-72. Añade BE-71, BE-75 y BE-77: también leen reservas, y la consulta de
    BE-77 tiene que decir "vencida" por la hora aunque la fila de `system` aún no exista.
  - R4 gana un patrón de detección para las verificaciones futuras: `grep` de `ReservationStatus.pending` en `app/`
    fuera del repositorio de reservas, con cada aparición justificada. [Medido por la sesión sobre la copia final
    del plan entregado: una línea fuera del repositorio, `app/services/reservation_service.py:132`, el alta.]
  - ADR-0028, punto 8, dice en una frase que el vencimiento solo queda escrito cuando la creación se confirma: una
    que termina en rechazo lo deshace con su `rollback()` (Anexo I, línea 3161 del plan y su
    `except IntegrityError`).

  La tarea programada (P1 d) no entra en BE-70: va en fila propia del backlog. [Es la fila BE-82, abajo.]
- **P2 — (a), aceptada:** `UnitOfWork` en el servicio y auditoría sin `commit()` (ADR-0030).
- **P3 — NO acepta la (a). Es la (b): un paquete en la papelera responde 404.** Por qué: lo decidió el 11 dic a las
  10:00 en otra conversación y no llegó a la adenda (su línea 406 lo dejó como "propón"); no es un fallo del
  planificador. Sus razones:
  - La medición del propio plan: `PUT`, `activar`, `desactivar` y `DELETE` responden 404 a un id en la papelera. Con
    409, la ruta del turista diría más de ese paquete que las del admin.
  - El 409 pide código de más (`include_deleted=True`) solo para distinguirlo; el alcance por defecto del
    repositorio ya dice "en la papelera = no encontrado".
  - 409 para la papelera y 404 para el que nunca existió deja ver qué ids existieron.

  Lo que se hace: `NotFoundError` con el mismo texto que el paquete inexistente ("Paquete no encontrado."). El
  inactivo sigue en 409. Ya está medido (fila "P3 (b)" de "Qué medí": una línea, `2 failed, 1108 passed`, los dos
  tests `[in-the-recycle-bin]`). Cambian: ADR-0029 (punto 3 y alternativa 5, y "eliminado" sale de la lista de
  409), ADR-0028 (punto 3), la decisión bloqueada 11 del plan, y los Anexos de las fases que lo tocan. Regenera la
  cadena de Anexos y vuelve a correr la compuerta sobre la copia final antes de dar la enmienda por medida. La fila
  BE-13 del backlog dice 409 para el eliminado: que R7 (cierre) la corrija.
- **P4 — (a), aceptada:** deciden los dos índices; responde primero "ya tiene una sin pagar".
- **P5 — (a), aceptada:** `POST /reservas/` con `service_id` y `reservation_date`; 201 con `cedula`, `expires_at` y
  el resto.
- **P6 — (a), aceptada:** `reservations_left_outside`, sin `!`. Con una corrección al texto. Por qué: el plan dice
  que no rompe "(ADR-0025, punto 8)", y ese punto solo dice que lo que rompe un contrato lleva `!`; no define qué
  rompe. Y `AGENTS.md:165-166` dice que lo lleva un commit que *cambia* un contrato, cuerpo incluido: al pie de la
  letra sería la (d). Lo que se hace: se queda sin `!`, y el plan escribe la razón como lectura de David y no como
  cita: añadir una clave no rompe a un cliente que ignora las que no conoce. Quita la cita al punto 8 como
  fundamento. Añade un residual: alinear la frase de AGENTS §3 ("cambia" → "rompe") con ADR-0025; la edita David.
  Para el número de versión da igual (ADR-0025, línea 30: sube la cifra del medio en los dos casos). [Las líneas
  165-166 de `AGENTS.md` son de su §9, "Protocolo Git", no de §3: el residual nombra §9.]
- **P7 — (a), aceptada:** índice `uq_reservation_one_pending_per_user` con `WHERE status = 'pending'` en los dos
  motores.
- **P8 — (a), aceptada:** se importan de `availability_rules`, sin mover nada.
- **P9 — (a), aceptada:** ADR-0029 rige desde BE-70, trae la lista medida como dato y dice que ADR-0027, punto 6,
  sigue rigiendo las rutas de paquetes. R2 queda como sugerencia de fila.

### Fila nueva del backlog que el plan tiene que nombrar (David, 11 dic, 16:27)

**BE-82** (`Sale → B-FUTURO`; no es parte de BE-70): una tarea programada que ejecuta cada pocos minutos, sin que
ningún usuario haga una petición, el mismo barrido que BE-70 llama al crear una reserva (`expire_overdue`), con su
fila de auditoría de autor `system`. Es la alternativa (d) de P1 y la alternativa 4 de ADR-0028, que BE-70 no elige;
pedirá un ADR nuevo, porque ADR-0002 dice "no hay scheduler". No cambia cómo leen los lectores (ADR-0028, punto 7).
**El plan lo anota en dos sitios:** un residual que cite la fila, y la alternativa 4 de ADR-0028, que la nombra.

### Correcciones de dictado halladas por la sesión Mentor en su contraste (11 dic, 14:51 a 15:10; no son decisiones de David)

El contraste midió en Linux los doce Anexos, la compuerta final, `pytest` de cada fase y los comandos 1 a 22: todas
las cifras del plan entregado coinciden (bitácora `2026-12-11`). Lo que sigue no es de código:

1. **ADR-0029, alternativa 3** (Anexo A) y **P9 (b)** dicen que David pidió una lista cerrada de excepciones a las
   10:02 y la retiró a las 10:53. Lo que recoge la adenda (B5 y C10): a las 10:02 pidió declarar como excepción
   los duplicados; a las 10:53 dejó de exigir que el ADR dijera que no contradice a ADR-0027, y la lista abierta
   era una propuesta de la otra sesión Mentor, sin decidir. Con P9 (a) elegida en E1, la frase es: no elegida por
   David el 11 dic, al elegir P9 (a). David no confirmó esta corrección de forma expresa.
2. **ADR-0029, punto 6** (Anexo A): "adenda de ADR-0002, punto 3" es "addendum de ADR-0002, punto 3".
3. **Línea 86 del plan:** `ed2-*`); no tocan el repositorio.`, resto de una edición; se quita.
4. **Pasos de David** (lo de `cmd`, de memoria: la sesión no tiene `cmd` para medirlo):
   - **P2.1:** las dos líneas `set /p` van cada una en su bloque (pegadas juntas, la segunda responde a la
     primera: tropiezo del 10 dic). La salida del login y el `set` del token no se capturan ni se pegan en ninguna
     parte, y después de los tres tokens, `cls`.
   - **P2.5 y P2.6:** `timeout /t 65` va solo en su bloque y con `/nobreak`: pegado con las líneas que le siguen,
     la primera tecla lo interrumpe y la petición saldría antes del minuto.
   - **P2.6:** después de las tres repeticiones, una consulta de solo lectura que compruebe que ninguna reserva
     tiene dos filas de vencimiento, que es lo que el `UPDATE … RETURNING` promete con dos creaciones a la vez:
     `Q "SELECT entity_id, count(*) FROM audit_logs WHERE entity_name = 'Reservation' AND action = 'UPDATE' GROUP
     BY entity_id HAVING count(*) > 1;"` → esperado `(0 rows)`. Si sale alguna fila, se detiene.

### E2 — Aprobación de David (11 dic 2026, 18:04)

Literal: "APRUEBO." Responde a la pregunta de la sesión Mentor, "¿Apruebas el plan de BE-70 tal como volvió del
planificador?", hecha después de contrastar esa versión (`f1091cd`; bitácora `2026-12-11`, tramo de las 17:56). Con
esta aprobación quedan aceptados ADR-0028, ADR-0029 y ADR-0030, que escriben las fases A y B. Ninguna fase, cifra,
Anexo ni comando cambia con E2.

1. **`<fecha>` es `11 dic 2026`.** Aparece cuatro veces en los textos que dictan los Anexos, contadas con `grep`: una
   en el Anexo A (la línea de estado de ADR-0029) y tres en el Anexo B (las líneas de estado de ADR-0028 y de
   ADR-0030, y la línea nueva de ADR-0002). Las fases A y B la sustituyen después de aplicar su Anexo, como dicen.
2. **Si Windows bloquea una librería compilada de la compuerta** (`DLL load failed`), la corrida se repite, sin
   `--soft` y sin aceptar la fase en rojo (fila AF-17 del backlog).
3. **El paso P0 de David no está corrido.** Va antes de la fase D, con `ecotur_postgres` encendido, y su salida,
   literal, a la bitácora del día en que se corra. Las fases A, B y C no lo necesitan.
4. **La aprobación se da también en la sesión de Claude Code,** remitiendo a la línea Estado de la cabecera y a esta
   enmienda.
