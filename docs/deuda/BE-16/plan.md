# PLAN — BE-16: Cobrar una reserva por un puerto de pagos, guardar cada intento y confirmar con el aviso firmado de la pasarela

> Fuente: `docs/deuda/BE-16/verificacion.md` (confirmada; **rige su adenda del 18 dic**, de las 10:36 a las 11:31, donde
> difiera de la conclusión). Base medida: HEAD **`c06e52f`** de `item/be-16`, árbol limpio; entre la base de la
> verificación (`ad3f764`) y ese HEAD solo cambian siete archivos de `docs/`.
> **Enmendado en sitio según E1** (la última sección): P6 decidida, P13 nueva (un solo intento de pago abierto por
> reserva), los Anexos A, C, F, G, H, I y J, y todo lo medido, otra vez.
> **Estado: aprobado por David el 18 dic 2026 (18:04), con E1, E2, E3, E4 y E5 (19 dic)** (al final). Qué fases están ejecutadas lo dice `progress.json`.
> **Context7 no conectó** (`CONNECT_TIMEOUT`): ninguna API se contrastó con Context7. Lo que el plan usa de SQLAlchemy
> (`with_for_update`, `populate_existing`, `begin_nested`, `ORMExecuteState`), Alembic, Pydantic (`StrictInt`,
> `model_validate_json`) y FastAPI/Starlette (`Request.body`, `Headers`) se leyó en el código instalado del `venv/` y se
> midió en la suite y en sondas, sobre copias. Sin consultar por ninguna vía: nada más.
> ADR: **ADR-0034** (Anexo A, lo escribe la fase A), que supersede parcialmente a ADR-0002 (su primera transición).
> **Punto de corte (B8): después de la fase H.**

## Resumen para aprobación

Doce fases; el PR puede salir después de H sin deshacer nada. (A) ADR-0034. (B) Dos campos de `Settings`:
`PAYMENT_GATEWAY`, que solo admite `fake`, y `PAYMENT_EVENTS_SECRET`, obligatorio. (C) La tabla `payment_attempts`, una
fila por intento, el rechazado también, con la migración `b16d2a7c4e91`. (D) Dos excepciones: 409 y 400. (E) El puerto
`PaymentGateway` y el adaptador falso, en `app/adapters/`, una capa nueva del contrato de import-linter. (F a H) Iniciar
un pago: `POST /reservas/{reservation_id}/pagos`, solo el turista dueño, que bloquea la reserva y decide por la hora;
mientras un intento no tenga resultado, la llamada lo devuelve (200) y no crea otro (E1, punto 5).
**Corte.** (I a K) El aviso: `POST /pagos/eventos`, público y firmado, que confirma la reserva, la revive si venció con
la fecha libre (B1) o deja el pago por devolver (B2, B3), una sola vez aunque llegue dos. (L) Las tres docstrings.
Medido: 1263 → 1370 (corte) → 1413 tests; 99,15 % → 99,23 % → 99,25 %; ninguna cifra baja;
46 mutantes, 45 muertos y 1 vivo declarado (MJ6: solo PostgreSQL lo ve).
**Riesgo principal:** lo concurrente (dos avisos a la vez, el aviso contra la tarea, la fecha que toma otro) solo lo ve
PostgreSQL: tu ronda es la única prueba. Y la variable nueva es obligatoria: cada entorno necesita
`PAYMENT_EVENTS_SECRET` antes de recibir el código, o la aplicación no arranca.
**No se toca:** el adaptador de Wompi (BE-27), devolver dinero (BE-71), las cancelaciones, ninguna ruta ni respuesta que
ya exista, ni `AGENTS.md`. **P1 a P12 las decidiste en E1;** te toca aprobar P13, los puntos (a) a (g) de su punto 5:
un índice en la base, 200 con el mismo cuerpo, ninguna fila de auditoría y un intento nuevo después de cualquier
resultado.

## Qué medí y qué no

Cada dato lleva su origen: **medido** (lo corrí yo), **leído** (verificación, adenda, código o documentación) o
**deducido**.

**Dónde.** Copias `git archive HEAD` de `c06e52f` en
`C:\Users\dalde\AppData\Local\Temp\claude\s\689474993654\scratchpad\be16-e1` (ninguna de `be16`, que eran de
`277075a`): `s0` limpia; un repositorio de trabajo `old` (un `git init` propio del scratchpad, nunca el del proyecto)
que aplica los doce Anexos de `c06e52f` y los vuelve a dar byte a byte con `git diff`, y otro, `w2`, clonado de `old`
en su base, con un commit por fase de esta versión, del que salen los Anexos con `git diff`; un estado por fase (`c/sA`
a `c/sL`, cada uno un `git archive` del commit de su fase); una copia por RED (`c/rBs0`, `s0` más los tests de B, y
`c/rC` a `c/rK`: el estado anterior más los tests de la fase), una por mutante (`c/m-…`) y una por alternativa
(`c/m-ALT-…`). Nada sobre el árbol. Intérprete: `C:\projects\ecotur-asoprado\venv\Scripts\python.exe` por ruta, cwd =
la copia (CPython 3.14.3, SQLAlchemy 2.0.48, Alembic 1.18.4, aiosqlite 0.22.1, SQLite 3.50.4, FastAPI 0.135.1, Pydantic
2.12.5, Starlette 1.3.1). Una corrida a la vez. **Comprobado:** `import app` desde `s0` imprime
`…\scratchpad\be16-e1\s0\app\__init__.py`, y sin `DATABASE_URL` la copia no arranca (`Field required`): ninguna copia
tiene `.env`. **Ninguna corrida llegó a una base que no fuera SQLite en el scratchpad;** el SQL de PostgreSQL se escribió
sin base. Los estados por fase llevan ADR-0034 de antes de fijar la cifra de su alternativa 1 (una línea de `docs/`); las
dos compuertas de los Anexos, el texto final. Una corrida a la vez, con una excepción: un archivo de tests
(`tests/test_payment_service.py` en `c/m-MG6`, un segundo) corrió a la vez que MG8; MG8 se repitió solo, en otra copia,
con el mismo resultado.

**Estado final y punto de corte contra la línea base** (la de `verificacion.md`, repetida sobre `s0` con las mismas
cifras):

| | Línea base (`s0`) | Punto de corte (H) | Estado final (L) | |
|---|---|---|---|---|
| Formato (`ruff format --check`) | 102 archivos, 0 por formatear | 114, 0 | 117, 0 | +12 en el corte y +3 después (`alembic/versions` está excluido) |
| ruff | 0 errores | 0 | 0 | igual |
| mypy | 0 en 97 archivos | 0 en 109 | 0 en 112 | +12 y +3, los mismos |
| Contratos (import-linter) | 4 kept, 0 broken (67 archivos, 224 dependencias) | 4 kept (77, 274) | 4 kept (78, 281) | dos contratos cambian de alcance (fase E), ninguno se quita |
| `check_docs` | coherente | coherente | coherente | igual |
| Tests | 1263 passed, 60 avisos | 1370 passed, 61 avisos | 1413 passed, 61 avisos | +107 en el corte, +43 después; el aviso de más es S5 (un 422 nuevo, fase H) |
| Cobertura | 99,15 % (1626 sentencias, 10 sin cubrir; 250 ramas, 6 parciales) | 99,23 % (1813, 10; 266, 6) | 99,25 % (1866, 10; 278, 6) | sube; las 10 sentencias sin cubrir son las mismas de la línea base |

**Ninguna cifra baja. Ningún test se borra ni se reescribe:** el plan cambia los textos de un docstring de test
(`tests/test_reservation_counts.py:3`, fase L) y mueve una fixture de un archivo de tests a `tests/conftest.py` (fase I),
sin tocar ninguna aserción. **Respecto de la versión de `c06e52f`,** E1 reescribe cinco tests que el plan dictaba y que
el repo aún no tiene: los dos que pedían un intento nuevo en cada llamada (fases G y H) pasan a pedir el mismo; el del
segundo pago aprobado (fase J) guarda su segundo intento a mano; y dos del repositorio (fases F e I) guardan su primer
intento como rechazado, para que solo el índice que prueban pueda rechazar el segundo.

| Corrida | Comando | Resultado literal |
|---|---|---|
| Línea base (`s0`) | `scripts/check.py` | exit 0 · `102 files already formatted` · `All checks passed!` · mypy `97 source files` · `Analyzed 67 files, 224 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1263 passed, 60 warnings` · `TOTAL 1626 10 250 6 99.15%` · `Compuerta superada.` |
| A | `git grep "<fecha>"` en los dos ADR del Anexo A | 1 y 1 (la fecha la pone la fase) |
| B RED (sus tests sobre `s0`) | `pytest -q` | `8 failed, 1261 passed, 60 warnings` |
| B GREEN | `scripts/check.py` | exit 0 · `102 files` · mypy `97` · `67 files, 225 dependencies` · `4 kept` · `1269 passed, 60 warnings` · `TOTAL 1629 10 250 6 99.15%` |
| C RED | `pytest -q` | `11 failed, 1266 passed, 60 warnings, 12 errors` (las doce, en la fixture de la migración: el archivo no existe) |
| C GREEN | `scripts/check.py` | exit 0 · `104 files` · mypy `99` · `68, 231` · `4 kept` · `1289 passed, 60 warnings` · `TOTAL 1658 10 250 6 99.16%` |
| D RED | `pytest -q` | `1 error`: `ImportError: cannot import name 'InvalidPaymentEventError'` al recoger `tests/test_domain_error_handler.py` |
| D GREEN | `scripts/check.py` | exit 0 · `104` · `99` · `68, 231` · `4 kept` · `1291 passed, 60 warnings` · `TOTAL 1664 10 250 6 99.16%` |
| E RED | `pytest -q` | `1 error`: `ModuleNotFoundError: No module named 'app.adapters'` |
| E GREEN | `scripts/check.py` | exit 0 · `108` · `103` · `74, 246` · `4 kept` · `1318 passed, 60 warnings` · `TOTAL 1720 10 252 6 99.19%` |
| F RED | `pytest -q` | `1 error` (`No module named 'app.repositories.payment_repository'`); solo `tests/test_reservation_repository.py`: `9 failed, 16 passed` |
| F GREEN | `scripts/check.py` | exit 0 · `110` · `105` · `75, 249` · `4 kept` · `1333 passed, 60 warnings` · `TOTAL 1742 10 254 6 99.20%` |
| G RED | `pytest -q` | `1 error` (`No module named 'app.services.payment_service'`) |
| G GREEN | `scripts/check.py` | exit 0 · `112` · `107` · `76, 264` · `4 kept` · `1354 passed, 60 warnings` · `TOTAL 1792 10 264 6 99.22%` |
| H RED | `pytest -q` | `15 failed, 1355 passed, 60 warnings`: 10 de los 11 de la ruta (el de la reserva de otro turista pasa sin la ruta: Starlette también responde 404) y 5 del inventario |
| **H GREEN = punto de corte** | `scripts/check.py` | exit 0 · `114 files already formatted` · `All checks passed!` · mypy `109 source files` · `Analyzed 77 files, 274 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1370 passed, 61 warnings` · `TOTAL 1813 10 266 6 99.23%` · `Compuerta superada.` |
| I RED | `pytest -q` | `7 failed, 1371 passed, 61 warnings` (el octavo, `pending_attempt` sin `FOR UPDATE`, pasa ya: congela un método de F; lo mata MI3) |
| I GREEN | `scripts/check.py` | exit 0 · `114` · `109` · `77, 274` · `4 kept` · `1378 passed, 61 warnings` · `TOTAL 1818 10 266 6 99.23%` |
| J RED | `pytest -q` | `24 failed, 1378 passed, 61 warnings`: los 24, `AttributeError: 'PaymentService' object has no attribute 'handle_event'` |
| J GREEN | `scripts/check.py` | exit 0 · `115` · `110` · `77, 276` · `4 kept` · `1402 passed, 61 warnings` · `TOTAL 1854 10 278 6 99.25%` |
| K RED | `pytest -q` | `12 failed, 1401 passed, 61 warnings`: los 10 del webhook y 2 del inventario |
| K GREEN | `scripts/check.py` | exit 0 · `117` · `112` · `78, 281` · `4 kept` · `1413 passed, 61 warnings` · `TOTAL 1866 10 278 6 99.25%` |
| L RED | `grep -rniE "before payments\|needs no payment" app tests --include=*.py` (patrón 4 de la verificación) | 3 líneas |
| **L GREEN = estado final** | `scripts/check.py` y el mismo `grep` | exit 0 · `117 files already formatted` · `All checks passed!` · mypy `112 source files` · `Analyzed 78 files, 281 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1413 passed, 61 warnings` · `TOTAL 1866 10 278 6 99.25%` · `Compuerta superada.`; `grep` → 0 |
| Anexos aplicados | `git apply` de A a L, extraídos de este `plan.md`, sobre una copia limpia de `c06e52f`, con este `plan.md` y el `progress.json` dentro, y `scripts/check.py`; lo mismo de A a H, sobre otra copia limpia | los doce, extraídos de este `plan.md`, son idénticos byte a byte a los generados (B, D, E, K y L, también a los de `c06e52f`) y se aplican sin error con `git -c core.autocrlf=false apply` (en una carpeta que no es un repositorio, este Windows los escribe con CRLF, medido; en el repo manda `.gitattributes`, `eol=lf`); dejan la copia igual al estado final (`diff -rq` vacío, salvo `docs/deuda/BE-16`), y A a H solos, igual al corte. Compuerta del final: exit 0 · `117 files already formatted` · `All checks passed!` · mypy `112 source files` · `Analyzed 78 files, 281 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1413 passed, 61 warnings` · `TOTAL 1866 10 278 6 99.25%` · `Compuerta superada.`; del corte: exit 0 · `114 files already formatted` · mypy `109 source files` · `Analyzed 77 files, 274 dependencies.` · `4 kept, 0 broken` · `Documentación coherente` · `1370 passed, 61 warnings` · `TOTAL 1813 10 266 6 99.23%` · `Compuerta superada.` |
| Verificación final | comandos 1 a 17, 21 y 22, sobre el estado final, el corte y `s0` (21 con `DATABASE_URL` de SQLite); 18 es la compuerta de arriba | los valores que se dan allí; 19 y 20 usan `git` y no se corrieron (19 sale de `diff -rq` entre `s0` y cada estado) |

**Mutantes** (`pytest -q` completo, cada uno en su copia, sobre el estado de su fase; ME4 y ME5, `scripts/check.py --no-tests`):

| Mutante | Fase | Qué cambia | Resultado |
|---|---|---|---|
| MB1 | B | `payment_gateway: str` (sin `Literal`) | `3 failed, 1266 passed, 60 warnings` |
| MB2 | B | el secreto con valor por defecto `"change-me"` | `3 failed, 1266 passed, 60 warnings` |
| MB3 | B | falta `PAYMENT_EVENTS_SECRET` en `.env.example` | `2 failed, 1267 passed, 60 warnings` |
| MC1 | C | la migración crea el índice de la aprobación conservada sin `WHERE` | `4 failed, 1285 passed, 60 warnings` |
| MC2 | C | la migración olvida el CHECK de `refund_due` | `2 failed, 1287 passed, 60 warnings` |
| MC3 | C | la migración pone la clave foránea en `CASCADE` | `2 failed, 1287 passed, 60 warnings` |
| MC4 | C | `down_revision` apunta a `b80a1d4c7e29` | `1 failed, 1288 passed, 60 warnings` |
| MC5 | C | el modelo declara el índice de la aprobación conservada sin `WHERE` | `2 failed, 1287 passed, 60 warnings` |
| MC6 | C | la migración crea el índice del intento abierto sin `WHERE` | `4 failed, 1285 passed, 60 warnings` |
| MC7 | C | el modelo declara el índice del intento abierto sin `WHERE` | `2 failed, 1287 passed, 60 warnings` |
| MD1 | D | `ReservationNotPayableError` fuera de `_DOMAIN_ERROR_STATUS` | `1 failed, 1290 passed, 60 warnings` |
| MD2 | D | `InvalidPaymentEventError` → 401 | `1 failed, 1290 passed, 60 warnings` |
| ME1 | E | el adaptador no comprueba la firma | `5 failed, 1313 passed, 60 warnings` |
| ME2 | E | los centavos se leen como pesos | `7 failed, 1311 passed, 60 warnings` |
| ME3 | E | `amount_in_cents: int` (sin `StrictInt`) | `2 failed, 1316 passed, 60 warnings` |
| ME4 | E | un servicio importa el adaptador (`--no-tests`) | `Capas: api \| cli -> adapters -> services -> repositories -> models BROKEN \| Contracts: 3 kept, 1 broken. \| Compuerta NO superada: import-linter` |
| ME5 | E | el adaptador importa Starlette (`--no-tests`) | `Los servicios y los adaptadores no conocen el transporte HTTP BROKEN \| Contracts: 3 kept, 1 broken. \| Compuerta NO superada: import-linter` |
| MF1 | F | `lock` sin `with_for_update()` | `1 failed, 1332 passed, 60 warnings` |
| MF2 | F | `lock` sin `populate_existing` | `1 failed, 1332 passed, 60 warnings` |
| MF3 | F | `lock` decide si está viva por la columna | `1 failed, 1332 passed, 60 warnings` |
| MF4 | F | `pending_attempt` no filtra por estado | `2 failed, 1331 passed, 60 warnings` |
| MF5 | F | `pending_attempt` no filtra por reserva | `1 failed, 1332 passed, 60 warnings` |
| MG1 | G | no se comprueba el dueño | `2 failed, 1352 passed, 60 warnings` |
| MG2 | G | se decide por la columna (`pending`) y no por la hora | `3 failed, 1351 passed, 60 warnings` |
| MG3 | G | no se comprueba el paquete | `5 failed, 1349 passed, 60 warnings` |
| MG4 | G | no se mira la papelera | `1 failed, 1353 passed, 60 warnings` |
| MG5 | G | el puerto recibe ahora y no `expires_at` | `2 failed, 1352 passed, 60 warnings` |
| MG6 | G | se olvida el intento abierto: cada llamada crea uno | `1 failed, 1353 passed, 60 warnings` |
| MG7 | G | el intento abierto se devuelve antes de mirar si la reserva se puede pagar | `2 failed, 1352 passed, 60 warnings` |
| MG8 | G | devolver el intento abierto deja una fila de auditoría | `1 failed, 1353 passed, 60 warnings` |
| MH1 | H | la ruta con `UserDep` en vez de `TouristDep` | `2 failed, 1368 passed, 61 warnings` |
| MH2 | H | la ruta responde 200 en vez de 201 | `5 failed, 1365 passed, 61 warnings` |
| MH3 | H | la ruta responde 201 también al devolver el intento abierto | `1 failed, 1369 passed, 61 warnings` |
| MI1 | I | `lock_by_reference` sin `with_for_update()` | `1 failed, 1377 passed, 61 warnings` |
| MI2 | I | `lock_by_reference` sin `populate_existing` | `1 failed, 1377 passed, 61 warnings` |
| MI3 | I | `pending_attempt` bloquea el intento (`FOR UPDATE`) | `1 failed, 1377 passed, 61 warnings` |
| MJ1 | J | un intento con resultado se vuelve a aplicar | `1 failed, 1401 passed, 61 warnings` |
| MJ2 | J | no se compara el monto | `1 failed, 1401 passed, 61 warnings` |
| MJ3 | J | no se mira el paquete al confirmar | `5 failed, 1397 passed, 61 warnings` |
| MJ4 | J | revive una reserva cuyo día es hoy (`>=`) | `1 failed, 1401 passed, 61 warnings` |
| MJ5 | J | el `IntegrityError` del índice sube en vez de repetir | `1 failed, 1401 passed, 61 warnings` |
| MJ6 | J | repite sin `rollback()` | `1402 passed, 61 warnings` |
| MJ7 | J | confirma también una reserva ya `confirmed` | `1 failed, 1401 passed, 61 warnings` |
| MJ8 | J | un aviso `pending` se aplica | `1 failed, 1401 passed, 61 warnings` |
| MK1 | K | el webhook responde 202 | `6 failed, 1407 passed, 61 warnings` |
| MK2 | K | el webhook reescribe el cuerpo (`request.json()`) | `2 failed, 1411 passed, 61 warnings` |

**Vivo, declarado: MJ6** (repetir el aviso sin `rollback()`). En SQLite, un `UPDATE` rechazado por un índice no aborta
la transacción, y la segunda pasada funciona igual; en PostgreSQL la transacción queda abortada y cualquier sentencia
siguiente falla hasta el `ROLLBACK` (de memoria), así que el aviso respondería 500 y la pasarela lo reintentaría. Lo
prueba PG6: con MJ6, su `curl` del aviso no daría `Evento recibido.`

**Alternativas medidas** (cada una en su copia; `pytest -q` completo salvo ALT-P2b, `--no-tests`):

| Alternativa | Qué cambia | Resultado |
|---|---|---|
| ALT-P1b | P1 (b): una fila por reserva (índice único sin condición, en el modelo y la migración), sobre L | `15 failed, 1398 passed, 61 warnings` — test_migration_payment_attempts.py::test_upgrade_keeps_a_refused_attempt_next_to_the_approved_one; test_migration_payment_attempts.py::test_upgrade_admits_a_second_approval_that_waits_for_a_refund; test_migration_payment_attempts.py::test_upgrade_admits_a_pending_attempt_next_to_ones_with_a_result; test_migration_payment_attempts.py::test_postgresql_upgrade_creates_the_type_the_checks_and_the_partial_indexes |
| ALT-P2b | P2 (b): el adaptador en `app/core/` y un servicio que lo importa, sobre L (`--no-tests`) | `Contracts: 4 kept, 0 broken. \| Compuerta superada.` |
| ALT-P3b | P3 (b): 404 al aviso de un intento que no existe, sobre L | `2 failed, 1411 passed, 61 warnings` — test_payment_settlement.py::test_a_notice_of_an_attempt_nobody_started_changes_nothing; test_payment_webhook_route.py::test_a_notice_of_an_attempt_nobody_started_answers_200_and_changes_nothing |
| ALT-P4b | P4 (b): `SAVEPOINT` alrededor de la confirmación y por devolver si el índice la rechaza, sobre L | `1 failed, 1412 passed, 61 warnings` — test_payment_settlement.py::test_nothing_is_stored_when_the_audit_row_cannot_be |
| ALT-P4b2 | P4 (b2): lo mismo y `connect_args={"autocommit": False}` en el motor de la suite, sobre L | `9 failed, 1404 passed, 61 warnings` — test_fixtures_contract.py::test_be19_the_test_session_refuses_an_image_of_a_missing_package; test_fixtures_contract.py::test_be19_an_app_session_refuses_an_image_of_a_missing_package; test_fixtures_contract.py::test_be19_deleting_a_package_row_deletes_its_images_in_the_database; test_payment_repository.py::test_add_lets_the_key_refuse_an_attempt_of_no_reservation |
| ALT-P4c | P4 (c): preguntar con `holds_date` antes de confirmar, sin repetir, sobre L | `1413 passed, 61 warnings` |
| ALT-P7c | P7 (c): 403 (`AuthorizationError`) a la reserva de otro turista, sobre L | `3 failed, 1410 passed, 61 warnings` — test_payment_service.py::test_another_tourists_reservation_is_not_found[payable]; test_payment_service.py::test_another_tourists_reservation_is_not_found[expired]; test_payment_start_route.py::test_another_tourists_reservation_answers_as_one_that_does_not_exist |
| ALT-P8b | P8 (b): sin filas de auditoría para los intentos, sobre L | `22 failed, 1391 passed, 61 warnings` — test_payment_service.py::test_a_tourist_starts_an_attempt_to_pay_a_pending_reservation; test_payment_service.py::test_a_second_call_gives_back_the_attempt_that_waits_for_its_result; test_payment_service.py::test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one[declined]; test_payment_service.py::test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one[voided] |
| ALT-E1a | E1 (la opción anterior): un intento nuevo en cada llamada, sin el índice del intento abierto, sobre L | `10 failed, 1403 passed, 61 warnings` — test_migration_payment_attempts.py::test_upgrade_creates_the_table_with_its_indexes; test_migration_payment_attempts.py::test_upgrade_refuses_a_second_attempt_without_a_result; test_migration_payment_attempts.py::test_postgresql_upgrade_creates_the_type_the_checks_and_the_partial_indexes; test_migration_payment_attempts.py::test_postgresql_downgrade_drops_the_indexes_the_table_and_the_type |
| ALT-Ea2 | P13 (a2): sin el índice del intento abierto (modelo y migración): la regla, solo en el código, sobre L | `8 failed, 1405 passed, 61 warnings` — test_migration_payment_attempts.py::test_upgrade_creates_the_table_with_its_indexes; test_migration_payment_attempts.py::test_upgrade_refuses_a_second_attempt_without_a_result; test_migration_payment_attempts.py::test_postgresql_upgrade_creates_the_type_the_checks_and_the_partial_indexes; test_migration_payment_attempts.py::test_postgresql_downgrade_drops_the_indexes_the_table_and_the_type |
| ALT-Ee2 | P13 (e2): 409 mientras haya un aprobado por devolver, sobre L | `1 failed, 1412 passed, 61 warnings` — test_payment_service.py::test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one[approved-waiting-for-a-refund] |

**Sondas:**

| Qué | Resultado |
|---|---|
| `SAVEPOINT` en aiosqlite con una escritura antes (`probes/savepoint.py`) | la confirmación rechazada por el índice se deshace sola y lo demás se guarda; sin la escritura previa, no (ALT-P4b y la primera versión del Anexo I) |
| `FOR UPDATE` compilado (`select(Reservation.id).with_for_update()`) | SQLite: `SELECT reservations.id FROM reservations WHERE reservations.id = ?` (sin la cláusula); PostgreSQL: `… FOR UPDATE` |
| `alembic` en un SQLite propio con las tablas de `s0`, sellado en `b81a3e6f0c52`, con el código final | `current` → `b81a3e6f0c52` · `upgrade head` → `Running upgrade b81a3e6f0c52 -> b16d2a7c4e91, payment_attempts: every attempt to pay a reservation (BE-16)` · `check` → `No new upgrade operations detected.` · `current` → `b16d2a7c4e91 (head)` · `downgrade -1` → `Running downgrade b16d2a7c4e91 -> b81a3e6f0c52, …` · `upgrade head` otra vez · `heads` → `b16d2a7c4e91 (head)` (en el corte, lo mismo) |
| SQL de PostgreSQL, sin base (los dos tests de la migración) | subida: `CREATE TYPE payment_status AS ENUM ('pending', 'approved', 'declined', 'voided', 'error');`, la tabla con sus dos `CONSTRAINT … CHECK` y su `FOREIGN KEY … ON DELETE RESTRICT`, y los cuatro `CREATE UNIQUE INDEX`, los dos últimos con `WHERE status = 'approved' AND NOT refund_due` y con `WHERE status = 'pending'`; bajada: cuatro `DROP INDEX`, `DROP TABLE payment_attempts;` y `DROP TYPE payment_status;` |
| La línea de Python de PG3 que firma el aviso, en la copia final con las variables de la suite, sobre un archivo escrito como lo deja `echo` (JSON compacto y CRLF) | `firma.txt`: 64 caracteres hexadecimales y el salto de línea; el adaptador acepta el aviso con esa firma; sin el CRLF la firma ya no coincide (por eso `--data-binary`) |
| `check_docs.py --estado` con este `plan.md` y el `progress.json` | `BE-16: verificado → planeado → en ejecución (objetivo: Fase_A)` |

**No medido, y por qué:** (1) **Nada contra PostgreSQL:** los bloqueos `FOR UPDATE`, dos "Pagar" a la vez, dos avisos a
la vez, el aviso a la
vez que la tarea, el índice que rechaza la confirmación en PostgreSQL y las comparaciones de hora en SQL los prueba tu
ronda; sus salidas de `psql`, `docker`, `findstr`, `netstat`, `timeout` y `start /b` son de memoria y están marcadas.
Que `FOR UPDATE` llegue a PostgreSQL sí está medido: dos tests compilan la sentencia que la sesión envía con el dialecto
de PostgreSQL. (2) Los bloques de `cmd` (`set`, `set /p`, `echo … >`, `curl --data-binary`): repiten las formas de BE-70
y BE-82 y no se corrieron; la línea de Python que firma el aviso sí, en una copia con las variables de la suite.
(3) Los comandos con `git` de la Verificación final (19 y 20) y la sustitución de `<fecha>` de la fase A. (4) La skill
`test-sanitizer` y el hook de formato: los Anexos salen ya formateados con el `ruff` del `venv`. (5) El cliente (FE-13)
y el adaptador de Wompi (BE-27). (6) Context7 (arriba). (7) Las alternativas marcadas "no medida" en Propuestas.
(8) Las páginas que David pidió para E1 (Stripe, "The Payment Intents API"; Wompi, "Transacciones" y "Widget & Checkout
Web"): esta sesión no tiene con qué leer una página web; las leyó la sesión Mentor, y ADR-0034 no las cita (P13).

## Objetivo y decisiones bloqueadas

Que un turista pueda pagar su reserva por un puerto de pasarela, que cada intento quede guardado con su hora y su
resultado, y que el aviso firmado de la pasarela confirme la reserva una sola vez, o deje el pago por devolver cuando la
reserva ya no se podía pagar; todo local y sin red, con el adaptador falso.

Decidido por David; no se reabre:

1. **A1, A2:** un puerto `PaymentGateway` de dos sentidos (iniciar un pago; interpretar un evento), un `FakeAdapter`
   que también notifica, un webhook idempotente (por id de transacción y estado) y las transiciones; sin red. Fuera:
   Wompi (BE-27), cancelaciones (BE-71, BE-72), devolver dinero (BE-71), ingresos (BE-75), la consulta completa (BE-77)
   y el cliente (FE-13).
2. **A3, A11, B4:** `pending` con el pago aprobado pasa a `confirmed`; quien lee decide por la hora y no por la
   columna; iniciar un pago de una `pending` cuyo plazo terminó se rechaza aunque la columna diga `pending`.
3. **A4, A5, B2, B3:** no se paga la reserva de un paquete desactivado, en la papelera o cuya fecha salió de la franja;
   si el aviso de aprobado llega cuando la reserva ya no se podía pagar, no se confirma y el pago queda por devolver,
   con una sola excepción: B1.
4. **B1:** el aviso de aprobado de una reserva ya vencida la confirma si ninguna otra reserva viva tiene esa fecha; si
   otra la tiene, el intento queda aprobado y marcado por devolver, la reserva sigue vencida y este ítem no devuelve
   nada. Límite que el ADR declara: hasta BE-71 nadie devuelve ese pago de forma automática.
5. **A6 a A9:** cada intento queda guardado con su hora y su resultado, también el rechazado; lo que debe poder
   consultarse (si se pagó, cuándo, con qué medio, en qué momento del plazo) nace en la migración de este ítem, en una
   tabla propia; mostrarlo es BE-77.
6. **A10, B5:** el turista puede volver a pagar una `pending` mientras no venza; un intento rechazado deja la reserva
   `pending`.
7. **B6:** solo paga el turista dueño de la reserva.
8. **A12, A13:** repositorio sin `commit`, servicio con `UnitOfWork` y su auditoría dentro (ADR-0030); 409 si el rechazo
   depende del estado, 400 si de lo enviado (ADR-0029); el router arma la respuesta (ADR-0024); inventario de rutas
   (ADR-0012); cada cambio de estado deja su fila y lo que no cambia nada no deja fila (ADR-0021); la cédula y nunca el
   id (ADR-0028, punto 13); variables nuevas en `Settings`, `.env.example` y el `conftest.py` de la raíz (ADR-0013); el
   conmutador Fake/Wompi es un campo de `Settings`.
9. **B7, B8, B9:** el ADR de pagos lo dicta el plan, con el número 0034, y lo escribe una fase; un ítem, un PR, una
   ronda contra PostgreSQL y un punto de corte declarado; medición completa.
10. **E1 (18 dic, de las 14:30 a las 15:17):** P1 a P5 y P7 a P12 como las recomendó el plan; P6, sus cuatro casos por
    devolver; y una regla nueva: una reserva tiene un solo intento de pago abierto, y mientras uno no tenga resultado,
    iniciar otro pago devuelve ese mismo y no crea otro (P13).

## Propuestas (la adenda las marca "propón"; las elige David al aprobar)

Cada una con sus alternativas, lo medido y la recomendada, que es la de los Anexos. Si David elige otra, la enmienda
de aprobación dice qué cambia en los Anexos y en ADR-0034. En E1, David eligió la recomendada de P1 a P5 y de P7 a P12 y
decidió P6; P13 es nueva y propone cómo cumplir su punto 5.

### P1 — La tabla de los intentos de pago (C1)

- **(a) Recomendada — `payment_attempts`, una fila por intento** (Anexo C). Columnas: `id`; `reservation_id` (clave
  foránea, `ON DELETE RESTRICT`); `reference` (`String(64)`, única: la que la aplicación da a la pasarela); `status`
  (tipo `payment_status`: `pending`, `approved`, `declined`, `voided`, `error`); `amount` (`Numeric(10, 2)`, el
  `total_amount` congelado de la reserva); `gateway_transaction_id` (`String(64)`, única, vacía hasta el aviso);
  `payment_method` (`String(50)`, vacía hasta el aviso); `refund_due` (`Boolean`, falso al nacer: la marca de B1 a B3);
  `created_at` (la hora del intento, la pone la base); `settled_at` (la hora de su resultado). **La base garantiza:**
  una referencia y una transacción de la pasarela se guardan una vez (dos índices únicos); una reserva conserva un solo
  pago aprobado (`uq_payment_attempt_one_kept_approval`, único y parcial, `status = 'approved' AND NOT refund_due`, la
  misma condición en los dos dialectos); una reserva tiene a lo sumo un intento sin resultado
  (`uq_payment_attempt_one_pending`, único y parcial, `status = 'pending'`: P13 a); solo un aprobado puede quedar por
  devolver (`ck_payment_attempts_refund_only_if_approved`); el monto es positivo (`ck_payment_attempts_amount_positive`);
  y borrar una reserva con intentos falla (`RESTRICT`, como ADR-0026). **El código decide** qué resultado toma un
  intento, cuándo queda por devolver, y las horas. Medido: los 20 tests de la migración y del esquema congelado, y los
  mutantes MC1 a MC7. **Por qué, con las fuentes que pide A9:** Wompi, "Widget & Checkout Web" (leída entera el 18 dic):
  "For each purchase [...] you should generate a unique payment reference [...] once a reference is used for a payment
  on your account, it will not be possible to use it again": un intento nuevo es una referencia nueva, y una
  referencia es una fila. Stripe, "How PaymentIntents and SetupIntents work" (leída entera): "Create the PaymentIntent
  as soon as you know the amount to charge so Stripe can record all attempted payments", y un intento rechazado deja el
  pago listo para intentarse otra vez: los intentos son filas aparte del pago. Y el caso de A6 (10:05 rechazado, 10:20
  aprobado) necesita dos filas de la misma reserva.
- **(b) Una fila de pago por reserva, o columnas de pago en `reservations`.** Medida como un índice único sobre
  `reservation_id` sin condición (lo que garantizan las dos formas): `15 failed, 1398 passed, 61 warnings`, entre ellos el del intento rechazado seguido del aprobado (A6), los cinco de
  un intento nuevo después de un resultado (B5) y los tres de la migración que guardan dos intentos de una reserva. No guarda el
  intento rechazado junto al aprobado.
- **Nombres:** `payment_attempts` y no `payments`, porque una fila es un intento, también el que no pagó; `refund_due`,
  "se debe devolver", el estado y no la acción (la acción es BE-71).

### P2 — El puerto, el adaptador falso y el conmutador (C2)

- **(a) Recomendada** (Anexos B y E). **El puerto** es un `Protocol` en `app/services/payment_gateway.py`: lo define
  quien lo usa (el servicio), y no importa nada de afuera. `start_payment(PaymentRequest(reference, amount,
  expires_at)) -> Checkout(url)` e `interpret_event(headers: Mapping[str, str], body: bytes) -> PaymentEvent(reference,
  transaction_id, status, amount, payment_method)`, que lanza `InvalidPaymentEventError`. Síncronos: Wompi no llama a
  la red para ninguno de los dos (la firma de integridad se calcula en el servidor; el aviso llega solo), leído en las
  dos páginas de Wompi. **Los adaptadores** viven en `app/adapters/`, una capa nueva del contrato de capas entre
  `app.api | app.cli` y `app.services`; el contrato que prohíbe FastAPI y Starlette a los servicios se amplía a los
  adaptadores. Siguen siendo 4 contratos. **El adaptador falso** (`FakePaymentGateway`) no decide el resultado: quien
  simula el pago lo elige, y `notice(PaymentEvent)` arma el aviso firmado; su página es
  `https://pasarela-falsa.invalid/pagar/<referencia>` (`.invalid` no resuelve, RFC 2606, §2); el cuerpo tiene la forma
  del `transaction.updated` de Wompi, y la firma es un HMAC-SHA256 del cuerpo entero con `PAYMENT_EVENTS_SECRET`, en la
  cabecera `X-Event-Checksum` (la misma cabecera que Wompi), comparada en tiempo constante. **El conmutador** es
  `payment_gateway: Literal["fake"] = "fake"`: hoy no hay nada que elegir, pero un `.env` que diga `wompi` detiene la
  aplicación en vez de cobrar con el falso; BE-27 añade el valor y la rama en `get_payment_gateway`. **El secreto** es
  obligatorio y sin valor por defecto. Medido: ME1 a ME5, MB1 a MB3, los 27 tests del adaptador y los 6 nuevos de
  `Settings`.
- **(b) El puerto y el adaptador en `app/core/`, como `storage.py`, fuera de los contratos.** Medido con el adaptador
  copiado a `app/core/` y un servicio que lo importa: `Contracts: 4 kept, 0 broken. · Compuerta superada.`, nadie lo nota; con (a), el mismo import rompe el
  contrato de capas (ME4).
- **(c) `payment_gateway: str`.** Medido como MB1: `3 failed, 1266 passed, 60 warnings`.
- **(d) El secreto con un valor por defecto.** Medido como MB2: `3 failed, 1266 passed, 60 warnings`. Un valor por defecto es un secreto que todos
  conocen: con el falso, cualquiera confirmaría reservas sin pagar.
- **(e) Que el falso decida por una regla** (por ejemplo, rechazar los montos terminados en 13, como las tarjetas de
  prueba de una pasarela) o **firmar como Wompi** (los campos de `signature.properties`, la marca de tiempo y el
  secreto). No medidas: la regla sería una segunda regla de negocio que nadie pidió y acoplaría los tests a un número;
  la firma de Wompi es de BE-27, y la del falso solo tiene que ser una firma de verdad.

### P3 — Las rutas, y qué responde el webhook (C3)

- **(a) Recomendada** (Anexos H y K). **`POST /reservas/{reservation_id}/pagos`**, guard de turista, sin cuerpo:
  201 con `{reference, status, amount, expires_at, checkout_url}`, o 200 con el mismo cuerpo cuando devuelve el intento
  abierto (P13 c); el cliente lleva al turista a `checkout_url` y muestra `expires_at` (P12). Vive en el router de
  reservas: es un pago de una reserva. **`POST /pagos/eventos`**,
  pública: lee el cuerpo **tal como llegó** (`await request.body()`), porque la firma lo cubre (Stripe, en extracto:
  "Stripe requires the raw body of the request to perform signature verification"). Responde **200** con
  `{"success": true, "message": "Evento recibido."}` a todo aviso firmado: el nuevo, el repetido, el de un intento que
  no existe y el de una transacción que no terminó, porque Wompi solo da por entregado un 200 y reintenta lo demás a los
  30 minutos, a las 3 horas y a las 24 horas (leído). **400** a uno sin firma válida o ilegible, sin escribir nada
  (Stripe, en extracto: su ejemplo responde 400 a una firma inválida; ADR-0029: depende de lo enviado). **Cómo se sabe
  que viene de la pasarela:** solo por la firma, con un secreto que nadie más tiene; sin lista de IP (límite declarado).
  Medido: los 10 tests del webhook y los 11 de la ruta de iniciar, el inventario, y MH1 a MH3, MK1, MK2.
- **(b) 404 al aviso de un intento que no existe.** Medido: `2 failed, 1411 passed, 61 warnings` (los dos tests de ese aviso). La pasarela
  reintentaría tres veces un aviso que nunca podrá aplicarse.
- **(c) 401 a un aviso sin firma.** Medido como MD2: `1 failed, 1290 passed, 60 warnings`; además, el handler pone `WWW-Authenticate: Bearer` en
  todo 401, y aquí no hay token.
- **(d) 202 o 204 en vez de 200.** Medido como MK1 (202): `6 failed, 1407 passed, 61 warnings`. Wompi: "Whenever the HTTP status of your response is
  not 200, Wompi will consider that the event could not be notified correctly".
- **(e) Un schema de Pydantic para el cuerpo** (FastAPI lo lee y el servicio recibe el objeto). Medido como MK2 (leer
  `request.json()` y volver a serializar): `2 failed, 1411 passed, 61 warnings`; la firma no coincide con un cuerpo reescrito. En la primera
  medida MK2 solo lo mataba el inventario: el falso firma la salida de `json.dumps`, que vuelve igual al reescribirla.
  Por eso la fase K tiene un test con el cuerpo compacto y un CRLF al final, como lo escribe `echo` en `cmd` (PG4).
- **(f) `POST /pagos/` con `{"reservation_id"}` en el cuerpo.** No medida: el mismo servicio, y la ruta no diría de qué
  reserva es el pago.

### P4 — Idempotencia y concurrencia (C4)

- **(a) Recomendada** (Anexos F, I y J). **Qué bloquea y en qué orden:** el aviso bloquea la fila del intento
  (`lock_by_reference`, `SELECT … FOR UPDATE`) y, si es aprobado, después la de la reserva (`lock`), las dos con
  `populate_existing`; iniciar un pago bloquea solo la reserva, y lee el intento abierto sin bloquearlo (P13 b). El
  orden es siempre intento → reserva, y la tarea y la
  creación solo escriben reservas: ningún ciclo. **Idempotencia:** un intento que ya tiene resultado no cambia; un
  segundo aviso igual, en PostgreSQL, espera el bloqueo del primero y después lo encuentra con resultado (PostgreSQL 16,
  13.2.1, en extracto: "the would-be updater will wait for the first updating transaction to commit or roll back [...]
  The search condition of the command (the WHERE clause) is re-evaluated"). **Contra la tarea y la creación:** las dos
  escriben la fila de la reserva, así que esperan a la del aviso, o el aviso la encuentra ya vencida y aplica B1.
  **"Libre" sin leer el texto de un error:** la confirmación es un `UPDATE` que el índice
  `uq_reservation_active_service_date` puede rechazar; es el único que puede (pasar a `confirmed` no añade filas al
  índice por turista). Si lo rechaza, el servicio deshace todo y aplica el aviso otra vez sin confirmar: el pago queda
  por devolver (el patrón de ADR-0028, punto 11). Medido: los dos tests de `FOR UPDATE` en el SQL de PostgreSQL, los
  dos de la copia vieja que `populate_existing` reemplaza, el de la fecha tomada (el índice rechaza de verdad en
  SQLite) y los dos órdenes con la tarea; mutantes MF1, MF2, MI1 a MI3, MJ1 y MJ5 muertos, y MJ6 vivo (solo PostgreSQL
  aborta la transacción: PG6).
- **(b) `SAVEPOINT`: deshacer solo la confirmación.** Medido: `1 failed, 1412 passed, 61 warnings`, el de "sin la tabla de auditoría no queda
  nada": la confirmación quedó guardada aunque la transacción fallara. Con el controlador `sqlite3` en su modo heredado,
  un `SAVEPOINT` emitido antes de cualquier escritura no participa de la transacción, y su `RELEASE` confirma
  (SQLAlchemy 2.0.48, "Transactions with SQLite and the sqlite3 driver", en extracto: "fails to participate in the
  enclosing transaction"). Lo mismo, medido, con el `SAVEPOINT` dentro del repositorio (la primera versión del Anexo I:
  `test_confirm_marks_a_payable_pending_confirmed_without_committing` falló porque el `rollback()` no deshizo la
  confirmación). **(b2)** Lo mismo con `connect_args={"autocommit": False}` en el motor de la suite, la receta de esa
  página: `9 failed, 1404 passed, 61 warnings`: los nueve son de claves foráneas (BE-19); **deducido:** con una transacción abierta desde la
  conexión, el `PRAGMA foreign_keys=ON` del `conftest` no se aplica. Cambiar el motor de la suite es otro ítem
  (Residual R6).
- **(c) Preguntar antes si la fecha está tomada, y confirmar después.** Medido: `1413 passed, 61 warnings`. La suite pasa entera,
  y ese es el problema: el camino del índice no lo recorre nadie, una creación que entra entre la pregunta y el `UPDATE` da un `IntegrityError`
  que llega a la pasarela como 409 y se reintenta sin fin (ADR-0028, alternativa 5, el mismo hallazgo).
- **Lo que la suite no ve** (SQLite no tiene bloqueos de fila y corre un test a la vez): los avisos simultáneos, el
  aviso contra la tarea a la vez, y el índice rechazando en PostgreSQL. Van a tus pasos PG4 a PG6.

### P5 — `expired` → `confirmed` frente a ADR-0002 y ADR-0028 (C5)

Frases buscadas en los ocho ADR que tocan reservas (`grep -niE "confirmed|pagad|pago|B-PAGOS|BE-16|ninguna fecha|toda
reserva vence"` en ADR-0002, ADR-0021, ADR-0026 y ADR-0028 a ADR-0032; medido), y lo que les pasa:

| Frase | Queda | Por qué |
|---|---|---|
| ADR-0002, "Máquina de estados": "`pending` —pago aprobado→ `confirmed`" | **inexacta dos veces** | ahora tiene condiciones (B3, P6) y le falta `expired` —pago aprobado, fecha libre→ `confirmed` (B1) |
| ADR-0002, "Fuera de alcance": "Pasarela de pago (ADR de pagos, pendiente)" | exacta | es ADR-0034; no se edita |
| ADR-0002, addendum, punto 5: "la hora en que vencía se conserva cuando cambia de estado" | exacta | la confirmación no toca `expires_at` |
| ADR-0028, punto 7: "una `pending` cuyo plazo terminó no tiene ninguna fecha" | exacta | se lee en cada instante: vencida, no tiene fecha; confirmada por un pago, es viva desde entonces |
| ADR-0028, punto 6 (la espera cuenta `pending` y `expired`) | exacta | una revivida pasa a `confirmed` y deja de contar: estaba pagada (medido) |
| ADR-0028, Consecuencias: "Mientras exista `B-PAGOS` sin hacer, toda reserva vence" | exacta | condicional; deja de aplicar sola |
| ADR-0028, Consecuencias: "Métricas, listados y pagos (BE-16 …) deciden con el punto 7" | exacta | iniciar un pago decide con `_holds_its_date` (B4) |
| ADR-0031, puntos 1, 2 y 7 | exactas | ninguna consulta escribe; una revivida sale `confirmed` (medido) |
| ADR-0032, Consecuencias: "todo lector, también el pago cuando exista, decide por la hora" | exacta | lo cumple |

- **(a) Recomendada:** ADR-0034 supersede parcialmente a ADR-0002 en esa transición (su línea de estado lo dice,
  fase A) y complementa, sin superseder, a ADR-0028: añadir una transición a una máquina de estados aceptada es ampliar
  su alcance, un ADR nuevo (ADR-0009, punto 3). **Lo que cuentan de una reserva revivida** la espera y las cuatro
  consultas de ADR-0031, medido en `test_every_reader_sees_a_revived_reservation_as_paid`: el turista la ve en
  `upcoming` como `confirmed`; el filtro `expired` del admin no la trae; las cuentas dan `confirmed: 1, expired: 0`; el
  calendario no ofrece su día; `count_expired_unpaid` da 0.
- **(b) Un addendum a ADR-0002.** No cabe: ADR-0009, punto 3. No medida (es documental).
- **(c) Superseder también el punto 7 de ADR-0028.** No elegida: sigue exacto. No medida.

### P6 — Los casos que cruzan dos reglas (C6)

Decidida por David en E1 (puntos 1 a 4): los cuatro casos, por devolver; cada uno, un test y un mutante (Anexo J).
ADR-0034 los dice como él corrigió: el caso 1, como una sola regla, y el caso 4, como excepción declarada.

1. **Aviso aprobado de una reserva vencida, con la fecha libre, cuyo paquete se retiró o cuya fecha salió de la
   franja → por devolver** (David, 14:30: "por algo el admin habrá desactivado el paquete"; no son dos reglas que se
   cruzan, sino dos escenarios). En ADR-0034, punto 8: una reserva vencida se confirma solo si su paquete sigue
   ofreciendo su fecha y ninguna otra reserva viva la tiene. Alternativa, revivir igual: MJ3, `5 failed, 1397 passed, 61 warnings`.
2. **Segundo pago aprobado de una reserva ya `confirmed` → por devolver** (David, 15:05), como red: con P13 ya no tiene
   un camino normal, y su test guarda el segundo intento a mano. Lo sostiene además
   la base (`uq_payment_attempt_one_kept_approval`). Alternativa, conservarlo: MJ7, `1 failed, 1401 passed, 61 warnings`.
3. **Aviso aprobado con un monto distinto del del intento → por devolver** (David, 15:05), y el intento guarda
   `approved`: el dinero se movió. Se compara con `attempt.amount`, que es el `total_amount` congelado. Alternativa,
   confirmar igual: MJ2, `1 failed, 1401 passed, 61 warnings`. Otra, responder 400: no medida; nada quedaría guardado y la pasarela reintentaría.
4. **Aviso aprobado de una reserva vencida cuyo día ya es hoy o pasó, en Colombia → por devolver,** como excepción
   declarada (David, 15:09: "a un caso donde, de no ser por la poca antelación, la reserva reviviría"). Wompi
   reintenta hasta 24 horas; una reserva hecha a las 23:50 para mañana puede recibir su aviso cuando su día ya llegó, y
   nadie reserva para el mismo día (ADR-0028, punto 2). Solo toca a la revivida: una `pending` viva se confirma aunque
   pase la medianoche. Alternativa, revivirla si el día es hoy: MJ4 (`>=`), `1 failed, 1401 passed, 61 warnings`.

### P7 — Los códigos de iniciar un pago (C7)

- **(a) Recomendada** (Anexos D y G), en este orden, que el servicio comprueba bajo el bloqueo de la reserva:

  | Caso | Código | Excepción |
  |---|---|---|
  | sin token / token que no es de acceso | 401 | el guard |
  | admin o superadmin | 403 | el guard de turista |
  | `reservation_id` que no es un número | 422 | FastAPI |
  | la reserva no existe, **o es de otro turista** (B6) | 404, mismo cuerpo | `NotFoundError` |
  | ya pagada (`confirmed`) | 409 | `ReservationNotPayableError` |
  | cancelada, o con el plazo terminado por la hora aunque diga `pending` (B4) | 409 | la misma |
  | paquete desactivado, en la papelera, o que ya no ofrece la fecha (A4, B2, A5) | 409 | la misma |

  El dueño se comprueba primero: la reserva de otro turista responde 404 también si no se pudiera pagar, así que
  ninguna respuesta dice algo de la reserva de otro (ADR-0029, puntos 3 y 4). Si pasa todo, 201 con un intento nuevo,
  o 200 con el que espera su resultado (P13); una reserva que ya no se puede pagar responde su 409 tenga o no un
  intento abierto (E1, punto 5). Medido: 21 tests del servicio, 11 de la
  ruta y el inventario; MG1 a MG8, MH1 a MH3.
- **(b) Reutilizar `PackageNotBookableError` para el paquete.** No medida en código: su docstring
  (`app/core/exceptions.py:219`) dice "A package in the recycle bin is not found instead (NotFoundError)", lo que aquí
  sería falso, y el cliente no distingue dos 409 sin leer el texto (ADR-0029, Consecuencias).
- **(c) 403 para la reserva de otro turista.** Medido: `3 failed, 1410 passed, 61 warnings` (los tres de la reserva de otro turista); deja ver
  qué ids son reservas.

### P8 — La auditoría (C8)

- **(a) Recomendada** (Anexos G y J): iniciar un pago deja un `CREATE` del intento, autor la cédula del turista, con
  `reservation_id`, `reference`, `status` y `amount` (ADR-0021, punto 6). El resultado deja un `UPDATE` del intento,
  autor `system`, con lo que cambió (`status`, `gateway_transaction_id`, `payment_method`, `settled_at` y, si queda por
  devolver, `refund_due`), calculado con `changed_fields`. La confirmación, y la revivida, dejan además un `UPDATE` de
  la reserva, autor `system`, `{"status": {"old": "pending" o "expired", "new": "confirmed"}}`. **Un intento rechazado
  no cambia la reserva:** deja el `UPDATE` de su intento y ninguna fila de reserva. La pasarela no es una persona: autor
  `system`, como un vencimiento (ADR-0028, punto 9). Un aviso repetido no deja nada (medido), y devolver el intento
  abierto tampoco (P13 d).
- **(b) Ninguna fila para los intentos: la tabla es su propio registro.** Medido: `22 failed, 1391 passed, 61 warnings`, todos los que esperan la
  fila de un intento. El alta y el cambio de un intento son un alta y un cambio de estado, y BE-77 quiere "sus filas de
  auditoría en orden".
- **(c) Un autor nuevo para la pasarela (por ejemplo `gateway`).** No medida: un segundo autor que no es persona, que
  el panel de auditoría (FE) tampoco conoce.

### P9 — El plazo de la pasarela frente al de la reserva (C9)

- **(a) Recomendada:** el puerto lleva `expires_at` (`PaymentRequest`), el fin del plazo de la reserva. Wompi lo admite
  como `expiration-time`, en ISO 8601 y UTC, dentro de la firma de integridad (leído): con él, la página de Wompi deja
  de cobrar cuando el plazo termina, y el caso de B1 se vuelve raro. El falso no lo usa. Medido como MG5 (darle otra
  hora): `2 failed, 1352 passed, 60 warnings`.
- **(b) No llevarlo.** No elegida: BE-27 tendría que cambiar el puerto.

### P10 — El punto de corte (B8) y las migraciones (C10)

- **(a) Recomendada: corte después de H; una sola migración** (`b16d2a7c4e91`, fase C). Hasta H el PR lleva: el ADR,
  la configuración, la tabla, el puerto y el falso, y la ruta de iniciar un pago, completa y probada. Ninguna de esas
  fases depende de algo de I a L, y ninguna fase posterior cambia lo anterior: I y J añaden métodos y K una ruta; L
  cambia tres docstrings que hasta el corte siguen siendo verdad (ninguna reserva se confirma todavía). Compuerta en el
  corte, medida: exit 0, 1370 passed, 99,23 %. **Si el PR sale en el corte:** los intentos quedan `pending` (no hay
  quien los cierre) y la ruta del aviso, la confirmación y las docstrings pasan a un ítem nuevo con lo que queda de este
  plan; ADR-0034 no se toca, porque es decisión aceptada y no estado del código (B7), como ADR-0002 fue anterior a su
  tabla. Tus pasos se reducen a PG0 a PG3, los dos "Pagar" a la vez de PG4 y PG-fin.
- **(b) Corte después de K** (todo menos las docstrings). No elegida: no ahorra lo difícil.
- **(c) Dos migraciones** (la tabla en C; el índice parcial con el aviso). No medida: el índice es del modelo de C y su
  test de esquema congelado lo pediría ahí.

### P11 — Tus pasos contra PostgreSQL (C11)

En la sección "Pasos de David", una ronda después del commit de L: PG0 (la app y el contenedor ven la misma base),
PG1 (el `.env`), PG2 (migrar, `check`, bajar y subir, el catálogo), PG3 (uvicorn y los tokens), PG4 (**dos "Pagar" a la
vez** y **dos avisos iguales a la vez**), PG5 (**un aviso de aprobado a la vez que el barrido**), PG6 (**B1 con la
fecha tomada: el índice
rechaza**, y antes el 409 por la hora, que compara horas en SQL) y PG-fin.

### P12 — Lo que este ítem le pide al cliente (C12, para FE-13)

1. Un botón "Pagar" en cada reserva `pending` viva propia, que llama a `POST /reservas/{reservation_id}/pagos` y lleva
   al turista a `checkout_url`; mostrar `amount` y la hora local de `expires_at`. El 201 y el 200 se tratan igual: los
   dos traen el intento que hay que pagar.
2. Volver a ofrecer "Pagar" después de un rechazo, mientras la reserva no venza (A10). Mientras el intento no tenga
   resultado, la llamada devuelve el mismo (200), con la misma página; después de un rechazo, una anulación o un error,
   uno nuevo (201).
3. No dar por pagada una reserva por volver de la página de pago: el estado lo da `GET /reservas/mias` (Wompi: "Do not
   use the redirection as a validation method of your transactions"). Con el falso, `checkout_url` es una página que no
   existe: quien prueba simula el pago como PG4.
4. 409 en "Pagar": la reserva ya no se puede pagar (pagada, vencida, cancelada o paquete retirado); 404: no es suya.
5. Nada del webhook: es de la pasarela al servidor.

### P13 — Un solo intento abierto por reserva (E1, punto 5: los puntos (a) a (g))

Decidido por David (E1, punto 5), contra la opción que este plan midió primero: mientras un intento de una reserva no
tenga resultado, iniciar otro pago devuelve ese mismo y no crea otro. Lo que sigue es cómo, en los siete puntos que la
sesión Mentor lista al final de ese punto; cada uno con sus alternativas, lo medido y la recomendada, que es la de los
Anexos (C, F, G, H, I y J; ADR-0034, puntos 4, 5, 6, 8, 9, 10 y 11). La opción anterior (un intento nuevo en cada
llamada, sin índice), medida como ALT-E1a sobre el estado final: `10 failed, 1403 passed, 61 warnings`, los ocho tests
del índice y las dos segundas llamadas, del servicio y de la ruta. Las fuentes que David pidió antes de decidir (Stripe,
"The Payment Intents API"; Wompi, "Transacciones" y "Widget & Checkout Web") las leyó la sesión Mentor; esta sesión no
tiene con qué leer una página web, así que ADR-0034 no las cita (E1: "Si las citas en el ADR, léelas enteras") y su
punto 6 da la regla como decisión de David, con sus razones.

- **(a) Que lo garantice también la base. Recomendada:** `uq_payment_attempt_one_pending`, índice único parcial sobre
  `reservation_id` donde `status = 'pending'`, con la misma condición en los dos dialectos (Anexo C), como
  `uq_reservation_one_pending_per_user` de ADR-0028. Medido: los dos tests nuevos de la migración (rechaza un segundo
  intento sin resultado; admite uno junto a los que ya tienen resultado), los dos nuevos del esquema congelado (el
  índice compilado en los dos dialectos), la lista de sus cuatro índices, y el del repositorio que deja al índice
  rechazar un segundo intento abierto; MC6 y MC7 muertos. Con MG6 (el servicio olvida la regla) es el índice el que
  rechaza el segundo intento: `IntegrityError: UNIQUE constraint failed: payment_attempts.reservation_id`, en
  `test_a_second_call_gives_back_the_attempt_that_waits_for_its_result` (`1 failed, 1353 passed, 60 warnings`). **(a2)
  Solo el código:** medida como ALT-Ea2 (sin el índice, en el modelo y en la migración):
  `8 failed, 1405 passed, 61 warnings`, solo los ocho que congelan el índice (cuatro de la migración, tres del esquema y
  el del repositorio); el comportamiento pasa igual, y la regla viviría solo en Python, contra ADR-0002.
- **(b) Dos llamadas a la vez. Recomendada:** la ruta ya bloquea la fila de la reserva (`lock`, `FOR UPDATE`) antes de
  buscar el intento abierto, y lo busca sin bloquearlo (`pending_attempt`, fase F). En PostgreSQL la segunda llamada
  espera a la primera y, con el bloqueo ya suyo, su lectura ve el intento que la primera guardó (Read Committed: cada
  sentencia ve lo confirmado antes de empezar; de memoria, no está en el extracto de P4), y lo devuelve. Leerlo sin
  bloqueo mantiene el orden de P4 (intento, después reserva). El índice de (a) es la red: un camino que se saltara el
  bloqueo daría un 500, nunca dos intentos abiertos. Lo que puede pasar, y es benigno: un aviso de rechazo (que solo
  bloquea el intento) da su resultado al intento justo después de que la llamada lo devuelva; la llamada siguiente
  decide con ese resultado. Medido: el test de `lock` en el SQL de PostgreSQL (fase F), el nuevo de que
  `pending_attempt` no lleva `FOR UPDATE` (fase I) y, contra PostgreSQL, tu paso PG4 (dos "Pagar" a la vez). **(b2)
  Bloquear también el intento abierto:** medida como MI3: `1 failed, 1377 passed, 61 warnings`; invertiría el orden, y
  un aviso aprobado (intento → reserva) y un "Pagar" (reserva → intento) podrían esperarse el uno al otro (de memoria:
  PostgreSQL detecta el interbloqueo y aborta uno de los dos). **(b3) Capturar el `IntegrityError` del índice y
  releer:** no medida: bajo el bloqueo no hay carrera que capturar.
- **(c) Qué responde la ruta cuando devuelve el intento que ya existía. Recomendada:** 200, con el mismo cuerpo de cinco
  claves (la misma `reference`, `amount`, `expires_at` y `checkout_url`); 201 solo cuando la llamada crea el intento. El
  servicio dice cuál fue (`StartedPayment.created`) y el router pone el código (ADR-0024) con el `Response` que inyecta
  FastAPI (en 0.135.1, el código que se le fija gana al del decorador: `_build_response_args`, leído en
  `fastapi/routing.py`); el OpenAPI documenta los dos (`responses`). El cliente trata los dos igual (P12). Medido: los
  tests de la ruta de dos llamadas (201 y 200, mismo cuerpo), del intento nuevo después de un rechazo (201) y del
  contrato; MH3 muerto. **(c2) 201 siempre:** medida como MH3: `1 failed, 1369 passed, 61 warnings`; el código diría que
  se creó algo que ya existía. **(c3) 409 con el intento abierto en el cuerpo:** no medida: E1 dice que la llamada lo
  devuelve, y un 409 haría del segundo "Pagar" un error.
- **(d) Devolver el intento que ya existía no deja fila de auditoría. Recomendada:** ninguna fila, porque no cambia nada
  (ADR-0021). Medido: una sola fila `CREATE` después de dos llamadas, en el servicio y en la ruta. **(d2) Una fila cada
  vez que se devuelve:** medida como MG8: `1 failed, 1353 passed, 60 warnings`.
- **(e) El único intento con resultado es un aprobado que quedó por devolver, y la reserva todavía se puede pagar** (P6,
  caso 3: el monto no coincidió). **Recomendada:** la lectura de la sesión Mentor, un intento nuevo: el abierto es el
  que no tiene resultado, y un aprobado por devolver ya lo tiene; el turista paga bien y el otro espera su devolución.
  Medido: `test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one[approved-waiting-for-a-refund]`, con sus
  vecinos de rechazado, anulado y error (B5); MF4 muerto. **(e2) 409 mientras haya un aprobado por devolver:** medida
  como ALT-Ee2: `1 failed, 1412 passed, 61 warnings`, ese mismo test; la reserva vencería sin salida, como en la idea
  inicial que David descartó.
- **(f) El residual R8 cambia. Recomendada:** el texto nuevo de R8: un intento abandonado se devuelve en la llamada
  siguiente mientras la reserva se pueda pagar, y solo queda `pending` para siempre el de una reserva que ya no se puede
  pagar (vencida, cancelada o de un paquete retirado), porque su 409 llega antes. Medido:
  `test_an_open_attempt_is_not_given_back_once_the_reservation_cannot_be_paid` y MG7
  (`2 failed, 1352 passed, 60 warnings`). Sin alternativa: es consecuencia de la regla.
- **(g) Un límite para el ADR. Recomendada:** ADR-0034, punto 11: con el adaptador falso nadie cobra; que no se cobre
  dos veces sobre una misma referencia lo impide la pasarela real, y comprobarlo en su entorno de pruebas es de BE-27
  (Residual R11). No medida: no hay pasarela real en este ítem. **(g2) Que el falso simule el rechazo de una referencia
  repetida:** no elegida: sería una regla de Wompi escrita sin haber leído entera su página (BE-27).

## Análisis del redactor

**Qué se cambia y por qué.** El ítem construye desde cero (verificación, evidencia 1): ningún módulo de pagos existe y
ningún código escribe `confirmed`. Se reparte por capas, de abajo arriba, para que cada fase sea un dominio y entre con
sus tests: decisión (A), configuración (B), esquema (C), errores (D), puerto y adaptador (E), repositorio (F), servicio
(G), ruta (H); y para el aviso, repositorio (I), servicio (J), ruta (K) y textos (L). **Dos decisiones salen de lo
medido y no de la adenda:** el `SAVEPOINT` se cambió por deshacer y repetir (P4), porque la suite no lo soporta sin tocar
su motor; y la fecha que ya llegó (P6, caso 4), que apareció al escribir B1 contra los reintentos de 24 horas de Wompi.
**Y una de David contra lo medido (E1, punto 5):** un solo intento abierto por reserva, que mueve C, F, G, H, I y J (P13).

**Dependencias.** B antes de E y H (el secreto que firma; `get_payment_gateway` lo lee). C antes de F (la tabla). D
antes de E (el adaptador lanza `InvalidPaymentEventError`) y de G (`ReservationNotPayableError`). E antes de G (el
puerto) y de los tests de G, que usan el falso. F antes de G (`lock` y `pending_attempt`); G antes de H; I antes de J;
J antes de K. A no depende de
nada y nada depende de A (es documental). L depende de J (sus textos dicen que una reserva confirmada se pagó).

**Qué tests congelan qué.** `tests/test_models_schema.py` (fase C) congela la tabla, su tipo, sus dos CHECK y los dos
índices parciales compilados en los dos dialectos; `tests/test_migration_payment_attempts.py`, lo que la base rechaza;
`tests/test_migration_chain.py` (de BE-80), que la cadena tenga una sola cabeza (mutante MC4). `tests/test_config.py`
exige que cada campo nuevo esté en `.env.example` y en `TEST_ENVIRONMENT` (MB3). `tests/test_route_guards.py` exige el
inventario de las dos rutas (fases H y K). `tests/test_domain_error_handler.py`, el código de cada excepción (MD1,
MD2). Los tests existentes de reservas no cambian: ninguno contaba con que la aplicación no produjera `confirmed`
(verificación, evidencia 4), y los 1263 siguen pasando en cada fase.

**Riesgos.** (1) Lo concurrente solo lo ve PostgreSQL (P4): la ronda PG4 a PG6. (2) La variable obligatoria: si un
entorno recibe el código sin `PAYMENT_EVENTS_SECRET`, la aplicación no arranca; el CD de `develop` la necesita antes
del merge (Residual R2). (3) Con el adaptador falso desplegado, quien conozca el secreto confirma reservas sin pagar:
el secreto de cada entorno no puede ser el del ejemplo. (4) Un pago por devolver no lo ve nadie más que la tabla
hasta BE-71/BE-77 (Residual R3). (5) `assert locked is not None` en el servicio (fase J): el primer `assert` de `app/`;
lo sostiene la clave foránea (`RESTRICT`), y su alternativa era una rama que ningún test puede alcanzar. (6) El intento
abierto se lee sin bloqueo (P13 b): un aviso de rechazo puede darle su resultado justo después de que la llamada lo
devuelva; la llamada siguiente decide con ese resultado.

**Qué NO se toca.** Ninguna ruta, respuesta, schema o test existente cambia de comportamiento; `POST /reservas/` y las
cuatro consultas, igual. Ni `alembic/env.py`, ni las migraciones aplicadas, ni `app/core/storage.py`, ni el motor de la
suite (`tests/conftest.py` solo gana una fixture), ni `AGENTS.md` (su viñeta es el Residual R1), ni `docs/CONTEXT.md`,
`docs/PLAN.md` o el backlog (son del cierre).

## Regla de alcance

**Sí:** los archivos de cada fase, en su Anexo, y nada más: 37 archivos, 17 nuevos (medido con `diff -rq` entre `s0` y
el estado final): `app` 17 (8 nuevos), `tests` 14 (7 nuevos), `alembic` 1 (nuevo), `docs/adr` 2 (1 nuevo), y
`.env.example`, `conftest.py` y `pyproject.toml`. **No:** Wompi y su firma (BE-27); devolver dinero, ver los pagos
por devolver, cancelar (BE-71, BE-72, BE-85); ingresos (BE-75); consultar pagos o intentos (BE-77); el cliente (FE-13);
`echo`, `lifespan` y el cliente de Azure (A5); los `commit()` de los repositorios viejos (A3); `SecretStr` (BE-44); el
aviso de deprecación del 422 (S5); el motor de la suite (Residual R6). Un hallazgo fuera de esto va a Residuales.

## Fases

Doce fases, en orden; cada una cabe en un commit y entra con sus tests. Antes de cada commit, la compuerta completa
(`./venv/Scripts/python.exe scripts/check.py`) en 0. Cada fase aplica su Anexo (el bloque `diff`, copiado a un archivo
temporal fuera del repo, con `git apply`) o lo transcribe: el resultado tiene que ser byte a byte el del Anexo (medido:
los doce, extraídos de este `plan.md`, se aplican en orden sobre una copia limpia). Los Anexos ya salen formateados por
`ruff`. La línea `Co-Authored-By` de los commits es la que dicte el sistema al ejecutar; la de abajo es la de hoy.

### Fase A — ADR-0034 y la línea de estado de ADR-0002 (la más pequeña)
- **Archivos (2):** `docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md` (nuevo),
  `docs/adr/0002-modelo-de-reservas.md`.
- **Cambios exactos:** Anexo A. **Antes del commit, `<fecha>` se sustituye en los dos archivos por la fecha de la
  aprobación de este plan** (la línea "Estado" de su cabecera), como `D mmm AAAA` (p. ej. `18 dic 2026`).
- **Tests (RED primero):** ninguno de código (documental). RED: `grep -c "<fecha>"` en los dos → 1 y 1; GREEN: 0 y 0.
- **Criterio de aceptación:** `scripts/check.py --no-tests` en 0; ADR-0034 es el texto del Anexo con la fecha puesta;
  la línea de estado de ADR-0002 nombra a ADR-0034 y nada más de ADR-0002 cambia.
- **Fuera de alcance:** ADR-0028 (se complementa, no se edita: P5); `AGENTS.md` (Residual R1); `docs/CONTEXT.md`.
- **Es la más pequeña:** dos archivos, ninguno de código; L es más corta en líneas, pero depende de J.
- **Commit:**
  ```
  docs(adr): add ADR-0034, the payment of a reservation through a port

  ADR-0002 left the payment gateway to "the payments ADR, pending", and
  BE-16 builds it. David decided its rules in the addendum of 18 Dec
  and in E1, the amendment of the plan of BE-16, where he chose among
  P1 to P12 and kept one open attempt per reservation; the plan
  proposed the rest (P13), accepted when he approved it.

  - docs/adr/0034-...: the two-way port and the fake adapter, one row
    per payment attempt and one open attempt per reservation, the
    start and webhook routes, idempotency and row locks, what an
    approved payment does (the late one of B1 included), the audit
    rows and the declared limits.
  - docs/adr/0002-modelo-de-reservas.md: its status line says that
    ADR-0034 supersedes the first transition of its state machine.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — Los dos campos de `Settings` de los pagos
- **Archivos (4):** `app/core/config.py`, `.env.example`, `conftest.py`, `tests/test_config.py`.
- **Cambios exactos:** Anexo B. `payment_gateway: Literal["fake"] = "fake"` y
  `payment_events_secret: str = Field(min_length=1)`, con su comentario; el docstring de `Settings` nombra el secreto
  entre los obligatorios; sus dos líneas en `.env.example` y sus dos valores en `TEST_ENVIRONMENT`.
- **Tests (RED primero):** `payment_events_secret` en `REQUIRED` (falta → `missing`; vacío → `string_too_short`),
  `payment_gateway: "fake"` en `OPTIONAL_DEFAULTS`, y dos tests nuevos:
  `test_payment_gateway_refuses_one_the_app_does_not_have` (`wompi`, `FAKE` y vacío → `literal_error`) y
  `test_payment_settings_are_read_from_the_environment`. Esperado: `8 failed, 1261 passed, 60 warnings`.
- **Criterio de aceptación:** compuerta en 0 con `1269 passed, 60 warnings` y 99,15 %; MB1 a MB3 muertos.
- **Fuera de alcance:** quién lee los campos (fase H); `SecretStr` (BE-44).
- **Commit:**
  ```
  feat(config): add the payment gateway and the secret of its events

  BE-16 talks to a payment gateway through a port, and the gateway
  signs the events it sends to the webhook. Which gateway, and the
  secret that checks those signatures, are configuration (ADR-0013).

  - app/core/config.py: payment_gateway accepts only "fake" until the
    Wompi adapter exists (backlog BE-27), so a .env that names another
    stops the app instead of paying with the fake one;
    payment_events_secret is required and has no default, because a
    default secret is one everybody knows.
  - .env.example and conftest.py: the two variables, as ADR-0013 asks.
  - tests/test_config.py: the secret is required, the gateway refuses
    any other value, and both are read from the environment.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — La tabla `payment_attempts` y su migración
- **Archivos (5):** `app/models/payment.py` (nuevo), `app/models/__init__.py`,
  `alembic/versions/b16d2a7c4e91_payment_attempts.py` (nuevo), `tests/test_models_schema.py`,
  `tests/test_migration_payment_attempts.py` (nuevo).
- **Cambios exactos:** Anexo C (P1, P13 a). El modelo `PaymentAttempt` con `PaymentStatus`, sus dos `CheckConstraint`,
  los dos índices parciales (la aprobación conservada y el intento sin resultado) y los dos índices únicos
  (`unique=True, index=True`, como `users.email`); exportado en `__all__`. La
  migración, sobre `b81a3e6f0c52`, crea el tipo, la tabla y los cuatro índices; su `downgrade()` los quita, y el tipo.
- **Tests (RED primero):** el esquema congelado gana la tabla, el tipo, los dos CHECK, los dos índices parciales
  compilados en los dos dialectos y la lista exacta de sus cuatro índices; la migración, en un SQLite propio con una
  reserva: crea la tabla y sus índices; guarda un rechazado junto a un aprobado; rechaza una segunda aprobación
  conservada y admite una por devolver; rechaza un segundo intento sin resultado y admite uno junto a los que ya tienen
  resultado; rechaza un `refund_due` de un rechazado, un monto 0 y uno negativo; rechaza una referencia repetida y
  el borrado de una reserva con intentos; su `downgrade()` quita la tabla; y su SQL de PostgreSQL, en los dos sentidos.
  Esperado: `11 failed, 1266 passed, 60 warnings, 12 errors`.
- **Criterio de aceptación:** compuerta en 0 con `1289 passed`, 99,16 %, 104 archivos, mypy 99;
  `./venv/Scripts/python.exe -m alembic heads` → `b16d2a7c4e91 (head)`; MC1 a MC7 muertos.
- **Fuera de alcance:** quién escribe la tabla (fases F, G, I, J); una relación ORM entre reserva e intentos (BE-77, si
  la pide).
- **Commit:**
  ```
  feat(payments): add the payment_attempts table, one row per attempt

  David wants every attempt to pay a reservation kept, the refused one
  too, with its time and its result: a tourist refused at 10:05 and
  approved at 10:20 who says she was charged twice is answered from
  these rows (BE-16, A6). A row is an attempt, because the gateway
  takes each reference once.

  - app/models/payment.py: PaymentAttempt and PaymentStatus. The
    database keeps what the money depends on: a reference and a
    gateway transaction are stored once, a reservation keeps one
    approved payment and has one attempt without a result at most
    (two partial unique indexes, the same WHERE on both dialects),
    only an approved one waits to be refunded, the amount is
    positive, and deleting a reservation never deletes its attempts.
  - alembic: b16d2a7c4e91 creates the type, the table and its indexes
    on top of b81a3e6f0c52; its downgrade drops them.
  - app/models/__init__.py exports the model, as the registry test asks.
  - tests: the frozen schema and the migration both ways, on SQLite and
    as SQL for PostgreSQL.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — Las dos excepciones de los pagos
- **Archivos (3):** `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`.
- **Cambios exactos:** Anexo D. `ReservationNotPayableError` → 409 e `InvalidPaymentEventError` → 400, registradas en
  `_DOMAIN_ERROR_STATUS` en el mismo commit (AGENTS §3).
- **Tests (RED primero):** dos casos más en `test_known_domain_errors_map_to_documented_status`. Esperado: `1 error`
  (`ImportError` al recoger el archivo).
- **Criterio de aceptación:** compuerta en 0 con `1291 passed`; MD1 y MD2 muertos.
- **Fuera de alcance:** quién las lanza (E, G).
- **Commit:**
  ```
  feat(payments): add the domain errors of payments

  A tourist who starts paying a reservation that cannot be paid now
  gets a 409, since the state decides it, and an event the gateway did
  not sign gets a 400, since what was sent decides it (ADR-0029). Both
  are registered in the same commit, or they would degrade to 500.

  - app/core/exceptions.py: ReservationNotPayableError and
    InvalidPaymentEventError.
  - app/main.py: their codes in _DOMAIN_ERROR_STATUS.
  - tests/test_domain_error_handler.py: one case each.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — El puerto `PaymentGateway` y el adaptador falso
- **Archivos (5):** `app/services/payment_gateway.py` (nuevo), `app/adapters/__init__.py` (nuevo),
  `app/adapters/fake_payment_gateway.py` (nuevo), `pyproject.toml`, `tests/test_fake_payment_gateway.py` (nuevo).
- **Cambios exactos:** Anexo E (P2, P9). El puerto (`Protocol`) y sus tres `NamedTuple`; el adaptador falso; en
  `pyproject.toml`, `app.adapters` como capa entre `app.api | app.cli` y `app.services`, y como fuente del contrato que
  prohíbe FastAPI y Starlette (los dos contratos cambian de nombre; siguen siendo 4).
- **Tests (RED primero):** el falso implementa el puerto (mypy); su página; un aviso se lee como el mismo evento en los
  cinco estados; su cuerpo es el `transaction.updated` de Wompi; la cabecera en cualquier caja; los centavos a pesos con
  dos decimales; se rechaza un aviso con otro secreto, uno cambiado después de firmar, uno sin firma, vacía o no ASCII,
  y once cuerpos firmados que la aplicación no puede leer, y uno que no es JSON. Esperado: `1 error`
  (`No module named 'app.adapters'`).
- **Criterio de aceptación:** compuerta en 0 con `1318 passed`, 99,19 %, 108 archivos, mypy 103, `4 kept`; ME1 a ME5
  muertos.
- **Fuera de alcance:** quién lo inyecta (H) y el adaptador de Wompi (BE-27).
- **Commit:**
  ```
  feat(payments): add the payment gateway port and its fake adapter

  BE-16 pays through a two-way port, start a payment and read what the
  gateway notifies, so the service never depends on a gateway, and the
  fake adapter notifies without a network (ADR-0034).

  - app/services/payment_gateway.py: the PaymentGateway Protocol and
    what crosses it. The request carries the deadline of the
    reservation, which Wompi admits as expiration-time.
  - app/adapters/: the fake gateway charges nothing. Whoever simulates
    a payment chooses its result, and notice() builds the event the
    gateway would send, with the shape of Wompi's transaction.updated
    and an HMAC-SHA256 of the body, which interpret_event() checks in
    constant time before reading anything.
  - pyproject.toml: app.adapters is a layer between the API and the
    services, so no service may import an adapter, and adapters may not
    import FastAPI or Starlette.
  - tests/test_fake_payment_gateway.py: what it signs, what it reads and
    what it refuses.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase F — El repositorio de intentos y la reserva leída bajo bloqueo
- **Archivos (4):** `app/repositories/payment_repository.py` (nuevo), `app/repositories/reservation_repository.py`,
  `tests/test_payment_repository.py` (nuevo), `tests/test_reservation_repository.py`.
- **Cambios exactos:** Anexo F (P4, P13). `PaymentRepository.add` (`add` y `flush`, sin `commit`);
  `PaymentRepository.pending_attempt(reservation_id)`, el intento de la reserva que espera su resultado, sin bloqueo;
  `ReservationRepository.lock(reservation_id, now) -> LockedReservation | None`: `SELECT reserva, _holds_its_date(now)
  … FOR UPDATE` con `populate_existing` y el paquete con sus franjas cargados.
- **Tests (RED primero):** `add` da id y valores por defecto, y un `rollback` lo quita; la referencia repetida, la
  reserva que no existe y un segundo intento sin resultado los rechaza la base; `pending_attempt` lee el intento que
  espera su resultado y no el que ya lo tiene, y da `None` si la reserva no tiene ninguno (también si otra reserva lo
  tiene); `lock` dice si la reserva está viva por la hora en cinco casos (`pending`
  pagable, `pending` con el plazo terminado, `confirmed`, `expired`, `cancelled`); trae el paquete y sus franjas;
  `None` para un id desconocido; envía `FOR UPDATE` a PostgreSQL (la sentencia compilada); y reemplaza una copia vieja
  de la sesión. Esperado: `1 error` (el módulo nuevo); solo el archivo de reservas, `9 failed, 16 passed`.
- **Criterio de aceptación:** compuerta en 0 con `1333 passed`, 99,20 %; MF1 a MF5 muertos.
- **Fuera de alcance:** los métodos del aviso (fase I).
- **Commit:**
  ```
  feat(payments): add the payment repository and lock a reservation

  Starting a payment must decide on the reservation as it is stored
  and by the clock, and keep anyone else from changing it meanwhile
  (BE-16, B4; ADR-0028, point 7). It must also find the attempt that
  still waits for its result, since a reservation has one at most.

  - app/repositories/payment_repository.py: add() adds and flushes and
    never commits (ADR-0030); pending_attempt() reads the attempt of a
    reservation that waits for its result, without a lock, so the
    locks keep their order: attempt, then reservation (ADR-0034).
  - app/repositories/reservation_repository.py: lock() reads the
    reservation FOR UPDATE, with its package and windows, and whether
    it is live by _holds_its_date, computed in SQL; populate_existing
    replaces any stale copy the session holds. SQLite ignores the lock.
  - tests: what each method stores, refuses and returns, and that the
    statement PostgreSQL gets ends with FOR UPDATE.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase G — El servicio inicia un pago
- **Archivos (2):** `app/services/payment_service.py` (nuevo), `tests/test_payment_service.py` (nuevo).
- **Cambios exactos:** Anexo G (P7, P8, P9, P13). `PaymentService.start_payment(reservation_id, tourist) ->
  StartedPayment`, con el orden de P7; si la reserva tiene un intento sin resultado, lo devuelve con su página
  (`created=False`), sin escribir ni auditar; si no, una referencia `uuid4().hex`, el precio congelado, la petición al
  puerto con `expires_at` y el `CREATE` auditado, todo en una transacción (`created=True`).
- **Tests (RED primero):** 21. El camino feliz (el intento, la petición exacta al puerto, la fila `CREATE`, la reserva
  sin cambio); una segunda llamada devuelve el mismo intento, con la misma página y sin fila nueva (E1); después de un
  rechazo, una anulación, un error o un aprobado por devolver, la llamada siguiente crea otro (B5, P13 e); con un
  intento abierto, el plazo terminado o el paquete desactivado siguen dando 409 (E1); 404 para un id desconocido y
  para la reserva de otro
  turista, también vencida (B6); 409 por el plazo que termina justo ahora, que terminó, vencida, cancelada y pagada
  (B4); 409 por el paquete desactivado, en la papelera, fuera de sus franjas o sin franjas (A4, B2, A5); y la franja
  de un solo día, que sí deja pagar. Cada rechazo: nada escrito y el puerto sin llamar. Esperado: `1 error`.
- **Criterio de aceptación:** compuerta en 0 con `1354 passed`, 99,22 %; MG1 a MG8 muertos.
- **Fuera de alcance:** el aviso (fase J); la ruta (fase H).
- **Commit:**
  ```
  feat(payments): start a payment of a tourist's reservation

  A tourist may pay their own reservation while it can still be paid,
  and every attempt is kept; a reservation has one attempt without a
  result at most (BE-16, A6, A10, B4, B6; ADR-0034).

  - app/services/payment_service.py: start_payment() locks the
    reservation and checks, in order, that it exists and is the
    tourist's (404 otherwise, the same for someone else's), that it is
    not paid, that it is live by the clock, and that its package still
    offers its date. If an attempt still waits for its result, it
    gives that one back with its page and writes nothing. Otherwise it
    stores a pending attempt with a new reference and the frozen
    price, asks the gateway for its page with the reservation's
    deadline, and audits the attempt by the tourist, in one
    transaction (ADR-0030).
  - tests/test_payment_service.py: the attempt, the one given back,
    what the gateway is asked, and each refusal, with nothing written.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase H — `POST /reservas/{reservation_id}/pagos` (punto de corte)
- **Archivos (5):** `app/schemas/payment.py` (nuevo), `app/api/dependencies.py`, `app/api/routers/reservation.py`,
  `tests/test_route_guards.py`, `tests/test_payment_start_route.py` (nuevo).
- **Cambios exactos:** Anexo H (P3, P13 c). `PaymentStartResponse`; `get_payment_gateway` y `get_payment_service`; la
  ruta, con `TouristDep`, 201, y 200 cuando devuelve el intento abierto (con el `Response` inyectado; los dos códigos,
  en el OpenAPI); en el inventario, la ruta de turista, su 404 tras el guard y `reservation_id` en
  `_PATH_PARAMS`.
- **Tests (RED primero):** 11 de la ruta (201 con las cinco claves y los valores; una segunda llamada, 200 con el mismo
  cuerpo y un solo intento; después de un rechazo, 201 con otro intento; la reserva de otro
  turista con el mismo código y cuerpo que un id desconocido; 409 en cuatro casos, sin escribir nada; 422 para un id que
  no es un número; el monto es el precio congelado, aunque el paquete cambie de precio; el OpenAPI da los dos códigos)
  y 5 del inventario. Esperado:
  `15 failed, 1355 passed, 60 warnings` (el de la reserva de otro turista pasa sin la ruta: Starlette también da 404).
- **Criterio de aceptación:** compuerta en 0 con `1370 passed, 61 warnings`, 99,23 %, 114 archivos, mypy 109; MH1 a
  MH3 muertos.
- **Fuera de alcance:** el webhook (K).
- **Después del commit: punto de corte (B8).** Si el PR sale aquí: tus pasos PG0 a PG3 (en PG3, solo iniciar un pago y
  su 409 por la hora, el primer bloque de PG6), los dos "Pagar" a la vez de PG4 y PG-fin; y un ítem nuevo con I a L.
- **Commit:**
  ```
  feat(payments): add POST /reservas/{reservation_id}/pagos for tourists

  The client needs a route to start paying a reservation and to send
  the tourist to the gateway (BE-16; ADR-0034).

  - app/api/routers/reservation.py: the route, for tourists only; 201
    with the reference, the status, the amount, the deadline and the
    gateway's page, or 200 with the same body when it gives back the
    attempt that waits for its result. The router builds the answer
    and sets its code (ADR-0024).
  - app/api/dependencies.py: get_payment_gateway builds the gateway the
    settings name, today only the fake one; get_payment_service shares
    the request's session with every repository and the unit of work.
  - app/schemas/payment.py: PaymentStartResponse, an output DTO.
  - tests: the route's answers and the inventory of ADR-0012: a tourist
    route, 404 past its guard for a reservation that does not exist.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase I — El intento leído por su referencia y la reserva confirmada
- **Archivos (5):** `app/repositories/payment_repository.py`, `app/repositories/reservation_repository.py`,
  `tests/conftest.py`, `tests/test_payment_repository.py`, `tests/test_reservation_repository.py`.
- **Cambios exactos:** Anexo I (P4). `PaymentRepository.lock_by_reference(reference)` (`FOR UPDATE`,
  `populate_existing`); `ReservationRepository.confirm(reservation_id)`, un `UPDATE` que el índice de fechas puede
  rechazar con `IntegrityError` (sin `SAVEPOINT`). La fixture `sent_to_postgresql` pasa de
  `tests/test_reservation_repository.py` a `tests/conftest.py`, porque ahora la usan dos archivos.
- **Tests (RED primero):** 8: `lock_by_reference` lee el intento de esa referencia, `None` para una desconocida,
  `FOR UPDATE` en PostgreSQL y la copia vieja reemplazada; `pending_attempt` no lleva `FOR UPDATE` en PostgreSQL (P13 b,
  aquí porque la fixture llega en esta fase); `confirm` confirma una `pending` sin confirmar la transacción,
  revive una vencida con la fecha libre, y deja que el índice rechace la de fecha tomada. Esperado:
  `7 failed, 1371 passed, 61 warnings` (el de `pending_attempt` pasa ya en RED: congela un método de F; lo mata MI3).
- **Criterio de aceptación:** compuerta en 0 con `1378 passed`, 99,23 %; MI1 a MI3 muertos.
- **Fuera de alcance:** quién decide confirmar (J).
- **Commit:**
  ```
  feat(payments): lock an attempt by reference and confirm a reservation

  The gateway's notice names an attempt by its reference, may arrive
  twice at once, and may confirm a reservation whose date another one
  took (BE-16, B1; ADR-0034).

  - app/repositories/payment_repository.py: lock_by_reference() reads
    the attempt FOR UPDATE, so a second notice of the same attempt
    waits for the first one on PostgreSQL.
  - app/repositories/reservation_repository.py: confirm() is one
    UPDATE. Only the index of live dates can refuse it, so the caller
    knows why without reading the error. No SAVEPOINT: the suite's
    sqlite3 driver does not nest one in its transaction.
  - tests/conftest.py: sent_to_postgresql moves here from the
    reservation repository tests, now that two files use it.
  - tests: both methods, with the lock in the SQL PostgreSQL gets, and
    no lock when a payment reads the attempt that is still open.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase J — El servicio aplica el aviso de la pasarela
- **Archivos (2):** `app/services/payment_service.py`, `tests/test_payment_settlement.py` (nuevo).
- **Cambios exactos:** Anexo J (P4, P6, P8). `handle_event(headers, body)` y `_settle`, y `_may_confirm` con las reglas
  de P6.
- **Tests (RED primero):** 24, sin dobles: el aviso aprobado confirma y deja sus dos filas; el mismo aviso dos veces
  cuenta una; rechazado y después aprobado (A6, B5); anulado y error; un aviso no terminado y uno de un intento que nadie
  empezó no cambian nada; uno sin firma no escribe nada; B1 con la reserva marcada vencida y sin marcar; B1 con la fecha
  tomada (el índice rechaza, se deshace y queda por devolver); paquete desactivado, en la papelera, fuera de franja,
  también tarde (B2, B3); el segundo pago, con su intento guardado a mano porque con P13 no tiene camino normal (red);
  otro monto; el día que es hoy y el de mañana; la tarea antes y después del
  aviso; sin la tabla de auditoría no queda nada; y lo que ven de una revivida los cinco lectores (P5). Esperado:
  `24 failed, 1378 passed, 61 warnings`.
- **Criterio de aceptación:** compuerta en 0 con `1402 passed`, 99,25 %; MJ1 a MJ5, MJ7 y MJ8 muertos; MJ6 vivo y
  declarado: solo PostgreSQL lo ve (PG6).
- **Fuera de alcance:** la ruta (K); devolver el dinero (BE-71).
- **Commit:**
  ```
  feat(payments): settle a payment from the gateway's notice

  The gateway notifies the result of each attempt, maybe late, twice or
  at the same time as the scheduled expiry. Its first result counts,
  and an approved payment confirms the reservation only while it can
  still be paid; otherwise it waits to be refunded (BE-16, B1 to B3,
  B5; ADR-0034).

  - app/services/payment_service.py: handle_event() lets the gateway
    check and read the notice, then locks the attempt and, if approved,
    the reservation. It confirms when the amount matches, the
    reservation is pending or expired, its package still offers the
    date and, if its window ended, its day is still ahead; the index of
    live dates decides whether an expired one's date is free. When that
    index refuses, everything rolls back and the notice is applied
    again as a payment to refund. Each change is audited by system with
    what changed.
  - tests/test_payment_settlement.py: every case of the ADR on the
    suite's database, signed by the fake gateway, and what the readers
    of ADR-0031 show of a revived reservation.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase K — El webhook, `POST /pagos/eventos`
- **Archivos (4):** `app/api/routers/payment.py` (nuevo), `app/main.py`, `tests/test_route_guards.py`,
  `tests/test_payment_webhook_route.py` (nuevo).
- **Cambios exactos:** Anexo K (P3). La ruta pública, que pasa el cuerpo sin tocar y responde `MessageResponse` con
  la constante `EVENT_RECEIVED`; su `include_router` con el prefijo `/pagos`; en el inventario, la ruta pública y su 400
  sin cuerpo.
- **Tests (RED primero):** 10 del webhook (de punta a punta: reservar, iniciar, el aviso aprobado, y `/reservas/mias` la
  muestra `confirmed`; el aviso dos veces; el rechazado; el de un intento que nadie empezó; 400 con otro secreto, sin
  firma y con el cuerpo cambiado; el cuerpo compacto que termina en CRLF, como lo escribe `echo` en `cmd`, firmado tal
  cual; 400 con un cuerpo firmado que no es un evento; B1 con la fecha tomada por la API) y
  2 del inventario. Esperado: `12 failed, 1401 passed, 61 warnings`.
- **Criterio de aceptación:** compuerta en 0 con `1413 passed`, 99,25 %, 117 archivos, mypy 112; MK1 y MK2 muertos.
- **Fuera de alcance:** una lista de IP de la pasarela (límite declarado).
- **Commit:**
  ```
  feat(payments): add the payment webhook, POST /pagos/eventos

  The gateway needs a public route to notify the result of each
  attempt; it signs every event and sends again whatever does not get a
  200 (BE-16; ADR-0034).

  - app/api/routers/payment.py: the route reads the body as it arrived,
    since the signature covers it, and answers 200 to every event the
    gateway signed, repeated or not, and 400 to one it did not.
  - app/main.py: the router, under /pagos.
  - tests: the webhook end to end with the fake gateway, and the
    inventory of ADR-0012: a public route, 400 without a body.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase L — Las tres docstrings que decían que no había pagos
- **Archivos (3):** `app/schemas/reservation.py`, `app/services/reservation_service.py`,
  `tests/test_reservation_counts.py`.
- **Cambios exactos:** Anexo L. Solo texto: ninguna línea de código ni de aserción cambia.
- **Tests (RED primero):** ninguno nuevo. RED: el patrón 4 de la verificación da 3 líneas; GREEN: 0.
- **Criterio de aceptación:** compuerta en 0 con las cifras de K; el patrón 4 → 0.
- **Fuera de alcance:** cualquier otro texto.
- **Commit:**
  ```
  docs(reservations): say that a confirmed reservation was paid

  Three docstrings still said that no payment existed and that the
  application confirmed nothing, which BE-16 made false: an approved
  payment confirms a reservation now, and a late one may revive it
  (ADR-0034).

  - app/schemas/reservation.py and app/services/reservation_service.py:
    the counts by status.
  - tests/test_reservation_counts.py: the module docstring.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David contra PostgreSQL (`cmd`; una ronda, después del commit de L; si sale solo hasta H, ver P10)

Desde `C:\projects\ecotur-asoprado`, con el contenedor `ecotur_postgres` (PostgreSQL 16, puerto **5432**; en este
Windows un PostgreSQL instalado escucha en el 5433) y el `.env` apuntando a él; la base está en `b81a3e6f0c52`.
**Medido por este plan:** las salidas de `alembic` (en SQLite, con un archivo propio), el comportamiento de la API (en
la suite) y la línea de Python que firma el aviso (en una copia, con las variables de la suite). **De memoria, sin
medir:** las salidas de `docker`, `psql` (macro `Q`), `findstr`, `netstat`, `timeout` y `start /b`, y que `start /b`
lance las dos peticiones a la vez; los bloques de `set`, `set /p`, `echo … >` y `curl` repiten las formas de BE-70 y
BE-82 sin haberse corrido. Cada salida, literal, a la bitácora y al handoff de la fase L, salvo la del login y los
tokens. Solo detiene lo que va en **negrita**. Ningún paso borra datos de la base: lo que se crea queda como prueba.
Cada bloque es un comando; cada `set`, uno solo; la ventana va dicha en cada paso.

**PG0 — antes de cambiar nada (ventana 1): la app y el contenedor ven la misma base.**

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

No imprime nada: define la macro `Q`.

```cmd
venv\Scripts\python.exe -m alembic current
```

Esperado: `b81a3e6f0c52` (sin `(head)`: la cabeza del código ya es `b16d2a7c4e91`).

```cmd
Q "SELECT version_num FROM alembic_version;"
```

Esperado (de memoria): una fila, `b81a3e6f0c52`. **Si las dos lecturas no dicen lo mismo, se detiene:** la app habla con
otra base (¿el 5433?).

**PG1 — el `.env` (lo cambia David, a mano; ningún agente lo lee).** Añade dos líneas y cambia dos, que al final vuelven
a su valor (PG-fin):

```
PAYMENT_GATEWAY=fake
PAYMENT_EVENTS_SECRET=<un valor propio, de 32 caracteres o más, que no se pega en ninguna parte>
RESERVATION_PAYMENT_MINUTES=1
UNPAID_RESERVATIONS_LIMIT=20
```

```cmd
findstr /b /c:"PAYMENT_GATEWAY=fake" /c:"RESERVATION_PAYMENT_MINUTES=1" /c:"UNPAID_RESERVATIONS_LIMIT=20" .env
```

Esperado (de memoria): esas tres líneas. **Si falta una, se detiene.**

```cmd
findstr /b /r /c:"PAYMENT_EVENTS_SECRET=..............................." .env >nul && echo hay-secreto
```

Esperado (de memoria): `hay-secreto` (el patrón pide 32 caracteres después del `=`); no muestra el secreto. **Si no
imprime nada, se detiene.**

**PG2 — la migración (ventana 1).**

```cmd
venv\Scripts\python.exe -m alembic upgrade head
```

Esperado (medido en SQLite): `Running upgrade b81a3e6f0c52 -> b16d2a7c4e91, payment_attempts: every attempt to pay a
reservation (BE-16)`.

```cmd
venv\Scripts\python.exe -m alembic check
```

Esperado (medido en SQLite): `No new upgrade operations detected.` **Si lista alguna operación, se detiene.**

```cmd
venv\Scripts\python.exe -m alembic downgrade -1
```

Esperado (medido en SQLite): `Running downgrade b16d2a7c4e91 -> b81a3e6f0c52, payment_attempts: every attempt to pay a
reservation (BE-16)`.

```cmd
Q "SELECT count(*) FROM pg_type WHERE typname = 'payment_status';"
```

Esperado (de memoria): `0` (la bajada quitó también el tipo). **Si da 1, se detiene:** la próxima subida fallaría.

```cmd
venv\Scripts\python.exe -m alembic upgrade head
```

Esperado: la misma línea de subida.

```cmd
Q "SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'payment_attempts' ORDER BY indexname;"
```

Esperado (de memoria; PostgreSQL reescribe la condición): cinco filas: `ix_payment_attempts_gateway_transaction_id`
y `ix_payment_attempts_reference` (`CREATE UNIQUE INDEX`), `payment_attempts_pkey`,
`uq_payment_attempt_one_kept_approval`, `… UNIQUE INDEX … (reservation_id) WHERE ((status = 'approved'::payment_status)
AND (NOT refund_due))`, y `uq_payment_attempt_one_pending`, `… UNIQUE INDEX … (reservation_id) WHERE (status =
'pending'::payment_status)`. **Si alguno de los dos últimos no tiene `WHERE`, se detiene.**

```cmd
Q "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = 'payment_attempts'::regclass ORDER BY conname;"
```

Esperado (de memoria): `ck_payment_attempts_amount_positive` (`CHECK ((amount > (0)::numeric))`),
`ck_payment_attempts_refund_only_if_approved`, `payment_attempts_pkey` y una `FOREIGN KEY (reservation_id) REFERENCES
reservations(id) ON DELETE RESTRICT`. **Si la clave no es `RESTRICT`, se detiene.**

**PG3 — la app, un paquete y dos turistas.** Ventana 2 (abierta hasta PG-fin; el 8000 lo reserva
`docker-compose.yml`):

```cmd
netstat -ano | findstr :8001
```

Esperado (de memoria): ninguna línea.

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

Esperado: `Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)`. Ventana 1, un paquete activo en `always`:

```cmd
Q "SELECT id, base_price FROM tourist_services WHERE is_available AND deleted_at IS NULL AND availability_mode = 'always' ORDER BY id LIMIT 1;"
```

Esperado (de memoria): una fila. Se anotan los dos valores: `set PKG=` y el id; `set CENTS=` y el precio por 100, sin
decimales (50000.00 → `5000000`). **Si no hay ninguna fila, se detiene** (se crea uno desde `/docs` y se repite).

```cmd
set PKG=pegue-el-id
```

```cmd
set CENTS=pegue-los-centavos
```

Dos turistas activos, T1 y T2 (si no existen, se crean desde `/docs`). Para cada uno, como en BE-70 (cada `set /p` en su
bloque; la clave se escribe en la pregunta y no queda en el historial):

```cmd
set /p CORREO=Correo del turista: 
```

```cmd
set /p CLAVE=Su clave: 
```

```cmd
set J={\"email\": \"%CORREO%\", \"password\": \"%CLAVE%\"}
```

```cmd
curl -s http://127.0.0.1:8001/usuarios/login -H "Content-Type: application/json" -d "%J%"
```

```cmd
set CLAVE=
```

Esperado: `{"access_token":"eyJ…","token_type":"bearer"}`. Se copia el valor sin comillas en `set T1=…` (y en la
segunda vuelta, `set T2=…`). Comprobación, que da `[eyJ]` (el token dura 30 minutos):

```cmd
echo [%T1:~0,3%] [%T2:~0,3%]
```

**La salida del login y el `set` del token no se copian a ninguna parte.** Después de los dos, `cls`.

La línea que firma un aviso con el secreto del `.env` (se arma una vez; no imprime nada):

```cmd
set C=from app.core.config import get_settings as s
```

```cmd
set C=%C%; from app.adapters.fake_payment_gateway import FakePaymentGateway as F
```

```cmd
set C=%C%; import sys; b = open(sys.argv[1], 'rb').read()
```

```cmd
set C=%C%; print(F(s().payment_events_secret).checksum(b))
```

**PG4 — dos avisos iguales a la vez (ventana 1).** T1 reserva el 10 feb 2027 e inicia el pago:

```cmd
set J={\"service_id\": %PKG%, \"reservation_date\": \"2027-02-10\"}
```

```cmd
curl -s http://127.0.0.1:8001/reservas/ -H "Authorization: Bearer %T1%" -H "Content-Type: application/json" -d "%J%"
```

Esperado: el JSON de la reserva, `"status":"pending"`. Se anota su `id`:

```cmd
set R1=pegue-el-id
```

Dos "Pagar" a la vez (E1, punto 5; P13 b), cada respuesta en su archivo:

```cmd
start /b curl -s -o p1.txt -X POST http://127.0.0.1:8001/reservas/%R1%/pagos -H "Authorization: Bearer %T1%" & curl -s -o p2.txt -X POST http://127.0.0.1:8001/reservas/%R1%/pagos -H "Authorization: Bearer %T1%"
```

```cmd
timeout /t 3 /nobreak >nul & type p1.txt p2.txt
```

Esperado (medido en la suite, una tras otra): dos veces el mismo JSON, `{"reference":"<32 hex>","status":"pending",
"amount":"<precio>","expires_at":"…","checkout_url":"https://pasarela-falsa.invalid/pagar/<la misma referencia>"}`.
**Si las dos referencias difieren, o una de las dos no es ese JSON, se detiene.**

```cmd
Q "SELECT count(*) FROM payment_attempts WHERE reservation_id = %R1%;"
```

Esperado (de memoria): `1`. **Si da 2, se detiene:** el bloqueo de la reserva no ordenó las dos llamadas. Se anota la
referencia:

```cmd
set REF=pegue-la-referencia
```

El aviso de aprobado, en un archivo (no imprime nada; sin espacio antes de `>`):

```cmd
echo {"event":"transaction.updated","data":{"transaction":{"id":"pg-1","reference":"%REF%","status":"APPROVED","amount_in_cents":%CENTS%,"payment_method_type":"CARD"}}}> evento.json
```

```cmd
venv\Scripts\python.exe -c "%C%" evento.json > firma.txt
```

No imprime nada: deja en `firma.txt` la firma de ese archivo (medido en una copia: 64 caracteres hexadecimales).

```cmd
set /p FIRMA=<firma.txt
```

```cmd
start /b curl -s -o r1.txt http://127.0.0.1:8001/pagos/eventos -H "X-Event-Checksum: %FIRMA%" --data-binary @evento.json & curl -s -o r2.txt http://127.0.0.1:8001/pagos/eventos -H "X-Event-Checksum: %FIRMA%" --data-binary @evento.json
```

```cmd
timeout /t 3 /nobreak >nul & type r1.txt r2.txt
```

Esperado: dos veces `{"success":true,"message":"Evento recibido."}` (medido en la suite, una tras otra).
**Si alguna es `{"detail":…}`, se detiene** (la firma o el archivo: `--data-binary` manda el archivo tal cual; `-d` le
quitaría el salto de línea y cambiaría la firma).

```cmd
Q "SELECT status, refund_due, gateway_transaction_id FROM payment_attempts WHERE reference = '%REF%';"
```

Esperado: `approved | f | pg-1`.

```cmd
Q "SELECT entity_name, count(*) FROM audit_logs WHERE action = 'UPDATE' AND performed_by = 'system' AND ((entity_name = 'Reservation' AND entity_id = '%R1%') OR (entity_name = 'PaymentAttempt' AND entity_id = (SELECT id::text FROM payment_attempts WHERE reference = '%REF%'))) GROUP BY entity_name ORDER BY entity_name;"
```

Esperado: `PaymentAttempt | 1` y `Reservation | 1`. **Si alguna cuenta es 2, se detiene:** los dos avisos no se
esperaron uno al otro.

**PG5 — un aviso de aprobado a la vez que el barrido (ventana 1).** T1 reserva el 11 feb 2027 e inicia el pago, igual
que en PG4 (`set J=` con `2027-02-11`, el `curl` de reservar, `set R2=…`, un solo `curl -s -X POST` de pagar con
`%R2%`, sin `start /b` ni `-o`, `set REF=…`,
el `echo` con `"id":"pg-2"`, la firma y `set /p FIRMA=`). Después se espera a que termine el plazo de 1 minuto:

```cmd
timeout /t 70 /nobreak
```

```cmd
start /b venv\Scripts\python.exe -m app.cli.expire_reservations & curl -s http://127.0.0.1:8001/pagos/eventos -H "X-Event-Checksum: %FIRMA%" --data-binary @evento.json
```

Esperado: `{"success":true,"message":"Evento recibido."}` y, del comando, `Reservas vencidas: 1` o `Reservas vencidas:
0`, según quién llegó primero (los dos son correctos).

```cmd
Q "SELECT status FROM reservations WHERE id = %R2%;"
```

Esperado: `confirmed` en los dos órdenes (B1: la fecha seguía libre). **Si dice `expired`, se detiene.**

```cmd
Q "SELECT changes FROM audit_logs WHERE entity_name = 'Reservation' AND entity_id = '%R2%' AND action = 'UPDATE' ORDER BY id;"
```

Esperado: o `{"status": {"new": "confirmed", "old": "pending"}}` solo (el aviso primero), o `{"status": {"new":
"expired", "old": "pending"}}` y después `{"status": {"new": "confirmed", "old": "expired"}}` (la tarea primero).
**Cualquier otra cosa detiene.**

**PG6 — la hora en SQL y B1 con la fecha tomada (ventana 1).** T1 reserva el 12 feb 2027 e inicia el pago, como en PG5
(`R3`, su `REF`, el `echo` con `"id":"pg-3"`, la firma). Se espera el minuto:

```cmd
timeout /t 70 /nobreak
```

```cmd
curl -s -i -X POST http://127.0.0.1:8001/reservas/%R3%/pagos -H "Authorization: Bearer %T1%"
```

Esperado: `HTTP/1.1 409 Conflict` y `{"detail":…}`: la columna dice todavía `pending`, pero la hora de PostgreSQL dice que
el plazo terminó (B4), y el intento abierto no se devuelve (E1). **Si da 201 o 200, se detiene.** T2 toma la misma
fecha:

```cmd
set J={\"service_id\": %PKG%, \"reservation_date\": \"2027-02-12\"}
```

```cmd
curl -s http://127.0.0.1:8001/reservas/ -H "Authorization: Bearer %T2%" -H "Content-Type: application/json" -d "%J%"
```

Esperado: `201` con `"status":"pending"` (su creación vence antes la de T1). Llega tarde el aviso de T1:

```cmd
curl -s http://127.0.0.1:8001/pagos/eventos -H "X-Event-Checksum: %FIRMA%" --data-binary @evento.json
```

Esperado: `{"success":true,"message":"Evento recibido."}`.

```cmd
Q "SELECT r.user_id, r.status, a.status, a.refund_due FROM reservations r LEFT JOIN payment_attempts a ON a.reservation_id = r.id WHERE r.service_id = %PKG% AND r.reservation_date = '2027-02-12' ORDER BY r.id;"
```

Esperado: la de T1, `expired | approved | t`; la de T2, `pending` sin intento. **Si la de T1 dice `confirmed`, o la
fila de T2 no está, se detiene:** el índice no rechazó la confirmación.

**PG-fin.** `Ctrl+C` en la ventana 2. En el `.env`, `RESERVATION_PAYMENT_MINUTES=30` y `UNPAID_RESERVATIONS_LIMIT=3`
(las dos de `PAYMENT_` se quedan), y:

```cmd
findstr /b /c:"RESERVATION_PAYMENT_MINUTES=30" /c:"UNPAID_RESERVATIONS_LIMIT=3" .env
```

Esperado: las dos líneas.

```cmd
del evento.json firma.txt r1.txt r2.txt p1.txt p2.txt
```

No imprime nada: borra los seis archivos de la prueba, que no son del repositorio.

## Verificación final

Desde la raíz del repo, en Git Bash, con todas las fases hechas. Los números cuentan también el texto que este plan
dicta (docstrings, comentarios, nombres de tests). Medidos en la copia final, en la del corte (H más A) y en `s0`
("eran"), salvo 19 y 20, que usan `git`.

```bash
# 1. Lo que nombra pagos en app, alembic y tests (patrón 1 de la verificación) → 774 líneas (eran 55; en el corte, 530)
grep -rniE "payment|pago|wompi|gateway|webhook|pasarela|checkout|transaction_id|refund|reembolso" app alembic tests --include=*.py | wc -l
# 2. Los ocho archivos nuevos de código y migración → 8 (eran 0; en el corte, 7: falta app/api/routers/payment.py)
ls app/models/payment.py app/repositories/payment_repository.py app/services/payment_gateway.py app/services/payment_service.py app/adapters/fake_payment_gateway.py app/schemas/payment.py app/api/routers/payment.py alembic/versions/b16d2a7c4e91_payment_attempts.py 2>/dev/null | wc -l
# 3. Escrituras de status (patrón 2) → 3 líneas (eran 2; en el corte, 2): el alta (pending), el barrido (expired) y confirm (confirmed)
grep -rnE "status\s*=\s*ReservationStatus|\.values\(status=" app --include=*.py
# 4. El grep de la fila (patrón 3) → 2 líneas (era 1; en el corte, 1): el alta, y _may_confirm, que lee la columna solo para
#    dejar fuera confirmed y cancelled; si está viva lo decide _holds_its_date, en lock()
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v "app/repositories/reservation_repository.py"
# 5. Textos que dan por hecho que no hay pagos (patrón 4) → 0 (eran 3; en el corte, 3)
grep -rniE "before payments|needs no payment" app tests --include=*.py | wc -l
# 6. Inventario de rutas (patrón 5) → 53 líneas (eran 49; en el corte, 51)
grep -nE "ProtectedRoute\(|\(\"(GET|POST|PUT|PATCH|DELETE)\"," tests/test_route_guards.py | wc -l
# 7. Códigos en main.py (patrón 5) → 20 líneas (eran 18; en el corte, 20)
grep -n "HTTP_" app/main.py | wc -l
# 8. Cabeza de Alembic (patrón 6): la que cuelga de b81a3e6f0c52 → la migración nueva (era ninguna); de ella → 0
grep -l "down_revision.*'b81a3e6f0c52'" alembic/versions/*.py; grep -l "down_revision.*'b16d2a7c4e91'" alembic/versions/*.py | wc -l
# 9. Ningún <fecha> sin sustituir en los dos ADR del Anexo A → 0 (en las copias medidas, 2: la pone la fase A)
cat docs/adr/0002-modelo-de-reservas.md docs/adr/0034-*.md | grep -c "<fecha>"
# 10. La capa de adaptadores en los contratos → 2 (eran 0)
grep -c "app.adapters" pyproject.toml
# 11. Excepciones registradas → 16 (eran 14)
grep -cE "Error: status\.HTTP_" app/main.py
# 12. Las variables nuevas, en .env.example y en el conftest.py de la raíz → 2 y 2 (eran 0 y 0)
grep -c "^PAYMENT_" .env.example; grep -c "\"PAYMENT_" conftest.py
# 13. assert en app/ → 1 (eran 0; en el corte, 0): el de la clave foránea, en payment_service.py
grep -rnE "^\s*assert " app --include=*.py | wc -l
# 14. Lecturas con bloqueo → 2 (eran 0; en el corte, 1)
grep -rn "with_for_update" app --include=*.py | wc -l
# 15. Ningún SAVEPOINT (P4) → 0
grep -rniE "begin_nested|savepoint" app --include=*.py | wc -l
# 16. Routers incluidos → 5 (eran 4; en el corte, 4)
grep -c "include_router" app/main.py
# 17. ADR-0034 → 1
ls docs/adr/0034-*.md | wc -l
# 18. Compuerta → exit 0; 1413 passed, 61 warnings; cobertura ≥ 99,15 % (medido 99,25 %); 117 files; mypy 0 en 112; 4 kept
#     (en el corte: 1370 passed, 99,23 %, 114, 109)
./venv/Scripts/python.exe scripts/check.py
# 19. Alcance → 37 archivos: app 17 (8 nuevos), tests 14 (7 nuevos), alembic 1, docs/adr 2 (1 nuevo), y .env.example,
#     conftest.py y pyproject.toml (medido con diff -rq entre s0 y la copia final; en el corte, 30: app 14 (7 nuevos), tests 10 (5 nuevos), alembic 1, docs/adr 2 y los tres de la raíz)
git diff --name-only 277075a HEAD -- app alembic tests docs/adr .env.example conftest.py pyproject.toml | wc -l
# 20. Ningún commit con ! (contrato aditivo, ADR-0025) → 0
git log --format=%s 277075a..HEAD | grep -c '!:'
# 21. Una sola cabeza → b16d2a7c4e91 (head) (medido en la copia con DATABASE_URL de SQLite; en el repo la da el .env)
./venv/Scripts/python.exe -m alembic heads
# 22. El índice de un solo intento abierto (E1, punto 5; P13 a): el modelo, el docstring de pending_attempt y la
#     migración, que lo crea y lo quita → 4
#     (eran 0; en el corte, 4)
grep -rn "uq_payment_attempt_one_pending" app alembic --include=*.py | wc -l
```

## Residuales

- **R1 — La viñeta de AGENTS §3** (aviso D de la adenda; David la lee entera y la commitea después de la última
  auditoría). Texto propuesto: "**Pagos (ADR-0034):** el servicio de pagos solo conoce el puerto `PaymentGateway`
  (`app/services/payment_gateway.py`); los adaptadores viven en `app/adapters/`, una capa del contrato entre `app.api |
  app.cli` y `app.services`, sin FastAPI ni Starlette, y `Settings.payment_gateway` elige uno (hoy solo `fake`). Cada
  intento de pago es una fila de `payment_attempts`, también el rechazado, y una reserva tiene uno solo sin resultado
  (`uq_payment_attempt_one_pending`): iniciar otro pago lo devuelve (200) y no crea otro. El webhook
  (`POST /pagos/eventos`) lee el
  cuerpo sin tocar, responde 200 a todo aviso firmado y 400 al que no, y cuenta el primer resultado de cada intento. Un
  pago aprobado confirma la reserva solo si todavía se puede pagar, o si venció con la fecha libre y su día por delante;
  si no, queda `refund_due`, y nadie lo devuelve hasta `(backlog BE-71)`. Quien bloquee las dos filas lo hace en orden:
  intento, después reserva." Además, la viñeta "Comandos fuera de la web" dice "contrato de capas `app.api | app.cli`":
  sigue siendo cierto (los adaptadores son la capa de abajo).
- **R2 — `PAYMENT_EVENTS_SECRET` en cada entorno antes de recibir el código.** Sin ella la aplicación no arranca
  (medido: `test_missing_required_variable_fails_naming_it[payment_events_secret]`). La Web App de `develop` la
  necesita antes del merge; `staging` y `main`, antes de su promoción; cada una con un valor propio. Destino: la
  descripción del PR (skill `pr-author`) y la nota de cierre de la fila BE-16.
- **R3 — Nadie ve un pago por devolver salvo la tabla.** Hasta BE-71 hay que buscarlo con SQL (`refund_due`). Destino:
  nota en las filas BE-71 y BE-77 ("listar los intentos `refund_due` con su reserva y su turista").
- **R4 — Simular un pago desde el cliente con el adaptador falso.** Hoy se firma con la línea de Python de PG3 y se
  manda con `curl`; el cliente (FE-13) no tiene cómo. Sugerencia de fila nueva, **BE-88**: "Una forma de simular el
  resultado de un pago con el adaptador falso, solo cuando `PAYMENT_GATEWAY=fake`, para probar FE-13 sin Wompi" — que
  entre y en qué bloque lo decide David.
- **R5 — La hora del pago es la del aviso, no la de la pasarela.** `settled_at` es el reloj de la aplicación cuando
  procesa el aviso; Wompi manda además `sent_at` (leído). Destino: nota en la fila BE-27 (guardar la hora de la
  pasarela si BE-77 la necesita).
- **R6 — La suite corre `sqlite3` en su modo de transacciones heredado,** donde un `SAVEPOINT` emitido antes de una
  escritura no participa de la transacción (medido: `1 failed, 1412 passed, 61 warnings`). Con `autocommit=False` en el motor de la suite
  (`9 failed, 1404 passed, 61 warnings`). Destino: nota en la fila BE-31.
- **R7 — Un cambio posterior del resultado de una transacción no se aplica** (Wompi puede anular una aprobada:
  `VOIDED`). Destino: nota en las filas BE-27 y BE-71.
- **R8 — Un intento abandonado se reutiliza** (nadie pagó ni llegó aviso; E1, punto 5): la llamada siguiente lo
  devuelve mientras la reserva se pueda pagar, y solo queda `pending` para siempre el de una reserva que ya no se puede
  pagar (vencida, cancelada o de un paquete retirado). Destino: nota en la fila BE-77 (mostrar ese intento como "sin
  resultado").
- **R9 — Un aviso más de S5** (`HTTP_422_UNPROCESSABLE_ENTITY`): el test del id que no es un número (fase H) pasa por el
  handler del 422; los avisos de la suite pasan de 60 a 61. Destino: nota en la fila S5.
- **R10 — El primer `assert` de `app/`** (fase J), sostenido por la clave foránea. Si David prefiere ninguno, la
  alternativa es un método del repositorio que no devuelva `None`. Destino: ninguno salvo que David lo pida.
- **R11 — El intento que se devuelve, frente a la pasarela real** (E1, punto 5; P13 g). Con el adaptador falso nadie
  cobra. Con Wompi hay que comprobar en su entorno de pruebas que una referencia devuelta no se cobra dos veces y qué
  hace su página con una referencia que ya tiene una transacción `PENDING` (la sesión Mentor leyó, en extracto, que una
  referencia repetida da 422 "Duplicate reference"). Destino: nota en la fila BE-27.

## Referencias

Context7 no conectó: ninguna línea de abajo sale de Context7. Las versiones son las instaladas en el `venv/`.

- SQLAlchemy · 2.0.48 · `Result.scalar_one_or_none`, `Select.with_for_update`,
  `execution_options(populate_existing=True)` (leído en el docstring de
  `Query.populate_existing`, `sqlalchemy/orm/query.py`), evento `do_orm_execute` y `ORMExecuteState.statement`, y la
  sección "Transactions with SQLite and the sqlite3 driver" (leída en `sqlalchemy/dialects/sqlite/base.py`) ·
  https://docs.sqlalchemy.org/en/20/orm/queryguide/api.html#populate-existing ·
  https://docs.sqlalchemy.org/en/20/orm/session_events.html#execute-events ·
  https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#sqlite-transactions
- Alembic · 1.18.4 · `MigrationContext.configure(…, opts={"as_sql": True})`, como los tests de migración que ya existen ·
  https://alembic.sqlalchemy.org/en/latest/offline.html
- Pydantic · 2.12.5 · `StrictInt` y `BaseModel.model_validate_json` · https://docs.pydantic.dev/2.12/concepts/strict_mode/
  · https://docs.pydantic.dev/2.12/api/base_model/
- FastAPI · 0.135.1, Starlette · 1.3.1 · `Request.body()` y `Request.headers` · https://fastapi.tiangolo.com/advanced/using-request-directly/
  · https://www.starlette.io/requests/
- FastAPI · 0.135.1 · el `Response` que inyecta la ruta para cambiar su código (leído en `fastapi/routing.py`,
  `_build_response_args`: el código que se le fija gana al del decorador) y `responses` en el decorador; las dos
  páginas, sin leer en esta sesión (no tiene herramienta web), y lo medido en la suite ·
  https://fastapi.tiangolo.com/advanced/response-change-status-code/ ·
  https://fastapi.tiangolo.com/advanced/additional-responses/
- Python · 3.14.3 · `hmac.new` y `hmac.compare_digest` · https://docs.python.org/3/library/hmac.html
- Wompi · documentación pública, sin versión · "Events" y "Widget & Checkout Web", leídas enteras el 18 dic 2026 ·
  https://docs.wompi.co/en/docs/colombia/eventos/ · https://docs.wompi.co/en/docs/colombia/widget-checkout-web/
- Stripe · documentación pública · "How PaymentIntents and SetupIntents work" (entera) y "Receive Stripe events in your
  webhook endpoint" (en extracto), 18 dic 2026 · https://docs.stripe.com/payments/paymentintents/lifecycle ·
  https://docs.stripe.com/webhooks
- PostgreSQL · 16 · 13.2.1 y 13.3.2, en extracto, 18 dic 2026 · https://www.postgresql.org/docs/16/transaction-iso.html ·
  https://www.postgresql.org/docs/16/explicit-locking.html
- RFC 2606, §2, en extracto · https://www.rfc-editor.org/rfc/rfc2606
- Stripe, "The Payment Intents API", y Wompi, "Transacciones" · las leyó la sesión Mentor para E1 (punto 5); esta sesión
  no las leyó y ADR-0034 no las cita · https://docs.stripe.com/payments/payment-intents ·
  https://docs.wompi.co/en/docs/colombia/transacciones/

## Anexos — parches exactos de cada fase

Cada Anexo es la salida literal de `git diff` entre el estado anterior y el de su fase, en el repositorio de trabajo del
scratchpad, con los archivos ya formateados por `ruff`. Se aplica desde la raíz del repo con `git apply <archivo>`,
después de copiar a un archivo temporal (fuera del repo) el bloque `diff` que sigue a su título, sin las dos líneas de
la cerca. Medido: los doce, extraídos de este archivo, se aplican en orden sobre una copia limpia y la dejan igual al
estado final; A a H solos, igual al del corte.

### Anexo A — fase A (ADR-0034 y la línea de estado de ADR-0002)

```diff
diff --git a/docs/adr/0002-modelo-de-reservas.md b/docs/adr/0002-modelo-de-reservas.md
index 18a7b75..7eb5996 100644
--- a/docs/adr/0002-modelo-de-reservas.md
+++ b/docs/adr/0002-modelo-de-reservas.md
@@ -3,7 +3,9 @@
 - **Estado:** aceptado (David, oct 23, validado verbalmente con la gerencia de ASOPRADO el 23 oct 2026). **Superado
   parcialmente por ADR-0028** (11 dic 2026): una reserva la hace una cuenta de turista, no cualquier usuario. **Y por
   ADR-0031** (14 dic 2026): calcular la disponibilidad no vence ninguna reserva. **Y por ADR-0032** (16 dic 2026): ya hay
-  una tarea programada que vence las reservas sin pagar. El resto sigue vigente.
+  una tarea programada que vence las reservas sin pagar. **Y por ADR-0034** (<fecha>): un pago aprobado confirma una
+  `pending` solo si todavía se puede pagar, y puede confirmar una reserva vencida cuya fecha sigue libre. El resto sigue
+  vigente.
 - **Ubicación en el repo:** `docs/adr/0002-modelo-de-reservas.md`
 
 ## Decisión (resumen)
diff --git a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
new file mode 100644
index 0000000..e784496
--- /dev/null
+++ b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
@@ -0,0 +1,202 @@
+# ADR-0034 — El pago de una reserva pasa por un puerto de dos sentidos, cada intento queda guardado y un pago que ya no puede confirmar queda por devolver
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-16)
+- **Propuesta:** Claude, `plan-redactor` (18 dic 2026), sobre las decisiones de David en la fila BE-16 del backlog y en
+  las que la citan (30 nov a 3 dic), en la adenda de la verificación (18 dic, de las 10:36 a las 11:31: A1 a A13 y B1
+  a B9), las propuestas P1 a P12 del plan y la enmienda E1 del plan (18 dic, de las 14:30 a las 15:17), donde David
+  decidió sobre ellas y fijó un solo intento de pago abierto por reserva
+- **Ubicación en el repo:** `docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md`
+- **Supersede parcialmente:** ADR-0002, en la primera transición de su "Máquina de estados" (`pending` —pago
+  aprobado→ `confirmed`): un pago aprobado confirma una `pending` solo si todavía se puede pagar (punto 8), y también
+  puede confirmar una reserva vencida (punto 8). El resto de ADR-0002 y su addendum siguen vigentes.
+- **Complementa, sin superseder:** ADR-0028 (punto 7: la definición de reserva viva no cambia; ver Consecuencias),
+  ADR-0029 (los códigos), ADR-0030 (la transacción), ADR-0021 (la auditoría) y ADR-0026 (borrar no borra lo que cuelga
+  de una reserva).
+- **Origen:** backlog BE-16; `docs/deuda/BE-16/verificacion.md` (y su adenda del 18 dic); `docs/deuda/BE-16/plan.md`.
+  Relación: ADR-0002 (el "ADR de pagos, pendiente" de su sección "Fuera de alcance" es este), ADR-0009 (punto 3: una
+  transición nueva en una máquina de estados aceptada es un ADR nuevo), ADR-0012 (guard de turista; ruta pública),
+  ADR-0013 (dos campos de `Settings`), ADR-0024 (el router arma la respuesta), ADR-0025 (contrato aditivo), ADR-0031
+  (las consultas muestran el estado real), ADR-0032 (la tarea que vence las reservas).
+
+## Contexto
+
+ADR-0002 fijó que una `pending` pasa a `confirmed` con el pago aprobado y dejó la pasarela para "el ADR de pagos,
+pendiente". Hasta BE-16 nada escribía `confirmed`. El dinero pasa por un tercero que avisa después: Wompi manda el
+resultado final de una transacción por un evento firmado y, si no recibe un 200, lo manda otra vez a los 30 minutos, a
+las 3 horas y a las 24 horas. Ese aviso puede llegar tarde, dos veces o a la vez que la tarea que vence las reservas
+(ADR-0032) o que la creación de otra reserva en la misma fecha. David decidió, del 30 nov al 18 dic, qué no se paga
+(un paquete desactivado o en la papelera, una fecha que salió de la franja, una reserva cuyo plazo terminó), qué se
+guarda (cada intento, también el rechazado, con su hora y su resultado: el caso de la turista rechazada a las 10:05,
+aprobada a las 10:20, que reclama dos débitos), quién paga (solo el turista dueño), cuántos intentos puede tener
+abiertos una reserva (uno) y qué pasa con el aviso que llega cuando la reserva ya no se podía pagar (queda por
+devolver; una reserva vencida se confirma solo si su paquete sigue ofreciendo su fecha y ninguna otra reserva viva la
+tiene). El código no tenía ningún puerto ni adaptador: el único precedente de integración externa es una clase concreta
+en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.
+
+## Decisión
+
+1. **Un puerto de dos sentidos** (A1): `PaymentGateway`, en `app/services/payment_gateway.py`, con
+   `start_payment(PaymentRequest) -> Checkout` (preparar el pago de un intento) e
+   `interpret_event(headers, body) -> PaymentEvent` (comprobar que un aviso viene de la pasarela y leerlo). La petición
+   lleva la referencia, el monto y la hora en que termina el plazo de la reserva (P9: una pasarela que admite una hora
+   límite, como el `expiration-time` de Wompi, deja de cobrar cuando el plazo termina). El evento lleva la referencia,
+   el id de la transacción en la pasarela, el resultado, el monto cobrado y el medio de pago. El servicio de pagos solo
+   conoce el puerto.
+2. **Los adaptadores viven en `app/adapters/`** (P2), una capa del contrato de capas de import-linter entre
+   `app.api | app.cli` y `app.services`: un adaptador importa el puerto que implementa, y ningún servicio importa un
+   adaptador. El contrato que prohíbe FastAPI y Starlette a los servicios se lo prohíbe también a los adaptadores:
+   reciben las cabeceras como un `Mapping` y el cuerpo como bytes. Qué adaptador responde lo dice
+   `Settings.payment_gateway` (`PAYMENT_GATEWAY`, A13), que hoy solo admite `fake`: cualquier otro valor detiene la
+   aplicación al arrancar. `(backlog BE-27)` añade `wompi`.
+3. **El adaptador falso** (`FakePaymentGateway`, P2) no usa la red ni cobra. Su página de pago es
+   `https://pasarela-falsa.invalid/pagar/<referencia>`, de un dominio que nunca resuelve. No decide el resultado: quien
+   simula el pago lo elige, y `notice` arma el aviso que la pasarela mandaría, con la forma del `transaction.updated` de
+   Wompi y firmado con un HMAC-SHA256 del cuerpo entero con `PAYMENT_EVENTS_SECRET`, en la cabecera `X-Event-Checksum`.
+   Así notifica sin red: la suite, o quien prueba a mano, manda ese aviso al webhook. El secreto es un campo obligatorio
+   de `Settings`, sin valor por defecto.
+4. **Una fila por intento** (A6, A9; P1): la tabla `payment_attempts` guarda cada intento de pago de una reserva, el
+   rechazado también, con `reference` (la que la aplicación da a la pasarela), `status` (`pending`, `approved`,
+   `declined`, `voided` o `error`), `amount` (el precio congelado de la reserva), `gateway_transaction_id`,
+   `payment_method`, `refund_due`, `created_at` (cuándo empezó) y `settled_at` (cuándo llegó su resultado). **La base
+   garantiza:** que una referencia y una transacción de la pasarela se guardan una sola vez (índices únicos); que una
+   reserva conserva un solo pago aprobado (`uq_payment_attempt_one_kept_approval`, índice único parcial sobre
+   `reservation_id` donde `status = 'approved' AND NOT refund_due`, con la misma condición en PostgreSQL y en SQLite);
+   que una reserva tiene a lo sumo un intento sin resultado (`uq_payment_attempt_one_pending`, índice único parcial
+   sobre `reservation_id` donde `status = 'pending'`, con la misma condición en los dos dialectos: punto 6); que solo
+   un pago aprobado puede quedar por devolver (`ck_payment_attempts_refund_only_if_approved`); que el monto
+   es positivo (`ck_payment_attempts_amount_positive`); y que borrar una reserva no borra sus intentos (clave foránea
+   `ON DELETE RESTRICT`, como ADR-0026). **El código decide** qué resultado toma un intento, cuándo queda por devolver y
+   la hora. Lo que pide A7 (si se pagó, cuándo, con qué medio, en qué momento de su plazo) sale de estas filas y de la
+   reserva; mostrarlo es `(backlog BE-77)`.
+5. **Dos rutas** (P3): `POST /reservas/{reservation_id}/pagos`, con el guard de turista, responde 201 con
+   `reference`, `status`, `amount`, `expires_at` y `checkout_url` cuando crea un intento, y 200 con el mismo cuerpo
+   cuando devuelve el que espera su resultado (punto 6); y `POST /pagos/eventos`, pública, es el webhook.
+6. **Iniciar un pago** (B4, B6, A10; P7) bloquea la fila de la reserva y comprueba, en este orden: que la reserva
+   existe y es del turista que llama (404, con el mismo cuerpo para una reserva de otro turista que para un id que no
+   existe: ADR-0029, puntos 3 y 4); que no está pagada, que no está cancelada y que su plazo no terminó, por la hora y
+   no por la columna (409); y que su paquete no está en la papelera, está activo y ofrece su fecha (409). Los dos 409
+   son `ReservationNotPayableError`. **Un solo intento abierto por reserva** (David, E1): si la reserva que pasa esas
+   comprobaciones tiene un intento sin resultado, la llamada no crea otro; devuelve ese mismo, con su referencia y su
+   página de pago, y no deja fila de auditoría, porque nada cambia (ADR-0021). Si no tiene ninguno, crea uno nuevo, con
+   su referencia, y lo audita. Así, después de un rechazo, una anulación o un error, la siguiente llamada crea otro
+   intento (B5) y los dos quedan guardados (A6); lo mismo después de un pago aprobado que quedó por devolver, mientras
+   la reserva se pueda pagar (punto 8). Una reserva que ya no se puede pagar responde su 409 tenga o no un intento
+   abierto. Las razones de David: en una demostración, quien pulse "Pagar" dos veces no debe llevarse la impresión de
+   una pasarela de juguete; cada pago redundante abriría una devolución; y nadie debe poder abrir intentos sin límite.
+7. **El aviso** (P3, P4): el webhook lee el cuerpo tal como llegó, porque la firma lo cubre, y el adaptador la
+   comprueba antes de leer nada. Un aviso sin firma válida, o que no se puede leer, responde 400
+   (`InvalidPaymentEventError`) y no escribe nada. Todo aviso firmado responde 200, también el repetido, el de un
+   intento que nadie empezó y el de una transacción que no terminó, porque la pasarela reintenta lo que no recibe un 200.
+   **Idempotencia:** cuenta el primer resultado final de cada intento; un intento que ya tiene resultado no cambia, y
+   su transacción no puede guardarse en otro (índice único).
+8. **Qué hace un pago aprobado** (A3, B1 a B3; P6, decidida por David en E1). Confirma la reserva si el monto cobrado
+   es el del intento, la reserva está `pending` o `expired`, y su paquete no está en la papelera, está activo y ofrece
+   su fecha. **Una reserva vencida** (B1) se confirma solo si su paquete sigue ofreciendo su fecha y ninguna otra
+   reserva viva la tiene; lo segundo lo decide el índice `uq_reservation_active_service_date`. Para David no son dos
+   reglas que se cruzan sino dos escenarios distintos: en uno el paquete estuvo siempre activo y en el otro no, y "por
+   algo el admin habrá desactivado el paquete". **Excepción declarada** (David, E1): una reserva vencida cuyo día ya es
+   hoy o ya pasó, en Colombia, no revive, aunque su fecha esté libre y su paquete la ofrezca; de no ser por la poca
+   antelación, reviviría. Nadie reserva para el mismo día (ADR-0028, punto 2), y la pasarela reintenta un aviso hasta 24
+   horas después. En cualquier otro caso el intento queda `approved` y marcado `refund_due`, y la reserva no cambia:
+   una reserva ya pagada, una cancelada, una cuyo paquete se retiró o cuya fecha salió de la franja, un monto distinto,
+   o una vencida cuyo día ya llegó o cuya fecha tomó otra. Un segundo pago aprobado de una reserva ya pagada queda por
+   devolver: con el punto 6 no tiene un camino normal, y la regla y su índice quedan como red. Un intento rechazado,
+   anulado o con error guarda su resultado y deja la reserva como estaba (B5).
+9. **Concurrencia** (P4): el aviso bloquea la fila del intento y después la de la reserva (`SELECT … FOR UPDATE`, con
+   la copia de la sesión reemplazada por la guardada). En PostgreSQL, un segundo aviso del mismo intento espera y
+   después lo encuentra con resultado; la tarea que vence y la creación de otra reserva esperan a la fila de la reserva,
+   o la encuentran ya vencida. Cuando el índice de fechas rechaza la confirmación, se deshace todo y el aviso se aplica
+   otra vez sin confirmar, como pago por devolver, sin leer el texto del error (el patrón de ADR-0028, punto 11: es el
+   único índice que esa escritura puede romper). Sin `SAVEPOINT`. Iniciar un pago bloquea solo la reserva y lee el
+   intento abierto sin bloquearlo, para no invertir ese orden: dos llamadas a la vez las ordena el bloqueo de la
+   reserva, y la segunda encuentra el intento de la primera.
+10. **Auditoría** (ADR-0021; P8): iniciar un pago deja un `CREATE` del intento con la cédula del turista y el intento
+    como se guardó (`reservation_id`, `reference`, `status`, `amount`). El resultado deja un `UPDATE` del intento, de
+    autor `system`, con lo que cambió (`status`, `gateway_transaction_id`, `payment_method`, `settled_at` y, si
+    queda por devolver, `refund_due`). Una confirmación deja además un `UPDATE` de la reserva, de autor `system`, con
+    `{"status": {"old": "pending" o "expired", "new": "confirmed"}}`. Un intento rechazado no cambia la reserva y no
+    deja fila de reserva. Devolver el intento abierto no deja ninguna fila. La pasarela no es una persona: su autor es
+    `system`, como el de un vencimiento (ADR-0028, punto 9).
+11. **Límites declarados.** Hasta `(backlog BE-71)` nadie devuelve de forma automática un pago marcado `refund_due`
+    (B1). Un cambio posterior del resultado de una transacción (Wompi puede anular una aprobada) no se aplica: cuenta el
+    primero. Si la pasarela avisara de otra transacción con una referencia que ya tiene resultado, tampoco: Wompi no
+    deja usar dos veces una referencia. No hay lista de direcciones permitidas: la firma es la única prueba de origen.
+    Un intento abandonado (nadie pagó ni llegó aviso) se devuelve en la llamada siguiente mientras la reserva se pueda
+    pagar; queda `pending` para siempre el de una reserva que ya no se puede pagar (vencida, cancelada o de un paquete
+    retirado). Con el adaptador falso nadie cobra: que no se cobre dos veces sobre una misma referencia lo impide la
+    pasarela real, y comprobarlo en su entorno de pruebas es de `(backlog BE-27)`. SQLite no bloquea filas: lo
+    concurrente lo prueba David contra PostgreSQL.
+12. **Fuera de este ADR:** el adaptador de Wompi (BE-27), devolver dinero y las cancelaciones (BE-71, BE-72, BE-85),
+    los ingresos (BE-75), la consulta completa de una reserva (BE-77) y el cliente (FE-13).
+
+## Consecuencias
+
+- **Contrato nuevo, aditivo** (ADR-0025): dos rutas; ninguna respuesta existente cambia, ningún commit lleva `!`.
+- **Variable nueva y obligatoria:** sin `PAYMENT_EVENTS_SECRET` la aplicación no arranca. Cada entorno (`develop`,
+  `staging`, `main`) la necesita antes de recibir este código, con un valor propio que nadie más conozca: quien lo
+  conozca puede confirmar reservas sin pagar mientras el adaptador sea el falso.
+- **Una reserva vencida puede volver a tener su fecha.** ADR-0028, punto 7, se sigue leyendo igual: una reserva vencida
+  no tiene fecha mientras siga vencida; si un pago la confirma, desde ese instante es viva. Medido: una reserva revivida
+  sale `confirmed` en las cuatro consultas de ADR-0031, ocupa su día en el calendario y deja de contar en la espera por
+  reservas sin pagar (ADR-0028, punto 6).
+- **Un pago por devolver es dinero recibido sin servicio:** hasta BE-71, alguien de ASOPRADO tiene que verlo y
+  devolverlo a mano; hoy solo lo dice la tabla (`refund_due`) y su fila de auditoría.
+- El orden fijo de los bloqueos (intento, después reserva) es el que evita que dos avisos se esperen el uno al otro; un
+  código nuevo que bloquee las dos filas lo respeta.
+- **Pulsar "Pagar" otra vez antes del resultado lleva a la misma página:** el cliente trata el 200 y el 201 igual. Un
+  intento abandonado no deja la reserva sin salida: se vuelve a ofrecer mientras la reserva se pueda pagar.
+- Lo que la suite sobre SQLite no ve (los bloqueos, dos avisos a la vez, un aviso a la vez que la tarea, el índice que
+  rechaza en PostgreSQL) lo prueba David antes del PR (BE-31).
+
+## Alternativas consideradas
+
+1. **Columnas de pago en la reserva, o una fila de pago por reserva que se actualiza** (P1). No elegida: no guarda el
+   intento rechazado de las 10:05 junto al aprobado de las 10:20 (A6). Medida: con una fila por reserva fallan quince
+   pruebas, entre ellas la del intento rechazado seguido del aprobado y las de un intento nuevo después de un resultado.
+2. **El puerto y el adaptador en `app/core/`, como el almacenamiento** (P2). No elegida: fuera de los contratos, un
+   servicio podría importar el adaptador sin que import-linter lo note. Medido.
+3. **`SAVEPOINT` para que el índice rechace solo la confirmación** (P4). No elegida: con el controlador `sqlite3` en su
+   modo de transacciones heredado, un `SAVEPOINT` emitido antes de cualquier escritura no participa de la transacción y
+   su `RELEASE` confirma; en la suite, la confirmación quedaba aunque la transacción se deshiciera. Medido. Arreglarlo
+   pide cambiar cómo abre transacciones el motor de toda la suite, y ese cambio, medido, la deja sin hacer cumplir las
+   claves foráneas.
+4. **Responder 404 a un aviso de un intento que no existe, 401 a uno sin firma o 202 a todos** (P3). No elegidas: la
+   pasarela reintentaría un aviso que nunca podrá aplicarse; el 401 de la aplicación pide un token `Bearer`; Wompi solo
+   da por entregado un 200. Medidas.
+5. **Confirmar una reserva vencida con la fecha libre aunque su paquete se haya retirado o su fecha haya salido de la
+   franja** (P6). No elegida: lo decidió David, con su razón: "por algo el admin habrá desactivado el paquete". Medida.
+6. **Sin filas de auditoría para los intentos: la tabla es su propio registro** (P8). No elegida: el alta y el cambio de
+   un intento son un alta y un cambio de estado (ADR-0021). Medida.
+7. **403 para la reserva de otro turista** (P7). No elegida: deja ver qué reservas existen (ADR-0029, punto 4). Medida.
+8. **Un intento nuevo en cada llamada** (la opción que el plan midió primero). No elegida por David (E1): cada pago
+   redundante abriría una devolución y nadie tendría límite para abrir intentos. Medida.
+9. **No dejar iniciar otro pago hasta que la pasarela responda** (la idea inicial de David). No elegida, por él: quien
+   abre la página y la cierra sin pagar no recibe nunca un aviso, y la reserva vencería sin salida. No medida.
+
+## Evidencia
+
+- Medido en copias del repositorio (plan de BE-16, "Qué medí y qué no"): la suite con los casos de este ADR, los
+  mutantes de cada regla y las alternativas 1 a 8.
+- Wompi, "Events" (https://docs.wompi.co/en/docs/colombia/eventos/) y "Widget & Checkout Web"
+  (https://docs.wompi.co/en/docs/colombia/widget-checkout-web/), leídas enteras el 18 dic 2026: el aviso
+  `transaction.updated` con un estado final, el 200 que pide y sus tres reintentos, la firma SHA256 en el cuerpo y en
+  `X-Event-Checksum`; "once a reference is used for a payment on your account, it will not be possible to use it
+  again"; y el parámetro `expiration-time`.
+- Stripe, "How PaymentIntents and SetupIntents work" (https://docs.stripe.com/payments/paymentintents/lifecycle),
+  leída entera el 18 dic 2026: "Create the PaymentIntent as soon as you know the amount to charge so Stripe can record
+  all attempted payments", y un intento rechazado deja el pago listo para intentarse otra vez.
+- Stripe, "Receive Stripe events in your webhook endpoint" (https://docs.stripe.com/webhooks), **en extracto** (el
+  ejemplo de endpoint y las secciones "Event ordering", "Handle duplicate events" y "Verify events are sent from
+  Stripe"), leída el 18 dic 2026: un aviso puede llegar más de una vez y en cualquier orden; se verifica la firma sobre
+  el cuerpo sin tocar; una firma inválida responde 400.
+- PostgreSQL 16, "13.2. Transaction Isolation" y "13.3. Explicit Locking"
+  (https://www.postgresql.org/docs/16/transaction-iso.html, https://www.postgresql.org/docs/16/explicit-locking.html),
+  **en extracto** (13.2.1 Read Committed y 13.3.2 Row-Level Locks), leídas el 18 dic 2026: un `UPDATE` o un
+  `SELECT … FOR UPDATE` que encuentra la fila bloqueada espera a la otra transacción y vuelve a evaluar su condición
+  sobre la versión nueva.
+- SQLAlchemy 2.0.48, "Transactions with SQLite and the sqlite3 driver" (docstring de
+  `sqlalchemy/dialects/sqlite/base.py`, en el código instalado), **en extracto**, leída el 18 dic 2026: "a new
+  SAVEPOINT emitted before a BEGIN will function on its own but fails to participate in the enclosing transaction".
+- RFC 2606 (https://www.rfc-editor.org/rfc/rfc2606), **en extracto** (sección 2), leída el 18 dic 2026: `.invalid` está
+  reservado para nombres "that are sure to be invalid".
+- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.
```

### Anexo B — fase B (`Settings`)

```diff
diff --git a/.env.example b/.env.example
index a85c19e..3905f27 100644
--- a/.env.example
+++ b/.env.example
@@ -62,6 +62,14 @@ RESERVATION_PAYMENT_MINUTES=30
 UNPAID_RESERVATIONS_LIMIT=3
 UNPAID_RESERVATIONS_WINDOW_HOURS=24
 
+# ==========================================
+# Payments (BE-16, ADR-0034)
+# ==========================================
+# Gateway: only "fake", local and without network, until the Wompi adapter exists (BE-27).
+PAYMENT_GATEWAY=fake
+# Secret that signs the gateway's events. Write your own; the webhook refuses what it did not sign.
+PAYMENT_EVENTS_SECRET=DIGITAR_SECRETO_DE_EVENTOS
+
 # ==========================================
 # First superadmin (read only by: python -m app.cli.bootstrap_superadmin; ADR-0015)
 # ==========================================
diff --git a/app/core/config.py b/app/core/config.py
index 435994d..66f4fee 100644
--- a/app/core/config.py
+++ b/app/core/config.py
@@ -8,6 +8,7 @@ HTTP layer injects them with ``Depends(get_settings)``; code with no request cal
 
 from functools import lru_cache
 from pathlib import Path
+from typing import Literal
 
 from pydantic import Field, SecretStr
 from pydantic_settings import BaseSettings, SettingsConfigDict
@@ -41,8 +42,8 @@ class Settings(DatabaseSettings):
     """Whole application configuration: one field per environment variable, named in upper case.
 
     Required (no default, non-empty): jwt_secret_key, mail_username, mail_password,
-    azure_storage_connection_string and the inherited database_url. The rest keep the defaults
-    the app had before this module existed.
+    azure_storage_connection_string, payment_events_secret and the inherited database_url. The
+    rest keep the defaults the app had before this module existed.
     """
 
     jwt_secret_key: str = Field(min_length=1)
@@ -58,6 +59,11 @@ class Settings(DatabaseSettings):
     # other until the oldest of them leaves it (BE-70, ADR-0028).
     unpaid_reservations_limit: int = Field(default=3, gt=0)
     unpaid_reservations_window_hours: int = Field(default=24, gt=0)
+    # The payment gateway the app talks to (BE-16, ADR-0034). Only the local fake exists until
+    # the Wompi adapter (backlog BE-27): any other value stops the app at startup.
+    payment_gateway: Literal["fake"] = "fake"
+    # Signs the gateway's events: the webhook refuses an event this secret did not sign.
+    payment_events_secret: str = Field(min_length=1)
 
     mail_username: str = Field(min_length=1)
     mail_password: str = Field(min_length=1)
diff --git a/conftest.py b/conftest.py
index 0a0c0ff..a3644fc 100644
--- a/conftest.py
+++ b/conftest.py
@@ -17,6 +17,8 @@ TEST_ENVIRONMENT = {
     "RESERVATION_PAYMENT_MINUTES": "30",
     "UNPAID_RESERVATIONS_LIMIT": "3",
     "UNPAID_RESERVATIONS_WINDOW_HOURS": "24",
+    "PAYMENT_GATEWAY": "fake",
+    "PAYMENT_EVENTS_SECRET": "test-only-payment-events-secret",
     "MAIL_USERNAME": "smtp-account@test.com",
     "MAIL_PASSWORD": "test-mail-password",
     "MAIL_FROM": "sender@test.com",
diff --git a/tests/test_config.py b/tests/test_config.py
index d4cb49d..8004861 100644
--- a/tests/test_config.py
+++ b/tests/test_config.py
@@ -30,6 +30,7 @@ REQUIRED = (
     "mail_username",
     "mail_password",
     "azure_storage_connection_string",
+    "payment_events_secret",
 )
 
 OPTIONAL_DEFAULTS = {
@@ -40,6 +41,7 @@ OPTIONAL_DEFAULTS = {
     "reservation_payment_minutes": 30,
     "unpaid_reservations_limit": 3,
     "unpaid_reservations_window_hours": 24,
+    "payment_gateway": "fake",
     "mail_from": None,
     "mail_port": 465,
     "mail_server": "smtp.gmail.com",
@@ -60,6 +62,7 @@ VALID_REQUIRED = {
     "mail_username": "smtp-account@test.com",
     "mail_password": "config-test-mail-password",
     "azure_storage_connection_string": "UseDevelopmentStorage=true",
+    "payment_events_secret": "config-test-payment-events-secret",
 }
 
 BOOTSTRAP_VALUES = {
@@ -188,6 +191,36 @@ def test_reservation_settings_reject_zero_and_negatives(
     assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [("greater_than", (field,))]
 
 
+@pytest.mark.parametrize("value", ["wompi", "FAKE", ""])
+def test_payment_gateway_refuses_one_the_app_does_not_have(
+    monkeypatch: pytest.MonkeyPatch, value: str
+) -> None:
+    """Unhappy path: only the fake exists until BE-27, so any other value stops the app."""
+    _set_required(monkeypatch)
+    monkeypatch.setenv("PAYMENT_GATEWAY", value)
+
+    with pytest.raises(ValidationError) as exc_info:
+        Settings(_env_file=None)
+
+    assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [
+        ("literal_error", ("payment_gateway",))
+    ]
+
+
+def test_payment_settings_are_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Happy path: the gateway and the secret that signs its events come from their variables."""
+    _set_required(monkeypatch)
+    monkeypatch.setenv("PAYMENT_GATEWAY", "fake")
+    monkeypatch.setenv("PAYMENT_EVENTS_SECRET", "another-events-secret")
+
+    settings = Settings(_env_file=None)
+
+    assert (settings.payment_gateway, settings.payment_events_secret) == (
+        "fake",
+        "another-events-secret",
+    )
+
+
 def test_mail_sender_defaults_to_mail_username(monkeypatch: pytest.MonkeyPatch) -> None:
     """Edge case: with no mail_from, the sender is the SMTP account."""
     _set_required(monkeypatch)
```

### Anexo C — fase C (`payment_attempts` y su migración)

```diff
diff --git a/alembic/versions/b16d2a7c4e91_payment_attempts.py b/alembic/versions/b16d2a7c4e91_payment_attempts.py
new file mode 100644
index 0000000..7d90b1f
--- /dev/null
+++ b/alembic/versions/b16d2a7c4e91_payment_attempts.py
@@ -0,0 +1,94 @@
+"""payment_attempts: every attempt to pay a reservation (BE-16)
+
+Revision ID: b16d2a7c4e91
+Revises: b81a3e6f0c52
+Create Date: 2026-12-18 15:00:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+import sqlalchemy as sa
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b16d2a7c4e91'
+down_revision: Union[str, Sequence[str], None] = 'b81a3e6f0c52'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+PAYMENT_STATUS = sa.Enum(
+    'pending', 'approved', 'declined', 'voided', 'error', name='payment_status'
+)
+KEPT_APPROVAL = "status = 'approved' AND NOT refund_due"
+ONE_PENDING = "status = 'pending'"
+
+
+def upgrade() -> None:
+    """Creates payment_attempts, its status type, its unique indexes and its two CHECKs.
+
+    One row per attempt, the refused ones too (ADR-0034). The database keeps what the money
+    depends on: a reference and a gateway transaction are stored once; a reservation keeps one
+    approved payment and has one attempt without a result at most, and only an approved one
+    can wait to be refunded; the amount is positive. Each partial index has the same WHERE on
+    PostgreSQL and on SQLite, where the suite runs this function (BE-31). The foreign key is
+    ON DELETE RESTRICT: deleting a reservation never deletes its attempts. The table is born
+    empty.
+    """
+    op.create_table(
+        'payment_attempts',
+        sa.Column('id', sa.Integer(), nullable=False),
+        sa.Column('reservation_id', sa.Integer(), nullable=False),
+        sa.Column('reference', sa.String(length=64), nullable=False),
+        sa.Column('status', PAYMENT_STATUS, nullable=False),
+        sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False),
+        sa.Column('gateway_transaction_id', sa.String(length=64), nullable=True),
+        sa.Column('payment_method', sa.String(length=50), nullable=True),
+        sa.Column('refund_due', sa.Boolean(), nullable=False),
+        sa.Column(
+            'created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
+        ),
+        sa.Column('settled_at', sa.DateTime(timezone=True), nullable=True),
+        sa.CheckConstraint('amount > 0', name='ck_payment_attempts_amount_positive'),
+        sa.CheckConstraint(
+            "status = 'approved' OR NOT refund_due",
+            name='ck_payment_attempts_refund_only_if_approved',
+        ),
+        sa.ForeignKeyConstraint(['reservation_id'], ['reservations.id'], ondelete='RESTRICT'),
+        sa.PrimaryKeyConstraint('id'),
+    )
+    op.create_index(
+        'ix_payment_attempts_reference', 'payment_attempts', ['reference'], unique=True
+    )
+    op.create_index(
+        'ix_payment_attempts_gateway_transaction_id',
+        'payment_attempts',
+        ['gateway_transaction_id'],
+        unique=True,
+    )
+    op.create_index(
+        'uq_payment_attempt_one_kept_approval',
+        'payment_attempts',
+        ['reservation_id'],
+        unique=True,
+        postgresql_where=sa.text(KEPT_APPROVAL),
+        sqlite_where=sa.text(KEPT_APPROVAL),
+    )
+    op.create_index(
+        'uq_payment_attempt_one_pending',
+        'payment_attempts',
+        ['reservation_id'],
+        unique=True,
+        postgresql_where=sa.text(ONE_PENDING),
+        sqlite_where=sa.text(ONE_PENDING),
+    )
+
+
+def downgrade() -> None:
+    """Drops the indexes, the table and the payment_status type."""
+    op.drop_index('uq_payment_attempt_one_pending', table_name='payment_attempts')
+    op.drop_index('uq_payment_attempt_one_kept_approval', table_name='payment_attempts')
+    op.drop_index('ix_payment_attempts_gateway_transaction_id', table_name='payment_attempts')
+    op.drop_index('ix_payment_attempts_reference', table_name='payment_attempts')
+    op.drop_table('payment_attempts')
+    PAYMENT_STATUS.drop(op.get_bind())
diff --git a/app/models/__init__.py b/app/models/__init__.py
index 972419b..2c2b77d 100644
--- a/app/models/__init__.py
+++ b/app/models/__init__.py
@@ -5,12 +5,14 @@ imported here and listed in ``__all__``; otherwise autogenerate does not see its
 """
 
 from app.models.audit import AuditLog
+from app.models.payment import PaymentAttempt
 from app.models.reservation import Reservation
 from app.models.service import ServiceAvailabilityWindow, ServiceImage, TouristService
 from app.models.user import User
 
 __all__ = [
     "AuditLog",
+    "PaymentAttempt",
     "Reservation",
     "ServiceAvailabilityWindow",
     "ServiceImage",
diff --git a/app/models/payment.py b/app/models/payment.py
new file mode 100644
index 0000000..b152f00
--- /dev/null
+++ b/app/models/payment.py
@@ -0,0 +1,96 @@
+import enum
+from datetime import datetime
+from decimal import Decimal
+
+from sqlalchemy import (
+    Boolean,
+    CheckConstraint,
+    DateTime,
+    Enum,
+    ForeignKey,
+    Index,
+    Numeric,
+    String,
+    text,
+)
+from sqlalchemy.orm import Mapped, mapped_column
+from sqlalchemy.sql import func
+
+from app.db.database import Base
+
+# A reservation keeps one approved payment: any other approval of it waits to be refunded
+# (ADR-0034). The same text goes to both dialects, so the suite on SQLite enforces it (BE-31).
+_KEPT_APPROVAL = "status = 'approved' AND NOT refund_due"
+# A reservation has one attempt without a result at most: while it waits, starting a payment
+# gives that one back instead of adding another (ADR-0034). The same text on both dialects.
+_ONE_PENDING = "status = 'pending'"
+
+
+class PaymentStatus(str, enum.Enum):  # noqa: UP042 (backlog D2)
+    """Enumeration of the results of a payment attempt (ADR-0034).
+
+    Stored in PostgreSQL as the native ENUM type ``payment_status``. The four final ones are
+    those a gateway reports when a transaction ends.
+
+    Attributes:
+        pending: Started, with no result from the gateway yet.
+        approved: The gateway took the money.
+        declined: The bank or the gateway refused it.
+        voided: The gateway voided it.
+        error: The gateway could not process it.
+    """
+
+    pending = "pending"
+    approved = "approved"
+    declined = "declined"
+    voided = "voided"
+    error = "error"
+
+
+class PaymentAttempt(Base):
+    """SQLAlchemy domain model for one attempt to pay one reservation (BE-16, ADR-0034).
+
+    Every attempt is kept, the refused ones too, with its time and its result: a tourist who
+    says she was charged twice is answered from these rows. ``reference`` is the one the app
+    gives the gateway, unique, and ``gateway_transaction_id`` the one the gateway gives back
+    with the result. ``amount`` is the reservation's frozen price when the attempt started.
+    A reservation has one pending attempt at most: the open one is given back, not doubled.
+    ``refund_due`` marks an approved payment that did not confirm its reservation, because the
+    reservation could no longer be paid or another payment had already confirmed it; nobody
+    refunds it automatically until backlog BE-71. Deleting a reservation never deletes its
+    attempts: the foreign key is ``ON DELETE RESTRICT``, as in ADR-0026.
+    """
+
+    __tablename__ = "payment_attempts"
+    __table_args__ = (
+        CheckConstraint("amount > 0", name="ck_payment_attempts_amount_positive"),
+        CheckConstraint(
+            "status = 'approved' OR NOT refund_due",
+            name="ck_payment_attempts_refund_only_if_approved",
+        ),
+        Index(
+            "uq_payment_attempt_one_kept_approval",
+            "reservation_id",
+            unique=True,
+            postgresql_where=text(_KEPT_APPROVAL),
+            sqlite_where=text(_KEPT_APPROVAL),
+        ),
+        Index(
+            "uq_payment_attempt_one_pending",
+            "reservation_id",
+            unique=True,
+            postgresql_where=text(_ONE_PENDING),
+            sqlite_where=text(_ONE_PENDING),
+        ),
+    )
+
+    id: Mapped[int] = mapped_column(primary_key=True)
+    reservation_id: Mapped[int] = mapped_column(ForeignKey("reservations.id", ondelete="RESTRICT"))
+    reference: Mapped[str] = mapped_column(String(64), unique=True, index=True)
+    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus, name="payment_status"))
+    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
+    gateway_transaction_id: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
+    payment_method: Mapped[str | None] = mapped_column(String(50))
+    refund_due: Mapped[bool] = mapped_column(Boolean, default=False)
+    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
+    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
diff --git a/tests/test_migration_payment_attempts.py b/tests/test_migration_payment_attempts.py
new file mode 100644
index 0000000..f7eb002
--- /dev/null
+++ b/tests/test_migration_payment_attempts.py
@@ -0,0 +1,278 @@
+"""Tests for the BE-16 migration: payment_attempts, one row per attempt to pay a reservation.
+
+The migration runs on a SQLite database of its own, as in test_migration_party_size.py: the full
+schema is created with one reservation in it, the downgrade drops the table, and each test runs
+the upgrade and writes rows by SQL, so the database itself is what refuses them (ADR-0034,
+ADR-0002). The SQL for PostgreSQL is checked too, written by Alembic without a database.
+"""
+
+import io
+import runpy
+from collections.abc import Iterator
+from datetime import UTC, date, datetime
+from decimal import Decimal
+from pathlib import Path
+
+import pytest
+from alembic.migration import MigrationContext
+from alembic.operations import Operations
+from sqlalchemy import Connection, create_engine, event, inspect, text
+from sqlalchemy.exc import IntegrityError
+from sqlalchemy.orm import Session
+
+from app.db.database import Base
+from app.models.reservation import Reservation, ReservationStatus
+from app.models.service import AvailabilityMode, TouristService
+from app.models.user import User
+
+MIGRATION = (
+    Path(__file__).resolve().parents[1]
+    / "alembic"
+    / "versions"
+    / "b16d2a7c4e91_payment_attempts.py"
+)
+INSERT = text(
+    "INSERT INTO payment_attempts (reservation_id, reference, status, amount, refund_due) "
+    "VALUES (:reservation_id, :reference, :status, :amount, :refund_due)"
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
+def _attempt(
+    connection: Connection,
+    reference: str,
+    *,
+    status: str = "approved",
+    amount: str = "50000.00",
+    refund_due: bool = False,
+) -> None:
+    """Inserts an attempt to pay the one stored reservation, by SQL and bypassing every rule."""
+    connection.execute(
+        INSERT,
+        {
+            "reservation_id": 1,
+            "reference": reference,
+            "status": status,
+            "amount": amount,
+            "refund_due": refund_due,
+        },
+    )
+
+
+@pytest.fixture
+def pre_migration_db() -> Iterator[Connection]:
+    """A SQLite database of its own with one reservation, on the schema before the migration."""
+    engine = create_engine("sqlite://")
+    event.listen(engine, "connect", lambda dbapi, _: dbapi.execute("PRAGMA foreign_keys=ON"))
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            package = TouristService(
+                name="Paquete De La Migracion De Pagos",
+                base_price=Decimal("50000.00"),
+                party_size=2,
+                availability_mode=AvailabilityMode.always,
+            )
+            tourist = User(
+                cedula="1000000001",
+                email="turista@test.com",
+                first_name="Ana",
+                last_name="Diaz",
+                password_hash="test-hash",
+            )
+            session.add(
+                Reservation(
+                    service=package,
+                    user=tourist,
+                    reservation_date=date(2027, 1, 5),
+                    status=ReservationStatus.pending,
+                    total_amount=Decimal("50000.00"),
+                    party_size_snapshot=2,
+                    expires_at=datetime(2026, 12, 18, 20, 0, tzinfo=UTC),
+                )
+            )
+            session.commit()
+        _migrate(connection, "downgrade")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_upgrade_creates_the_table_with_its_indexes(pre_migration_db: Connection) -> None:
+    """Happy path: no table before; after, the table and its four unique indexes."""
+    assert "payment_attempts" not in inspect(pre_migration_db).get_table_names()
+
+    _migrate(pre_migration_db, "upgrade")
+
+    indexes = inspect(pre_migration_db).get_indexes("payment_attempts")
+    assert sorted((index["name"], index["unique"]) for index in indexes) == [
+        ("ix_payment_attempts_gateway_transaction_id", 1),
+        ("ix_payment_attempts_reference", 1),
+        ("uq_payment_attempt_one_kept_approval", 1),
+        ("uq_payment_attempt_one_pending", 1),
+    ]
+
+
+def test_upgrade_keeps_a_refused_attempt_next_to_the_approved_one(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: a declined attempt and an approved one of the same reservation both stay."""
+    _migrate(pre_migration_db, "upgrade")
+
+    _attempt(pre_migration_db, "ref-declined", status="declined")
+    _attempt(pre_migration_db, "ref-approved")
+
+    rows = pre_migration_db.execute(
+        text("SELECT reference, status FROM payment_attempts ORDER BY id")
+    ).all()
+    assert [tuple(row) for row in rows] == [
+        ("ref-declined", "declined"),
+        ("ref-approved", "approved"),
+    ]
+
+
+def test_upgrade_refuses_a_second_kept_approval(pre_migration_db: Connection) -> None:
+    """Unhappy path: a reservation keeps one approved payment; a second must wait for a refund."""
+    _migrate(pre_migration_db, "upgrade")
+    _attempt(pre_migration_db, "ref-first")
+
+    with pytest.raises(IntegrityError):
+        _attempt(pre_migration_db, "ref-second")
+
+
+def test_upgrade_admits_a_second_approval_that_waits_for_a_refund(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: the second approval of a reservation is stored when it is marked refund_due."""
+    _migrate(pre_migration_db, "upgrade")
+    _attempt(pre_migration_db, "ref-first")
+
+    _attempt(pre_migration_db, "ref-second", refund_due=True)
+
+    count = pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar_one()
+    assert count == 2
+
+
+def test_upgrade_refuses_a_second_attempt_without_a_result(pre_migration_db: Connection) -> None:
+    """Unhappy path: a reservation has one pending attempt at most; the open one is given back."""
+    _migrate(pre_migration_db, "upgrade")
+    _attempt(pre_migration_db, "ref-open", status="pending")
+
+    with pytest.raises(IntegrityError):
+        _attempt(pre_migration_db, "ref-another", status="pending")
+
+
+def test_upgrade_admits_a_pending_attempt_next_to_ones_with_a_result(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: once its attempts have a result, a reservation may open a new one."""
+    _migrate(pre_migration_db, "upgrade")
+    _attempt(pre_migration_db, "ref-declined", status="declined")
+    _attempt(pre_migration_db, "ref-refund", refund_due=True)
+
+    _attempt(pre_migration_db, "ref-open", status="pending")
+
+    count = pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar_one()
+    assert count == 3
+
+
+@pytest.mark.parametrize(
+    ("status", "amount", "refund_due"),
+    [("declined", "50000.00", True), ("approved", "0", False), ("approved", "-1", False)],
+    ids=["refund-of-a-refusal", "zero-amount", "negative-amount"],
+)
+def test_upgrade_refuses_what_its_checks_forbid(
+    pre_migration_db: Connection, status: str, amount: str, refund_due: bool
+) -> None:
+    """Unhappy path: only an approved payment waits for a refund, and no amount is zero or less."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(IntegrityError):
+        _attempt(
+            pre_migration_db, "ref-checked", status=status, amount=amount, refund_due=refund_due
+        )
+
+
+def test_upgrade_refuses_a_reference_used_twice(pre_migration_db: Connection) -> None:
+    """Unhappy path: a reference names one attempt, as the gateway expects."""
+    _migrate(pre_migration_db, "upgrade")
+    _attempt(pre_migration_db, "ref-once", status="declined")
+
+    with pytest.raises(IntegrityError):
+        _attempt(pre_migration_db, "ref-once", status="declined")
+
+
+def test_upgrade_refuses_to_delete_a_reservation_with_attempts(
+    pre_migration_db: Connection,
+) -> None:
+    """Unhappy path: deleting a reservation never deletes its attempts (ON DELETE RESTRICT)."""
+    _migrate(pre_migration_db, "upgrade")
+    _attempt(pre_migration_db, "ref-kept", status="declined")
+
+    with pytest.raises(IntegrityError):
+        pre_migration_db.execute(text("DELETE FROM reservations"))
+
+
+def test_downgrade_drops_the_table(pre_migration_db: Connection) -> None:
+    """Edge case: after an upgrade and a downgrade, the table is gone and the reservation stays."""
+    _migrate(pre_migration_db, "upgrade")
+    _migrate(pre_migration_db, "downgrade")
+
+    assert "payment_attempts" not in inspect(pre_migration_db).get_table_names()
+    assert pre_migration_db.execute(text("SELECT count(*) FROM reservations")).scalar_one() == 1
+
+
+def _postgresql_statements(step: str) -> list[str]:
+    """Returns the lines a migration step writes for PostgreSQL, the blank ones left out."""
+    buffer = io.StringIO()
+    context = MigrationContext.configure(
+        dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer}
+    )
+    with Operations.context(context):
+        runpy.run_path(str(MIGRATION))[step]()
+    return [line.strip() for line in buffer.getvalue().splitlines() if line.strip()]
+
+
+def test_postgresql_upgrade_creates_the_type_the_checks_and_the_partial_indexes() -> None:
+    """Edge case: PostgreSQL gets the native type, both CHECKs and both indexes with a WHERE."""
+    statements = _postgresql_statements("upgrade")
+
+    assert statements[0] == (
+        "CREATE TYPE payment_status AS ENUM ('pending', 'approved', 'declined', 'voided', 'error');"
+    )
+    assert "CONSTRAINT ck_payment_attempts_amount_positive CHECK (amount > 0)," in statements
+    assert (
+        "CONSTRAINT ck_payment_attempts_refund_only_if_approved "
+        "CHECK (status = 'approved' OR NOT refund_due)," in statements
+    )
+    assert "FOREIGN KEY(reservation_id) REFERENCES reservations (id) ON DELETE RESTRICT" in (
+        statements
+    )
+    assert statements[-4:] == [
+        "CREATE UNIQUE INDEX ix_payment_attempts_reference ON payment_attempts (reference);",
+        "CREATE UNIQUE INDEX ix_payment_attempts_gateway_transaction_id "
+        "ON payment_attempts (gateway_transaction_id);",
+        "CREATE UNIQUE INDEX uq_payment_attempt_one_kept_approval ON payment_attempts "
+        "(reservation_id) WHERE status = 'approved' AND NOT refund_due;",
+        "CREATE UNIQUE INDEX uq_payment_attempt_one_pending ON payment_attempts "
+        "(reservation_id) WHERE status = 'pending';",
+    ]
+
+
+def test_postgresql_downgrade_drops_the_indexes_the_table_and_the_type() -> None:
+    """Edge case: the downgrade leaves nothing behind, the type included."""
+    assert _postgresql_statements("downgrade") == [
+        "DROP INDEX uq_payment_attempt_one_pending;",
+        "DROP INDEX uq_payment_attempt_one_kept_approval;",
+        "DROP INDEX ix_payment_attempts_gateway_transaction_id;",
+        "DROP INDEX ix_payment_attempts_reference;",
+        "DROP TABLE payment_attempts;",
+        "DROP TYPE payment_status;",
+    ]
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
index ab354b9..b3b81a0 100644
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -123,6 +123,20 @@ EXPECTED: dict[str, dict[str, FrozenColumn]] = {
         "created_at": FrozenColumn(TZ, server_default="now()"),
         "updated_at": FrozenColumn(TZ, server_default="now()", onupdate="now()"),
     },
+    "payment_attempts": {
+        "id": FrozenColumn("INTEGER", primary_key=True),
+        "reservation_id": FrozenColumn("INTEGER", foreign_key=("reservations.id", "RESTRICT")),
+        "reference": FrozenColumn("VARCHAR(64)", indexed=True, unique=True),
+        "status": FrozenColumn("payment_status"),
+        "amount": FrozenColumn("NUMERIC(10, 2)"),
+        "gateway_transaction_id": FrozenColumn(
+            "VARCHAR(64)", nullable=True, indexed=True, unique=True
+        ),
+        "payment_method": FrozenColumn("VARCHAR(50)", nullable=True),
+        "refund_due": FrozenColumn("BOOLEAN", default=False),
+        "created_at": FrozenColumn(TZ, server_default="now()"),
+        "settled_at": FrozenColumn(TZ, nullable=True),
+    },
     "audit_logs": {
         "id": FrozenColumn("INTEGER", primary_key=True),
         "entity_name": FrozenColumn("VARCHAR(50)", indexed=True),
@@ -139,6 +153,7 @@ EXPECTED_ENUMS: dict[str, list[str]] = {
     "servicecategory": ["agroturismo", "recreacional", "metalmecanico", "otro"],
     "availability_mode": ["always", "date_ranges"],
     "reservation_status": ["pending", "confirmed", "cancelled", "expired"],
+    "payment_status": ["pending", "approved", "declined", "voided", "error"],
     "audit_action_enum": ["CREATE", "UPDATE", "SOFT_DELETE", "RECOVER", "ACTIVATE", "DEACTIVATE"],
 }
 
@@ -150,6 +165,10 @@ EXPECTED_CHECKS: dict[str, dict[str, str]] = {
     "service_availability_windows": {
         "ck_service_availability_windows_end_not_before_start": "end_date >= start_date"
     },
+    "payment_attempts": {
+        "ck_payment_attempts_amount_positive": "amount > 0",
+        "ck_payment_attempts_refund_only_if_approved": "status = 'approved' OR NOT refund_due",
+    },
 }
 
 # ADR-0002: one live reservation per service and date. Both dialects get the same WHERE, so the
@@ -166,6 +185,19 @@ EXPECTED_UNPAID_RESERVATION_INDEX = (
 )
 
 
+# ADR-0034: a reservation keeps one approved payment; another approval waits to be refunded.
+EXPECTED_KEPT_APPROVAL_INDEX = (
+    "CREATE UNIQUE INDEX uq_payment_attempt_one_kept_approval ON payment_attempts "
+    "(reservation_id) WHERE status = 'approved' AND NOT refund_due"
+)
+
+# ADR-0034: a reservation has one attempt without a result at most; the open one is given back.
+EXPECTED_ONE_PENDING_INDEX = (
+    "CREATE UNIQUE INDEX uq_payment_attempt_one_pending ON payment_attempts "
+    "(reservation_id) WHERE status = 'pending'"
+)
+
+
 def test_metadata_holds_exactly_the_frozen_tables() -> None:
     assert set(Base.metadata.tables) == set(EXPECTED)
 
@@ -217,6 +249,37 @@ def test_reservations_have_exactly_their_two_indexes() -> None:
     ]
 
 
+@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
+def test_kept_approval_index_compiles_with_its_where(dialect: Any) -> None:
+    indexes = {str(index.name): index for index in Base.metadata.tables["payment_attempts"].indexes}
+
+    ddl = CreateIndex(indexes["uq_payment_attempt_one_kept_approval"]).compile(dialect=dialect)
+
+    assert str(ddl) == EXPECTED_KEPT_APPROVAL_INDEX
+
+
+@pytest.mark.parametrize("dialect", [PG, sqlite.dialect()], ids=["postgresql", "sqlite"])
+def test_one_pending_index_compiles_with_its_where(dialect: Any) -> None:
+    indexes = {str(index.name): index for index in Base.metadata.tables["payment_attempts"].indexes}
+
+    ddl = CreateIndex(indexes["uq_payment_attempt_one_pending"]).compile(dialect=dialect)
+
+    assert str(ddl) == EXPECTED_ONE_PENDING_INDEX
+
+
+def test_payment_attempts_have_exactly_their_four_indexes() -> None:
+    """The reference and the gateway's transaction, once each, one kept approval and one
+    attempt without a result (BE-16)."""
+    indexes = Base.metadata.tables["payment_attempts"].indexes
+
+    assert sorted((str(index.name), bool(index.unique)) for index in indexes) == [
+        ("ix_payment_attempts_gateway_transaction_id", True),
+        ("ix_payment_attempts_reference", True),
+        ("uq_payment_attempt_one_kept_approval", True),
+        ("uq_payment_attempt_one_pending", True),
+    ]
+
+
 def test_no_index_repeats_a_primary_key() -> None:
     """A primary key is indexed by its own constraint; one more index on it is a copy (BE-80)."""
     repeated = [
```

### Anexo D — fase D (excepciones)

```diff
diff --git a/app/core/exceptions.py b/app/core/exceptions.py
index b434a83..302a244 100644
--- a/app/core/exceptions.py
+++ b/app/core/exceptions.py
@@ -289,6 +289,49 @@ class UnpaidReservationsCooldownError(DomainError):
         super().__init__(detail)
 
 
+class ReservationNotPayableError(DomainError):
+    """Signals that a reservation cannot be paid as it stands (BE-16, ADR-0034).
+
+    Raised when a tourist starts a payment of a reservation that is paid, cancelled, or whose
+    payment window ended, even while the column still says pending (ADR-0028, point 7); or
+    whose package is inactive, in the recycle bin, or no longer offers the reservation's date.
+    The answer depends on the state, not on what was sent, so the global handler maps it to an
+    HTTP 409 Conflict response (ADR-0029).
+
+    Attributes:
+        detail (str): Human-readable explanation of why the reservation cannot be paid.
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
+class InvalidPaymentEventError(DomainError):
+    """Signals that a payment event was not signed by the gateway, or cannot be read.
+
+    Raised by a payment gateway adapter when the signature of an event does not match the
+    secret, or when its body is not an event the adapter knows. The answer depends on what was
+    sent, so the global handler maps it to an HTTP 400 Bad Request response (ADR-0029), and
+    nothing is written (ADR-0034).
+
+    Attributes:
+        detail (str): Human-readable explanation of the refused event.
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
index 4a3b971..1e6b8b6 100644
--- a/app/main.py
+++ b/app/main.py
@@ -15,10 +15,12 @@ from app.core.exceptions import (
     DomainError,
     InvalidCredentialsError,
     InvalidImageUrlError,
+    InvalidPaymentEventError,
     InvalidVerificationTokenError,
     NotFoundError,
     PackageNotBookableError,
     PendingReservationExistsError,
+    ReservationNotPayableError,
     StorageUnavailableError,
     UnpaidReservationsCooldownError,
     UnsupportedMediaTypeError,
@@ -145,11 +147,14 @@ _DOMAIN_ERROR_STATUS: dict[type[DomainError], int] = {
     StorageUnavailableError: status.HTTP_503_SERVICE_UNAVAILABLE,
     UnsupportedMediaTypeError: status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
     InvalidImageUrlError: status.HTTP_400_BAD_REQUEST,
+    # An event the gateway did not sign, or that cannot be read: it depends on what was sent
+    InvalidPaymentEventError: status.HTTP_400_BAD_REQUEST,
     # Rejections that depend on the state of the system, not on what was sent (ADR-0029)
     PackageNotBookableError: status.HTTP_409_CONFLICT,
     DateAlreadyReservedError: status.HTTP_409_CONFLICT,
     PendingReservationExistsError: status.HTTP_409_CONFLICT,
     UnpaidReservationsCooldownError: status.HTTP_409_CONFLICT,
+    ReservationNotPayableError: status.HTTP_409_CONFLICT,
 }
 
 
diff --git a/tests/test_domain_error_handler.py b/tests/test_domain_error_handler.py
index 08caaa9..f9d3e65 100644
--- a/tests/test_domain_error_handler.py
+++ b/tests/test_domain_error_handler.py
@@ -14,10 +14,12 @@ from app.core.exceptions import (
     DomainError,
     InvalidCredentialsError,
     InvalidImageUrlError,
+    InvalidPaymentEventError,
     InvalidVerificationTokenError,
     NotFoundError,
     PackageNotBookableError,
     PendingReservationExistsError,
+    ReservationNotPayableError,
     StorageUnavailableError,
     UnpaidReservationsCooldownError,
     UnsupportedMediaTypeError,
@@ -49,6 +51,8 @@ class UnknownDomainError(DomainError):
         (DateAlreadyReservedError("date"), 409),
         (PendingReservationExistsError("pending"), 409),
         (UnpaidReservationsCooldownError("cooldown"), 409),
+        (ReservationNotPayableError("not payable"), 409),
+        (InvalidPaymentEventError("event"), 400),
     ],
 )
 async def test_known_domain_errors_map_to_documented_status(exc, expected_status):
```

### Anexo E — fase E (puerto y adaptador falso)

```diff
diff --git a/app/adapters/__init__.py b/app/adapters/__init__.py
new file mode 100644
index 0000000..99eb596
--- /dev/null
+++ b/app/adapters/__init__.py
@@ -0,0 +1,5 @@
+"""Adapters of the services' ports to systems outside the app, such as a payment gateway.
+
+The layers contract places this package between app.api | app.cli and app.services: an adapter
+imports the port it implements, and no service imports an adapter (ADR-0034).
+"""
diff --git a/app/adapters/fake_payment_gateway.py b/app/adapters/fake_payment_gateway.py
new file mode 100644
index 0000000..2f71e3b
--- /dev/null
+++ b/app/adapters/fake_payment_gateway.py
@@ -0,0 +1,153 @@
+"""The fake payment gateway: local and without network, for the suite and for development.
+
+It stands in for Wompi until backlog BE-27 (ADR-0034). It charges nothing: whoever simulates a
+payment decides its result, and ``notice`` builds the event the gateway would send about it,
+signed as ``interpret_event`` checks. The event has the shape of Wompi's transaction.updated;
+its signature is simpler than Wompi's: an HMAC-SHA256 of the whole body with the events
+secret, in the X-Event-Checksum header.
+"""
+
+import hashlib
+import hmac
+import json
+from collections.abc import Mapping
+from decimal import Decimal
+from typing import Literal
+
+from pydantic import BaseModel, Field, StrictInt, ValidationError
+
+from app.core.exceptions import InvalidPaymentEventError
+from app.models.payment import PaymentStatus
+from app.services.payment_gateway import Checkout, PaymentEvent, PaymentRequest
+
+CHECKSUM_HEADER = "X-Event-Checksum"
+"""The header that carries the event's signature, as in Wompi."""
+
+CHECKOUT_URL = "https://pasarela-falsa.invalid/pagar/{reference}"
+"""The fake payment page: the .invalid domain never resolves, so nobody pays there by mistake."""
+
+_REFUSED = "El evento de pago no es válido."
+
+
+class _Transaction(BaseModel):
+    """The transaction an event is about, as the gateway writes it."""
+
+    id: str = Field(min_length=1, max_length=64)
+    reference: str = Field(min_length=1, max_length=64)
+    status: Literal["PENDING", "APPROVED", "DECLINED", "VOIDED", "ERROR"]
+    amount_in_cents: StrictInt = Field(gt=0)
+    payment_method_type: str = Field(min_length=1, max_length=50)
+
+
+class _Data(BaseModel):
+    """The data of a transaction.updated event."""
+
+    transaction: _Transaction
+
+
+class _Event(BaseModel):
+    """The body of the only event the fake gateway sends."""
+
+    event: Literal["transaction.updated"]
+    data: _Data
+
+
+def _header(headers: Mapping[str, str], name: str) -> str:
+    """Returns a header's value whatever the case of its name, or an empty text.
+
+    Args:
+        headers: The request's headers.
+        name: The header's name.
+
+    Returns:
+        Its value; empty when the request does not carry it.
+    """
+    return next((value for key, value in headers.items() if key.lower() == name.lower()), "")
+
+
+class FakePaymentGateway:
+    """A payment gateway that runs in the process: it neither charges nor calls anything.
+
+    Attributes:
+        events_secret: The secret that signs its events (Settings.payment_events_secret).
+    """
+
+    def __init__(self, events_secret: str) -> None:
+        self.events_secret = events_secret
+
+    def start_payment(self, request: PaymentRequest) -> Checkout:
+        """Gives the fake payment page of an attempt; the deadline is not used.
+
+        Args:
+            request: The attempt to pay.
+
+        Returns:
+            A page under the .invalid domain, named by the attempt's reference.
+        """
+        return Checkout(url=CHECKOUT_URL.format(reference=request.reference))
+
+    def checksum(self, body: bytes) -> str:
+        """Signs a body as this gateway does: HMAC-SHA256 with the events secret, in hex.
+
+        Args:
+            body: The body to sign, as it travels.
+
+        Returns:
+            The signature, in lower-case hexadecimal.
+        """
+        return hmac.new(self.events_secret.encode(), body, hashlib.sha256).hexdigest()
+
+    def notice(self, event: PaymentEvent) -> tuple[dict[str, str], bytes]:
+        """Builds the signed event this gateway would send about an attempt.
+
+        It is how the fake gateway notifies without a network: the suite, or whoever simulates a
+        payment, sends these headers and this body to the webhook.
+
+        Args:
+            event: The result to notify.
+
+        Returns:
+            The headers, with the signature, and the body.
+        """
+        transaction = {
+            "id": event.transaction_id,
+            "reference": event.reference,
+            "status": event.status.value.upper(),
+            "amount_in_cents": int(event.amount * 100),
+            "payment_method_type": event.payment_method,
+        }
+        body = json.dumps({"event": "transaction.updated", "data": {"transaction": transaction}})
+        encoded = body.encode()
+        return {CHECKSUM_HEADER: self.checksum(encoded)}, encoded
+
+    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent:
+        """Checks the signature of an event, and reads it.
+
+        The signature is checked first, over the body as it arrived, and compared in constant
+        time; nothing of an unsigned body is read.
+
+        Args:
+            headers: The headers of the request that brought the event.
+            body: The body of that request, exactly as it arrived.
+
+        Returns:
+            The event, in the app's terms.
+
+        Raises:
+            InvalidPaymentEventError: If the signature is missing or does not match, or the body
+                is not a transaction.updated event with every field the app needs.
+        """
+        received = _header(headers, CHECKSUM_HEADER)
+        if not hmac.compare_digest(received.encode(), self.checksum(body).encode()):
+            raise InvalidPaymentEventError(detail=_REFUSED)
+        try:
+            transaction = _Event.model_validate_json(body).data.transaction
+        except ValidationError as error:
+            raise InvalidPaymentEventError(detail=_REFUSED) from error
+        return PaymentEvent(
+            reference=transaction.reference,
+            transaction_id=transaction.id,
+            status=PaymentStatus(transaction.status.lower()),
+            amount=Decimal(transaction.amount_in_cents).scaleb(-2),
+            payment_method=transaction.payment_method_type,
+        )
diff --git a/app/services/payment_gateway.py b/app/services/payment_gateway.py
new file mode 100644
index 0000000..11b64b0
--- /dev/null
+++ b/app/services/payment_gateway.py
@@ -0,0 +1,85 @@
+"""The payment gateway port: what the payments need from any gateway (BE-16, ADR-0034).
+
+The payment service depends on this Protocol and never on an adapter. An adapter lives in
+app/adapters/, which the layers contract places above the services: it imports this module, and
+no service imports it. Which adapter answers is chosen by Settings.payment_gateway, in
+app/api/dependencies.py.
+"""
+
+from collections.abc import Mapping
+from datetime import datetime
+from decimal import Decimal
+from typing import NamedTuple, Protocol
+
+from app.models.payment import PaymentStatus
+
+
+class PaymentRequest(NamedTuple):
+    """What the app asks a gateway to charge: one attempt to pay one reservation.
+
+    Attributes:
+        reference: The attempt's reference, unique; the gateway sends it back with the result.
+        amount: The amount to charge, in Colombian pesos.
+        expires_at: When the reservation's payment window ends, in UTC. A gateway that admits a
+            deadline for a payment receives it, so it stops taking money when the window ends.
+    """
+
+    reference: str
+    amount: Decimal
+    expires_at: datetime
+
+
+class Checkout(NamedTuple):
+    """Where the client takes the tourist to pay one attempt.
+
+    Attributes:
+        url: The gateway's payment page for the attempt.
+    """
+
+    url: str
+
+
+class PaymentEvent(NamedTuple):
+    """A gateway's notice about one attempt, read once its signature is checked.
+
+    Attributes:
+        reference: The attempt's reference, as the app gave it.
+        transaction_id: The gateway's id of the transaction.
+        status: The transaction's result; pending while it has not ended.
+        amount: The amount the gateway charged, in Colombian pesos.
+        payment_method: The means of payment the gateway reports, such as CARD or NEQUI.
+    """
+
+    reference: str
+    transaction_id: str
+    status: PaymentStatus
+    amount: Decimal
+    payment_method: str
+
+
+class PaymentGateway(Protocol):
+    """The two directions of a payment gateway: start a payment, and read what it notifies."""
+
+    def start_payment(self, request: PaymentRequest) -> Checkout:
+        """Prepares the payment of an attempt; nothing is charged until the tourist pays.
+
+        Args:
+            request: The attempt to pay.
+
+        Returns:
+            Where the client takes the tourist to pay it.
+        """
+
+    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent:
+        """Checks that an event comes from the gateway, and reads it.
+
+        Args:
+            headers: The headers of the request that brought the event.
+            body: The body of that request, exactly as it arrived: its signature covers it.
+
+        Returns:
+            The event, in the app's terms.
+
+        Raises:
+            InvalidPaymentEventError: If the gateway did not sign it, or it cannot be read.
+        """
diff --git a/pyproject.toml b/pyproject.toml
index d0413bf..73deac8 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -107,21 +107,23 @@ root_package = "app"
 # Necesario para que los contratos puedan prohibir paquetes externos (fastapi, starlette).
 include_external_packages = true
 
-# Capas (ADR-0003 y AGENTS.md): una capa solo importa hacia abajo.
+# Capas (ADR-0003 y AGENTS.md): una capa solo importa hacia abajo. Los adaptadores implementan
+# los puertos de los servicios, y ningún servicio importa un adaptador (ADR-0034).
 [[tool.importlinter.contracts]]
-name = "Capas: api | cli -> services -> repositories -> models"
+name = "Capas: api | cli -> adapters -> services -> repositories -> models"
 type = "layers"
 layers = [
     "app.api | app.cli",
+    "app.adapters",
     "app.services",
     "app.repositories",
     "app.models",
 ]
 
 [[tool.importlinter.contracts]]
-name = "Los servicios no conocen el transporte HTTP"
+name = "Los servicios y los adaptadores no conocen el transporte HTTP"
 type = "forbidden"
-source_modules = ["app.services"]
+source_modules = ["app.services", "app.adapters"]
 forbidden_modules = ["fastapi", "starlette", "app.api"]
 
 [[tool.importlinter.contracts]]
diff --git a/tests/test_fake_payment_gateway.py b/tests/test_fake_payment_gateway.py
new file mode 100644
index 0000000..2538bb8
--- /dev/null
+++ b/tests/test_fake_payment_gateway.py
@@ -0,0 +1,180 @@
+"""Unit tests of the fake payment gateway (BE-16, ADR-0034): it signs, notifies and checks.
+
+No database and no network: the adapter runs in the process. Each refused event raises
+InvalidPaymentEventError, the one error the webhook turns into 400, whatever went wrong.
+"""
+
+import json
+from datetime import UTC, datetime
+from decimal import Decimal
+
+import pytest
+
+from app.adapters.fake_payment_gateway import CHECKSUM_HEADER, FakePaymentGateway
+from app.core.exceptions import InvalidPaymentEventError
+from app.models.payment import PaymentStatus
+from app.services.payment_gateway import PaymentEvent, PaymentGateway, PaymentRequest
+
+SECRET = "unit-test-events-secret"
+EVENT = PaymentEvent(
+    reference="a" * 32,
+    transaction_id="fake-1",
+    status=PaymentStatus.approved,
+    amount=Decimal("50000.00"),
+    payment_method="CARD",
+)
+
+
+@pytest.fixture
+def gateway() -> FakePaymentGateway:
+    return FakePaymentGateway(SECRET)
+
+
+def _signed(gateway: FakePaymentGateway, payload: object) -> tuple[dict[str, str], bytes]:
+    """Signs any payload with the gateway's secret, so only its content can be refused."""
+    body = json.dumps(payload).encode()
+    return {CHECKSUM_HEADER: gateway.checksum(body)}, body
+
+
+def _transaction(**changes: object) -> dict[str, object]:
+    """A valid transaction.updated payload, with the given fields of its transaction changed."""
+    transaction: dict[str, object] = {
+        "id": "fake-1",
+        "reference": "a" * 32,
+        "status": "APPROVED",
+        "amount_in_cents": 5000000,
+        "payment_method_type": "CARD",
+    }
+    transaction.update(changes)
+    return {"event": "transaction.updated", "data": {"transaction": transaction}}
+
+
+def test_the_fake_gateway_implements_the_port() -> None:
+    """Happy path: the adapter has the port's two methods; mypy checks their signatures."""
+    port: PaymentGateway = FakePaymentGateway(SECRET)
+
+    assert callable(port.start_payment)
+    assert callable(port.interpret_event)
+
+
+def test_start_payment_gives_a_page_that_never_resolves(gateway: FakePaymentGateway) -> None:
+    """Happy path: the fake page is named by the reference, under the .invalid domain."""
+    request = PaymentRequest("b" * 32, Decimal("50000.00"), datetime(2026, 12, 18, tzinfo=UTC))
+
+    checkout = gateway.start_payment(request)
+
+    assert checkout.url == f"https://pasarela-falsa.invalid/pagar/{'b' * 32}"
+
+
+@pytest.mark.parametrize("status", list(PaymentStatus))
+def test_a_notice_reads_back_as_the_same_event(
+    gateway: FakePaymentGateway, status: PaymentStatus
+) -> None:
+    """Happy path: what the gateway notifies, it reads back, for each of the five results."""
+    event = EVENT._replace(status=status)
+
+    headers, body = gateway.notice(event)
+
+    assert gateway.interpret_event(headers, body) == event
+
+
+def test_a_notice_has_the_shape_of_a_wompi_transaction_event(
+    gateway: FakePaymentGateway,
+) -> None:
+    """Edge case: the body is Wompi's transaction.updated, the amount in cents."""
+    headers, body = gateway.notice(EVENT)
+
+    assert json.loads(body) == _transaction()
+    assert headers == {CHECKSUM_HEADER: gateway.checksum(body)}
+
+
+def test_the_checksum_header_is_found_whatever_its_case(gateway: FakePaymentGateway) -> None:
+    """Edge case: header names are case-insensitive, and the server writes them in lower case."""
+    _, body = gateway.notice(EVENT)
+
+    assert gateway.interpret_event({"x-event-checksum": gateway.checksum(body)}, body) == EVENT
+
+
+def test_cents_become_pesos_with_two_decimals(gateway: FakePaymentGateway) -> None:
+    """Edge case: 12345 cents are 123.45 pesos, kept exactly as the column stores them."""
+    headers, body = _signed(gateway, _transaction(amount_in_cents=12345))
+
+    assert gateway.interpret_event(headers, body).amount == Decimal("123.45")
+
+
+def test_an_event_signed_with_another_secret_is_refused(gateway: FakePaymentGateway) -> None:
+    """Unhappy path: an impostor who does not know the secret cannot sign an event."""
+    headers, body = FakePaymentGateway("another-secret").notice(EVENT)
+
+    with pytest.raises(InvalidPaymentEventError):
+        gateway.interpret_event(headers, body)
+
+
+def test_an_event_changed_after_signing_is_refused(gateway: FakePaymentGateway) -> None:
+    """Unhappy path: the signature covers the whole body; changing the result breaks it."""
+    headers, body = gateway.notice(EVENT._replace(status=PaymentStatus.declined))
+
+    with pytest.raises(InvalidPaymentEventError):
+        gateway.interpret_event(headers, body.replace(b"DECLINED", b"APPROVED"))
+
+
+@pytest.mark.parametrize(
+    "headers",
+    [{}, {CHECKSUM_HEADER: ""}, {CHECKSUM_HEADER: "ñ" * 64}],
+    ids=["missing", "empty", "not-ascii"],
+)
+def test_an_event_without_a_valid_checksum_is_refused(
+    gateway: FakePaymentGateway, headers: dict[str, str]
+) -> None:
+    """Unhappy path: no header, an empty one, or one that is not even ASCII: refused, no crash."""
+    _, body = gateway.notice(EVENT)
+
+    with pytest.raises(InvalidPaymentEventError):
+        gateway.interpret_event(headers, body)
+
+
+@pytest.mark.parametrize(
+    "payload",
+    [
+        {"event": "nequi_token.updated", "data": _transaction()["data"]},
+        {"event": "transaction.updated", "data": {}},
+        _transaction(status="REFUNDED"),
+        _transaction(amount_in_cents="5000000"),
+        _transaction(amount_in_cents=50000.0),
+        _transaction(amount_in_cents=0),
+        _transaction(reference=""),
+        _transaction(reference="r" * 65),
+        _transaction(id=None),
+        _transaction(payment_method_type="M" * 51),
+        ["not", "an", "object"],
+    ],
+    ids=[
+        "other-event",
+        "no-transaction",
+        "unknown-status",
+        "amount-as-text",
+        "amount-as-float",
+        "zero-amount",
+        "empty-reference",
+        "reference-too-long",
+        "no-transaction-id",
+        "method-too-long",
+        "not-an-object",
+    ],
+)
+def test_a_signed_event_the_app_cannot_read_is_refused(
+    gateway: FakePaymentGateway, payload: object
+) -> None:
+    """Unhappy path: signed, but not a transaction.updated with every field the app stores."""
+    headers, body = _signed(gateway, payload)
+
+    with pytest.raises(InvalidPaymentEventError):
+        gateway.interpret_event(headers, body)
+
+
+def test_a_signed_body_that_is_not_json_is_refused(gateway: FakePaymentGateway) -> None:
+    """Edge case: a body that is not JSON at all, even signed, is refused and not a crash."""
+    body = b"status=APPROVED"
+
+    with pytest.raises(InvalidPaymentEventError):
+        gateway.interpret_event({CHECKSUM_HEADER: gateway.checksum(body)}, body)
```

### Anexo F — fase F (repositorio y lectura bloqueada)

```diff
diff --git a/app/repositories/payment_repository.py b/app/repositories/payment_repository.py
new file mode 100644
index 0000000..1753f04
--- /dev/null
+++ b/app/repositories/payment_repository.py
@@ -0,0 +1,50 @@
+"""Data access of payment attempts: it adds and flushes, and never commits (ADR-0030)."""
+
+from sqlalchemy import select
+from sqlalchemy.ext.asyncio import AsyncSession
+
+from app.models.payment import PaymentAttempt, PaymentStatus
+
+
+class PaymentRepository:
+    """Handles data access regarding the PaymentAttempt entity; the service commits (ADR-0030)."""
+
+    def __init__(self, db: AsyncSession) -> None:
+        self.db = db
+
+    async def add(self, attempt: PaymentAttempt) -> PaymentAttempt:
+        """Adds an attempt and flushes it, so it gets its id and the indexes judge it now.
+
+        Args:
+            attempt: The new attempt.
+
+        Returns:
+            The same attempt, with its id.
+
+        Raises:
+            IntegrityError: An index, a CHECK or a key refused it. The session must be rolled
+                back before it is used again.
+        """
+        self.db.add(attempt)
+        await self.db.flush()
+        return attempt
+
+    async def pending_attempt(self, reservation_id: int) -> PaymentAttempt | None:
+        """Reads the attempt of a reservation that still waits for its result, if there is one.
+
+        A reservation has one at most (uq_payment_attempt_one_pending). The caller holds the
+        reservation's row locked, so no other start of its payment adds one meanwhile. This row
+        is not locked: a notice locks the attempt before the reservation, and locking it after
+        the reservation here could make the two wait for each other (ADR-0034).
+
+        Args:
+            reservation_id: The reservation's id.
+
+        Returns:
+            The pending attempt; None if the reservation has none, or all have their result.
+        """
+        stmt = select(PaymentAttempt).where(
+            PaymentAttempt.reservation_id == reservation_id,
+            PaymentAttempt.status == PaymentStatus.pending,
+        )
+        return (await self.db.execute(stmt)).scalar_one_or_none()
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
index 5ef91a4..18e57fb 100644
--- a/app/repositories/reservation_repository.py
+++ b/app/repositories/reservation_repository.py
@@ -13,6 +13,7 @@ from app.models.reservation import (
     ReservationStatus,
     ReservationStatusFilter,
 )
+from app.models.service import TouristService
 from app.models.user import User
 
 _PENDING = ReservationStatus.pending
@@ -51,6 +52,19 @@ class ReservationCounts(NamedTuple):
     expired: int
 
 
+class LockedReservation(NamedTuple):
+    """A reservation read under a row lock, and whether it holds its date now (BE-16).
+
+    Attributes:
+        reservation: The stored reservation, with its package and the package's windows loaded.
+        live: Whether it is live now: confirmed, or pending within its payment window, decided
+            in SQL by _holds_its_date and never by the column alone (ADR-0028, point 7).
+    """
+
+    reservation: Reservation
+    live: bool
+
+
 def _holds_its_date(now: datetime) -> ColumnElement[bool]:
     """Selects the live reservations: confirmed, or pending within their payment window.
 
@@ -194,6 +208,36 @@ class ReservationRepository:
         await self.db.flush()
         return reservation
 
+    async def lock(self, reservation_id: int, now: datetime) -> LockedReservation | None:
+        """Reads a reservation and locks its row until the transaction ends (FOR UPDATE).
+
+        On PostgreSQL, a payment, a booking or the scheduled task that writes the same row waits
+        for this transaction; and this read waits for theirs and returns the row as they left
+        it. SQLite has no row locks and ignores the clause. populate_existing replaces any copy
+        of the row the session already holds, so the caller decides on what is stored (BE-16).
+
+        Args:
+            reservation_id: The reservation's id.
+            now: The current instant, in UTC.
+
+        Returns:
+            The reservation and whether it is live; None if no reservation has that id.
+        """
+        stmt = (
+            select(Reservation, _holds_its_date(now))
+            .options(
+                selectinload(Reservation.service).selectinload(TouristService.availability_windows)
+            )
+            .where(Reservation.id == reservation_id)
+            .with_for_update()
+            .execution_options(populate_existing=True)
+        )
+        row = (await self.db.execute(stmt)).tuples().first()
+        if row is None:
+            return None
+        reservation, live = row
+        return LockedReservation(reservation, bool(live))
+
     async def expire_overdue(self, now: datetime) -> list[int]:
         """Marks expired every pending reservation whose payment window ended, of anyone.
 
diff --git a/tests/test_payment_repository.py b/tests/test_payment_repository.py
new file mode 100644
index 0000000..a1ad81d
--- /dev/null
+++ b/tests/test_payment_repository.py
@@ -0,0 +1,106 @@
+"""Tests of PaymentRepository on the suite's database (BE-16, ADR-0030, ADR-0034).
+
+Rows are seeded through the ORM, bypassing every rule. What a rollback leaves shows what the
+repository did not commit.
+"""
+
+from datetime import UTC, date, datetime
+from decimal import Decimal
+
+import pytest
+from sqlalchemy import func, select
+from sqlalchemy.exc import IntegrityError
+
+from app.models.payment import PaymentAttempt, PaymentStatus
+from app.models.reservation import Reservation
+from app.repositories.payment_repository import PaymentRepository
+
+EXPIRES_AT = datetime(2026, 12, 15, 17, 30, tzinfo=UTC)
+
+
+@pytest.fixture
+async def reservation(persist_package, persist_user, persist_reservation) -> Reservation:
+    """A pending reservation of a tourist, committed."""
+    package = await persist_package()
+    tourist = await persist_user()
+    stored: Reservation = await persist_reservation(
+        package, tourist, day=date(2027, 1, 20), expires_at=EXPIRES_AT
+    )
+    return stored
+
+
+def _attempt(
+    reservation_id: int, reference: str, status: PaymentStatus = PaymentStatus.pending
+) -> PaymentAttempt:
+    """Builds an attempt to pay a reservation, pending unless told otherwise."""
+    return PaymentAttempt(
+        reservation_id=reservation_id,
+        reference=reference,
+        status=status,
+        amount=Decimal("50000.00"),
+    )
+
+
+async def _count(db_session) -> int:
+    """Counts the stored attempts."""
+    count: int = (
+        await db_session.execute(select(func.count()).select_from(PaymentAttempt))
+    ).scalar_one()
+    return count
+
+
+async def test_add_flushes_the_attempt_without_committing_it(db_session, reservation):
+    """Happy path: the attempt gets its id and its defaults at once; a rollback leaves no row."""
+    attempt = await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
+
+    assert attempt.id is not None
+    assert attempt.refund_due is False
+    await db_session.rollback()
+    assert await _count(db_session) == 0
+
+
+async def test_add_lets_the_reference_index_refuse_a_repeated_reference(db_session, reservation):
+    """Unhappy path: the flush asks the index at once, so the error comes from add."""
+    repository = PaymentRepository(db_session)
+    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
+
+    with pytest.raises(IntegrityError):
+        await repository.add(_attempt(reservation.id, "ref-1"))
+
+
+async def test_add_lets_the_key_refuse_an_attempt_of_no_reservation(db_session, reservation):
+    """Unhappy path: an attempt of a reservation that does not exist is refused by its key."""
+    with pytest.raises(IntegrityError):
+        await PaymentRepository(db_session).add(_attempt(reservation.id + 1, "ref-1"))
+
+
+async def test_add_lets_the_index_refuse_a_second_pending_attempt(db_session, reservation):
+    """Unhappy path: a reservation has one attempt without a result at most (ADR-0034)."""
+    repository = PaymentRepository(db_session)
+    await repository.add(_attempt(reservation.id, "ref-1"))
+
+    with pytest.raises(IntegrityError):
+        await repository.add(_attempt(reservation.id, "ref-2"))
+
+
+async def test_pending_attempt_reads_the_one_that_waits_for_its_result(db_session, reservation):
+    """Happy path: the reservation's pending attempt, and not the one that has its result."""
+    repository = PaymentRepository(db_session)
+    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
+    waiting = await repository.add(_attempt(reservation.id, "ref-2"))
+
+    assert await repository.pending_attempt(reservation.id) is waiting
+
+
+async def test_pending_attempt_returns_none_when_the_reservation_has_none(
+    db_session, reservation, persist_package, persist_user, persist_reservation
+):
+    """Unhappy path: its attempt has a result, and another reservation's pending one is not its."""
+    other = await persist_reservation(
+        await persist_package(), await persist_user(), day=date(2027, 1, 21), expires_at=EXPIRES_AT
+    )
+    repository = PaymentRepository(db_session)
+    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
+    await repository.add(_attempt(other.id, "ref-2"))
+
+    assert await repository.pending_attempt(reservation.id) is None
diff --git a/tests/test_reservation_repository.py b/tests/test_reservation_repository.py
index 5128aad..8dc6c94 100644
--- a/tests/test_reservation_repository.py
+++ b/tests/test_reservation_repository.py
@@ -4,12 +4,16 @@ Rows are seeded through the ORM, bypassing every rule. The clock is a parameter
 Dec 2026, noon in Bogotá. What a rollback leaves shows what the repository did not commit.
 """
 
+from collections.abc import Iterator
 from datetime import UTC, date, datetime, timedelta
 from decimal import Decimal
 
 import pytest
-from sqlalchemy import select
+from sqlalchemy import event, select, update
+from sqlalchemy.dialects import postgresql
 from sqlalchemy.exc import IntegrityError
+from sqlalchemy.orm import ORMExecuteState
+from sqlalchemy.sql import ClauseElement
 
 from app.models.reservation import Reservation, ReservationStatus
 from app.models.service import AvailabilityMode, TouristService
@@ -275,3 +279,107 @@ async def test_live_from_returns_the_live_ones_of_the_package_by_date_with_their
         (early, second.cedula),
         (late, first.cedula),
     ]
+
+
+@pytest.fixture
+def sent_to_postgresql(db_session) -> Iterator[list[str]]:
+    """Records each ORM statement of the test's session, compiled as PostgreSQL would get it.
+
+    SQLite drops FOR UPDATE, so the text the suite runs cannot show the lock; the statement
+    compiled for PostgreSQL does.
+    """
+    statements: list[str] = []
+
+    def record(state: ORMExecuteState) -> None:
+        statement = state.statement
+        assert isinstance(statement, ClauseElement)
+        statements.append(str(statement.compile(dialect=postgresql.dialect())))
+
+    event.listen(db_session.sync_session, "do_orm_execute", record)
+    yield statements
+    event.remove(db_session.sync_session, "do_orm_execute", record)
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at", "live"),
+    [
+        (PENDING, NOW + timedelta(seconds=1), True),
+        (PENDING, NOW, False),
+        (CONFIRMED, NOW - timedelta(days=1), True),
+        (EXPIRED, NOW + timedelta(minutes=10), False),
+        (CANCELLED, NOW + timedelta(minutes=10), False),
+    ],
+    ids=["payable-pending", "ended-pending", "confirmed", "expired", "cancelled"],
+)
+async def test_lock_says_whether_the_reservation_is_live_by_the_clock(
+    db_session, persist_user, status, expires_at, live
+):
+    """Happy path and edges: live is decided as _holds_its_date does, not by the column."""
+    user = await persist_user()
+    package = await _package(db_session)
+    [reservation_id] = await _seed(
+        db_session, _reservation(package.id, user.id, status=status, expires_at=expires_at)
+    )
+
+    locked = await ReservationRepository(db_session).lock(reservation_id, NOW)
+
+    assert locked is not None
+    assert (locked.reservation.id, locked.reservation.status, locked.live) == (
+        reservation_id,
+        status,
+        live,
+    )
+
+
+async def test_lock_loads_the_package_and_its_windows(db_session, persist_user):
+    """Happy path: the package and its windows come loaded, so the caller can judge the date."""
+    user = await persist_user()
+    package = await _package(db_session)
+    [reservation_id] = await _seed(db_session, _reservation(package.id, user.id))
+    db_session.expunge_all()
+
+    locked = await ReservationRepository(db_session).lock(reservation_id, NOW)
+
+    assert locked is not None
+    assert locked.reservation.service.id == package.id
+    assert locked.reservation.service.availability_windows == []
+
+
+async def test_lock_returns_none_for_an_unknown_id(db_session):
+    """Unhappy path: no reservation has the id."""
+    assert await ReservationRepository(db_session).lock(999, NOW) is None
+
+
+async def test_lock_reads_the_row_for_update_on_postgresql(
+    db_session, persist_user, sent_to_postgresql
+):
+    """Edge case: the read locks the row on PostgreSQL, where payments run concurrently."""
+    user = await persist_user()
+    package = await _package(db_session)
+    [reservation_id] = await _seed(db_session, _reservation(package.id, user.id))
+    db_session.expunge_all()
+
+    await ReservationRepository(db_session).lock(reservation_id, NOW)
+
+    reads = [sql for sql in sent_to_postgresql if "\nFROM reservations" in sql]
+    assert len(reads) == 1
+    assert reads[0].endswith("FOR UPDATE")
+
+
+async def test_lock_replaces_a_stale_copy_the_session_holds(db_session, persist_user):
+    """Edge case: another writer expired the row; the copy in the session still says pending."""
+    user = await persist_user()
+    package = await _package(db_session)
+    held = _reservation(package.id, user.id)
+    [reservation_id] = await _seed(db_session, held)
+    await db_session.execute(
+        update(Reservation).where(Reservation.id == reservation_id).values(status=EXPIRED),
+        execution_options={"synchronize_session": False},
+    )
+    assert held.status is PENDING
+
+    locked = await ReservationRepository(db_session).lock(reservation_id, NOW)
+
+    assert locked is not None
+    assert locked.reservation is held
+    assert held.status is EXPIRED
```

### Anexo G — fase G (iniciar un pago)

```diff
diff --git a/app/services/payment_service.py b/app/services/payment_service.py
new file mode 100644
index 0000000..bd2fd1f
--- /dev/null
+++ b/app/services/payment_service.py
@@ -0,0 +1,156 @@
+"""Payments of reservations: a tourist starts one, and the gateway settles it (BE-16, ADR-0034)."""
+
+from datetime import date, datetime
+from typing import NamedTuple
+from uuid import uuid4
+
+from app.core.exceptions import NotFoundError, ReservationNotPayableError
+from app.models.audit import AuditAction
+from app.models.payment import PaymentAttempt, PaymentStatus
+from app.models.reservation import ReservationStatus
+from app.models.service import TouristService
+from app.models.user import User
+from app.repositories.payment_repository import PaymentRepository
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.services import availability_rules
+from app.services.audit_service import AuditService, audit_value
+from app.services.payment_gateway import Checkout, PaymentGateway, PaymentRequest
+
+# The columns the CREATE row of an attempt records: the attempt as stored (ADR-0021, point 6).
+_STARTED_COLUMNS = ("reservation_id", "reference", "status", "amount")
+
+
+class StartedPayment(NamedTuple):
+    """The attempt the tourist pays, and where: a new one, or the one that waits for its result.
+
+    Attributes:
+        attempt: The stored attempt, pending.
+        checkout: The gateway's page for it.
+        expires_at: When the reservation's payment window ends, in UTC: the deadline to pay.
+        created: True if this call started the attempt; False if it gave back the open one.
+    """
+
+    attempt: PaymentAttempt
+    checkout: Checkout
+    expires_at: datetime
+    created: bool
+
+
+def _still_offered(package: TouristService, day: date) -> bool:
+    """Tells whether a reservation's package still offers its day (A4, A5 and B2 of BE-16).
+
+    Args:
+        package: The reservation's package, with its windows loaded.
+        day: The reservation's day.
+
+    Returns:
+        True if the package is out of the recycle bin, active, and offers the day by its mode
+        and its windows.
+    """
+    windows = [(window.start_date, window.end_date) for window in package.availability_windows]
+    return (
+        package.deleted_at is None
+        and package.is_available
+        and availability_rules.offers_day(package.availability_mode, windows, day)
+    )
+
+
+class PaymentService:
+    """Business rules of payments. It ends its own transaction (ADR-0030)."""
+
+    def __init__(
+        self,
+        payment_repo: PaymentRepository,
+        reservation_repo: ReservationRepository,
+        audit_service: AuditService,
+        unit_of_work: UnitOfWork,
+        gateway: PaymentGateway,
+    ) -> None:
+        self.payment_repo = payment_repo
+        self.reservation_repo = reservation_repo
+        self.audit_service = audit_service
+        self.unit_of_work = unit_of_work
+        self.gateway = gateway
+
+    async def start_payment(self, reservation_id: int, tourist: User) -> StartedPayment:
+        """Starts an attempt to pay a tourist's reservation, and asks the gateway for its page.
+
+        It locks the reservation's row and checks, in this order: the reservation exists and is
+        the tourist's; it is not paid; it is live, by the clock and not by the column (ADR-0028,
+        point 7); its package is out of the recycle bin, active, and offers its date. A
+        reservation has one attempt without a result at most (ADR-0034): if one waits, it is
+        given back with its page, and nothing is stored or audited, since nothing changes
+        (ADR-0021); the request's session ends the transaction, as on a refusal. Otherwise, in
+        one transaction (ADR-0030), it stores a pending attempt with a new reference and the
+        reservation's frozen price, and audits it as stored, by the tourist. Once an attempt
+        has its result, the next call starts a new one, and each attempt is kept (B5, A6).
+
+        Args:
+            reservation_id: The reservation to pay.
+            tourist: The tourist who pays, as the tourist guard resolved them.
+
+        Returns:
+            The attempt, the gateway's page, the deadline to pay, and whether it is new.
+
+        Raises:
+            NotFoundError: If no reservation has that id, or it is another tourist's: both get
+                the same answer, so nobody learns which reservations exist (ADR-0029).
+            ReservationNotPayableError: If the reservation is paid, cancelled or its window
+                ended, or its package is inactive, in the recycle bin, or no longer offers the
+                date.
+        """
+        # A failed transaction expires every loaded row; read what is needed first (ADR-0030).
+        tourist_id, cedula = tourist.id, tourist.cedula
+        locked = await self.reservation_repo.lock(reservation_id, availability_rules.utc_now())
+        if locked is None or locked.reservation.user_id != tourist_id:
+            raise NotFoundError(detail="Reserva no encontrada.")
+        reservation = locked.reservation
+        if reservation.status is ReservationStatus.confirmed:
+            raise ReservationNotPayableError(detail="La reserva ya está pagada.")
+        if not locked.live:
+            raise ReservationNotPayableError(
+                detail="La reserva ya no se puede pagar: su plazo terminó o fue cancelada."
+            )
+        if not _still_offered(reservation.service, reservation.reservation_date):
+            raise ReservationNotPayableError(
+                detail="El paquete de la reserva ya no se ofrece en esa fecha."
+            )
+
+        waiting = await self.payment_repo.pending_attempt(reservation.id)
+        if waiting is not None:
+            checkout = self._checkout(waiting, reservation.expires_at)
+            return StartedPayment(waiting, checkout, reservation.expires_at, created=False)
+
+        attempt = await self.payment_repo.add(
+            PaymentAttempt(
+                reservation_id=reservation.id,
+                reference=uuid4().hex,
+                status=PaymentStatus.pending,
+                amount=reservation.total_amount,
+            )
+        )
+        checkout = self._checkout(attempt, reservation.expires_at)
+        self.audit_service.stage_transaction(
+            entity_name="PaymentAttempt",
+            entity_id=str(attempt.id),
+            action=AuditAction.CREATE,
+            performed_by=cedula,
+            changes={column: audit_value(getattr(attempt, column)) for column in _STARTED_COLUMNS},
+        )
+        await self.unit_of_work.commit()
+        return StartedPayment(attempt, checkout, reservation.expires_at, created=True)
+
+    def _checkout(self, attempt: PaymentAttempt, expires_at: datetime) -> Checkout:
+        """Asks the gateway for the page where an attempt is paid, open until the deadline.
+
+        Args:
+            attempt: The pending attempt, new or given back.
+            expires_at: When the reservation's payment window ends, in UTC.
+
+        Returns:
+            The gateway's page for the attempt.
+        """
+        return self.gateway.start_payment(
+            PaymentRequest(attempt.reference, attempt.amount, expires_at)
+        )
diff --git a/tests/test_payment_service.py b/tests/test_payment_service.py
new file mode 100644
index 0000000..ef6fbb1
--- /dev/null
+++ b/tests/test_payment_service.py
@@ -0,0 +1,343 @@
+"""Tests of PaymentService.start_payment on the suite's database (BE-16, ADR-0034).
+
+A tourist starts an attempt to pay a reservation, or gets back the one that waits for its result.
+The rules' clock is fixed at 15 Dec 2026, noon in Bogotá. Each refusal raises its domain error and
+stores nothing: no attempt, no audit row.
+The gateway is a double autospecced on the fake one, so what the service asks of it is checked.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
+from unittest.mock import MagicMock, create_autospec
+
+import pytest
+from sqlalchemy import func, select
+
+from app.adapters.fake_payment_gateway import FakePaymentGateway
+from app.core.exceptions import NotFoundError, ReservationNotPayableError
+from app.models.audit import AuditAction, AuditLog
+from app.models.payment import PaymentAttempt, PaymentStatus
+from app.models.reservation import ReservationStatus
+from app.models.service import AvailabilityMode
+from app.repositories.audit_repository import AuditRepository
+from app.repositories.payment_repository import PaymentRepository
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.services import availability_rules
+from app.services.audit_service import AuditService
+from app.services.payment_gateway import Checkout, PaymentRequest
+from app.services.payment_service import PaymentService
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+DAY = date(2027, 1, 20)
+WINDOW_ENDS = NOW + timedelta(minutes=20)
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the payment service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+@pytest.fixture
+def gateway() -> MagicMock:
+    """The fake gateway, as a double that answers as the real fake does."""
+    double: MagicMock = create_autospec(FakePaymentGateway, instance=True)
+    double.start_payment.side_effect = FakePaymentGateway("secret").start_payment
+    return double
+
+
+@pytest.fixture
+def payment_service(db_session, gateway) -> PaymentService:
+    """The payment service over the test's own session, as get_payment_service builds it."""
+    return PaymentService(
+        PaymentRepository(db_session),
+        ReservationRepository(db_session),
+        AuditService(AuditRepository(db_session)),
+        UnitOfWork(db_session),
+        gateway,
+    )
+
+
+async def _attempts(db_session) -> list[PaymentAttempt]:
+    """Returns every stored attempt, by id."""
+    rows = await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))
+    return list(rows.scalars().all())
+
+
+async def _audit_rows(db_session) -> int:
+    """Counts the stored audit rows."""
+    count: int = (await db_session.execute(select(func.count()).select_from(AuditLog))).scalar_one()
+    return count
+
+
+def _utc(moment: datetime) -> datetime:
+    """Reads an instant SQLite gave back without a zone as the UTC it is (BE-31)."""
+    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)
+
+
+async def test_a_tourist_starts_an_attempt_to_pay_a_pending_reservation(
+    db_session, payment_service, gateway, persist_package, persist_user, persist_reservation
+):
+    """Happy path: a pending attempt with a new reference and the frozen price, audited."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+
+    started = await payment_service.start_payment(reservation.id, tourist)
+
+    [stored] = await _attempts(db_session)
+    assert stored is started.attempt
+    assert (stored.reservation_id, stored.status, stored.amount, stored.refund_due) == (
+        reservation.id,
+        PaymentStatus.pending,
+        Decimal("50000.00"),
+        False,
+    )
+    assert len(stored.reference) == 32
+    assert int(stored.reference, 16) >= 0
+    assert (stored.gateway_transaction_id, stored.payment_method, stored.settled_at) == (
+        None,
+        None,
+        None,
+    )
+    assert started.checkout == Checkout(f"https://pasarela-falsa.invalid/pagar/{stored.reference}")
+    assert _utc(started.expires_at) == WINDOW_ENDS
+    [request] = [call.args[0] for call in gateway.start_payment.call_args_list]
+    assert request == PaymentRequest(stored.reference, Decimal("50000.00"), started.expires_at)
+    [log] = (await db_session.execute(select(AuditLog))).scalars().all()
+    assert (log.entity_name, log.entity_id, log.action, log.performed_by) == (
+        "PaymentAttempt",
+        str(stored.id),
+        AuditAction.CREATE,
+        tourist.cedula,
+    )
+    assert log.changes == {
+        "reservation_id": reservation.id,
+        "reference": stored.reference,
+        "status": "pending",
+        "amount": "50000.00",
+    }
+    await db_session.refresh(reservation)
+    assert reservation.status is ReservationStatus.pending
+
+
+async def test_a_second_call_gives_back_the_attempt_that_waits_for_its_result(
+    db_session, payment_service, gateway, persist_package, persist_user, persist_reservation
+):
+    """Edge case (ADR-0034): one attempt without a result per reservation; the open one comes
+    back with the same page, and nothing new is stored or audited."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+
+    first = await payment_service.start_payment(reservation.id, tourist)
+    second = await payment_service.start_payment(reservation.id, tourist)
+
+    [stored] = await _attempts(db_session)
+    assert first.attempt is stored
+    assert second.attempt is stored
+    assert (first.created, second.created) == (True, False)
+    assert second.checkout == first.checkout
+    assert _utc(second.expires_at) == WINDOW_ENDS
+    requests = [call.args[0] for call in gateway.start_payment.call_args_list]
+    assert requests == [PaymentRequest(stored.reference, Decimal("50000.00"), first.expires_at)] * 2
+    assert await _audit_rows(db_session) == 1
+
+
+@pytest.mark.parametrize(
+    ("result", "refund_due"),
+    [
+        (PaymentStatus.declined, False),
+        (PaymentStatus.voided, False),
+        (PaymentStatus.error, False),
+        (PaymentStatus.approved, True),
+    ],
+    ids=["declined", "voided", "error", "approved-waiting-for-a-refund"],
+)
+async def test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one(
+    db_session,
+    payment_service,
+    persist_package,
+    persist_user,
+    persist_reservation,
+    result,
+    refund_due,
+):
+    """Happy path (A10, B5): once the open attempt has its result, a new one starts and both
+    stay; also after an approval that waits to be refunded, while the reservation is payable."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+    first = await payment_service.start_payment(reservation.id, tourist)
+    first.attempt.status, first.attempt.refund_due = result, refund_due
+    await db_session.commit()
+
+    second = await payment_service.start_payment(reservation.id, tourist)
+
+    assert second.created is True
+    assert second.attempt.reference != first.attempt.reference
+    assert [(row.id, row.status) for row in await _attempts(db_session)] == [
+        (first.attempt.id, result),
+        (second.attempt.id, PaymentStatus.pending),
+    ]
+    assert await _audit_rows(db_session) == 2
+
+
+@pytest.mark.parametrize(
+    ("row", "field", "value"),
+    [("reservation", "expires_at", NOW), ("package", "is_available", False)],
+    ids=["window-ended", "package-inactive"],
+)
+async def test_an_open_attempt_is_not_given_back_once_the_reservation_cannot_be_paid(
+    db_session,
+    payment_service,
+    gateway,
+    persist_package,
+    persist_user,
+    persist_reservation,
+    row,
+    field,
+    value,
+):
+    """Unhappy path (B4, A4): with an attempt waiting, the refusal comes first, as without one."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+    await payment_service.start_payment(reservation.id, tourist)
+    setattr({"reservation": reservation, "package": package}[row], field, value)
+    await db_session.commit()
+
+    with pytest.raises(ReservationNotPayableError):
+        await payment_service.start_payment(reservation.id, tourist)
+
+    assert len(await _attempts(db_session)) == 1
+    assert await _audit_rows(db_session) == 1
+    gateway.start_payment.assert_called_once()
+
+
+async def test_an_unknown_reservation_is_not_found(db_session, payment_service, persist_user):
+    """Unhappy path: no reservation has the id; nothing is written."""
+    tourist = await persist_user()
+
+    with pytest.raises(NotFoundError):
+        await payment_service.start_payment(999, tourist)
+
+    assert await _attempts(db_session) == []
+    assert await _audit_rows(db_session) == 0
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at"),
+    [(ReservationStatus.pending, WINDOW_ENDS), (ReservationStatus.expired, NOW)],
+    ids=["payable", "expired"],
+)
+async def test_another_tourists_reservation_is_not_found(
+    db_session,
+    payment_service,
+    persist_package,
+    persist_user,
+    persist_reservation,
+    status,
+    expires_at,
+):
+    """Unhappy path (B6): someone else's reservation answers as one that does not exist.
+
+    Also when it could not be paid anyway: the owner is checked first, so the answer never says
+    anything about another tourist's reservation (ADR-0029, points 3 and 4).
+    """
+    owner, intruder = await persist_user(), await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(
+        package, owner, day=DAY, expires_at=expires_at, status=status
+    )
+
+    with pytest.raises(NotFoundError):
+        await payment_service.start_payment(reservation.id, intruder)
+
+    assert await _attempts(db_session) == []
+    assert await _audit_rows(db_session) == 0
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at"),
+    [
+        (ReservationStatus.pending, NOW),
+        (ReservationStatus.pending, NOW - timedelta(minutes=5)),
+        (ReservationStatus.expired, WINDOW_ENDS),
+        (ReservationStatus.cancelled, WINDOW_ENDS),
+        (ReservationStatus.confirmed, WINDOW_ENDS),
+    ],
+    ids=["window-ends-now", "window-ended", "expired", "cancelled", "paid"],
+)
+async def test_a_reservation_that_cannot_be_paid_is_refused(
+    db_session,
+    payment_service,
+    gateway,
+    persist_package,
+    persist_user,
+    persist_reservation,
+    status,
+    expires_at,
+):
+    """Unhappy path (B4): paid, cancelled, or past its window even while it says pending."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(
+        package, tourist, day=DAY, expires_at=expires_at, status=status
+    )
+
+    with pytest.raises(ReservationNotPayableError):
+        await payment_service.start_payment(reservation.id, tourist)
+
+    assert await _attempts(db_session) == []
+    assert await _audit_rows(db_session) == 0
+    gateway.start_payment.assert_not_called()
+
+
+@pytest.mark.parametrize(
+    ("package_state", "windows"),
+    [
+        ({"is_available": False}, None),
+        ({"deleted_at": NOW - timedelta(hours=1)}, None),
+        (
+            {"mode": AvailabilityMode.date_ranges},
+            [(DAY + timedelta(days=1), DAY + timedelta(days=9))],
+        ),
+        ({"mode": AvailabilityMode.date_ranges}, []),
+    ],
+    ids=["inactive", "in-the-recycle-bin", "date-out-of-its-windows", "no-window-left"],
+)
+async def test_a_reservation_whose_package_no_longer_offers_its_date_is_refused(
+    db_session,
+    payment_service,
+    persist_package,
+    persist_user,
+    persist_reservation,
+    package_state,
+    windows,
+):
+    """Unhappy path (A4, A5, B2): nobody pays for a service ASOPRADO no longer offers."""
+    tourist = await persist_user()
+    package = await persist_package(windows=windows, **package_state)
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+
+    with pytest.raises(ReservationNotPayableError):
+        await payment_service.start_payment(reservation.id, tourist)
+
+    assert await _attempts(db_session) == []
+    assert await _audit_rows(db_session) == 0
+
+
+async def test_a_package_window_that_covers_the_date_lets_it_be_paid(
+    db_session, payment_service, persist_package, persist_user, persist_reservation
+):
+    """Edge case: a window in date_ranges that starts and ends on the day still offers it."""
+    tourist = await persist_user()
+    package = await persist_package(mode=AvailabilityMode.date_ranges, windows=[(DAY, DAY)])
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+
+    started = await payment_service.start_payment(reservation.id, tourist)
+
+    assert started.attempt.status is PaymentStatus.pending
+    assert len(await _attempts(db_session)) == 1
```

### Anexo H — fase H (la ruta de iniciar; punto de corte)

```diff
diff --git a/app/api/dependencies.py b/app/api/dependencies.py
index a1d6282..793dc09 100644
--- a/app/api/dependencies.py
+++ b/app/api/dependencies.py
@@ -5,18 +5,22 @@ from fastapi import Depends, HTTPException, status
 from fastapi.security import OAuth2PasswordBearer
 from sqlalchemy.ext.asyncio import AsyncSession
 
+from app.adapters.fake_payment_gateway import FakePaymentGateway
 from app.core.config import Settings, get_settings
 from app.core.security import ACCESS_TOKEN_SCOPE
 from app.core.storage import AzureStorageClient
 from app.db.database import get_db
 from app.models.user import User, UserRole
 from app.repositories.audit_repository import AuditRepository
+from app.repositories.payment_repository import PaymentRepository
 from app.repositories.reservation_repository import ReservationRepository
 from app.repositories.service_repository import ServiceRepository
 from app.repositories.unit_of_work import UnitOfWork
 from app.repositories.user_repository import UserRepository
 from app.schemas.token import TokenData
 from app.services.audit_service import AuditService
+from app.services.payment_gateway import PaymentGateway
+from app.services.payment_service import PaymentService
 from app.services.reservation_service import ReservationService
 from app.services.tourist_services_service import TouristServicesService
 from app.services.user_access_policy import UserAccessPolicy
@@ -114,6 +118,47 @@ def get_reservation_service(
     )
 
 
+def get_payment_gateway(settings: Settings = Depends(get_settings)) -> PaymentGateway:
+    """Builds the payment gateway that Settings.payment_gateway names (ADR-0034).
+
+    Only the fake exists until the Wompi adapter (backlog BE-27), and Settings refuses any other
+    value at startup, so there is nothing to choose yet. Its events are checked with the secret
+    of the injected settings, so overriding get_settings changes it (ADR-0013).
+
+    Args:
+        settings (Settings): Application settings; supplies the events secret.
+
+    Returns:
+        PaymentGateway: The adapter, behind the port the payment service knows.
+    """
+    return FakePaymentGateway(settings.payment_events_secret)
+
+
+def get_payment_service(
+    db: AsyncSession = Depends(get_db),
+    gateway: PaymentGateway = Depends(get_payment_gateway),
+) -> PaymentService:
+    """Builds the payment service over the request's session.
+
+    Every repository and the unit of work share that one session, so the service stores its
+    writes together or not at all (ADR-0030).
+
+    Args:
+        db (AsyncSession): The request's session.
+        gateway (PaymentGateway): The payment gateway the settings name.
+
+    Returns:
+        PaymentService: The service, ready for one request.
+    """
+    return PaymentService(
+        PaymentRepository(db),
+        ReservationRepository(db),
+        AuditService(AuditRepository(db)),
+        UnitOfWork(db),
+        gateway,
+    )
+
+
 # --- ENDPOINT ACCESS CONTROL ---
 
 
diff --git a/app/api/routers/reservation.py b/app/api/routers/reservation.py
index 7de8df9..14402c3 100644
--- a/app/api/routers/reservation.py
+++ b/app/api/routers/reservation.py
@@ -1,12 +1,18 @@
-"""Reservation routes: a tourist books a package on a date (BE-70) and reads them (BE-17)."""
+"""Reservation routes: a tourist books (BE-70), reads (BE-17) and pays (BE-16) reservations."""
 
 from typing import Annotated
 
-from fastapi import APIRouter, Depends, Query, status
+from fastapi import APIRouter, Depends, Query, Response, status
 
-from app.api.dependencies import TouristDep, get_current_admin_user, get_reservation_service
+from app.api.dependencies import (
+    TouristDep,
+    get_current_admin_user,
+    get_payment_service,
+    get_reservation_service,
+)
 from app.models.reservation import Reservation
 from app.repositories.reservation_repository import ListedReservation
+from app.schemas.payment import PaymentStartResponse
 from app.schemas.reservation import (
     AdminReservationResponse,
     CreationPeriod,
@@ -17,6 +23,7 @@ from app.schemas.reservation import (
     ReservationFilters,
     ReservationResponse,
 )
+from app.services.payment_service import PaymentService
 from app.services.reservation_service import ReservationService
 
 router = APIRouter()
@@ -57,6 +64,45 @@ async def create_reservation(
     return await reservation_service.create_reservation(booking, tourist)
 
 
+@router.post(
+    "/{reservation_id}/pagos",
+    response_model=PaymentStartResponse,
+    status_code=status.HTTP_201_CREATED,
+    responses={status.HTTP_200_OK: {"model": PaymentStartResponse}},
+)
+async def start_payment(
+    reservation_id: int,
+    tourist: TouristDep,
+    response: Response,
+    payment_service: PaymentService = Depends(get_payment_service),
+) -> PaymentStartResponse:
+    """Protected endpoint: a tourist starts paying one of their own reservations (BE-16).
+
+    A reservation has one attempt without a result at most (ADR-0034): 201 when the call
+    starts one, 200 with the same body when it gives back the one that waits. The answer is
+    where to pay; whether the payment went through arrives later, from the gateway.
+
+    Args:
+        reservation_id (int): The reservation to pay.
+        tourist (User): The tourist who pays, resolved by the tourist guard.
+        response (Response): The answer FastAPI sends, whose code says if the attempt is new.
+        payment_service (PaymentService): Injected business-logic service.
+
+    Returns:
+        PaymentStartResponse: The pending attempt, its amount, the deadline and the page.
+    """
+    started = await payment_service.start_payment(reservation_id, tourist)
+    if not started.created:
+        response.status_code = status.HTTP_200_OK
+    return PaymentStartResponse(
+        reference=started.attempt.reference,
+        status=started.attempt.status,
+        amount=started.attempt.amount,
+        expires_at=started.expires_at,
+        checkout_url=started.checkout.url,
+    )
+
+
 @router.get("/mias", response_model=list[OwnReservationResponse])
 async def list_own_reservations(
     query: Annotated[OwnReservationsQuery, Query()],
diff --git a/app/schemas/payment.py b/app/schemas/payment.py
new file mode 100644
index 0000000..e0cc07f
--- /dev/null
+++ b/app/schemas/payment.py
@@ -0,0 +1,30 @@
+"""Bodies of the payment routes (BE-16, ADR-0034)."""
+
+from datetime import datetime
+from decimal import Decimal
+
+from pydantic import BaseModel
+
+from app.models.payment import PaymentStatus
+
+
+class PaymentStartResponse(BaseModel):
+    """An attempt to pay a reservation that has just started, and where the tourist pays it.
+
+    An output DTO on BaseModel, with no input rule (backlog A9). The client takes the tourist to
+    checkout_url; the result arrives later, from the gateway to the webhook, never from the
+    client (ADR-0034).
+
+    Attributes:
+        reference: The attempt's reference, unique; the gateway's notice names it.
+        status: pending: the attempt waits for the gateway's result.
+        amount: What the tourist pays: the reservation's frozen price.
+        expires_at: When the reservation's payment window ends, in UTC: the deadline to pay.
+        checkout_url: The gateway's page where the tourist pays.
+    """
+
+    reference: str
+    status: PaymentStatus
+    amount: Decimal
+    expires_at: datetime
+    checkout_url: str
diff --git a/tests/test_payment_start_route.py b/tests/test_payment_start_route.py
new file mode 100644
index 0000000..630bf63
--- /dev/null
+++ b/tests/test_payment_start_route.py
@@ -0,0 +1,210 @@
+"""Integration tests of POST /reservas/{reservation_id}/pagos (BE-16; ADR-0029, ADR-0034).
+
+A tourist starts paying one of their reservations. The rules' clock is fixed at 15 Dec 2026, noon
+in Bogotá. Each refusal answers {"detail": text} with the code of ADR-0029 and stores nothing.
+Who may call is the inventory's to test (tests/test_route_guards.py).
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
+
+import pytest
+from sqlalchemy import select
+
+from app.models.audit import AuditAction, AuditLog
+from app.models.payment import PaymentAttempt, PaymentStatus
+from app.models.reservation import ReservationStatus
+from app.services import availability_rules
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+DAY = date(2027, 1, 20)
+WINDOW_ENDS = NOW + timedelta(minutes=20)
+ANSWER_KEYS = {"reference", "status", "amount", "expires_at", "checkout_url"}
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the payment service reads."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+def _instant(text: str) -> datetime:
+    """Reads an instant of the JSON; SQLite gives it back without a zone, and it is UTC (BE-31)."""
+    moment = datetime.fromisoformat(text)
+    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)
+
+
+async def _attempts(db_session) -> list[PaymentAttempt]:
+    """Returns every stored attempt, by id."""
+    rows = await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))
+    return list(rows.scalars().all())
+
+
+async def test_a_tourist_starts_paying_a_pending_reservation(
+    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
+):
+    """Happy path: 201 with the pending attempt, its amount, the deadline and the page."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+
+    response = await client.post(
+        f"/reservas/{reservation.id}/pagos", headers=make_auth_headers(tourist)
+    )
+
+    assert response.status_code == 201
+    answer = response.json()
+    assert set(answer) == ANSWER_KEYS
+    [stored] = await _attempts(db_session)
+    assert answer["reference"] == stored.reference
+    assert (answer["status"], answer["amount"]) == ("pending", "50000.00")
+    assert _instant(answer["expires_at"]) == WINDOW_ENDS
+    assert answer["checkout_url"] == f"https://pasarela-falsa.invalid/pagar/{stored.reference}"
+    assert (stored.reservation_id, stored.status) == (reservation.id, PaymentStatus.pending)
+    [log] = (await db_session.execute(select(AuditLog))).scalars().all()
+    assert (log.entity_name, log.action, log.performed_by) == (
+        "PaymentAttempt",
+        AuditAction.CREATE,
+        tourist.cedula,
+    )
+
+
+async def test_a_second_call_answers_200_with_the_attempt_that_waits(
+    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
+):
+    """Edge case (ADR-0034): while the attempt has no result, calling again gives it back: 200,
+    the same body, and still one attempt and one audit row."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+    url, headers = f"/reservas/{reservation.id}/pagos", make_auth_headers(tourist)
+
+    first = await client.post(url, headers=headers)
+    second = await client.post(url, headers=headers)
+
+    assert (first.status_code, second.status_code) == (201, 200)
+    assert second.json() == first.json()
+    assert len(await _attempts(db_session)) == 1
+    assert len((await db_session.execute(select(AuditLog))).scalars().all()) == 1
+
+
+async def test_after_a_result_the_next_call_answers_201_with_a_new_attempt(
+    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
+):
+    """Happy path (A10, B5): the gateway declined the first attempt; the next call starts
+    another, with its own reference, and both are kept."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+    url, headers = f"/reservas/{reservation.id}/pagos", make_auth_headers(tourist)
+    first = await client.post(url, headers=headers)
+    [declined] = await _attempts(db_session)
+    declined.status = PaymentStatus.declined
+    await db_session.commit()
+
+    second = await client.post(url, headers=headers)
+
+    assert second.status_code == 201
+    assert second.json()["reference"] != first.json()["reference"]
+    assert [row.status for row in await _attempts(db_session)] == [
+        PaymentStatus.declined,
+        PaymentStatus.pending,
+    ]
+
+
+async def test_the_contract_documents_both_answers(client):
+    """Edge case: the OpenAPI document gives the client both codes, with the same body."""
+    response = await client.get("/openapi.json")
+
+    answers = response.json()["paths"]["/reservas/{reservation_id}/pagos"]["post"]["responses"]
+    assert {"200", "201"} <= set(answers)
+    assert answers["200"]["content"] == answers["201"]["content"]
+
+
+async def test_another_tourists_reservation_answers_as_one_that_does_not_exist(
+    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
+):
+    """Unhappy path (B6): same code and same body as an unknown id; nothing of the owner shows."""
+    owner, intruder = await persist_user(), await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, owner, day=DAY, expires_at=WINDOW_ENDS)
+    headers = make_auth_headers(intruder)
+
+    foreign = await client.post(f"/reservas/{reservation.id}/pagos", headers=headers)
+    unknown = await client.post(f"/reservas/{reservation.id + 1}/pagos", headers=headers)
+
+    assert (foreign.status_code, unknown.status_code) == (404, 404)
+    assert foreign.json() == unknown.json()
+    assert set(foreign.json()) == {"detail"}
+    assert owner.cedula not in foreign.text
+    assert await _attempts(db_session) == []
+
+
+@pytest.mark.parametrize(
+    ("status", "expires_at", "package_state"),
+    [
+        (ReservationStatus.pending, NOW, {}),
+        (ReservationStatus.confirmed, WINDOW_ENDS, {}),
+        (ReservationStatus.pending, WINDOW_ENDS, {"is_available": False}),
+        (ReservationStatus.pending, WINDOW_ENDS, {"deleted_at": NOW - timedelta(hours=1)}),
+    ],
+    ids=["window-ended", "paid", "inactive-package", "package-in-the-recycle-bin"],
+)
+async def test_a_reservation_that_cannot_be_paid_answers_409(
+    client,
+    db_session,
+    persist_package,
+    persist_user,
+    persist_reservation,
+    make_auth_headers,
+    status,
+    expires_at,
+    package_state,
+):
+    """Unhappy path (B4, A4, B2): the state does not allow it now: 409, and nothing is stored."""
+    tourist = await persist_user()
+    package = await persist_package(**package_state)
+    reservation = await persist_reservation(
+        package, tourist, day=DAY, expires_at=expires_at, status=status
+    )
+
+    response = await client.post(
+        f"/reservas/{reservation.id}/pagos", headers=make_auth_headers(tourist)
+    )
+
+    assert response.status_code == 409
+    assert set(response.json()) == {"detail"}
+    assert isinstance(response.json()["detail"], str)
+    assert await _attempts(db_session) == []
+    assert (await db_session.execute(select(AuditLog))).scalars().all() == []
+
+
+async def test_a_reservation_id_that_is_not_a_number_answers_422(
+    client, db_session, persist_user, make_auth_headers
+):
+    """Edge case: the path parameter is validated before the service is asked."""
+    tourist = await persist_user()
+
+    response = await client.post("/reservas/una/pagos", headers=make_auth_headers(tourist))
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == ["reservation_id"]
+    assert await _attempts(db_session) == []
+
+
+async def test_the_amount_is_the_reservations_frozen_price(
+    client, db_session, persist_package, persist_user, persist_reservation, make_auth_headers
+):
+    """Edge case: a later change to the package's price does not change what the tourist pays."""
+    tourist = await persist_user()
+    package = await persist_package()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+    package.base_price = Decimal("90000.00")
+    await db_session.commit()
+
+    response = await client.post(
+        f"/reservas/{reservation.id}/pagos", headers=make_auth_headers(tourist)
+    )
+
+    assert response.status_code == 201
+    assert response.json()["amount"] == "50000.00"
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index 0e92c9c..479f010 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -59,6 +59,7 @@ PROTECTED_ROUTES: tuple[ProtectedRoute, ...] = (
     ProtectedRoute("PATCH", "/usuarios/{cedula}", "user", _EMPTY_BODY),
     ProtectedRoute("POST", "/reservas/", "tourist", _EMPTY_BODY),
     ProtectedRoute("GET", "/reservas/mias", "tourist"),
+    ProtectedRoute("POST", "/reservas/{reservation_id}/pagos", "tourist"),
 )
 
 # Every route a tourist may not enter: the admin ones and the superadmin ones.
@@ -86,10 +87,12 @@ _TOURIST_PAST_USER_GUARD: dict[tuple[str, str], int] = {
 }
 
 # What each tourist route answers a tourist once its guard lets them through, with the table's
-# body: validation's 422 for the empty body, and the tourist's own (empty) listing.
+# body: validation's 422 for the empty body, the tourist's own (empty) listing, and 404 for a
+# reservation that does not exist.
 _TOURIST_PAST_TOURIST_GUARD: dict[tuple[str, str], int] = {
     ("POST", "/reservas/"): 422,
     ("GET", "/reservas/mias"): 200,
+    ("POST", "/reservas/{reservation_id}/pagos"): 404,
 }
 
 PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
@@ -125,7 +128,11 @@ _ANONYMOUS_ON_PUBLIC_ROUTE: dict[tuple[str, str], int] = {
 }
 
 # Path parameters that name no stored row: the guard must answer before any lookup could.
-_PATH_PARAMS: dict[str, str] = {"cedula": "0000000000", "service_id": "999"}
+_PATH_PARAMS: dict[str, str] = {
+    "cedula": "0000000000",
+    "service_id": "999",
+    "reservation_id": "999",
+}
 
 
 def _url(route: ProtectedRoute) -> str:
```

### Anexo I — fase I (intento por referencia y confirmación)

```diff
diff --git a/app/repositories/payment_repository.py b/app/repositories/payment_repository.py
index 1753f04..8bba089 100644
--- a/app/repositories/payment_repository.py
+++ b/app/repositories/payment_repository.py
@@ -48,3 +48,25 @@ class PaymentRepository:
             PaymentAttempt.status == PaymentStatus.pending,
         )
         return (await self.db.execute(stmt)).scalar_one_or_none()
+
+    async def lock_by_reference(self, reference: str) -> PaymentAttempt | None:
+        """Reads the attempt a reference names and locks its row until the transaction ends.
+
+        On PostgreSQL, a second notice of the same attempt waits here until the first one's
+        transaction ends, and then reads the attempt as the first one left it: a notice that
+        arrives twice, even at once, is applied once (ADR-0034). SQLite ignores FOR UPDATE.
+        populate_existing replaces any copy of the row the session already holds.
+
+        Args:
+            reference: The reference the app gave the gateway.
+
+        Returns:
+            The attempt; None if no attempt has that reference.
+        """
+        stmt = (
+            select(PaymentAttempt)
+            .where(PaymentAttempt.reference == reference)
+            .with_for_update()
+            .execution_options(populate_existing=True)
+        )
+        return (await self.db.execute(stmt)).scalars().first()
diff --git a/app/repositories/reservation_repository.py b/app/repositories/reservation_repository.py
index 18e57fb..c70c03f 100644
--- a/app/repositories/reservation_repository.py
+++ b/app/repositories/reservation_repository.py
@@ -238,6 +238,28 @@ class ReservationRepository:
         reservation, live = row
         return LockedReservation(reservation, bool(live))
 
+    async def confirm(self, reservation_id: int) -> None:
+        """Marks a reservation confirmed: a payment of it was approved (BE-16, ADR-0034).
+
+        One UPDATE, run at once, so the indexes judge it now. Only one index can refuse it,
+        uq_reservation_active_service_date, when another live reservation took the date of an
+        expired one: going from pending or expired to confirmed never adds a row to
+        uq_reservation_one_pending_per_user. So the caller knows the reason without reading
+        the text of the error (ADR-0028, point 11).
+
+        Args:
+            reservation_id: The reservation's id, locked by the caller.
+
+        Raises:
+            IntegrityError: Another live reservation holds the date. The session must be rolled
+                back before it is used again; the service does it.
+        """
+        await self.db.execute(
+            update(Reservation)
+            .where(Reservation.id == reservation_id)
+            .values(status=ReservationStatus.confirmed)
+        )
+
     async def expire_overdue(self, now: datetime) -> list[int]:
         """Marks expired every pending reservation whose payment window ended, of anyone.
 
diff --git a/tests/conftest.py b/tests/conftest.py
index 82e15d7..17ffb5b 100644
--- a/tests/conftest.py
+++ b/tests/conftest.py
@@ -1,4 +1,5 @@
 import itertools
+from collections.abc import Iterator
 from datetime import UTC, date, datetime, timedelta
 from decimal import Decimal
 from typing import Any
@@ -9,8 +10,11 @@ import pytest
 import pytest_asyncio
 from httpx import ASGITransport, AsyncClient
 from sqlalchemy import event
+from sqlalchemy.dialects import postgresql
 from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
+from sqlalchemy.orm import ORMExecuteState
 from sqlalchemy.pool import StaticPool
+from sqlalchemy.sql import ClauseElement
 
 from app.api.dependencies import get_storage_client
 from app.core.config import get_settings
@@ -96,6 +100,29 @@ async def db_session():
         yield session
 
 
+@pytest.fixture
+def sent_to_postgresql(db_session) -> Iterator[list[str]]:
+    """
+    Records each ORM statement of the test's session, compiled as PostgreSQL would get it.
+
+    SQLite drops FOR UPDATE, so the text the suite runs cannot show a row lock; the statement
+    compiled for PostgreSQL does (BE-16).
+
+    Yields:
+        list[str]: The statements, in the order the session ran them.
+    """
+    statements: list[str] = []
+
+    def record(state: ORMExecuteState) -> None:
+        statement = state.statement
+        assert isinstance(statement, ClauseElement)
+        statements.append(str(statement.compile(dialect=postgresql.dialect())))
+
+    event.listen(db_session.sync_session, "do_orm_execute", record)
+    yield statements
+    event.remove(db_session.sync_session, "do_orm_execute", record)
+
+
 @pytest_asyncio.fixture
 async def client():
     """
diff --git a/tests/test_payment_repository.py b/tests/test_payment_repository.py
index a1ad81d..a3fd009 100644
--- a/tests/test_payment_repository.py
+++ b/tests/test_payment_repository.py
@@ -8,7 +8,7 @@ from datetime import UTC, date, datetime
 from decimal import Decimal
 
 import pytest
-from sqlalchemy import func, select
+from sqlalchemy import func, select, update
 from sqlalchemy.exc import IntegrityError
 
 from app.models.payment import PaymentAttempt, PaymentStatus
@@ -104,3 +104,68 @@ async def test_pending_attempt_returns_none_when_the_reservation_has_none(
     await repository.add(_attempt(other.id, "ref-2"))
 
     assert await repository.pending_attempt(reservation.id) is None
+
+
+async def test_lock_by_reference_reads_the_attempt_it_names(db_session, reservation):
+    """Happy path: the attempt with that reference, and no other."""
+    repository = PaymentRepository(db_session)
+    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
+    second = await repository.add(_attempt(reservation.id, "ref-2"))
+    await db_session.commit()
+
+    assert await repository.lock_by_reference("ref-2") is second
+
+
+async def test_lock_by_reference_returns_none_for_an_unknown_reference(db_session, reservation):
+    """Unhappy path: no attempt has the reference, also when another one exists."""
+    repository = PaymentRepository(db_session)
+    await repository.add(_attempt(reservation.id, "ref-1"))
+
+    assert await repository.lock_by_reference("ref-unknown") is None
+
+
+async def test_lock_by_reference_reads_the_row_for_update_on_postgresql(
+    db_session, reservation, sent_to_postgresql
+):
+    """Edge case: two notices of the same attempt are serialized by this lock on PostgreSQL."""
+    await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
+    sent_to_postgresql.clear()
+
+    await PaymentRepository(db_session).lock_by_reference("ref-1")
+
+    [read] = sent_to_postgresql
+    assert read.startswith("SELECT payment_attempts.id")
+    assert read.endswith("FOR UPDATE")
+
+
+async def test_pending_attempt_reads_without_a_lock_on_postgresql(
+    db_session, reservation, sent_to_postgresql
+):
+    """Edge case: starting a payment locks only the reservation; locking the attempt after it
+    would invert the order a notice keeps (attempt, then reservation) (ADR-0034)."""
+    await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
+    sent_to_postgresql.clear()
+
+    await PaymentRepository(db_session).pending_attempt(reservation.id)
+
+    [read] = sent_to_postgresql
+    assert read.startswith("SELECT payment_attempts.id")
+    assert "FOR UPDATE" not in read
+
+
+async def test_lock_by_reference_replaces_a_stale_copy_the_session_holds(db_session, reservation):
+    """Edge case: another notice settled the attempt; the copy in the session still says pending."""
+    held = await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
+    await db_session.commit()
+    await db_session.execute(
+        update(PaymentAttempt)
+        .where(PaymentAttempt.id == held.id)
+        .values(status=PaymentStatus.declined),
+        execution_options={"synchronize_session": False},
+    )
+    assert held.status is PaymentStatus.pending
+
+    locked = await PaymentRepository(db_session).lock_by_reference("ref-1")
+
+    assert locked is held
+    assert held.status is PaymentStatus.declined
diff --git a/tests/test_reservation_repository.py b/tests/test_reservation_repository.py
index 8dc6c94..b2643d6 100644
--- a/tests/test_reservation_repository.py
+++ b/tests/test_reservation_repository.py
@@ -4,16 +4,12 @@ Rows are seeded through the ORM, bypassing every rule. The clock is a parameter
 Dec 2026, noon in Bogotá. What a rollback leaves shows what the repository did not commit.
 """
 
-from collections.abc import Iterator
 from datetime import UTC, date, datetime, timedelta
 from decimal import Decimal
 
 import pytest
-from sqlalchemy import event, select, update
-from sqlalchemy.dialects import postgresql
+from sqlalchemy import select, update
 from sqlalchemy.exc import IntegrityError
-from sqlalchemy.orm import ORMExecuteState
-from sqlalchemy.sql import ClauseElement
 
 from app.models.reservation import Reservation, ReservationStatus
 from app.models.service import AvailabilityMode, TouristService
@@ -281,25 +277,6 @@ async def test_live_from_returns_the_live_ones_of_the_package_by_date_with_their
     ]
 
 
-@pytest.fixture
-def sent_to_postgresql(db_session) -> Iterator[list[str]]:
-    """Records each ORM statement of the test's session, compiled as PostgreSQL would get it.
-
-    SQLite drops FOR UPDATE, so the text the suite runs cannot show the lock; the statement
-    compiled for PostgreSQL does.
-    """
-    statements: list[str] = []
-
-    def record(state: ORMExecuteState) -> None:
-        statement = state.statement
-        assert isinstance(statement, ClauseElement)
-        statements.append(str(statement.compile(dialect=postgresql.dialect())))
-
-    event.listen(db_session.sync_session, "do_orm_execute", record)
-    yield statements
-    event.remove(db_session.sync_session, "do_orm_execute", record)
-
-
 @pytest.mark.parametrize(
     ("status", "expires_at", "live"),
     [
@@ -383,3 +360,54 @@ async def test_lock_replaces_a_stale_copy_the_session_holds(db_session, persist_
     assert locked is not None
     assert locked.reservation is held
     assert held.status is EXPIRED
+
+
+async def test_confirm_marks_a_payable_pending_confirmed_without_committing(
+    db_session, persist_user
+):
+    """Happy path: the column says confirmed; a rollback leaves the reservation pending."""
+    user = await persist_user()
+    package = await _package(db_session)
+    [reservation_id] = await _seed(db_session, _reservation(package.id, user.id))
+    repository = ReservationRepository(db_session)
+
+    await repository.confirm(reservation_id)
+    assert await _states(db_session) == {reservation_id: CONFIRMED}
+    await db_session.rollback()
+
+    assert await _states(db_session) == {reservation_id: PENDING}
+
+
+async def test_confirm_revives_an_expired_reservation_whose_date_is_free(db_session, persist_user):
+    """Edge case (B1): no live reservation holds the date, so the expired one takes it back."""
+    user, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    expired, freed = await _seed(
+        db_session,
+        _reservation(package.id, user.id, status=EXPIRED, expires_at=NOW),
+        _reservation(package.id, other.id, status=CANCELLED),
+    )
+
+    await ReservationRepository(db_session).confirm(expired)
+    await db_session.commit()
+
+    assert await _states(db_session) == {expired: CONFIRMED, freed: CANCELLED}
+
+
+async def test_confirm_lets_the_index_refuse_an_expired_whose_date_was_taken(
+    db_session, persist_user
+):
+    """Unhappy path (B1): another live reservation took the date; the error comes at once."""
+    user, other = await persist_user(), await persist_user()
+    package = await _package(db_session)
+    expired, taker = await _seed(
+        db_session,
+        _reservation(package.id, user.id, status=EXPIRED, expires_at=NOW),
+        _reservation(package.id, other.id),
+    )
+
+    with pytest.raises(IntegrityError):
+        await ReservationRepository(db_session).confirm(expired)
+    await db_session.rollback()
+
+    assert await _states(db_session) == {expired: EXPIRED, taker: PENDING}
```

### Anexo J — fase J (aplicar el aviso)

```diff
diff --git a/app/services/payment_service.py b/app/services/payment_service.py
index bd2fd1f..461a12d 100644
--- a/app/services/payment_service.py
+++ b/app/services/payment_service.py
@@ -1,21 +1,24 @@
 """Payments of reservations: a tourist starts one, and the gateway settles it (BE-16, ADR-0034)."""
 
+from collections.abc import Mapping
 from datetime import date, datetime
 from typing import NamedTuple
 from uuid import uuid4
 
+from sqlalchemy.exc import IntegrityError
+
 from app.core.exceptions import NotFoundError, ReservationNotPayableError
 from app.models.audit import AuditAction
 from app.models.payment import PaymentAttempt, PaymentStatus
-from app.models.reservation import ReservationStatus
+from app.models.reservation import Reservation, ReservationStatus
 from app.models.service import TouristService
 from app.models.user import User
 from app.repositories.payment_repository import PaymentRepository
 from app.repositories.reservation_repository import ReservationRepository
 from app.repositories.unit_of_work import UnitOfWork
 from app.services import availability_rules
-from app.services.audit_service import AuditService, audit_value
-from app.services.payment_gateway import Checkout, PaymentGateway, PaymentRequest
+from app.services.audit_service import SYSTEM_ACTOR, AuditService, audit_value, changed_fields
+from app.services.payment_gateway import Checkout, PaymentEvent, PaymentGateway, PaymentRequest
 
 # The columns the CREATE row of an attempt records: the attempt as stored (ADR-0021, point 6).
 _STARTED_COLUMNS = ("reservation_id", "reference", "status", "amount")
@@ -56,6 +59,34 @@ def _still_offered(package: TouristService, day: date) -> bool:
     )
 
 
+def _may_confirm(
+    reservation: Reservation, live: bool, attempt: PaymentAttempt, event: PaymentEvent, today: date
+) -> bool:
+    """Tells whether an approved payment may confirm its reservation (B1 to B3 of BE-16).
+
+    It may when the gateway charged the attempt's amount, the reservation is neither paid nor
+    cancelled, and its package still offers its date. One whose window ended may be confirmed
+    too (B1), but not if its day has come: an exception declared for want of notice
+    (ADR-0034). Whether its date is free, the index decides.
+
+    Args:
+        reservation: The reservation, locked, with its package and windows loaded.
+        live: Whether it is live now (ADR-0028, point 7).
+        attempt: The approved attempt.
+        event: The gateway's notice of the approval.
+        today: Today's date in Colombia.
+
+    Returns:
+        True if the reservation may be confirmed; False if the payment waits to be refunded.
+    """
+    return (
+        event.amount == attempt.amount
+        and reservation.status in (ReservationStatus.pending, ReservationStatus.expired)
+        and _still_offered(reservation.service, reservation.reservation_date)
+        and (live or reservation.reservation_date > today)
+    )
+
+
 class PaymentService:
     """Business rules of payments. It ends its own transaction (ADR-0030)."""
 
@@ -154,3 +185,90 @@ class PaymentService:
         return self.gateway.start_payment(
             PaymentRequest(attempt.reference, attempt.amount, expires_at)
         )
+
+    async def handle_event(self, headers: Mapping[str, str], body: bytes) -> None:
+        """Applies a gateway's notice about an attempt; a notice that arrives twice counts once.
+
+        The gateway reads the notice first: one it did not sign, or cannot read, raises before
+        anything is read or written. A notice whose transaction has not ended, of an attempt
+        nobody started, or of an attempt that already has its result, changes nothing. When
+        the index of live dates refuses a confirmation, everything is undone and the notice is
+        applied again, as a payment that waits to be refunded (ADR-0034).
+
+        Args:
+            headers: The headers of the request that brought the notice.
+            body: Its body, exactly as it arrived.
+
+        Raises:
+            InvalidPaymentEventError: If the gateway did not sign the notice, or cannot read it.
+        """
+        event = self.gateway.interpret_event(headers, body)
+        now = availability_rules.utc_now()
+        if not await self._settle(event, now, may_confirm=True):
+            await self.unit_of_work.rollback()
+            await self._settle(event, now, may_confirm=False)
+
+    async def _settle(self, event: PaymentEvent, now: datetime, *, may_confirm: bool) -> bool:
+        """Records an ended transaction in its attempt and, if approved, decides the reservation.
+
+        In one transaction (ADR-0030): the attempt's row is locked; it takes the result, the
+        gateway's transaction, the means of payment and the instant. An approved payment then
+        locks the reservation's row and confirms it if _may_confirm allows it; otherwise the
+        attempt waits to be refunded, and the reservation does not change. Each change leaves
+        an UPDATE audit row by SYSTEM_ACTOR, with what changed (ADR-0021, ADR-0028 point 9).
+
+        Args:
+            event: The gateway's notice, already checked.
+            now: The current instant, in UTC.
+            may_confirm: False on the second try, after the index refused the confirmation.
+
+        Returns:
+            False if the index of live dates refused the confirmation, with nothing committed:
+            the caller rolls back and tries again without confirming. True otherwise.
+        """
+        if event.status is PaymentStatus.pending:
+            return True
+        attempt = await self.payment_repo.lock_by_reference(event.reference)
+        if attempt is None or attempt.status is not PaymentStatus.pending:
+            return True
+        refund_due = False
+        if event.status is PaymentStatus.approved:
+            locked = await self.reservation_repo.lock(attempt.reservation_id, now)
+            # The foreign key keeps the reservation of every attempt (ON DELETE RESTRICT).
+            assert locked is not None
+            reservation, today = locked.reservation, availability_rules.colombia_today()
+            if may_confirm and _may_confirm(reservation, locked.live, attempt, event, today):
+                old_status = reservation.status
+                try:
+                    await self.reservation_repo.confirm(reservation.id)
+                except IntegrityError:
+                    return False
+                self.audit_service.stage_transaction(
+                    entity_name="Reservation",
+                    entity_id=str(reservation.id),
+                    action=AuditAction.UPDATE,
+                    performed_by=SYSTEM_ACTOR,
+                    changes={"status": {"old": audit_value(old_status), "new": "confirmed"}},
+                )
+            else:
+                refund_due = True
+        settled = {
+            "status": event.status,
+            "gateway_transaction_id": event.transaction_id,
+            "payment_method": event.payment_method,
+            "settled_at": now,
+            "refund_due": refund_due,
+        }
+        # Compared before writing: an UPDATE records only what changed (ADR-0021).
+        changes = changed_fields(attempt, settled)
+        for field in changes:
+            setattr(attempt, field, settled[field])
+        self.audit_service.stage_transaction(
+            entity_name="PaymentAttempt",
+            entity_id=str(attempt.id),
+            action=AuditAction.UPDATE,
+            performed_by=SYSTEM_ACTOR,
+            changes=changes,
+        )
+        await self.unit_of_work.commit()
+        return True
diff --git a/tests/test_payment_settlement.py b/tests/test_payment_settlement.py
new file mode 100644
index 0000000..6e0d3ca
--- /dev/null
+++ b/tests/test_payment_settlement.py
@@ -0,0 +1,513 @@
+"""Tests of PaymentService.handle_event on the suite's database (BE-16, ADR-0034).
+
+A tourist starts an attempt at noon in Bogotá, 15 Dec 2026, with the window ending at 12:20;
+the gateway's notice arrives at NOW or, for B1, at LATER, after the window. The fake gateway
+signs each notice as the real fake does; nothing is mocked. Two notices at the same instant are
+PostgreSQL's to test (David's steps); here they arrive one after the other.
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
+
+import pytest
+from sqlalchemy import inspect, select, text
+from sqlalchemy.exc import OperationalError
+
+from app.adapters.fake_payment_gateway import FakePaymentGateway
+from app.core.exceptions import InvalidPaymentEventError
+from app.models.audit import AuditAction, AuditLog
+from app.models.payment import PaymentAttempt, PaymentStatus
+from app.models.reservation import (
+    Reservation,
+    ReservationGroup,
+    ReservationStatus,
+    ReservationStatusFilter,
+)
+from app.models.service import AvailabilityMode, TouristService
+from app.models.user import User
+from app.repositories.audit_repository import AuditRepository
+from app.repositories.payment_repository import PaymentRepository
+from app.repositories.reservation_repository import ReservationRepository
+from app.repositories.unit_of_work import UnitOfWork
+from app.services import availability_rules
+from app.services.audit_service import AuditService
+from app.services.payment_gateway import PaymentEvent
+from app.services.payment_service import PaymentService
+from app.services.reservation_expiry import expire_overdue_reservations
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+WINDOW_ENDS = NOW + timedelta(minutes=20)
+LATER = NOW + timedelta(minutes=50)  # B1: the notice arrives after the window
+DAY = date(2027, 1, 20)
+SECRET = "settlement-test-events-secret"
+PENDING, CONFIRMED = ReservationStatus.pending, ReservationStatus.confirmed
+EXPIRED = ReservationStatus.expired
+
+
+class Clock:
+    """The rules' clock, which a test moves forward."""
+
+    def __init__(self) -> None:
+        self.now = NOW
+
+    def __call__(self) -> datetime:
+        return self.now
+
+
+@pytest.fixture(autouse=True)
+def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
+    """Fixes the rules' clock at NOW; a test moves it with clock.now = LATER."""
+    fixed = Clock()
+    monkeypatch.setattr(availability_rules, "utc_now", fixed)
+    return fixed
+
+
+@pytest.fixture
+def gateway() -> FakePaymentGateway:
+    return FakePaymentGateway(SECRET)
+
+
+@pytest.fixture
+def payment_service(db_session, gateway) -> PaymentService:
+    """The payment service over the test's own session, as get_payment_service builds it."""
+    return PaymentService(
+        PaymentRepository(db_session),
+        ReservationRepository(db_session),
+        AuditService(AuditRepository(db_session)),
+        UnitOfWork(db_session),
+        gateway,
+    )
+
+
+@pytest.fixture
+async def booked(
+    persist_package, persist_user, persist_reservation
+) -> tuple[TouristService, User, Reservation]:
+    """A package in always, a tourist and their pending reservation, within its window."""
+    package = await persist_package()
+    tourist = await persist_user()
+    reservation = await persist_reservation(package, tourist, day=DAY, expires_at=WINDOW_ENDS)
+    return package, tourist, reservation
+
+
+async def _start(payment_service: PaymentService, reservation: Reservation, tourist: User):
+    """Starts an attempt to pay the reservation, at the clock's time, and returns it."""
+    return (await payment_service.start_payment(reservation.id, tourist)).attempt
+
+
+async def _notify(
+    payment_service: PaymentService,
+    gateway: FakePaymentGateway,
+    attempt: PaymentAttempt,
+    status: PaymentStatus = PaymentStatus.approved,
+    *,
+    transaction_id: str = "fake-1",
+    amount: Decimal = Decimal("50000.00"),
+) -> None:
+    """Sends the gateway's signed notice about an attempt to the service, as the webhook does."""
+    event = PaymentEvent(attempt.reference, transaction_id, status, amount, "CARD")
+    await payment_service.handle_event(*gateway.notice(event))
+
+
+async def _state[Row: (Reservation, PaymentAttempt)](db_session, row: Row) -> Row:
+    """Re-reads a row as stored, by its key, even after a rollback expired the copy held here."""
+    key = inspect(row).identity
+    assert key is not None
+    stored: Row | None = await db_session.get(type(row), key, populate_existing=True)
+    assert stored is not None
+    return stored
+
+
+async def _audit(db_session) -> list[tuple[str, AuditAction, str, dict | None]]:
+    """Every audit row after the attempts' CREATE rows: entity, action, author and changes."""
+    rows = await db_session.execute(
+        select(AuditLog).where(AuditLog.action != AuditAction.CREATE).order_by(AuditLog.id)
+    )
+    return [(log.entity_name, log.action, log.performed_by, log.changes) for log in rows.scalars()]
+
+
+async def _expire_all(db_session) -> None:
+    """Marks every pending reservation expired, by SQL, as the sweep would after the window."""
+    await db_session.execute(text("UPDATE reservations SET status = 'expired'"))
+    await db_session.commit()
+
+
+async def test_an_approved_notice_confirms_a_payable_reservation(
+    db_session, payment_service, gateway, booked
+):
+    """Happy path (A3): pending, approved → confirmed; both changes audited by system."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+
+    await _notify(payment_service, gateway, attempt)
+
+    stored = await _state(db_session, attempt)
+    assert (
+        stored.status,
+        stored.gateway_transaction_id,
+        stored.payment_method,
+        stored.refund_due,
+    ) == (PaymentStatus.approved, "fake-1", "CARD", False)
+    assert stored.settled_at is not None
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+    [confirmation, settlement] = await _audit(db_session)
+    assert confirmation == (
+        "Reservation",
+        AuditAction.UPDATE,
+        "system",
+        {"status": {"old": "pending", "new": "confirmed"}},
+    )
+    assert settlement[:3] == ("PaymentAttempt", AuditAction.UPDATE, "system")
+    assert settlement[3] is not None
+    assert set(settlement[3]) == {
+        "status",
+        "gateway_transaction_id",
+        "payment_method",
+        "settled_at",
+    }
+    assert settlement[3]["status"] == {"old": "pending", "new": "approved"}
+
+
+async def test_the_same_notice_twice_counts_once(db_session, payment_service, gateway, booked):
+    """Unhappy path guarded: a repeated notice changes nothing and leaves no second audit row."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt)
+    before = await _audit(db_session)
+
+    await _notify(payment_service, gateway, attempt)
+
+    assert await _audit(db_session) == before
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+async def test_a_refused_attempt_keeps_the_reservation_and_the_next_one_pays_it(
+    db_session, payment_service, gateway, booked
+):
+    """Happy path (A6, B5): declined at first, approved after; both attempts stay, with results."""
+    _, tourist, reservation = booked
+    refused = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, refused, PaymentStatus.declined)
+    assert (await _state(db_session, reservation)).status is PENDING
+
+    paid = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, paid, transaction_id="fake-2")
+
+    rows = await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))
+    assert [(row.status, row.gateway_transaction_id) for row in rows.scalars()] == [
+        (PaymentStatus.declined, "fake-1"),
+        (PaymentStatus.approved, "fake-2"),
+    ]
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+@pytest.mark.parametrize("status", [PaymentStatus.voided, PaymentStatus.error])
+async def test_any_other_end_is_kept_and_leaves_the_reservation_pending(
+    db_session, payment_service, gateway, booked, status
+):
+    """Edge case (B5): voided and error are results too; only the attempt changes."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+
+    await _notify(payment_service, gateway, attempt, status)
+
+    assert (await _state(db_session, attempt)).status is status
+    assert (await _state(db_session, reservation)).status is PENDING
+    [(entity, *_)] = await _audit(db_session)
+    assert entity == "PaymentAttempt"
+
+
+async def test_a_notice_of_a_transaction_that_has_not_ended_changes_nothing(
+    db_session, payment_service, gateway, booked
+):
+    """Edge case: a pending notice is no result; the attempt keeps waiting for one."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+
+    await _notify(payment_service, gateway, attempt, PaymentStatus.pending)
+
+    stored = await _state(db_session, attempt)
+    assert (stored.status, stored.gateway_transaction_id) == (PaymentStatus.pending, None)
+    assert await _audit(db_session) == []
+
+
+async def test_a_notice_of_an_attempt_nobody_started_changes_nothing(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path: the reference names no attempt; nothing is written."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    stranger = PaymentAttempt(reference="f" * 32, amount=Decimal("50000.00"))
+
+    await _notify(payment_service, gateway, stranger)
+
+    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
+    assert (await _state(db_session, reservation)).status is PENDING
+    assert await _audit(db_session) == []
+
+
+async def test_a_notice_the_gateway_did_not_sign_is_refused_before_reading(
+    db_session, payment_service, booked
+):
+    """Unhappy path: signed with another secret, it raises, and nothing is written."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    impostor = FakePaymentGateway("not-the-secret")
+
+    with pytest.raises(InvalidPaymentEventError):
+        await _notify(payment_service, impostor, attempt)
+
+    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
+    assert (await _state(db_session, reservation)).status is PENDING
+
+
+@pytest.mark.parametrize("swept", [True, False], ids=["marked-expired", "still-says-pending"])
+async def test_a_late_approval_revives_an_expired_reservation_whose_date_is_free(
+    db_session, payment_service, gateway, booked, clock, swept
+):
+    """Happy path (B1): the window ended, no one took the date; the reservation is confirmed."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    clock.now = LATER
+    if swept:
+        await _expire_all(db_session)
+
+    await _notify(payment_service, gateway, attempt)
+
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+    assert (await _state(db_session, attempt)).refund_due is False
+    old = "expired" if swept else "pending"
+    assert (await _audit(db_session))[0][3] == {"status": {"old": old, "new": "confirmed"}}
+
+
+async def test_a_late_approval_whose_date_was_taken_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked, clock, persist_user, persist_reservation
+):
+    """Unhappy path (B1): another live reservation holds the date; the index refuses, and the
+    attempt is kept approved and marked refund_due; neither reservation changes."""
+    package, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    clock.now = LATER
+    await _expire_all(db_session)
+    other = await persist_user()
+    taker = await persist_reservation(
+        package, other, day=DAY, expires_at=LATER + timedelta(minutes=5)
+    )
+
+    await _notify(payment_service, gateway, attempt)
+
+    stored = await _state(db_session, attempt)
+    assert (stored.status, stored.refund_due) == (PaymentStatus.approved, True)
+    assert (await _state(db_session, reservation)).status is EXPIRED
+    assert (await _state(db_session, taker)).status is PENDING
+    [(entity, action, author, changes)] = await _audit(db_session)
+    assert (entity, action, author) == ("PaymentAttempt", AuditAction.UPDATE, "system")
+    assert changes is not None
+    assert changes["refund_due"] == {"old": False, "new": True}
+
+
+@pytest.mark.parametrize(
+    ("package_change", "late"),
+    [
+        ({"is_available": False}, False),
+        ({"deleted_at": NOW}, False),
+        ({"availability_mode": AvailabilityMode.date_ranges}, False),
+        ({"is_available": False}, True),
+        ({"deleted_at": NOW}, True),
+    ],
+    ids=[
+        "inactive",
+        "in-the-recycle-bin",
+        "date-left-its-window",
+        "late-and-inactive",
+        "late-and-in-the-bin",
+    ],
+)
+async def test_an_approval_of_a_reservation_that_could_no_longer_be_paid_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked, clock, package_change, late
+):
+    """Unhappy path (B2, B3): the package was withdrawn after the payment started; also late,
+    with the date free (C6): an expired reservation is confirmed only if its package still
+    offers its date."""
+    package, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    for field, value in package_change.items():
+        setattr(package, field, value)
+    await db_session.commit()
+    if late:
+        clock.now = LATER
+        await _expire_all(db_session)
+
+    await _notify(payment_service, gateway, attempt)
+
+    stored = await _state(db_session, attempt)
+    assert (stored.status, stored.refund_due) == (PaymentStatus.approved, True)
+    assert (await _state(db_session, reservation)).status is (EXPIRED if late else PENDING)
+    assert [entity for entity, *_ in await _audit(db_session)] == ["PaymentAttempt"]
+
+
+async def test_a_second_approval_of_a_paid_reservation_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path (C6): a net. With one open attempt per reservation, a second approval has no
+    normal path; one stored by hand and approved after the first is refunded, not kept."""
+    _, tourist, reservation = booked
+    first = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, first)
+    second = await PaymentRepository(db_session).add(
+        PaymentAttempt(
+            reservation_id=reservation.id,
+            reference="e" * 32,
+            status=PaymentStatus.pending,
+            amount=Decimal("50000.00"),
+        )
+    )
+    await db_session.commit()
+
+    await _notify(payment_service, gateway, second, transaction_id="fake-2")
+
+    assert (await _state(db_session, second)).refund_due is True
+    assert (await _state(db_session, first)).refund_due is False
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+async def test_an_approval_of_another_amount_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path (C6): the gateway charged what the attempt did not ask for."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+
+    await _notify(payment_service, gateway, attempt, amount=Decimal("49999.00"))
+
+    assert (await _state(db_session, attempt)).refund_due is True
+    assert (await _state(db_session, reservation)).status is PENDING
+
+
+@pytest.mark.parametrize(
+    ("day", "revived"),
+    [(date(2026, 12, 15), False), (date(2026, 12, 16), True)],
+    ids=["its-day-is-today", "its-day-is-tomorrow"],
+)
+async def test_a_late_approval_revives_only_a_reservation_whose_day_is_ahead(
+    db_session,
+    payment_service,
+    gateway,
+    clock,
+    persist_package,
+    persist_user,
+    persist_reservation,
+    day,
+    revived,
+):
+    """Edge case (C6): a late approval does not revive a reservation for today or earlier, the
+    exception declared for want of notice."""
+    package, tourist = await persist_package(), await persist_user()
+    reservation = await persist_reservation(package, tourist, day=day, expires_at=WINDOW_ENDS)
+    attempt = await _start(payment_service, reservation, tourist)
+    clock.now = LATER
+    await _expire_all(db_session)
+
+    await _notify(payment_service, gateway, attempt)
+
+    assert (await _state(db_session, reservation)).status is (CONFIRMED if revived else EXPIRED)
+    assert (await _state(db_session, attempt)).refund_due is not revived
+
+
+async def test_the_sweep_first_then_the_approval_revives_the_reservation(
+    db_session, payment_service, gateway, booked, clock
+):
+    """Edge case (C4): the scheduled task expires it before the notice; B1 confirms it."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    clock.now = LATER
+    db_session.expunge_all()  # the task runs in a session of its own
+    await expire_overdue_reservations(
+        ReservationRepository(db_session),
+        AuditService(AuditRepository(db_session)),
+        UnitOfWork(db_session),
+    )
+
+    await _notify(payment_service, gateway, attempt)
+
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+    assert [changes for _, _, _, changes in await _audit(db_session)][:2] == [
+        {"status": {"old": "pending", "new": "expired"}},
+        {"status": {"old": "expired", "new": "confirmed"}},
+    ]
+
+
+async def test_the_approval_first_then_the_sweep_leaves_the_reservation_paid(
+    db_session, payment_service, gateway, booked, clock
+):
+    """Edge case (C4): the notice confirms it in its window; the task finds nothing to expire."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt)
+    clock.now = LATER
+    db_session.expunge_all()  # the task runs in a session of its own
+
+    expired = await expire_overdue_reservations(
+        ReservationRepository(db_session),
+        AuditService(AuditRepository(db_session)),
+        UnitOfWork(db_session),
+    )
+
+    assert expired == 0
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+async def test_nothing_is_stored_when_the_audit_row_cannot_be(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path (ADR-0030): without the audit table, neither the result nor the confirmation
+    stays."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await db_session.execute(text("DROP TABLE audit_logs"))
+    await db_session.commit()
+
+    with pytest.raises(OperationalError):
+        await _notify(payment_service, gateway, attempt)
+    await db_session.rollback()
+
+    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
+    assert (await _state(db_session, reservation)).status is PENDING
+
+
+async def test_every_reader_sees_a_revived_reservation_as_paid(
+    db_session, payment_service, gateway, booked, clock, reservation_service
+):
+    """Edge case (C5): once revived, it is confirmed for the four queries of ADR-0031, holds its
+    date in the calendar, and no longer counts towards the wait for unpaid reservations."""
+    package, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    clock.now = LATER
+    await _expire_all(db_session)
+    await _notify(payment_service, gateway, attempt)
+
+    upcoming = await reservation_service.own_reservations(
+        tourist, ReservationGroup.upcoming, limit=20, offset=0
+    )
+    expired = await reservation_service.matching_reservations(
+        cedula=None,
+        service_id=None,
+        status=ReservationStatusFilter.expired,
+        date_from=None,
+        date_to=None,
+        created_from=None,
+        created_to=None,
+        limit=20,
+        offset=0,
+    )
+    counts = await reservation_service.counts_by_status(None, None)
+    open_days = await reservation_service.available_days(package.id, DAY, DAY)
+    unpaid = await ReservationRepository(db_session).count_expired_unpaid(
+        tourist.id, LATER - timedelta(hours=24), LATER
+    )
+
+    assert [(row.reservation.id, row.status) for row in upcoming] == [(reservation.id, CONFIRMED)]
+    assert expired == []
+    assert counts._asdict() == {"pending": 0, "confirmed": 1, "cancelled": 0, "expired": 0}
+    assert open_days == []
+    assert unpaid == 0
```

### Anexo K — fase K (el webhook)

```diff
diff --git a/app/api/routers/payment.py b/app/api/routers/payment.py
new file mode 100644
index 0000000..55d8f37
--- /dev/null
+++ b/app/api/routers/payment.py
@@ -0,0 +1,36 @@
+"""Payment routes: the gateway notifies the result of an attempt (BE-16, ADR-0034)."""
+
+from fastapi import APIRouter, Depends, Request
+
+from app.api.dependencies import get_payment_service
+from app.schemas.message import MessageResponse
+from app.services.payment_service import PaymentService
+
+router = APIRouter()
+
+EVENT_RECEIVED = "Evento recibido."
+"""What the webhook answers every event the gateway signed: the gateway does not read it."""
+
+
+@router.post("/eventos", response_model=MessageResponse)
+async def receive_payment_event(
+    request: Request,
+    payment_service: PaymentService = Depends(get_payment_service),
+) -> MessageResponse:
+    """Public endpoint: the payment gateway notifies the result of an attempt (webhook).
+
+    No token: the gateway signs each event, and its adapter checks the signature over the body
+    exactly as it arrived, so the route reads the raw body and not a schema. Every event the
+    gateway signed answers 200, also one it sends again, one of an attempt nobody started and
+    one that has not ended, because the gateway sends again whatever does not get a 200
+    (ADR-0034). One it did not sign, or that cannot be read, answers 400 and changes nothing.
+
+    Args:
+        request (Request): The gateway's request; its headers and its body.
+        payment_service (PaymentService): Injected business-logic service.
+
+    Returns:
+        MessageResponse: success and a fixed message.
+    """
+    await payment_service.handle_event(request.headers, await request.body())
+    return MessageResponse(success=True, message=EVENT_RECEIVED)
diff --git a/app/main.py b/app/main.py
index 1e6b8b6..4205713 100644
--- a/app/main.py
+++ b/app/main.py
@@ -4,7 +4,7 @@ from fastapi.middleware.cors import CORSMiddleware
 from fastapi.responses import JSONResponse
 from sqlalchemy.exc import IntegrityError
 
-from app.api.routers import audit, reservation, service, user
+from app.api.routers import audit, payment, reservation, service, user
 from app.core.config import get_settings
 from app.core.exceptions import (
     AccountNotActiveError,
@@ -227,6 +227,7 @@ app.include_router(user.router, prefix="/usuarios", tags=["Usuarios"])
 app.include_router(service.router, prefix="/servicios", tags=["Servicios Turísticos"])
 app.include_router(audit.router, prefix="/auditoria", tags=["Auditoría"])
 app.include_router(reservation.router, prefix="/reservas", tags=["Reservas"])
+app.include_router(payment.router, prefix="/pagos", tags=["Pagos"])
 
 
 @app.get("/", tags=["Health Check"])
diff --git a/tests/test_payment_webhook_route.py b/tests/test_payment_webhook_route.py
new file mode 100644
index 0000000..568b9e6
--- /dev/null
+++ b/tests/test_payment_webhook_route.py
@@ -0,0 +1,225 @@
+"""Integration tests of POST /pagos/eventos, the payment webhook (BE-16; ADR-0029, ADR-0034).
+
+The gateway is the fake one, with the suite's events secret: the test signs each notice as the
+gateway would and sends it as the gateway does, with no token. The clock is fixed at 15 Dec
+2026, noon in Bogotá. Who may call is the inventory's to test (tests/test_route_guards.py).
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
+
+import pytest
+from sqlalchemy import select
+
+from app.adapters.fake_payment_gateway import CHECKSUM_HEADER, FakePaymentGateway
+from app.core.config import get_settings
+from app.models.audit import AuditAction, AuditLog
+from app.models.payment import PaymentAttempt, PaymentStatus
+from app.services import availability_rules
+from app.services.payment_gateway import PaymentEvent
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+DAY = date(2027, 1, 20)
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the reservation and payment services read."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+@pytest.fixture
+def gateway() -> FakePaymentGateway:
+    """The fake gateway with the secret the app checks, from the suite's settings."""
+    return FakePaymentGateway(get_settings().payment_events_secret)
+
+
+def _notice(
+    gateway: FakePaymentGateway,
+    reference: str,
+    status: PaymentStatus = PaymentStatus.approved,
+) -> tuple[dict[str, str], bytes]:
+    """The gateway's signed notice about an attempt of 50 000 pesos, paid by card."""
+    return gateway.notice(PaymentEvent(reference, "fake-1", status, Decimal("50000.00"), "CARD"))
+
+
+async def _paying(client, persist_package, persist_user, make_auth_headers):
+    """A tourist books a package and starts paying it, through the API; returns what is needed."""
+    tourist = await persist_user()
+    package = await persist_package()
+    headers = make_auth_headers(tourist)
+    booked = await client.post(
+        "/reservas/",
+        json={"service_id": package.id, "reservation_date": DAY.isoformat()},
+        headers=headers,
+    )
+    started = await client.post(f"/reservas/{booked.json()['id']}/pagos", headers=headers)
+    return headers, booked.json()["id"], started.json()["reference"]
+
+
+async def _audit_updates(db_session) -> list[tuple[str, str]]:
+    """The UPDATE audit rows, as (entity, author), in order."""
+    rows = await db_session.execute(
+        select(AuditLog).where(AuditLog.action == AuditAction.UPDATE).order_by(AuditLog.id)
+    )
+    return [(log.entity_name, log.performed_by) for log in rows.scalars()]
+
+
+async def test_a_fake_payment_confirms_the_reservation_end_to_end(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers
+):
+    """Happy path: book, start paying, the gateway notifies approval, the tourist sees it paid."""
+    headers, reservation_id, reference = await _paying(
+        client, persist_package, persist_user, make_auth_headers
+    )
+    notice_headers, body = _notice(gateway, reference)
+
+    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)
+
+    assert response.status_code == 200
+    answer = response.json()
+    assert set(answer) == {"success", "message"}
+    assert answer["success"] is True
+    mine = await client.get("/reservas/mias", headers=headers)
+    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]
+    assert await _audit_updates(db_session) == [
+        ("Reservation", "system"),
+        ("PaymentAttempt", "system"),
+    ]
+
+
+async def test_the_same_notice_twice_answers_200_and_counts_once(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers
+):
+    """Unhappy path guarded: the gateway sends again; 200 both times, one change."""
+    _, _, reference = await _paying(client, persist_package, persist_user, make_auth_headers)
+    notice_headers, body = _notice(gateway, reference)
+
+    first = await client.post("/pagos/eventos", content=body, headers=notice_headers)
+    second = await client.post("/pagos/eventos", content=body, headers=notice_headers)
+
+    assert (first.status_code, second.status_code) == (200, 200)
+    assert first.json() == second.json()
+    assert len(await _audit_updates(db_session)) == 2
+
+
+async def test_a_declined_notice_answers_200_and_leaves_the_reservation_pending(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers
+):
+    """Edge case (B5): the bank refused; the attempt says so and the reservation waits."""
+    headers, reservation_id, reference = await _paying(
+        client, persist_package, persist_user, make_auth_headers
+    )
+    notice_headers, body = _notice(gateway, reference, PaymentStatus.declined)
+
+    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)
+
+    assert response.status_code == 200
+    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
+    assert attempt.status is PaymentStatus.declined
+    mine = await client.get("/reservas/mias", headers=headers)
+    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "pending")]
+
+
+async def test_a_notice_of_an_attempt_nobody_started_answers_200_and_changes_nothing(
+    client, db_session, gateway
+):
+    """Edge case: signed by the gateway, but no attempt has the reference; no retry is wanted."""
+    notice_headers, body = _notice(gateway, "f" * 32)
+
+    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)
+
+    assert response.status_code == 200
+    assert (await db_session.execute(select(AuditLog))).scalars().all() == []
+
+
+@pytest.mark.parametrize(
+    "tamper",
+    ["another-secret", "no-checksum", "changed-body"],
+)
+async def test_a_notice_the_gateway_did_not_sign_answers_400_and_changes_nothing(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers, tamper
+):
+    """Unhappy path: an impostor's notice, one without a checksum, or one changed on the way."""
+    headers, reservation_id, reference = await _paying(
+        client, persist_package, persist_user, make_auth_headers
+    )
+    signer = FakePaymentGateway("another-secret") if tamper == "another-secret" else gateway
+    notice_headers, body = _notice(signer, reference, PaymentStatus.declined)
+    if tamper == "no-checksum":
+        notice_headers = {}
+    if tamper == "changed-body":
+        body = body.replace(b"DECLINED", b"APPROVED")
+
+    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)
+
+    assert response.status_code == 400
+    assert set(response.json()) == {"detail"}
+    assert isinstance(response.json()["detail"], str)
+    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
+    assert attempt.status is PaymentStatus.pending
+    mine = await client.get("/reservas/mias", headers=headers)
+    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "pending")]
+
+
+async def test_the_signature_covers_the_body_exactly_as_it_arrived(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers
+):
+    """Edge case: compact JSON ending in CRLF, as cmd's echo writes it; nothing re-serializes it."""
+    headers, reservation_id, reference = await _paying(
+        client, persist_package, persist_user, make_auth_headers
+    )
+    transaction = (
+        f'{{"id":"pg-1","reference":"{reference}","status":"APPROVED",'
+        '"amount_in_cents":5000000,"payment_method_type":"CARD"}'
+    )
+    body = f'{{"event":"transaction.updated","data":{{"transaction":{transaction}}}}}\r\n'.encode()
+
+    response = await client.post(
+        "/pagos/eventos", content=body, headers={CHECKSUM_HEADER: gateway.checksum(body)}
+    )
+
+    assert response.status_code == 200
+    mine = await client.get("/reservas/mias", headers=headers)
+    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]
+
+
+async def test_a_signed_body_that_is_not_an_event_answers_400(client, gateway):
+    """Unhappy path: the signature is right, but the body is no event the app knows."""
+    body = b'{"event": "transaction.updated"}'
+
+    response = await client.post(
+        "/pagos/eventos", content=body, headers={CHECKSUM_HEADER: gateway.checksum(body)}
+    )
+
+    assert response.status_code == 400
+    assert set(response.json()) == {"detail"}
+
+
+async def test_a_late_approval_with_the_date_taken_answers_200_and_waits_for_a_refund(
+    client, db_session, gateway, monkeypatch, persist_package, persist_user, make_auth_headers
+):
+    """Edge case (B1): the notice is accepted, as any the gateway signed; the refund is BE-71's."""
+    tourist, other = await persist_user(), await persist_user()
+    package = await persist_package()
+    booking = {"service_id": package.id, "reservation_date": DAY.isoformat()}
+    headers = make_auth_headers(tourist)
+    booked = await client.post("/reservas/", json=booking, headers=headers)
+    started = await client.post(f"/reservas/{booked.json()['id']}/pagos", headers=headers)
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW + timedelta(hours=1))
+    taken = await client.post("/reservas/", json=booking, headers=make_auth_headers(other))
+    notice_headers, body = _notice(gateway, started.json()["reference"])
+
+    response = await client.post("/pagos/eventos", content=body, headers=notice_headers)
+
+    assert (taken.status_code, response.status_code) == (201, 200)
+    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
+    assert (attempt.status, attempt.refund_due) == (PaymentStatus.approved, True)
+    expired = await client.get("/reservas/mias?group=expired", headers=headers)
+    assert [(row["id"], row["status"]) for row in expired.json()] == [
+        (booked.json()["id"], "expired")
+    ]
+    assert await _audit_updates(db_session) == [
+        ("Reservation", "system"),
+        ("PaymentAttempt", "system"),
+    ]
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index 479f010..901e9a1 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -103,6 +103,7 @@ PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
         ("POST", "/usuarios/login"),
         ("GET", "/servicios/"),
         ("GET", "/servicios/{service_id}/disponibilidad"),
+        ("POST", "/pagos/eventos"),
         ("GET", "/"),
         ("GET", "/openapi.json"),
         ("GET", "/docs"),
@@ -112,7 +113,8 @@ PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
 )
 
 # What each public route answers a request with no token and no body: validation's 422 where the
-# route needs a body or a query parameter, 200 everywhere else. A guard would answer 401 first.
+# route needs a body or a query parameter, the webhook's 400 for an event nobody signed, 200
+# everywhere else. A guard would answer 401 first.
 _ANONYMOUS_ON_PUBLIC_ROUTE: dict[tuple[str, str], int] = {
     ("POST", "/usuarios/registro"): 422,
     ("GET", "/usuarios/verificar-email"): 422,
@@ -120,6 +122,7 @@ _ANONYMOUS_ON_PUBLIC_ROUTE: dict[tuple[str, str], int] = {
     ("POST", "/usuarios/login"): 422,
     ("GET", "/servicios/"): 200,
     ("GET", "/servicios/{service_id}/disponibilidad"): 422,
+    ("POST", "/pagos/eventos"): 400,
     ("GET", "/"): 200,
     ("GET", "/openapi.json"): 200,
     ("GET", "/docs"): 200,
```

### Anexo L — fase L (las tres docstrings)

```diff
diff --git a/app/schemas/reservation.py b/app/schemas/reservation.py
index 7efd924..63ef2d6 100644
--- a/app/schemas/reservation.py
+++ b/app/schemas/reservation.py
@@ -222,8 +222,8 @@ class ReservationCountsResponse(BaseModel):
     """How many reservations have each real status (BE-18).
 
     The four are always there, zero included. A pending reservation whose payment window ended
-    counts as expired (ADR-0028, point 7); before payments exist none is confirmed by the
-    application (decision B2).
+    counts as expired (ADR-0028, point 7); a confirmed one was paid: an approved payment
+    confirmed it (ADR-0034).
 
     Attributes:
         pending: Pending, within their payment window.
diff --git a/app/services/reservation_service.py b/app/services/reservation_service.py
index 9d2166f..cd0a174 100644
--- a/app/services/reservation_service.py
+++ b/app/services/reservation_service.py
@@ -337,9 +337,10 @@ class ReservationService:
     ) -> ReservationCounts:
         """Counts the platform's reservations by real status, for an admin (BE-18).
 
-        Before payments exist none is paid: in practice it tells live unpaid ones from expired
-        ones (decision B2). A pending reservation whose payment window ended counts as expired.
-        The optional period is a range of days of creation in Colombia, as in the listing.
+        Confirmed are the paid ones: an approved payment confirmed them (ADR-0034). A pending
+        reservation whose payment window ended counts as expired, and one revived by a late
+        payment counts as confirmed. The optional period is a range of days of creation in
+        Colombia, as in the listing.
 
         Args:
             created_from: The first day of creation in Colombia, included.
diff --git a/tests/test_reservation_counts.py b/tests/test_reservation_counts.py
index c34d8fc..2ae95e3 100644
--- a/tests/test_reservation_counts.py
+++ b/tests/test_reservation_counts.py
@@ -1,8 +1,9 @@
 """Tests of the reservations counted by real status (BE-18; ADR-0028, point 7).
 
-The first part of the metrics, the one that needs no payment (decision B2): a pending
-reservation whose payment window ended counts as expired. The rules' clock is fixed at 15 Dec
-2026, noon in Bogotá; a day of creation is a day in Colombia, which starts at 05:00 UTC.
+The first part of the metrics (decision B2); the revenue is backlog BE-75. A pending
+reservation whose payment window ended counts as expired, and a confirmed one was paid
+(ADR-0034). The rules' clock is fixed at 15 Dec 2026, noon in Bogotá; a day of creation is a
+day in Colombia, which starts at 05:00 UTC.
 """
 
 from datetime import UTC, date, datetime, timedelta
```

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador: las 5337 líneas
> de arriba no se han tocado (commit `858ea8f`). **E1 no aprueba el plan:** recoge lo que David decidió sobre las doce
> propuestas y una decisión suya nueva. El planificador enmienda en sitio lo que E1 mueve y vuelve a medir (regla del
> retoque, README de sesiones); la aprobación va después, en su propia enmienda. E1 rige sobre el cuerpo del plan y
> sobre la adenda de la verificación donde difieran.

### E1 — Decisiones de David sobre P1 a P12, y un solo intento de pago abierto por reserva (18 dic 2026, de las 14:30 a las 15:17)

Sus frases literales, con su hora, están en `docs/bitacora/2026-12-18.md`. Lo que va entre corchetes es de la sesión
Mentor, no de David.

1. **P6, caso 1 — por devolver (14:30).** El aviso de aprobado de una reserva vencida, con la fecha libre, cuyo paquete
   se retiró o cuya fecha salió de la franja antes de que el aviso llegara, no la revive. Su razón: "por algo el admin
   habrá desactivado el paquete". **Y una corrección suya a cómo se dice:** no son dos reglas que se cruzan, sino dos
   escenarios distintos; en uno el paquete estuvo siempre activo y en el otro no. [Para ADR-0034: dilo como una sola
   regla (una reserva vencida se confirma solo si su paquete sigue ofreciendo su fecha y ninguna otra reserva viva la
   tiene) y no como "B3 manda y B1 es su única excepción"; y su alternativa 5 deja de decir "lectura de la sesión
   Mentor que el plan propone y David aprueba": lo decidió David, con esa razón.]
2. **P6, caso 2 — por devolver, como red (15:05).** "Si por alguna razón llegara un segundo aprobado, eso significa
   devolución porque para esa reserva ya hay un confirmed." Con el punto 5 de esta enmienda, el caso deja de tener
   un camino normal; la regla y su índice se quedan.
3. **P6, caso 3 — por devolver (15:05).** Un aviso de aprobado con un monto distinto del del intento no confirma.
4. **P6, caso 4 — por devolver, como excepción declarada (15:09).** Una reserva vencida cuyo día ya es hoy o ya pasó
   no revive. En sus palabras: "como excepción declarada a un caso donde, de no ser por la poca antelación, la reserva
   reviviría". [Para ADR-0034: que lo declare así, con ese nombre y esa razón, y no solo como una condición más de su
   punto 8.]
5. **Decisión nueva, contra la opción medida: una reserva tiene un solo intento de pago abierto (14:59).** Mientras
   un intento de una reserva no tenga resultado, iniciar otro pago de esa reserva **no crea otro intento: devuelve ese
   mismo,** con su referencia y su página de pago. El plan medía lo contrario (cada llamada, un intento nuevo:
   `test_a_tourist_may_start_another_attempt_while_the_reservation_is_payable`, y el test de la ruta de las líneas
   3850 a 3857).
   - **Lo que no cambia:** si la pasarela rechaza, anula o da por error el intento, la siguiente llamada crea un
     intento nuevo, con otra referencia (B5), y los dos quedan guardados (A6); si lo aprueba y la reserva queda
     pagada, la llamada responde 409, como en P7; y una reserva que ya no se puede pagar responde su 409 tenga o no
     un intento abierto (B4, A4, A5, B2).
   - **Sus razones:** en una demostración en vivo, quien pulse "Pagar" dos veces no debe llevarse la impresión de una
     pasarela de juguete; cada pago redundante abriría una devolución; y nadie debe poder abrir intentos sin límite.
   - **Su idea inicial era otra** (que no se pudiera pagar hasta que la pasarela respondiera), y la dejó al ver el
     caso de quien abre la página y la cierra sin pagar: la pasarela no avisa nunca de un pago que no existió, y la
     reserva vencería sin salida.
   - **Fuentes que David pidió antes de decidir,** leídas por la sesión Mentor el 18 dic: Stripe, "The Payment Intents
     API" (https://docs.stripe.com/payments/payment-intents), el texto entero de la página en una copia guardada del
     14 dic 2026: recomienda reutilizar el mismo pago cuando el proceso se interrumpe y se retoma, en vez de crear
     otro, y cuenta "No double charges" entre las ventajas de su modelo. Wompi, "Transacciones"
     (https://docs.wompi.co/en/docs/colombia/transacciones/), **en extracto:** una referencia repetida devuelve un
     422 "Duplicate reference", y toda transacción recién creada nace en `PENDING`. Wompi, "Widget & Checkout Web",
     en extracto: la referencia única sirve para evitar transacciones duplicadas por accidente; no dice si una
     transacción rechazada cuenta como referencia usada. **Si las citas en el ADR, léelas enteras.**
   - [Lo que la sesión Mentor cree que esto pide al plan, para que lo propongas y David lo apruebe con él:
     (a) que la base garantice un solo intento sin resultado por reserva (ADR-0002: las invariantes críticas viven
     también en la base), con la misma condición en los dos dialectos; (b) qué pasa con dos llamadas a la vez (la
     ruta ya bloquea la fila de la reserva); (c) qué código y qué cuerpo responde la ruta cuando devuelve un intento
     que ya existía, en P3 y en P12; (d) que devolver un intento que ya existía no deja fila de auditoría, porque no
     cambia nada (ADR-0021); (e) qué hace la llamada cuando el único intento con resultado es un aprobado que quedó
     por devolver y la reserva todavía se puede pagar (el caso 3: lectura de la sesión, un intento nuevo); (f) el
     residual R8, que cambia: un intento abandonado se reutiliza, y solo queda `pending` el de una reserva que
     venció; y (g) un límite para el ADR: con el adaptador falso nadie cobra, así que el segundo cobro sobre una
     misma referencia lo impide la pasarela real, y comprobarlo en su entorno de pruebas es de la fila BE-27.]
6. **P1 a P5 y P7 a P12 — aceptadas como las recomienda el plan (15:17),** con lo que el punto 5 mueva en ellas. En P3,
   David acepta los nombres de las dos rutas (`POST /reservas/{reservation_id}/pagos` y `POST /pagos/eventos`) y las
   cinco claves de la respuesta; en P7, el 404 con el mismo cuerpo para la reserva de otro turista; en P10, el corte
   después de la fase H.

**Lo que se pide al planificador.** Enmendar en sitio y volver a medir, con la medición completa de B9 para lo que
cambie: el punto 5 (el servicio y la ruta de iniciar un pago, sus tests, sus mutantes y, si propones el índice de
(a), el modelo, la migración y sus tests); ADR-0034 en el Anexo A (puntos 1 a 5 de esta enmienda); P1, P3, P6, P7,
P8 y P12; los tests de las fases posteriores y los pasos de David que hoy inician dos intentos de una misma reserva;
la Verificación final; los Residuales R1 y R8; "Qué medí y qué no", con cada cifra recalculada y las de esta versión
buscadas con `grep`; y `progress.json`. Di qué Anexos quedan byte a byte como estaban. No cambies esta sección.

### E2 — Aprobación de David, con tres textos de ADR-0034 y una frase suya (18 dic 2026, 18:04)

Escrita por la sesión Mentor con lo que David dijo el 18 dic entre las 17:45 y las 18:04. **No vuelve al
planificador:** ningún Anexo cambia (extraídos de este archivo después de la enmienda, los doce son idénticos a los
del commit `b663f12`, el plan enmendado tal como llegó). Lo que añade es un parche sobre el texto de ADR-0034, que
midió la sesión en copias `git archive` de `277075a`, en Linux (CPython 3.14.10, con las dependencias de
`constraints.txt`). Lo que va entre corchetes es de la sesión Mentor, no de David.

**Texto de David, literal:**

~~~~
(17:45) si, me gustaría que las leyeras enteras, pero antes que lo hagas, esa enmienda tuya implica otras 2 horas de mutantes_ y, ¿cuando nstalamos wompi como tal?

(17:53) ok, hagamoslo de una vez. vey y lee las fuentes de informacion completas y modificas el adr.sobre el plan, lo aprobaria d euna, peor no me queda claro si p13 asi como esta va a ser un dolor de cabeza para el tema de la pasarela de pagos.

(18:04) ok, autorizo los textos. solo ponles una frase que si hace sentido, se re consulta en su momento, y apruebo el plan
~~~~

1. **Aprobación.** David aprueba el plan a las 18:04, con E1 y con esta enmienda. Con ella queda aceptado
   **ADR-0034** (B7), que escribe la fase A, y **P13** queda como la trae el plan, de (a) a (g), con el borde de la
   nota 2 declarado en el ADR. `<fecha>` es **`18 dic 2026`** en los dos archivos de la fase A.

2. **Lo que David preguntó de P13 (17:53) y lo que tenía delante al aprobar.** Preguntó si un solo intento abierto por
   reserva va a dar problemas con la pasarela real. La respuesta de la sesión, **leída en las páginas de Wompi y sin
   probar:** mientras el intento sigue abierto, la segunda llamada devuelve la misma referencia, y lo que pasa
   depende de lo que ocurrió con ella.

   | Qué pasó con la referencia | Qué pasa al pulsar "Pagar" otra vez |
   |---|---|
   | Nadie pagó con ella (el turista cerró la página) | No se usó: el turista vuelve a la misma página y paga |
   | Se pagó y la transacción sigue en `PENDING` | Wompi no crea otra transacción con esa referencia, y el turista espera el resultado: es lo que busca el punto 5 de E1 |
   | Se pagó, Wompi la rechazó y su aviso todavía no ha llegado | El intento sigue abierto con una referencia que ya se usó: el turista no puede volver a pagar hasta que el aviso llegue o su reserva venza |

   El tercer caso es el borde. Cuando el aviso llega, la llamada siguiente crea un intento nuevo (B5); el borde dura
   lo que tarde el aviso, y lo peor que deja es una reserva que vence a su plazo, como la de quien no pagó. Ninguna
   página leída dice cuánto tarda un aviso ni qué ve el turista cuando Wompi rechaza una referencia repetida.
   [Estimación de la sesión, sin medir: quitar la regla, si un día hiciera falta, toca un método del servicio y un
   índice, con su migración.] Con eso delante, David aprobó P13 como está.

3. **Tres textos de ADR-0034** (David, 18:04, con los tres delante y enteros):
   - **Punto 1.** Decía que con la hora límite la página de Wompi "deja de cobrar cuando el plazo termina". La página
     "Widget & Checkout Web", leída entera, dice de `expiration-time` que activa una cuenta atrás con el tiempo que
     queda; no dice qué pasa con un pago que se intenta después. El texto nuevo dice eso.
   - **Punto 11.** Gana el borde de la nota 2.
   - **"Evidencia".** Gana una viñeta con las fuentes de la decisión del intento único (E1, punto 5), que E1 pedía
     leer enteras antes de citarlas en el ADR.

   **La fase A aplica el Anexo A, después este parche, y después sustituye `<fecha>`:**

~~~~diff
diff --git a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
index e784496..f5f3c05 100644
--- a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
+++ b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
@@ -38,10 +38,11 @@ en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.
 1. **Un puerto de dos sentidos** (A1): `PaymentGateway`, en `app/services/payment_gateway.py`, con
    `start_payment(PaymentRequest) -> Checkout` (preparar el pago de un intento) e
    `interpret_event(headers, body) -> PaymentEvent` (comprobar que un aviso viene de la pasarela y leerlo). La petición
-   lleva la referencia, el monto y la hora en que termina el plazo de la reserva (P9: una pasarela que admite una hora
-   límite, como el `expiration-time` de Wompi, deja de cobrar cuando el plazo termina). El evento lleva la referencia,
-   el id de la transacción en la pasarela, el resultado, el monto cobrado y el medio de pago. El servicio de pagos solo
-   conoce el puerto.
+   lleva la referencia, el monto y la hora en que termina el plazo de la reserva (P9: Wompi admite una hora límite,
+   `expiration-time`, que muestra al turista una cuenta atrás; su página no dice qué pasa con un pago que se intenta
+   después de esa hora: comprobarlo es de `(backlog BE-27)` y, si tiene sentido, se vuelve a consultar en su momento).
+   El evento lleva la referencia, el id de la transacción en la pasarela, el resultado, el monto cobrado y el medio de
+   pago. El servicio de pagos solo conoce el puerto.
 2. **Los adaptadores viven en `app/adapters/`** (P2), una capa del contrato de capas de import-linter entre
    `app.api | app.cli` y `app.services`: un adaptador importa el puerto que implementa, y ningún servicio importa un
    adaptador. El contrato que prohíbe FastAPI y Starlette a los servicios se lo prohíbe también a los adaptadores:
@@ -124,8 +125,11 @@ en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.
     Un intento abandonado (nadie pagó ni llegó aviso) se devuelve en la llamada siguiente mientras la reserva se pueda
     pagar; queda `pending` para siempre el de una reserva que ya no se puede pagar (vencida, cancelada o de un paquete
     retirado). Con el adaptador falso nadie cobra: que no se cobre dos veces sobre una misma referencia lo impide la
-    pasarela real, y comprobarlo en su entorno de pruebas es de `(backlog BE-27)`. SQLite no bloquea filas: lo
-    concurrente lo prueba David contra PostgreSQL.
+    pasarela real, y comprobarlo en su entorno de pruebas es de `(backlog BE-27)`. Con una pasarela real, si un pago se
+    rechaza y su aviso tarda en llegar, el intento sigue abierto con una referencia que ya se usó: el turista no puede
+    volver a pagar hasta que el aviso llegue o su reserva venza (leído en las páginas de Wompi, sin probar). Si tiene
+    sentido, el intento único se vuelve a consultar en su momento, al hacer `(backlog BE-27)` (David, 18 dic 2026).
+    SQLite no bloquea filas: lo concurrente lo prueba David contra PostgreSQL.
 12. **Fuera de este ADR:** el adaptador de Wompi (BE-27), devolver dinero y las cancelaciones (BE-71, BE-72, BE-85),
     los ingresos (BE-75), la consulta completa de una reserva (BE-77) y el cliente (FE-13).
 
@@ -185,6 +189,16 @@ en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.
 - Stripe, "How PaymentIntents and SetupIntents work" (https://docs.stripe.com/payments/paymentintents/lifecycle),
   leída entera el 18 dic 2026: "Create the PaymentIntent as soon as you know the amount to charge so Stripe can record
   all attempted payments", y un intento rechazado deja el pago listo para intentarse otra vez.
+- Para el intento único del punto 6, a petición de David, leídas por la sesión Mentor el 18 dic 2026 (la de Stripe
+  entera y las dos de Wompi en extracto antes de que él decidiera; las tres enteras antes de que aprobara el plan):
+  Stripe, "The Payment Intents API" (https://docs.stripe.com/payments/payment-intents; copia guardada del 14 dic 2026),
+  que recomienda reutilizar el mismo pago cuando el proceso se interrumpe y se retoma, en vez de crear otro, y cuenta
+  "No double charges" entre las ventajas de su modelo; Wompi, "Transactions"
+  (https://docs.wompi.co/en/docs/colombia/transacciones/), donde la referencia es única por transacción, una repetida
+  recibe un 422 "Duplicate reference" y toda transacción nace en `PENDING`; y la "Widget & Checkout Web" de arriba,
+  donde la referencia única sirve también para evitar transacciones duplicadas por accidente. Ninguna de las tres
+  recomienda impedir el reintento: apuntan a que el reintento use el mismo pago. Y ninguna dice qué ve el turista cuando
+  la pasarela rechaza una referencia repetida: es de `(backlog BE-27)`, donde, si tiene sentido, se vuelve a consultar.
 - Stripe, "Receive Stripe events in your webhook endpoint" (https://docs.stripe.com/webhooks), **en extracto** (el
   ejemplo de endpoint y las secciones "Event ordering", "Handle duplicate events" y "Verify events are sent from
   Stripe"), leída el 18 dic 2026: un aviso puede llegar más de una vez y en cualquier orden; se verifica la firma sobre
~~~~

4. **La frase de David** ("si hace sentido, se re consulta en su momento"). Va en los tres textos, con la redacción de
   la sesión: "si tiene sentido, se vuelve a consultar". [Lectura de la sesión: "su momento" es la fila BE-27, cuando
   se instale Wompi; y lo que se vuelve a consultar es, en el punto 1, qué hace Wompi con un pago posterior a la hora
   límite; en el punto 11, el intento único; y en "Evidencia", las fuentes y lo que ve el turista. David autorizó los
   tres textos sin esa frase y pidió añadirla: cómo quedó en cada sitio se le muestra en el mensaje que le avisa de
   esta enmienda, y si la quiere de otra forma va en otra enmienda, antes de la fase A.]

5. **Un cambio más de la sesión sobre un texto que David ya había autorizado.** La viñeta de "Evidencia" decía que las
   tres páginas se leyeron enteras "antes de que él decidiera". No era así: antes de su decisión (14:59) la sesión
   había leído entera la de Stripe y, en extracto, las dos de Wompi (así lo dice E1); las de Wompi las leyó enteras
   después de las 17:53. La viñeta lo dice ahora de esa forma, y a David se le avisa en el mismo mensaje.

6. **Qué leyó la sesión, y cómo.** Con el navegador integrado de la aplicación, que da el texto entero de la página,
   el 18 dic entre las 17:53 y las 18:04: Wompi, "Widget & Checkout Web" y "Transactions". Stripe, "The Payment
   Intents API", entera desde antes de las 14:59 (copia guardada del 14 dic 2026). **No leída entera por la sesión:**
   Wompi, "Events" (en extracto, por la mañana); ADR-0034 la declara leída entera por el planificador. E1 anotaba
   que "Widget & Checkout Web" no dice si una transacción rechazada cuenta como referencia usada. Leídas enteras:
   "Widget & Checkout Web" dice que una referencia usada para un pago no se puede volver a usar, sin distinguir
   resultados; y "Transactions", que la referencia es única por transacción y que una repetida recibe un 422
   "Duplicate reference". La sesión lee de ahí que una rechazada también cuenta (el tercer caso de la nota 2).
   Probado no está: es de la fila BE-27.

7. **Medido por la sesión** (salidas leídas antes de escribir esto):

   | Comprobación | Resultado |
   |---|---|
   | Los doce Anexos, extraídos de `b663f12` y de este archivo con E2 (`cmp`) | idénticos |
   | E1, comparada con la de `b663f12` (`cmp`) | idéntica |
   | El Anexo A y encima el parche, con `git -c core.autocrlf=false apply`, sobre una copia limpia | aplican |
   | `scripts/check_docs.py` en esa copia | `Documentación coherente`, exit 0 |
   | Verificación final, 9 y 17, en esa copia | 2 (antes de sustituir `<fecha>`, como dice el plan) y 1 |
   | El parche sobre la copia del estado final (A a L): `pytest tests/test_check_docs.py` | `257 passed` |
   | Esa copia: `scripts/check.py --no-tests` | `Compuerta superada.` |

   ADR-0034 queda con 216 líneas (eran 202). **No repetido con el parche puesto:** la suite entera; el parche toca
   solo un `.md` de `docs/adr/`, y en `tests/` solo `test_check_docs.py` nombra `docs/adr` (`grep`, en la copia del
   estado final). La Verificación final 19 no cambia: el parche toca un archivo que el Anexo A ya crea.

8. **Una frase del cuerpo que queda vieja.** P9 (a), líneas 456 y 457: "con él, la página de Wompi deja de cobrar
   cuando el plazo termina, y el caso de B1 se vuelve raro". Ninguna página leída lo dice. El cuerpo no se edita:
   rige el punto 1 de ADR-0034 con este parche. La decisión de P9 no cambia (el puerto lleva `expires_at`).

9. **Sin decidir, y fuera de esta enmienda:** si se abre la fila que sugiere el residual R4. David preguntó a las
   17:45 cuándo se instala Wompi: es la fila BE-27, y su sitio en el orden no se ha tocado. **Antes de la fase B,**
   el `.env` de David necesita `PAYMENT_EVENTS_SECRET` (R2). Lo siguiente es `/implementar BE-16 A`, con la
   aprobación dada también en Claude Code.

### E3 — Lo que David quiso decir con "en su momento": se vuelve a consultar la documentación de Wompi (19 dic 2026, 08:50)

Escrita por la sesión Mentor con lo que David dijo el 19 dic entre las 08:39 y las 08:50, antes de ejecutar ninguna
fase. **No vuelve al planificador:** ningún Anexo cambia (extraídos de este archivo después de la enmienda, los doce
son idénticos a los del commit `6fae9d4`), y E1 y E2 quedan como estaban. Corrige una lectura de la sesión que E2
(nota 4) dejó escrita a nombre de David en el texto de ADR-0034. E3 rige sobre E2 donde difieran.

**Texto de David, literal:**

~~~~
(08:39) ...y sobre la frase del adr y "su momento", a que te refieres con eso?

(08:46) ahhh, ok. por "en su momento" quise decir que, cuando se fuese a utilizar esa información que consultaste de la documentaciuón de wompi, si hacia sentido, esta fuese re-consultada o ampliadapara que si o si se cuente con la info mas reciente y actualizada de fuentes fiables y de autoridad en la materia (los docs de wompi en este caso)

(08:50) asi con los quedaria que me muestras esta bien y si, autorizo los 3 textos asi para que escribas E3 al final del plan de BE-16
~~~~

1. **Qué estaba mal en E2.** David pidió el 18 dic (18:04) una frase: "si hace sentido, se re consulta en su momento".
   La sesión la leyó como volver a consultar el intento único al hacer la fila BE-27, y así la escribió en el punto
   11 de ADR-0034, con el nombre de David. Él hablaba de otra cosa: de volver a consultar o ampliar **la documentación
   de Wompi** cuando se vaya a usar lo que de ella se leyó, para contar con la información más reciente de la fuente.
   La decisión del intento único (E1, punto 5; P13) no cambia, y esta frase no la deja sujeta a revisión.

2. **Tres textos de ADR-0034** (David, 08:50, con los tres delante, cada uno con lo que decía y lo que diría):
   - **Punto 11.** Lleva la regla de David, entera y una sola vez.
   - **"Evidencia".** La viñeta de las fuentes del intento único remite al punto 11.
   - **Punto 1.** Pierde la frase: la regla del punto 11 cubre todo lo que el ADR dice de Wompi.

   **La fase A aplica el Anexo A, después el parche de E2, después este, y después sustituye `<fecha>`** (que sigue
   siendo `18 dic 2026`, el día de la aprobación):

~~~~diff
diff --git a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
index f5f3c05..6435e8a 100644
--- a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
+++ b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
@@ -40,9 +40,8 @@ en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.
    `interpret_event(headers, body) -> PaymentEvent` (comprobar que un aviso viene de la pasarela y leerlo). La petición
    lleva la referencia, el monto y la hora en que termina el plazo de la reserva (P9: Wompi admite una hora límite,
    `expiration-time`, que muestra al turista una cuenta atrás; su página no dice qué pasa con un pago que se intenta
-   después de esa hora: comprobarlo es de `(backlog BE-27)` y, si tiene sentido, se vuelve a consultar en su momento).
-   El evento lleva la referencia, el id de la transacción en la pasarela, el resultado, el monto cobrado y el medio de
-   pago. El servicio de pagos solo conoce el puerto.
+   después de esa hora, y comprobarlo es de `(backlog BE-27)`). El evento lleva la referencia, el id de la transacción
+   en la pasarela, el resultado, el monto cobrado y el medio de pago. El servicio de pagos solo conoce el puerto.
 2. **Los adaptadores viven en `app/adapters/`** (P2), una capa del contrato de capas de import-linter entre
    `app.api | app.cli` y `app.services`: un adaptador importa el puerto que implementa, y ningún servicio importa un
    adaptador. El contrato que prohíbe FastAPI y Starlette a los servicios se lo prohíbe también a los adaptadores:
@@ -127,9 +126,10 @@ en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.
     retirado). Con el adaptador falso nadie cobra: que no se cobre dos veces sobre una misma referencia lo impide la
     pasarela real, y comprobarlo en su entorno de pruebas es de `(backlog BE-27)`. Con una pasarela real, si un pago se
     rechaza y su aviso tarda en llegar, el intento sigue abierto con una referencia que ya se usó: el turista no puede
-    volver a pagar hasta que el aviso llegue o su reserva venza (leído en las páginas de Wompi, sin probar). Si tiene
-    sentido, el intento único se vuelve a consultar en su momento, al hacer `(backlog BE-27)` (David, 18 dic 2026).
-    SQLite no bloquea filas: lo concurrente lo prueba David contra PostgreSQL.
+    volver a pagar hasta que el aviso llegue o su reserva venza (leído en las páginas de Wompi, sin probar). Lo que este
+    ADR dice de Wompi sale de su documentación tal como estaba el 18 dic 2026: cuando esa información se vaya a usar, si
+    tiene sentido se vuelve a consultar o se amplía, para contar con la más reciente de la fuente (David, 18 y 19 dic
+    2026). SQLite no bloquea filas: lo concurrente lo prueba David contra PostgreSQL.
 12. **Fuera de este ADR:** el adaptador de Wompi (BE-27), devolver dinero y las cancelaciones (BE-71, BE-72, BE-85),
     los ingresos (BE-75), la consulta completa de una reserva (BE-77) y el cliente (FE-13).
 
@@ -198,7 +198,8 @@ en `app/core/storage.py`. El adaptador real de Wompi es `(backlog BE-27)`.
   recibe un 422 "Duplicate reference" y toda transacción nace en `PENDING`; y la "Widget & Checkout Web" de arriba,
   donde la referencia única sirve también para evitar transacciones duplicadas por accidente. Ninguna de las tres
   recomienda impedir el reintento: apuntan a que el reintento use el mismo pago. Y ninguna dice qué ve el turista cuando
-  la pasarela rechaza una referencia repetida: es de `(backlog BE-27)`, donde, si tiene sentido, se vuelve a consultar.
+  la pasarela rechaza una referencia repetida: es de `(backlog BE-27)`. Estas páginas se vuelven a consultar cuando su
+  información se vaya a usar (punto 11).
 - Stripe, "Receive Stripe events in your webhook endpoint" (https://docs.stripe.com/webhooks), **en extracto** (el
   ejemplo de endpoint y las secciones "Event ordering", "Handle duplicate events" y "Verify events are sent from
   Stripe"), leída el 18 dic 2026: un aviso puede llegar más de una vez y en cualquier orden; se verifica la firma sobre
~~~~

3. **Medido por la sesión** (copia `git archive` de `277075a`, en Linux, CPython 3.14.10; salidas leídas antes de
   escribir esto): el Anexo A, el parche de E2 y este, extraídos de este archivo, aplican en ese orden con
   `git -c core.autocrlf=false apply`; `scripts/check_docs.py` en esa copia, exit 0; ADR-0034 queda con 217 líneas.
   **No repetido:** la suite y la compuerta; el parche toca solo ese `.md`.

4. **Dónde más queda la regla:** en la fila BE-27 del backlog, que es la que lee entera quien abra ese ítem, con lo
   que quedó leído y sin probar. La aprobación del plan (E2, nota 1) no cambia.

### E4 — Dos páginas que ADR-0034 daba por leídas enteras, leídas enteras, y un paréntesis de su punto 11 (19 dic 2026, 09:32)

Escrita por la sesión Mentor del 19 dic (otra conversación que la de E1 a E3) con lo que David dijo ese día entre las
09:20 y las 09:32, antes de ejecutar ninguna fase. **No vuelve al planificador:** ningún Anexo cambia (el cuerpo del
plan, sus doce Anexos y E1 a E3 son los del commit `a5b90ac`, salvo la línea de estado de la cabecera), y la
aprobación (E2, nota 1) no cambia. Añade un parche sobre el texto de ADR-0034, que se aplica después del de E3.

**Texto de David, literal:**

~~~~
(09:20) Leer y enmendar. Incluye también la página de Stripe "How PaymentIntents and SetupIntents work", que está en el mismo caso. No vi en Claude Code cómo abrió el planificador esas páginas.

(09:32) autorizo los 3 textos.
~~~~

1. **Qué pasaba.** La "Evidencia" de ADR-0034 (Anexo A) da por "leídas enteras el 18 dic 2026" dos páginas de Wompi,
   "Events" y "Widget & Checkout Web", y una de Stripe, "How PaymentIntents and SetupIntents work". Lo escribió el
   planificador en su primera corrida. En la segunda, el mismo agente escribió que no tiene con qué leer una página web
   (líneas 201 y 1514 de este archivo); sus herramientas son `Read, Grep, Glob, Bash, Write` y Context7
   (`.claude/agents/plan-redactor.md:4`), y Context7 no conectó. Cómo leyó esas páginas en la primera corrida no está
   en ningún archivo, y David no lo vio (09:20). De las tres, la sesión Mentor del 18 dic leyó entera "Widget &
   Checkout Web" y halló una frase que la página no decía (E2, nota 3); "Events" la tenía solo en extracto (E2, nota
   6), y la de Stripe no la había abierto. David eligió leer y enmendar antes de que la fase A escriba el ADR como
   aceptado, frente a ejecutar la fase y corregir después con un addendum, o dejarlo como estaba.

2. **Qué leyó la sesión, y cómo.** Con el navegador integrado de la aplicación, que da el texto entero de la página,
   el 19 dic entre las 09:20 y las 09:32: Wompi, "Events", y Stripe, "How PaymentIntents and SetupIntents work".

   | Página | Lo que ADR-0034 le atribuye | Leída entera |
   |---|---|---|
   | Wompi, "Events" | pide un 200 y, si no, reintenta tres veces: a los 30 minutos, a las 3 horas y a las 24 horas | coincide |
   | Wompi, "Events" | la firma SHA256, en el cuerpo y en `X-Event-Checksum` | coincide; la lista de campos firmados puede variar |
   | Wompi, "Events" | el aviso `transaction.updated` "con un estado final" | precisión: llega cuando cambia el estado de una transacción, "usually to a final state" |
   | Stripe, "How PaymentIntents and SetupIntents work" | su cita, y que un intento rechazado deja el pago listo para intentarse otra vez | coincide: la cita es literal |

   La precisión no cambia ninguna regla: el punto 7 de ADR-0034 ya responde 200 al aviso de una transacción que no
   terminó. **Un hallazgo más:** el punto 11 decía, entre paréntesis, "Wompi puede anular una aprobada". "Events" no lo
   dice. La sesión leyó entera Wompi, "Transactions" (https://docs.wompi.co/en/docs/colombia/transacciones/), para
   buscarlo: dice que hay una operación para anular una transacción con tarjeta, "only available for certain
   statuses", y no nombra cuáles. **No comprobado por esta sesión:** "Widget & Checkout Web" (la leyó entera la del 18
   dic) y las demás fuentes de "Evidencia", que el ADR declara en extracto.

3. **Tres textos de ADR-0034** (David, 09:32, con los tres delante):
   - **"Evidencia", la viñeta de Wompi.** Gana tres líneas: quién la da por leída, quién la leyó entera y cuándo, y la
     precisión.
   - **"Evidencia", la viñeta de Stripe.** Gana dos líneas, con lo mismo.
   - **Punto 11.** El paréntesis dice lo que dice la página. La regla no cambia: cuenta el primer resultado.

   **La fase A aplica el Anexo A, después el parche de E2, después el de E3, después este, y después sustituye
   `<fecha>`** (que sigue siendo `18 dic 2026`, el día de la aprobación):

~~~~diff
diff --git a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
--- a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
+++ b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
@@ -120,4 +120,5 @@
 11. **Límites declarados.** Hasta `(backlog BE-71)` nadie devuelve de forma automática un pago marcado `refund_due`
-    (B1). Un cambio posterior del resultado de una transacción (Wompi puede anular una aprobada) no se aplica: cuenta el
-    primero. Si la pasarela avisara de otra transacción con una referencia que ya tiene resultado, tampoco: Wompi no
+    (B1). Un cambio posterior del resultado de una transacción no se aplica: cuenta el primero (Wompi tiene una
+    operación para anular una transacción con tarjeta, "only available for certain statuses": su página no dice
+    cuáles). Si la pasarela avisara de otra transacción con una referencia que ya tiene resultado, tampoco: Wompi no
     deja usar dos veces una referencia. No hay lista de direcciones permitidas: la firma es la única prueba de origen.
@@ -188,2 +189,5 @@
   again"; y el parámetro `expiration-time`.
+  El planificador las da por leídas enteras, y no consta cómo las leyó. La sesión Mentor leyó entera la segunda el 18
+  dic 2026 y la primera el 19 dic 2026: coinciden con lo dicho, con una precisión: el aviso llega cuando cambia el
+  estado de una transacción, "usually to a final state".
 - Stripe, "How PaymentIntents and SetupIntents work" (https://docs.stripe.com/payments/paymentintents/lifecycle),
@@ -191,2 +195,4 @@
   all attempted payments", y un intento rechazado deja el pago listo para intentarse otra vez.
+  El planificador la da por leída entera, y no consta cómo la leyó; la sesión Mentor la leyó entera el 19 dic 2026, y
+  la cita y la frase coinciden con la página.
 - Para el intento único del punto 6, a petición de David, leídas por la sesión Mentor el 18 dic 2026 (la de Stripe
~~~~

4. **Medido por la sesión** (copia `git archive` de `a5b90ac` fuera del repositorio, en Linux, CPython 3.14.10 de
   `uv`; salidas leídas antes de escribir esto): el Anexo A, el parche de E2, el de E3 y este, extraídos de este
   archivo, aplican en ese orden con `git -c core.autocrlf=false apply`; `scripts/check_docs.py` en esa copia,
   `Documentación coherente`, exit 0; ADR-0034 queda con 223 líneas (eran 217), y ninguna línea nueva pasa de 117
   columnas; `grep -c "<fecha>"` en los dos archivos de la fase da 1 y 1, como espera su RED. Los trozos del parche
   llevan una línea de contexto. **No repetido:** la suite y la compuerta; el parche toca solo ese `.md`.

5. **Dos frases del cuerpo que quedan viejas.** El residual R7 ("Wompi puede anular una aprobada: `VOIDED`") y la
   línea de Wompi de "Referencias" ("leídas enteras el 18 dic 2026"). El cuerpo no se edita: rige ADR-0034 con este
   parche. El destino de R7 no cambia.

6. **Dónde más queda:** en la fila BE-27 del backlog, entre lo leído y sin probar, en qué estados se puede anular una
   transacción con tarjeta. **Lo siguiente es `/implementar BE-16 A`,** con la aprobación dada antes en Claude Code:
   David dijo el 19 dic (09:17) que el 18 no alcanzó a darla. Antes de la fase B, `PAYMENT_EVENTS_SECRET` en su `.env`.

### E5 — El opcional de la auditoría de la fase G, y una frase del docstring del puerto (19 dic 2026, 12:27)

Escrita por la sesión Mentor del 19 dic después de la auditoría de la fase G (PASS, 0 bloqueantes y 1 opcional) y antes
de la fase H. **No vuelve al planificador y no es una fase:** ningún Anexo cambia, `progress.json` no cambia, y los
Anexos H a L aplican encima (nota 4). Los dos cambios los coloca la sesión Mentor, con la autorización de David (regla
suya del 16 dic), y David los commitea antes de `/implementar BE-16 H`.

**Texto de David, literal:**

~~~~
(12:25) ok, mas despacio. entiendo que el problema es por un test, pero por que me propones dejar cosas para BE-27? a mi lo que mas me interesa es evitar futuros tropiezos con la integracion del sandbox de wompi

(12:27) si, autorizo las dos y colocalas
~~~~

1. **El opcional** (`gaps.md`, auditoría de la fase G). El texto de la fase G dice "Cada rechazo: nada escrito y el
   puerto sin llamar" (línea 840 de este archivo). El Anexo G lo comprueba en los rechazos de B4 y no en tres tests:
   el del id desconocido, el de la reserva de otro turista y el del paquete que ya no ofrece la fecha, que solo miran
   que no se escribió nada. Medido por el auditor y repetido por la sesión: una sonda que llama al puerto antes del
   404 sobrevive (`21 passed` en `tests/test_payment_service.py`). El servicio está bien: llama al puerto después de
   todas las comprobaciones. Lo que falta es el test que lo vigile, y con el adaptador de Wompi `(backlog BE-27)` esa
   llamada deja de ser inocua.

2. **Texto 1: tres tests comprueban también que la pasarela no se llamó.** Ningún test nuevo.

~~~~diff
diff --git a/tests/test_payment_service.py b/tests/test_payment_service.py
--- a/tests/test_payment_service.py
+++ b/tests/test_payment_service.py
@@ -216,7 +216,9 @@
     gateway.start_payment.assert_called_once()
 
 
-async def test_an_unknown_reservation_is_not_found(db_session, payment_service, persist_user):
+async def test_an_unknown_reservation_is_not_found(
+    db_session, payment_service, gateway, persist_user
+):
     """Unhappy path: no reservation has the id; nothing is written."""
     tourist = await persist_user()
 
@@ -225,6 +227,7 @@
 
     assert await _attempts(db_session) == []
     assert await _audit_rows(db_session) == 0
+    gateway.start_payment.assert_not_called()
 
 
 @pytest.mark.parametrize(
@@ -235,6 +238,7 @@
 async def test_another_tourists_reservation_is_not_found(
     db_session,
     payment_service,
+    gateway,
     persist_package,
     persist_user,
     persist_reservation,
@@ -257,6 +261,7 @@
 
     assert await _attempts(db_session) == []
     assert await _audit_rows(db_session) == 0
+    gateway.start_payment.assert_not_called()
 
 
 @pytest.mark.parametrize(
@@ -311,6 +316,7 @@
 async def test_a_reservation_whose_package_no_longer_offers_its_date_is_refused(
     db_session,
     payment_service,
+    gateway,
     persist_package,
     persist_user,
     persist_reservation,
@@ -327,6 +333,7 @@
 
     assert await _attempts(db_session) == []
     assert await _audit_rows(db_session) == 0
+    gateway.start_payment.assert_not_called()
 
 
 async def test_a_package_window_that_covers_the_date_lets_it_be_paid(
~~~~

3. **Texto 2: el docstring de `PaymentRequest`** (fase E; hallado por la sesión Mentor al leer el puerto, no por el
   auditor). Decía que una pasarela con hora límite "stops taking money when the window ends". Es la frase que E2
   quitó del punto 1 de ADR-0034: la página de Wompi no la dice. Quien planee `(backlog BE-27)` lee este archivo.

~~~~diff
diff --git a/app/services/payment_gateway.py b/app/services/payment_gateway.py
--- a/app/services/payment_gateway.py
+++ b/app/services/payment_gateway.py
@@ -21,7 +21,8 @@
         reference: The attempt's reference, unique; the gateway sends it back with the result.
         amount: The amount to charge, in Colombian pesos.
         expires_at: When the reservation's payment window ends, in UTC. A gateway that admits a
-            deadline for a payment receives it, so it stops taking money when the window ends.
+            deadline for a payment receives it; what it does with a payment tried after that
+            deadline is for its adapter to check (ADR-0034, point 1).
     """
 
     reference: str
~~~~

4. **Medido por la sesión** (copia `git archive` de `272e16d` fuera del repositorio, en Linux, CPython 3.14.10 de
   `uv` y las dependencias de `constraints.txt`; salidas leídas antes de escribir esto):

   | Comprobación | Resultado |
   |---|---|
   | `tests/test_payment_service.py`, con el texto 1 | `21 passed` |
   | La sonda (el puerto llamado antes del 404), sin el texto 1 | `21 passed`: sobrevive |
   | La misma sonda, con el texto 1 | `3 failed, 18 passed`: muere |
   | `ruff format --check`, `ruff check` y `mypy` sobre los dos archivos | sin hallazgos |
   | La suite entera, en el estado de G con los dos textos | `1354 passed, 60 warnings` |
   | `scripts/check.py --no-tests`, con los dos textos | `Compuerta superada.` |
   | Los Anexos H a L, extraídos de este archivo, con `git -c core.autocrlf=false apply`, encima | aplican los cinco |
   | La suite entera, en el estado final (A a L) con los dos textos | `1413 passed, 61 warnings` |

   Las cifras de tests del plan no cambian en ninguna fase: no nace ningún test. **No repetido:** la cobertura y los
   mutantes de las fases; los repite el auditor de cada una.

5. **Una cifra de la Verificación final cambia: la del comando 1.** Los dos textos añaden cinco líneas que nombran la
   pasarela. Medido con el mismo `grep`: **779 líneas** en el estado final (el plan dice 774) **y 535 en el corte** (el
   plan dice 530). Los comandos 5, 13 y 22, medidos también, dan lo que dice el plan (0, 1 y 4); el 19 no cambia: los
   dos archivos ya están en el alcance. El cuerpo no se edita: para el comando 1 rige esta nota.

6. **Para los auditores de H a L.** Entre el commit de la auditoría de G y el de la fase H hay commits de esta
   enmienda (`tests/test_payment_service.py`, `app/services/payment_gateway.py` y documentos). No son de ninguna
   fase. El `diff` de cada fase contra su Anexo no cambia: ningún Anexo posterior toca esos dos archivos. El texto
   del Anexo E conserva la frase vieja del docstring: rige el texto 2.

7. **Lo siguiente** es `/implementar BE-16 H`, la del punto de corte.
