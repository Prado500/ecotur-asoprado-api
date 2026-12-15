# PLAN — BE-17: Consultar las reservas sin escribir: el calendario público, las del turista, el listado del admin y las cuentas por estado (BE-18)

> Fuente: `docs/deuda/BE-17/verificacion.md` (confirmada; **rige su adenda del 13 dic**, de las 11:36 a las 13:41,
> donde difiera de la conclusión). Base medida: HEAD **`f08cae0`** de `item/be-17`, árbol limpio; la enmienda E1, sobre
> **`ac3cea6`** (entre los dos solo cambian documentos). BE-18 se salda como fases I y J de este ítem (AGENTS §8): una
> carpeta, un plan y un PR.
> **Estado: aprobado por David el 14 dic 2026 (E2); P9, elegida en (a), `service_name`.** El 14 dic David eligió en
> P1–P8 y en los tres puntos que el plan decidía sin listarlos lo que el plan recomendaba, y decidió que los dos
> listados llevan el nombre del paquete (E1, al final); al aprobar el plan eligió en P9 la opción que implementan
> los Anexos y pidió que ADR-0031 diga, en su punto 3, que los dos extremos del rango del calendario son
> obligatorios e incluidos (E2). Este plan está enmendado en sitio con las dos enmiendas.
> **Context7 no conectó** (`CONNECT_TIMEOUT`, el 13 y el 14 dic): ninguna API se contrastó con Context7. Lo que el plan
> usa de FastAPI, Pydantic y SQLAlchemy se midió en sondas y en la suite, sobre las copias (filas S1–S3; la relación
> con el paquete y su `AliasPath`, en la suite de la enmienda).
> ADR: **ADR-0031** (Anexo A), que supersede parcialmente ADR-0002 en "y al calcular disponibilidad".

## Qué medí y qué no

**Dos mediciones.** La primera (13 dic), sobre copias de `f08cae0`, midió el plan tal como se entregó: la cadena A → K,
las sondas S1–S5, las alternativas de P2–P8 y 39 mutantes. La segunda (14 dic), sobre copias de `ac3cea6`, mide la
enmienda E1 (el nombre del paquete en los dos listados, P9 y los cinco hallazgos del contraste): la cadena
reconstruida desde una copia limpia, los RED y GREEN de las fases, la compuerta del estado final, los mutantes de las
fases cuyo estado cambió, dos sondas nuevas (S6 y S7) y los Anexos aplicados. Entre `f08cae0` y `ac3cea6` solo
cambian documentos (ninguno de `app/`, `tests/`, `alembic/` ni `docs/adr/`). La tabla dice de cuál sale cada fila; donde
la enmienda cambió una cifra, da la nueva.

**La primera medición.** Todo en copias `git archive HEAD` (`f08cae0`) en el scratchpad de esta sesión,
`C:\Users\dalde\AppData\Local\Temp\claude\s\357741394491\scratchpad\be17`, una carpeta por estado (`s0` limpia, `stA`
… `stK`, nunca usadas para correr nada), una por corrida (`rX-red`, `rX-green`), una por mutante (`m-…`) y una por
alternativa (`alt-…`); nada sobre el árbol de trabajo. Intérprete:
`C:\projects\ecotur-asoprado\venv\Scripts\python.exe` por ruta, cwd = la copia (CPython 3.14.3; FastAPI 0.135.1,
Starlette 1.3.1, Pydantic 2.12.5, SQLAlchemy 2.0.48, SQLite 3.50.4). **Comprobado antes de medir:** en una copia con
un test `assert False` añadido, `app.__file__` → `…\scratchpad\be17\probe\app\__init__.py`, y `scripts/check.py`
imprime `Raíz del repo: C:\Users\dalde\AppData\Local\Temp\claude\s\357741394491\scratchpad\be17\probe · Python 3.14.3`
y sale con 1. Cada corrida, sola y con su `timeout` (de 80 a 400 s); las tandas de mutantes y de alternativas
corrieron una copia tras otra dentro de un mismo proceso, con 300 s por `pytest`, nunca dos a la vez.

**Las sondas S3–S5** se lanzaron con `PYTHONPATH` = la copia y el entorno de pruebas del `conftest.py` raíz: el `venv`
tiene una instalación editable del proyecto que, para un script de fuera de la copia, resuelve `app` en el repositorio
(`pytest` y la compuerta no: `pythonpath = "."`, y la sonda de arriba lo comprueba). La primera corrida de S3 cayó en
eso: importó el `app` del repositorio, y su configuración cargó el `.env` del repositorio al crear el motor de
`app/db/database.py` (`ENV_FILE` se resuelve junto al módulo); no se imprimió ni se usó nada de él. Se repitió en la
copia limpia, sin `.env` y con el entorno de pruebas, y su salida es la de la tabla.

**Cómo se generaron los Anexos:** cada fase se escribió como reemplazos exactos sobre una copia del estado anterior,
con `ruff format` después (con `RUFF_NO_CACHE=true`, para no dejar caché en el estado), y el Anexo es `git diff
--no-index` entre las dos copias, con las rutas de las cabeceras reescritas relativas a la raíz. El RED de cada fase
es el estado anterior más solo sus archivos de `tests/`; el GREEN, el estado de la fase. ADR-0031 se escribió al final
y entra en la cadena como fase A: ninguna fase de código toca `docs/adr`, así que los Anexos B–K son los mismos con o
sin él. **Comprobado:** los once Anexos, extraídos de este mismo `plan.md`, son idénticos byte a byte a los generados
y se aplican en orden A → K sobre una copia limpia (de `f08cae0` en la primera medición; de `ac3cea6`, los de la
enmienda) con `git -c core.autocrlf=false apply` (los de código, primero con `--include="tests/*"` y luego con
`--exclude="tests/*"`), sin error, y dejan los archivos idénticos a la copia final (`diff -r` vacío); la compuerta
sobre esa copia es la fila "Anexos aplicados".

**Dos pasadas.** La primera dio en D–K un test menos y un mutante vivo de más: MG7 (quitar la carga del turista)
sobrevivía porque el test de G leía el turista del mapa de identidad de la propia sesión, y P6 (b) (el tope de 366
días) dejaba la suite en verde porque ningún test HTTP pedía un rango largo. Se reforzó el test de G con `expunge_all`
(como el de `live_from` en BE-70) y se añadió a D el test HTTP de quince años; los dos cambios entraron en los estados
D–K, y se repitieron todos los RED y GREEN de D a K, MD1–MD3, MG1–MG7 y las alternativas. Las cifras de este plan son
las de la segunda pasada. Los mutantes de B y C corrieron sobre estados que no cambiaron; los de E, F, H, I y J, antes
de añadir el test de quince años (los de H, I y J, ya con el test de G reforzado): ese test solo recorre el
calendario, que ninguno de ellos muta, así que sus `failed` no dependen de él (no se repitieron).

**La enmienda E1 (14 dic), cómo se midió.** En copias `git archive HEAD` (`ac3cea6`) en
`C:\Users\dalde\AppData\Local\Temp\claude\s\357741394491\scratchpad\be17-e1`, con el mismo intérprete y las mismas
versiones. **Comprobado antes de medir:** en una copia con un test `assert False, app.__file__`, `pytest` imprime
`…\scratchpad\be17-e1\probe\app\__init__.py`; ninguna copia tiene `.env`, y las sondas S6 y S7 son tests desechables
que corren dentro de una copia (cwd = la copia, `pythonpath = "."` y el entorno de pruebas del `conftest.py` raíz) y
afirman que `app.__file__` está dentro de ella. Desde una copia limpia (`s0`), los once Anexos de la versión anterior,
extraídos de este `plan.md`, reconstruyeron la cadena (`oA` … `oZ`): fuera de `docs/`, idéntica byte a byte a la de
la primera medición en las once fases (`diff -rq`); dentro, solo los documentos que cambiaron entre los dos commits.
Cada estado nuevo (`nC` … `nK`) es el viejo de su fase más los reemplazos exactos de la enmienda, acumulados (C: la
fábrica; E: la relación, su carga y su test; F: el campo y sus tests HTTP; G: la carga del admin y su test; H: las
claves y sus tests HTTP; K: los README), con `ruff format` después (`RUFF_NO_CACHE=true`; no cambió ningún archivo);
`nA` lleva el ADR-0031 nuevo, y `nZ` es `nK` con los dos ADR. Los Anexos son `git diff --no-index` entre estados
seguidos, como la primera vez: cambian A, C, E, F, G, H y K por la enmienda, e I y J solo en sus líneas `index` y en
los números de sus hunks (los archivos que tocan crecen antes, en E–H); B y D son idénticos. Se repitieron RED y
GREEN de B a J, la compuerta de K (el estado final) y la de A; cada corrida, sola, con 400 s, y los mutantes, uno tras
otro en un mismo proceso, con 300 s por `pytest`.

**Los cinco hallazgos del contraste (E1, al final), dónde quedan:** (1) la carrera de PG1: la reserva y el calendario
van en el mismo bloque, que no necesita el id (Pasos, PG1); (2) los valores del `.env`: David los anota con un
`findstr` antes de cambiarlos y restaura los suyos (Pasos; `findstr` medido en S6); (3) "cada día un día de Colombia"
sale de detrás de los dos rangos: ADR-0031, punto 5, lo dice solo del de creación (Anexo A); (4) el bloque de entrada:
el `for /f` se corrió en `cmd` sobre los bytes exactos del login de la app (S6), y si falla en la ventana de David
queda la forma de BE-70; `curl` contra uvicorn sigue sin correr; (5) los README llevan ejemplos con valores y dicen
que un filtro vacío no se envía; cada `GET` de la fase K, copiado tal cual, responde 200 (S7), y R7 lo anota para el
cliente.

| Corrida | Comando | Resultado literal |
|---|---|---|
| Línea base (copia limpia de `ac3cea6`, E1) | `scripts/check.py` | exit 0 · `91 files already formatted` · `All checks passed!` · `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1111 passed, 45 warnings` · `TOTAL 1422 10 214 6 99.02%` · `Compuerta superada.` (igual que en `f08cae0` y que la verificación) |
| Sonda de la copia (13 dic) | test `assert False` añadido, `scripts/check.py` | exit 1 · `1 failed, 1111 passed, 45 warnings` · `Compuerta NO superada: ruff check, pytest + cobertura` |
| Sonda de la copia (E1) | test `assert False, app.__file__` añadido, `pytest` de ese archivo | `1 failed` · `AssertionError: …\scratchpad\be17-e1\probe\app\__init__.py`; ninguna copia tiene `.env` |
| A (ADR-0031, ADR-0002; E1) | `scripts/check.py --no-tests` | exit 0 · `91 files already formatted` · `All checks passed!` · `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `Compuerta superada.` (igual que el 13 dic) |
| B RED (solo sus tests; E1) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1075 passed, 45 warnings, 1 error` (igual que el 13 dic) |
| B GREEN (E1) | `scripts/check.py` | exit 0 · `91 files already formatted` · mypy `86 source files` · `Analyzed 65 files, 200 dependencies.` · `4 kept` · `TOTAL 1430 10 214 6 99.03%` · `1124 passed, 45 warnings` · `Compuerta superada.` (igual que el 13 dic) |
| C RED (solo sus tests; E1) | `pytest -q` | `19 failed, 1124 passed, 45 warnings` (igual que el 13 dic) |
| C GREEN (E1) | `scripts/check.py` | exit 0 · `92 files already formatted` · mypy `87 source files` · `Analyzed 65 files, 200 dependencies.` · `4 kept` · `TOTAL 1443 10 218 6 99.04%` · `1143 passed, 45 warnings` · `Compuerta superada.` (igual que el 13 dic) |
| D RED (solo sus tests; E1) | `pytest -q` | `10 failed, 1143 passed, 45 warnings` (pasa sin la ruta `test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist`: los dos reciben el 404 de una ruta que no existe) (igual que el 13 dic) |
| D GREEN (E1) | `scripts/check.py` | exit 0 · `92 files already formatted` · mypy `87 source files` · `Analyzed 65 files, 204 dependencies.` · `4 kept` · `TOTAL 1458 10 220 6 99.05%` · `1153 passed, 49 warnings` · `Compuerta superada.` (igual que el 13 dic) |
| E RED (solo sus tests; E1) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1153 passed, 49 warnings, 1 error` (igual que el 13 dic) |
| E GREEN (E1) | `scripts/check.py` | exit 0 · `93 files already formatted` · mypy `88 source files` · `Analyzed 65 files, 206 dependencies.` · `4 kept` · `TOTAL 1491 10 228 6 99.07%` · `1165 passed, 49 warnings` · `Compuerta superada.` (eran `205 dependencies` · `TOTAL 1489 10 228 6 99.07%` · `1164 passed, 49 warnings`) |
| F RED (solo sus tests; E1) | `pytest -q` | `18 failed, 1164 passed, 49 warnings` (era `16 failed, 1163 passed, 49 warnings`) |
| F GREEN (E1) | `scripts/check.py` | exit 0 · `93 files already formatted` · mypy `88 source files` · `Analyzed 65 files, 208 dependencies.` · `4 kept` · `TOTAL 1507 10 228 6 99.08%` · `1182 passed, 53 warnings` · `Compuerta superada.` (eran `207 dependencies` · `TOTAL 1504 10 228 6 99.08%` · `1179 passed, 53 warnings`) |
| G RED (solo sus tests; E1) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1182 passed, 53 warnings, 1 error` (era `1179 passed, 53 warnings, 1 error`) |
| G GREEN (E1) | `scripts/check.py` | exit 0 · `94 files already formatted` · mypy `89 source files` · `Analyzed 65 files, 209 dependencies.` · `4 kept` · `TOTAL 1552 10 248 6 99.11%` · `1203 passed, 53 warnings` · `Compuerta superada.` (eran `208 dependencies` · `TOTAL 1549 10 248 6 99.11%` · `1199 passed, 53 warnings`) |
| H RED (solo sus tests; E1) | `pytest -q` | `15 failed, 1202 passed, 53 warnings` (era `13 failed, 1198 passed, 53 warnings`) |
| H GREEN (E1) | `scripts/check.py` | exit 0 · `94 files already formatted` · mypy `89 source files` · `Analyzed 65 files, 209 dependencies.` · `4 kept` · `TOTAL 1572 10 248 6 99.12%` · `1217 passed, 58 warnings` · `Compuerta superada.` (eran `208 dependencies` · `TOTAL 1569 10 248 6 99.12%` · `1211 passed, 58 warnings`) |
| I RED (solo sus tests; E1) | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`: `1217 passed, 58 warnings, 1 error` (era `1211 passed, 58 warnings, 1 error`) |
| I GREEN (E1) | `scripts/check.py` | exit 0 · `95 files already formatted` · mypy `90 source files` · `Analyzed 65 files, 209 dependencies.` · `4 kept` · `TOTAL 1580 10 248 6 99.12%` · `1224 passed, 58 warnings` · `Compuerta superada.` (eran `208 dependencies` · `TOTAL 1577 10 248 6 99.12%` · `1218 passed, 58 warnings`) |
| J RED (solo sus tests; E1) | `pytest -q` | `11 failed, 1223 passed, 58 warnings` (era `11 failed, 1217 passed, 58 warnings`) |
| J GREEN (E1) | `scripts/check.py` | exit 0 · `95 files already formatted` · mypy `90 source files` · `Analyzed 65 files, 209 dependencies.` · `4 kept` · `TOTAL 1592 10 248 6 99.13%` · `1234 passed, 60 warnings` · `Compuerta superada.` (eran `208 dependencies` · `TOTAL 1589 10 248 6 99.13%` · `1228 passed, 60 warnings`) |
| **K = estado final (E1)** | `scripts/check.py` | exit 0 · `95 files already formatted` · `All checks passed!` · mypy `90 source files` · `Analyzed 65 files, 209 dependencies.` · `4 kept` · `Documentación coherente` · `TOTAL 1592 10 248 6 99.13%` · `1234 passed, 60 warnings` · `Compuerta superada.` (las 10 líneas sin cubrir son las de la línea base; la de `main.py` pasa de 82 a 88 por las seis líneas de `field_dict`; eran `208 dependencies`, `TOTAL 1589 10 248 6 99.13%` y `1228 passed`) |
| S1: modelos de parámetros de consulta (FastAPI) (13 dic) | app mínima, `probe_query_model.py` | por defecto `{'limit': 20, 'offset': 0, 'group': 'upcoming'}`; `group=nope` → 422 `loc ['query', 'group']`, `type enum`; `limit=0`, `101` y `offset=-1` → 422 con su campo; un parámetro desconocido se ignora (200); rango invertido → 422 `loc ['query']`, `type value_error`; sin `date_to` → 422 `missing`; el OpenAPI publica cada campo como parámetro de consulta, obligatorio o no |
| S2: alias en el modelo de consulta (13 dic) | `probe_alias.py` | `?desde=…&hasta=…` → 200; `?date_from=…&date_to=…` con alias → 422 `missing` en `desde` y `hasta`; `Field(alias="from")` → `?from=…&to=…` 200; el OpenAPI publica los alias |
| S3: lo que las consultas piden a SQLAlchemy (13 dic) | `probe_sqla.py`, SQLite en memoria y compilación para PostgreSQL | `select(Reservation, condición)` con `selectinload`: la condición vuelve como `bool`; `expires_at` y `created_at` vuelven **sin zona** (`tzinfo None`); la subconsulta por cédula cuenta también a la cuenta en la papelera; `count(*) FILTER (WHERE …)` da `(1, 2, 1, 0)` y `(0, 0, 0, 0)` sin filas, y compila igual para PostgreSQL |
| S4: índices (P3) (13 dic) | `probe_index.py`, SQLite en archivo, 100 000 reservas | con el índice, la página del turista pasa de 9,02 ms a 0,71 ms y la búsqueda por cédula de 3,85 ms a 1,43 ms; el resto no mejora (tabla en P3) |
| S5: un rango largo en el calendario (P6) (13 dic) | `probe_range.py`, el servicio sobre SQLite con 300 reservas | un mes, quince años y de 0001-01-01 a 9999-12-31: 2,20 ms, 2,35 ms y 2,24 ms (media de 50 llamadas); el trabajo no crece con el rango (P6) |
| S6: el bloque de entrada de los pasos, en `cmd` (E1) | `test_zz_probe_e1.py` (desechable, en una copia de K) y `cmd < s6-input.txt` | el login de la app responde 200 con `{"access_token":"…","token_type":"bearer"}` (`access_token` primero, sin espacios); con esos bytes en `%TEMP%\be17-login.json`, las líneas `for /f …` y `del …` del bloque de entrada, dadas a `cmd` interactivo por su entrada estándar, dejan en `TOKEN` el token entero (181 caracteres, sin comillas) y borran el archivo; `findstr /b "RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT="` sobre una copia de `.env.example` imprime solo esas dos líneas (`=30` y `=3`), no el comentario que las nombra |
| S7: los `GET` de la fase K, tal cual (E1) | `test_zz_probe_e1.py` | con un paquete, un turista con una reserva `confirmed` y un admin: los ocho `GET` de la fase K (cuatro por README), copiados tal cual, responden 200, y las filas de los listados llevan `service_name`; `GET /reservas/?status=` → 422 (un error), `?cedula=` → 200 `[]`, `GET /reservas/por-estado?created_from=` → 422; las dos URL del README anterior → 422 con seis errores y con dos (lo que midió la sesión Mentor); el test afirma que `app.__file__` es `…\be17-e1\rS7\app\__init__.py` |
| Alternativas de P2, P4–P8 (13 dic) | `pytest -q` completo, una copia de la final por alternativa | las cifras de cada una, en Propuestas |
| Mutantes (E1) | `pytest -q` completo, una copia por mutante, sobre el estado de su fase | 38 corridas sobre los estados nuevos: MC1–MC7, MD1–MD3, ME1–ME8, MF1–MF3, MG1–MG8, MH1–MH3, MI1–MI2, MJ1–MJ2, ME8-K y MG8-K; todas muertas salvo MD3, vivo como el 13 dic (`1153 passed, 49 warnings`). Con MB1–MB5 (13 dic): 41 mutantes de fase, 40 muertos y 1 vivo declarado; tabla en el Análisis, punto 10 |
| Anexos aplicados (E1: copia limpia de `ac3cea6` + A → K extraídos de este `plan.md`) | `scripts/check.py` | 11 bloques extraídos, idénticos a los generados; `git apply` en orden, sin error; `diff -r` con la final (`nZ`): ninguna diferencia. Compuerta, con este `plan.md` (su borrador sin el texto de esta fila y la siguiente; `docs/deuda` está fuera de `check_docs`) y el `progress.json` nuevo dentro de la copia: exit 0 · `95 files already formatted` · `All checks passed!` · mypy `90 source files` · `Analyzed 65 files, 209 dependencies.` · `4 kept` · `Documentación coherente` · `1234 passed, 60 warnings` · `TOTAL 1592 10 248 6 99.13%` · `Compuerta superada.` |
| Verificación final (E1) | comandos 1–19, 21 y 22 sobre la copia final y la limpia | los valores que se dan allí, en las dos copias; el 20 (`git`) no: las copias no tienen `.git`, y su cifra (19) sale de `diff -rq`; el 23 es la fila K |

**No medido, y por qué:** (1) **Nada contra un PostgreSQL real:** la comparación de horas del estado real, los bordes
del día de Colombia, `count(*) FILTER` y los planes de consulta los prueban los pasos PG1–PG4 de David; de sus
bloques de `cmd`, solo corrieron el `for /f`, el `del` y el `findstr` (S6), y ningún `docker`, `psql`, `netstat`,
`timeout` ni `curl`. (2) Context7 (cabecera). (3) Los comandos con `git` de la Verificación final (las
copias no tienen `.git`). (4) La skill `test-sanitizer` y el hook de formato (los Anexos ya salen formateados y con
`ruff check` limpio). (5) El cliente (FE-13). (6) `mypy` e `import-linter` cargaron en todas las corridas de las dos
mediciones, sin el bloqueo de Application Control de `AF-17`. (7) Las alternativas marcadas "no medida" en
Propuestas, las de P9 entre ellas; P1 son formas de documento y se midieron solo sus hechos (`grep`); las
alternativas medidas de P2–P8 no se repitieron en la enmienda. (8) La sustitución de `<fecha>` en la fase A: en las
copias el texto lleva `<fecha>`, como en el Anexo. (9) En la primera medición, una tanda de mutantes abortó antes de
correr `pytest` porque el texto de la mutación ME5 no estaba tal cual en el archivo que `ruff format` había partido;
se corrigió el texto de la mutación, no el código, y la tanda se repitió en carpetas nuevas. (10) En la enmienda no
se repitieron MB1–MB5 ni las sondas S1–S5: el estado B es el mismo fuera de `docs/`, y las sondas miden FastAPI,
Pydantic y SQLAlchemy, que no cambiaron. (11) Un test que renombre un paquete y lea el nombre nuevo en sus reservas:
no hay ningún camino que copie el nombre (ni columna ni migración, comandos 21 y 22 de la Verificación final), así
que pasaría por construcción.

## Resumen para aprobación

Once fases, todas aditivas y sin migración. (A) **ADR-0031**: ninguna consulta de reservas escribe y todas muestran el
estado real; supersede ADR-0002 solo en "y al calcular disponibilidad" (B1). (B) Dos reglas puras: el tramo
reservable, que ahora comparten la reserva y el calendario, y los días libres de un rango. (C, D) El calendario
público `GET /servicios/{id}/disponibilidad`: solo fechas, sin tope, `[]` para un paquete inactivo, 404 para la
papelera. (E, F) `GET /reservas/mias`: las reservas del turista en cuatro grupos, `upcoming` por defecto. (G, H) `GET
/reservas/` para admin y superadmin, con cinco filtros, la cédula y la marca de papelera de cada turista. Las filas de
los dos listados llevan además el nombre actual del paquete (`service_name`, P9), leído por una relación nueva de la
reserva con su paquete, también de uno inactivo o en la papelera (E1). (I, J) **BE-18**, `GET /reservas/por-estado`:
las cuatro cuentas por estado real, con período opcional. (K) Los README.
Medido: 1111 → 1234 tests, 99,02 % → 99,13 %; 41 mutantes, 40 muertos y 1 vivo declarado (MD3, un texto del 422).
**Riesgo principal:** lo que SQLite no ve (la hora que decide el estado real, los bordes del día de Colombia y
`count(*) FILTER`), que solo prueban los pasos PG1–PG4 de David contra PostgreSQL. **No se toca:** `POST /reservas/` y
su respuesta, el esquema y las migraciones, los cinco archivos de tests con fábrica propia, `UserResponse`, el
catálogo, cancelaciones, pagos, IP, el barrido programado, el cliente y la versión. **Las propuestas P1–P8 están
elegidas (E1), como las recomendaba el plan, y P9, el nombre del campo, en (a): `service_name` (E2).**

## Objetivo y decisiones bloqueadas

Que las reservas se puedan consultar sin escribir nada: el calendario público de un paquete, las reservas de un
turista por grupos, el listado filtrado del admin y las cuentas por estado de BE-18, todos con el estado real de cada
reserva (ADR-0028, punto 7) y la cédula, nunca el id, del turista.

Decidido por David y transcrito de la adenda (A: del 30 nov al 12 dic; B: 13 dic). No se reabre en este plan:

1. **A1 · B11:** un turista consulta solo sus reservas, paginadas, por cuatro grupos (próximas, pasadas, canceladas,
   vencidas), cada reserva en uno solo; "hoy" es el de Colombia. Un test fija que no ve reservas de otra cuenta.
2. **A2 · B1 · B7:** la disponibilidad se consulta sin iniciar sesión, por rango, bajo `/servicios/{id}/…`; solo lee
   (no vence nada, no escribe, no deja filas de `system`); devuelve los días reservables del rango y omite los demás;
   un rango entero fuera de lo reservable es `[]`; un rango invertido es 422 en el DTO.
3. **A3 · B2:** BE-18 va en este ítem: reservas por estado, con la `pending` caducada contada como vencida; los
   ingresos son BE-75.
4. **A4 · B6:** cada reserva se muestra con la cédula de su turista, nunca con su id; la disponibilidad no lleva
   cédulas ni datos de ninguna reserva (aviso D).
5. **A5 · B10:** `GET /servicios/{id}` y el `id` de `UserResponse` no son de este ítem.
6. **A6 · B5 · E1:** el listado muestra quién, estado, creación y vencimiento; cada reserva lleva su `created_at`. Los
   dos listados llevan además el nombre actual del paquete (`service_name`, P9), leído por la relación de la reserva
   con su paquete y no copiado al reservar, también de un paquete inactivo o en la papelera; solo el nombre, no su
   estado (E1, 14 dic).
7. **A7 · B4:** un paquete activo sin fechas reservables responde lista vacía; el catálogo no filtra por fechas.
8. **A8:** todo lector decide con la definición única de reserva viva; cada aparición nueva de
   `ReservationStatus.pending` fuera del repositorio se justifica (este plan no añade ninguna).
9. **B3:** papelera 404 como un id que no existe; estado 409; lo enviado 400; la forma 422 (ADR-0029).
10. **B8 · B12 · B13:** el admin ve también las reservas de un turista en la papelera, y la respuesta lo dice; un
    filtro que no encuentra nada (cédula de nadie, de un admin, paquete inexistente) es lista vacía.
11. **B9 · B14 · B15:** una ruta paginada para admin y superadmin con cinco filtros opcionales y combinables (cédula,
    paquete, estado real o "vivas", rango del día del servicio, rango del día de creación); un rango invertido es 422,
    un extremo solo vale, y un día de creación es un día de Colombia.
12. **B16:** una fábrica común de reservas, nueva, en `tests/conftest.py`, usada solo por los tests nuevos; los cinco
    archivos que ya tienen su copia no se tocan.
13. **Aviso D:** toda ruta nueva entra en `tests/test_route_guards.py`; el router arma la respuesta con DTO de salida
    que no heredan de uno de entrada; los parámetros nuevos entran en `field_dict`; los pasos de David van para `cmd`.
14. **Fuera (adenda):** cancelaciones (BE-71, BE-72), pagos (BE-16, BE-75), consulta completa (BE-77), IP (BE-76),
    barrido programado (BE-82), los 400 de paquetes (BE-83), cliente (FE-13) y las reservas vivas de un turista que
    borra su cuenta (residual R1, fila nueva).

## Propuestas (lo que la adenda marca "propón": C1–C4, C7–C9 y C12; y P9, de E1)

**P1–P8, elegidas por David el 14 dic (E1), cada una en la opción que el plan recomendaba**, y con ellas los tres
puntos que el plan decidía sin listarlos: la subconsulta de B8 (Análisis, punto 4), `tourist_deleted_at` (B13) y las
fixtures de `tests/conftest.py` (B16). Quedan aquí como registro, con su caso y sus alternativas; la elegida dice
"Elegida (E1)". **P9, nueva, la eligió David al aprobar el plan (E2):** el nombre del campo, en su opción (a). Las
alternativas de P2–P8 se midieron el 13 dic, cada una en su copia de la final de entonces (`f08cae0`, 1228 tests),
con la suite completa (`pytest -q`): no se repitieron, porque ninguna se eligió. B1–B16 y A1–A8 no se reabren.

### P1 — Cómo se corrige el texto de los ADR sobre vencer al calcular disponibilidad (C1)
- **Caso:** ADR-0002 (`docs/adr/0002-modelo-de-reservas.md:78-79`) dice "Antes de crear una reserva y al calcular
  disponibilidad, en la misma transacción: `UPDATE … SET status='expired'`"; B1 decide que el calendario solo lee.
  ADR-0028 supersede ADR-0002 solo en "hecha por un usuario" (`:7-9`) y su punto 15 (`:89-90`) deja fuera la
  disponibilidad y el historial. ADR-0009, punto 3: un addendum no puede "borrar o invertir un punto" ni "ampliar el
  alcance a casos que el ADR no cubría".
- **Medido:** `grep -n "al calcular" docs/adr/0002-modelo-de-reservas.md` → `78`. `docs/adr` está fuera del alcance de
  `check_docs` (`scripts/check_docs.py:154-157`), así que ninguna forma cambia la compuerta: fila A de "Qué medí".
- **(a) Elegida (E1) — ADR-0031 nuevo, que supersede parcialmente ADR-0002 en "y al calcular disponibilidad" y recoge
  las reglas de las cuatro consultas** (B1–B16, lo elegido en P2–P8 y el nombre del paquete de E1); la línea de
  estado de ADR-0002 lo nombra (precedente: ADR-0028, en la misma línea). Anexo A: 119 líneas nuevas y 2
  cambiadas. Las cuatro rutas quedan descritas en un ADR, como `POST /reservas/` en ADR-0028, y el cierre cita uno
  solo en AGENTS §3 (R2).
- **(b) ADR-0031 corto, solo B1** (la consulta no vence nada), y la línea de estado: *no medida* (texto). Las reglas
  de los listados y de BE-18 quedarían en el plan y el backlog, sin un ADR que diga el contrato de las cuatro rutas.
- **(c) Addendum a ADR-0002:** no cabe: invierte un punto (ADR-0009, punto 3).
- **(d) Addendum a ADR-0028:** no cabe: amplía lo que su punto 15 dejó fuera.
- **(e) Solo la línea de estado de ADR-0002, sin ADR nuevo:** ADR-0002 seguiría diciendo lo contrario del código sin
  un ADR que lo supersede.

### P2 — `created_at` en las respuestas (C2)
- **Caso:** B5 pide `created_at` en los listados. `ReservationResponse` no lo tiene y sus claves están congeladas
  (`tests/test_reservations.py:26`, afirmadas en `:167` y `:291`); David aceptó esas claves el 11 dic.
- **(a) Elegida (E1) — DTO de salida aparte para los listados** (`OwnReservationResponse` con `created_at`, y
  `AdminReservationResponse` sobre él): `POST /reservas/` no cambia. *Medida:* la suite final, `1234 passed` (E1), con
  `ANSWER_KEYS` intacto.
- **(b) Ampliar `ReservationResponse` con `created_at`:** *medida* (copia final con el campo añadido): `5 failed, 1223
  passed, 60 warnings`: `test_a_tourist_books_and_reads_the_end_of_the_payment_window`, los dos casos de
  `test_an_active_tourist_books_whether_or_not_the_email_was_verified` (`:167`) y
  `test_the_openapi_publishes_the_route_and_its_bodies` (`:291`) en `tests/test_reservations.py`, y
  `test_a_tourist_books_a_package_for_tomorrow` en `tests/test_reservation_service.py`: cinco tests, no los dos que
  cita la adenda, porque tres más comparan la respuesta exacta del alta. `created_at` sí llega cargado tras el alta
  (la base lo devuelve), con la hora del reloj de la base y no la de `utc_now`. Cambia, añadiendo una clave, la
  respuesta del alta.
- David la cerró en (a) (E1: "`created_at` va en un DTO de salida aparte").

### P3 — Índices (C3)
- **Caso:** BE-19 dejó para este ítem el índice sobre `user_id` (`docs/deuda/BE-19/plan.md:191`). Las consultas nuevas
  leen por turista (el listado del turista y la cédula del admin), por paquete (el calendario y el filtro), por los
  dos rangos y por estado; hoy `reservations` tiene la clave primaria (y `ix_reservations_id`) y dos índices únicos
  parciales (`uq_reservation_active_service_date`, `uq_reservation_one_pending_per_user`).
- **Medido (fila S4)** en SQLite, con 100 000 reservas de 2 000 turistas y 50 paquetes, las consultas reales del
  repositorio, cada una 20 veces, sin y con `ix_reservations_user_id`:

| Consulta del repositorio | Sin índice | Con `ix_reservations_user_id` |
|---|---|---|
| Página `upcoming` del turista (`list_of_tourist`) | 9,02 ms · `SCAN reservations` | 0,71 ms · `SEARCH reservations USING INDEX ix_reservations_user_id` |
| Página `expired` del turista | 8,70 ms | 0,97 ms |
| Admin por cédula (`list_matching`) | 3,85 ms · `SCAN reservations` y la subconsulta por `ix_users_cedula` | 1,43 ms · `SEARCH reservations USING COVERING INDEX ix_reservations_user_id` |
| Admin sin filtros (por id descendente) | 1,47 ms | 1,51 ms |
| Admin por paquete | 1,49 ms | 1,57 ms |
| Cuentas por estado (`count_by_status`) | 14,35 ms | 14,22 ms (recorre la tabla con o sin índice) |
| Días ocupados de un paquete (`held_days`) | 8,36 ms · `SCAN reservations` | 11,54 ms · `SCAN reservations` |

  Media de 20 llamadas; la siembra tardó 0,9 s. SQLite no usa `uq_reservation_active_service_date` para `held_days`
  (no deduce que la condición de "viva" implica la del índice parcial); qué hace PostgreSQL no se midió.

- **(a) Elegida (E1) — ningún índice nuevo en este ítem:** con 100 000 reservas, más de cinco veces las que darían 50
  paquetes ocupados los 365 días de un año, la página del turista tarda 9 ms sin índice; con menos filas, menos. A
  cambio, ninguna migración, ningún paso de David antes de una fase y ningún cambio de esquema que probar en
  PostgreSQL en el último ítem del bloque. La fila de R4 deja el índice para cuando el volumen lo pida.
- **(b) `ix_reservations_user_id` (todas las filas, no parcial), con su migración:** *medido* arriba en SQLite. Suma
  una fase (modelo, migración, `tests/test_models_schema.py`, test de la migración) y los pasos de David con
  PostgreSQL encendido antes y después (como D de BE-70). *No medido en PostgreSQL*: su `EXPLAIN` lo daría David.
- **(c) Índices por `created_at` o por `service_id` para todos los estados:** *no medidos*; el conteo de BE-18 recorre
  la tabla con o sin ellos, y el calendario ya filtra por paquete y fecha.

### P4 — Orden y tamaño de página de los dos listados (C4)
- **(a) Elegida (E1):** `limit` 20 (de 1 a 100) y `offset` ≥ 0, como `GET /auditoria/`
  (`app/api/routers/audit.py:12-15`). Turista: las próximas por día ascendente; pasadas, canceladas y vencidas por día
  descendente; el id desempata en el mismo sentido (orden total). Admin: por id descendente, la más nueva primero,
  como `GET /usuarios/` (`app/repositories/user_repository.py:114`). *Medida:* los tests de orden y de páginas; ME7 y
  MG6 muertos.
- **(b) Admin por `created_at` descendente, y el id después:** *medida*: `8 failed, 1220 passed, 60 warnings`
  (`test_with_no_filter_every_reservation_comes_newest_first`, los tres casos de
  `test_the_range_of_service_days_includes_its_ends`, `test_a_page_is_a_slice_of_the_same_order`, los dos roles de
  `test_an_admin_or_a_superadmin_lists_every_reservation` …). En la aplicación los dos órdenes coinciden (el id y
  `created_at` crecen juntos); caen porque los tests siembran `created_at` en los bordes del día de Colombia, fuera
  del orden de los ids, y porque en SQLite ese orden compara horas como texto.
- **(c) Paginación por cursor:** *no medida*; sin precedente en el repositorio y con más código.
- **(d) Página con total (`{"items": […], "total": n}`):** *no medida*; una consulta `COUNT` más por petición, y la
  respuesta deja de ser una lista, como la de `GET /auditoria/`.

### P5 — El calendario de un paquete inactivo o mal formado (C7)
- **Caso:** el catálogo público solo lista los activos fuera de la papelera
  (`app/repositories/service_repository.py:39`); un paquete mal formado no ofrece ningún día (`offers_day`,
  `app/services/availability_rules.py:83`); `POST /reservas/` responde 409 al inactivo (ADR-0029, punto 3).
- **(a) Elegida (E1) — `[]` para los dos:** el calendario responde qué días se pueden reservar, y la respuesta
  verdadera es "ninguno"; el cliente muestra lo mismo que con un paquete activo sin fechas (B4, A7). *Medida:* los
  tests `[inactive]`, `[always-with-windows]`, `[date-ranges-without-windows]` y el HTTP; MC3 muerto.
- **(b) 409 al inactivo (`PackageNotBookableError`, la respuesta de `POST /reservas/`):** *medida*: `2 failed, 1226
  passed, 60 warnings` (`test_an_inactive_or_malformed_package_has_no_open_day[inactive]` y
  `test_an_inactive_package_answers_an_empty_list`). El mal formado seguiría en `[]`: rechazarlo pide una comprobación
  que hoy no existe (*no medida*).
- **(c) 404 al inactivo, como un id que no existe:** *medida*: `2 failed, 1226 passed, 60 warnings` (los mismos dos).
  No deja ver qué ids tienen un paquete que el catálogo no publica (R9), pero el calendario diría de ese paquete menos
  que `POST /reservas/`.

### P6 — Un tope al tamaño del rango del calendario (C8)
- **Caso:** la ruta es pública; sin tope, alguien pide diez años, o de 0001 a 9999.
- **(a) Elegida (E1) — sin tope:** `open_days` recorre solo la intersección del rango con el tramo reservable, así
  que el trabajo y la respuesta los acota el horizonte. *Medida (fila S5):* con 300 reservas `confirmed` del 1 ene al
  27 oct 2027 y la media de 50 llamadas, enero (0 días libres) tarda 2,20 ms; quince años (65 días), 2,35 ms; de
  0001-01-01 a 9999-12-31 (65 días), 2,24 ms. El test de quince años da los 365 días; MB3 (recorrer el rango pedido)
  muerto.
- **(b) Tope de 366 días como regla de forma (422), con el precedente de las 366 franjas de ADR-0027:** *medida*: `1
  failed, 1227 passed, 61 warnings` (`test_a_range_of_years_answers_the_bookable_days`). En la primera pasada, sin ese
  test, (b) dejaba la suite en verde: ningún test HTTP pedía un rango largo, y por eso se añadió ("Qué medí", Dos
  pasadas). Rechaza una petición que (a) responde igual de rápido.

### P7 — La forma de BE-18: qué estados, quién la ve y si lleva período (C9)
- **(a) Elegida (E1):** `GET /reservas/por-estado`, para admin y superadmin (el guard de admin, como el listado);
  responde `{"pending", "confirmed", "cancelled", "expired"}`, las cuatro siempre, con el estado real, y un período
  opcional de días de creación en Colombia (`created_from`, `created_to`, con las reglas de B15). Una consulta con
  cuatro `count(*) FILTER`, cada una con la condición del filtro de estado del admin. *Medida:* los 7 tests de I y los
  10 de J; MI1, MI2, MJ1 y MJ2 muertos.
- **(b) Sin período:** *medida*: `4 failed, 1224 passed, 58 warnings` (`test_the_period_goes_in_the_query_string`, los
  dos 422 del período y el OpenAPI).
- **(c) Con los cinco filtros del listado (menos el estado):** *no medida*; el repositorio ya tiene las condiciones,
  pero son más pruebas y nadie lo pidió.
- **(d) Solo superadmin:** *no medida*; cambia el guard y los dos casos por rol.
- **(e) Una quinta clave `live`:** *no medida*; es `pending + confirmed`, y la suma la hace el cliente.

### P8 — Los nombres de las rutas y de sus parámetros, y el grupo por defecto (C12)
- **Rutas (español):** `GET /servicios/{service_id}/disponibilidad` (ADR-0002 la cuelga del paquete; queda
  traducirla), `GET /reservas/mias` ("lo mío", como `/usuarios/mi-perfil`), `GET /reservas/` (el listado del admin,
  como `GET /usuarios/`) y `GET /reservas/por-estado` (dice qué cuenta; BE-75 tendrá su ruta).
- **Medido — los parámetros y campos que ya existen están en inglés:** de consulta, `limit`, `offset`, `entity_name`,
  `entity_id` (`app/api/routers/audit.py:12-19`) y `token` (`GET /usuarios/verificar-email`); de ruta, `service_id` y
  `cedula`; de cuerpo, `service_id`, `reservation_date`, `email`… La única palabra en español es `cedula`, la
  excepción (a) de AGENTS §4. "En español como sus vecinas" vale para las rutas, no para los parámetros.
- **(a) Elegida (E1) — rutas en español; parámetros y valores en inglés,** como los campos del JSON y los estados:
  `group` (`upcoming`, `past`, `cancelled`, `expired`; `upcoming` si no se envía, como en las fuentes de B11),
  `status` (los cuatro y `live`), `cedula`, `service_id`, `date_from`, `date_to`, `created_from`, `created_to`,
  `limit`, `offset`. Ningún alias.
- **(b) Parámetros en español con alias** (`grupo=proximas`, `desde`, `hasta`, `creada_desde`…): *medida* en S2 (un
  modelo con `Field(alias="desde")` lee `desde` y responde 422 a `date_from`) y, aplicada a `group` y al calendario en
  la copia final, `12 failed, 1216 passed, 64 warnings` (los tests que envían `group`, `date_from` o `date_to`). Los
  valores de `status` seguirían en inglés (son los de la columna) o necesitarían su propia traducción.
- **(c) `group` obligatorio (422 si no se envía):** *medida*: `8 failed, 1220 passed, 64 warnings` (sin `group`, la
  página del turista responde 422: `test_without_a_group_the_upcoming_ones_answer`,
  `test_tourist_route_lets_tourist_through[GET /reservas/mias]` …).
- **(d) `from` y `to`, literales de ADR-0002:** *medida* en S2: funcionan con `alias="from"` (`from` es palabra
  reservada de Python); el admin necesitaría además otros dos pares de nombres.

### P9 — El nombre del campo con el nombre del paquete (E1, decisión 6)
- **Caso:** David decidió el 14 dic (E1) que las filas de `GET /reservas/mias` y de `GET /reservas/` llevan el nombre
  actual del paquete, además de `service_id`, leído por una relación de la reserva con su paquete, y dejó el nombre
  del campo al plan. **Medido:** los campos de reservas que ya existen nombran al paquete con `service`
  (`service_id` en `ReservationCreate`, `ReservationResponse` y los DTO de F y H; el modelo es `TouristService`, la
  tabla `tourist_services`); de los JSON de la API, ninguno lleva `package`. Los campos van en inglés (AGENTS §4;
  P8 (a)).
- **(a) Elegida (E2) — `service_name`,** plano, junto a `service_id`: nombra al paquete con la misma palabra que el
  campo de al lado, y se lee de la relación como `cedula` se lee del turista:
  `Field(validation_alias=AliasPath("service", "name"))`. *Medida:* la suite final, `1234 passed`; los cuatro
  tests del nombre (F y H), las claves exactas de las dos respuestas y del OpenAPI, ME8 y MG8 muertos.
- **(b) `package_name`:** "paquete" es la palabra del dominio y de las rutas, pero junto a `service_id` nombraría la
  misma cosa con dos palabras en una fila. *No medida:* el mismo código con otro nombre; caerían los tests que nombran
  la clave.
- **(c) Un objeto anidado (`"service": {"id", "name"}`):** *no medida*; repetiría `service_id` o lo quitaría de la
  fila (E1 lo deja), y abre la puerta a "otro dato del paquete", que E1 excluye.
- **(d) `name`:** *no medida*; en una reserva no dice de qué es el nombre.

## Análisis del redactor

1. **Qué cambia y por qué.** Ninguna ruta lee reservas (verificación). El ítem añade cuatro lecturas, de abajo arriba:
   dos reglas puras en `availability_rules.py` (`bookable_span`, que ahora usa también `check_reservation_day`, y
   `open_days`); en el repositorio, una sola familia de condiciones escritas con `_holds_its_date` (`_window_ended`,
   `_expired_in_fact`, `_in_group`, `_in_status`) y cuatro consultas (`held_days`, `list_of_tourist`, `list_matching`,
   `count_by_status`); cuatro métodos del servicio; los DTO de consulta y de salida; y cuatro rutas. El repositorio,
   que ya era el dueño de la definición de reserva viva (R4 de BE-70), es el único sitio que decide el estado real:
   los listados reciben `ListedReservation(reservation, status)` y el conteo usa la misma condición que el filtro del
   admin, así que un listado filtrado y una cuenta no pueden discrepar.
2. **Por qué el estado real se decide en SQL y no en Python.** Medido (fila S3): SQLite devuelve `expires_at` sin
   zona; comparar en Python con `utc_now()` lanzaría `TypeError` en la suite y funcionaría en PostgreSQL. La consulta
   trae, junto a cada fila, el booleano "su plazo terminó sin pagar" (`_window_ended`), y el repositorio lo traduce a
   `expired`. Ninguna hora se compara en Python.
3. **La forma de cada consulta es del DTO.** Los parámetros viven en modelos de Pydantic que FastAPI lee de la cadena
   de consulta (`Annotated[Modelo, Query()]`, medido en S1): un rango invertido es 422 con `loc ["query"]` (B7, B15),
   un grupo o un estado desconocido y una página fuera de límites, 422 con el nombre del campo. Es el primer uso en el
   repositorio; el único precedente (`GET /auditoria/`) declara cada `Query` suelto, y así no se puede comparar dos
   parámetros en el DTO. `_check_order` es una sola función para los cuatro rangos.
4. **B8 sin `get_user_by_cedula`.** B8 pide que la búsqueda por cédula incluya la papelera, "como `recuperar`". Con
   B12 una cédula sin cuenta es lista vacía, así que el listado no necesita buscar antes al usuario: filtra las
   reservas cuyo `user_id` está en `SELECT id FROM users WHERE cedula = …`, sin condición sobre `deleted_at`. La
   papelera entra por construcción, con una consulta y sin rama de "no existe". Mutante MG1 (añadir `deleted_at IS
   NULL`): muerto. David eligió este mecanismo frente a la letra de B8 (`get_user_by_cedula(include_deleted=True)` y
   después filtrar por id): "su decisión era qué ve el admin, no cómo" (E1).
5. **El router arma la respuesta (ADR-0024).** `_shown` valida la reserva con el DTO y pone el estado real en lugar
   del de la columna; `AdminReservationResponse` hereda de `OwnReservationResponse` (salida de salida, backlog A9) y
   lee la cédula y `deleted_at` del turista que el repositorio carga con `selectinload`. El nombre del paquete (E1) va
   por el mismo camino que la cédula: `OwnReservationResponse.service_name` lo lee con `AliasPath("service", "name")`
   de la relación nueva `Reservation.service` (sin `back_populates`: `TouristService` no cambia; sin columna ni
   migración), que `list_of_tourist` y `list_matching` cargan con `selectinload`; `AdminReservationResponse` lo hereda.
   Sin esa carga, la sesión asíncrona de la petición no trae el paquete sola y los tests HTTP de F y H caen (ME8-K y
   MG8-K, punto 10). El calendario responde `list[date]`: ninguna reserva entra en la respuesta (rincón 6), y
   `held_days` solo trae fechas.
6. **Orden de fases y dependencias.** A (documentación) fija lo que el código cumple. B antes de C (`open_days`,
   `bookable_span`); C antes de D (la ruta llama a `available_days`) y antes de E, G e I (las fábricas y el servicio
   de `tests/conftest.py`). E antes de F; F antes de H (`PageQuery`, `OwnReservationResponse`, `_shown`); E antes de G
   (`_listed`, `_expired_in_fact`); G antes de I (`_in_status`, `_created_within`, `_creation_bounds`); D antes de H y
   J (`_check_order`). K describe D, F, H y J. La cadena es lineal: A → K.
7. **Tests que congelan comportamiento relacionado.**
   - `tests/test_reservations.py` (`ANSWER_KEYS`, `:26`, `:167`, `:291`): no cambia con P2 (a); con P2 (b) caerían
     cinco tests, tres más de los que cita la adenda (medido).
   - `tests/test_route_guards.py`: el inventario gana cuatro rutas (una pública, una de turista, dos de admin); ningún
     test del inventario cambia, solo sus tablas.
   - `tests/test_availability_rules.py`: los tests de `check_reservation_day` siguen en verde con la refactorización a
     `bookable_span` (B GREEN).
   - Los cinco archivos con fábrica propia (`test_package_availability.py`, `test_reservations.py`,
     `test_reservations_schema.py`, `test_reservation_repository.py`, `test_reservation_service.py`) no se tocan
     (B16).
   - `tests/conftest.py` gana tres fixtures: las dos fábricas (B16, R10 de BE-70) y `reservation_service` (decisión
     de este plan: sin ella, cada módulo nuevo copiaría el `service_for` de `test_reservation_service.py`).
     `persist_package` acepta `name` (por defecto, el mismo para todos), porque los tests de E1 necesitan paquetes
     con nombres distintos.
   - Los `ANSWER_KEYS` de `tests/test_own_reservations.py` y de `tests/test_reservation_listing.py` fijan las claves
     exactas de las dos respuestas, `service_name` incluido; el de `tests/test_reservations.py` (el alta) no cambia.
8. **Lo que se prueba sin mocks.** Ningún test nuevo usa un doble: el reloj es el `monkeypatch` de
   `availability_rules.utc_now` que ya usan los módulos de reservas (15 dic 2026, mediodía en Bogotá), y cada estado
   se siembra por el ORM con las fábricas.
9. **Riesgos.** (a) PostgreSQL: la comparación de horas del estado real, los bordes del día de Colombia y
   `count(*) FILTER`; solo los ven los pasos PG1–PG4 de David. (b) SQLite devuelve las horas sin zona: los tests HTTP
   leen `expires_at` y `created_at` con `_instant`, que les pone UTC cuando falta (la aplicación escribe siempre UTC);
   en PostgreSQL el JSON lleva `Z`. (c) `limit`/`offset` sobre datos vivos: con un orden total, la misma página da lo
   mismo mientras los datos no cambian; si entra una reserva entre dos páginas, la siguiente puede repetir una (propio
   de `offset`; P4). (d) El calendario distingue un id inactivo de uno inexistente (R9). (e) Sin índice nuevo (P3).
10. **Mutantes** (cada uno en su copia, suite completa, sobre el estado de su fase). MB1–MB5 son de la primera
    medición (el estado B no cambió); los demás se repitieron en la enmienda sobre los estados nuevos, con MG7
    reescrito (la línea que carga al turista carga ahora también el paquete); ME8 y MG8 son nuevos (E1), y ME8-K y
    MG8-K repiten sus cambios sobre el estado final:

| Mutante | Fase · archivo | Cambio | Resultado | Lo mata (entre otros) |
|---|---|---|---|---|
| MB1 | B · reglas | el tramo reservable abre hoy (antelación − 1) | muerto, `6 failed` | `test_today_a_past_day_or_one_past_the_horizon_may_not_be_booked[today]`, `test_the_lead_time_is_the_package_own` … |
| MB2 | B · reglas | `open_days` no mira los días ocupados | muerto, `1 failed` | `test_open_days_follow_the_windows_and_leave_out_the_held_ones` |
| MB3 | B · reglas | `open_days` recorre el rango pedido, sin el tramo reservable | muerto, `7 failed` | `test_open_days_are_the_bookable_days_of_the_range[from-yesterday-leaves-out-yesterday-and-today]`, `test_open_days_are_the_bookable_days_of_the_range[past-the-horizon-is-left-out]` … |
| MB4 | B · reglas | `open_days` no mira el modo ni las franjas | muerto, `3 failed` | `test_open_days_follow_the_windows_and_leave_out_the_held_ones`, `test_a_malformed_package_has_no_open_day[always-with-windows]` … |
| MB5 | B · reglas | `open_days` deja fuera el último día | muerto, `4 failed` | `test_open_days_are_the_bookable_days_of_the_range[from-yesterday-leaves-out-yesterday-and-today]`, `test_open_days_are_the_bookable_days_of_the_range[past-the-horizon-is-left-out]` … |
| MC1 | C · repositorio | `held_days`: cualquier reserva ocupa su día | muerto, `4 failed` | `test_only_a_live_reservation_holds_its_day[pending-ended-now]`, `test_only_a_live_reservation_holds_its_day[expired]` … |
| MC2 | C · repositorio | `held_days` por la columna (una `pending` vencida ocupa) | muerto, `2 failed` | `test_only_a_live_reservation_holds_its_day[pending-ended-now]`, `test_the_query_marks_nothing_and_audits_nothing` |
| MC3 | C · servicio | el calendario no mira `is_available` | muerto, `1 failed` | `test_an_inactive_or_malformed_package_has_no_open_day[inactive]` |
| MC4 | C · servicio | el calendario busca con `include_deleted=True` | muerto, `1 failed` | `test_a_package_in_the_recycle_bin_is_not_found_as_one_that_does_not_exist` |
| MC5 | C · servicio | el calendario vence y confirma antes (ADR-0002 al pie de la letra, P1) | muerto, `1 failed` | `test_the_query_marks_nothing_and_audits_nothing` |
| MC6 | C · repositorio | `held_days` de todos los paquetes | muerto, `1 failed` | `test_a_reservation_of_another_package_holds_nothing_here` |
| MC7 | C · servicio | el hoy del calendario en UTC | muerto, `1 failed` | `test_today_is_the_date_in_colombia` |
| MD1 | D · router de paquetes | la ruta detrás del guard de admin | muerto, `9 failed` | `test_anyone_reads_the_open_days_without_signing_in`, `test_the_route_marks_nothing_expired` … |
| MD2 | D · schemas | un rango invertido se acepta | muerto, `1 failed` | `test_a_malformed_range_answers_422[inverted]` |
| MD3 | D · `main.py` | sin los dos nombres de `field_dict` | **vivo** (`1153 passed, 49 warnings`) | ninguno: solo cambia un texto en español del 422, que AGENTS §5 prohíbe afirmar |
| ME1 | E · repositorio | una `pending` que vence ahora sigue pagable (`<`) | muerto, `3 failed` | `test_each_reservation_is_in_one_group_and_only_one[expired]`, `test_an_ended_pending_reservation_shows_as_expired_and_stays_pending` … |
| ME2 | E · repositorio | el grupo `expired` por la columna | muerto, `3 failed` | `test_each_reservation_is_in_one_group_and_only_one[expired]`, `test_an_ended_pending_reservation_shows_as_expired_and_stays_pending` … |
| ME3 | E · repositorio | hoy es pasada, no próxima | muerto, `4 failed` | `test_each_reservation_is_in_one_group_and_only_one[upcoming]`, `test_each_reservation_is_in_one_group_and_only_one[past]` … |
| ME4 | E · servicio | el hoy del turista en UTC | muerto, `1 failed` | `test_today_is_the_date_in_colombia` |
| ME5 | E · repositorio | los listados muestran el estado de la columna | muerto, `2 failed` | `test_an_ended_pending_reservation_shows_as_expired_and_stays_pending`, `test_a_pending_reservation_is_upcoming_while_payable[ended-now]` |
| ME6 | E · repositorio | un turista lee las reservas de todos | muerto, `2 failed` | `test_each_reservation_is_in_one_group_and_only_one[upcoming]`, `test_a_tourist_never_reads_another_tourist_reservations` |
| ME7 | E · repositorio | las pasadas por día ascendente, como las próximas | muerto, `4 failed` | `test_each_reservation_is_in_one_group_and_only_one[cancelled]`, `test_each_reservation_is_in_one_group_and_only_one[expired]` … |
| ME8 | E · repositorio | `list_of_tourist` no carga el paquete (E1) | muerto, `1 failed` | `test_each_row_comes_with_its_own_package_loaded` |
| MF1 | F · router de reservas | `GET /reservas/mias` con `UserDep` | muerto, `2 failed` | `test_tourist_route_rejects_admin_and_superadmin[GET /reservas/mias-admin]`, `test_tourist_route_rejects_admin_and_superadmin[GET /reservas/mias-superadmin]` |
| MF2 | F · router de reservas | el router responde el estado de la columna | muerto, `1 failed` | `test_the_expired_group_shows_the_real_status` |
| MF3 | F · schemas | el grupo por defecto es `past` | muerto, `5 failed` | `test_a_tourist_reads_an_upcoming_reservation_with_its_creation`, `test_each_row_shows_the_name_of_its_own_package` … |
| MG1 | G · repositorio | la cédula deja fuera la papelera | muerto, `2 failed` | `test_the_cedula_filter_finds_the_reservations_of_its_tourist[a-tourist-in-the-recycle-bin]`, `test_the_filters_combine` |
| MG2 | G · repositorio | el filtro `pending` por la columna | muerto, `1 failed` | `test_the_status_filter_reads_the_real_status[pending-means-payable]` |
| MG3 | G · repositorio | `live` por la columna (`pending` o `confirmed`) | muerto, `1 failed` | `test_the_status_filter_reads_the_real_status[live]` |
| MG4 | G · servicio | un día de creación es un día de UTC | muerto, `3 failed` | `test_a_day_of_creation_is_a_day_in_colombia[from-the-13th]`, `test_a_day_of_creation_is_a_day_in_colombia[up-to-the-12th]` … |
| MG5 | G · servicio | el último día de creación queda fuera | muerto, `2 failed` | `test_a_day_of_creation_is_a_day_in_colombia[up-to-the-12th]`, `test_a_day_of_creation_is_a_day_in_colombia[only-the-13th]` |
| MG6 | G · repositorio | la más antigua primero | muerto, `14 failed` | `test_with_no_filter_every_reservation_comes_newest_first`, `test_the_cedula_filter_finds_the_reservations_of_its_tourist[an-active-tourist]` … |
| MG7 | G · repositorio | sin cargar el turista | muerto, `1 failed` | `test_each_row_shows_the_real_status_and_its_tourist` |
| MG8 | G · repositorio | `list_matching` no carga el paquete (E1) | muerto, `1 failed` | `test_each_row_comes_with_its_own_package` |
| MH1 | H · router de reservas | `GET /reservas/` sin su guard | muerto, `3 failed` | `test_protected_route_rejects_request_without_token[GET /reservas/]`, `test_protected_route_rejects_verification_token_as_bearer[GET /reservas/]` … |
| MH2 | H · schemas | la respuesta no dice si la cuenta está en la papelera | muerto, `2 failed` | `test_an_admin_or_a_superadmin_lists_every_reservation[admin]`, `test_an_admin_or_a_superadmin_lists_every_reservation[superadmin]` |
| MH3 | H · schemas | un rango de creación invertido se acepta | muerto, `1 failed` | `test_a_malformed_filter_answers_422[creation-inverted]` |
| MI1 | I · repositorio | `pending` contadas por la columna | muerto, `4 failed` | `test_every_reservation_counts_once_by_its_real_status`, `test_the_period_is_a_range_of_creation_days_in_colombia[from-the-13th]` … |
| MI2 | I · repositorio | las cuentas no miran el período | muerto, `4 failed` | `test_the_period_is_a_range_of_creation_days_in_colombia[from-the-13th]`, `test_the_period_is_a_range_of_creation_days_in_colombia[up-to-the-12th]` … |
| MJ1 | J · router de reservas | `GET /reservas/por-estado` sin su guard | muerto, `3 failed` | `test_protected_route_rejects_request_without_token[GET /reservas/por-estado]`, `test_protected_route_rejects_verification_token_as_bearer[GET /reservas/por-estado]` … |
| MJ2 | J · schemas | un período invertido se acepta | muerto, `1 failed` | `test_a_malformed_period_answers_422[inverted]` |
| ME8-K | K · repositorio | ME8 sobre el estado final | muerto, `7 failed` | el test de E y seis HTTP de F: `test_a_tourist_reads_an_upcoming_reservation_with_its_creation`, `test_the_expired_group_shows_the_real_status` … |
| MG8-K | K · repositorio | MG8 sobre el estado final | muerto, `6 failed` | el test de G y cinco HTTP de H: `test_an_admin_or_a_superadmin_lists_every_reservation[admin]`, `test_the_query_string_carries_the_filters` … |

11. **Qué NO se toca.** `POST /reservas/` y `ReservationResponse` (P2); `live_from`, `expire_overdue`, `has_unpaid`,
    `holds_date` y `count_expired_unpaid`; `get_user_by_cedula` (punto 4); `UserResponse` (B10); `GET /servicios/`
    (A7) y `GET /servicios/{id}` (A5); el modelo `TouristService` y el estado del paquete en las filas (E1: solo el
    nombre; lo demás es BE-71); el esquema y las migraciones (P3; la relación con el paquete no es una columna); los
    cinco archivos de tests con fábrica propia (B16); `field_dict` para `limit` y `offset` (R5); AGENTS.md (R2);
    CONTEXT, PLAN y backlog (R3); el número de versión.

## Regla de alcance

**Sí:** ADR-0031 y la línea de estado de ADR-0002; `bookable_span` y `open_days` (y `check_reservation_day` sobre
`bookable_span`); los dos enumerados que no se guardan (`ReservationGroup`, `ReservationStatusFilter`); la relación de
la reserva con su paquete (E1); en el repositorio de reservas, `ListedReservation`, `ReservationCounts`, las
condiciones del estado real y las cuatro consultas, con el paquete cargado en los dos listados; en el servicio, los
cuatro métodos de lectura y los límites del día de Colombia; los DTO de consulta y de salida (con `service_name`); las
cuatro rutas, su inventario y sus nombres en `field_dict`; las dos fábricas y el servicio de
`tests/conftest.py`; los tests de todo eso; los README. Diecinueve archivos: `app` 8, `tests` 7, `docs/adr` 2,
README 2.
**No:** lo del punto 11 del Análisis y lo que la adenda deja fuera. Lo que aparezca fuera va a Residuales.

## Fases

Cómo se aplica cada Anexo: se copia el bloque entre `~~~~diff` y `~~~~` a un archivo fuera del repositorio (p. ej.
`%TEMP%\be17-C.diff`), sin esas dos líneas, y desde la raíz del repo se aplica con `git -c core.autocrlf=false apply`.
En las fases de código, primero `git apply --include="tests/*" <archivo>` (RED) y después
`git apply --exclude="tests/*" <archivo>` (GREEN); `tests/conftest.py` cae en el primero. En A, `git apply <archivo>`
y después se sustituye `<fecha>` (una vez en cada uno de los dos archivos) por la fecha de aprobación de la línea
**Estado** de la cabecera. Medido así en una copia limpia ("Qué medí"). La compuerta, como dice AGENTS §6:
`./venv/Scripts/python.exe scripts/check.py`. Los números esperados son los medidos. Ninguna fase cambia el esquema
ni trae migración (P3): PostgreSQL hace falta solo para los pasos de David después de D, F, H y J.

**Autoverificación:** cada fase toca como mucho cinco archivos de un solo dominio; A, B y K tocan dos, y A es la única
sin código (K tiene menos líneas que A, como L frente a A en BE-70). BE-18 se salda en I y J.

### Fase A — ADR-0031 y la línea de estado de ADR-0002 (la más pequeña)
- **Archivos (2):** `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md` (nuevo),
  `docs/adr/0002-modelo-de-reservas.md`.
- **Cambios exactos:** Anexo A; `<fecha>` (una vez en cada archivo) por la fecha de aprobación. En ADR-0002 solo
  cambia su línea de estado (precedente: ADR-0028).
- **Tests (RED primero):** no aplica (documentación fuera de `check_docs`). Comprobación:
  `./venv/Scripts/python.exe scripts/check.py --no-tests` en verde y
  `grep -c "<fecha>" docs/adr/0031-*.md docs/adr/0002-*.md` → `0` y `0`.
- **Criterio de aceptación:** los dos archivos son los del Anexo A con la fecha; nada más cambia.
- **Fuera de alcance:** ADR-0028 (no cambia: ADR-0031 lo complementa), AGENTS.md (R2), CONTEXT, PLAN y backlog.
- **Commit:**
  ```
  docs(adr): add ADR-0031 on reservation queries that only read

  BE-17 builds the readers ADR-0028 left out: the public calendar of a
  package, a tourist's own reservations, the admin's listing and, with
  BE-18, the counts by status. ADR-0002 still said to expire pending
  reservations "when computing availability"; David decided that the
  calendar only reads (decision B1), so an anonymous request writes
  nothing and leaves no "system" audit row. Inverting a point is a new
  ADR, not an addendum (ADR-0009, point 3).

  ADR-0031 supersedes ADR-0002 in that phrase only and records the rules
  of the four routes: every answer shows the real status, the calendar
  gives only dates, the admin's five filters, the tourist's four groups,
  the package's current name in both listings (amendment E1), the counts
  and the 422 of a malformed range. The status line of ADR-0002 names
  it, as it names ADR-0028.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — Las reglas puras del calendario
- **Archivos (2):** `app/services/availability_rules.py`, `tests/test_availability_rules.py`.
- **Cambios exactos:** Anexo B. `bookable_span(today, min_lead_days)` (de hoy más la antelación a hoy más
  `OFFER_HORIZON_DAYS`); `check_reservation_day` la usa en vez de repetir los dos bordes (sin cambiar sus textos);
  `open_days(mode, windows, requested, bookable, held)`: los días del rango dentro del tramo reservable que el paquete
  ofrece (`offers_day`) y ninguna reserva ocupa, recorriendo solo la intersección.
- **Tests (RED primero):** 13 casos unitarios: el tramo con 1 y 3 días de antelación; ayer y hoy fuera, el horizonte
  dentro y el día siguiente fuera; un mes pasado y uno tras el horizonte vacíos; solo hoy vacío; solo mañana; quince
  años dan los 365 días; las franjas y los días ocupados; los dos mal formados; una antelación mayor que el horizonte.
  Esperado: `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`:
  `1075 passed, 45 warnings, 1 error` (el módulo entero no se recoge).
- **Criterio de aceptación:** compuerta en 0 con `1124 passed`, 99,03 %, mypy 86; MB1–MB5 muertos; los tests de
  `check_reservation_day` siguen en verde sin tocarlos.
- **Fuera de alcance:** quién las usa (C); mover el reloj.
- **Commit:**
  ```
  feat(services): add the bookable span and the open days of a range

  The calendar of BE-17 must say which days of a range a package may be
  booked on, and agree with what POST /reservas/ accepts. The bounds of
  a bookable day now live in one function:

  - bookable_span: from today plus the package's lead time to today plus
    OFFER_HORIZON_DAYS, in Colombia; check_reservation_day judges a
    booking with it, so the two cannot drift apart.
  - open_days: the days of a requested range within that span that the
    package offers and no live reservation holds. A day outside the span
    is left out, not refused (decision B7), and only the days of both
    spans are walked, so a range of years costs no more than the horizon.

  Nothing calls open_days yet.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — El calendario en el servicio, sin escribir
- **Archivos (4):** `app/repositories/reservation_repository.py`, `app/services/reservation_service.py`,
  `tests/conftest.py`, `tests/test_reservation_availability.py` (nuevo).
- **Cambios exactos:** Anexo C. `ReservationRepository.held_days(service_id, first_day, last_day, now)`: solo las
  fechas que ocupa una reserva viva (`_holds_its_date`), sin cargar ningún turista.
  `ReservationService.available_days`: papelera o id desconocido → `NotFoundError` con el texto de siempre; inactivo →
  `[]` (P5); si no, `open_days` con `bookable_span` de hoy en Colombia. No llama a `expire_overdue`, no confirma, no
  audita (B1). En `tests/conftest.py`: `persist_package` y `persist_reservation` (B16) y `reservation_service` (el
  servicio sobre la sesión del test, para que los cuatro módulos nuevos no copien el `service_for` de
  `test_reservation_service.py`). `persist_package` acepta `name`, por defecto el mismo para todos (E1).
- **Tests (RED primero):** 19 sobre la base de la suite: el rango con ayer y hoy; cinco estados (solo la `pending`
  pagable y la `confirmed` ocupan; la que vence justo ahora, la `expired` y la `cancelled` no); la consulta no marca
  ni audita nada (B1); la reserva de otro paquete no ocupa; las franjas; la antelación propia; tres rangos fuera de lo
  reservable; quince años; inactivo y los dos mal formados; la papelera con el texto del id desconocido; hoy en
  Colombia a las 23:30. Esperado: `19 failed, 1124 passed, 45 warnings`.
- **Criterio de aceptación:** compuerta en 0 con `1143 passed`, 99,04 %, mypy 87; MC1–MC7 muertos.
- **Fuera de alcance:** la ruta (D); el barrido (BE-82).
- **Commit:**
  ```
  feat(reservations): compute the open days of a package without writing

  ReservationService.available_days answers the calendar: a package in
  the recycle bin is not found, as an unknown id (ADR-0029); an inactive
  one has no open day; an active one opens the days of the range, within
  its lead time and the horizon, that it offers and no live reservation
  holds. A pending reservation whose window ended frees its day and is
  left pending: the query expires nothing and audits nothing (decision
  B1, ADR-0031).

  - reservation_repository.py: held_days reads only the dates a live
    reservation holds, so the public answer can carry no tourist.
  - tests/conftest.py: persist_package and persist_reservation, the
    common factories BE-70's residual R10 asked for once a third module
    needed them (decision B16), and the reservation service over the
    test's own session. persist_package takes a name, so a test can tell
    packages apart by it. The five files with their own copies keep
    theirs.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — `GET /servicios/{service_id}/disponibilidad`, pública
- **Archivos (5):** `app/schemas/reservation.py`, `app/api/routers/service.py`, `app/main.py`,
  `tests/test_route_guards.py`, `tests/test_reservation_availability.py`.
- **Cambios exactos:** Anexo D. `AvailabilityQuery` (`date_from`, `date_to`, obligatorios; rango invertido → 422 por
  `_check_order`, que reusan los DTO de F, H y J); la ruta en `public_router` (`read_availability`,
  `response_model=list[date]`); `field_dict` gana `date_from` y `date_to`; el inventario la pone en `PUBLIC_ROUTES`
  con 422 en `_ANONYMOUS_ON_PUBLIC_ROUTE`.
- **Tests (RED primero):** 9 HTTP y 1 del inventario: el 200 con solo fechas y sin la cédula de quien ocupa un día; la
  ruta no marca nada (fila `pending`, sin auditoría); inactivo → `[]`; papelera y id desconocido con el mismo 404 y el
  mismo cuerpo; tres 422 (invertido, sin `date_to`, una fecha que no es fecha); quince años responden los 365 días,
  sin tope (P6); el OpenAPI. Esperado: `10 failed, 1143 passed, 45 warnings` (el test de la papelera pasa sin la ruta:
  los dos reciben el 404 de una ruta que no existe, como en BE-70; el del inventario existente cae).
- **Criterio de aceptación:** compuerta en 0 con `1153 passed`, 99,05 %, mypy 87, `49 warnings` (los 4 nuevos son el
  `StarletteDeprecationWarning` de los 422, `(backlog S5)`); MD1 y MD2 muertos; MD3 vivo y declarado.
- **Fuera de alcance:** el catálogo `GET /servicios/` (A7) y `GET /servicios/{id}` (A5).
- **Después del commit:** paso PG1 de David.
- **Commit:**
  ```
  feat(services): add the public calendar of a package

  GET /servicios/{id}/disponibilidad: anyone, signed in or not, asks for
  the days of a range on which a package may be booked and gets a list of
  dates (BE-17; ADR-0002's availability endpoint, named in Spanish as its
  addendum said). Days before the lead time or past the horizon are left
  out, so a client asks for whole months without knowing the server's
  today; an inactive package answers [], one in the recycle bin 404, and
  a range that ends before it starts 422.

  - app/schemas/reservation.py: AvailabilityQuery, a query parameter
    model, so the order of the range is the DTO's to judge.
  - app/main.py: the Spanish names of date_from and date_to for the 422.
  - tests: the route is in PUBLIC_ROUTES; HTTP tests of the answer, the
    recycle bin, the 422s, the OpenAPI, and that the query marks nothing.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — Las reservas del turista por grupos, en el modelo, el repositorio y el servicio
- **Archivos (4):** `app/models/reservation.py`, `app/repositories/reservation_repository.py`,
  `app/services/reservation_service.py`, `tests/test_own_reservations.py` (nuevo).
- **Cambios exactos:** Anexo E. `ReservationGroup` (`upcoming`, `past`, `cancelled`, `expired`; no se guarda); la
  relación `Reservation.service` (`Mapped[TouristService]`, sin `back_populates`, sin columna; E1);
  `ListedReservation(reservation, status)`; `_window_ended(now)` escrita con `_holds_its_date` y `_expired_in_fact`;
  `_in_group`; `_group_order` (próximas por día ascendente, las demás descendente, el id desempata);
  `list_of_tourist(user_id, group, today, now, *, limit, offset)`, que carga el paquete de cada reserva
  (`selectinload`), y `_listed` (una consulta: la fila y el booleano "su plazo terminó", y de ahí el estado real);
  `ReservationService.own_reservations(tourist, group, *, limit, offset)`.
- **Tests (RED primero):** 12 sobre la base de la suite: cada grupo con lo suyo y nada más (hoy es próxima, ayer
  pasada, la vencida sin marcar es vencida); la vencida sin marcar se muestra `expired` y la fila sigue `pending`; una
  `pending` con un segundo de plazo es próxima y la que vence ahora no; un turista sin reservas no lee ninguna, en
  ningún grupo; el orden con dos del mismo día; páginas consecutivas; hoy en Colombia a las 23:30; cada fila trae
  cargado su propio paquete, también uno inactivo y uno en la papelera, con la sesión vaciada antes (`expunge_all`;
  E1). Esperado:
  `Interrupted: 1 error during collection` (`ImportError`); con `--continue-on-collection-errors`:
  `1153 passed, 49 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1165 passed`, 99,07 %, mypy 88; ME1–ME8 muertos.
- **Fuera de alcance:** la ruta (F); el listado del admin (G).
- **Commit:**
  ```
  feat(reservations): list a tourist's own reservations by group

  Decision B11 of BE-17: a tourist reads their reservations in four
  groups, each reservation in one: upcoming and past are the live ones,
  by their day against today in Colombia; cancelled, whatever the day;
  expired, by the clock and not by the column, so a pending reservation
  whose window ended is there although nobody marked it.

  - app/models/reservation.py: ReservationGroup, not stored, and the
    reservation's package as a relationship, so a listing reads its
    current name (amendment E1); no column and no migration.
  - reservation_repository.py: ListedReservation (the row and its real
    status), the conditions of each group written with _holds_its_date,
    and list_of_tourist with a total order (day, then id), which loads
    each reservation's package.
  - reservation_service.py: own_reservations reads today and now from
    availability_rules, as the rest of the service.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase F — `GET /reservas/mias`, solo para turistas
- **Archivos (5):** `app/schemas/reservation.py`, `app/api/routers/reservation.py`, `app/main.py`,
  `tests/test_route_guards.py`, `tests/test_own_reservations.py`.
- **Cambios exactos:** Anexo F. `PageQuery` (`limit` 20, de 1 a 100; `offset` ≥ 0), `OwnReservationsQuery` (`group`,
  `upcoming` si no se envía) y `OwnReservationResponse` (DTO de salida sobre `BaseModel`, con `created_at`, con
  `service_name` leído de la relación con `AliasPath("service", "name")` (P9, E1) y sin cédula ni id de la cuenta);
  `_shown` (el router pone el estado real en lugar del de la columna, ADR-0024); la ruta
  con `TouristDep`; `field_dict` gana `group`; el inventario la pone como `"tourist"` con 200 en
  `_TOURIST_PAST_TOURIST_GUARD`.
- **Tests (RED primero):** 12 HTTP y 5 del inventario (401 sin token, 401 con el token de verificación, 403 a admin y
  a superadmin, 200 al turista): el 200 exacto con `created_at` y `service_name` y sin la cédula; cada fila con el
  nombre de su propio paquete (dos paquetes, dos nombres), y el nombre de un paquete inactivo y de uno en la papelera
  (E1); el grupo `expired` con el estado real y la fila intacta; sin `group` responde lo mismo que `upcoming`; otro
  turista recibe `[]` en los cuatro grupos; `limit` y `offset`; cuatro 422 (grupo desconocido, `limit` 0 y 101,
  `offset` −1); el OpenAPI. Esperado: `18 failed, 1164 passed, 49 warnings` (los 17 nuevos y el inventario existente).
- **Criterio de aceptación:** compuerta en 0 con `1182 passed`, 99,08 %, mypy 88, `53 warnings`; MF1–MF3 muertos.
- **Fuera de alcance:** `POST /reservas/` y su `ReservationResponse` (P2).
- **Después del commit:** paso PG2 de David.
- **Commit:**
  ```
  feat(reservations): add GET /reservas/mias for the tourist's reservations

  A tourist pages through their own reservations of one group (upcoming
  when none is sent), each with its real status, created_at (decision
  B5) and the current name of its package (amendment E1), and never
  another account's, whatever the query. The answer is a new output DTO,
  so POST /reservas/ keeps the keys David accepted.

  - app/schemas/reservation.py: PageQuery (limit and offset as GET
    /auditoria/), OwnReservationsQuery and OwnReservationResponse, whose
    service_name is read from the reservation's package.
  - app/api/routers/reservation.py: the route under the tourist guard;
    the router puts the real status in place of the column's.
  - tests: the route inventory knows it; HTTP tests of the answer, the
    package's name, the default group, the page, the 422s and the
    OpenAPI.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase G — El listado del admin con cinco filtros, en el modelo, el repositorio y el servicio
- **Archivos (4):** `app/models/reservation.py`, `app/repositories/reservation_repository.py`,
  `app/services/reservation_service.py`, `tests/test_reservation_listing.py` (nuevo).
- **Cambios exactos:** Anexo G. `ReservationStatusFilter` (los cuatro estados y `live`; no se guarda); `_in_status`
  (cada estado real con las mismas condiciones que los grupos); `_created_within`; `list_matching(now, *, cedula,
  service_id, status, first_day, last_day, created_since, created_before, limit, offset)`, con `selectinload` del
  turista y del paquete (E1), de la más nueva a la más antigua por id, y la cédula buscada entre todas las cuentas,
  papelera incluida (B8), con una subconsulta y sin `get_user_by_cedula` (Análisis, punto 4); en el servicio,
  `_midnight_in_colombia` y `_creation_bounds` (un día de creación de Colombia → `[desde, hasta)` en UTC, B15) y
  `matching_reservations`.
- **Tests (RED primero):** 21 sobre la base de la suite, con dos turistas (uno en la papelera), un admin, dos paquetes
  con nombres distintos y cinco reservas creadas en los bordes del día de Colombia: sin filtros, todas y por id
  descendente; la cédula de una activa, de una en la papelera y de un admin; una cédula y un paquete de nadie → vacío;
  el paquete; los cinco estados (la `pending` vencida sin marcar sale en `expired` y no en `pending` ni en `live`); el
  estado real y el turista cargado de cada fila, con la sesión vaciada antes (`expunge_all`, como el test de
  `live_from` de BE-70); el paquete cargado de cada fila, el suyo y no el del otro, igual (E1); los
  rangos del día del servicio con un extremo o los dos; los rangos de creación (las 04:59 UTC del 13 son el 12 en
  Bogotá); dos combinaciones; una página. Esperado: `Interrupted: 1 error during collection`; con
  `--continue-on-collection-errors`: `1182 passed, 53 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1203 passed`, 99,11 %, mypy 89; MG1–MG8 muertos.
- **Fuera de alcance:** la ruta (H); el `id` de `UserResponse` (B10).
- **Commit:**
  ```
  feat(reservations): filter the platform's reservations for an admin

  Decision B9 of BE-17: an admin lists every reservation with five
  optional filters that combine, newest first, each with its tourist and
  its package loaded for the answer (amendment E1).

  - the cedula is looked up among every account, the recycle bin
    included (B8); one of nobody, or of an admin, matches nothing (B12);
  - the status is the real one, plus live (B14), with the same
    conditions the tourist's groups use;
  - the service days and the creation days, each a range with either end
    alone; a day of creation is a day in Colombia, turned into instants
    in UTC (B15).

  app/models/reservation.py gains ReservationStatusFilter, not stored.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase H — `GET /reservas/`, para admin y superadmin
- **Archivos (5):** `app/schemas/reservation.py`, `app/api/routers/reservation.py`, `app/main.py`,
  `tests/test_route_guards.py`, `tests/test_reservation_listing.py`.
- **Cambios exactos:** Anexo H. `ReservationFilters(PageQuery)` (los cinco filtros, `service_id` > 0, los dos rangos
  comprobados) y `AdminReservationResponse(OwnReservationResponse)` (`cedula` y `tourist_deleted_at`, leídos del
  turista: B13; hereda `service_name`); la ruta con `dependencies=[Depends(get_current_admin_user)]` (no necesita
  la identidad, como `GET /auditoria/`); `field_dict` gana `status`, `created_from` y `created_to`; el inventario la
  pone como `"admin"`.
- **Tests (RED primero):** 11 HTTP y 3 del inventario (401, 401 con el token de verificación, 403 al turista): admin
  y superadmin listan todo con las claves exactas (`service_name` incluido), la `pending` vencida como `expired`, la
  cédula y la marca de papelera; cada fila con el nombre de su propio paquete, y el nombre de un paquete inactivo y de
  uno en la papelera (E1); los filtros en la cadena de consulta; cinco 422 (los dos rangos invertidos, estado
  desconocido, `service_id` 0, `limit` 101); el OpenAPI. Esperado: `15 failed, 1202 passed, 53 warnings` (sin la
  ruta, `GET /reservas/` es 405).
- **Criterio de aceptación:** compuerta en 0 con `1217 passed`, 99,12 %, mypy 89, `58 warnings`; MH1–MH3 muertos.
- **Fuera de alcance:** BE-77 (la consulta completa de una reserva), BE-76 (IP).
- **Después del commit:** paso PG3 de David.
- **Commit:**
  ```
  feat(reservations): add GET /reservas/ for admins, with five filters

  Admins and superadmins list the platform's reservations, filtered and
  paged. Each shows its real status, the cedula of its tourist and never
  the account's id, tourist_deleted_at, which says whether that account
  is in the recycle bin (decision B13), and the current name of its
  package, as the tourist's listing (amendment E1). A filter that
  matches nothing answers []; an inverted range, an unknown status or a
  package id below 1 answers 422.

  - app/schemas/reservation.py: ReservationFilters and
    AdminReservationResponse, an output DTO on top of the tourist's.
  - app/main.py: the Spanish names of status, created_from, created_to.
  - tests: the route inventory; HTTP tests of both roles, the package's
    name, the filters in the query string, the 422s and the OpenAPI.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase I — BE-18: las cuentas por estado real, en el repositorio y el servicio
- **Archivos (3):** `app/repositories/reservation_repository.py`, `app/services/reservation_service.py`,
  `tests/test_reservation_counts.py` (nuevo).
- **Cambios exactos:** Anexo I. `ReservationCounts` (`pending`, `confirmed`, `cancelled`, `expired`);
  `count_by_status(now, *, created_since, created_before)`: una consulta con cuatro `count(*) FILTER (WHERE …)`, cada
  una con la condición de `_in_status`; `ReservationService.counts_by_status(created_from, created_to)` con
  `_creation_bounds`.
- **Tests (RED primero):** 7 sobre la base de la suite, con siete reservas de cuatro turistas: cada una cuenta una vez
  por su estado real (dos `pending` vencidas cuentan como `expired`); sin reservas, cuatro ceros; cuatro períodos
  (desde el 13, hasta el 12, solo el 13, uno sin ninguna); contar no escribe. Esperado: `Interrupted: 1 error during
  collection`; con `--continue-on-collection-errors`: `1217 passed, 58 warnings, 1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1224 passed`, 99,12 %, mypy 90; MI1 y MI2 muertos.
- **Fuera de alcance:** ingresos y proporción de pagadas (BE-75).
- **Commit:**
  ```
  feat(reservations): count the reservations by real status (BE-18)

  The first part of the metrics, the one that needs no payment (backlog
  BE-18, decision B2): how many reservations are pending, confirmed,
  cancelled and expired, with a pending one whose window ended counted
  as expired. One query with four count(*) FILTER, each with the
  condition of the admin's status filter, so a count and a filtered
  listing never disagree; an optional period of creation days in
  Colombia, as in the listing.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase J — BE-18: `GET /reservas/por-estado`
- **Archivos (4):** `app/schemas/reservation.py`, `app/api/routers/reservation.py`, `tests/test_route_guards.py`,
  `tests/test_reservation_counts.py`.
- **Cambios exactos:** Anexo J. `CreationPeriod` (los dos extremos opcionales, invertido → 422) y
  `ReservationCountsResponse` (las cuatro claves, siempre); la ruta con el guard de admin; el inventario la pone como
  `"admin"`. `field_dict` ya tiene `created_from` y `created_to` (H).
- **Tests (RED primero):** 7 HTTP y 3 del inventario: admin y superadmin leen las cuatro cuentas; el período en la
  cadena de consulta; sin reservas, cuatro ceros; dos 422; el OpenAPI. Esperado: `11 failed, 1223 passed, 58 warnings`.
- **Criterio de aceptación:** compuerta en 0 con `1234 passed`, 99,13 %, mypy 90, `60 warnings`; MJ1 y MJ2 muertos.
- **Fuera de alcance:** BE-75.
- **Después del commit:** paso PG4 de David.
- **Commit:**
  ```
  feat(reservations): add GET /reservas/por-estado (BE-18)

  Admins and superadmins read the four counts, zeros included, for every
  reservation or for a period of creation days in Colombia; a period
  that ends before it starts answers 422. Revenue and the share of paid
  reservations are backlog BE-75.

  - app/schemas/reservation.py: CreationPeriod and
    ReservationCountsResponse.
  - tests: the route inventory and HTTP tests of both roles, the period,
    the empty table, the 422s and the OpenAPI.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase K — Los README muestran cómo se consultan las reservas
- **Archivos (2):** `README.md`, `README.es.md`.
- **Cambios exactos:** Anexo K: la ruta pública en "Public Routes"/"Rutas Públicas" y las tres de reservas, con un
  párrafo sobre el estado real, el nombre del paquete (E1), la paginación, los filtros y el 422. Cada ejemplo lleva
  valores y el texto dice que un filtro que no se usa no se envía: uno vacío responde 422 (hallazgo 5 del contraste;
  S7 comprueba que cada `GET` de esta fase, copiado tal cual, responde 200).
- **Tests (RED primero):** no aplica. Comprobación: `grep -c "/reservas/\|disponibilidad" README.md README.es.md` →
  `6` y `6` (eran 2 y 2).
- **Criterio de aceptación:** compuerta en 0 con `1234 passed` (sin cambios).
- **Fuera de alcance:** las notas de versión (PR `chore(release)`, ADR-0025).
- **Commit:**
  ```
  docs(readme): show how reservations are read

  Both READMEs list the four routes of BE-17 and BE-18: the public
  calendar of a package, a tourist's own reservations by group, the
  admin's filtered listing and the counts by status, with what each
  answers and that every one shows the real status (ADR-0028, ADR-0031).
  The examples carry values, since an empty filter answers 422.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David contra PostgreSQL (`cmd`; aviso D de la adenda)

Lo que la suite sobre SQLite no ve (SQLite guarda las horas como texto): la comparación de `expires_at` con ahora que
decide el estado real, los bordes del día de creación en Colombia y `count(*) FILTER`. **Cuándo hace falta PostgreSQL
encendido:** después de los commits de D (PG1), F (PG2), H (PG3) y J (PG4); ninguna fase lo necesita antes, porque
este plan no trae migración (P3, elegida en E1: ningún índice; la relación con el paquete no es una columna).

Desde `C:\projects\ecotur-asoprado`, con el contenedor `ecotur_postgres` (PostgreSQL 16, puerto **5432**; en este
Windows otro PostgreSQL escucha en el 5433) y el `.env` apuntando a él. **Medido por este plan:** el comportamiento de
la API, en la suite; y en `cmd` (sonda S6), el `for /f` y el `del` del bloque de entrada, sobre los bytes exactos que
responde el login de la app, y el `findstr` de los dos ajustes. **Sin medir, de memoria:** las salidas de `docker`,
`psql` (macro `Q`), `netstat`, `timeout` y `curl` contra uvicorn; ninguno de esos bloques se corrió. Repiten la forma
de los de BE-70, con otras rutas, salvo el bloque de entrada, que es nuevo: lee el token con `for /f` para que no
quede en la pantalla (aviso D); si falla, queda la forma de BE-70 (abajo).
Los pasos se llaman PG1–PG4 para no confundirlos con las propuestas P1–P9. Cada salida, literal, a la bitácora y al
handoff de la fase, salvo la del login y los tokens. Si una no coincide, se detiene y se avisa. Ningún paso borra
datos.

La macro de `psql` y la comprobación de la base, en la ventana 1, una vez por sesión:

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

```cmd
venv\Scripts\python.exe -m alembic current
```

Esperado: `b70a4c1e2d93 (head)` (la base no cambia en este ítem).

**Antes de PG1, David anota el valor que tienen hoy dos líneas de su `.env`** (ningún agente lo lee; no son
secretos):

```cmd
findstr /b "RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT=" .env
```

Esperado: esas dos líneas, con sus valores, que David copia a la bitácora antes de tocar nada. Si una no sale, el
`.env` no la tiene y rige su valor por defecto (`30` y `3`, `app/core/config.py:56` y `:59`). Después cambia él mismo
las dos líneas (o añade la que falte), y al terminar PG4 les devuelve los valores que anotó (o borra la que añadió):
sin pagos toda reserva vence, y con plazo de un minuto los pasos no esperan media hora.

```
RESERVATION_PAYMENT_MINUTES=1
UNPAID_RESERVATIONS_LIMIT=20
```

**Servidor (ventana 2, abierta durante cada paso).** El 8000 lo reserva `docker-compose.yml`; se usa el 8001:

```cmd
netstat -ano | findstr :8001
```

Esperado: ninguna línea. Luego, en la ventana 2:

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

Esperado: `Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)`. Tras cada commit de D, F, H y J se
reinicia (`Ctrl+C` y la misma línea).

**Entrar (al empezar cada paso; el token dura 30 minutos).** Hacen falta una cuenta de admin y dos de turista activas
(T1 y T2). Cada `set /p` va solo en su bloque: pegadas juntas, la segunda línea responde a la primera. El token no
se muestra: `curl` lo escribe en un archivo temporal, `for /f` lo lee sin eco y el archivo se borra; la clave se ve
solo mientras se escribe, y `cls` la quita.

```cmd
set /p CORREO=Correo: 
```

```cmd
set /p CLAVE=Clave: 
```

```cmd
set J={\"email\": \"%CORREO%\", \"password\": \"%CLAVE%\"}
set CLAVE=
curl -s http://127.0.0.1:8001/usuarios/login -H "Content-Type: application/json" -d "%J%" -o "%TEMP%\be17-login.json"
set J=
for /f "usebackq tokens=2 delims=:," %A in ("%TEMP%\be17-login.json") do @set TOKEN=%~A
del "%TEMP%\be17-login.json"
cls
```

```cmd
set ADMIN=%TOKEN%
curl -s -i http://127.0.0.1:8001/usuarios/mi-perfil -H "Authorization: Bearer %ADMIN%" | findstr /b "HTTP"
```

Esperado: `HTTP/1.1 200 OK`. Igual para T1 (`set T1=%TOKEN%`) y T2 (`set T2=%TOKEN%`), con su correo y su clave. Si
sale `401`, la clave o el correo no eran esos: se repiten los tres bloques. Ni el token ni la clave se pegan en
ninguna parte. **Medido en S6:** sobre los bytes exactos que responde `POST /usuarios/login` (`access_token` es la
primera clave), ese `for /f` deja en `TOKEN` el token sin comillas, y el `del` borra el archivo. **Si con la clave
correcta `mi-perfil` sigue dando `401`,** se entra como en P2.1 de BE-70, que David corrió el 12 dic: el mismo `curl`
sin `-o`, el token se copia de la pantalla a `set ADMIN=…` (o `T1`, `T2`) y después `cls`.

**PG1 — después del commit de D: el calendario lee por la hora y no escribe.**

Un paquete en `always`, activo:

```cmd
set J={\"name\": \"Prueba Del Calendario En Postgresql\",
set J=%J% \"base_price\": 50000, \"party_size\": 2,
set J=%J% \"is_available\": true, \"availability_mode\": \"always\"}
curl -s -i http://127.0.0.1:8001/servicios/ ^
 -H "Authorization: Bearer %ADMIN%" ^
 -H "Content-Type: application/json" -d "%J%"
```

Esperado: `HTTP/1.1 201 Created`; se anota el id: `set ID=pegue-aqui`. T1 reserva el 10 de marzo de 2027 y, en el
mismo bloque, se pide el calendario sin token: el plazo es de un minuto y el calendario no necesita el id de la
reserva.

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-03-10\"}
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T1%" ^
 -H "Content-Type: application/json" -d "%J%"
curl -s "http://127.0.0.1:8001/servicios/%ID%/disponibilidad?date_from=2027-03-08&date_to=2027-03-12"
```

Esperado: `201 Created` con `"status":"pending"` y, después, `["2027-03-08","2027-03-09","2027-03-11","2027-03-12"]`
(el 10 está ocupado). Luego se anota el id de la reserva: `set R1=pegue-aqui`. Pasado el minuto (`timeout` solo en
su bloque y con `/nobreak`):

```cmd
timeout /t 65 /nobreak
```

```cmd
curl -s "http://127.0.0.1:8001/servicios/%ID%/disponibilidad?date_from=2027-03-08&date_to=2027-03-12"
Q "SELECT id, status, expires_at <= now() AS vencio FROM reservations WHERE id = %R1%;"
Q "SELECT count(*) FROM audit_logs WHERE entity_name = 'Reservation' AND entity_id = '%R1%' AND action = 'UPDATE';"
```

Esperado: los cinco días, del 8 al 12; en la tabla, `pending | t` (la reserva venció por la hora y nadie la marcó);
y `0` filas `UPDATE` (B1: el calendario no escribe). Un rango invertido:

```cmd
curl -s -i "http://127.0.0.1:8001/servicios/%ID%/disponibilidad?date_from=2027-03-12&date_to=2027-03-08"
```

Esperado: `HTTP/1.1 422 Unprocessable Entity` (de memoria; Starlette puede escribir `Unprocessable Content`).

**PG2 — después del commit de F: el grupo `expired` lee por la hora.** T2 reserva el 11 de marzo:

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-03-11\"}
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T2%" ^
 -H "Content-Type: application/json" -d "%J%"
curl -s http://127.0.0.1:8001/reservas/mias -H "Authorization: Bearer %T2%"
```

Esperado: `201 Created` (se anota `set R2=pegue-aqui`) y una lista con esa reserva, `"status":"pending"`, su
`"created_at"` y `"service_name":"Prueba Del Calendario En Postgresql"` (E1). Esta creación vence `R1` (ADR-0028,
punto 8). Pasado el minuto:

```cmd
timeout /t 65 /nobreak
```

```cmd
curl -s "http://127.0.0.1:8001/reservas/mias?group=expired" -H "Authorization: Bearer %T2%"
curl -s http://127.0.0.1:8001/reservas/mias -H "Authorization: Bearer %T2%"
Q "SELECT id, status, expires_at <= now() AS vencio FROM reservations WHERE id = %R2%;"
```

Esperado: en `expired`, `R2` con `"status":"expired"`; en `upcoming`, `[]`; en la tabla, `pending | t`. Es la
comparación de horas de A8 en PostgreSQL.

**PG3 — después del commit de H: el listado del admin, el estado real y el día de creación de Colombia.**

```cmd
Q "SELECT (now() AT TIME ZONE 'America/Bogota')::date AS hoy_colombia, (now() AT TIME ZONE 'UTC')::date AS hoy_utc;"
```

Se anota `hoy_colombia`: `set HOY=pegue-aqui` (formato `AAAA-MM-DD`), y el día anterior: `set AYER=pegue-aqui`. Si
`hoy_utc` es otro día (de las 19:00 a las 24:00 de Colombia), este paso prueba además el borde de B15. T1 reserva el
12 de marzo y el admin filtra:

```cmd
set J={\"service_id\": %ID%, \"reservation_date\": \"2027-03-12\"}
curl -s -i http://127.0.0.1:8001/reservas/ ^
 -H "Authorization: Bearer %T1%" ^
 -H "Content-Type: application/json" -d "%J%"
curl -s "http://127.0.0.1:8001/reservas/?service_id=%ID%&status=pending" -H "Authorization: Bearer %ADMIN%"
curl -s "http://127.0.0.1:8001/reservas/?service_id=%ID%&created_from=%HOY%&created_to=%HOY%" -H "Authorization: Bearer %ADMIN%"
curl -s "http://127.0.0.1:8001/reservas/?service_id=%ID%&created_to=%AYER%" -H "Authorization: Bearer %ADMIN%"
```

Esperado: `201 Created` (se anota `set R3=pegue-aqui`); con `status=pending`, solo `R3`; con `HOY`, `R1`, `R2` y `R3`
si PG1 y PG2 fueron hoy (si no, solo las de hoy), cada una con `"cedula"` de su turista, `"tourist_deleted_at":null`
y `"service_name":"Prueba Del Calendario En Postgresql"`;
con `AYER`, ninguna creada hoy. Pasado el minuto:

```cmd
timeout /t 65 /nobreak
```

```cmd
curl -s "http://127.0.0.1:8001/reservas/?service_id=%ID%&status=expired" -H "Authorization: Bearer %ADMIN%"
curl -s "http://127.0.0.1:8001/reservas/?service_id=%ID%&status=live" -H "Authorization: Bearer %ADMIN%"
```

Esperado: en `expired`, `R3`, `R2` y `R1`, por id descendente, las tres con `"status":"expired"`; en `live`, `[]`.

**PG4 — después del commit de J: las cuentas por estado.**

```cmd
curl -s http://127.0.0.1:8001/reservas/por-estado -H "Authorization: Bearer %ADMIN%"
curl -s "http://127.0.0.1:8001/reservas/por-estado?created_from=%HOY%" -H "Authorization: Bearer %ADMIN%"
Q "SELECT status, count(*) FROM reservations GROUP BY status ORDER BY status;"
Q "SELECT count(*) AS pending_vencidas FROM reservations WHERE status = 'pending' AND expires_at <= now();"
```

Esperado: un objeto con las cuatro claves `pending`, `confirmed`, `cancelled` y `expired`. Contra la tabla: `pending`
de la API = `pending` de la tabla − `pending_vencidas`; `expired` de la API = `expired` de la tabla +
`pending_vencidas`; `confirmed` y `cancelled`, iguales. Con `created_from=%HOY%`, solo las creadas hoy en Colombia. Si
la aritmética no cuadra, se detiene: es `count(*) FILTER` en PostgreSQL.

**Al terminar PG4:** `Ctrl+C` en la ventana 2 y las dos líneas del `.env` a los valores que David anotó antes de PG1
(la que no estaba, se borra).

## Verificación final

Desde la raíz del repo, en Git Bash, con todas las fases hechas. Los números cuentan también el texto que este plan
dicta (docstrings, comentarios, nombres de tests). Medidos con `grep` sobre la copia final de la enmienda (`nZ`, la
del estado K con los dos ADR) y, donde se da "eran", sobre la copia limpia de `ac3cea6` (en esas rutas, igual que
`f08cae0`); el 20 es `git` y salió de `diff -rq` entre las dos copias (no tienen `.git`). Los patrones 1, 4, 5, 6, 7,
8, 9, 10, 11 y 12 son los de la verificación; el 21 y el 22, los de la enmienda E1.

```bash
# 1. Rutas del router de reservas → 4 (era 1): POST /, GET /mias, GET /, GET /por-estado
grep -rnE "@[a-z_]*router\.(get|post|put|patch|delete)\(" app/api/routers/reservation.py | wc -l
# 2. Decoradores de ruta en los routers → 27 (eran 23); en main.py, 1 (GET /); routers incluidos → 4, como antes
grep -rnE "@[a-z_]*router\.(get|post|put|patch|delete)\(" app/api/routers | wc -l; grep -cE "^@app\.(get|post|put|patch|delete)\(" app/main.py; grep -c "include_router" app/main.py
# 3. El inventario conoce las tres rutas GET de reservas → 3 (eran 0)
grep -c 'ProtectedRoute("GET", "/reservas' tests/test_route_guards.py
# 4. Líneas del inventario con /reservas, disponibilidad o metricas → 8 (eran 2)
grep -nE "\"/reservas|disponibilidad|metricas" tests/test_route_guards.py | wc -l
# 5. La consulta de disponibilidad en app/api → 1 línea (era 0, exit 1)
grep -rniE "disponibilidad|/availability" app/api --include=*.py | wc -l
# 6. Métodos, con __init__: repositorio 12 (eran 7), servicio 7 (eran 3)
grep -cE "^    (async )?def " app/repositories/reservation_repository.py app/services/reservation_service.py
# 7. limit/offset en api, repositories y services → 41 líneas (eran 15)
grep -rnE "\b(limit|offset)\b" app/api app/repositories app/services --include=*.py | grep -v "limit(1)" | wc -l
# 8. Agregados: group_by, func.sum, metric → 0, como antes; count(*) FILTER → 4 (eran 0)
grep -rniE "group_by|func\.sum|metric|m[eé]trica" app --include=*.py | wc -l; grep -rn "func.count().filter(" app --include=*.py | wc -l
# 9. Índices de reservations en el modelo y las migraciones → 5, como antes (P3: ninguno nuevo)
grep -nE "Index\(|create_index" app/models/reservation.py alembic/versions/*reservation*.py | wc -l
# 10. R4: ReservationStatus.pending fuera del repositorio → 1, como antes (reservation_service.py, el alta)
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v app/repositories/reservation_repository.py | wc -l
# 11. Quién compara la columna status → 10 líneas (eran 5), y fuera del repositorio → 0
grep -rnE "Reservation\.status|status\.in_" app --include=*.py | wc -l; grep -rnE "Reservation\.status|status\.in_" app --include=*.py | grep -v app/repositories/reservation_repository.py | wc -l
# 12. Cédula y nunca id en los DTO: cedula|user_id|created_at → 16 líneas (eran 8); user_id en los schemas de reservas → 0
grep -nE "cedula|user_id|created_at" app/schemas/reservation.py app/schemas/service.py | wc -l; grep -c "user_id" app/schemas/reservation.py
# 13. B1: quién vence → 2, como antes (la definición y la llamada del alta); confirmaciones del servicio → 1, como antes
grep -rn "expire_overdue" app --include=*.py | wc -l; grep -c "unit_of_work.commit()" app/services/reservation_service.py
# 14. B3: el servicio de reservas no busca en la papelera → 0, como antes
grep -c "include_deleted" app/services/reservation_service.py
# 15. Modelos de parámetros de consulta en los routers → 4 (eran 0)
grep -rn "Query()\]" app/api --include=*.py | wc -l
# 16. Relojes: datetime.now en app/ → 9, como antes; migraciones → 13, como antes
grep -rn "datetime.now" app --include=*.py | wc -l; ls alembic/versions/*.py | wc -l
# 17. B16: quién usa la fábrica común → conftest.py y los cuatro módulos nuevos (5 archivos)
grep -rl "persist_reservation" tests | wc -l
# 18. ADR-0031 → 1 (era 0); ningún <fecha> sin sustituir → 0 y 0 (en las copias medidas, 1 y 1: la fecha la pone la fase A)
ls docs/adr/0031-* | wc -l; grep -c "<fecha>" docs/adr/0031-*.md docs/adr/0002-*.md
# 19. Los README → 6 y 6 (eran 2 y 2)
grep -c "/reservas/\|disponibilidad" README.md README.es.md
# 20. Alcance → 19 archivos: app 8, tests 7, docs/adr 2, README 2 (medido con diff -rq entre la copia limpia y la final)
git diff --name-only f08cae0..HEAD -- app tests alembic docs/adr README.md README.es.md conftest.py .env.example | wc -l
# 21. E1: la relación con el paquete → 1 (era 0); su carga en los dos listados → 2 (era 0); service_name en el schema → 2, el campo y su docstring (era 0)
grep -c "service: Mapped\[TouristService\] = relationship()" app/models/reservation.py; grep -c "selectinload(Reservation.service)" app/repositories/reservation_repository.py; grep -c "service_name" app/schemas/reservation.py
# 22. E1: el nombre no se copia: service_name en el modelo y las migraciones → 0; ningún ejemplo de los README con un filtro vacío → 0 y 0
grep -rn "service_name" app/models alembic | wc -l; grep -cE '=&|=`' README.md README.es.md
# 23. Compuerta → exit 0; 1234 passed; cobertura ≥ 99,02 % (medido 99,13 %); 95 files; mypy 0 en 90; 4 kept
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

- **R1 — Las reservas vivas de un turista que borra su cuenta** (adenda, "Fuera de este ítem"; David, 13 dic, 12:16:
  borrarla obliga a liberar el cupo). Hoy `DELETE /usuarios/{cedula}` no mira las reservas: una `pending` pagable o
  una `confirmed` siguen ocupando su fecha, y con B8 el admin las ve con `tourist_deleted_at`. Fila sugerida para
  `docs/backlog.md`, con el siguiente número libre al 13 dic; la columna "Decisión" la escribe David:

  ```
  | BE-85 | Decisión de David (13 dic, 12:16; bitácora `2026-12-13`; residual R1 del plan de BE-17) | **Borrar la cuenta de un turista no libera sus reservas vivas** | Media | (la decide David) | **Qué es:** `delete_user_account` pone `deleted_at` sin mirar las reservas; una `pending` pagable o una `confirmed` siguen ocupando su fecha (ADR-0028, punto 7), y la regla de una sin pagar por turista sigue contando la suya. **Qué decidir:** si borrar se rechaza mientras haya vivas (409, ADR-0029), si las cancela (con BE-72) o si deja que venzan; quién figura como autor; qué ve el admin en `GET /reservas/` (hoy, `tourist_deleted_at`). |
  ```
- **R2 — AGENTS.md §3** (la viñeta la commitea David después de la última auditoría, como en BE-70). Sugerencia: una
  viñeta nueva, "**Consultas de reservas (ADR-0031):** ninguna consulta de reservas escribe; muestran, filtran y
  cuentan el estado real (una `pending` cuyo plazo terminó es `expired`), que decide el repositorio con
  `_holds_its_date`; el calendario público solo da fechas; cada reserva se muestra con la cédula de su turista, nunca
  con su id; la forma de una consulta (rangos, grupos, estados, página) es del DTO de parámetros, 422."
- **R3 — Cierre del ítem** (CONTEXT, PLAN §2b, backlog: BE-17 y BE-18 "Hecho (PR #N, fases I y J de BE-17)"): los
  escribe la sesión de cierre. Tres correcciones documentales que la verificación encontró: CONTEXT §4 dice que no
  existe paginación (`docs/CONTEXT.md:241`) y `GET /auditoria/` paginaba ya; la fila BE-17 cita
  `app/schemas/user.py:158` y `:163`, que son `:157` y `:162`; y la verificación contaba 23 decoradores de ruta en
  `app/` cuando eran 24 (la adenda lo corrige); después de este plan son 28.
- **R4 — El índice sobre `user_id`** (P3: en E1 David eligió no crear ninguno en este ítem y dejar esta fila,
  sabiendo que está medido solo en SQLite): sugerencia de fila en `B-FUTURO`, "Índices de lectura
  de reservas (`user_id`, y `created_at` si BE-18 se consulta por períodos largos), cuando el volumen lo pida",
  con la medición de P3 y el `EXPLAIN` de PostgreSQL de David como punto de partida.
- **R5 — `limit` y `offset` no están en `field_dict`** (`app/main.py`), tampoco para `GET /auditoria/`, así que un
  422 de página nombra el campo en inglés. No se añaden aquí: cambiaría el texto de una ruta que este ítem no toca.
  Sugerencia: nota en la fila P2 del backlog (códigos estables), que es quien unifica esos textos.
- **R6 — Los avisos de la suite pasan de 45 a 60:** el `StarletteDeprecationWarning` de
  `HTTP_422_UNPROCESSABLE_ENTITY` de los 15 casos 422 nuevos; ya es `(backlog S5)`.
- **R7 — El cliente** `(backlog FE-13)`: el calendario (`[]` → "PRÓXIMAMENTE", A7; pedir meses enteros), que dice qué
  días están libres y no por qué uno está cerrado: un día dentro de una franja que no sale como libre está reservado,
  no cumple la antelación o cae fuera del horizonte, y el cliente lo distingue cruzando la respuesta con las franjas
  que ya recibe en `GET /servicios/` (E1, punto 7); los cuatro grupos del turista con `upcoming` por defecto; los
  cinco filtros del admin y `tourist_deleted_at`, y que un filtro que no se usa no se envía (vacío responde 422, y
  `cedula` vacía responde `[]`, no todas; hallazgo 5 del contraste, S7); el nombre del paquete en cada fila de los
  dos listados (`service_name`, el actual: renombrar un paquete cambia el de sus reservas pasadas; E1); las cuatro
  cuentas de BE-18; y que las horas de las respuestas vienen en UTC. Sugerencia: nota en FE-13.
- **R8 — Las cinco copias locales de `_package`/`_seed`/`_reservation`** siguen en sus archivos (B16). Migrarlas a
  las fábricas de `tests/conftest.py` es una limpieza aparte. Sugerencia: nota en la fila que retome esos módulos
  (BE-71 o BE-72).
- **R9 — Un id de paquete inactivo se distingue de uno que no existe** en el calendario público (200 `[]` frente a
  404), como ya pasa en `POST /reservas/` (409 frente a 404). Lo recoge ADR-0031, Consecuencias; David lo aceptó al
  elegir P5 (a) (E1).

## Referencias

- FastAPI · 0.135.1 · modelos de parámetros de consulta (`Annotated[Modelo, Query()]`), con `model_validator` y
  alias · https://fastapi.tiangolo.com/tutorial/query-param-models/ · medido en `probe_query_model.py` y
  `probe_alias.py` ("Qué medí", filas S1 y S2).
- Pydantic · 2.12.5 · `model_validator(mode="after")`, `Field(alias=…)`, `AliasPath` con `from_attributes`,
  `model_copy(update=…)` · https://docs.pydantic.dev/2.12/concepts/validators/ ·
  https://docs.pydantic.dev/2.12/concepts/alias/ · https://docs.pydantic.dev/2.12/concepts/models/
- SQLAlchemy · 2.0.48 · `FunctionElement.filter()` (`count(*) FILTER (WHERE …)`), `not_`, una `select` de entidad y
  expresión con `selectinload`, `Select.limit/offset` · https://docs.sqlalchemy.org/en/20/core/functions.html ·
  https://docs.sqlalchemy.org/en/20/orm/queryguide/select.html · medido en `probe_sqla.py` (fila S3): el booleano
  vuelve como `bool`, las horas de SQLite vuelven sin zona, y `FILTER` compila igual en los dos dialectos.
- SQLAlchemy · 2.0.48 · `relationship()` de muchos a uno sin `back_populates` (`Reservation.service`, E1) y dos
  `selectinload` en una misma `select` · https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html#many-to-one ·
  https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html#selectin-eager-loading · medido en la suite de
  la enmienda: los tests de E y G leen el paquete con la sesión vaciada; ME8 y MG8 quitan la carga y mueren.
- SQLite · 3.50.4 · `FILTER` en agregados (desde 3.30) y `EXPLAIN QUERY PLAN` ·
  https://www.sqlite.org/lang_aggfunc.html · https://www.sqlite.org/eqp.html
- PostgreSQL · 16 · `count(*) FILTER (WHERE …)` y `AT TIME ZONE` (pasos de David, sin medir aquí) ·
  https://www.postgresql.org/docs/16/sql-expressions.html#SYNTAX-AGGREGATES
- **Context7 no conectó** (`CONNECT_TIMEOUT`, el 13 y el 14 dic): los enlaces son de memoria, no se abrieron; el
  comportamiento que el plan usa se midió en las sondas y en la suite, sobre las copias.
- Las fuentes de producto que leyó la sesión Mentor para B9 y B11 (adenda, "Fuentes leídas…") no se releyeron: el plan
  no las cita.

## Anexos — parches exactos de cada fase

Generados con `git diff --no-index` entre las copias de dos fases seguidas (rutas relativas a la raíz del repo) y
comprobados con `git apply`, en orden, sobre una copia limpia de `ac3cea6` (los de la enmienda E1; los de la primera
versión, sobre `f08cae0`; "Qué medí"). El texto de ADR-0031 y
la línea de estado de ADR-0002 van dentro del Anexo A, con `<fecha>` por sustituir al ejecutar la fase.

### Anexo A — fase A (ADR-0031 y la línea de estado de ADR-0002)

~~~~diff
diff --git a/docs/adr/0002-modelo-de-reservas.md b/docs/adr/0002-modelo-de-reservas.md
index 82ec35e..e69fe8c 100644
--- a/docs/adr/0002-modelo-de-reservas.md
+++ b/docs/adr/0002-modelo-de-reservas.md
@@ -1,8 +1,8 @@
 # ADR-0002 — Modelo de reservas del MVP: un paquete, una fecha, una reserva
 
 - **Estado:** aceptado (David, oct 23, validado verbalmente con la gerencia de ASOPRADO el 23 oct 2026). **Superado
-  parcialmente por ADR-0028** (11 dic 2026): una reserva la hace una cuenta de turista, no cualquier usuario; el resto
-  sigue vigente.
+  parcialmente por ADR-0028** (11 dic 2026): una reserva la hace una cuenta de turista, no cualquier usuario. **Y por
+  ADR-0031** (<fecha>): calcular la disponibilidad no vence ninguna reserva. El resto sigue vigente.
 - **Ubicación en el repo:** `docs/adr/0002-modelo-de-reservas.md`
 
 ## Decisión (resumen)
diff --git a/docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md b/docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md
new file mode 100644
index 0000000..491dc6e
--- /dev/null
+++ b/docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md
@@ -0,0 +1,119 @@
+# ADR-0031 — Las consultas de reservas solo leen y muestran el estado real
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-17)
+- **Propuesta:** Claude, `plan-redactor` (13 dic 2026; enmendada el 14 dic), sobre las decisiones de David en las
+  filas BE-17 y BE-18 del backlog (30 nov a 12 dic), en la adenda de la verificación (13 dic, de las 11:36 a las
+  13:41), en las propuestas P1 a P9 del plan y en su enmienda E1 (14 dic)
+- **Ubicación en el repo:** `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md`
+- **Supersede parcialmente:** ADR-0002, en "y al calcular disponibilidad" (su "Máquina de estados"): calcular la
+  disponibilidad no vence ninguna reserva. Sigue vigente el resto de ADR-0002, incluida la expiración perezosa antes
+  de crear una reserva, que ADR-0028 (punto 8) cumple y amplía.
+- **Origen:** backlog BE-17 y BE-18 (fila hija, fases I y J de este ítem); `docs/deuda/BE-17/verificacion.md`
+  (adenda: A1 a A8, B1 a B16; propuestas C1 a C4, C7 a C9 y C12); `docs/deuda/BE-17/plan.md` (P1 a P9 y la
+  enmienda E1). Relación: ADR-0002 (el endpoint de disponibilidad y sus condiciones), ADR-0009 (punto 3: invertir un
+  punto es un ADR nuevo), ADR-0012 (un guard por regla de solo rol), ADR-0024 (el router arma la respuesta),
+  ADR-0027 (hoy en Colombia, el horizonte de 365 días y el 422 de la forma), ADR-0028 (punto 7: la reserva viva;
+  punto 13: la cédula y nunca el id; punto 15: dejó fuera la disponibilidad y el historial), ADR-0029 (los códigos).
+
+## Contexto
+
+ADR-0002 manda vencer las `pending` caducadas "antes de crear una reserva y al calcular disponibilidad, en la misma
+transacción". ADR-0028 hizo que cada creación venza todas las de la plataforma (punto 8) y que todo lector decida
+por la hora y no por la columna `status` (punto 7), y dejó fuera de su alcance la consulta de disponibilidad y el
+historial (punto 15). BE-17 construye esos lectores: el calendario público de un paquete, las reservas de un turista,
+el listado del admin y, con BE-18, el conteo por estado. Si el calendario venciera, una petición anónima escribiría en
+la base y dejaría filas de auditoría con autor `system`. David decidió el 13 dic que la consulta solo lee (B1); como
+eso invierte una frase de ADR-0002, no cabe en un addendum (ADR-0009, punto 3).
+
+## Decisión
+
+1. **Ninguna consulta de reservas escribe** (B1). El calendario, los dos listados y el conteo no vencen nada, no
+   confirman nada y no dejan fila de auditoría. Una `pending` cuyo plazo terminó se lee como vencida (ADR-0028, punto
+   7) hasta que una creación la marque (ADR-0028, punto 8) o lo haga la tarea programada de `(backlog BE-82)`.
+2. **El estado que se muestra, se filtra y se cuenta es el real.** Una `pending` cuyo `expires_at` no es posterior a
+   ahora es `expired`, la haya marcado alguien o no; la decide el repositorio de reservas con la misma condición que
+   `_holds_its_date`, y es la que llevan las respuestas (A8, B2).
+3. **El calendario es público y solo da fechas:** `GET /servicios/{id}/disponibilidad?date_from=&date_to=`, sin
+   iniciar sesión, responde la lista de los días del rango en que el paquete se puede reservar: los que van de hoy más
+   su antelación a hoy más 365 días (hoy en Colombia), que ofrece su modo y sus franjas, y que ninguna reserva viva
+   ocupa. Ninguna reserva ni ninguna cédula sale en la respuesta (rincón 6).
+   - Los dos extremos del rango (`date_from` y `date_to`) son obligatorios e incluidos: sin uno de ellos, la ruta
+     responde 422. En eso el calendario difiere del listado del admin (punto 5), que acepta un solo extremo (B15).
+   - Un día fuera de lo reservable se omite, no se rechaza; un rango entero fuera de lo reservable responde `[]`
+     (B7). Un paquete activo sin días libres responde `[]` (B4), y también uno inactivo o mal formado (P5).
+   - Un paquete en la papelera responde 404, con el código y el cuerpo de un id que no es de ningún paquete
+     (ADR-0029, punto 3; B3).
+   - El rango no tiene tope (P6): el cálculo recorre solo los días reservables, así que un rango de años cuesta lo
+     mismo que el horizonte.
+4. **Un turista lee solo sus reservas** (A1): `GET /reservas/mias?group=`, con el guard de turista. Cuatro grupos, y
+   cada reserva en uno solo (B11): `upcoming`, las vivas cuyo día es hoy o posterior; `past`, las vivas de ayer o
+   antes; `cancelled`, las canceladas; `expired`, las que vencieron sin pagar. Sin `group`, `upcoming` (P8). Las
+   próximas, de la más cercana a la más lejana; las demás, de la más reciente a la más antigua; el id desempata.
+5. **Un admin o un superadmin lista las reservas de la plataforma** (B9): `GET /reservas/`, con el guard de admin.
+   Cinco filtros opcionales que se combinan: `cedula` (también la de una cuenta en la papelera, B8), `service_id`,
+   `status` (los cuatro estados reales y `live`, B14), el rango del día del servicio (`date_from`, `date_to`) y el
+   del día de creación (`created_from`, `created_to`), en el que un día es un día de Colombia (B15). Un filtro que no
+   encuentra nada responde `[]` (B12). De la más nueva a la más antigua, por id. Cada reserva lleva la cédula de su
+   turista y `tourist_deleted_at`, que dice si esa cuenta está en la papelera (B13); nunca el id de la cuenta (B6).
+6. **Los dos listados llevan el nombre del paquete** (E1; David, 14 dic). Cada reserva de `GET /reservas/mias` y de
+   `GET /reservas/` lleva, además de `service_id`, `service_name`: el nombre actual del paquete, leído por la
+   relación de la reserva con su paquete, como la cédula se lee de su turista; no es una copia hecha al reservar, y
+   no hay columna ni migración. Sale también de un paquete inactivo o en la papelera. Solo el nombre: la fila no
+   dice en qué estado está el paquete ni lleva otro dato suyo. Por qué: A4 dice cómo se pinta el identificador del
+   paquete (`paq_001` a partir del id), no que una reserva se muestre sin el nombre de lo reservado; y si el paquete
+   se desactivó o se borró, el turista no tiene de dónde leer su nombre, porque el catálogo solo lista los activos y
+   `GET /servicios/{id}` no existe. Qué reservas vivas quedan en un paquete desactivado o borrado es de
+   `(backlog BE-71)`.
+7. **Reservas por estado** (BE-18): `GET /reservas/por-estado`, con el guard de admin, responde las cuatro cuentas
+   (`pending`, `confirmed`, `cancelled`, `expired`), cero incluido, con el estado real, y un período opcional de días
+   de creación en Colombia (P7). Los ingresos y la proporción de pagadas son `(backlog BE-75)`.
+8. **Paginación:** `limit` (20 por defecto, de 1 a 100) y `offset`, como `GET /auditoria/`, sobre un orden total
+   (P4).
+9. **La forma de una consulta es del DTO.** Los parámetros de cada ruta viven en un modelo de Pydantic que FastAPI
+   lee de la cadena de consulta; un rango que termina antes de empezar, un valor desconocido de `group` o de `status`
+   y un `limit` fuera de sus límites son 422, como ADR-0027 (punto 6) trata la forma de una franja (B7, B15).
+10. **Ninguna respuesta de estas rutas cambia `POST /reservas/`** (P2): sus claves siguen siendo las de ADR-0028,
+    punto 13. Las listas llevan además `created_at` (B5) y `service_name` (punto 6) en sus propios DTO de salida.
+11. **Sin índices nuevos en este ítem** (P3): las consultas se resuelven con la tabla y los dos índices parciales que
+    ya existen; el índice sobre `user_id` que BE-19 dejó para este ítem espera a que el volumen lo pida.
+
+## Consecuencias
+
+- **Contrato nuevo, aditivo:** cuatro rutas `GET`; ninguna respuesta existente cambia. Los nombres de las rutas van
+  en español, como sus vecinas, y los de sus parámetros y valores en inglés, como todos los parámetros y campos que
+  ya existen (P8).
+- La columna `status` puede decir `pending` de una reserva que las respuestas muestran `expired`. Quien consulte la
+  tabla a mano decide con ADR-0028, punto 7.
+- Lo que la suite sobre SQLite no ve (la comparación de horas en SQL del estado real, los límites del día de creación
+  y `count(*) FILTER`) lo prueba David contra PostgreSQL antes del PR (BE-31).
+- Un id que existe y uno que no se distinguen en el calendario por 200 frente a 404, también en un paquete inactivo;
+  la papelera responde como un id que no existe.
+- El cliente (`(backlog FE-13)`) pide meses enteros sin conocer el "hoy" del servidor, y muestra "PRÓXIMAMENTE"
+  cuando el calendario responde `[]` (A7).
+- El nombre que muestran las reservas es el actual: si un admin renombra un paquete, todas sus reservas, también las
+  pasadas, muestran el nombre nuevo (punto 6).
+
+## Alternativas consideradas
+
+1. **Vencer al calcular disponibilidad** (ADR-0002 al pie de la letra). No elegida por David (B1): un `GET` anónimo
+   escribiría en la base y dejaría filas de `system`, y la lectura por la hora ya da el mismo calendario.
+2. **Un addendum a ADR-0002 o a ADR-0028.** No cabe: invertir un punto de ADR-0002 y ampliar ADR-0028 a lo que su
+   punto 15 dejó fuera son ADR nuevos (ADR-0009, punto 3).
+3. **Rechazar con 409 el calendario de un paquete inactivo, o con 404** (P5). Medidas: cambian solo esa respuesta;
+   no elegidas porque el calendario responde qué días se pueden reservar y la respuesta verdadera es "ninguno".
+4. **Un tope al rango del calendario** (P6), como el de 366 franjas de ADR-0027. Medido; no elegido porque el
+   cálculo ya está acotado por el horizonte.
+5. **`created_at` en la respuesta de `POST /reservas/`** (P2). Medida: caen cinco tests que comparan la respuesta
+   exacta del alta, cuyas claves David aceptó el 11 dic.
+6. **Un índice sobre `user_id`** (P3). Medido en SQLite con 100 000 reservas: la página del turista baja de unos
+   9 ms a menos de 1 ms. No elegido para el MVP: pide migración y la tabla es pequeña.
+7. **Los listados sin el nombre del paquete (solo `service_id`), con el nombre copiado al reservar o con el estado
+   del paquete** (E1). No elegidas por David: sin el nombre, el turista no sabe qué reservó cuando el paquete ya no
+   está en el catálogo; la copia pediría una columna y una migración y no es lo que David pidió; y el estado del
+   paquete en la fila es de `(backlog BE-71)`.
+
+## Evidencia
+
+- Medido en copias del repositorio (plan de BE-17, "Qué medí y qué no"): la suite con los casos de este ADR, los
+  mutantes de cada regla, las alternativas de código de P2 a P8 y las sondas de FastAPI, Pydantic y SQLAlchemy.
+- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
~~~~

### Anexo B — fase B (reglas puras)

~~~~diff
diff --git a/app/services/availability_rules.py b/app/services/availability_rules.py
index 2fc84b5..5535ce9 100644
--- a/app/services/availability_rules.py
+++ b/app/services/availability_rules.py
@@ -6,7 +6,7 @@ UTC-5 as in scripts/check_docs.py: the country has no daylight saving time, and
 needs no time zone database, which Windows lacks without the tzdata package.
 """
 
-from collections.abc import Sequence
+from collections.abc import Collection, Sequence
 from datetime import UTC, date, datetime, timedelta, timezone
 
 from app.core.exceptions import BusinessRuleViolationError
@@ -117,16 +117,64 @@ def check_reservation_day(day: date, today: date, min_lead_days: int) -> None:
         BusinessRuleViolationError: If the day comes before today plus min_lead_days, or after
             today plus OFFER_HORIZON_DAYS.
     """
-    if day < today + timedelta(days=min_lead_days):
+    first_day, last_day = bookable_span(today, min_lead_days)
+    if day < first_day:
         raise BusinessRuleViolationError(
             detail="La fecha de la reserva no cumple la antelación mínima del paquete."
         )
-    if day > today + timedelta(days=OFFER_HORIZON_DAYS):
+    if day > last_day:
         raise BusinessRuleViolationError(
             detail=f"La fecha de la reserva no puede estar a más de {OFFER_HORIZON_DAYS} días."
         )
 
 
+def bookable_span(today: date, min_lead_days: int) -> Span:
+    """Returns the days a package may be booked today: from its lead time to the horizon.
+
+    It is the one definition of those bounds: check_reservation_day judges a booking with it
+    and the availability query (BE-17) answers within it, so both say the same of every day.
+
+    Args:
+        today: Today's date in Colombia.
+        min_lead_days: The package's minimum lead time, in days; at least 1.
+
+    Returns:
+        The first and the last day that may be booked, both included; the first comes after
+        the last when the lead time passes the horizon.
+    """
+    return today + timedelta(days=min_lead_days), today + timedelta(days=OFFER_HORIZON_DAYS)
+
+
+def open_days(
+    mode: AvailabilityMode,
+    windows: Sequence[Span],
+    requested: Span,
+    bookable: Span,
+    held: Collection[date],
+) -> list[date]:
+    """Returns the days of a range a package may be booked on, by date (BE-17, ADR-0002).
+
+    A day is open when it lies in the requested range and in the bookable span, the package
+    offers it (offers_day) and no live reservation holds it. A day outside the bookable span
+    is left out, not refused: a client asks for whole months without knowing today. Only the
+    days of both spans are walked, so a range of years costs no more than the horizon.
+
+    Args:
+        mode: The package's mode.
+        windows: The package's windows.
+        requested: The range asked for, both ends included.
+        bookable: The days that may be booked today (bookable_span).
+        held: The days a live reservation of the package holds.
+
+    Returns:
+        The open days, from the first to the last; empty when there is none.
+    """
+    first_day = max(requested[0], bookable[0])
+    last_day = min(requested[1], bookable[1])
+    days = (first_day + timedelta(days=n) for n in range((last_day - first_day).days + 1))
+    return [day for day in days if offers_day(mode, windows, day) and day not in held]
+
+
 def _merged(spans: Sequence[Span]) -> list[Span]:
     """Joins the spans that overlap or touch, so every covered day lies in exactly one block.
 
diff --git a/tests/test_availability_rules.py b/tests/test_availability_rules.py
index 8929249..62b17df 100644
--- a/tests/test_availability_rules.py
+++ b/tests/test_availability_rules.py
@@ -1,4 +1,4 @@
-"""Unit tests of the availability rules of a package (ADR-0027, BE-73; ADR-0028, BE-70).
+"""Unit tests of the availability rules of a package (ADR-0027, BE-73; ADR-0028, BE-70; BE-17).
 
 Pure functions over spans of dates: no database and no request. Today is 15 Dec 2026, the day
 of the table David decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
@@ -13,10 +13,12 @@ from app.models.service import AvailabilityMode
 from app.services import availability_rules
 from app.services.availability_rules import (
     Span,
+    bookable_span,
     check_availability,
     check_reservation_day,
     colombia_today,
     offers_day,
+    open_days,
 )
 
 TODAY = date(2026, 12, 15)
@@ -192,3 +194,98 @@ def test_the_lead_time_is_the_package_own() -> None:
     with pytest.raises(BusinessRuleViolationError):
         check_reservation_day(date(2026, 12, 17), TODAY, 3)
     check_reservation_day(date(2026, 12, 18), TODAY, 3)
+
+
+@pytest.mark.parametrize(
+    ("min_lead_days", "expected"),
+    [
+        pytest.param(1, (date(2026, 12, 16), HORIZON), id="a-day-of-lead-time"),
+        pytest.param(3, (date(2026, 12, 18), HORIZON), id="three-days-of-lead-time"),
+    ],
+)
+def test_the_bookable_span_runs_from_the_lead_time_to_the_horizon(
+    min_lead_days: int, expected: Span
+) -> None:
+    """Happy path and edge: the span check_reservation_day judges by, and the calendar uses."""
+    assert bookable_span(TODAY, min_lead_days) == expected
+
+
+BOOKABLE: Span = (date(2026, 12, 16), HORIZON)
+
+
+def _days(first: date, last: date) -> list[date]:
+    """Every day from first to last, both included."""
+    return [first + timedelta(days=n) for n in range((last - first).days + 1)]
+
+
+@pytest.mark.parametrize(
+    ("requested", "expected"),
+    [
+        pytest.param(
+            (date(2026, 12, 14), date(2026, 12, 20)),
+            _days(date(2026, 12, 16), date(2026, 12, 20)),
+            id="from-yesterday-leaves-out-yesterday-and-today",
+        ),
+        pytest.param(
+            (HORIZON - timedelta(days=1), HORIZON + timedelta(days=5)),
+            [HORIZON - timedelta(days=1), HORIZON],
+            id="past-the-horizon-is-left-out",
+        ),
+        pytest.param((date(2026, 11, 1), date(2026, 11, 30)), [], id="a-month-in-the-past"),
+        pytest.param((date(2028, 1, 1), date(2028, 1, 31)), [], id="a-month-past-the-horizon"),
+        pytest.param((TODAY, TODAY), [], id="only-today"),
+        pytest.param(
+            (date(2026, 12, 16), date(2026, 12, 16)), [date(2026, 12, 16)], id="only-tomorrow"
+        ),
+        pytest.param(
+            (date(2020, 1, 1), date(2035, 12, 31)), _days(*BOOKABLE), id="years-give-the-span"
+        ),
+    ],
+)
+def test_open_days_are_the_bookable_days_of_the_range(
+    requested: Span, expected: list[date]
+) -> None:
+    """Happy path and edges: a day out of the bookable span is left out, never refused (B7)."""
+    assert open_days(ALWAYS, [], requested, BOOKABLE, set()) == expected
+
+
+def test_open_days_follow_the_windows_and_leave_out_the_held_ones() -> None:
+    """Happy path: in date_ranges only the days of its windows; a held day is not open."""
+    held = {date(2027, 1, 6), date(2027, 1, 20)}
+
+    days = open_days(
+        DATE_RANGES,
+        [LATE_DECEMBER, JANUARY],
+        (date(2026, 12, 30), date(2027, 1, 31)),
+        BOOKABLE,
+        held,
+    )
+
+    assert days == [
+        date(2026, 12, 30),
+        date(2026, 12, 31),
+        date(2027, 1, 5),
+        date(2027, 1, 7),
+        date(2027, 1, 8),
+        date(2027, 1, 9),
+        date(2027, 1, 10),
+    ]
+
+
+@pytest.mark.parametrize(
+    ("mode", "windows"),
+    [
+        pytest.param(ALWAYS, [JANUARY], id="always-with-windows"),
+        pytest.param(DATE_RANGES, [], id="date-ranges-without-windows"),
+    ],
+)
+def test_a_malformed_package_has_no_open_day(mode: AvailabilityMode, windows: list[Span]) -> None:
+    """Unhappy path: a package only SQL leaves malformed offers no day (ADR-0027)."""
+    assert open_days(mode, windows, JANUARY, BOOKABLE, set()) == []
+
+
+def test_a_lead_time_past_the_horizon_leaves_no_open_day() -> None:
+    """Edge case: the first bookable day comes after the last, so nothing is open."""
+    bookable = bookable_span(TODAY, 400)
+
+    assert open_days(ALWAYS, [], (TODAY, date(2028, 12, 31)), bookable, set()) == []
~~~~

### Anexo C — fase C (el calendario en el servicio)

~~~~diff
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
index e0bd775..60ca303 100644
--- a/app/repositories/reservation_repository.py
+++ b/app/repositories/reservation_repository.py
@@ -155,3 +155,26 @@ class ReservationRepository:
             .order_by(Reservation.reservation_date, Reservation.id)
         )
         return list((await self.db.execute(stmt)).scalars().all())
+
+    async def held_days(
+        self, service_id: int, first_day: date, last_day: date, now: datetime
+    ) -> set[date]:
+        """Returns the days, from first_day to last_day, a live reservation holds a package on.
+
+        Only dates: the public calendar reads it, so no tourist is loaded (BE-17).
+
+        Args:
+            service_id: The package's id.
+            first_day: The first day to look at.
+            last_day: The last day to look at.
+            now: The current instant, in UTC.
+
+        Returns:
+            The held days.
+        """
+        stmt = select(Reservation.reservation_date).where(
+            Reservation.service_id == service_id,
+            Reservation.reservation_date.between(first_day, last_day),
+            _holds_its_date(now),
+        )
+        return set((await self.db.execute(stmt)).scalars().all())
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
index 925a708..885a43f 100644
--- a/app/services/reservation_service.py
+++ b/app/services/reservation_service.py
@@ -1,6 +1,6 @@
-"""Reservations: a tourist books a package on a date (BE-70; ADR-0028, ADR-0029, ADR-0030)."""
+"""Reservations: booked by a tourist (BE-70; ADR-0028 to ADR-0030) and read (BE-17; ADR-0031)."""
 
-from datetime import timedelta
+from datetime import date, timedelta
 from typing import Any
 
 from sqlalchemy.exc import IntegrityError
@@ -189,3 +189,40 @@ class ReservationService:
                 package.availability_mode, windows, reservation.reservation_date
             )
         ]
+
+    async def available_days(self, service_id: int, date_from: date, date_to: date) -> list[date]:
+        """Returns the days of a range on which a package may be booked; it reads and never writes.
+
+        The calendar of the public route (ADR-0031): a package in the recycle bin is not found,
+        as one that does not exist (ADR-0029, point 3); an inactive package has no open day; and
+        an active one opens the days of the range, from its lead time to the horizon in
+        Colombia, that it offers and no live reservation holds. A pending reservation whose
+        payment window ended holds nothing, marked expired or not (ADR-0028, point 7): this
+        query marks nothing, so it leaves no row changed and no audit row.
+
+        Args:
+            service_id: The package's id.
+            date_from: The first day asked for.
+            date_to: The last day asked for, not before date_from.
+
+        Returns:
+            The open days, by date; empty when there is none.
+
+        Raises:
+            NotFoundError: If no package has that id, or the package is in the recycle bin.
+        """
+        package = await self.service_repo.get_service_by_id(service_id)
+        if package is None:
+            raise NotFoundError(detail="Paquete no encontrado.")
+        if not package.is_available:
+            return []
+        bookable = availability_rules.bookable_span(
+            availability_rules.colombia_today(), package.min_lead_days
+        )
+        held = await self.reservation_repo.held_days(
+            package.id, bookable[0], bookable[1], availability_rules.utc_now()
+        )
+        windows = [(window.start_date, window.end_date) for window in package.availability_windows]
+        return availability_rules.open_days(
+            package.availability_mode, windows, (date_from, date_to), bookable, held
+        )
diff --git a/tests/conftest.py b/tests/conftest.py
index 3f9dea2..82e15d7 100644
--- a/tests/conftest.py
+++ b/tests/conftest.py
@@ -1,5 +1,6 @@
 import itertools
-from datetime import UTC, datetime, timedelta
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
 from typing import Any
 from unittest.mock import create_autospec, patch
 
@@ -17,7 +18,15 @@ from app.core.security import create_access_token
 from app.core.storage import AzureStorageClient
 from app.db.database import Base, get_db
 from app.main import app
+from app.models.reservation import Reservation, ReservationStatus
+from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
 from app.models.user import User, UserRole
+from app.repositories.audit_repository import AuditRepository
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.service_repository import ServiceRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.services.audit_service import AuditService
+from app.services.reservation_service import ReservationService
 
 DATABASE_URL_TEST = "sqlite+aiosqlite:///:memory:"
 
@@ -301,3 +310,108 @@ async def persist_user(db_session, make_user):
         return user
 
     return _persist
+
+
+# ==========================================
+# PACKAGE AND RESERVATION FACTORIES (BE-17)
+# Residual R10 of BE-70 and decision B16 of BE-17: BE-17 is the third module that seeds them,
+# so they live here. The five files that already had their own copy keep it.
+# ==========================================
+
+
+@pytest_asyncio.fixture
+async def persist_package(db_session):
+    """
+    Centralized factory that commits a tourist package through the ORM, bypassing every rule.
+
+    Returns:
+        Callable[..., TouristService]: Async factory producing a committed package; keyword
+        arguments set its name, mode, windows, state, recycle bin and lead time. By default an
+        active package in always, without windows, with the lead time the database gives (1 day)
+        and the same name as any other: a test that tells packages apart by name gives each one
+        its own.
+    """
+
+    async def _persist(
+        *,
+        name: str = "Ruta De Las Reservas Del Prado",
+        mode: AvailabilityMode = AvailabilityMode.always,
+        windows: list[tuple[date, date]] | None = None,
+        is_available: bool = True,
+        deleted_at: datetime | None = None,
+        min_lead_days: int | None = None,
+    ) -> TouristService:
+        package = TouristService(
+            name=name,
+            base_price=Decimal("50000.00"),
+            party_size=4,
+            availability_mode=mode,
+            is_available=is_available,
+            deleted_at=deleted_at,
+        )
+        if min_lead_days is not None:
+            package.min_lead_days = min_lead_days
+        package.availability_windows = [
+            ServiceAvailabilityWindow(start_date=start, end_date=end)
+            for start, end in windows or []
+        ]
+        db_session.add(package)
+        await db_session.commit()
+        return package
+
+    return _persist
+
+
+@pytest_asyncio.fixture
+async def persist_reservation(db_session):
+    """
+    Centralized factory that commits a reservation through the ORM, bypassing every rule.
+
+    Returns:
+        Callable[..., Reservation]: Async factory taking the package, the tourist, the day and
+        the end of the payment window; status defaults to pending, and created_at to the
+        database's clock unless given. The price and the party size are the package's.
+    """
+
+    async def _persist(
+        package: TouristService,
+        tourist: User,
+        *,
+        day: date,
+        expires_at: datetime,
+        status: ReservationStatus = ReservationStatus.pending,
+        created_at: datetime | None = None,
+    ) -> Reservation:
+        reservation = Reservation(
+            service_id=package.id,
+            user_id=tourist.id,
+            reservation_date=day,
+            status=status,
+            total_amount=package.base_price,
+            party_size_snapshot=package.party_size,
+            expires_at=expires_at,
+        )
+        if created_at is not None:
+            reservation.created_at = created_at
+        db_session.add(reservation)
+        await db_session.commit()
+        return reservation
+
+    return _persist
+
+
+@pytest.fixture
+def reservation_service(db_session) -> ReservationService:
+    """
+    The reservation service over the test's own session, as get_reservation_service builds it.
+
+    Returns:
+        ReservationService: The service with the suite's settings.
+    """
+    return ReservationService(
+        ReservationRepository(db_session),
+        ServiceRepository(db_session),
+        AuditService(AuditRepository(db_session)),
+        UnitOfWork(db_session),
+        get_settings(),
+    )
diff --git a/tests/test_reservation_availability.py b/tests/test_reservation_availability.py
new file mode 100644
index 0000000..f7b0942
--- /dev/null
+++ b/tests/test_reservation_availability.py
@@ -0,0 +1,203 @@
+"""Tests of the availability of a package by range (BE-17; ADR-0002, ADR-0028, ADR-0031).
+
+The calendar a client shows before booking. The rules' clock is fixed at 15 Dec 2026, noon in
+Bogotá, so the days that may be booked run from 16 Dec 2026 to 15 Dec 2027. The query reads and
+never writes: a pending reservation whose payment window ended frees its day and stays pending.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+
+import pytest
+from sqlalchemy import select
+
+from app.core.exceptions import NotFoundError
+from app.models.audit import AuditLog
+from app.models.reservation import ReservationStatus
+from app.models.service import AvailabilityMode
+from app.services import availability_rules
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+TOMORROW = date(2026, 12, 16)
+HORIZON = date(2027, 12, 15)  # today plus 365 days, written out so the number is pinned
+JANUARY = (date(2027, 1, 5), date(2027, 1, 10))
+PAYABLE = NOW + timedelta(minutes=10)
+PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
+CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the reservation service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+def _days(first: date, last: date) -> list[date]:
+    """Every day from first to last, both included."""
+    return [first + timedelta(days=n) for n in range((last - first).days + 1)]
+
+
+async def test_an_active_package_opens_every_bookable_day_of_the_range(
+    reservation_service, persist_package
+):
+    """Happy path: from yesterday to the 20th, today and yesterday are left out (B7)."""
+    package = await persist_package()
+
+    days = await reservation_service.available_days(
+        package.id, date(2026, 12, 14), date(2026, 12, 20)
+    )
+
+    assert days == _days(TOMORROW, date(2026, 12, 20))
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at", "held"),
+    [
+        pytest.param(PENDING, PAYABLE, True, id="payable-pending"),
+        pytest.param(CONFIRMED, NOW - timedelta(hours=1), True, id="confirmed"),
+        pytest.param(PENDING, NOW, False, id="pending-ended-now"),
+        pytest.param(EXPIRED, NOW - timedelta(hours=1), False, id="expired"),
+        pytest.param(CANCELLED, PAYABLE, False, id="cancelled"),
+    ],
+)
+async def test_only_a_live_reservation_holds_its_day(
+    reservation_service,
+    persist_package,
+    persist_reservation,
+    persist_user,
+    status: ReservationStatus,
+    expires_at: datetime,
+    held: bool,
+):
+    """Happy path and edges: live is confirmed, or pending within its window (ADR-0028, 7)."""
+    package = await persist_package()
+    await persist_reservation(
+        package, await persist_user(), day=date(2027, 1, 6), status=status, expires_at=expires_at
+    )
+
+    days = await reservation_service.available_days(package.id, *JANUARY)
+
+    assert days == [day for day in _days(*JANUARY) if not (held and day == date(2027, 1, 6))]
+
+
+async def test_the_query_marks_nothing_and_audits_nothing(
+    reservation_service, persist_package, persist_reservation, persist_user, db_session
+):
+    """Edge case (B1): an ended pending reservation frees its day and is left pending."""
+    package = await persist_package()
+    ended = await persist_reservation(
+        package, await persist_user(), day=date(2027, 1, 6), expires_at=NOW - timedelta(hours=1)
+    )
+
+    days = await reservation_service.available_days(package.id, *JANUARY)
+    await db_session.rollback()
+
+    assert date(2027, 1, 6) in days
+    await db_session.refresh(ended)
+    assert ended.status is PENDING
+    assert (await db_session.execute(select(AuditLog))).scalars().all() == []
+
+
+async def test_a_reservation_of_another_package_holds_nothing_here(
+    reservation_service, persist_package, persist_reservation, persist_user
+):
+    """Unhappy path for the holder: the day is held per package (ADR-0002)."""
+    package, other = await persist_package(), await persist_package()
+    await persist_reservation(other, await persist_user(), day=date(2027, 1, 6), expires_at=PAYABLE)
+
+    days = await reservation_service.available_days(package.id, *JANUARY)
+
+    assert days == _days(*JANUARY)
+
+
+async def test_a_package_in_date_ranges_opens_only_the_days_of_its_windows(
+    reservation_service, persist_package
+):
+    """Happy path: the window's two ends count, the days around it do not."""
+    package = await persist_package(mode=AvailabilityMode.date_ranges, windows=[JANUARY])
+
+    days = await reservation_service.available_days(package.id, date(2027, 1, 1), date(2027, 1, 31))
+
+    assert days == _days(*JANUARY)
+
+
+async def test_the_lead_time_is_the_package_own(reservation_service, persist_package):
+    """Edge case: with 3 days of lead time the first open day is the 18th."""
+    package = await persist_package(min_lead_days=3)
+
+    days = await reservation_service.available_days(package.id, TOMORROW, date(2026, 12, 20))
+
+    assert days == _days(date(2026, 12, 18), date(2026, 12, 20))
+
+
+@pytest.mark.parametrize(
+    ("date_from", "date_to"),
+    [
+        pytest.param(date(2026, 11, 1), date(2026, 11, 30), id="a-month-in-the-past"),
+        pytest.param(date(2026, 12, 15), date(2026, 12, 15), id="only-today"),
+        pytest.param(HORIZON + timedelta(days=1), date(2028, 1, 31), id="a-range-past-the-horizon"),
+    ],
+)
+async def test_a_range_out_of_the_bookable_days_is_empty(
+    reservation_service, persist_package, date_from: date, date_to: date
+):
+    """Edge case (B7): nothing is refused for its dates; the answer is just empty."""
+    package = await persist_package()
+
+    assert await reservation_service.available_days(package.id, date_from, date_to) == []
+
+
+async def test_years_of_range_give_the_days_up_to_the_horizon(reservation_service, persist_package):
+    """Edge case: a range of fifteen years walks no more than the bookable days."""
+    package = await persist_package()
+
+    days = await reservation_service.available_days(
+        package.id, date(2020, 1, 1), date(2035, 12, 31)
+    )
+
+    assert days == _days(TOMORROW, HORIZON)
+    assert len(days) == 365
+
+
+@pytest.mark.parametrize(
+    "package_shape",
+    [
+        pytest.param({"is_available": False}, id="inactive"),
+        pytest.param({"windows": [JANUARY]}, id="always-with-windows"),
+        pytest.param({"mode": AvailabilityMode.date_ranges}, id="date-ranges-without-windows"),
+    ],
+)
+async def test_an_inactive_or_malformed_package_has_no_open_day(
+    reservation_service, persist_package, package_shape: dict
+):
+    """Unhappy path: no open day, and no error (B4 and the recommendation of C7)."""
+    package = await persist_package(**package_shape)
+
+    assert await reservation_service.available_days(package.id, *JANUARY) == []
+
+
+async def test_a_package_in_the_recycle_bin_is_not_found_as_one_that_does_not_exist(
+    reservation_service, persist_package
+):
+    """Unhappy path (B3): the same error and text for the recycle bin and for an unknown id."""
+    package = await persist_package(deleted_at=NOW - timedelta(days=1))
+
+    with pytest.raises(NotFoundError) as in_the_bin:
+        await reservation_service.available_days(package.id, *JANUARY)
+    with pytest.raises(NotFoundError) as unknown:
+        await reservation_service.available_days(package.id + 1, *JANUARY)
+
+    assert in_the_bin.value.detail == unknown.value.detail
+
+
+async def test_today_is_the_date_in_colombia(
+    reservation_service, persist_package, monkeypatch: pytest.MonkeyPatch
+):
+    """Edge case: at 23:30 of the 15th in Bogotá it is already the 16th in UTC."""
+    monkeypatch.setattr(
+        availability_rules, "utc_now", lambda: datetime(2026, 12, 16, 4, 30, tzinfo=UTC)
+    )
+    package = await persist_package()
+
+    days = await reservation_service.available_days(package.id, TOMORROW, date(2026, 12, 18))
+
+    assert days == _days(TOMORROW, date(2026, 12, 18))
~~~~

### Anexo D — fase D (la ruta pública)

~~~~diff
diff --git a/app/api/routers/service.py b/app/api/routers/service.py
index 6d1d5bf..570a017 100644
--- a/app/api/routers/service.py
+++ b/app/api/routers/service.py
@@ -1,4 +1,7 @@
-from fastapi import APIRouter, Depends, File, UploadFile, status
+from datetime import date
+from typing import Annotated
+
+from fastapi import APIRouter, Depends, File, Query, UploadFile, status
 
 from app.api.dependencies import (
     AdminDep,
@@ -8,6 +11,7 @@ from app.api.dependencies import (
 )
 from app.core.storage import StagedImage
 from app.schemas.message import MessageResponse
+from app.schemas.reservation import AvailabilityQuery
 from app.schemas.service import (
     ServiceCreate,
     ServiceDetailResponse,
@@ -57,6 +61,30 @@ async def listar_paquetes(service_service: TouristServicesService = Depends(get_
     return await service_service.list_active_packages()
 
 
+@public_router.get("/{service_id}/disponibilidad", response_model=list[date])
+async def read_availability(
+    service_id: int,
+    query: Annotated[AvailabilityQuery, Query()],
+    reservation_service: ReservationService = Depends(get_reservation_service),
+) -> list[date]:
+    """Public endpoint: the days of a range on which a package may be booked (BE-17, ADR-0031).
+
+    The calendar of the client, asked without signing in. Only dates: no reservation and no
+    tourist is shown. Days before the package's lead time or past the horizon are left out, not
+    refused, so a client asks for whole months; an active package with no open day answers an
+    empty list. The query writes nothing.
+
+    Args:
+        service_id (int): The package's id.
+        query (AvailabilityQuery): The first and the last day asked for.
+        reservation_service (ReservationService): Injected business-logic service.
+
+    Returns:
+        list[date]: The open days, by date.
+    """
+    return await reservation_service.available_days(service_id, query.date_from, query.date_to)
+
+
 # -------------------------------------------------------------------
 # ADMIN ENDPOINTS
 # -------------------------------------------------------------------
diff --git a/app/main.py b/app/main.py
index ed870e4..27b8f69 100644
--- a/app/main.py
+++ b/app/main.py
@@ -57,6 +57,8 @@ async def validation_exception_handler(request: Request, exc: RequestValidationE
         "end_date": "fecha final",
         "service_id": "paquete",
         "reservation_date": "fecha de la reserva",
+        "date_from": "fecha desde",
+        "date_to": "fecha hasta",
     }
 
     for error in exc.errors():
diff --git a/app/schemas/reservation.py b/app/schemas/reservation.py
index 18f3c8a..6934544 100644
--- a/app/schemas/reservation.py
+++ b/app/schemas/reservation.py
@@ -1,13 +1,28 @@
-"""Bodies of the reservation routes (BE-70)."""
+"""Bodies and query strings of the reservation routes (BE-70, BE-17)."""
 
 from datetime import date, datetime
 from decimal import Decimal
+from typing import Self
 
-from pydantic import AliasPath, BaseModel, ConfigDict, Field
+from pydantic import AliasPath, BaseModel, ConfigDict, Field, model_validator
 
 from app.models.reservation import ReservationStatus
 
 
+def _check_order(first: date | None, last: date | None) -> None:
+    """Rejects a range of days that ends before it starts; a missing end is no range to check.
+
+    Args:
+        first: The first day of the range, if given.
+        last: The last day of the range, if given.
+
+    Raises:
+        ValueError: If both are given and last comes before first; the 422 handler shows it.
+    """
+    if first is not None and last is not None and last < first:
+        raise ValueError("El rango de fechas termina antes de empezar.")
+
+
 class ReservationCreate(BaseModel):
     """What a tourist sends to book a package on a date (BE-70).
 
@@ -50,3 +65,25 @@ class ReservationResponse(BaseModel):
     total_amount: Decimal
     party_size_snapshot: int
     expires_at: datetime
+
+
+class AvailabilityQuery(BaseModel):
+    """The range of days the public calendar of a package is asked for (BE-17, ADR-0031).
+
+    Both ends are included and required. A range that ends before it starts is malformed: 422,
+    as ADR-0027 answers a backwards window (decision B7). Days before the lead time or past the
+    horizon are not refused here: the service leaves them out.
+
+    Attributes:
+        date_from: The first day asked for.
+        date_to: The last day asked for.
+    """
+
+    date_from: date
+    date_to: date
+
+    @model_validator(mode="after")
+    def check_order(self) -> Self:
+        """Rejects a range that ends before it starts."""
+        _check_order(self.date_from, self.date_to)
+        return self
diff --git a/tests/test_reservation_availability.py b/tests/test_reservation_availability.py
index f7b0942..90b2811 100644
--- a/tests/test_reservation_availability.py
+++ b/tests/test_reservation_availability.py
@@ -11,6 +11,7 @@ import pytest
 from sqlalchemy import select
 
 from app.core.exceptions import NotFoundError
+from app.main import app
 from app.models.audit import AuditLog
 from app.models.reservation import ReservationStatus
 from app.models.service import AvailabilityMode
@@ -201,3 +202,113 @@ async def test_today_is_the_date_in_colombia(
     days = await reservation_service.available_days(package.id, TOMORROW, date(2026, 12, 18))
 
     assert days == _days(TOMORROW, date(2026, 12, 18))
+
+
+# --- GET /servicios/{service_id}/disponibilidad ---
+
+
+async def _calendar(client, package_id: int, date_from: date, date_to: date):
+    """Asks the public route for a range, with no token."""
+    return await client.get(
+        f"/servicios/{package_id}/disponibilidad",
+        params={"date_from": date_from.isoformat(), "date_to": date_to.isoformat()},
+    )
+
+
+async def test_anyone_reads_the_open_days_without_signing_in(
+    client, persist_package, persist_reservation, persist_user
+):
+    """Happy path: 200 with the open days as dates, and nothing of the reservation holding one."""
+    tourist = await persist_user()
+    package = await persist_package()
+    await persist_reservation(package, tourist, day=date(2026, 12, 18), expires_at=PAYABLE)
+
+    response = await _calendar(client, package.id, date(2026, 12, 14), date(2026, 12, 20))
+
+    assert response.status_code == 200
+    assert response.json() == ["2026-12-16", "2026-12-17", "2026-12-19", "2026-12-20"]
+    assert tourist.cedula not in response.text
+
+
+async def test_the_route_marks_nothing_expired(
+    client, persist_package, persist_reservation, persist_user, db_session
+):
+    """Edge case (B1): an ended pending reservation frees its day; its row stays pending."""
+    package = await persist_package()
+    ended = await persist_reservation(
+        package, await persist_user(), day=date(2027, 1, 6), expires_at=NOW - timedelta(hours=1)
+    )
+
+    response = await _calendar(client, package.id, *JANUARY)
+
+    assert response.status_code == 200
+    assert "2027-01-06" in response.json()
+    await db_session.refresh(ended)
+    assert ended.status is PENDING
+    assert (await db_session.execute(select(AuditLog))).scalars().all() == []
+
+
+async def test_an_inactive_package_answers_an_empty_list(client, persist_package):
+    """Edge case (B4 and the recommendation of C7): no error, no day."""
+    package = await persist_package(is_available=False)
+
+    response = await _calendar(client, package.id, *JANUARY)
+
+    assert response.status_code == 200
+    assert response.json() == []
+
+
+async def test_a_package_in_the_recycle_bin_answers_as_one_that_does_not_exist(
+    client, persist_package
+):
+    """Unhappy path (B3, ADR-0029): the same 404 and body, so no id shows it existed."""
+    package = await persist_package(deleted_at=NOW - timedelta(days=1))
+
+    in_the_bin = await _calendar(client, package.id, *JANUARY)
+    unknown = await _calendar(client, package.id + 1, *JANUARY)
+
+    assert in_the_bin.status_code == unknown.status_code == 404
+    assert in_the_bin.json() == unknown.json()
+    assert set(in_the_bin.json()) == {"detail"}
+
+
+@pytest.mark.parametrize(
+    ("params", "raw_field"),
+    [
+        pytest.param({"date_from": "2027-01-10", "date_to": "2027-01-05"}, "query", id="inverted"),
+        pytest.param({"date_from": "2027-01-05"}, "date_to", id="without-its-end"),
+        pytest.param({"date_from": "enero", "date_to": "2027-01-05"}, "date_from", id="no-date"),
+    ],
+)
+async def test_a_malformed_range_answers_422(
+    client, persist_package, params: dict[str, str], raw_field: str
+):
+    """Unhappy path (B7): the form of the range is the DTO's to judge, before any lookup."""
+    package = await persist_package()
+
+    response = await client.get(f"/servicios/{package.id}/disponibilidad", params=params)
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]
+
+
+async def test_a_range_of_years_answers_the_bookable_days(client, persist_package):
+    """Edge case (B7, P6): the range has no cap; the answer stops at the horizon."""
+    package = await persist_package()
+
+    response = await _calendar(client, package.id, date(2020, 1, 1), date(2035, 12, 31))
+
+    assert response.status_code == 200
+    days = response.json()
+    assert (len(days), days[0], days[-1]) == (365, "2026-12-16", "2027-12-15")
+
+
+def test_the_contract_publishes_a_required_range_and_a_list_of_dates() -> None:
+    """The OpenAPI of the route: two required dates in the query, an array of dates back."""
+    operation = app.openapi()["paths"]["/servicios/{service_id}/disponibilidad"]["get"]
+
+    query = {p["name"]: p["required"] for p in operation["parameters"] if p["in"] == "query"}
+    assert query == {"date_from": True, "date_to": True}
+    answer = operation["responses"]["200"]["content"]["application/json"]["schema"]
+    assert answer["type"] == "array"
+    assert answer["items"] == {"type": "string", "format": "date"}
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index 8c79741..f65f8d2 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -95,6 +95,7 @@ PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
         ("POST", "/usuarios/reenviar-verificacion"),
         ("POST", "/usuarios/login"),
         ("GET", "/servicios/"),
+        ("GET", "/servicios/{service_id}/disponibilidad"),
         ("GET", "/"),
         ("GET", "/openapi.json"),
         ("GET", "/docs"),
@@ -111,6 +112,7 @@ _ANONYMOUS_ON_PUBLIC_ROUTE: dict[tuple[str, str], int] = {
     ("POST", "/usuarios/reenviar-verificacion"): 422,
     ("POST", "/usuarios/login"): 422,
     ("GET", "/servicios/"): 200,
+    ("GET", "/servicios/{service_id}/disponibilidad"): 422,
     ("GET", "/"): 200,
     ("GET", "/openapi.json"): 200,
     ("GET", "/docs"): 200,
~~~~

### Anexo E — fase E (los grupos del turista)

~~~~diff
diff --git a/app/models/reservation.py b/app/models/reservation.py
index e1eeadb..17c1e7b 100644
--- a/app/models/reservation.py
+++ b/app/models/reservation.py
@@ -7,6 +7,7 @@ from sqlalchemy.orm import Mapped, mapped_column, relationship
 from sqlalchemy.sql import func
 
 from app.db.database import Base
+from app.models.service import TouristService
 from app.models.user import User
 
 # A reservation holds its service and date while it is pending or confirmed (ADR-0002). The same
@@ -35,6 +36,26 @@ class ReservationStatus(str, enum.Enum):  # noqa: UP042 (backlog D2)
     expired = "expired"
 
 
+class ReservationGroup(str, enum.Enum):  # noqa: UP042 (backlog D2)
+    """The four groups a tourist reads their own reservations by (BE-17).
+
+    Not stored: it is how the tourist's listing asks. Each reservation is in one group and only
+    one, by its real status (ADR-0028, point 7) and, when live, by its day against today in
+    Colombia.
+
+    Attributes:
+        upcoming: Live, on today or a later day.
+        past: Live, on yesterday or an earlier day.
+        cancelled: Cancelled, whatever its day.
+        expired: Its payment window ended unpaid, marked expired or not.
+    """
+
+    upcoming = "upcoming"
+    past = "past"
+    cancelled = "cancelled"
+    expired = "expired"
+
+
 class Reservation(Base):
     """SQLAlchemy domain model for one tourist service booked on one date by one user.
 
@@ -46,7 +67,8 @@ class Reservation(Base):
     when booking, so a later change to the service does not change the reservation. Deleting a
     service or a user never deletes its reservations: both foreign keys are
     ``ON DELETE RESTRICT`` (BE-19). ``user`` is its tourist, read to show the cedula and never
-    the id (BE-70).
+    the id (BE-70). ``service`` is its package, read to show its current name, also of a
+    package that is inactive or in the recycle bin (BE-17).
     """
 
     __tablename__ = "reservations"
@@ -84,3 +106,4 @@ class Reservation(Base):
     )
 
     user: Mapped[User] = relationship()
+    service: Mapped[TouristService] = relationship()
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
index 60ca303..bd5b7e3 100644
--- a/app/repositories/reservation_repository.py
+++ b/app/repositories/reservation_repository.py
@@ -1,16 +1,32 @@
 """Data access of reservations: it adds and flushes, and never commits (ADR-0030)."""
 
 from datetime import date, datetime
+from typing import NamedTuple
 
-from sqlalchemy import ColumnElement, and_, func, or_, select, update
+from sqlalchemy import ColumnElement, Select, UnaryExpression, and_, func, not_, or_, select, update
 from sqlalchemy.ext.asyncio import AsyncSession
 from sqlalchemy.orm import selectinload
 
-from app.models.reservation import Reservation, ReservationStatus
+from app.models.reservation import Reservation, ReservationGroup, ReservationStatus
 
 _PENDING = ReservationStatus.pending
 
 
+class ListedReservation(NamedTuple):
+    """A reservation as a listing shows it: the stored row and its real status (BE-17).
+
+    The column says pending of a reservation whose payment window ended until a booking marks
+    it expired; the real status says expired already (ADR-0028, point 7).
+
+    Attributes:
+        reservation: The stored reservation.
+        status: Its real status.
+    """
+
+    reservation: Reservation
+    status: ReservationStatus
+
+
 def _holds_its_date(now: datetime) -> ColumnElement[bool]:
     """Selects the live reservations: confirmed, or pending within their payment window.
 
@@ -29,6 +45,71 @@ def _holds_its_date(now: datetime) -> ColumnElement[bool]:
     )
 
 
+def _window_ended(now: datetime) -> ColumnElement[bool]:
+    """Selects the pending reservations whose payment window ended: expired in fact.
+
+    Written with _holds_its_date, so the two never disagree about a row (ADR-0028, point 7).
+
+    Args:
+        now: The current instant, in UTC.
+
+    Returns:
+        The SQL condition.
+    """
+    return and_(Reservation.status == _PENDING, not_(_holds_its_date(now)))
+
+
+def _expired_in_fact(now: datetime) -> ColumnElement[bool]:
+    """Selects the reservations that expired unpaid: marked expired, or pending past their window.
+
+    Args:
+        now: The current instant, in UTC.
+
+    Returns:
+        The SQL condition.
+    """
+    return or_(Reservation.status == ReservationStatus.expired, _window_ended(now))
+
+
+def _in_group(group: ReservationGroup, today: date, now: datetime) -> ColumnElement[bool]:
+    """Selects the reservations of one of the four groups a tourist reads (BE-17).
+
+    Each reservation is in one group and only one: cancelled, whatever its day; expired, by the
+    clock and not by the column; upcoming and past, the live ones, by their day against today.
+
+    Args:
+        group: The group asked for.
+        today: Today's date in Colombia.
+        now: The current instant, in UTC.
+
+    Returns:
+        The SQL condition.
+    """
+    if group is ReservationGroup.cancelled:
+        return Reservation.status == ReservationStatus.cancelled
+    if group is ReservationGroup.expired:
+        return _expired_in_fact(now)
+    if group is ReservationGroup.upcoming:
+        return and_(_holds_its_date(now), Reservation.reservation_date >= today)
+    return and_(_holds_its_date(now), Reservation.reservation_date < today)
+
+
+def _group_order(group: ReservationGroup) -> tuple[UnaryExpression[date], UnaryExpression[int]]:
+    """Orders a group: the upcoming ones soonest first, the rest latest first, the id last.
+
+    The id breaks every tie, so a page never changes between two requests (BE-17).
+
+    Args:
+        group: The group asked for.
+
+    Returns:
+        The ORDER BY terms.
+    """
+    if group is ReservationGroup.upcoming:
+        return Reservation.reservation_date.asc(), Reservation.id.asc()
+    return Reservation.reservation_date.desc(), Reservation.id.desc()
+
+
 class ReservationRepository:
     """Handles data access regarding the Reservation entity; the service commits (ADR-0030)."""
 
@@ -178,3 +259,56 @@ class ReservationRepository:
             _holds_its_date(now),
         )
         return set((await self.db.execute(stmt)).scalars().all())
+
+    async def list_of_tourist(
+        self,
+        user_id: int,
+        group: ReservationGroup,
+        today: date,
+        now: datetime,
+        *,
+        limit: int,
+        offset: int,
+    ) -> list[ListedReservation]:
+        """Returns a page of a tourist's reservations of one group, with their real status.
+
+        Each comes with its package loaded, whatever the package's state, so the answer shows
+        its current name (BE-17).
+
+        Args:
+            user_id: The tourist's id; nobody else's reservation is read.
+            group: The group asked for.
+            today: Today's date in Colombia.
+            now: The current instant, in UTC.
+            limit: The most reservations to return.
+            offset: How many to skip, in the group's order.
+
+        Returns:
+            The reservations, in the group's order.
+        """
+        stmt = (
+            select(Reservation, _window_ended(now))
+            .options(selectinload(Reservation.service))
+            .where(Reservation.user_id == user_id, _in_group(group, today, now))
+            .order_by(*_group_order(group))
+            .limit(limit)
+            .offset(offset)
+        )
+        return await self._listed(stmt)
+
+    async def _listed(self, stmt: Select[tuple[Reservation, bool]]) -> list[ListedReservation]:
+        """Runs a listing and gives each reservation its real status.
+
+        Args:
+            stmt: A select of the reservation and whether its payment window ended unpaid.
+
+        Returns:
+            The reservations with their real status, in the order of the select.
+        """
+        rows = (await self.db.execute(stmt)).tuples().all()
+        return [
+            ListedReservation(
+                reservation, ReservationStatus.expired if ended else reservation.status
+            )
+            for reservation, ended in rows
+        ]
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
index 885a43f..5e1aab6 100644
--- a/app/services/reservation_service.py
+++ b/app/services/reservation_service.py
@@ -14,10 +14,10 @@ from app.core.exceptions import (
     UnpaidReservationsCooldownError,
 )
 from app.models.audit import AuditAction
-from app.models.reservation import Reservation, ReservationStatus
+from app.models.reservation import Reservation, ReservationGroup, ReservationStatus
 from app.models.service import TouristService
 from app.models.user import User
-from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.reservation_repository import ListedReservation, ReservationRepository
 from app.repositories.service_repository import ServiceRepository
 from app.repositories.unit_of_work import UnitOfWork
 from app.schemas.reservation import ReservationCreate
@@ -226,3 +226,31 @@ class ReservationService:
         return availability_rules.open_days(
             package.availability_mode, windows, (date_from, date_to), bookable, held
         )
+
+    async def own_reservations(
+        self, tourist: User, group: ReservationGroup, *, limit: int, offset: int
+    ) -> list[ListedReservation]:
+        """Returns a page of a tourist's own reservations of one group (BE-17).
+
+        Only the tourist's: whoever calls reads nobody else's. The status of each is the real
+        one, so a pending reservation whose payment window ended is expired here (ADR-0028,
+        point 7). Upcoming and past are measured against today in Colombia.
+
+        Args:
+            tourist: The tourist who asks, as the tourist guard resolved them.
+            group: upcoming, past, cancelled or expired.
+            limit: The most reservations to return.
+            offset: How many to skip.
+
+        Returns:
+            The reservations with their real status: upcoming ones soonest first, the others
+            latest first.
+        """
+        return await self.reservation_repo.list_of_tourist(
+            tourist.id,
+            group,
+            availability_rules.colombia_today(),
+            availability_rules.utc_now(),
+            limit=limit,
+            offset=offset,
+        )
diff --git a/tests/test_own_reservations.py b/tests/test_own_reservations.py
new file mode 100644
index 0000000..5200ad0
--- /dev/null
+++ b/tests/test_own_reservations.py
@@ -0,0 +1,222 @@
+"""Tests of a tourist's own reservations, by group (BE-17; ADR-0028, point 7).
+
+Four groups and each reservation in one: upcoming and past are the live ones by their day,
+cancelled and expired the ones that did not happen (decision B11). The rules' clock is fixed at
+15 Dec 2026, noon in Bogotá. A tourist holds one pending reservation at a time (ADR-0028), so
+the live ones seeded here are confirmed unless a test is about a pending one.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+
+import pytest
+
+from app.models.reservation import ReservationGroup, ReservationStatus
+from app.services import availability_rules
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+TODAY = date(2026, 12, 15)
+PAST_WINDOW = NOW - timedelta(days=30)
+PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
+CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
+UPCOMING, PAST = ReservationGroup.upcoming, ReservationGroup.past
+NAMES = ("Ruta Del Cafe", "Ruta Del Cacao", "Ruta Del Rio")
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the reservation service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+@pytest.fixture
+async def one_of_each(persist_package, persist_reservation, persist_user) -> dict:
+    """A tourist with a reservation in every situation, by name, and a second tourist's."""
+    tourist, other = await persist_user(), await persist_user()
+    package = await persist_package()
+
+    async def seed(day: date, status: ReservationStatus, expires_at: datetime = PAST_WINDOW):
+        return await persist_reservation(
+            package, tourist, day=day, status=status, expires_at=expires_at
+        )
+
+    seeded = {
+        "today": await seed(TODAY, CONFIRMED),
+        "january": await seed(date(2027, 1, 6), CONFIRMED),
+        "yesterday": await seed(date(2026, 12, 14), CONFIRMED),
+        "cancelled-ahead": await seed(date(2027, 1, 7), CANCELLED),
+        "cancelled-behind": await seed(date(2026, 12, 1), CANCELLED),
+        "expired": await seed(date(2027, 1, 8), EXPIRED),
+        "pending-ended-now": await seed(date(2027, 1, 9), PENDING, NOW),
+    }
+    await persist_reservation(
+        package, other, day=date(2027, 1, 10), status=CONFIRMED, expires_at=PAST_WINDOW
+    )
+    return {"tourist": tourist, "ids": {name: row.id for name, row in seeded.items()}}
+
+
+@pytest.mark.parametrize(
+    ("group", "names"),
+    [
+        pytest.param(UPCOMING, ["today", "january"], id="upcoming"),
+        pytest.param(PAST, ["yesterday"], id="past"),
+        pytest.param(
+            ReservationGroup.cancelled, ["cancelled-ahead", "cancelled-behind"], id="cancelled"
+        ),
+        pytest.param(ReservationGroup.expired, ["pending-ended-now", "expired"], id="expired"),
+    ],
+)
+async def test_each_reservation_is_in_one_group_and_only_one(
+    reservation_service, one_of_each, group: ReservationGroup, names: list[str]
+):
+    """Happy path and edges: today is upcoming, yesterday past, and the clock decides expiry."""
+    ids = one_of_each["ids"]
+
+    rows = await reservation_service.own_reservations(
+        one_of_each["tourist"], group, limit=100, offset=0
+    )
+
+    assert [row.reservation.id for row in rows] == [ids[name] for name in names]
+
+
+async def test_an_ended_pending_reservation_shows_as_expired_and_stays_pending(
+    reservation_service, one_of_each
+):
+    """Edge case (A8): the status shown is the real one; the column is not touched."""
+    rows = await reservation_service.own_reservations(
+        one_of_each["tourist"], ReservationGroup.expired, limit=100, offset=0
+    )
+
+    assert [(row.status, row.reservation.status) for row in rows] == [
+        (EXPIRED, PENDING),
+        (EXPIRED, EXPIRED),
+    ]
+
+
+@pytest.mark.parametrize(
+    ("expires_at", "group", "status"),
+    [
+        pytest.param(NOW + timedelta(seconds=1), UPCOMING, PENDING, id="a-second-left"),
+        pytest.param(NOW, ReservationGroup.expired, EXPIRED, id="ended-now"),
+    ],
+)
+async def test_a_pending_reservation_is_upcoming_while_payable(
+    reservation_service,
+    persist_package,
+    persist_reservation,
+    persist_user,
+    expires_at: datetime,
+    group: ReservationGroup,
+    status: ReservationStatus,
+):
+    """Edge case: the window ends at expires_at; from then on it is expired, not upcoming."""
+    tourist = await persist_user()
+    reservation = await persist_reservation(
+        await persist_package(), tourist, day=date(2027, 1, 6), expires_at=expires_at
+    )
+
+    rows = await reservation_service.own_reservations(tourist, group, limit=100, offset=0)
+
+    assert [(row.reservation.id, row.status) for row in rows] == [(reservation.id, status)]
+
+
+async def test_a_tourist_never_reads_another_tourist_reservations(
+    reservation_service, one_of_each, persist_user
+):
+    """Unhappy path (D3): a tourist with no reservation reads none, in any group."""
+    stranger = await persist_user()
+
+    for group in ReservationGroup:
+        assert (
+            await reservation_service.own_reservations(stranger, group, limit=100, offset=0) == []
+        )
+
+
+async def test_upcoming_come_soonest_first_and_the_rest_latest_first(
+    reservation_service, persist_package, persist_reservation, persist_user
+):
+    """Edge case: two on the same day go by id, so the order is total."""
+    tourist = await persist_user()
+    first, second = await persist_package(), await persist_package()
+    seeded = [
+        await persist_reservation(first, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW)
+        for day in (date(2027, 2, 1), date(2027, 1, 6), date(2026, 12, 1), date(2026, 11, 1))
+    ]
+    same_day = await persist_reservation(
+        second, tourist, day=date(2027, 1, 6), status=CONFIRMED, expires_at=PAST_WINDOW
+    )
+
+    upcoming = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)
+    past = await reservation_service.own_reservations(tourist, PAST, limit=100, offset=0)
+
+    assert [row.reservation.id for row in upcoming] == [seeded[1].id, same_day.id, seeded[0].id]
+    assert [row.reservation.id for row in past] == [seeded[2].id, seeded[3].id]
+
+
+async def test_pages_follow_the_order_without_repeating_or_skipping(
+    reservation_service, persist_package, persist_reservation, persist_user
+):
+    """Happy path: limit and offset cut the same order into consecutive pages."""
+    tourist = await persist_user()
+    package = await persist_package()
+    ids = [
+        (
+            await persist_reservation(
+                package,
+                tourist,
+                day=TODAY + timedelta(days=n),
+                status=CONFIRMED,
+                expires_at=PAST_WINDOW,
+            )
+        ).id
+        for n in range(5)
+    ]
+
+    pages = [
+        await reservation_service.own_reservations(tourist, UPCOMING, limit=2, offset=offset)
+        for offset in (0, 2, 4, 6)
+    ]
+
+    assert [[row.reservation.id for row in page] for page in pages] == [
+        ids[0:2],
+        ids[2:4],
+        ids[4:5],
+        [],
+    ]
+
+
+async def test_today_is_the_date_in_colombia(
+    reservation_service, persist_package, persist_reservation, persist_user, monkeypatch
+):
+    """Edge case: at 23:30 of the 15th in Bogotá a reservation of the 15th is still upcoming."""
+    monkeypatch.setattr(
+        availability_rules, "utc_now", lambda: datetime(2026, 12, 16, 4, 30, tzinfo=UTC)
+    )
+    tourist = await persist_user()
+    reservation = await persist_reservation(
+        await persist_package(), tourist, day=TODAY, status=CONFIRMED, expires_at=PAST_WINDOW
+    )
+
+    upcoming = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)
+
+    assert [row.reservation.id for row in upcoming] == [reservation.id]
+
+
+async def test_each_row_comes_with_its_own_package_loaded(
+    reservation_service, persist_package, persist_reservation, persist_user, db_session
+):
+    """Edge case (E1): each row comes with its own package, inactive or in the bin too."""
+    tourist = await persist_user()
+    packages = [
+        await persist_package(name=NAMES[0]),
+        await persist_package(name=NAMES[1], is_available=False),
+        await persist_package(name=NAMES[2], deleted_at=NOW - timedelta(days=1)),
+    ]
+    for n, package in enumerate(packages):
+        await persist_reservation(
+            package, tourist, day=date(2027, 1, 6 + n), status=CONFIRMED, expires_at=PAST_WINDOW
+        )
+    db_session.expunge_all()
+
+    rows = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)
+
+    assert [row.reservation.service.name for row in rows] == list(NAMES)
~~~~

### Anexo F — fase F (`GET /reservas/mias`)

~~~~diff
diff --git a/app/api/routers/reservation.py b/app/api/routers/reservation.py
index 3ab306e..54dd8a2 100644
--- a/app/api/routers/reservation.py
+++ b/app/api/routers/reservation.py
@@ -1,15 +1,36 @@
-"""Reservation routes (BE-70): a tourist books a package on a date."""
+"""Reservation routes: a tourist books a package on a date (BE-70) and reads them (BE-17)."""
 
-from fastapi import APIRouter, Depends, status
+from typing import Annotated
+
+from fastapi import APIRouter, Depends, Query, status
 
 from app.api.dependencies import TouristDep, get_reservation_service
 from app.models.reservation import Reservation
-from app.schemas.reservation import ReservationCreate, ReservationResponse
+from app.repositories.reservation_repository import ListedReservation
+from app.schemas.reservation import (
+    OwnReservationResponse,
+    OwnReservationsQuery,
+    ReservationCreate,
+    ReservationResponse,
+)
 from app.services.reservation_service import ReservationService
 
 router = APIRouter()
 
 
+def _shown[T: OwnReservationResponse](answer: type[T], row: ListedReservation) -> T:
+    """Builds the answer for a listed reservation, with its real status and not the column's.
+
+    Args:
+        answer: The DTO of the route.
+        row: The reservation and its real status, as the service listed them.
+
+    Returns:
+        The DTO, ready to send.
+    """
+    return answer.model_validate(row.reservation).model_copy(update={"status": row.status})
+
+
 @router.post("/", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
 async def create_reservation(
     booking: ReservationCreate,
@@ -30,3 +51,30 @@ async def create_reservation(
         ReservationResponse: The stored reservation, with the cedula of its tourist.
     """
     return await reservation_service.create_reservation(booking, tourist)
+
+
+@router.get("/mias", response_model=list[OwnReservationResponse])
+async def list_own_reservations(
+    query: Annotated[OwnReservationsQuery, Query()],
+    tourist: TouristDep,
+    reservation_service: ReservationService = Depends(get_reservation_service),
+) -> list[OwnReservationResponse]:
+    """Protected endpoint: a page of the caller's own reservations of one group (BE-17).
+
+    upcoming (the default) and past are the live ones by their day against today in Colombia;
+    cancelled and expired, the ones that did not happen. Each shows its real status. Only the
+    caller's: whatever the query, nobody reads another account's reservations.
+
+    Args:
+        query (OwnReservationsQuery): The group and the page.
+        tourist (User): The tourist who asks, resolved by the tourist guard.
+        reservation_service (ReservationService): Injected business-logic service.
+
+    Returns:
+        list[OwnReservationResponse]: The page: upcoming ones soonest first, the others latest
+            first.
+    """
+    rows = await reservation_service.own_reservations(
+        tourist, query.group, limit=query.limit, offset=query.offset
+    )
+    return [_shown(OwnReservationResponse, row) for row in rows]
diff --git a/app/main.py b/app/main.py
index 27b8f69..1934adc 100644
--- a/app/main.py
+++ b/app/main.py
@@ -59,6 +59,7 @@ async def validation_exception_handler(request: Request, exc: RequestValidationE
         "reservation_date": "fecha de la reserva",
         "date_from": "fecha desde",
         "date_to": "fecha hasta",
+        "group": "grupo",
     }
 
     for error in exc.errors():
diff --git a/app/schemas/reservation.py b/app/schemas/reservation.py
index 6934544..16bdccb 100644
--- a/app/schemas/reservation.py
+++ b/app/schemas/reservation.py
@@ -6,7 +6,7 @@ from typing import Self
 
 from pydantic import AliasPath, BaseModel, ConfigDict, Field, model_validator
 
-from app.models.reservation import ReservationStatus
+from app.models.reservation import ReservationGroup, ReservationStatus
 
 
 def _check_order(first: date | None, last: date | None) -> None:
@@ -87,3 +87,62 @@ class AvailabilityQuery(BaseModel):
         """Rejects a range that ends before it starts."""
         _check_order(self.date_from, self.date_to)
         return self
+
+
+class PageQuery(BaseModel):
+    """A page of a listing: at most limit items, after skipping offset (BE-17).
+
+    The same bounds as GET /auditoria/, the first listing of the API: 20 by default, 1 to 100.
+
+    Attributes:
+        limit: The most items to return.
+        offset: How many items to skip.
+    """
+
+    limit: int = Field(20, ge=1, le=100)
+    offset: int = Field(0, ge=0)
+
+
+class OwnReservationsQuery(PageQuery):
+    """What a tourist sends to read their own reservations: a group and a page (BE-17).
+
+    Attributes:
+        group: upcoming, past, cancelled or expired; upcoming when it is not sent.
+    """
+
+    group: ReservationGroup = ReservationGroup.upcoming
+
+
+class OwnReservationResponse(BaseModel):
+    """A reservation of the tourist who reads it (BE-17).
+
+    An output DTO on BaseModel, with no input rule (backlog A9). The status is the real one,
+    which the router puts in place of the column's: a pending reservation whose payment window
+    ended shows as expired (ADR-0028, point 7). The tourist is whoever reads, so neither the
+    cedula nor the id of the account is shown. The package's name is read from the
+    reservation's package, which the repository loads: its current name and not a copy made
+    when booking, also of a package that is inactive or in the recycle bin.
+
+    Attributes:
+        id: The reservation's id.
+        service_id: The package booked.
+        service_name: The package's current name.
+        reservation_date: The day of the service.
+        status: The real status.
+        total_amount: The package's price when booked.
+        party_size_snapshot: The package's party size when booked.
+        expires_at: When its payment window ends or ended, in UTC.
+        created_at: When it was booked, in UTC.
+    """
+
+    model_config = ConfigDict(from_attributes=True)
+
+    id: int
+    service_id: int
+    service_name: str = Field(validation_alias=AliasPath("service", "name"))
+    reservation_date: date
+    status: ReservationStatus
+    total_amount: Decimal
+    party_size_snapshot: int
+    expires_at: datetime
+    created_at: datetime
diff --git a/tests/test_own_reservations.py b/tests/test_own_reservations.py
index 5200ad0..7d72293 100644
--- a/tests/test_own_reservations.py
+++ b/tests/test_own_reservations.py
@@ -10,6 +10,7 @@ from datetime import UTC, date, datetime, timedelta
 
 import pytest
 
+from app.main import app
 from app.models.reservation import ReservationGroup, ReservationStatus
 from app.services import availability_rules
 
@@ -220,3 +221,191 @@ async def test_each_row_comes_with_its_own_package_loaded(
     rows = await reservation_service.own_reservations(tourist, UPCOMING, limit=100, offset=0)
 
     assert [row.reservation.service.name for row in rows] == list(NAMES)
+
+
+# --- GET /reservas/mias ---
+
+ANSWER_KEYS = {
+    "id",
+    "service_id",
+    "service_name",
+    "reservation_date",
+    "status",
+    "total_amount",
+    "party_size_snapshot",
+    "expires_at",
+    "created_at",
+}
+CREATED = datetime(2026, 12, 10, 15, 30, tzinfo=UTC)
+
+
+def _instant(text: str) -> datetime:
+    """Reads an instant of the JSON; SQLite gives it back without a zone, and it is UTC (BE-31)."""
+    moment = datetime.fromisoformat(text)
+    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)
+
+
+async def test_a_tourist_reads_an_upcoming_reservation_with_its_creation(
+    client, persist_package, persist_reservation, persist_user, make_auth_headers
+):
+    """Happy path: 200 with the reservation, its real status and created_at (B5); no cedula."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(
+        package,
+        tourist,
+        day=date(2027, 1, 6),
+        status=CONFIRMED,
+        expires_at=PAST_WINDOW,
+        created_at=CREATED,
+    )
+
+    response = await client.get("/reservas/mias", headers=make_auth_headers(tourist))
+
+    assert response.status_code == 200
+    [answer] = response.json()
+    assert set(answer) == ANSWER_KEYS
+    assert {key: answer[key] for key in ANSWER_KEYS - {"expires_at", "created_at"}} == {
+        "id": reservation.id,
+        "service_id": package.id,
+        "service_name": package.name,
+        "reservation_date": "2027-01-06",
+        "status": "confirmed",
+        "total_amount": "50000.00",
+        "party_size_snapshot": 4,
+    }
+    assert (_instant(answer["expires_at"]), _instant(answer["created_at"])) == (
+        PAST_WINDOW,
+        CREATED,
+    )
+    assert tourist.cedula not in response.text
+
+
+async def test_each_row_shows_the_name_of_its_own_package(
+    client, persist_package, persist_reservation, persist_user, make_auth_headers
+):
+    """Happy path (E1): two packages with two names; each row shows its own."""
+    tourist = await persist_user()
+    first = await persist_package(name=NAMES[0])
+    second = await persist_package(name=NAMES[1])
+    in_first, in_second = [
+        await persist_reservation(
+            package, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW
+        )
+        for package, day in ((first, date(2027, 1, 6)), (second, date(2027, 1, 7)))
+    ]
+
+    response = await client.get("/reservas/mias", headers=make_auth_headers(tourist))
+
+    assert response.status_code == 200
+    shown = [(item["id"], item["service_id"], item["service_name"]) for item in response.json()]
+    assert shown == [(in_first.id, first.id, NAMES[0]), (in_second.id, second.id, NAMES[1])]
+
+
+async def test_an_inactive_package_or_one_in_the_recycle_bin_still_gives_its_name(
+    client, persist_package, persist_reservation, persist_user, make_auth_headers
+):
+    """Edge case (E1): the name is the package's current one, whatever the package's state."""
+    tourist = await persist_user()
+    inactive = await persist_package(name=NAMES[1], is_available=False)
+    binned = await persist_package(name=NAMES[2], deleted_at=NOW - timedelta(days=1))
+    for package, day in ((inactive, date(2027, 1, 6)), (binned, date(2027, 1, 7))):
+        await persist_reservation(
+            package, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW
+        )
+
+    response = await client.get("/reservas/mias", headers=make_auth_headers(tourist))
+
+    assert response.status_code == 200
+    assert [item["service_name"] for item in response.json()] == [NAMES[1], NAMES[2]]
+
+
+async def test_the_expired_group_shows_the_real_status(
+    client, persist_package, persist_reservation, persist_user, make_auth_headers, db_session
+):
+    """Edge case (A8): an ended pending reservation answers expired; its row stays pending."""
+    tourist = await persist_user()
+    ended = await persist_reservation(
+        await persist_package(), tourist, day=date(2027, 1, 6), expires_at=NOW
+    )
+
+    response = await client.get(
+        "/reservas/mias", params={"group": "expired"}, headers=make_auth_headers(tourist)
+    )
+
+    assert response.status_code == 200
+    assert [(item["id"], item["status"]) for item in response.json()] == [(ended.id, "expired")]
+    await db_session.refresh(ended)
+    assert ended.status is PENDING
+
+
+async def test_without_a_group_the_upcoming_ones_answer(client, one_of_each, make_auth_headers):
+    """Edge case (C12): the group defaults to upcoming, as the sources put them first."""
+    headers = make_auth_headers(one_of_each["tourist"])
+
+    default = await client.get("/reservas/mias", headers=headers)
+    upcoming = await client.get("/reservas/mias", params={"group": "upcoming"}, headers=headers)
+
+    assert default.status_code == upcoming.status_code == 200
+    assert default.json() == upcoming.json()
+    ids = one_of_each["ids"]
+    assert [item["id"] for item in default.json()] == [ids["today"], ids["january"]]
+
+
+async def test_a_tourist_reads_only_their_own_whatever_the_query(
+    client, one_of_each, persist_user, make_auth_headers
+):
+    """Unhappy path (D3): another tourist gets an empty page in every group."""
+    stranger = await persist_user()
+
+    for group in ReservationGroup:
+        response = await client.get(
+            "/reservas/mias",
+            params={"group": group.value, "limit": 100},
+            headers=make_auth_headers(stranger),
+        )
+        assert (response.status_code, response.json()) == (200, [])
+
+
+async def test_limit_and_offset_cut_the_page(client, one_of_each, make_auth_headers):
+    """Happy path: the second page of one holds the second upcoming reservation."""
+    response = await client.get(
+        "/reservas/mias",
+        params={"limit": 1, "offset": 1},
+        headers=make_auth_headers(one_of_each["tourist"]),
+    )
+
+    assert response.status_code == 200
+    assert [item["id"] for item in response.json()] == [one_of_each["ids"]["january"]]
+
+
+@pytest.mark.parametrize(
+    ("params", "raw_field"),
+    [
+        pytest.param({"group": "proximas"}, "group", id="unknown-group"),
+        pytest.param({"limit": 0}, "limit", id="limit-zero"),
+        pytest.param({"limit": 101}, "limit", id="limit-over-100"),
+        pytest.param({"offset": -1}, "offset", id="negative-offset"),
+    ],
+)
+async def test_a_malformed_query_answers_422(
+    client, persist_user, make_auth_headers, params: dict, raw_field: str
+):
+    """Unhappy path: the group and the page are the DTO's to judge."""
+    response = await client.get(
+        "/reservas/mias", params=params, headers=make_auth_headers(await persist_user())
+    )
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]
+
+
+def test_the_contract_publishes_an_optional_group_and_page() -> None:
+    """The OpenAPI of the route: three optional query parameters and the four groups."""
+    operation = app.openapi()["paths"]["/reservas/mias"]["get"]
+
+    query = {p["name"]: p["required"] for p in operation["parameters"] if p["in"] == "query"}
+    assert query == {"group": False, "limit": False, "offset": False}
+    schemas = app.openapi()["components"]["schemas"]
+    assert schemas["ReservationGroup"]["enum"] == ["upcoming", "past", "cancelled", "expired"]
+    assert set(schemas["OwnReservationResponse"]["properties"]) == ANSWER_KEYS
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index f65f8d2..4be3f97 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -56,6 +56,7 @@ PROTECTED_ROUTES: tuple[ProtectedRoute, ...] = (
     ProtectedRoute("DELETE", "/usuarios/{cedula}", "user"),
     ProtectedRoute("PATCH", "/usuarios/{cedula}", "user", _EMPTY_BODY),
     ProtectedRoute("POST", "/reservas/", "tourist", _EMPTY_BODY),
+    ProtectedRoute("GET", "/reservas/mias", "tourist"),
 )
 
 # Every route a tourist may not enter: the admin ones and the superadmin ones.
@@ -83,9 +84,10 @@ _TOURIST_PAST_USER_GUARD: dict[tuple[str, str], int] = {
 }
 
 # What each tourist route answers a tourist once its guard lets them through, with the table's
-# body: validation's 422 for the empty body.
+# body: validation's 422 for the empty body, and the tourist's own (empty) listing.
 _TOURIST_PAST_TOURIST_GUARD: dict[tuple[str, str], int] = {
     ("POST", "/reservas/"): 422,
+    ("GET", "/reservas/mias"): 200,
 }
 
 PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
~~~~

### Anexo G — fase G (los filtros del admin)

~~~~diff
diff --git a/app/models/reservation.py b/app/models/reservation.py
index 17c1e7b..1efbc4e 100644
--- a/app/models/reservation.py
+++ b/app/models/reservation.py
@@ -56,6 +56,27 @@ class ReservationGroup(str, enum.Enum):  # noqa: UP042 (backlog D2)
     expired = "expired"
 
 
+class ReservationStatusFilter(str, enum.Enum):  # noqa: UP042 (backlog D2)
+    """What an admin filters the platform's reservations by (BE-17).
+
+    Not stored: it is how the admin's listing asks. The four statuses are the real ones
+    (ADR-0028, point 7), and live is either of the two that hold a date.
+
+    Attributes:
+        pending: Pending, within its payment window.
+        confirmed: Paid.
+        cancelled: Cancelled.
+        expired: Its payment window ended unpaid, marked expired or not.
+        live: Confirmed, or pending within its payment window.
+    """
+
+    pending = "pending"
+    confirmed = "confirmed"
+    cancelled = "cancelled"
+    expired = "expired"
+    live = "live"
+
+
 class Reservation(Base):
     """SQLAlchemy domain model for one tourist service booked on one date by one user.
 
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
index bd5b7e3..8ff5b30 100644
--- a/app/repositories/reservation_repository.py
+++ b/app/repositories/reservation_repository.py
@@ -7,7 +7,13 @@ from sqlalchemy import ColumnElement, Select, UnaryExpression, and_, func, not_,
 from sqlalchemy.ext.asyncio import AsyncSession
 from sqlalchemy.orm import selectinload
 
-from app.models.reservation import Reservation, ReservationGroup, ReservationStatus
+from app.models.reservation import (
+    Reservation,
+    ReservationGroup,
+    ReservationStatus,
+    ReservationStatusFilter,
+)
+from app.models.user import User
 
 _PENDING = ReservationStatus.pending
 
@@ -94,6 +100,43 @@ def _in_group(group: ReservationGroup, today: date, now: datetime) -> ColumnElem
     return and_(_holds_its_date(now), Reservation.reservation_date < today)
 
 
+def _in_status(status: ReservationStatusFilter, now: datetime) -> ColumnElement[bool]:
+    """Selects the reservations whose real status is the one asked for, or the live ones.
+
+    Args:
+        status: The status asked for, or live.
+        now: The current instant, in UTC.
+
+    Returns:
+        The SQL condition.
+    """
+    if status is ReservationStatusFilter.live:
+        return _holds_its_date(now)
+    if status is ReservationStatusFilter.pending:
+        return and_(Reservation.status == _PENDING, _holds_its_date(now))
+    if status is ReservationStatusFilter.expired:
+        return _expired_in_fact(now)
+    return Reservation.status == ReservationStatus(status.value)
+
+
+def _created_within(since: datetime | None, before: datetime | None) -> list[ColumnElement[bool]]:
+    """Selects the reservations created in [since, before); a missing bound is no bound.
+
+    Args:
+        since: The first instant, included, in UTC.
+        before: The instant the range ends, excluded, in UTC.
+
+    Returns:
+        The SQL conditions, none when neither bound is given.
+    """
+    conditions: list[ColumnElement[bool]] = []
+    if since is not None:
+        conditions.append(Reservation.created_at >= since)
+    if before is not None:
+        conditions.append(Reservation.created_at < before)
+    return conditions
+
+
 def _group_order(group: ReservationGroup) -> tuple[UnaryExpression[date], UnaryExpression[int]]:
     """Orders a group: the upcoming ones soonest first, the rest latest first, the id last.
 
@@ -296,6 +339,63 @@ class ReservationRepository:
         )
         return await self._listed(stmt)
 
+    async def list_matching(
+        self,
+        now: datetime,
+        *,
+        cedula: str | None,
+        service_id: int | None,
+        status: ReservationStatusFilter | None,
+        first_day: date | None,
+        last_day: date | None,
+        created_since: datetime | None,
+        created_before: datetime | None,
+        limit: int,
+        offset: int,
+    ) -> list[ListedReservation]:
+        """Returns a page of the platform's reservations that match every filter given.
+
+        A filter left as None filters nothing. The cedula is looked up among every account, in
+        the recycle bin or not (BE-17, decision B8); one of nobody, or of an account that does
+        not book, matches nothing. Each reservation comes with its tourist, its package and its
+        real status.
+
+        Args:
+            now: The current instant, in UTC.
+            cedula: The cedula of the tourist.
+            service_id: The package.
+            status: The real status, or live.
+            first_day: The first day of the service, included.
+            last_day: The last day of the service, included.
+            created_since: The first instant of creation, included, in UTC.
+            created_before: The instant the creation range ends, excluded, in UTC.
+            limit: The most reservations to return.
+            offset: How many to skip.
+
+        Returns:
+            The reservations, newest first (by id).
+        """
+        conditions = _created_within(created_since, created_before)
+        if cedula is not None:
+            conditions.append(Reservation.user_id.in_(select(User.id).where(User.cedula == cedula)))
+        if service_id is not None:
+            conditions.append(Reservation.service_id == service_id)
+        if status is not None:
+            conditions.append(_in_status(status, now))
+        if first_day is not None:
+            conditions.append(Reservation.reservation_date >= first_day)
+        if last_day is not None:
+            conditions.append(Reservation.reservation_date <= last_day)
+        stmt = (
+            select(Reservation, _window_ended(now))
+            .options(selectinload(Reservation.user), selectinload(Reservation.service))
+            .where(*conditions)
+            .order_by(Reservation.id.desc())
+            .limit(limit)
+            .offset(offset)
+        )
+        return await self._listed(stmt)
+
     async def _listed(self, stmt: Select[tuple[Reservation, bool]]) -> list[ListedReservation]:
         """Runs a listing and gives each reservation its real status.
 
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
index 5e1aab6..1d5f168 100644
--- a/app/services/reservation_service.py
+++ b/app/services/reservation_service.py
@@ -1,6 +1,6 @@
 """Reservations: booked by a tourist (BE-70; ADR-0028 to ADR-0030) and read (BE-17; ADR-0031)."""
 
-from datetime import date, timedelta
+from datetime import UTC, date, datetime, time, timedelta
 from typing import Any
 
 from sqlalchemy.exc import IntegrityError
@@ -14,7 +14,12 @@ from app.core.exceptions import (
     UnpaidReservationsCooldownError,
 )
 from app.models.audit import AuditAction
-from app.models.reservation import Reservation, ReservationGroup, ReservationStatus
+from app.models.reservation import (
+    Reservation,
+    ReservationGroup,
+    ReservationStatus,
+    ReservationStatusFilter,
+)
 from app.models.service import TouristService
 from app.models.user import User
 from app.repositories.reservation_repository import ListedReservation, ReservationRepository
@@ -40,6 +45,38 @@ def _expired_change() -> dict[str, Any]:
     return {"status": {"old": "pending", "new": "expired"}}
 
 
+def _midnight_in_colombia(day: date) -> datetime:
+    """Returns the instant, in UTC, at which a day starts in Colombia (UTC-5 fixed, ADR-0027).
+
+    Args:
+        day: A calendar date in Colombia.
+
+    Returns:
+        Its first instant, in UTC, the zone every stored instant is in.
+    """
+    return datetime.combine(day, time.min, availability_rules.COLOMBIA_TZ).astimezone(UTC)
+
+
+def _creation_bounds(
+    first: date | None, last: date | None
+) -> tuple[datetime | None, datetime | None]:
+    """Turns a range of creation days in Colombia into instants in UTC: [since, before).
+
+    Whoever filters "created on 13 December" thinks of the day in Colombia (BE-17, decision
+    B15): from 00:00 of the 13th to 00:00 of the 14th in Bogotá. A missing day is no bound.
+
+    Args:
+        first: The first day of creation, included.
+        last: The last day of creation, included.
+
+    Returns:
+        The first instant, included, and the instant the range ends, excluded.
+    """
+    since = None if first is None else _midnight_in_colombia(first)
+    before = None if last is None else _midnight_in_colombia(last + timedelta(days=1))
+    return since, before
+
+
 class ReservationService:
     """Business rules of reservations. It ends its own transaction (ADR-0030)."""
 
@@ -254,3 +291,51 @@ class ReservationService:
             limit=limit,
             offset=offset,
         )
+
+    async def matching_reservations(
+        self,
+        *,
+        cedula: str | None,
+        service_id: int | None,
+        status: ReservationStatusFilter | None,
+        date_from: date | None,
+        date_to: date | None,
+        created_from: date | None,
+        created_to: date | None,
+        limit: int,
+        offset: int,
+    ) -> list[ListedReservation]:
+        """Returns a page of the platform's reservations, filtered, for an admin (BE-17).
+
+        Five optional filters, combined (decision B9): the tourist's cedula, also of an account
+        in the recycle bin (B8); the package; the real status, or live (B14); a range of days
+        of the service; and a range of days of creation, each a day in Colombia (B15). With no
+        filter, every reservation. A filter that matches nothing gives an empty page (B12).
+
+        Args:
+            cedula: The cedula of the tourist.
+            service_id: The package.
+            status: The real status, or live.
+            date_from: The first day of the service, included.
+            date_to: The last day of the service, included.
+            created_from: The first day of creation in Colombia, included.
+            created_to: The last day of creation in Colombia, included.
+            limit: The most reservations to return.
+            offset: How many to skip.
+
+        Returns:
+            The reservations with their tourist and their real status, newest first.
+        """
+        created_since, created_before = _creation_bounds(created_from, created_to)
+        return await self.reservation_repo.list_matching(
+            availability_rules.utc_now(),
+            cedula=cedula,
+            service_id=service_id,
+            status=status,
+            first_day=date_from,
+            last_day=date_to,
+            created_since=created_since,
+            created_before=created_before,
+            limit=limit,
+            offset=offset,
+        )
diff --git a/tests/test_reservation_listing.py b/tests/test_reservation_listing.py
new file mode 100644
index 0000000..2613af1
--- /dev/null
+++ b/tests/test_reservation_listing.py
@@ -0,0 +1,231 @@
+"""Tests of the platform's reservations as an admin lists them (BE-17; ADR-0028, point 7).
+
+Five optional filters that combine (decision B9): the tourist's cedula, the package, the real
+status or live (B14), the day of the service and the day of creation in Colombia (B15). The
+rules' clock is fixed at 15 Dec 2026, noon in Bogotá.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from typing import Any
+
+import pytest
+
+from app.models.reservation import ReservationStatus, ReservationStatusFilter
+from app.models.user import UserRole
+from app.services import availability_rules
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+PAST_WINDOW = NOW - timedelta(days=30)
+PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
+CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
+FIRST_NAME, SECOND_NAME = "Ruta Del Cafe", "Ruta Del Cacao"
+NO_FILTER: dict[str, Any] = {
+    "cedula": None,
+    "service_id": None,
+    "status": None,
+    "date_from": None,
+    "date_to": None,
+    "created_from": None,
+    "created_to": None,
+}
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the reservation service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+@pytest.fixture
+async def platform(persist_package, persist_reservation, persist_user) -> dict[str, Any]:
+    """Two tourists, one in the recycle bin, an admin, two packages and five reservations.
+
+    Ids grow in the order of the table: a1 < a2 < b1 < b2 < b3. The creation instants sit on
+    the edges of the days in Colombia, which start at 05:00 UTC.
+    """
+    ana = await persist_user()
+    bea = await persist_user(deleted_at=NOW - timedelta(days=1), is_active=False)
+    admin = await persist_user(role=UserRole.admin)
+    first = await persist_package(name=FIRST_NAME)
+    second = await persist_package(name=SECOND_NAME)
+    rows = {}
+    for name, tourist, package, day, status, expires_at, created_at in [
+        ("a1", ana, first, date(2027, 1, 6), CONFIRMED, PAST_WINDOW, datetime(2026, 12, 10, 10, 0)),
+        ("a2", ana, second, date(2027, 1, 7), PENDING, NOW + timedelta(minutes=10), NOW),
+        ("b1", bea, first, date(2027, 1, 8), PENDING, NOW, datetime(2026, 12, 13, 4, 59)),
+        (
+            "b2",
+            bea,
+            second,
+            date(2026, 12, 1),
+            CANCELLED,
+            PAST_WINDOW,
+            datetime(2026, 12, 13, 5, 0),
+        ),
+        ("b3", bea, first, date(2027, 1, 9), EXPIRED, PAST_WINDOW, datetime(2026, 12, 14, 4, 59)),
+    ]:
+        rows[name] = await persist_reservation(
+            package,
+            tourist,
+            day=day,
+            status=status,
+            expires_at=expires_at,
+            created_at=created_at.replace(tzinfo=UTC),
+        )
+    return {
+        "ana": ana,
+        "bea": bea,
+        "admin": admin,
+        "first": first,
+        "second": second,
+        "ids": {name: row.id for name, row in rows.items()},
+    }
+
+
+async def _names(reservation_service, platform: dict[str, Any], **filters: Any) -> list[str]:
+    """Lists with the filters given (the rest left out) and names what came back, in order."""
+    by_id = {row_id: name for name, row_id in platform["ids"].items()}
+    rows = await reservation_service.matching_reservations(
+        **{**NO_FILTER, **filters}, limit=100, offset=0
+    )
+    return [by_id[row.reservation.id] for row in rows]
+
+
+async def test_with_no_filter_every_reservation_comes_newest_first(reservation_service, platform):
+    """Happy path: no filter lists all, by id from the newest."""
+    assert await _names(reservation_service, platform) == ["b3", "b2", "b1", "a2", "a1"]
+
+
+@pytest.mark.parametrize(
+    ("whose", "names"),
+    [
+        pytest.param("ana", ["a2", "a1"], id="an-active-tourist"),
+        pytest.param("bea", ["b3", "b2", "b1"], id="a-tourist-in-the-recycle-bin"),
+        pytest.param("admin", [], id="an-admin-books-nothing"),
+    ],
+)
+async def test_the_cedula_filter_finds_the_reservations_of_its_tourist(
+    reservation_service, platform, whose: str, names: list[str]
+):
+    """Happy path and edges: the recycle bin is searched too (B8); an admin has none (B12)."""
+    cedula = platform[whose].cedula
+
+    assert await _names(reservation_service, platform, cedula=cedula) == names
+
+
+async def test_a_filter_that_names_nobody_gives_an_empty_page(reservation_service, platform):
+    """Unhappy path (B12): an unknown cedula or package is no error, just nothing."""
+    assert await _names(reservation_service, platform, cedula="9999999999") == []
+    assert await _names(reservation_service, platform, service_id=platform["second"].id + 1) == []
+
+
+async def test_the_package_filter(reservation_service, platform):
+    """Happy path: only the reservations of that package."""
+    names = await _names(reservation_service, platform, service_id=platform["first"].id)
+
+    assert names == ["b3", "b1", "a1"]
+
+
+@pytest.mark.parametrize(
+    ("status", "names"),
+    [
+        pytest.param(ReservationStatusFilter.pending, ["a2"], id="pending-means-payable"),
+        pytest.param(ReservationStatusFilter.confirmed, ["a1"], id="confirmed"),
+        pytest.param(ReservationStatusFilter.cancelled, ["b2"], id="cancelled"),
+        pytest.param(ReservationStatusFilter.expired, ["b3", "b1"], id="expired-by-the-clock"),
+        pytest.param(ReservationStatusFilter.live, ["a2", "a1"], id="live"),
+    ],
+)
+async def test_the_status_filter_reads_the_real_status(
+    reservation_service, platform, status: ReservationStatusFilter, names: list[str]
+):
+    """Edge case (B9.3, B14): b1 is pending in the column and expired by the clock."""
+    assert await _names(reservation_service, platform, status=status) == names
+
+
+async def test_each_row_shows_the_real_status_and_its_tourist(
+    reservation_service, platform, db_session
+):
+    """Edge case (A8, B13): b1 shows expired; the tourist comes loaded, in the bin or not."""
+    db_session.expunge_all()
+
+    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=100, offset=0)
+
+    by_id = {row.reservation.id: row for row in rows}
+    b1 = by_id[platform["ids"]["b1"]]
+    assert (b1.status, b1.reservation.status) == (EXPIRED, PENDING)
+    assert b1.reservation.user.cedula == platform["bea"].cedula
+    assert b1.reservation.user.deleted_at is not None
+    assert by_id[platform["ids"]["a1"]].reservation.user.deleted_at is None
+
+
+async def test_each_row_comes_with_its_own_package(reservation_service, platform, db_session):
+    """Edge case (E1): each reservation comes with its package loaded, and not another's."""
+    db_session.expunge_all()
+
+    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=100, offset=0)
+
+    shown = {row.reservation.id: row.reservation.service.name for row in rows}
+    ids = platform["ids"]
+    assert shown == {
+        ids["a1"]: FIRST_NAME,
+        ids["a2"]: SECOND_NAME,
+        ids["b1"]: FIRST_NAME,
+        ids["b2"]: SECOND_NAME,
+        ids["b3"]: FIRST_NAME,
+    }
+
+
+@pytest.mark.parametrize(
+    ("bounds", "names"),
+    [
+        pytest.param({"date_from": date(2027, 1, 7)}, ["b3", "b1", "a2"], id="only-from"),
+        pytest.param({"date_to": date(2027, 1, 7)}, ["b2", "a2", "a1"], id="only-to"),
+        pytest.param(
+            {"date_from": date(2027, 1, 7), "date_to": date(2027, 1, 8)}, ["b1", "a2"], id="both"
+        ),
+    ],
+)
+async def test_the_range_of_service_days_includes_its_ends(
+    reservation_service, platform, bounds: dict[str, date], names: list[str]
+):
+    """Happy path and edges (B15): either end alone is a range; both ends count."""
+    assert await _names(reservation_service, platform, **bounds) == names
+
+
+@pytest.mark.parametrize(
+    ("bounds", "names"),
+    [
+        pytest.param({"created_from": date(2026, 12, 13)}, ["b3", "b2", "a2"], id="from-the-13th"),
+        pytest.param({"created_to": date(2026, 12, 12)}, ["b1", "a1"], id="up-to-the-12th"),
+        pytest.param(
+            {"created_from": date(2026, 12, 13), "created_to": date(2026, 12, 13)},
+            ["b3", "b2"],
+            id="only-the-13th",
+        ),
+    ],
+)
+async def test_a_day_of_creation_is_a_day_in_colombia(
+    reservation_service, platform, bounds: dict[str, date], names: list[str]
+):
+    """Edge case (B15): 04:59 UTC of the 13th is still the 12th in Bogotá; 05:00 is the 13th."""
+    assert await _names(reservation_service, platform, **bounds) == names
+
+
+async def test_the_filters_combine(reservation_service, platform):
+    """Happy path: every filter given must match."""
+    bea, ana = platform["bea"].cedula, platform["ana"].cedula
+
+    assert await _names(
+        reservation_service, platform, cedula=bea, status=ReservationStatusFilter.expired
+    ) == ["b3", "b1"]
+    assert await _names(
+        reservation_service, platform, cedula=ana, service_id=platform["first"].id
+    ) == ["a1"]
+
+
+async def test_a_page_is_a_slice_of_the_same_order(reservation_service, platform):
+    """Happy path: limit and offset cut the newest-first order."""
+    rows = await reservation_service.matching_reservations(**NO_FILTER, limit=2, offset=1)
+
+    assert [row.reservation.id for row in rows] == [platform["ids"]["b2"], platform["ids"]["b1"]]
~~~~

### Anexo H — fase H (`GET /reservas/`)

~~~~diff
diff --git a/app/api/routers/reservation.py b/app/api/routers/reservation.py
index 54dd8a2..f72ba32 100644
--- a/app/api/routers/reservation.py
+++ b/app/api/routers/reservation.py
@@ -4,13 +4,15 @@ from typing import Annotated
 
 from fastapi import APIRouter, Depends, Query, status
 
-from app.api.dependencies import TouristDep, get_reservation_service
+from app.api.dependencies import TouristDep, get_current_admin_user, get_reservation_service
 from app.models.reservation import Reservation
 from app.repositories.reservation_repository import ListedReservation
 from app.schemas.reservation import (
+    AdminReservationResponse,
     OwnReservationResponse,
     OwnReservationsQuery,
     ReservationCreate,
+    ReservationFilters,
     ReservationResponse,
 )
 from app.services.reservation_service import ReservationService
@@ -78,3 +80,41 @@ async def list_own_reservations(
         tourist, query.group, limit=query.limit, offset=query.offset
     )
     return [_shown(OwnReservationResponse, row) for row in rows]
+
+
+@router.get(
+    "/",
+    response_model=list[AdminReservationResponse],
+    dependencies=[Depends(get_current_admin_user)],
+)
+async def list_reservations(
+    query: Annotated[ReservationFilters, Query()],
+    reservation_service: ReservationService = Depends(get_reservation_service),
+) -> list[AdminReservationResponse]:
+    """Protected endpoint: a page of the platform's reservations, filtered (BE-17).
+
+    For an admin or a superadmin; the route's admin guard is its only role check (ADR-0012,
+    point 3). Five optional filters that combine: the tourist's cedula, the package, the real
+    status or live, the days of the service and the days of creation in Colombia. Each
+    reservation shows its real status, its tourist's cedula and whether that account is in the
+    recycle bin; a filter that matches nothing answers an empty list.
+
+    Args:
+        query (ReservationFilters): The filters and the page.
+        reservation_service (ReservationService): Injected business-logic service.
+
+    Returns:
+        list[AdminReservationResponse]: The page, newest first.
+    """
+    rows = await reservation_service.matching_reservations(
+        cedula=query.cedula,
+        service_id=query.service_id,
+        status=query.status,
+        date_from=query.date_from,
+        date_to=query.date_to,
+        created_from=query.created_from,
+        created_to=query.created_to,
+        limit=query.limit,
+        offset=query.offset,
+    )
+    return [_shown(AdminReservationResponse, row) for row in rows]
diff --git a/app/main.py b/app/main.py
index 1934adc..4a3b971 100644
--- a/app/main.py
+++ b/app/main.py
@@ -60,6 +60,9 @@ async def validation_exception_handler(request: Request, exc: RequestValidationE
         "date_from": "fecha desde",
         "date_to": "fecha hasta",
         "group": "grupo",
+        "status": "estado",
+        "created_from": "creada desde",
+        "created_to": "creada hasta",
     }
 
     for error in exc.errors():
diff --git a/app/schemas/reservation.py b/app/schemas/reservation.py
index 16bdccb..4b27bee 100644
--- a/app/schemas/reservation.py
+++ b/app/schemas/reservation.py
@@ -6,7 +6,7 @@ from typing import Self
 
 from pydantic import AliasPath, BaseModel, ConfigDict, Field, model_validator
 
-from app.models.reservation import ReservationGroup, ReservationStatus
+from app.models.reservation import ReservationGroup, ReservationStatus, ReservationStatusFilter
 
 
 def _check_order(first: date | None, last: date | None) -> None:
@@ -146,3 +146,52 @@ class OwnReservationResponse(BaseModel):
     party_size_snapshot: int
     expires_at: datetime
     created_at: datetime
+
+
+class ReservationFilters(PageQuery):
+    """What an admin sends to list the platform's reservations: five optional filters (BE-17).
+
+    They combine, and none is required (decision B9). Either end of a range may come alone; a
+    range that ends before it starts is malformed: 422, as in the calendar (B15).
+
+    Attributes:
+        cedula: The cedula of the tourist, also of an account in the recycle bin.
+        service_id: The package.
+        status: A real status, or live: confirmed, or pending within its window (B14).
+        date_from: The first day of the service.
+        date_to: The last day of the service.
+        created_from: The first day of creation, a day in Colombia.
+        created_to: The last day of creation, a day in Colombia.
+    """
+
+    cedula: str | None = None
+    service_id: int | None = Field(None, gt=0)
+    status: ReservationStatusFilter | None = None
+    date_from: date | None = None
+    date_to: date | None = None
+    created_from: date | None = None
+    created_to: date | None = None
+
+    @model_validator(mode="after")
+    def check_ranges(self) -> Self:
+        """Rejects a range of service days, or of creation days, that ends before it starts."""
+        _check_order(self.date_from, self.date_to)
+        _check_order(self.created_from, self.created_to)
+        return self
+
+
+class AdminReservationResponse(OwnReservationResponse):
+    """A reservation as an admin or a superadmin lists it: whose it is, too (BE-17).
+
+    Extends OwnReservationResponse, another output DTO (backlog A9). The tourist is shown by
+    the cedula and never by the id (ADR-0028, point 13), read from the reservation's tourist,
+    which the repository loads.
+
+    Attributes:
+        cedula: The cedula of the tourist who booked it.
+        tourist_deleted_at: When that account went to the recycle bin; null while it is not
+            there (decision B13).
+    """
+
+    cedula: str = Field(validation_alias=AliasPath("user", "cedula"))
+    tourist_deleted_at: datetime | None = Field(validation_alias=AliasPath("user", "deleted_at"))
diff --git a/tests/test_reservation_listing.py b/tests/test_reservation_listing.py
index 2613af1..18cb2a2 100644
--- a/tests/test_reservation_listing.py
+++ b/tests/test_reservation_listing.py
@@ -10,6 +10,7 @@ from typing import Any
 
 import pytest
 
+from app.main import app
 from app.models.reservation import ReservationStatus, ReservationStatusFilter
 from app.models.user import UserRole
 from app.services import availability_rules
@@ -229,3 +230,159 @@ async def test_a_page_is_a_slice_of_the_same_order(reservation_service, platform
     rows = await reservation_service.matching_reservations(**NO_FILTER, limit=2, offset=1)
 
     assert [row.reservation.id for row in rows] == [platform["ids"]["b2"], platform["ids"]["b1"]]
+
+
+# --- GET /reservas/ ---
+
+ANSWER_KEYS = {
+    "id",
+    "service_id",
+    "service_name",
+    "reservation_date",
+    "status",
+    "total_amount",
+    "party_size_snapshot",
+    "expires_at",
+    "created_at",
+    "cedula",
+    "tourist_deleted_at",
+}
+
+
+@pytest.mark.parametrize("role", [UserRole.admin, UserRole.superadmin])
+async def test_an_admin_or_a_superadmin_lists_every_reservation(
+    client, platform, persist_user, make_auth_headers, role: UserRole
+):
+    """Happy path: the cedula and never the id, the real status, and the recycle bin (B13)."""
+    reader = await persist_user(role=role)
+
+    response = await client.get("/reservas/", headers=make_auth_headers(reader))
+
+    assert response.status_code == 200
+    answer = response.json()
+    assert all(set(item) == ANSWER_KEYS for item in answer)
+    ids = platform["ids"]
+    assert [item["id"] for item in answer] == [ids[n] for n in ("b3", "b2", "b1", "a2", "a1")]
+    b1, a1 = answer[2], answer[4]
+    assert (b1["status"], b1["cedula"]) == ("expired", platform["bea"].cedula)
+    assert b1["tourist_deleted_at"] is not None
+    assert (a1["status"], a1["cedula"], a1["tourist_deleted_at"]) == (
+        "confirmed",
+        platform["ana"].cedula,
+        None,
+    )
+
+
+async def test_each_row_shows_the_name_of_its_own_package(
+    client, platform, persist_user, make_auth_headers
+):
+    """Happy path (E1): two packages with two names; each row shows its own."""
+    reader = await persist_user(role=UserRole.admin)
+
+    response = await client.get("/reservas/", headers=make_auth_headers(reader))
+
+    assert response.status_code == 200
+    shown = {item["id"]: (item["service_id"], item["service_name"]) for item in response.json()}
+    ids, first, second = platform["ids"], platform["first"].id, platform["second"].id
+    assert shown == {
+        ids["a1"]: (first, FIRST_NAME),
+        ids["a2"]: (second, SECOND_NAME),
+        ids["b1"]: (first, FIRST_NAME),
+        ids["b2"]: (second, SECOND_NAME),
+        ids["b3"]: (first, FIRST_NAME),
+    }
+
+
+async def test_an_inactive_package_or_one_in_the_recycle_bin_still_gives_its_name(
+    client, persist_package, persist_reservation, persist_user, make_auth_headers
+):
+    """Edge case (E1): the name is the package's current one, whatever the package's state."""
+    tourist, reader = await persist_user(), await persist_user(role=UserRole.admin)
+    inactive = await persist_package(name=FIRST_NAME, is_available=False)
+    binned = await persist_package(name=SECOND_NAME, deleted_at=NOW - timedelta(days=1))
+    for package, day in ((inactive, date(2027, 1, 6)), (binned, date(2027, 1, 7))):
+        await persist_reservation(
+            package, tourist, day=day, status=CONFIRMED, expires_at=PAST_WINDOW
+        )
+
+    response = await client.get("/reservas/", headers=make_auth_headers(reader))
+
+    assert response.status_code == 200
+    assert [item["service_name"] for item in response.json()] == [SECOND_NAME, FIRST_NAME]
+
+
+async def test_the_query_string_carries_the_filters(
+    client, platform, persist_user, make_auth_headers
+):
+    """Happy path: cedula, status and creation day combine, as the service does."""
+    reader = await persist_user(role=UserRole.admin)
+
+    response = await client.get(
+        "/reservas/",
+        params={
+            "cedula": platform["bea"].cedula,
+            "status": "expired",
+            "created_from": "2026-12-13",
+        },
+        headers=make_auth_headers(reader),
+    )
+
+    assert response.status_code == 200
+    assert [item["id"] for item in response.json()] == [platform["ids"]["b3"]]
+
+
+@pytest.mark.parametrize(
+    ("params", "raw_field"),
+    [
+        pytest.param(
+            {"date_from": "2027-01-10", "date_to": "2027-01-05"}, "query", id="days-inverted"
+        ),
+        pytest.param(
+            {"created_from": "2026-12-13", "created_to": "2026-12-12"},
+            "query",
+            id="creation-inverted",
+        ),
+        pytest.param({"status": "vivas"}, "status", id="unknown-status"),
+        pytest.param({"service_id": 0}, "service_id", id="service-id-zero"),
+        pytest.param({"limit": 101}, "limit", id="limit-over-100"),
+    ],
+)
+async def test_a_malformed_filter_answers_422(
+    client, persist_user, make_auth_headers, params: dict, raw_field: str
+):
+    """Unhappy path (B15): the form of each filter is the DTO's to judge."""
+    reader = await persist_user(role=UserRole.admin)
+
+    response = await client.get("/reservas/", params=params, headers=make_auth_headers(reader))
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]
+
+
+def test_the_contract_publishes_five_optional_filters_and_live() -> None:
+    """The OpenAPI of the route: nine optional query parameters; live among the statuses."""
+    operation = app.openapi()["paths"]["/reservas/"]["get"]
+
+    query = {p["name"]: p["required"] for p in operation["parameters"] if p["in"] == "query"}
+    assert query == dict.fromkeys(
+        [
+            "limit",
+            "offset",
+            "cedula",
+            "service_id",
+            "status",
+            "date_from",
+            "date_to",
+            "created_from",
+            "created_to",
+        ],
+        False,
+    )
+    schemas = app.openapi()["components"]["schemas"]
+    assert schemas["ReservationStatusFilter"]["enum"] == [
+        "pending",
+        "confirmed",
+        "cancelled",
+        "expired",
+        "live",
+    ]
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index 4be3f97..3137970 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -52,6 +52,7 @@ PROTECTED_ROUTES: tuple[ProtectedRoute, ...] = (
     ProtectedRoute("DELETE", "/servicios/{service_id}", "admin"),
     ProtectedRoute("PATCH", "/servicios/{service_id}/recuperar", "admin"),
     ProtectedRoute("GET", "/auditoria/", "admin"),
+    ProtectedRoute("GET", "/reservas/", "admin"),
     ProtectedRoute("GET", "/usuarios/mi-perfil", "user"),
     ProtectedRoute("DELETE", "/usuarios/{cedula}", "user"),
     ProtectedRoute("PATCH", "/usuarios/{cedula}", "user", _EMPTY_BODY),
~~~~

### Anexo I — fase I (las cuentas de BE-18)

~~~~diff
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
index 8ff5b30..c35ff67 100644
--- a/app/repositories/reservation_repository.py
+++ b/app/repositories/reservation_repository.py
@@ -33,6 +33,24 @@ class ListedReservation(NamedTuple):
     status: ReservationStatus
 
 
+class ReservationCounts(NamedTuple):
+    """How many reservations have each real status (BE-18).
+
+    A pending reservation whose payment window ended counts as expired (ADR-0028, point 7).
+
+    Attributes:
+        pending: Pending, within their payment window.
+        confirmed: Paid.
+        cancelled: Cancelled.
+        expired: Their payment window ended unpaid, marked expired or not.
+    """
+
+    pending: int
+    confirmed: int
+    cancelled: int
+    expired: int
+
+
 def _holds_its_date(now: datetime) -> ColumnElement[bool]:
     """Selects the live reservations: confirmed, or pending within their payment window.
 
@@ -396,6 +414,35 @@ class ReservationRepository:
         )
         return await self._listed(stmt)
 
+    async def count_by_status(
+        self, now: datetime, *, created_since: datetime | None, created_before: datetime | None
+    ) -> ReservationCounts:
+        """Counts the reservations by real status, in one query (BE-18).
+
+        Each count uses the condition the admin's status filter uses, so a count and a filtered
+        listing never disagree. A missing creation bound is no bound.
+
+        Args:
+            now: The current instant, in UTC.
+            created_since: The first instant of creation, included, in UTC.
+            created_before: The instant the creation range ends, excluded, in UTC.
+
+        Returns:
+            The four counts; zero where there is none.
+        """
+        stmt = (
+            select(
+                func.count().filter(_in_status(ReservationStatusFilter.pending, now)),
+                func.count().filter(_in_status(ReservationStatusFilter.confirmed, now)),
+                func.count().filter(_in_status(ReservationStatusFilter.cancelled, now)),
+                func.count().filter(_in_status(ReservationStatusFilter.expired, now)),
+            )
+            .select_from(Reservation)
+            .where(*_created_within(created_since, created_before))
+        )
+        pending, confirmed, cancelled, expired = (await self.db.execute(stmt)).one()
+        return ReservationCounts(pending, confirmed, cancelled, expired)
+
     async def _listed(self, stmt: Select[tuple[Reservation, bool]]) -> list[ListedReservation]:
         """Runs a listing and gives each reservation its real status.
 
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
index 1d5f168..2ff5747 100644
--- a/app/services/reservation_service.py
+++ b/app/services/reservation_service.py
@@ -22,7 +22,11 @@ from app.models.reservation import (
 )
 from app.models.service import TouristService
 from app.models.user import User
-from app.repositories.reservation_repository import ListedReservation, ReservationRepository
+from app.repositories.reservation_repository import (
+    ListedReservation,
+    ReservationCounts,
+    ReservationRepository,
+)
 from app.repositories.service_repository import ServiceRepository
 from app.repositories.unit_of_work import UnitOfWork
 from app.schemas.reservation import ReservationCreate
@@ -339,3 +343,26 @@ class ReservationService:
             limit=limit,
             offset=offset,
         )
+
+    async def counts_by_status(
+        self, created_from: date | None, created_to: date | None
+    ) -> ReservationCounts:
+        """Counts the platform's reservations by real status, for an admin (BE-18).
+
+        Before payments exist none is paid: in practice it tells live unpaid ones from expired
+        ones (decision B2). A pending reservation whose payment window ended counts as expired.
+        The optional period is a range of days of creation in Colombia, as in the listing.
+
+        Args:
+            created_from: The first day of creation in Colombia, included.
+            created_to: The last day of creation in Colombia, included.
+
+        Returns:
+            The four counts.
+        """
+        created_since, created_before = _creation_bounds(created_from, created_to)
+        return await self.reservation_repo.count_by_status(
+            availability_rules.utc_now(),
+            created_since=created_since,
+            created_before=created_before,
+        )
diff --git a/tests/test_reservation_counts.py b/tests/test_reservation_counts.py
new file mode 100644
index 0000000..d0e8f5b
--- /dev/null
+++ b/tests/test_reservation_counts.py
@@ -0,0 +1,102 @@
+"""Tests of the reservations counted by real status (BE-18; ADR-0028, point 7).
+
+The first part of the metrics, the one that needs no payment (decision B2): a pending
+reservation whose payment window ended counts as expired. The rules' clock is fixed at 15 Dec
+2026, noon in Bogotá; a day of creation is a day in Colombia, which starts at 05:00 UTC.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from typing import Any
+
+import pytest
+
+from app.models.reservation import ReservationStatus
+from app.repositories.reservation_repository import ReservationCounts
+from app.services import availability_rules
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+PAST_WINDOW = NOW - timedelta(days=30)
+PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
+CANCELLED, EXPIRED = ReservationStatus.cancelled, ReservationStatus.expired
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the reservation service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+@pytest.fixture
+async def seven(persist_package, persist_reservation, persist_user) -> dict[str, Any]:
+    """Seven reservations of four tourists, created on the edges of the days in Colombia.
+
+    By real status: one pending, one confirmed, two cancelled and three expired, two of them
+    still pending in the column.
+    """
+    package = await persist_package()
+    rows = {}
+    for name, day, status, expires_at, created_at in [
+        ("payable", 1, PENDING, NOW + timedelta(minutes=10), datetime(2026, 12, 15, 16, 55)),
+        ("paid", 2, CONFIRMED, PAST_WINDOW, datetime(2026, 12, 10, 10, 0)),
+        ("ended-now", 3, PENDING, NOW, datetime(2026, 12, 13, 4, 59)),
+        ("cancelled-13th", 4, CANCELLED, PAST_WINDOW, datetime(2026, 12, 13, 5, 0)),
+        ("ended-earlier", 5, PENDING, NOW - timedelta(hours=1), datetime(2026, 12, 14, 4, 59)),
+        ("marked-expired", 6, EXPIRED, PAST_WINDOW, datetime(2026, 12, 1, 12, 0)),
+        ("cancelled-15th", 7, CANCELLED, PAST_WINDOW, datetime(2026, 12, 15, 12, 0)),
+    ]:
+        rows[name] = await persist_reservation(
+            package,
+            await persist_user(),
+            day=date(2027, 1, day),
+            status=status,
+            expires_at=expires_at,
+            created_at=created_at.replace(tzinfo=UTC),
+        )
+    return rows
+
+
+async def test_every_reservation_counts_once_by_its_real_status(reservation_service, seven):
+    """Happy path (B2): the two pending ones whose window ended count as expired."""
+    counts = await reservation_service.counts_by_status(None, None)
+
+    assert counts == ReservationCounts(pending=1, confirmed=1, cancelled=2, expired=3)
+    assert sum(counts) == len(seven)
+
+
+async def test_with_no_reservation_every_count_is_zero(reservation_service):
+    """Edge case: the four counts are there, at zero."""
+    counts = await reservation_service.counts_by_status(None, None)
+
+    assert counts == ReservationCounts(pending=0, confirmed=0, cancelled=0, expired=0)
+
+
+@pytest.mark.parametrize(
+    ("created_from", "created_to", "expected"),
+    [
+        pytest.param(date(2026, 12, 13), None, (1, 0, 2, 1), id="from-the-13th"),
+        pytest.param(None, date(2026, 12, 12), (0, 1, 0, 2), id="up-to-the-12th"),
+        pytest.param(date(2026, 12, 13), date(2026, 12, 13), (0, 0, 1, 1), id="only-the-13th"),
+        pytest.param(date(2027, 1, 1), None, (0, 0, 0, 0), id="a-period-with-none"),
+    ],
+)
+async def test_the_period_is_a_range_of_creation_days_in_colombia(
+    reservation_service,
+    seven,
+    created_from: date | None,
+    created_to: date | None,
+    expected: tuple[int, int, int, int],
+):
+    """Edge case (C9): 04:59 UTC of the 13th is the 12th in Bogotá; 05:00 is the 13th."""
+    counts = await reservation_service.counts_by_status(created_from, created_to)
+
+    assert counts == ReservationCounts(*expected)
+
+
+async def test_counting_writes_nothing(reservation_service, seven, db_session):
+    """Edge case: the count reads the clock; the rows stay as they were stored."""
+    await reservation_service.counts_by_status(None, None)
+    await db_session.rollback()
+
+    for name in ("ended-now", "ended-earlier"):
+        await db_session.refresh(seven[name])
+        assert seven[name].status is PENDING
~~~~

### Anexo J — fase J (`GET /reservas/por-estado`)

~~~~diff
diff --git a/app/api/routers/reservation.py b/app/api/routers/reservation.py
index f72ba32..7de8df9 100644
--- a/app/api/routers/reservation.py
+++ b/app/api/routers/reservation.py
@@ -9,8 +9,10 @@ from app.models.reservation import Reservation
 from app.repositories.reservation_repository import ListedReservation
 from app.schemas.reservation import (
     AdminReservationResponse,
+    CreationPeriod,
     OwnReservationResponse,
     OwnReservationsQuery,
+    ReservationCountsResponse,
     ReservationCreate,
     ReservationFilters,
     ReservationResponse,
@@ -118,3 +120,29 @@ async def list_reservations(
         offset=query.offset,
     )
     return [_shown(AdminReservationResponse, row) for row in rows]
+
+
+@router.get(
+    "/por-estado",
+    response_model=ReservationCountsResponse,
+    dependencies=[Depends(get_current_admin_user)],
+)
+async def count_reservations_by_status(
+    query: Annotated[CreationPeriod, Query()],
+    reservation_service: ReservationService = Depends(get_reservation_service),
+) -> ReservationCountsResponse:
+    """Protected endpoint: how many reservations have each real status (BE-18).
+
+    For an admin or a superadmin; the route's admin guard is its only role check. A pending
+    reservation whose payment window ended counts as expired. The optional period is a range of
+    days of creation in Colombia.
+
+    Args:
+        query (CreationPeriod): The period, if any.
+        reservation_service (ReservationService): Injected business-logic service.
+
+    Returns:
+        ReservationCountsResponse: The four counts.
+    """
+    counts = await reservation_service.counts_by_status(query.created_from, query.created_to)
+    return ReservationCountsResponse.model_validate(counts._asdict())
diff --git a/app/schemas/reservation.py b/app/schemas/reservation.py
index 4b27bee..7efd924 100644
--- a/app/schemas/reservation.py
+++ b/app/schemas/reservation.py
@@ -195,3 +195,44 @@ class AdminReservationResponse(OwnReservationResponse):
 
     cedula: str = Field(validation_alias=AliasPath("user", "cedula"))
     tourist_deleted_at: datetime | None = Field(validation_alias=AliasPath("user", "deleted_at"))
+
+
+class CreationPeriod(BaseModel):
+    """The period the counts by status are asked for: days of creation in Colombia (BE-18).
+
+    Both ends are optional and either may come alone; without them, every reservation counts.
+    A period that ends before it starts is malformed: 422, as in the listing (decision B15).
+
+    Attributes:
+        created_from: The first day of creation, a day in Colombia.
+        created_to: The last day of creation, a day in Colombia.
+    """
+
+    created_from: date | None = None
+    created_to: date | None = None
+
+    @model_validator(mode="after")
+    def check_order(self) -> Self:
+        """Rejects a period that ends before it starts."""
+        _check_order(self.created_from, self.created_to)
+        return self
+
+
+class ReservationCountsResponse(BaseModel):
+    """How many reservations have each real status (BE-18).
+
+    The four are always there, zero included. A pending reservation whose payment window ended
+    counts as expired (ADR-0028, point 7); before payments exist none is confirmed by the
+    application (decision B2).
+
+    Attributes:
+        pending: Pending, within their payment window.
+        confirmed: Paid.
+        cancelled: Cancelled.
+        expired: Their payment window ended unpaid.
+    """
+
+    pending: int
+    confirmed: int
+    cancelled: int
+    expired: int
diff --git a/tests/test_reservation_counts.py b/tests/test_reservation_counts.py
index d0e8f5b..9b83816 100644
--- a/tests/test_reservation_counts.py
+++ b/tests/test_reservation_counts.py
@@ -10,7 +10,9 @@ from typing import Any
 
 import pytest
 
+from app.main import app
 from app.models.reservation import ReservationStatus
+from app.models.user import UserRole
 from app.repositories.reservation_repository import ReservationCounts
 from app.services import availability_rules
 
@@ -100,3 +102,78 @@ async def test_counting_writes_nothing(reservation_service, seven, db_session):
     for name in ("ended-now", "ended-earlier"):
         await db_session.refresh(seven[name])
         assert seven[name].status is PENDING
+
+
+# --- GET /reservas/por-estado ---
+
+
+@pytest.mark.parametrize("role", [UserRole.admin, UserRole.superadmin])
+async def test_an_admin_or_a_superadmin_reads_the_counts(
+    client, seven, persist_user, make_auth_headers, role: UserRole
+):
+    """Happy path: the four real statuses, every reservation once."""
+    reader = await persist_user(role=role)
+
+    response = await client.get("/reservas/por-estado", headers=make_auth_headers(reader))
+
+    assert response.status_code == 200
+    assert response.json() == {"pending": 1, "confirmed": 1, "cancelled": 2, "expired": 3}
+
+
+async def test_the_period_goes_in_the_query_string(client, seven, persist_user, make_auth_headers):
+    """Happy path: the period of creation, from the 13th in Colombia."""
+    reader = await persist_user(role=UserRole.admin)
+
+    response = await client.get(
+        "/reservas/por-estado",
+        params={"created_from": "2026-12-13"},
+        headers=make_auth_headers(reader),
+    )
+
+    assert response.status_code == 200
+    assert response.json() == {"pending": 1, "confirmed": 0, "cancelled": 2, "expired": 1}
+
+
+async def test_with_no_reservation_the_four_counts_answer_zero(
+    client, persist_user, make_auth_headers
+):
+    """Edge case: the four keys always, so the client draws them all."""
+    reader = await persist_user(role=UserRole.admin)
+
+    response = await client.get("/reservas/por-estado", headers=make_auth_headers(reader))
+
+    assert response.status_code == 200
+    assert response.json() == {"pending": 0, "confirmed": 0, "cancelled": 0, "expired": 0}
+
+
+@pytest.mark.parametrize(
+    ("params", "raw_field"),
+    [
+        pytest.param(
+            {"created_from": "2026-12-13", "created_to": "2026-12-12"}, "query", id="inverted"
+        ),
+        pytest.param({"created_to": "diciembre"}, "created_to", id="no-date"),
+    ],
+)
+async def test_a_malformed_period_answers_422(
+    client, persist_user, make_auth_headers, params: dict, raw_field: str
+):
+    """Unhappy path (B15): the period's form is the DTO's to judge."""
+    reader = await persist_user(role=UserRole.admin)
+
+    response = await client.get(
+        "/reservas/por-estado", params=params, headers=make_auth_headers(reader)
+    )
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == [raw_field]
+
+
+def test_the_contract_publishes_an_optional_period_and_four_counts() -> None:
+    """The OpenAPI of the route: two optional dates in, four integers out."""
+    operation = app.openapi()["paths"]["/reservas/por-estado"]["get"]
+
+    query = {p["name"]: p["required"] for p in operation["parameters"] if p["in"] == "query"}
+    assert query == {"created_from": False, "created_to": False}
+    answer = app.openapi()["components"]["schemas"]["ReservationCountsResponse"]
+    assert answer["required"] == ["pending", "confirmed", "cancelled", "expired"]
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index 3137970..0e92c9c 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -53,6 +53,7 @@ PROTECTED_ROUTES: tuple[ProtectedRoute, ...] = (
     ProtectedRoute("PATCH", "/servicios/{service_id}/recuperar", "admin"),
     ProtectedRoute("GET", "/auditoria/", "admin"),
     ProtectedRoute("GET", "/reservas/", "admin"),
+    ProtectedRoute("GET", "/reservas/por-estado", "admin"),
     ProtectedRoute("GET", "/usuarios/mi-perfil", "user"),
     ProtectedRoute("DELETE", "/usuarios/{cedula}", "user"),
     ProtectedRoute("PATCH", "/usuarios/{cedula}", "user", _EMPTY_BODY),
~~~~

### Anexo K — fase K (README)

~~~~diff
diff --git a/README.es.md b/README.es.md
index a00499c..9fd54bb 100644
--- a/README.es.md
+++ b/README.es.md
@@ -168,6 +168,7 @@ docker-compose exec web alembic upgrade head
 * **`POST /usuarios/login`**: Retorna HTTP 403 si el usuario está inactivo, o HTTP 401 si las credenciales son inválidas.
 * **`POST /usuarios/reenviar-verificacion`**: Pide un nuevo enlace de verificación; responde siempre 200 con el mismo cuerpo.
 * **`GET /servicios/`**: Catálogo público (omite automáticamente los servicios borrados lógicamente mediante filtros del ORM).
+* **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: Los días del rango en que se puede reservar un paquete, como una lista de fechas. Los días anteriores a su antelación o a más de 365 días se omiten, no se rechazan; un paquete inactivo, o sin ningún día libre, responde `[]`; uno en la papelera, 404; un rango que termina antes de empezar, 422. Solo lee (ADR-0031).
 
 **Ejemplo de Payload (`/usuarios/registro`):**
 
@@ -234,6 +235,12 @@ docker-compose exec web alembic upgrade head
 
 La respuesta (201) es la reserva `pending`, con la `cedula` del turista, el precio y el tamaño del grupo del paquete congelados y `expires_at`, el instante (UTC) en que vence su plazo para pagar; la duración del plazo es el ajuste `RESERVATION_PAYMENT_MINUTES`. La fecha debe cumplir la antelación del paquete (1 día) y estar como mucho a 365 días, en hora de Colombia (400). Un paquete en la papelera responde 404, igual que uno que no existe. El paquete debe estar activo y ofrecer la fecha; un turista tiene una sola reserva sin pagar a la vez; quien dejó vencer `UNPAID_RESERVATIONS_LIMIT` reservas sin pagar en las últimas `UNPAID_RESERVATIONS_WINDOW_HOURS` horas espera; una fecha que ocupa otra reserva viva está tomada (todos 409, ADR-0029). `PUT /servicios/{id}` responde además `reservations_left_outside`: las reservas vivas, de hoy en adelante, en fechas que el paquete ya no ofrece (ADR-0028).
 
+* **`GET /reservas/mias?group=upcoming&limit=20&offset=0`**: Las reservas de quien llama, por grupo (Solo Turistas): `upcoming` (el valor por defecto) y `past` son las vivas según su día en Colombia; `cancelled` y `expired`, las que no ocurrieron.
+* **`GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31`**: Las reservas de la plataforma, de la más nueva a la más antigua, con cinco filtros opcionales que se combinan: `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` o `live`), el día del servicio (`date_from`, `date_to`) y el día de creación (`created_from`, `created_to`) (Solo Admins/Superadmins). Un filtro que no se usa no se envía: vacío responde 422, y `cedula` vacía, `[]`.
+* **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: Cuántas reservas hay en cada estado; sin período, todas (Solo Admins/Superadmins).
+
+Todo listado y todo conteo muestra el estado real: una reserva `pending` cuyo plazo para pagar terminó es `expired`, la haya marcado ya una creación o no (ADR-0028). Los listados se paginan con `limit` (20 por defecto, de 1 a 100) y `offset`. Cada reserva lleva `service_id` y `service_name`, el nombre actual del paquete, también si está inactivo o en la papelera; el listado del admin muestra además la `cedula` de cada turista y `tourist_deleted_at`, nunca el id de la cuenta; un filtro que no encuentra nada responde `[]`. Un día de creación es un día de Colombia, y un rango que termina antes de empezar responde 422.
+
 ---
 
 ## Seguridad y Notas Críticas
diff --git a/README.md b/README.md
index 63935ab..c148815 100644
--- a/README.md
+++ b/README.md
@@ -171,6 +171,7 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 * **`POST /usuarios/login`**: Returns HTTP 403 if the user is inactive or HTTP 401 for invalid credentials.
 * **`POST /usuarios/reenviar-verificacion`**: Asks for a new verification link; always answers 200 with the same body.
 * **`GET /servicios/`**: Public catalog (automatically omits soft-deleted services via ORM filters).
+* **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: The days of the range a package can be booked on, as a list of dates. Days before its lead time or more than 365 days ahead are left out, not refused; an inactive package, or one with no free day, answers `[]`; a package in the recycle bin answers 404; a range that ends before it starts, 422. It only reads (ADR-0031).
 
 **Payload Example (`/usuarios/registro`):**
 
@@ -237,6 +238,12 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 
 The answer (201) is the `pending` reservation, with the tourist's `cedula`, the package's price and party size frozen, and `expires_at`, the instant (UTC) its payment window ends; the window's length is the `RESERVATION_PAYMENT_MINUTES` setting. The date must be past the package's lead time (1 day) and at most 365 days ahead, in Colombian time (400). A package in the recycle bin answers 404, as one that does not exist. The package must be active and offer the date; a tourist holds one unpaid reservation at a time; one who let `UNPAID_RESERVATIONS_LIMIT` reservations expire unpaid within `UNPAID_RESERVATIONS_WINDOW_HOURS` hours waits; a date held by another live reservation is taken (all 409, ADR-0029). `PUT /servicios/{id}` also answers `reservations_left_outside`: the live reservations, from today on, on dates the package no longer offers (ADR-0028).
 
+* **`GET /reservas/mias?group=upcoming&limit=20&offset=0`**: The caller's own reservations, by group (Tourists Only): `upcoming` (the default) and `past` are the live ones by their day in Colombia; `cancelled` and `expired` the ones that did not happen.
+* **`GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31`**: The platform's reservations, newest first, with five optional filters that combine: `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` or `live`), the day of the service (`date_from`, `date_to`) and the day of creation (`created_from`, `created_to`) (Admins/Superadmins Only). A filter not in use is not sent: an empty one answers 422, and an empty `cedula`, `[]`.
+* **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: How many reservations have each status; without a period, all of them (Admins/Superadmins Only).
+
+Every listing and count shows the real status: a `pending` reservation whose payment window ended is `expired`, whether or not a booking has marked it yet (ADR-0028). Listings page with `limit` (20 by default, 1 to 100) and `offset`. Each reservation carries `service_id` and `service_name`, the package's current name, also when it is inactive or in the recycle bin; the admin's listing also shows each tourist's `cedula` and `tourist_deleted_at`, never the account's id; a filter that matches nothing answers `[]`. A day of creation is a day in Colombia, and a range that ends before it starts answers 422.
+
 ---
 
 ##  Security & Critical Notes
~~~~

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador: las 4255 líneas
> de arriba no se han tocado. **E1 no aprueba el plan:** recoge lo que David confirmó y decidió el 14 dic sobre siete
> consecuencias de lo ya decidido, y lo que eligió en las propuestas P1 a P8 y en los tres puntos que el plan decide
> sin listarlos como propuesta. Va todo en una sola enmienda porque David lo pidió así (10:08: "Todo va en la misma
> enmienda que el nombre del paquete"). La aprobación va después, en su propia enmienda. El planificador enmienda en
> sitio lo que esta sección mueve y vuelve a medir (regla del retoque, README de sesiones). E1 rige sobre el cuerpo
> del plan y sobre la adenda de la verificación donde difieran.

### E1 — Lo que David confirmó y decidió el 14 dic: seis consecuencias, el nombre del paquete en los listados y las diez propuestas del plan, como las recomienda (David, 14 dic 2026, 10:05, 10:08 y 10:17; recibidas por la sesión Mentor a las 10:06, 10:17 y 10:22)

La sesión Mentor le presentó siete puntos como consecuencias de algo ya decidido, cada uno con su cita, para que
los confirmara (regla suya del 14 dic, `docs/sesiones/mentor.md`). Es su respuesta, pasada a tercera persona y sin
cambiar nada más. Las notas entre corchetes son de la sesión Mentor. El texto literal está en
`docs/bitacora/2026-12-14.md`.

**Confirmadas por David (1, 2, 3, 4, 5 y 7).** Dejan de ser propuesta en lo que dicen; lo que queda abierto de cada
propuesta va entre corchetes, y David lo elige más abajo, en "Las diez propuestas del plan".

1. **P1: lo que corrige ADR-0002 es un ADR nuevo, no un addendum** (ADR-0009, punto 3: un addendum no invierte un
   punto). [Queda de P1: si ADR-0031 recoge las reglas de las cuatro rutas, opción (a), o solo B1, opción (b).]
2. **P2: `created_at` va en un DTO de salida aparte;** `ReservationResponse` y la respuesta de `POST /reservas/` no
   cambian (adenda, C2: "sin decisión expresa suya, va un DTO aparte"). [P2 queda cerrada en su opción (a).]
3. **P5, para el paquete activo mal formado: responde `[]`** (B4; ADR-0028, punto 3: un paquete mal formado no
   ofrece ningún día). [Queda de P5: qué responde un paquete inactivo.]
4. **P7: son las cuatro cuentas por estado real,** con la `pending` caducada contada como vencida (B2). [Queda de
   P7: la ruta, quién la ve y si lleva período.]
5. **P8: el calendario cuelga de `/servicios/{id}/…` y las rutas van en español** (adenda, C12; ADR-0002, línea 72, y
   su addendum, punto 1). [Queda de P8: los nombres, el idioma de los parámetros y el grupo por defecto.]
7. **El calendario dice qué días están libres y no por qué uno está cerrado.** Si más adelante David quiere que los
   días cerrados por una reserva digan "ya reservado", no hace falta cambiar esta ruta: el cliente lo obtiene
   cruzando la respuesta con las franjas del paquete, que ya recibe en `GET /servicios/`. Un día dentro de una
   franja que no sale como libre está reservado, o no cumple la antelación, o cae fuera del horizonte. Se anota en
   la fila del cliente (FE-13) al cerrar el ítem; no es trabajo de BE-17. [Ningún Anexo cambia por este punto; el
   residual R7 del plan puede nombrarlo.]

**La 6 no se confirma como consecuencia: David la decide el 14 dic.** La sesión la había presentado así: "los
listados llevan `service_id`, no el nombre del paquete", como consecuencia de A4.

- **Decisión:** los dos listados, el del turista (`GET /reservas/mias`) y el del admin (`GET /reservas/`), llevan
  el nombre del paquete, además de `service_id`.
- **Por qué:** A4 dice cómo se pinta el identificador del paquete (`paq_001` a partir del id), no que una reserva
  se muestre sin el nombre de lo reservado. Y si el paquete se desactivó o se borró, el turista no tiene de dónde
  leerlo: el catálogo solo lista los activos (`app/repositories/service_repository.py:39`) y `GET /servicios/{id}`
  no existe.
- **Cómo:** es el nombre actual del paquete, leído por la relación, como la cédula del turista; no es una copia
  del día de la reserva. Tiene que salir también cuando el paquete está inactivo o en la papelera. Hoy la reserva
  no tiene esa relación con su paquete (`app/models/reservation.py:86` solo la tiene con el turista). El nombre
  del campo lo propone el plan. Va como enmienda al plan, medida antes de escribirse.
- **Solo el nombre** (David, 14 dic, 10:17; recibido por la sesión Mentor a las 10:22, en respuesta a su pregunta de
  si la fila dice además el estado del paquete): no. La fila no dice en qué estado está el paquete, ni en el
  listado del turista ni en el del admin. Desactivar un paquete no cancela sus reservas, y mostrar qué reservas
  vivas quedan en un paquete desactivado o borrado es de BE-71. [La fila BE-71 del backlog lleva la nota de que
  quizá necesite ese dato en la respuesta del admin. No pide medición: es lo que la sonda ya hace.]

[**Medido por la sesión Mentor antes de escribir esta enmienda** (14 dic, de las 10:07 a las 10:09; Linux, CPython
3.14.10, una copia del estado final K de los Anexos; `pytest -q --no-cov` completo y `scripts/check.py --no-tests`).
Es una sonda de cuatro cambios para saber qué mueve la decisión, no un Anexo: el dictado y su medición son del
planificador.

- **La sonda:** `service: Mapped[TouristService] = relationship()` en `Reservation`, con su import de
  `app.models.service` (que no importa `app.models.reservation`: sin ciclo); un campo en `OwnReservationResponse`
  leído con `AliasPath("service", "name")`, que `AdminReservationResponse` hereda; y
  `selectinload(Reservation.service)` en `list_of_tourist` y en `list_matching`. En la sonda el campo se llamó
  `service_name`; el nombre es propuesta del plan, no de esta enmienda.
- **Solo la relación y el campo, sin cargar el paquete en el repositorio:** `8 failed, 1220 passed, 60 warnings`.
  Caen los cuatro de las claves exactas (viñeta siguiente) y cuatro tests HTTP más, que caen solo por la carga:
  `test_the_expired_group_shows_the_real_status`, `test_without_a_group_the_upcoming_ones_answer` y
  `test_limit_and_offset_cut_the_page` (`tests/test_own_reservations.py`), y
  `test_the_query_string_carries_the_filters` (`tests/test_reservation_listing.py`). La sesión de la petición no
  tiene el paquete cargado y una sesión asíncrona no lo carga sola: un olvido de la carga en cualquiera de los
  dos listados no deja la suite en verde.
- **Con la carga en los dos listados:** `4 failed, 1224 passed, 60 warnings`. Caen los cuatro que fijan las claves
  exactas: `test_a_tourist_reads_an_upcoming_reservation_with_its_creation` y
  `test_the_contract_publishes_an_optional_group_and_page` (`tests/test_own_reservations.py`), y los dos roles de
  `test_an_admin_or_a_superadmin_lists_every_reservation` (`tests/test_reservation_listing.py`). Ningún test de
  `POST /reservas/` cae: `ReservationResponse` no se toca.
- **El nombre sale también del paquete inactivo y del que está en la papelera:** con un test desechable, un
  turista con tres reservas `confirmed` (un paquete activo, uno inactivo y uno con `deleted_at`) recibe 200 y los
  tres nombres en `GET /reservas/mias`, y un admin en `GET /reservas/`. La relación no filtra por `is_available` ni
  por `deleted_at`.
- **Las otras herramientas:** `95 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 90 source files` · `Contracts: 4 kept, 0 broken.`
- **Un límite de la fábrica del Anexo C:** `persist_package` da a todos los paquetes el mismo nombre
  (`"Ruta De Las Reservas Del Prado"`). Un test que quiera fijar que cada fila lleva el nombre de su paquete, y no
  el de otro, necesita paquetes con nombres distintos.
- **No medido por la sesión:** ningún mutante, ni el RED y el GREEN por fase, ni nada contra PostgreSQL.]

[**Lo que esta decisión mueve, para el planificador:** el Anexo A (ADR-0031 tiene que decir que los dos listados
llevan el nombre actual del paquete, leído por la relación y no copiado al reservar, también el de un paquete
inactivo o en la papelera; es texto inmutable al aceptarse); los Anexos E y G (la relación y la carga en las dos
consultas), F y H (el campo y las claves exactas de las dos respuestas y del OpenAPI), C si la fábrica cambia, y K
(los README); la decisión bloqueada 6 y el punto 11 del Análisis, si cambian; las cifras de "Qué medí", de las
fases y de la Verificación final. `POST /reservas/` y su respuesta siguen sin tocarse. El nombre del campo, con sus
alternativas, va a Propuestas.]

**Las diez propuestas del plan: David las acepta como las recomienda el plan** (David, 14 dic, 10:08; recibido por
la sesión Mentor a las 10:17). Son lo que los corchetes de arriba dejaban abierto de P1, P5, P7 y P8, más P3, P4 y
P6, y los tres puntos que el plan decide sin listarlos como propuesta. Su texto, pasado a tercera persona y sin
cambiar nada más:

1. **P1:** ADR-0031 con las reglas de las cuatro rutas. Que recoja también su decisión de hoy: los dos listados
   llevan el nombre del paquete.
2. **P3:** ningún índice en este ítem. Queda la fila que sugiere R4. David sabe que está medido solo en SQLite.
3. **P4:** `limit` 20 y `offset`; el admin, por id descendente; el turista, como lo recomienda el plan.
4. **P5:** un paquete inactivo responde `[]`. David acepta lo que declara R9.
5. **P6:** sin tope al rango.
6. **P7:** `GET /reservas/por-estado`, guard de admin, período opcional.
7. **P8:** rutas en español, parámetros y valores en inglés, `upcoming` si no se envía el grupo.
8. **Mecanismo de B8:** la subconsulta sobre `users`. Su decisión era qué ve el admin, no cómo.
9. **B13:** `tourist_deleted_at`, fecha o `null`.
10. **B16:** David acepta los fixtures `persist_package` y `reservation_service` en `tests/conftest.py`. Los cinco
    archivos con fábrica propia siguen sin tocarse.

"Todo va en la misma enmienda que el nombre del paquete, medida antes de escribirse." [Por eso va en E1 y no en una
E2.]

[**Contrastado y medido por la sesión Mentor antes de escribirlo** (14 dic, 10:19; la misma VM y el mismo entorno de
la sonda de arriba):

- **Cada punto es la opción que el plan ya implementa en sus Anexos:** P1 (a), `plan.md:165`; P3 (a), `:213`; P4
  (a), `:224`; P5 (a), `:243`; P6 (a), `:256`; P7 (a), `:267`; P8 (a), `:287`; la subconsulta, Análisis, punto 4
  (`:320`); `tourist_deleted_at`, fase H (`:688`); las tres fixtures, Análisis, punto 7 (`:345`). R4 es
  `plan.md:1089-1091` (sugerencia de fila en `B-FUTURO`, "Índices de lectura de reservas…") y R9, `:1103-1105` (un
  id de paquete inactivo responde 200 `[]` y uno que no existe, 404).
- **Ninguno de los diez dicta código nuevo:** su medición es la del estado final K de los Anexos, que la sesión
  reconstruyó y midió de las 09:37 a las 09:45 (`1228 passed, 60 warnings`; compuerta, exit 0;
  `TOTAL 1589 10 248 6 99.13%`). Sobre esa copia, a las 10:19: `persist_package`, `persist_reservation` y
  `reservation_service` están en `tests/conftest.py` (líneas 323, 363 y 401 de la copia);
  `tourist_deleted_at: datetime | None` en `app/schemas/reservation.py:193`; la subconsulta
  `Reservation.user_id.in_(select(User.id).where(User.cedula == cedula))` en
  `app/repositories/reservation_repository.py:393`; y los tests que el plan nombra para P4, P5, P6, P7 y P8
  (`test_with_no_filter_every_reservation_comes_newest_first`, `test_an_inactive_or_malformed_package_has_no_open_day`,
  `test_an_inactive_package_answers_an_empty_list`, `test_a_range_of_years_answers_the_bookable_days`,
  `test_the_period_goes_in_the_query_string`, `test_without_a_group_the_upcoming_ones_answer`): `8 passed, 1220
  deselected`.
- **Los diez con el nombre del paquete a la vez** es exactamente lo que midió la sonda de arriba, hecha sobre K.
- **No medido por la sesión:** nada contra PostgreSQL (el punto 2 lo acepta David sabiéndolo), ningún mutante y
  ninguna de las opciones no elegidas.]

[**Lo que estas diez mueven, para el planificador:** ningún Anexo de código. Texto: la línea **Estado** de la
cabecera (`plan.md:6`) y `plan.md:153` (las propuestas están elegidas; el plan sigue pendiente de aprobación);
"Propuestas", que pasa a registrar lo elegido; las frases que dependían de una elección: `plan.md:166` ("lo que
David elija en P2–P8"), `:324` ("Si David prefiere la letra de B8…"), `:801` ("si David elige el índice…"), R4
(`:1089`, "si David no lo elige") y R9 (`:1104`, "si David elige P5 (c), desaparece"); y el Anexo A, donde ADR-0031
recoge además el nombre del paquete (punto 1).]

### Hallazgos del contraste de la sesión Mentor (14 dic, 09:37–09:48), para el planificador

No son decisiones de David ni correcciones de dictado: los Anexos aplican y dan las cifras del plan. La sesión se los
dijo a David a las 09:48. El planificador resuelve cada uno o declara por qué no.

1. **El paso PG1 tiene una carrera de un minuto** (`plan.md:906-918`): crea la reserva con un plazo de un minuto y
   pide el calendario en un bloque aparte, después de anotar el id a mano. Si pasa el minuto, el calendario
   responde los cinco días y el paso parece fallar. El calendario no necesita ese id.
2. **Los pasos devuelven el `.env` a "`30` y `3`"** (`plan.md:1015`) sin que David haya anotado antes los valores que
   tenía. Ningún agente lee el `.env` (AGENTS §2): el paso tiene que pedirle a David que los anote antes de
   cambiarlos y que restaure esos.
3. **ADR-0031, decisión 5** (`plan.md:1210`): "cada día un día de Colombia (B15)" va detrás de los dos rangos, y B15
   lo dice solo del día de creación. Es texto que no se edita una vez aceptado.
4. **El bloque de entrada de los pasos** (`plan.md:872-878`: `curl -o`, `for /f`, `del`, `cls`) es nuevo y no lo ha
   corrido nadie; los demás repiten la forma de los de BE-70, que David corrió el 12 dic. La sesión lo contrastó
   solo leyendo: `TokenResponse` lleva `access_token` como primera clave, que es lo que `tokens=2 delims=:,` supone.
5. **Dos líneas del README, copiadas tal cual, responden 422** (Anexo K, `plan.md:4222-4223` y `:4247-4248`). Medido
   en una copia del estado final: `GET /reservas/?cedula=&service_id=&status=&date_from=&date_to=&created_from=&created_to=`
   → 422 con seis errores; `GET /reservas/por-estado?created_from=&created_to=` → 422 con dos. Y `?cedula=` vacía
   responde 200 `[]`, no "todas": un cliente no envía un filtro vacío (R7 puede decirlo).

### E2 — Aprobación de David, con el nombre del campo (`service_name`) y una precisión en ADR-0031, punto 3 (David, 14 dic 2026, 11:52; recibida por la sesión Mentor a las 11:54)

Literal:

~~~~
Apruebo el plan de BE-17 (David, 14 dic, 11:52), con dos cosas. Escríbelo como enmienda E2 en
"Enmiendas aprobadas", con mi texto literal.

1. P9: elijo `service_name`, la opción (a), que es la que ya implementan los Anexos.

2. Una precisión en ADR-0031, punto 3, antes de aceptarlo: que diga que los dos extremos del
   rango del calendario (`date_from` y `date_to`) son obligatorios e incluidos, y que sin uno
   la ruta responde 422. Hoy el ADR no lo dice; el código sí (`AvailabilityQuery`, en el
   Anexo D: "Both ends are included and required"). El listado del admin acepta un solo
   extremo (B15), así que la diferencia tiene que quedar escrita. Un ADR aceptado no se edita.

Contrastado por la otra sesión Mentor (14 dic, 11:40 a 11:49; Linux, CPython 3.14.10; copia
limpia de `ac3cea6` con los once Anexos del `plan.md` del árbol de trabajo): `git apply` sin
error; compuerta exit 0, `95 files already formatted`, mypy `90 source files`,
`Analyzed 65 files, 209 dependencies`, `4 kept`, `1234 passed, 60 warnings`,
`TOTAL 1592 10 248 6 99.13%`; las 10 líneas sin cubrir son las de la línea base. Midió que el
calendario sin parámetros o con uno solo responde 422. No midió nada contra PostgreSQL, ni los
mutantes del plan, ni el RED y GREEN por fase.

La precisión del punto 2 mueve solo texto del Anexo A (y la línea Estado de la cabecera). El
planificador la enmienda en sitio y vuelve a medir. `plan.md` y `progress.json` están sin
commitear: el commit va antes de la fase A.
~~~~

Las notas que siguen son de la sesión Mentor (escritas a las 11:56, hora de `date`).

1. **Qué versión aprueba.** El plan tal como volvió del planificador con E1 aplicada: las 4570 líneas anteriores a
   esta sección, sin commitear sobre `ac3cea6` al escribir E2 (sha256 de ese tramo, primeros doce: `c25546a50c6b`). La
   sección "Enmiendas aprobadas" de esa versión era idéntica a la de `ac3cea6` (`diff`, sin salida): el
   planificador no la tocó.
2. **P9 queda en (a), `service_name`** (`plan.md:356-374`). No mueve ningún Anexo: es la que implementan.
3. **La precisión de ADR-0031, punto 3, está pendiente al escribir E2.** El punto 3 que dicta el Anexo A
   (`plan.md:1336-1345`) no dice que los dos extremos del rango son obligatorios ni que están incluidos; lo dice el
   docstring de `AvailabilityQuery` en el Anexo D (`plan.md:2175`). El planificador enmienda en sitio ese punto y la
   línea Estado de la cabecera, y vuelve a medir. La frase queda en un ADR que no se edita una vez aceptado: David
   la lee en el `diff` del Anexo A antes del commit del plan.
4. **Contrastado por esta sesión antes de escribir E2** (14 dic, de las 11:54 a las 11:56; Linux, CPython 3.14.10;
   una copia `git archive` de `ac3cea6` con los once Anexos extraídos del `plan.md` del árbol de trabajo). Es una
   medición aparte de la de la otra sesión Mentor, que David cita arriba; las cifras coinciden.
   - Los once Anexos aplican en orden con `git -c core.autocrlf=false apply`, sin error; `diff -rq` contra la copia
     limpia: 19 archivos, los mismos que en la versión entregada. Comparados con `cmp` contra los de la versión
     entregada: B y D, idénticos; los otros nueve cambian.
   - `scripts/check.py` sobre el estado final: exit 0 · `95 files already formatted` · `All checks passed!` ·
     `Success: no issues found in 90 source files` · `Analyzed 65 files, 209 dependencies.` ·
     `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `TOTAL 1592 10 248 6 99.13%` ·
     `1234 passed, 60 warnings` · `Compuerta superada.`
   - Un test desechable en otra copia: `GET /servicios/{id}/disponibilidad` sin parámetros, solo con `date_from` y
     solo con `date_to` responde 422 las tres veces (`3 passed`). Lo que David pide escribir en el ADR es lo que
     el código hace.
   - **No medido por esta sesión en esta versión:** el RED y el GREEN de cada fase, los comandos de la Verificación
     final, ningún mutante, nada contra PostgreSQL, ni que "incluidos" valga en los dos extremos con un test propio
     (lo fija la suite del plan, que pasa).
5. **`<fecha>` es `14 dic 2026`.** La fase A la sustituye después de aplicar su Anexo, una vez en ADR-0031 y una en
   ADR-0002 (`plan.md:514` y `:525-529`). Con la aprobación queda aceptado ADR-0031, que escribe la fase A.
6. **El orden que deja E2:** el planificador enmienda el punto 3 y la línea Estado, y vuelve a medir; la sesión
   contrasta la vuelta (los Anexos B a K, idénticos con `cmp` a los de esta versión; el A, distinto solo en el
   punto 3; los once aplican; la compuerta); David commitea `plan.md` y `progress.json`; después, la fase A.
7. **El paso PG1 de David va después de la fase D,** con `ecotur_postgres` encendido, y su salida, literal, a la
   bitácora del día en que se corra. Las fases A, B y C no lo necesitan.
8. **La aprobación se da también en la sesión de Claude Code,** remitiendo a la línea Estado de la cabecera y a esta
   enmienda.

### E3 — Dos correcciones de texto que encontraron las auditorías de C y de I (David, 15 dic 2026, 09:08)

Literal: "ok, nos vamos con enmienda E3". Responde a la pregunta de la sesión Mentor de las 09:05: una enmienda con
las dos correcciones, o una línea en Residuales. Las notas que siguen son de la sesión Mentor (escritas a las
09:10, hora de `date`). **E3 no mueve ningún Anexo ni ninguna cifra del plan, y no vuelve al planificador:** lo
que dicta está medido por la sesión, abajo.

1. **El comando 17 de la Verificación final filtra por extensión.** Donde el plan dice
   `grep -rl "persist_reservation" tests | wc -l` (`plan.md:1185-1186`), se corre:

   ```
   grep -rl --include=*.py "persist_reservation" tests | wc -l
   ```

   Esperado: `5`, como dice el plan. Sin el filtro cuenta también los `.pyc` de `tests/__pycache__/`, que existen en
   el repo después de cualquier `pytest` (opcional de la auditoría de C, `gaps.md:111-118`).
2. **El docstring del fixture `seven` dice "four tourists" y son siete** (opcional de la auditoría de I,
   `gaps.md:755`): el bucle llama a `persist_user()` una vez por reserva (`tests/test_reservation_counts.py:46-48`).
   El texto viene del Anexo I (`plan.md:4240`); `plan.md:837` dice lo mismo en español y no se edita: E3 rige. Se
   corrige con este parche, de una línea:

~~~~diff
diff --git a/tests/test_reservation_counts.py b/tests/test_reservation_counts.py
--- a/tests/test_reservation_counts.py
+++ b/tests/test_reservation_counts.py
@@ -30,7 +30,7 @@
 
 @pytest.fixture
 async def seven(persist_package, persist_reservation, persist_user) -> dict[str, Any]:
-    """Seven reservations of four tourists, created on the edges of the days in Colombia.
+    """Seven reservations of seven tourists, created on the edges of the days in Colombia.
 
     By real status: one pending, one confirmed, two cancelled and three expired, two of them
     still pending in the column.
~~~~

   - **Cuándo:** después de la auditoría de J y antes de la fase K. Antes de J no, porque el commit de J dejaría de
     ser idéntico al Anexo J en la línea `index` de ese archivo, que es lo que el auditor compara. Después de K
     tampoco, porque la auditoría de la última fase corre la Verificación final y la compuerta, y así las corre ya
     con el texto corregido. El Anexo K solo toca los README: su commit sigue siendo idéntico al Anexo.
   - **Cómo:** el bloque se copia a un archivo fuera del repositorio y se aplica con
     `git -c core.autocrlf=false apply`, como los Anexos. No es una fase: `progress.json` no cambia. Lo aplica el
     ejecutor por mensaje directo de David, o David.
   - **Commit propio,** con este mensaje:

     ```
     test(reservations): fix the docstring of the seven fixture

     The fixture creates one tourist per reservation, seven in all; its
     docstring said four. Found by the audit of phase I (amendment E3 of
     the BE-17 plan). No test changes.
     ```
   - **Comprobación:** `grep -c "seven tourists" tests/test_reservation_counts.py` → `1`;
     `grep -rn --include=*.py "four tourists" tests app | wc -l` → `0`; y la compuerta, que no cambia de cifras.
3. **Medido por la sesión Mentor antes de escribir E3** (15 dic, de las 09:04 a las 09:10; Linux, CPython 3.14.10;
   copias del estado final de los once Anexos):
   - El parche aplica con `git apply` sobre el estado final y deja el archivo idéntico (`cmp`) al de la copia
     medida; solo cambia ese archivo (`diff -rq`).
   - `scripts/check.py` con el docstring corregido: exit 0 · `95 files already formatted` · `All checks passed!` ·
     `Success: no issues found in 90 source files` · `Analyzed 65 files, 209 dependencies.` ·
     `Contracts: 4 kept, 0 broken.` · `TOTAL 1592 10 248 6 99.13%` · `1234 passed, 60 warnings` ·
     `Compuerta superada.` Son las cifras del estado final del plan.
   - Sobre el estado de la fase I con el docstring ya corregido, el Anexo J sigue aplicando
     (`git apply --check`): el orden de arriba no es por eso, es por la línea `index`.
   - El comando 17 en esa copia, que tiene `__pycache__`: sin filtro, `10`; con `--include=*.py`, `5`.
   - **No medido:** nada en Windows ni con Git Bash; el parche no se ha aplicado sobre el árbol de David.
4. **Lo que los auditores de J y de K encontrarán:** `plan.md` deja de ser idéntico al de `15f9cf8`, por esta
   enmienda; el tramo anterior a "Enmiendas aprobadas", E1 y E2 no cambian. Entre la auditoría de J y el commit de
   K habrá un commit más, el del docstring, que no es de ninguna fase.
