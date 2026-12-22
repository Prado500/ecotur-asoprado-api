# PLAN — BE-91: Contar el pago aprobado que llega sobre una referencia ya rechazada, con una fila por transacción

> Fuente: `docs/deuda/BE-91/verificacion.md` (confirmada; **rige su adenda del 21 dic**). Base: `ea7cd02`, rama
> `item/be-91`, árbol limpio (de `d00dc57` a `ea7cd02` solo cambian archivos de `docs/`).
> **Estado: aprobado por David el 22 dic 2026 (08:19), con E1** (al final: P1 a P11 como las trae el plan, con la misma tabla en P1, y una frase del punto 8 de ADR-0036) **y con E2** (22 dic, 11:18, tras la ronda 2 y la auditoría de la fase E: el "atrás" del paso 3.2, un addendum a ADR-0036 y cómo se lee el número 15 de la "Verificación final"). Qué fases están ejecutadas lo dice `progress.json`.
> **Medición completa** (B3): ver "Qué medí y qué no".
> **Context7 no conectó** (`CONNECT_TIMEOUT`) y no tuve red: ninguna línea sale de Context7 ni de una página web.

**Tests que se reescriben (D, aviso de la adenda).** Ninguno se borra. Uno se reescribe y dos literales cambian:

- `tests/test_payment_repository.py::test_add_lets_the_reference_index_refuse_a_repeated_reference` pasa a ser
  `test_add_stores_another_transaction_of_a_reference_in_a_row_of_its_own`: lo que el test exigía (que la base rechace una
  referencia repetida) es justo lo que B2 cambia. Lo que protegía, que el índice rechace en el `flush`, lo sigue
  probando `test_add_lets_the_transaction_index_refuse_a_transaction_stored_twice`, nuevo, sobre la transacción.
- `tests/test_models_schema.py`: la columna `reference` pasa a `FrozenColumn("VARCHAR(64)", indexed=True)` y su índice a
  `("ix_payment_attempts_reference", False)`, con el docstring de ese test.
- `tests/test_payment_webhook_route.py::_notice` (un ayudante, no un test) recibe el id de la transacción.

| | Línea base (`d00dc57`, verificación) | Estado final (medido, copia de los Anexos) |
|---|---|---|
| Tests | 1517 passed | 1548 passed (+31: B +9, C +5, D +17) |
| Cobertura | 99,29 % (`1950 10 298 6`) | 99,29 % (`1957 10 300 6`) |
| ruff format · ruff check | 120 archivos · 0 | 121 archivos · 0 |
| mypy | 0 en 115 | 0 en 116 |
| import-linter | 4 kept | 4 kept |

## Resumen para aprobación

1. **Qué se hará.** Cinco fases, 15 archivos. Un pago que llega con otra transacción sobre una referencia que ya tiene
   resultado se guarda en una fila nueva de `payment_attempts` y cuenta como cualquier pago (B1, B2): confirma la
   reserva si se puede, y si no, queda por devolver. La referencia deja de ser única (una migración que solo cambia un
   índice y no toca filas). El aviso repetido deja de contarse por el estado del intento y pasa a contarse por el id de
   la transacción, leído después del bloqueo.
2. **Por qué.** Hoy el turista paga, la aplicación responde 200 y no guarda nada: la reserva vence sin un pago confirmado
   ni uno por devolver (medido por ti con Wompi y por la verificación).
3. **Riesgo principal:** la línea que hoy impide contar dos veces un aviso es la que se cambia. La nueva está probada en
   la suite, con mutantes, pero su caso concurrente (dos avisos iguales a la vez) solo lo ve PostgreSQL: es tu ronda 1.
4. **Lo que tienes que decidir: P1 a P11.** Recomiendo la misma tabla (P1 a) y no una tabla hija (P1 b): medida, la (b)
   rompe 49 pruebas solo con el esquema. Y que el intento abierto de otra referencia se quede `pending` (P4).
5. **Un cambio de código que ve la pasarela:** un aviso con una transacción ya guardada bajo **otra** referencia (solo
   sale de un aviso alterado) responde 200 y no 409. No lleva `!`: ADR-0034 ya decía 200 al repetido. Dímelo si lo
   quieres con `!`.
6. **ADR-0036 nuevo,** que supersede seis frases de ADR-0034 y dos de ADR-0035 (P7).
7. **Qué NO se toca:** los adaptadores, `start_payment`, las rutas y sus cuerpos, `AGENTS.md` (R1), `docs/CONTEXT.md`.

## Qué medí y qué no

**Dónde:** copias `git archive` de `ea7cd02` en
`C:\Users\dalde\AppData\Local\Temp\claude\s\922730292670\scratchpad\be91\`, una por estado (`s0`, la base; `sA` a `sE`,
una por fase), con `C:\projects\ecotur-asoprado\venv\Scripts\python.exe` por ruta (Python 3.14.3). `import app` desde una
copia da su propio `app\__init__.py`. Las copias no tienen `.env`: sin variables, `DatabaseSettings` falla (medido). Nada
se ejecutó sobre el árbol; no medí contra tu base ni leí `.env`. Una corrida a la vez.

**Medido:**

- **RED y GREEN de cada fase.** RED: la copia de la fase anterior con solo los tests de la fase. B: `5 failed, 33
  passed, 6 errors` (los seis errores, el fixture de la migración que todavía no existe); GREEN `44 passed`. C: `4
  failed, 13 passed`; GREEN `17 passed`. D: `16 failed, 36 passed`; GREEN `52 passed`. A y E, por `grep` (en sus fases).
  Tres tests nuevos pasan ya en RED, y lo digo en su fase: no prueban el cambio sino que lo protegen.
- **La compuerta completa de B, C y D** (exit 0; 1526, 1531 y 1548 passed; 99,29 % las tres), la de A sin tests
  (`--no-tests`, exit 0), y la del estado final (abajo).
- **Mutantes, cada uno en su copia: 18, ninguno sobrevive.** B: 4 (la subida deja la referencia única; la bajada borra
  las filas que sobran; el modelo la deja única; la subida quita también el índice único de la transacción). C: 5 (la
  primera fila por el id mayor; sin `ORDER BY`; buscar por referencia y no por transacción; la búsqueda bloquea; el
  bloqueo sin `FOR UPDATE`). D: 9, entre ellos **los de la regla que decide si un pago cuenta** (el corte viejo: 13 tests
  fallan; una transacción posterior no confirma: 7) **y los de la que impide contarlo dos veces** (sin búsqueda: 6,
  entre ellos `test_the_same_notice_twice_counts_once` y su gemelo de la ruta; búsqueda antes del bloqueo: 1; comparar
  solo con la fila bloqueada: 4); más el monto cobrado en la fila nueva (1), nunca por devolver (4), auditada como
  `UPDATE` (5) y con otra referencia (6). Las alternativas, aparte, en sus propuestas.
- **Cada alternativa de C** (P1, P2, P4 y P6): sus números, en cada propuesta.
- **La migración:** en SQLite, ida, vuelta y bajada rechazada con una referencia de dos filas (sus tests); con
  `alembic` sobre un archivo SQLite creado con los modelos de `ea7cd02` y marcado `b16d2a7c4e91` (`stamp`): las líneas
  de `upgrade head`, `downgrade -1`, `current` y `check` que cito en tu ronda 1; y su SQL para PostgreSQL, sin base
  (`alembic upgrade b16d2a7c4e91:head --sql`, con un `DATABASE_URL` inventado que no conecta): `BEGIN;`, `DROP INDEX
  ix_payment_attempts_reference;`, `CREATE INDEX ix_payment_attempts_reference ON payment_attempts (reference);`, la
  versión y `COMMIT;`, con `Will assume transactional DDL.`
- **La cadena de migraciones:** `alembic heads` da `b91e4a7c2d68 (head)`.
- **El texto de la ronda 3:** el documento OpenAPI de la aplicación de la copia final contiene `of another kind`; el de
  `ea7cd02`, no.
- **Los Anexos,** extraídos de este `plan.md` y aplicados en orden con `git apply` sobre una copia limpia de `ea7cd02`:
  sin error, y el resultado es igual, archivo por archivo, al estado `sE` del que salieron. **La compuerta completa del
  estado final** corrió en esa copia:

```text
121 files already formatted
All checks passed!
Success: no issues found in 116 source files
Analyzed 80 files, 293 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1957     10    300      6  99.29%
1548 passed, 61 warnings in 69.06s (0:01:09)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

- **Los comandos 1 a 13 de la "Verificación final",** en esa copia.

**No medido:** nada contra PostgreSQL ni contra Wompi: los bloqueos, dos avisos a la vez, la lectura después del
bloqueo (que en `READ COMMITTED` una sentencia nueva ve lo confirmado antes de empezar es de memoria), qué devuelve
`pg_indexes`, y todo lo de tus rondas que no digo medido; el 409 de un índice que rechaza a la vez en PostgreSQL
(deducido del 409 medido en serie); el cruce de bloqueos de P4 (b); los comandos 14 a 16 de la "Verificación final", que
necesitan los commits. La línea base es la de la verificación: no la repetí.

## Objetivo y decisiones bloqueadas

Que un pago aprobado sobre una referencia que ya tenía un resultado no se pierda, y que cada transacción de la pasarela
quede guardada en su fila y cuente una sola vez.

1. Ese pago cuenta como cualquier pago aprobado, también después de `voided` o de `error` (B1; ADR-0034, punto 8).
2. Una fila por transacción, con migración (B2); ninguna fila que ya existe se pierde ni cambia (C1).
3. Un aviso que llega dos veces cuenta una, también si llegan a la vez; los dos tests que lo fijan no se tocan (C2).
4. Orden de bloqueo: intento, después reserva (A5, punto 9). El código nuevo no hace `commit()` en el repositorio (A8).
5. Los adaptadores no cambian (A6); la conducta del 400 y del 200 de A4 no cambia: se corrige la frase.
6. Ninguna llave de Wompi en el repositorio ni en este plan; nada contra la base de David.

## Propuestas (C1 a C11 de la adenda; las decide David al aprobar)

### P1 — La forma de "una fila por transacción" (C1). Recomiendo (a)

**(a) Otra fila en `payment_attempts`, con la misma referencia.** Un intento nace como una fila `pending`; su primera
transacción la completa, como hoy; cada transacción posterior de su referencia es una fila nueva, nacida con su
resultado, que copia la reserva, la referencia y el monto de la primera.

- **Migración** `b91e4a7c2d68`: cambia el índice único `ix_payment_attempts_reference` por uno normal, con el mismo
  nombre. Dos sentencias en PostgreSQL, ninguna fila tocada (medido: ida y vuelta las conservan). **Vuelta atrás:**
  vuelve a crear el índice único; si una referencia ya tiene dos filas, falla y no borra ninguna (medido en SQLite); en
  PostgreSQL la bajada entera se deshace, porque Alembic la envuelve en una transacción (medido el `BEGIN;`/`COMMIT;`; que
  PostgreSQL deshaga el `DROP INDEX` es de memoria). Las filas de `develop` y las tuyas no cambian.
- **La base garantiza** todo lo de A5, punto 4, salvo que una referencia sea una fila. **El código decide** que la fila
  nueva copie reserva, referencia y monto, y que nazca con resultado.
- **Buscar y bloquear por referencia:** `lock_by_reference` bloquea la primera fila, la de menor id
  (`ORDER BY id LIMIT 1 FOR UPDATE`): es el intento, la única que puede estar `pending`, y todos los avisos de la
  referencia se ordenan en ella.
- **Tests que cambian:** de `tests/test_migration_payment_attempts.py`, ninguno (prueba su propia migración, que no
  cambia; medido); de `tests/test_payment_repository.py`, uno reescrito; de `tests/test_models_schema.py`, dos literales.
- **Archivos:** 15 en cinco fases de 2 a 5.

**(b) Una tabla de transacciones, hija del intento.** Medida en su copia, con su modelo y su migración: la tabla
`payment_transactions` recibe `gateway_transaction_id` (único), `status` (CHECK de que no es `pending`),
`payment_method`, `refund_due` y `settled_at`, y una clave a la reserva para su índice de un pago aprobado.

- **Migración:** copia las filas con resultado a la tabla nueva y quita cuatro columnas, un índice y un CHECK de la vieja;
  la vuelta atrás las devuelve. Medido: la ida y la vuelta conservan las filas; la vuelta falla con dos transacciones en
  un intento; 26 líneas de SQL de subida y 12 de bajada en PostgreSQL. **En SQLite, el primer intento falló**
  (`FOREIGN KEY constraint failed` al reconstruir `payment_attempts` con la tabla hija ya creada): hubo que añadir la
  clave de la hija después, reconstruyéndola también.
- **La base garantiza más:** la referencia sigue única, y cada transacción cuelga de su intento por una clave.
- **Buscar y bloquear:** igual que hoy, por la referencia única.
- **Tests que cambian:** medido con el esquema solo, sin tocar el servicio: **37 fallan y 12 dan error, en 7 archivos**,
  entre ellos **los 12 de `tests/test_migration_payment_attempts.py`** (el fixture no puede bajar `b16d2a7c4e91` con la
  tabla hija colgando de ella) y uno de `tests/test_payment_repository.py`. 13 líneas de `app/` fuera de los modelos leen
  o escriben las columnas que se mueven.
- **Archivos:** el modelo, `app/models/__init__.py`, la migración y su test, el repositorio, el servicio y los siete
  archivos de tests, más los textos: y el esquema y el servicio tendrían que ir en el mismo commit, o la suite quedaría
  roja entre fases: una fase de más de cinco archivos.

**Recomendación: (a).** Hace lo que B2 pide (cada transacción, su fila) con una migración que no toca filas, y deja el
resto igual. Pierde una garantía de la base (una referencia, una fila) que el código suple en un solo sitio. (b)
garantiza más, pero para un ítem cuyo defecto es una línea, mueve dinero ya guardado entre tablas. No vi una tercera
forma mejor: la variante de (a) con la referencia vacía en las filas posteriores y una clave a la primera mantendría la
referencia única, a cambio de hacerla opcional en todo el código; no la medí.

### P2 — Cómo se deja de contar dos veces un aviso (C2). Recomiendo (i)

**(i) Buscar la transacción después del bloqueo.** `_settle` bloquea la primera fila de la referencia y, **después**,
pregunta `PaymentRepository.holds_transaction(id)`, un `SELECT EXISTS` sin bloqueo sobre toda la tabla. Si la
transacción ya está guardada, con esa referencia o con otra, no cambia nada.

- **Dos avisos iguales a la vez, en PostgreSQL:** el segundo espera en el bloqueo de la primera fila. Cuando el primero
  confirma, su `SELECT EXISTS`, una sentencia nueva, ve la fila que este guardó (de memoria: `READ COMMITTED`), y no
  escribe nada. **Si el índice único rechazara aun así al segundo** (solo con dos referencias distintas y la misma
  transacción, es decir, un aviso alterado), el `IntegrityError` no se captura: responde el manejador global, 409 (medido
  en serie: es lo que hoy responde ese aviso), Wompi lo reintenta y el reintento encuentra la transacción.
- **Orden de bloqueos:** la primera fila de la referencia; la búsqueda, sin bloqueo; la reserva. Lo fija un test con el
  SQL que recibiría PostgreSQL.
- `test_the_same_notice_twice_counts_once` y `test_the_same_notice_twice_answers_200_and_counts_once`, sin tocar, en verde
  (medido); el mutante sin búsqueda los rompe a los dos.

**(ii) Dejar que el índice único lo detecte y capturar el `IntegrityError`.** Medido: pasa todo salvo el test del orden.
Pero con un error sembrado (la fila nueva nunca por devolver), el índice de un pago aprobado rechaza la fila, el
`except` lo toma por un aviso repetido y **el pago se pierde respondiendo 200**: el defecto de BE-91. Con (i), el mismo
error sembrado sale como `IntegrityError` (medido).

**(iii) Comparar la transacción solo con la fila bloqueada.** Medido (es el mutante MD8): 4 tests fallan; el aviso
repetido de una transacción posterior no coincide con la primera fila y choca con el índice.

### P3 — La tabla de casos (C3)

Cada caso, con su test por el servicio (`tests/test_payment_settlement.py`) y, donde cambia lo que ve el cliente, por la
ruta (`tests/test_payment_webhook_route.py`). Todos medidos.

| Primer resultado de la referencia | Llega, con otra transacción | Filas | Reserva | Test |
|---|---|---|---|---|
| `declined`, `voided`, `error` | `approved` | +1, `approved` | `confirmed` | `test_an_approval_after_a_result_of_the_same_reference_confirms_the_reservation[3]`; ruta: `test_a_payment_made_again_on_a_refused_page_confirms_the_reservation_end_to_end` |
| `declined`, fecha tomada por otra | `approved` | +1, `approved` y `refund_due` | `expired`; la otra, intacta | `test_an_approval_after_a_refusal_whose_date_was_taken_waits_to_be_refunded` |
| `declined` | `declined` | +1, `declined` | `pending` | `test_a_second_refusal_of_a_reference_is_kept_in_a_row_of_its_own` |
| `approved` | `declined` (Wompi no lo da) | +1, `declined` | `confirmed` | `test_a_refusal_after_an_approval_is_kept_and_the_reservation_stays_paid` |
| `approved` | `approved` (Wompi no lo da) | +1, `refund_due` | `confirmed` | `test_an_approval_after_an_approval_of_the_same_reference_waits_to_be_refunded` |
| `declined` | `approved` de otro monto | +1, monto del intento, `refund_due` | `pending` | `test_an_approval_of_another_amount_after_a_refusal_waits_to_be_refunded` |
| cualquiera | la misma transacción otra vez | ninguna | igual | `test_the_same_notice_of_another_transaction_twice_counts_once` |
| — (otra referencia la guardó) | una transacción ya guardada | ninguna; 200 (era 409) | igual | `test_a_transaction_already_stored_under_another_reference_changes_nothing`; ruta: `test_a_notice_of_a_transaction_already_stored_answers_200_and_changes_nothing` |

### P4 — El intento abierto de otra referencia (C4). Recomiendo (a)

**(a) Se queda `pending`** (coincide con la lectura de la sesión Mentor). "Pagar" responde 409 a la reserva pagada y no lo
vuelve a ofrecer. Tests: `test_an_approval_on_the_refused_reference_leaves_the_new_attempt_open` (filas, reserva y el 409
de `start_payment`); `test_paying_the_attempt_left_open_too_waits_to_be_refunded` (**si el turista lo paga también:
`approved` y `refund_due`**); `test_an_approval_on_the_refused_reference_after_the_new_attempt_paid_is_refunded` (el
orden inverso); y por la ruta, `test_paying_the_refused_page_after_opening_another_leaves_nothing_to_pay` (201, 200, 409).

**(b) Cerrarlo como `voided` cuando otra referencia confirma.** Medido en su copia: solo fallan los dos tests de (a) que
miran ese intento, y el dinero acaba igual (si lo paga, fila nueva por devolver). No lo recomiendo: `voided` es un
resultado que la pasarela no dio, y escribir esa fila después de bloquear la reserva invierte el orden frente a un aviso
de ese intento, que bloquea primero el intento (de memoria: dos transacciones que se esperan; no medido).

### P5 — `start_payment` (C5)

**No cambia.** Lee la fila `pending` de la reserva, y solo la primera de una referencia puede estarlo. Medido:
`tests/test_payment_service.py` y `tests/test_payment_start_route.py`, sin tocar, en verde. No propongo alternativa.

### P6 — La auditoría de la transacción nueva (C6). Recomiendo (a)

**(a)** La fila nueva deja un `CREATE` de autor `system` con lo guardado: `reservation_id`, `reference`, `status`,
`amount`, `gateway_transaction_id`, `payment_method`, `settled_at` y `refund_due` (ADR-0021, "un alta se audita después de
guardar"). Si confirma, la reserva deja su `UPDATE` `{"status": {"old": …, "new": "confirmed"}}`, como cualquier
confirmación. La primera transacción sigue dejando su `UPDATE`. Lo fijan los tests de P3.
**(b) Sin fila para la transacción nueva.** Medido: 5 tests fallan. No: un alta es un alta (ADR-0034, alternativa 6).
**(c) Con `created_at` también.** Medido: funciona (el valor sale de la base al guardar) y solo fallan los 3 tests que
fijan las claves. No lo recomiendo: el `CREATE` de un intento no lo lleva (ADR-0034, punto 10), y la fila de auditoría ya
tiene su hora.

### P7 — El ADR (C7)

**ADR-0036 nuevo** (A7; ADR-0009, punto 3), en el Anexo A, con `<fecha>` por la de aprobación. Supersede, frase por
frase: de ADR-0034, punto 4 ("Una fila por intento" y "que una referencia y una transacción de la pasarela se guardan una
sola vez"), punto 7 (la idempotencia), punto 9 ("un segundo aviso del mismo intento espera y después lo encuentra con
resultado"), punto 10 (el `UPDATE` vale solo para la primera transacción) y las dos frases del punto 11 que mediste
falsas (`:125-126` y `:131-132`); de ADR-0035, "la idempotencia" de su línea de supersesión y, del punto 7, "y el aviso
verdadero de ese intento ya no cuenta". **ADR-0035, punto 7:** un aviso real con la referencia cambiada puede caer
también sobre un intento con resultado y dejar una fila con una transacción que no existe (por devolver, si era
aprobado); lo acotan el HTTPS, la transacción guardada una vez y el monto del intento; a cambio, el aviso verdadero de ese
intento sigue contando; cerrarlo es BE-89. Lo escribo como ampliación del límite que aceptaste (A6), y lo decides al
aprobar. Las líneas de estado de ADR-0034 y ADR-0035 lo dicen. **Fuentes:** la bitácora del 21 dic en extracto (líneas 701
a 717 y 822 a 843, leídas hoy), la verificación y los dos ADR enteros; ninguna página de Wompi ni de PostgreSQL.

### P8 — Los textos (C8)

- `README.md:244`: "One without a valid signature, or that cannot be read, answers 400 and changes nothing; every other
  answers 200, also a repeated one, one of a payment nobody started and one that is not about a payment. Each transaction
  of the gateway is kept in a row of its own and counts once, also a payment made again on the page of a refused one
  (ADR-0034, ADR-0035, ADR-0036)."
- `README.es.md:241`: "El aviso sin firma válida, o que no se puede leer, responde 400 y no cambia nada; todos los demás
  responden 200, también el repetido, el de un pago que nadie empezó y el que no trata de un pago. Cada transacción de la
  pasarela queda en su propia fila y cuenta una vez, también un pago hecho otra vez en la página de uno rechazado
  (ADR-0034, ADR-0035, ADR-0036)."
- `app/api/routers/payment.py:12`: "What the webhook answers every event it does not refuse: the gateway does not read
  it." `:22-27`: nombra los dos 400 firmados (el falso de otro tipo; el de Wompi cuya firma no cubre exactamente id,
  estado y monto) y el 200 de los demás. Texto exacto, Anexo E.
- Docstrings de `handle_event` y `_settle` (fase D), `lock_by_reference` y `holds_transaction` (fase C) y del modelo
  (fase B): Anexos.

### P9 — Lo que este ítem le pide al cliente (FE-13) y deja a la consulta completa (BE-77) (C9)

- **FE-13:** (1) un pago rechazado no cierra la página: el turista puede pagar otra vez en ella y cuenta; el estado lo da
  `GET /reservas/mias`, no la página de Wompi. (2) Si "Pagar" responde 409 después de un rechazo, puede ser que el pago
  en la página vieja ya confirmó la reserva: el cliente lee la reserva antes de mostrar un error. (3) Un pago por devolver
  no se ve en ninguna ruta de turista.
- **BE-77:** una referencia puede tener varias filas; el intento es la primera (menor `id`), y sus transacciones, las
  filas con `gateway_transaction_id`. El monto de todas es el del intento: el cobrado no se guarda (R2).

### P10 — Tus pasos (C10)

Tres rondas, abajo: la 1 (tu PostgreSQL, adaptador falso) y la 2 (Wompi con ngrok), después de la auditoría de la fase D
y antes de la E; la 3, en `develop`, después del merge y del CD.

### P11 — El texto de AGENTS §3 (C11)

Residual R1, para que lo coloque la sesión Mentor tras la última auditoría.

## Análisis del redactor

**Qué y por qué.** La causa es una condición (`payment_service.py:235`) que hace dos cosas: descarta el pago de una
referencia con resultado y deduplica el aviso repetido. Se separan: el pago cuenta en una fila nueva (B1, B2) y la
deduplicación pasa a la transacción, que ya tiene índice único.

**Orden y dependencias.** A fija la regla que citan los docstrings. B abre el esquema (sin B, la fila nueva de D choca con
el índice único de la referencia: es el RED de D sobre la base). C da al servicio la búsqueda y el bloqueo de la primera
fila; sin C, D no tiene con qué deduplicar. D cambia la regla; separarla de su deduplicación dejaría un commit que cuenta
dos veces. E corrige los textos después de tus rondas 1 y 2, por si cambian algo.

**Tests que congelan algo relacionado:** `test_the_same_notice_twice_counts_once` y su gemelo de la ruta (la
deduplicación; no se tocan); `test_a_refused_attempt_keeps_the_reservation_and_the_next_one_pays_it` y
`test_a_second_approval_of_a_paid_reservation_waits_to_be_refunded` (dos referencias; no pasan por el cambio);
`test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one` (P5); `tests/test_models_schema.py` (el esquema);
`tests/test_migration_chain.py` (una cabeza); `tests/test_payment_repository.py:127` (el `FOR UPDATE`).

**Riesgos.** (1) La deduplicación concurrente: tu ronda 1. (2) La garantía que la base deja de dar (P1): un código que
añadiera filas sin copiar la reserva no lo frenaría nadie; hoy solo hay un sitio que las añade, con tests. (3) La
ampliación del límite de ADR-0035, punto 7 (P7). (4) La bajada con referencias repetidas falla a propósito.

**Qué NO se toca:** `app/adapters/`, `start_payment`, `app/schemas/`, `app/main.py`, las rutas y sus códigos (salvo el 409
del aviso alterado, P3), `alembic/versions/b16d2a7c4e91_payment_attempts.py`, `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md`
y `docs/backlog.md`.

## Regla de alcance

**Sí:** los 15 archivos de las fases, con el texto de los Anexos. **No:** lo de la lista anterior; registrar descartes
(BE-90); contrastar avisos con Wompi (BE-89); devolver dinero (BE-71); la consulta completa (BE-77); el cliente (FE-13);
reaplicar avisos pasados (R3).

## Fases

En orden, un commit por fase, con la compuerta completa en 0 antes de cada uno. Cada fase aplica su Anexo (el bloque
`diff`, copiado a un archivo fuera del repositorio, sin las dos líneas de la cerca, con `git apply`) o lo transcribe: el
resultado es el mismo byte a byte. La línea `Co-Authored-By` es la que dicte el sistema al ejecutar. Ningún commit lleva `!`.

### Fase A — ADR-0036 y las líneas de estado de ADR-0034 y ADR-0035 (la más pequeña)
- **Archivos (3):** `docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md` (nuevo),
  `docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md`,
  `docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md`.
- **Cambios exactos:** Anexo A. **Antes del commit, `<fecha>` se sustituye en los tres** por la fecha de aprobación de
  este plan, como `D mmm AAAA`. Si al aprobar cambias una propuesta, el ADR se enmienda antes que el código.
- **Tests (RED primero):** ninguno de código. RED (medido): `ls docs/adr/0036-*` no encuentra nada y
  `grep -c "ADR-0036" docs/adr/0034-*.md docs/adr/0035-*.md` da 0 y 0; GREEN: el archivo existe, 1 y 2, y
  `grep -c "<fecha>"` en los tres da 0.
- **Criterio de aceptación:** compuerta en 0 (medida con `--no-tests`: la suite no cambia, 1517 tests); de ADR-0034 y
  ADR-0035 solo cambia su línea de estado.
- **Fuera de alcance:** el resto de ADR-0034 y ADR-0035; `AGENTS.md`; `docs/CONTEXT.md`.
- **Commit:**
  ```
  docs(adr): add ADR-0036, one row per gateway transaction

  ADR-0034 counted the first result of each attempt, because Wompi
  would not take a reference twice. David measured that it does after
  a refusal: the tourist pays, the app answers 200 and keeps nothing,
  and the reservation expires (BE-91).

  - docs/adr/0036-...: each transaction of the gateway is a row of its
    own and counts once; an approval on a refused reference counts as
    any other; the repeated notice is found by its transaction.
  - docs/adr/0034-... and 0035-...: their status lines say which
    sentences are superseded.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — Una referencia puede tener varias filas
- **Archivos (5):** `alembic/versions/b91e4a7c2d68_payment_attempts_one_row_per_transaction.py` (nuevo),
  `app/models/payment.py`, `tests/test_migration_payment_reference.py` (nuevo), `tests/test_models_schema.py`,
  `tests/test_payment_repository.py`.
- **Cambios exactos:** Anexo B. `reference` sin `unique=True`; la migración cambia el índice y no toca filas; el
  docstring del modelo dice una fila por transacción.
- **Tests (RED primero):** 8 de la migración (las filas de tu base sobreviven la ida; los otros tres índices siguen
  únicos; una segunda transacción de una referencia rechazada se guarda; una transacción repetida, no; la vuelta; la
  vuelta rechazada sin borrar filas; el SQL de PostgreSQL de ida y de vuelta), el test reescrito y uno nuevo del
  repositorio, y los dos literales del esquema. RED medido: `5 failed, 33 passed, 6 errors`.
  `test_add_lets_the_transaction_index_refuse_a_transaction_stored_twice` pasa ya en RED: protege lo que no cambia.
- **Criterio de aceptación:** compuerta en 0, 1526 tests (medido); `alembic heads` da `b91e4a7c2d68 (head)`.
- **Fuera de alcance:** quién crea la segunda fila (D); `b16d2a7c4e91` y sus tests.
- **Commit:**
  ```
  feat(db): let a payment reference keep one row per transaction

  Wompi takes another transaction on a reference whose first one was
  refused, and each transaction is to be kept in a row of its own
  (BE-91, ADR-0036). The unique index on reference made that row
  impossible.

  - alembic/versions/b91e4a7c2d68_...: the index on reference becomes
    a plain one with the same name; no row changes. The downgrade
    fails, and deletes nothing, if a reference already has two rows.
  - app/models/payment.py: reference is no longer unique; the
    docstring says what a row is now.
  - tests: the migration on a database that already took payments,
    its SQL for PostgreSQL, the frozen schema, and the repository test
    that asked for a repeated reference to be refused, which now asks
    the transaction's index to refuse a repeated transaction.

  Nothing writes a second row yet.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — El repositorio bloquea la primera fila y busca una transacción
- **Archivos (2):** `app/repositories/payment_repository.py`, `tests/test_payment_repository.py`.
- **Cambios exactos:** Anexo C. `lock_by_reference` con `ORDER BY id LIMIT 1` y `scalar_one_or_none()`;
  `holds_transaction(transaction_id) -> bool`, un `SELECT EXISTS` sin bloqueo.
- **Tests (RED primero):** la primera fila de una referencia con dos; el SQL de PostgreSQL (`ORDER BY`, `LIMIT`,
  `FOR UPDATE`); la transacción encontrada con cualquier referencia; no encontrada; leída sin bloqueo. RED medido: `4
  failed, 13 passed`. El primero pasa ya en RED: SQLite devuelve las filas por id sin `ORDER BY`; lo cubre el del SQL.
- **Criterio de aceptación:** compuerta en 0, 1531 tests (medido); nadie llama todavía a `holds_transaction`.
- **Fuera de alcance:** el servicio (D).
- **Commit:**
  ```
  feat(payments): find a stored gateway transaction from the repository

  Once a reference may have several rows (BE-91, ADR-0036), a notice
  has to lock always the same one, and a repeated notice has to be
  found by its transaction, not by the state of the attempt.

  - app/repositories/payment_repository.py: lock_by_reference locks
    the reference's first row, the attempt the app started;
    holds_transaction reads, without a lock, whether a transaction is
    already stored under any reference.
  - tests/test_payment_repository.py: the row, the SQL PostgreSQL
    would get, and the lookup.

  The service uses them next.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — Cuenta el pago que llega sobre una referencia con resultado
- **Archivos (3):** `app/services/payment_service.py`, `tests/test_payment_settlement.py`,
  `tests/test_payment_webhook_route.py`.
- **Cambios exactos:** Anexo D. En `_settle`, `attempt.status is not PaymentStatus.pending` sale de la condición y entra
  `holds_transaction`, después del bloqueo; con la primera fila `pending`, `UPDATE` como hoy; si no, una fila nueva y su
  `CREATE`. Docstrings de `handle_event` y `_settle`.
- **Tests (RED primero):** los 14 de P3 y P4 por el servicio y los 3 por la ruta. RED medido: `16 failed, 36 passed`;
  `test_the_same_notice_of_another_transaction_twice_counts_once` pasa ya en RED (el corte viejo también lo descartaba).
  Los dos tests de la deduplicación, sin tocar.
- **Criterio de aceptación:** compuerta en 0, 1548 tests, cobertura ≥ 99,29 % (medido 99,29 %); `payment_service.py` al
  100 %; los 9 mutantes de D mueren.
- **Fuera de alcance:** `start_payment` (P5); el intento abierto (P4 a); los textos (E).
- **Commit:**
  ```
  fix(payments): count a payment made again on a refused reference

  The webhook skipped any notice of an attempt that already had a
  result. Wompi takes another payment on a refused reference, so a
  tourist who paid again on the same page was charged and the
  reservation expired; the same condition was the only one that kept a
  repeated notice from counting twice (BE-91, ADR-0036).

  - app/services/payment_service.py: the notice locks the reference's
    first row and only then looks for its transaction, which counts
    once under any reference. While that row is pending it takes the
    result, as before; after, the transaction gets a new row of the
    same reservation, reference and amount, audited as created, and an
    approval confirms or waits to be refunded as any other.
  - tests: the cases of ADR-0036 through the service and the route,
    and the order of the reads PostgreSQL would get.

  A notice whose transaction is stored under another reference, which
  only an altered one can be, now answers 200 instead of 409.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — Los README y el docstring del webhook dicen qué avisos responden 400
- **Precondición:** tus rondas 1 y 2 están en la bitácora y ninguna quedó detenida.
- **Archivos (3):** `README.md`, `README.es.md`, `app/api/routers/payment.py`.
- **Cambios exactos:** Anexo E (P8). En el `.py`, solo docstrings.
- **Tests (RED primero):** ninguno nuevo. RED (medido): `grep -c "Every signed notice answers 200\|Todo aviso firmado
  responde 200" README.md README.es.md` da 1 y 1, y `grep -c "every event the gateway signed"
  app/api/routers/payment.py` da 1; GREEN: 0, 0 y 0.
- **Criterio de aceptación:** compuerta en 0, 1548 tests; "Verificación final" completa.
- **Fuera de alcance:** `AGENTS.md` (R1); los adaptadores.
- **Commit:**
  ```
  docs(readme): say which payment notices answer 400

  Both README and the webhook's docstring said that every signed
  notice answers 200, and two signed ones answer 400: the fake
  gateway's of another kind, and a Wompi payment's whose signature
  does not cover exactly its id, its status and its amount (BE-91,
  from the audit of BE-27 F). The behaviour is the decided one; the
  sentence was wrong.

  - README.md and README.es.md: the 400, the 200, and that a payment
    made again on a refused page counts (ADR-0036).
  - app/api/routers/payment.py: the same, in the OpenAPI document.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David (`cmd`, tres rondas)

**Cuándo:** 1 y 2, tras la auditoría de la fase D y antes de la E; 3, tras el merge y el CD. **Dónde:** las ventanas se
abren en `C:\projects\ecotur-asoprado`; la 1 es la de los comandos, la 2 la de la aplicación y la 3 la del túnel. Un
comando por bloque y cada `set` en el suyo. **Detiene la ronda solo lo que va en negrita.** Las salidas van a la bitácora,
sin llaves, claves ni tokens; las capturas, después de `cls`.

**Medido por este plan:** las líneas de `alembic` (sobre SQLite), lo que hace la aplicación (en la suite) y la frase del
OpenAPI de 3.1. **De memoria:** las salidas de `docker`, `psql` (macro `Q`), `fc`, `findstr`, `netstat`, `timeout` y
`start /b`, que `start /b` lance las dos peticiones a la vez, lo que muestra Wompi y lo de ngrok. Los bloques de `Q`,
entrar, firmar un aviso y abrir la página repiten los de BE-16 y BE-27, que ya corriste.

### Ronda 1 — Tu PostgreSQL, con el adaptador falso

**1.1 — La aplicación y el contenedor ven la misma base (ventana 1).** Este no imprime nada; define `Q`:

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

```cmd
venv\Scripts\python.exe -m alembic current
```

Esperado (medido en SQLite): la última línea, `b16d2a7c4e91`, sin `(head)`: la cabeza del código ya es `b91e4a7c2d68`.

```cmd
Q "SELECT version_num FROM alembic_version;"
```

Esperado: ` b16d2a7c4e91` y `(1 row)`. **Si no dicen lo mismo, se detiene:** la aplicación habla con otra base (¿el 5433?).

**1.2 — Las filas antes de migrar.** Este no imprime nada: guarda las filas de `payment_attempts` en un archivo.

```cmd
docker exec ecotur_postgres psql -U postgres -d ecotur_db -At -c "SELECT * FROM payment_attempts ORDER BY id;" > "%TEMP%\filas-antes.txt"
```

```cmd
Q "SELECT id, status, refund_due FROM payment_attempts WHERE id IN (8, 9) ORDER BY id;"
```

Esperado: ` 8 | declined | f` y ` 9 | pending | f`. Si no, anótalo: no detiene.

**1.3 — Subir.**

```cmd
venv\Scripts\python.exe -m alembic upgrade head
```

Esperado (medido en SQLite): `Running upgrade b16d2a7c4e91 -> b91e4a7c2d68, payment_attempts: one row per
transaction, so a reference may have several (BE-91)`.

```cmd
Q "SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'payment_attempts' ORDER BY indexname;"
```

Esperado: cinco filas. `ix_payment_attempts_reference` con `CREATE INDEX`, **sin** `UNIQUE`;
`ix_payment_attempts_gateway_transaction_id`, `uq_payment_attempt_one_kept_approval` y `uq_payment_attempt_one_pending`
con `CREATE UNIQUE INDEX`; y `payment_attempts_pkey`. **Si el de la referencia sigue `UNIQUE`, o el de la transacción ya
no lo es, se detiene.** Este no imprime nada: guarda las filas otra vez.

```cmd
docker exec ecotur_postgres psql -U postgres -d ecotur_db -At -c "SELECT * FROM payment_attempts ORDER BY id;" > "%TEMP%\filas-subida.txt"
```

```cmd
fc "%TEMP%\filas-antes.txt" "%TEMP%\filas-subida.txt"
```

Esperado: `FC: no differences encountered`. **Si difieren, se detiene.**

**1.4 — Bajar y volver a subir.**

```cmd
venv\Scripts\python.exe -m alembic downgrade -1
```

Esperado (medido en SQLite): `Running downgrade b91e4a7c2d68 -> b16d2a7c4e91, payment_attempts: one row per
transaction, so a reference may have several (BE-91)`. **Si falla, se detiene:** una referencia ya tiene dos filas.
Repite el `Q` de `pg_indexes` de 1.3: el de la referencia vuelve a `CREATE UNIQUE INDEX`. Este no imprime nada:

```cmd
docker exec ecotur_postgres psql -U postgres -d ecotur_db -At -c "SELECT * FROM payment_attempts ORDER BY id;" > "%TEMP%\filas-bajada.txt"
```

```cmd
fc "%TEMP%\filas-antes.txt" "%TEMP%\filas-bajada.txt"
```

Esperado: `FC: no differences encountered`. **Si difieren, se detiene.**

```cmd
venv\Scripts\python.exe -m alembic upgrade head
```

Esperado: la línea de 1.3.

```cmd
venv\Scripts\python.exe -m alembic check
```

Esperado (medido en SQLite): `No new upgrade operations detected.` **Si lista alguna operación, se detiene.**

**1.5 — La aplicación, un paquete y un turista.** El `.env` no cambia en esta ronda:

```cmd
findstr /b "PAYMENT_GATEWAY=" .env
```

Esperado: `PAYMENT_GATEWAY=fake`, una vez. **Si dice otra cosa, se detiene.** Ventana 2 (abierta hasta 1.7):

```cmd
netstat -ano | findstr :8001
```

Esperado: ninguna línea.

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

Esperado: `Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)`. Ventana 1:

```cmd
set BASE=http://127.0.0.1:8001
```

```cmd
Q "SELECT id, base_price FROM tourist_services WHERE is_available AND deleted_at IS NULL AND availability_mode = 'always' ORDER BY id LIMIT 1;"
```

Esperado: una fila. Anota el id y el precio por 100, sin decimales (45200.00 → `4520000`):

```cmd
set PKG=pegue-el-id
```

```cmd
set CENTS=pegue-los-centavos
```

T1, un turista activo sin reservas sin pagar, con estos cinco (la clave se escribe en la pregunta):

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
curl -s %BASE%/usuarios/login -H "Content-Type: application/json" -d "%J%"
```

```cmd
set CLAVE=
```

Esperado del `curl`: `{"access_token":"eyJ…","token_type":"bearer"}`. Copia el valor, sin comillas, en `set T1=…`; no imprime
nada.

```cmd
echo [%T1:~0,3%]
```

Esperado: `[eyJ]`. Dura 30 minutos: ante un 401, se repite. Luego `cls`. La línea que firma un aviso con el secreto del
`.env` (los cuatro `set` no imprimen nada; el secreto no sale de Python):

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

**1.6 — Un rechazo y, sobre la misma referencia, dos avisos iguales de un pago aprobado, a la vez.** T1 reserva el 15
mar 2027:

```cmd
set J={\"service_id\": %PKG%, \"reservation_date\": \"2027-03-15\"}
```

```cmd
curl -s %BASE%/reservas/ -H "Authorization: Bearer %T1%" -H "Content-Type: application/json" -d "%J%"
```

Esperado: la reserva, `"status":"pending"`. Si responde 409, T1 tiene una reserva sin pagar o dejó vencer demasiadas:
usa otro turista. Anota **solo el número** de su `"id"`:

```cmd
set R=pegue-el-numero
```

```cmd
curl -s -X POST %BASE%/reservas/%R%/pagos -H "Authorization: Bearer %T1%"
```

Esperado: un JSON con `"reference":"…"`, de 32 caracteres. Anótala:

```cmd
set REF=pegue-la-referencia
```

El aviso del rechazo, en un archivo (no imprime nada; sin espacio antes de `>`):

```cmd
echo {"event":"transaction.updated","data":{"transaction":{"id":"pg91-%R%-r","reference":"%REF%","status":"DECLINED","amount_in_cents":%CENTS%,"payment_method_type":"CARD"}}}> "%TEMP%\rechazo.json"
```

```cmd
venv\Scripts\python.exe -c "%C%" "%TEMP%\rechazo.json" > "%TEMP%\firma-r.txt"
```

```cmd
set /p FR=<"%TEMP%\firma-r.txt"
```

```cmd
curl -s %BASE%/pagos/eventos -H "X-Event-Checksum: %FR%" --data-binary "@%TEMP%\rechazo.json"
```

Esperado: `{"success":true,"message":"Evento recibido."}`. **Si es `{"detail":…}`, se detiene** (la firma o el archivo:
`--data-binary` lo manda tal cual). El aviso del pago aprobado, con otra transacción y la misma referencia:

```cmd
echo {"event":"transaction.updated","data":{"transaction":{"id":"pg91-%R%-a","reference":"%REF%","status":"APPROVED","amount_in_cents":%CENTS%,"payment_method_type":"CARD"}}}> "%TEMP%\aprobado.json"
```

```cmd
venv\Scripts\python.exe -c "%C%" "%TEMP%\aprobado.json" > "%TEMP%\firma-a.txt"
```

```cmd
set /p FA=<"%TEMP%\firma-a.txt"
```

Los dos a la vez, cada respuesta en su archivo:

```cmd
start /b curl -s -o "%TEMP%\r1.txt" %BASE%/pagos/eventos -H "X-Event-Checksum: %FA%" --data-binary "@%TEMP%\aprobado.json" & curl -s -o "%TEMP%\r2.txt" %BASE%/pagos/eventos -H "X-Event-Checksum: %FA%" --data-binary "@%TEMP%\aprobado.json"
```

```cmd
timeout /t 3 /nobreak >nul & type "%TEMP%\r1.txt" "%TEMP%\r2.txt"
```

Esperado: dos veces `{"success":true,"message":"Evento recibido."}`. **Si alguna es `{"detail":…}`, se detiene:** anota
cuál; un 409 sería el índice rechazando al segundo (P2).

```cmd
Q "SELECT id, status, gateway_transaction_id, refund_due FROM payment_attempts WHERE reference = '%REF%' ORDER BY id;"
```

Esperado: dos filas, `declined | pg91-…-r | f` y `approved | pg91-…-a | f`. **Si hay tres, se detiene:** el aviso contó
dos veces.

```cmd
Q "SELECT status FROM reservations WHERE id = %R%;"
```

Esperado: `confirmed`. **Si no, se detiene.**

```cmd
Q "SELECT entity_name, action, count(*) FROM audit_logs WHERE performed_by = 'system' AND ((entity_name = 'Reservation' AND entity_id = '%R%') OR (entity_name = 'PaymentAttempt' AND entity_id IN (SELECT id::text FROM payment_attempts WHERE reference = '%REF%'))) GROUP BY entity_name, action ORDER BY entity_name, action;"
```

Esperado: `PaymentAttempt | CREATE | 1`, `PaymentAttempt | UPDATE | 1` y `Reservation | UPDATE | 1`. **Si alguna cuenta es
2, se detiene.**

**1.7 — Fin de la ronda 1.** `Ctrl+C` en la ventana 2. Este no imprime nada; borra los archivos de la ronda:

```cmd
del "%TEMP%\filas-*.txt" "%TEMP%\rechazo.json" "%TEMP%\aprobado.json" "%TEMP%\firma-*.txt" "%TEMP%\r1.txt" "%TEMP%\r2.txt"
```

### Ronda 2 — Wompi, en su entorno de pruebas, con ngrok

**2.1 — El `.env`, a mano.** Las tres llaves de Sandbox siguen ahí desde BE-27 (con `fake` no se miran). Cambia o pon,
una vez cada una:

```
PAYMENT_GATEWAY=wompi
RESERVATION_PAYMENT_MINUTES=10
UNPAID_RESERVATIONS_LIMIT=20
```

```cmd
findstr /b "PAYMENT_GATEWAY= RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT=" .env
```

Esperado: esas tres líneas, una vez cada una. Los tres siguientes no enseñan la llave:

```cmd
findstr /b "WOMPI_PUBLIC_KEY=pub_test_" .env >nul && echo publica-de-prueba
```

```cmd
findstr /b "WOMPI_INTEGRITY_SECRET=test_integrity_" .env >nul && echo integridad-de-prueba
```

```cmd
findstr /b "WOMPI_EVENTS_SECRET=test_events_" .env >nul && echo eventos-de-prueba
```

Esperado: el texto de cada `echo`. **Si uno no imprime nada, se detiene:** falta la llave, es otra o es de Producción.
Ventana 2: el comando de uvicorn de 1.5 (con `netstat` antes). Ventana 1:

```cmd
venv\Scripts\python.exe -c "from app.core.config import get_settings as s; print(s().payment_gateway)"
```

Esperado: `wompi`.

**2.2 — El túnel (ventana 3, abierta hasta 2.8).**

```cmd
ngrok http 8001
```

Esperado: `Forwarding  https://<tu dominio> -> http://localhost:8001`. Ventana 1:

```cmd
set TUNEL=https://pegue-el-dominio
```

```cmd
curl -s -X POST %TUNEL%/pagos/eventos
```

Esperado: `{"detail":"El evento de pago no es válido."}`. **Si sale otra cosa, se detiene:** el túnel no llega.

**2.3 — La URL de eventos.** En el panel de Wompi, **con la franja "Estás en Sandbox" a la vista:** hoy apunta a la Web App
de `develop`. Cámbiala a `https://<tu dominio>/pagos/eventos` y guarda. La devuelves en 2.8.

**2.4 — La línea que abre la página de pago** (los dos `set` no imprimen nada):

```cmd
set O=import json, sys, webbrowser as w
```

```cmd
set O=%O%; w.open(json.load(open(sys.argv[1]))['checkout_url'])
```

T1 entra otra vez (los cinco bloques de 1.5 y `set T1=…`; luego `echo [%T1:~0,3%]` y `cls`).

**2.5 — Tu paso 2.5b, otra vez: rechazo y pago aprobado en la misma página.** T1 reserva el 16 mar 2027 (`set J=` de
1.6 con `2027-03-16`, el `curl` de reservar y `set R=…`). Este no imprime nada:

```cmd
curl -s -o "%TEMP%\p1.txt" -X POST %BASE%/reservas/%R%/pagos -H "Authorization: Bearer %T1%"
```

```cmd
venv\Scripts\python.exe -c "%O%" "%TEMP%\p1.txt"
```

Paga con la tarjeta que **rechaza** (de "Datos de prueba en Sandbox"); en "Pago rechazado", vuelve atrás en el navegador
y paga con la que **aprueba**. Espera a ver en el inspector (`http://localhost:4040`) dos `POST /pagos/eventos` con `200 OK`.

```cmd
Q "SELECT id, reference, status, refund_due FROM payment_attempts WHERE reservation_id = %R% ORDER BY id;"
```

Esperado: dos filas **con la misma referencia**, `declined | f` y `approved | f`.

```cmd
Q "SELECT status FROM reservations WHERE id = %R%;"
```

Esperado: `confirmed`. **Si sigue `pending` con los dos avisos en `200 OK`, se detiene.** Si un aviso recibió `400`,
también se detiene: la línea que da la causa es la de BE-27 (su paso 2.6). La consulta de auditoría de 1.6, con
`set REF=` y la referencia de esas filas: `CREATE | 1`, `UPDATE | 1` y `Reservation | UPDATE | 1`.

**2.6 — El mismo aviso otra vez.** En el inspector, sobre el `POST` del pago aprobado, "Replay". Esperado: `200 OK`, y la
primera consulta de 2.5 sigue con dos filas. **Si da tres, o el `Replay` recibe un 409, se detiene.**

**2.7 — Con un intento nuevo abierto, y pagar en la página vieja.** T1 reserva el 17 mar 2027 (como en 2.5), guarda
`p1.txt`, abre la página y paga con la que **rechaza**; espera su `200 OK` en el inspector. "Pagar" otra vez; no
imprime nada:

```cmd
curl -s -o "%TEMP%\p2.txt" -X POST %BASE%/reservas/%R%/pagos -H "Authorization: Bearer %T1%"
```

Vuelve atrás en la primera página y paga con la que **aprueba**. La primera consulta de 2.5: tres filas, la referencia 1
`declined`, la 2 `pending` y otra vez la 1 `approved`, las tres con `f`; la reserva, `confirmed`. **Si la reserva no
queda `confirmed`, se detiene.**

```cmd
curl -s -i -X POST %BASE%/reservas/%R%/pagos -H "Authorization: Bearer %T1%"
```

Esperado: `HTTP/1.1 409 Conflict`. Paga también la página nueva, con la que aprueba:

```cmd
venv\Scripts\python.exe -c "%O%" "%TEMP%\p2.txt"
```

La primera consulta de 2.5: la fila de la referencia 2, `approved | t`. **Si sale `approved | f`, o el aviso recibió un
409, se detiene.** Ese pago es por devolver, a mano, en el panel de Sandbox: no se cobró a nadie.

**2.8 — Volver a una página rechazada con el plazo vencido (A2, sin ver).** En el `.env`,
`RESERVATION_PAYMENT_MINUTES=3`; `Ctrl+C` en la ventana 2 y el comando de uvicorn.

```cmd
findstr /b "RESERVATION_PAYMENT_MINUTES=" .env
```

Esperado: `RESERVATION_PAYMENT_MINUTES=3`, una vez. T1 reserva el 18 mar 2027, abre la página y paga con la que
rechaza. Espera a que la cuenta atrás termine, vuelve atrás e intenta pagar con la que aprueba. **Anota** el texto
literal. Ningún resultado detiene: si Wompi cobra, la primera consulta de 2.5 y la de la reserva dicen qué hizo la
aplicación (ADR-0034, punto 8: revive si la fecha está libre).

**2.9 — Fin de la ronda 2.** `Ctrl+C` en las ventanas 3 y 2. **En el panel, con la franja de Sandbox a la vista, la URL
de eventos vuelve a la de `develop`:**
`https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net/pagos/eventos`. En el `.env`:
`PAYMENT_GATEWAY=fake`, `RESERVATION_PAYMENT_MINUTES=30` y `UNPAID_RESERVATIONS_LIMIT=3`.

```cmd
findstr /b "PAYMENT_GATEWAY= RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT=" .env
```

Esperado: esas tres líneas, una vez cada una. Este no imprime nada; borra los archivos de la ronda:

```cmd
del "%TEMP%\p1.txt" "%TEMP%\p2.txt"
```

### Ronda 3 — `develop`, después del merge y del CD

**3.1 — Corre el código nuevo** (ventana 1). Este no imprime nada el segundo:

```cmd
set BASE=https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net
```

```cmd
curl -s -o "%TEMP%\api.json" %BASE%/openapi.json
```

```cmd
venv\Scripts\python.exe -c "import sys; print('of another kind' in open(sys.argv[1], encoding='utf-8').read())" "%TEMP%\api.json"
```

Esperado: `True` (medido en la copia; con el código de hoy, `False`). **Si da `False` o un error, se detiene:** el CD no
terminó o la migración falló y la aplicación no arrancó.

**3.2 — Un rechazo y un pago aprobado en la misma página.** Con un turista de `develop` (los cinco bloques de entrar de
1.5, con `%BASE%` de 3.1, y `set T1=…`) y un paquete activo (`set PKG=` y su id, de `GET /servicios/`): los dos `set` de
2.4 y, de 2.5, el de reservar con una fecha libre, el de `p1.txt` y el que abre la página; la tarjeta que rechaza, atrás,
la que aprueba. Después:

```cmd
curl -s %BASE%/reservas/mias -H "Authorization: Bearer %T1%"
```

Esperado: esa reserva, `"status":"confirmed"`; en el "Debugger" del panel, los dos avisos entregados. **Si sigue `pending`
tras unos minutos, se detiene.**

```cmd
del "%TEMP%\api.json" "%TEMP%\p1.txt"
```

## Verificación final

En la raíz, tras la fase E. Los números 1 a 13 se midieron en la copia final y cuentan los textos que dictan los
Anexos; los 14 a 16 necesitan los commits.

```bash
# 1. La causa: el corte por estado del intento (patrón 1; era 1) → 0
grep -n "attempt.status is not PaymentStatus.pending" app/services/payment_service.py
# 2. La deduplicación por transacción (era 0) → 3: su definición, su mención en lock_by_reference y su llamada
grep -rn "holds_transaction" app --include=*.py
# 3. gateway_transaction_id en app (patrón 2; eran 3) → 5: modelo 2, repositorio 1, servicio 2
grep -rn "gateway_transaction_id" app --include=*.py
# 4. La regla escrita (patrón 3; eran 5) → 8: router 1, repositorio 1, servicio 2, AGENTS 1 (R1),
#    CONTEXT 1 (cierre), ADR-0034 1 (aceptado, no se edita) y ADR-0036 1 (la cita)
grep -rn "cuenta el primer resultado\|already has its result\|arrives twice\|counts once\|is applied once" app AGENTS.md docs/CONTEXT.md docs/adr --include=*.py --include=*.md
# 5. Las frases desmentidas: en ADR-0034, 3, como antes; ADR-0036 las cita → 3
grep -n "Wompi no$\|deja usar dos veces una referencia\|el turista no puede" docs/adr/0034-*.md
grep -c "deja usar dos veces una referencia\|el turista no puede" docs/adr/0036-*.md
# 6. El 200 de "todo aviso firmado" en los README (patrón 5; eran 2) → 0
grep -n "Every signed notice answers 200\|Todo aviso firmado responde 200" README.md README.es.md
# 7. Lo mismo en el router (patrón 6; era 1) → 0
grep -n "Every event the gateway signed\|every event the gateway signed" app/api/routers/payment.py
# 8. Los dos 400 firmados siguen (patrón 7) → 2 y 1, como antes
grep -n 'Literal\["transaction.updated"\]\|_Event.model_validate_json' app/adapters/fake_payment_gateway.py
grep -n "!= _DECIDES_THE_PAYMENT" app/adapters/wompi_payment_gateway.py
# 9. Lectores de refund_due y del estado (patrón 8; eran 14) → 15: sale el corte; entran la columna de la fila
#    nueva y la rama de la primera fila, en el servicio
grep -rn "refund_due\|PaymentStatus.pending" app alembic --include=*.py
# 10. Tests que mandan otra transacción al mismo intento (patrón 9; eran 4) → 27
grep -rn "transaction_id=\"" tests --include=*.py
# 11. Una cabeza → b91e4a7c2d68 (head)
./venv/Scripts/python.exe -m alembic heads
# 12. Ninguna fecha sin poner → 0, 0 y 0 (en la copia, 1, 1 y 1: la fase A la pone)
grep -c "<fecha>" docs/adr/0034-*.md docs/adr/0035-*.md docs/adr/0036-*.md
# 13. Ninguna llave de Wompi → 0
grep -rnE "(pub|prv)_(test|prod)_[A-Za-z0-9]{12,}|(test|prod)_(events|integrity)_[A-Za-z0-9]{12,}" app tests docs README.md README.es.md .env.example conftest.py
# 14. Los archivos del ítem → 15
git diff --name-only ea7cd02..HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 15. Nada fuera del alcance → vacío
git diff --name-only ea7cd02..HEAD -- app/adapters app/schemas app/core app/cli app/main.py pyproject.toml constraints.txt .env.example conftest.py AGENTS.md docs/CONTEXT.md docs/PLAN.md docs/backlog.md
# 16. Ningún commit con ! → vacío
git log --format=%s ea7cd02..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# Compuerta → exit 0; 1548 passed; cobertura ≥ 99,29 %; 121 archivos; mypy 0 en 116; 4 kept
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

- **R1 — `AGENTS.md:119`** (C11; lo lees entero y la sesión Mentor lo coloca tras la última auditoría). Donde dice "Cada
  intento de pago es una fila de `payment_attempts`, también el rechazado", propongo: "Cada intento de pago empieza como
  una fila de `payment_attempts`, también el rechazado, y cada transacción posterior de su referencia es otra fila
  (ADR-0036)"; donde dice "y cuenta el primer resultado de cada intento", "y cuenta una vez cada transacción de la
  pasarela, también la que llega sobre un intento que ya tiene resultado"; donde dice "intento, después reserva",
  "intento (la primera fila de su referencia), después reserva"; y en el título, "(ADR-0034, ADR-0035, ADR-0036)".
- **R2 — El monto cobrado no se guarda.** `_settle` compara `event.amount` con el del intento y solo guarda `refund_due`
  (`app/services/payment_service.py`, el diccionario `settled`); un pago por devolver por otro monto no dice cuánto se
  cobró. Ya pasaba antes de este ítem. Destino: nota en las filas BE-77 y BE-71.
- **R3 — Los avisos que la aplicación ya descartó no se reaplican.** En tu base, la reserva 31 (de prueba) tiene un pago
  aprobado que nadie va a contar; en `develop`, que cobra en Sandbox desde el 21 dic, podría haber otro. Nada vuelve a
  leer avisos pasados. Destino: la sesión Mentor, en el cierre (mirar "Transacciones" del panel de Sandbox).
- **R4 — La R4 de BE-27 queda resuelta:** el aviso firmado con la transacción de otro intento responde ahora 200 (medido
  antes: 409). Destino: nota en la fila BE-89.
- **R5 — Un aviso que se descarta por su transacción tampoco deja rastro** (ningún `logging`). Destino: nota en la fila
  BE-90.
- **R6 — `docs/CONTEXT.md:244`** dice "cuenta el primer resultado de cada intento": lo pone al día la sesión Mentor en el
  cierre (D).

## Referencias

Context7 no conectó: **ninguna línea sale de Context7.** No tuve red.

- SQLAlchemy · 2.0.48 · `Select.order_by`, `limit`, `with_for_update`, `execution_options(populate_existing=True)`,
  `exists()` y `scalar_one_or_none`: conocimiento base; su SQL para PostgreSQL lo compilé con el dialecto instalado y lo
  fijan los tests · https://docs.sqlalchemy.org/en/20/core/selectable.html
- Alembic · 1.18.4 · `op.drop_index`, `op.create_index`, el modo `--sql`, `stamp`, `check` y `MigrationContext` con
  `as_sql`: conocimiento base y el patrón de los tests de migraciones del repositorio; sus salidas, medidas ·
  https://alembic.sqlalchemy.org/en/latest/ops.html
- PostgreSQL · `READ COMMITTED` y `SELECT … FOR UPDATE`: **de memoria**, sin página leída; lo mide tu ronda 1. ADR-0034
  cita "13.2. Transaction Isolation" y "13.3. Explicit Locking" en extracto.
- Wompi y ngrok: nada nuevo; lo de tus rondas repite lo de BE-27 y la adenda.

## Anexos — parches exactos de cada fase

Cada Anexo es la salida de `git diff --no-index` entre el estado anterior y el de su fase, con los archivos ya formateados
por `ruff`. Se aplica desde la raíz con `git apply <archivo>`, tras copiar el bloque a un archivo fuera del repositorio,
sin las dos líneas de la cerca (cuatro acentos graves).

### Anexo A — fase A (ADR-0036 y las líneas de estado de ADR-0034 y ADR-0035)

````diff
diff --git a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
index f3e1545..36e16a7 100644
--- a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
+++ b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
@@ -2,7 +2,10 @@
 
 - **Estado:** aceptado (David, 18 dic 2026, al aprobar el plan de BE-16). **Superado parcialmente por ADR-0035**
   (21 dic 2026): el puerto puede decir que un aviso no es de un pago, la pasarela puede ser Wompi, y la firma de Wompi
-  cubre algunos valores del cuerpo y se comprueba después de interpretarlo. El resto sigue vigente.
+  cubre algunos valores del cuerpo y se comprueba después de interpretarlo. **Y por ADR-0036** (<fecha>): una
+  referencia puede tener varias filas, una por transacción de la pasarela; cada transacción cuenta una vez, también la
+  que llega sobre una referencia que ya tiene resultado; y dos frases del punto 11 que David midió falsas. El resto
+  sigue vigente.
 - **Propuesta:** Claude, `plan-redactor` (18 dic 2026), sobre las decisiones de David en la fila BE-16 del backlog y en
   las que la citan (30 nov a 3 dic), en la adenda de la verificación (18 dic, de las 10:36 a las 11:31: A1 a A13 y B1
   a B9), las propuestas P1 a P12 del plan y la enmienda E1 del plan (18 dic, de las 14:30 a las 15:17), donde David
diff --git a/docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md b/docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md
index 43f5c42..75e1458 100644
--- a/docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md
+++ b/docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md
@@ -1,6 +1,8 @@
 # ADR-0035 — El adaptador de Wompi arma la página de pago sin llamar a nadie, y lee el aviso antes de poder darlo por bueno
 
-- **Estado:** aceptado (David, 21 dic 2026, al aprobar el plan de BE-27)
+- **Estado:** aceptado (David, 21 dic 2026, al aprobar el plan de BE-27). **Superado parcialmente por ADR-0036**
+  (<fecha>): la idempotencia de ADR-0034 que este ADR daba por vigente es la de ADR-0036, y su punto 7 alcanza también
+  a un intento que ya tiene resultado, cuyo aviso verdadero sigue contando. El resto sigue vigente.
 - **Propuesta:** Claude, `plan-redactor` (21 dic 2026), sobre las decisiones de David del 21 dic (B1 a B7 de la adenda de
   la verificación de BE-27), las propuestas P1 a P11 del plan y su enmienda E1 (21 dic, 09:37), donde David decidió
   sobre ellas y fijó la lista exacta del punto 5
diff --git a/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md b/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
new file mode 100644
index 0000000..7725e3a
--- /dev/null
+++ b/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
@@ -0,0 +1,144 @@
+# ADR-0036 — Cada transacción de la pasarela queda en su fila y cuenta una vez, también la que llega sobre una referencia que ya tiene resultado
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-91)
+- **Propuesta:** Claude, `plan-redactor` (21 dic 2026), sobre las decisiones de David del 21 dic (B1, B2 y B3 de la
+  adenda de la verificación de BE-91, de las 17:01 a las 17:47) y las propuestas P1 a P11 del plan, que David decide al
+  aprobarlo
+- **Ubicación en el repo:** `docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md`
+- **Supersede parcialmente:** ADR-0034, en estas frases:
+  1. punto 4, "**Una fila por intento**" y "que una referencia y una transacción de la pasarela se guardan una sola vez
+     (índices únicos)": una fila por transacción, y la referencia se puede repetir (puntos 2 y 3);
+  2. punto 7, "**Idempotencia:** cuenta el primer resultado final de cada intento; un intento que ya tiene resultado no
+     cambia, y su transacción no puede guardarse en otro (índice único)" (punto 4);
+  3. punto 9, "En PostgreSQL, un segundo aviso del mismo intento espera y después lo encuentra con resultado" (punto 4);
+  4. punto 10, "El resultado deja un `UPDATE` del intento", que ahora vale solo para su primera transacción (punto 7);
+  5. punto 11, "Si la pasarela avisara de otra transacción con una referencia que ya tiene resultado, tampoco: Wompi no
+     deja usar dos veces una referencia.": David midió que sí la deja, después de un rechazo (Contexto);
+  6. punto 11, "el turista no puede volver a pagar hasta que el aviso llegue o su reserva venza (leído en las páginas de
+     Wompi, sin probar)": puede, en la misma página o en la que le devuelve "Pagar" (Contexto).
+
+  Y ADR-0035, en dos:
+  7. "Lo demás de ADR-0034 sigue vigente, también para Wompi: los códigos del webhook, la idempotencia, …": la
+     idempotencia es la de este ADR;
+  8. punto 7, "y el aviso verdadero de ese intento ya no cuenta (ADR-0034, punto 7)": cuenta, en su fila (punto 8).
+
+  El resto de los dos sigue vigente. "Todo aviso firmado responde 200" (ADR-0034, punto 7) ya lo precisó ADR-0035
+  (puntos 5 y 6), no este ADR.
+- **Origen:** backlog BE-91; `docs/deuda/BE-91/verificacion.md` (y su adenda del 21 dic); `docs/deuda/BE-91/plan.md`.
+  Relación: ADR-0009 (cambiar la decisión de un ADR aceptado es un ADR nuevo), ADR-0021 (la auditoría), ADR-0030 (la
+  transacción) y ADR-0033 (el esquema).
+
+## Contexto
+
+ADR-0034 contaba el primer resultado de cada intento, y lo apoyaba en que Wompi no deja usar dos veces una referencia.
+El 21 dic, contra el entorno de pruebas de Wompi, David midió que eso vale para una referencia aprobada y no para una
+rechazada: la referencia `0c0b215eb52a45ddaa072bd28316892c` tiene una transacción declinada (11:59) y una aprobada
+(12:00). Con avisos reales por un túnel, la reserva 31 tuvo el mismo caso: su intento 8 fue rechazado a las 14:13, otro
+"Pagar" abrió el intento 9 con otra referencia, y a las 14:17 Wompi aprobó un segundo pago sobre la referencia del 8.
+La aplicación respondió 200 a los dos avisos y no escribió nada del segundo: el turista pagó, y su reserva siguió
+`pending` hasta vencer, sin un pago confirmado ni uno por devolver. Un turista llega a ese caso volviendo atrás desde
+"Pago rechazado" y pagando con otra tarjeta, o pulsando "Pagar" antes de que llegue el aviso del rechazo, que le
+devuelve el mismo intento (ADR-0034, punto 6). La misma condición que descartaba ese pago era la única que impedía
+contar dos veces un aviso repetido.
+
+## Decisión
+
+1. **Cuenta un pago aprobado que llega, con otra transacción, sobre un intento cuyo resultado era un rechazo** (David,
+   B1): confirma la reserva. Se trata como cualquier pago aprobado (ADR-0034, punto 8): confirma si la reserva todavía
+   se puede pagar, o si venció con la fecha libre y su día por delante; si no, queda `approved` y `refund_due`, y a la
+   otra reserva que tiene la fecha no se le quita. Lo mismo vale después de `voided` o de `error`. Esa lectura es de la
+   sesión Mentor, que David oyó antes de decidir y no corrigió (B1).
+2. **Una fila por transacción** (David, B2: "como es dinero, no hay de otra sino que vaya en una fila por
+   transacción"). La forma es la propuesta P1 del plan: en la misma tabla `payment_attempts`. Un intento nace como una
+   fila `pending`; su primera transacción la completa, como hasta ahora; cada transacción posterior sobre la misma
+   referencia es una fila nueva, nacida con su resultado, con la reserva, la referencia y el monto de la primera. La
+   primera fila de una referencia, la de menor `id`, es el intento que empezó la aplicación, y la única que puede estar
+   `pending`. `reference` deja de ser única: la migración `b91e4a7c2d68` cambia el índice único
+   `ix_payment_attempts_reference` por uno normal, con el mismo nombre, y no toca ninguna fila.
+3. **Qué garantiza la base, y qué decide el código.** La base sigue garantizando lo demás de ADR-0034, punto 4: que una
+   transacción de la pasarela se guarda una sola vez (`ix_payment_attempts_gateway_transaction_id`, único), que una
+   reserva conserva un solo pago aprobado, que tiene a lo sumo una fila sin resultado, que solo un pago aprobado queda
+   por devolver, que el monto es positivo y que borrar una reserva no borra sus filas. **Deja de garantizar** que una
+   referencia sea una sola fila. Lo decide el código: que una fila nueva copie la reserva, la referencia y el monto de
+   la primera, y que nazca con su resultado.
+4. **Cada transacción cuenta una vez.** El aviso bloquea la primera fila de su referencia y **solo después** busca su
+   transacción en toda la tabla (`PaymentRepository.holds_transaction`); si ya está guardada, con esa referencia o con
+   otra, no cambia nada y responde 200. Así cuenta una vez el aviso repetido, también el de una transacción posterior.
+   Dos avisos iguales a la vez, en PostgreSQL: el segundo espera al bloqueo y, cuando el primero confirma, su lectura,
+   que es una sentencia nueva, ve la fila que este guardó. Eso es de memoria (en `READ COMMITTED` cada sentencia ve lo
+   confirmado antes de empezar) y lo mide David contra su base. Si aun así el índice único rechazara la fila, el error
+   no se captura: el webhook responde 409, del manejador global de `IntegrityError`, la pasarela lo reintenta, y el
+   reintento encuentra la transacción. El orden de los bloqueos no cambia: la primera fila de la referencia, después la
+   reserva (ADR-0034, punto 9).
+5. **El intento abierto de otra referencia se queda `pending`** (propuesta P4). Cuando la reserva se confirma por la
+   referencia vieja, "Pagar" responde 409 a la reserva pagada y no lo vuelve a ofrecer; si el turista lo paga también,
+   ese pago queda `approved` y `refund_due`, como cualquier pago de una reserva ya pagada.
+6. **Iniciar un pago no cambia** (propuesta P5): sigue devolviendo el intento que espera su resultado, y creando otro,
+   con otra referencia, cuando todos tienen resultado (ADR-0034, punto 6). Lee la fila `pending`, y solo la primera de
+   una referencia puede estarlo.
+7. **Auditoría** (propuesta P6; ADR-0021). La primera transacción de un intento deja, como hasta ahora, un `UPDATE` de
+   autor `system` con lo que cambió. Una posterior deja un `CREATE` de su fila, de autor `system`, con lo guardado:
+   `reservation_id`, `reference`, `status`, `amount`, `gateway_transaction_id`, `payment_method`, `settled_at` y
+   `refund_due`. Si confirma la reserva, deja además su `UPDATE`, como cualquier confirmación.
+8. **ADR-0035, punto 7, con esta regla.** Un aviso real y firmado al que se le cambia la referencia, o se le recorta el
+   id, podía cerrar solo un intento abierto; desde este ADR puede caer también sobre uno que ya tiene resultado, y deja
+   en él una fila con una transacción que no existe: `approved` y por devolver si el aviso era de un pago aprobado,
+   porque su monto no es el del intento, o con su mismo resultado si no lo era. Lo acota lo mismo que antes: el aviso
+   viaja por HTTPS de Wompi a la aplicación, una transacción se guarda una vez (un aviso que conserva su id, con
+   cualquier referencia, no cuenta otra vez), y un pago solo confirma si su monto es el del intento. A cambio, el aviso
+   verdadero de ese intento ya no se pierde: es otra transacción, y cuenta. Quien devuelva a mano un pago por devolver,
+   hasta `(backlog BE-71)`, lo contrasta con el panel de Wompi. Cerrar el límite es `(backlog BE-89)`. Es una ampliación
+   del límite que David aceptó (ADR-0035, punto 7); la sesión Mentor le dijo que lo aceptaba dentro de él (17:26), y
+   David lo decide al aprobar el plan.
+9. **Límites declarados.** Lo concurrente (dos avisos a la vez, el bloqueo, la lectura después de él) no se ve en la
+   suite, que corre sobre SQLite: lo prueba David contra PostgreSQL. Bajar la migración con una referencia de dos filas
+   falla y no borra ninguna: para bajarla hay que decidir antes qué hacer con esas filas. Un cambio posterior del
+   resultado de **la misma** transacción sigue sin aplicarse (ADR-0034, punto 11): es la misma transacción. Sin ver, de
+   la adenda de BE-91: qué hace Wompi con una referencia cuya primera transacción sigue `PENDING`, un pago enviado justo
+   antes del plazo y aprobado después, y volver a una página rechazada con el plazo vencido.
+
+## Consecuencias
+
+- **Ninguna ruta ni ningún cuerpo cambian** (ADR-0025). El webhook responde 200 a un aviso cuya transacción ya está
+  guardada con otra referencia: antes, el índice único lo rechazaba y respondía 409. Ese aviso solo sale de uno
+  alterado, y ADR-0034, punto 7, ya decía 200 para el repetido.
+- **Una migración sobre una tabla con filas,** que no las cambia. El CD la corre en `develop` (`alembic upgrade head`).
+- **Una reserva puede tener más filas que intentos,** y una referencia más de una. Quien las lea (la consulta completa
+  de una reserva, `(backlog BE-77)`) distingue el intento, la primera fila de cada referencia, de sus transacciones.
+- **Un pago por devolver puede venir de un segundo pago en la misma página,** además de los casos de ADR-0034, punto 8.
+- El aviso de un pago que la aplicación ya descartó antes de este ADR no se aplica solo: nada vuelve a leer avisos
+  pasados.
+
+## Alternativas consideradas
+
+1. **En la misma fila: el pago nuevo pisa el resultado anterior, que queda solo en la auditoría.** No elegida: la
+   descartó David (B2), contra la recomendación de la sesión Mentor, porque es dinero. No medida.
+2. **Una tabla de transacciones, hija del intento** (la forma (b) de C1). No elegida. Garantiza más: la referencia sigue
+   única, y cada transacción cuelga de su intento por una clave. Pero mueve cuatro columnas y dos reglas de la base a la
+   tabla nueva, copia las filas en la subida y en la bajada, y en SQLite pide reconstruir las dos tablas en orden.
+   Medida: la migración conserva las filas de ida y vuelta, y la bajada falla con dos transacciones en un intento; el
+   esquema solo, sin cambiar el servicio, rompe 49 pruebas de 7 archivos, y 13 líneas de `app/` fuera de los modelos
+   leen o escriben las columnas que se mueven.
+3. **Dejar que el índice único detecte el aviso repetido y capturar su error** (sin leer la transacción). No elegida:
+   pasa la suite, pero cualquier otra regla que la base rechace se tomaría también por un aviso repetido, y el pago se
+   perdería respondiendo 200, que es el defecto de BE-91. Medida con un error sembrado.
+4. **Comparar la transacción solo con la fila bloqueada.** No elegida: el aviso repetido de una transacción posterior no
+   coincide con la primera fila y choca con el índice único. Medida.
+5. **Cerrar como `voided` el intento abierto de otra referencia cuando la reserva se confirma.** No elegida: `voided` es
+   un resultado de la pasarela que la pasarela no dio; el dinero acaba igual si el turista lo paga; y escribir esa fila
+   después de bloquear la reserva invierte el orden de bloqueos frente a un aviso de ese intento (de memoria: dos
+   transacciones que se esperan la una a la otra). Medida en la suite; el bloqueo cruzado, no.
+6. **Un addendum a ADR-0034.** No elegida: cambia decisiones de un ADR aceptado (ADR-0009, punto 3).
+
+## Evidencia
+
+- Bitácora del 21 dic 2026, **en extracto** (rondas 1 y 2 de BE-27: el paso 1.4 y los pasos 2.5 y 2.5b), leída el 21
+  dic 2026 por quien redactó este ADR: las dos transacciones de la referencia `0c0b…892c`, la página que responde "La
+  referencia ya ha sido usada" sobre una referencia aprobada, y la reserva 31 con sus intentos 8 y 9.
+- La verificación de BE-91 (21 dic 2026), leída entera: la sonda de seis casos con el adaptador falso, sobre la base de
+  la suite.
+- El plan de BE-91, "Qué medí y qué no": la suite con los casos de este ADR, los mutantes de cada regla, las
+  alternativas 2 a 5 y la migración en SQLite y en el SQL que Alembic escribe para PostgreSQL sin base.
+- ADR-0034 y ADR-0035, leídos enteros el 21 dic 2026. Ninguna página de Wompi ni de PostgreSQL se leyó para este ADR:
+  lo que dice de PostgreSQL es de memoria, y lo comprueba David.
+- Pasos de David contra PostgreSQL y contra el entorno de pruebas de Wompi, en la bitácora del día en que los corre.
````

### Anexo B — fase B (una referencia, varias filas)

````diff
diff --git a/alembic/versions/b91e4a7c2d68_payment_attempts_one_row_per_transaction.py b/alembic/versions/b91e4a7c2d68_payment_attempts_one_row_per_transaction.py
new file mode 100644
index 0000000..98a02ca
--- /dev/null
+++ b/alembic/versions/b91e4a7c2d68_payment_attempts_one_row_per_transaction.py
@@ -0,0 +1,44 @@
+"""payment_attempts: one row per transaction, so a reference may have several (BE-91)
+
+Revision ID: b91e4a7c2d68
+Revises: b16d2a7c4e91
+Create Date: 2026-12-21 18:00:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b91e4a7c2d68'
+down_revision: Union[str, Sequence[str], None] = 'b16d2a7c4e91'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+
+def upgrade() -> None:
+    """Lets a reference have several rows: one per transaction of the gateway (ADR-0036).
+
+    The gateway takes another transaction on a reference whose first one was refused, and
+    each transaction is kept in a row of its own. The unique index on reference becomes a
+    plain one, with the same name, which the lookups by reference keep using. Every other
+    index and CHECK stays, the unique one on the gateway's transaction among them: a
+    transaction is still stored once. No row changes.
+    """
+    op.drop_index('ix_payment_attempts_reference', table_name='payment_attempts')
+    op.create_index(
+        'ix_payment_attempts_reference', 'payment_attempts', ['reference'], unique=False
+    )
+
+
+def downgrade() -> None:
+    """Makes the reference unique again, as b16d2a7c4e91 created it.
+
+    It does not delete a row to get there: if a reference has two, creating the index fails,
+    and on PostgreSQL the whole downgrade is undone, since its DDL is transactional.
+    """
+    op.drop_index('ix_payment_attempts_reference', table_name='payment_attempts')
+    op.create_index(
+        'ix_payment_attempts_reference', 'payment_attempts', ['reference'], unique=True
+    )
diff --git a/app/models/payment.py b/app/models/payment.py
index b152f00..c32d927 100644
--- a/app/models/payment.py
+++ b/app/models/payment.py
@@ -48,12 +48,15 @@ class PaymentStatus(str, enum.Enum):  # noqa: UP042 (backlog D2)
 
 
 class PaymentAttempt(Base):
-    """SQLAlchemy domain model for one attempt to pay one reservation (BE-16, ADR-0034).
+    """SQLAlchemy domain model for an attempt to pay a reservation, one row per transaction.
 
     Every attempt is kept, the refused ones too, with its time and its result: a tourist who
     says she was charged twice is answered from these rows. ``reference`` is the one the app
-    gives the gateway, unique, and ``gateway_transaction_id`` the one the gateway gives back
-    with the result. ``amount`` is the reservation's frozen price when the attempt started.
+    gives the gateway, and ``gateway_transaction_id`` the one the gateway gives back with the
+    result, stored once. An attempt starts as one pending row; the gateway may take another
+    transaction on its reference after a refusal, and each one after the first gets a row of
+    its own, born with its result: a reference may have several rows (BE-91, ADR-0036).
+    ``amount`` is the reservation's frozen price when the attempt started, in all its rows.
     A reservation has one pending attempt at most: the open one is given back, not doubled.
     ``refund_due`` marks an approved payment that did not confirm its reservation, because the
     reservation could no longer be paid or another payment had already confirmed it; nobody
@@ -86,7 +89,7 @@ class PaymentAttempt(Base):
 
     id: Mapped[int] = mapped_column(primary_key=True)
     reservation_id: Mapped[int] = mapped_column(ForeignKey("reservations.id", ondelete="RESTRICT"))
-    reference: Mapped[str] = mapped_column(String(64), unique=True, index=True)
+    reference: Mapped[str] = mapped_column(String(64), index=True)
     status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus, name="payment_status"))
     amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
     gateway_transaction_id: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
diff --git a/tests/test_migration_payment_reference.py b/tests/test_migration_payment_reference.py
new file mode 100644
index 0000000..80dac5d
--- /dev/null
+++ b/tests/test_migration_payment_reference.py
@@ -0,0 +1,210 @@
+"""Tests for the BE-91 migration: a reference of payment_attempts may have several rows.
+
+The migration runs on a SQLite database of its own, as in test_migration_payment_attempts.py:
+the full schema is created with one reservation in it, the downgrade makes the reference unique
+again, and the rows of a database that already took payments are written by SQL before each
+upgrade, so the database itself is what keeps or refuses them (ADR-0036). The SQL for
+PostgreSQL is checked too, written by Alembic without a database.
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
+    / "b91e4a7c2d68_payment_attempts_one_row_per_transaction.py"
+)
+INSERT = text(
+    "INSERT INTO payment_attempts "
+    "(reservation_id, reference, status, amount, gateway_transaction_id, refund_due) "
+    "VALUES (1, :reference, :status, 50000, :transaction, 0)"
+)
+ROWS = text("SELECT reference, status, gateway_transaction_id FROM payment_attempts ORDER BY id")
+
+
+def _migrate(connection: Connection, step: str) -> None:
+    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
+    migration = runpy.run_path(str(MIGRATION))
+    with Operations.context(MigrationContext.configure(connection)):
+        migration[step]()
+
+
+def _row(
+    connection: Connection, reference: str, status: str, transaction: str | None = None
+) -> None:
+    """Inserts a row of the one stored reservation, by SQL and bypassing every rule."""
+    connection.execute(
+        INSERT, {"reference": reference, "status": status, "transaction": transaction}
+    )
+
+
+def _reference_index(connection: Connection) -> bool:
+    """Tells whether the index on reference is unique."""
+    [index] = [
+        index
+        for index in inspect(connection).get_indexes("payment_attempts")
+        if index["name"] == "ix_payment_attempts_reference"
+    ]
+    return bool(index["unique"])
+
+
+@pytest.fixture
+def pre_migration_db() -> Iterator[Connection]:
+    """A SQLite database of its own with one reservation, a declined attempt and an open one,
+    on the schema before the migration: reservation 31 of David's round, with attempts 8 and 9."""
+    engine = create_engine("sqlite://")
+    event.listen(engine, "connect", lambda dbapi, _: dbapi.execute("PRAGMA foreign_keys=ON"))
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            package = TouristService(
+                name="Paquete De La Migracion De Referencias",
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
+                    expires_at=datetime(2026, 12, 21, 20, 0, tzinfo=UTC),
+                )
+            )
+            session.commit()
+        _migrate(connection, "downgrade")
+        _row(connection, "ref-8", "declined", "tx-declined")
+        _row(connection, "ref-9", "pending")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_upgrade_keeps_every_row_and_makes_the_reference_index_plain(
+    pre_migration_db: Connection,
+) -> None:
+    """Happy path: the rows a database already has stay as they were; only the index changes."""
+    assert _reference_index(pre_migration_db) is True
+
+    _migrate(pre_migration_db, "upgrade")
+
+    assert _reference_index(pre_migration_db) is False
+    assert [tuple(row) for row in pre_migration_db.execute(ROWS)] == [
+        ("ref-8", "declined", "tx-declined"),
+        ("ref-9", "pending", None),
+    ]
+
+
+def test_upgrade_keeps_the_other_three_indexes_unique(pre_migration_db: Connection) -> None:
+    """Edge case: the transaction, the kept approval and the open attempt stay unique."""
+    _migrate(pre_migration_db, "upgrade")
+
+    indexes = inspect(pre_migration_db).get_indexes("payment_attempts")
+    assert sorted((index["name"], index["unique"]) for index in indexes) == [
+        ("ix_payment_attempts_gateway_transaction_id", 1),
+        ("ix_payment_attempts_reference", 0),
+        ("uq_payment_attempt_one_kept_approval", 1),
+        ("uq_payment_attempt_one_pending", 1),
+    ]
+
+
+def test_upgrade_admits_another_transaction_of_a_refused_reference(
+    pre_migration_db: Connection,
+) -> None:
+    """Happy path (B2): the approval of the refused reference goes to a row of its own."""
+    _migrate(pre_migration_db, "upgrade")
+
+    _row(pre_migration_db, "ref-8", "approved", "tx-approved")
+
+    assert [tuple(row) for row in pre_migration_db.execute(ROWS)] == [
+        ("ref-8", "declined", "tx-declined"),
+        ("ref-9", "pending", None),
+        ("ref-8", "approved", "tx-approved"),
+    ]
+
+
+def test_upgrade_still_refuses_a_transaction_stored_twice(pre_migration_db: Connection) -> None:
+    """Unhappy path: a transaction of the gateway is stored once, under any reference."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(IntegrityError):
+        _row(pre_migration_db, "ref-8", "declined", "tx-declined")
+
+
+def test_downgrade_makes_the_reference_unique_again(pre_migration_db: Connection) -> None:
+    """Edge case: with one row per reference, the downgrade gives the unique index back."""
+    _migrate(pre_migration_db, "upgrade")
+
+    _migrate(pre_migration_db, "downgrade")
+
+    assert _reference_index(pre_migration_db) is True
+    assert pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar() == 2
+
+
+def test_downgrade_refuses_a_reference_with_two_rows_and_deletes_none(
+    pre_migration_db: Connection,
+) -> None:
+    """Unhappy path: making the reference unique would lose a transaction; no row goes."""
+    _migrate(pre_migration_db, "upgrade")
+    _row(pre_migration_db, "ref-8", "approved", "tx-approved")
+
+    with pytest.raises(IntegrityError):
+        _migrate(pre_migration_db, "downgrade")
+
+    assert pre_migration_db.execute(text("SELECT count(*) FROM payment_attempts")).scalar() == 3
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
+def test_postgresql_upgrade_drops_the_unique_index_and_creates_a_plain_one() -> None:
+    """Edge case: two statements on PostgreSQL, and neither touches a row."""
+    assert _postgresql_statements("upgrade") == [
+        "DROP INDEX ix_payment_attempts_reference;",
+        "CREATE INDEX ix_payment_attempts_reference ON payment_attempts (reference);",
+    ]
+
+
+def test_postgresql_downgrade_creates_the_unique_index_again() -> None:
+    """Edge case: the downgrade gives back the index of b16d2a7c4e91, and deletes nothing."""
+    assert _postgresql_statements("downgrade") == [
+        "DROP INDEX ix_payment_attempts_reference;",
+        "CREATE UNIQUE INDEX ix_payment_attempts_reference ON payment_attempts (reference);",
+    ]
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
index b3b81a0..b6d6311 100644
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -126,7 +126,7 @@ EXPECTED: dict[str, dict[str, FrozenColumn]] = {
     "payment_attempts": {
         "id": FrozenColumn("INTEGER", primary_key=True),
         "reservation_id": FrozenColumn("INTEGER", foreign_key=("reservations.id", "RESTRICT")),
-        "reference": FrozenColumn("VARCHAR(64)", indexed=True, unique=True),
+        "reference": FrozenColumn("VARCHAR(64)", indexed=True),
         "status": FrozenColumn("payment_status"),
         "amount": FrozenColumn("NUMERIC(10, 2)"),
         "gateway_transaction_id": FrozenColumn(
@@ -268,13 +268,13 @@ def test_one_pending_index_compiles_with_its_where(dialect: Any) -> None:
 
 
 def test_payment_attempts_have_exactly_their_four_indexes() -> None:
-    """The reference and the gateway's transaction, once each, one kept approval and one
-    attempt without a result (BE-16)."""
+    """The gateway's transaction once, one kept approval and one attempt without a result
+    (BE-16); the reference indexed, not unique: it may have several rows (BE-91)."""
     indexes = Base.metadata.tables["payment_attempts"].indexes
 
     assert sorted((str(index.name), bool(index.unique)) for index in indexes) == [
         ("ix_payment_attempts_gateway_transaction_id", True),
-        ("ix_payment_attempts_reference", True),
+        ("ix_payment_attempts_reference", False),
         ("uq_payment_attempt_one_kept_approval", True),
         ("uq_payment_attempt_one_pending", True),
     ]
diff --git a/tests/test_payment_repository.py b/tests/test_payment_repository.py
index a3fd009..c8c6866 100644
--- a/tests/test_payment_repository.py
+++ b/tests/test_payment_repository.py
@@ -59,13 +59,33 @@ async def test_add_flushes_the_attempt_without_committing_it(db_session, reserva
     assert await _count(db_session) == 0
 
 
-async def test_add_lets_the_reference_index_refuse_a_repeated_reference(db_session, reservation):
+async def test_add_stores_another_transaction_of_a_reference_in_a_row_of_its_own(
+    db_session, reservation
+):
+    """Edge case (BE-91): a reference may have several rows, one per transaction."""
+    repository = PaymentRepository(db_session)
+    first = await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
+
+    second = await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.approved))
+
+    assert (first.reference, second.reference) == ("ref-1", "ref-1")
+    assert second.id != first.id
+    assert await _count(db_session) == 2
+
+
+async def test_add_lets_the_transaction_index_refuse_a_transaction_stored_twice(
+    db_session, reservation
+):
     """Unhappy path: the flush asks the index at once, so the error comes from add."""
     repository = PaymentRepository(db_session)
-    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
+    first = _attempt(reservation.id, "ref-1", PaymentStatus.declined)
+    first.gateway_transaction_id = "tx-1"
+    await repository.add(first)
+    again = _attempt(reservation.id, "ref-2", PaymentStatus.declined)
+    again.gateway_transaction_id = "tx-1"
 
     with pytest.raises(IntegrityError):
-        await repository.add(_attempt(reservation.id, "ref-1"))
+        await repository.add(again)
 
 
 async def test_add_lets_the_key_refuse_an_attempt_of_no_reservation(db_session, reservation):
````

### Anexo C — fase C (el repositorio)

````diff
diff --git a/app/repositories/payment_repository.py b/app/repositories/payment_repository.py
index 8bba089..b568d50 100644
--- a/app/repositories/payment_repository.py
+++ b/app/repositories/payment_repository.py
@@ -1,6 +1,6 @@
 """Data access of payment attempts: it adds and flushes, and never commits (ADR-0030)."""
 
-from sqlalchemy import select
+from sqlalchemy import exists, select
 from sqlalchemy.ext.asyncio import AsyncSession
 
 from app.models.payment import PaymentAttempt, PaymentStatus
@@ -50,23 +50,44 @@ class PaymentRepository:
         return (await self.db.execute(stmt)).scalar_one_or_none()
 
     async def lock_by_reference(self, reference: str) -> PaymentAttempt | None:
-        """Reads the attempt a reference names and locks its row until the transaction ends.
+        """Reads the first row of a reference and locks it until the transaction ends.
 
-        On PostgreSQL, a second notice of the same attempt waits here until the first one's
-        transaction ends, and then reads the attempt as the first one left it: a notice that
-        arrives twice, even at once, is applied once (ADR-0034). SQLite ignores FOR UPDATE.
+        A reference may have several rows, one per transaction of the gateway (ADR-0036); the
+        first one, the lowest id, is the attempt the app started, and the only one that can be
+        pending. Every notice of the reference locks that same row, so on PostgreSQL a second
+        notice waits here until the first one's transaction ends; holds_transaction, read after
+        this lock, then finds what the first one stored. SQLite ignores FOR UPDATE.
         populate_existing replaces any copy of the row the session already holds.
 
         Args:
             reference: The reference the app gave the gateway.
 
         Returns:
-            The attempt; None if no attempt has that reference.
+            The reference's first row; None if no attempt has that reference.
         """
         stmt = (
             select(PaymentAttempt)
             .where(PaymentAttempt.reference == reference)
+            .order_by(PaymentAttempt.id)
+            .limit(1)
             .with_for_update()
             .execution_options(populate_existing=True)
         )
-        return (await self.db.execute(stmt)).scalars().first()
+        return (await self.db.execute(stmt)).scalar_one_or_none()
+
+    async def holds_transaction(self, transaction_id: str) -> bool:
+        """Tells whether a transaction of the gateway is already stored, under any reference.
+
+        A notice that arrives twice counts once by this read (ADR-0036). The caller makes it
+        after lock_by_reference: on PostgreSQL each statement sees what was committed before it
+        began, so a notice that waited for the lock sees the row the first one stored. The row
+        is not locked; the unique index on the transaction stays as the net.
+
+        Args:
+            transaction_id: The id the gateway gave the transaction.
+
+        Returns:
+            True if a row already holds that transaction.
+        """
+        stmt = select(exists().where(PaymentAttempt.gateway_transaction_id == transaction_id))
+        return bool((await self.db.execute(stmt)).scalar())
diff --git a/tests/test_payment_repository.py b/tests/test_payment_repository.py
index c8c6866..67e8052 100644
--- a/tests/test_payment_repository.py
+++ b/tests/test_payment_repository.py
@@ -189,3 +189,63 @@ async def test_lock_by_reference_replaces_a_stale_copy_the_session_holds(db_sess
 
     assert locked is held
     assert held.status is PaymentStatus.declined
+
+
+async def test_lock_by_reference_reads_the_first_row_of_a_reference_with_several(
+    db_session, reservation
+):
+    """Happy path (ADR-0036): the attempt the app started, not a later transaction's row."""
+    repository = PaymentRepository(db_session)
+    started = await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.declined))
+    await repository.add(_attempt(reservation.id, "ref-1", PaymentStatus.approved))
+    await db_session.commit()
+
+    assert await repository.lock_by_reference("ref-1") is started
+
+
+async def test_lock_by_reference_locks_one_row_by_its_id_on_postgresql(
+    db_session, reservation, sent_to_postgresql
+):
+    """Edge case: every notice of a reference locks the same row, the one with the lowest id."""
+    await PaymentRepository(db_session).add(_attempt(reservation.id, "ref-1"))
+    sent_to_postgresql.clear()
+
+    await PaymentRepository(db_session).lock_by_reference("ref-1")
+
+    [read] = sent_to_postgresql
+    assert read.endswith("ORDER BY payment_attempts.id \n LIMIT %(param_1)s FOR UPDATE")
+
+
+async def test_holds_transaction_finds_a_transaction_stored_under_any_reference(
+    db_session, reservation
+):
+    """Happy path: the transaction is found by its id alone, whatever reference holds it."""
+    stored = _attempt(reservation.id, "ref-1", PaymentStatus.declined)
+    stored.gateway_transaction_id = "tx-1"
+    await PaymentRepository(db_session).add(stored)
+
+    assert await PaymentRepository(db_session).holds_transaction("tx-1") is True
+
+
+async def test_holds_transaction_is_false_for_a_transaction_not_stored(db_session, reservation):
+    """Unhappy path: an attempt without a transaction, or with another one, does not hold it."""
+    repository = PaymentRepository(db_session)
+    other = _attempt(reservation.id, "ref-1", PaymentStatus.declined)
+    other.gateway_transaction_id = "tx-1"
+    await repository.add(other)
+    await repository.add(_attempt(reservation.id, "ref-2"))
+
+    assert await repository.holds_transaction("tx-2") is False
+
+
+async def test_holds_transaction_reads_without_a_lock_on_postgresql(
+    db_session, reservation, sent_to_postgresql
+):
+    """Edge case: the lock is the reference's; this read only looks (ADR-0036)."""
+    sent_to_postgresql.clear()
+
+    await PaymentRepository(db_session).holds_transaction("tx-1")
+
+    [read] = sent_to_postgresql
+    assert read.startswith("SELECT EXISTS (SELECT *")
+    assert "FOR UPDATE" not in read
````

### Anexo D — fase D (el servicio)

````diff
diff --git a/app/services/payment_service.py b/app/services/payment_service.py
index ec9e76f..e5bad0d 100644
--- a/app/services/payment_service.py
+++ b/app/services/payment_service.py
@@ -22,6 +22,14 @@ from app.services.payment_gateway import Checkout, PaymentEvent, PaymentGateway,
 
 # The columns the CREATE row of an attempt records: the attempt as stored (ADR-0021, point 6).
 _STARTED_COLUMNS = ("reservation_id", "reference", "status", "amount")
+# And those of a later transaction's row, born with its result (ADR-0036).
+_ANOTHER_TRANSACTION_COLUMNS = (
+    *_STARTED_COLUMNS,
+    "gateway_transaction_id",
+    "payment_method",
+    "settled_at",
+    "refund_due",
+)
 
 
 class StartedPayment(NamedTuple):
@@ -191,8 +199,9 @@ class PaymentService:
 
         The gateway reads the notice first: one it did not sign, or cannot read, raises before
         anything is read or written. A notice that is not about a payment (ADR-0035), whose
-        transaction has not ended, of an attempt nobody started, or of an attempt that already
-        has its result, changes nothing. When the index of live dates refuses a confirmation,
+        transaction has not ended, of an attempt nobody started, or of a transaction already
+        stored, changes nothing. Any other transaction counts, also one on a reference that
+        already has its result (ADR-0036). When the index of live dates refuses a confirmation,
         everything is undone and the notice is applied again, as a payment that waits to be
         refunded (ADR-0034).
 
@@ -212,13 +221,16 @@ class PaymentService:
             await self._settle(event, now, may_confirm=False)
 
     async def _settle(self, event: PaymentEvent, now: datetime, *, may_confirm: bool) -> bool:
-        """Records an ended transaction in its attempt and, if approved, decides the reservation.
+        """Records an ended transaction of an attempt and, if approved, decides the reservation.
 
-        In one transaction (ADR-0030): the attempt's row is locked; it takes the result, the
-        gateway's transaction, the means of payment and the instant. An approved payment then
-        locks the reservation's row and confirms it if _may_confirm allows it; otherwise the
-        attempt waits to be refunded, and the reservation does not change. Each change leaves
-        an UPDATE audit row by SYSTEM_ACTOR, with what changed (ADR-0021, ADR-0028 point 9).
+        In one transaction (ADR-0030): the attempt's first row is locked, and only then is the
+        transaction looked for, so a notice that waited for the lock finds it (ADR-0036). An
+        approved payment then locks the reservation's row and confirms it if _may_confirm
+        allows it; otherwise it waits to be refunded, and the reservation does not change. The
+        result, the gateway's transaction, the means of payment and the instant go to the
+        attempt's row while it is pending, with an UPDATE audit row of what changed; once it
+        has a result, to a new row of the same reference, amount and reservation, with a CREATE
+        audit row of it as stored. Both by SYSTEM_ACTOR (ADR-0021, ADR-0028 point 9).
 
         Args:
             event: The gateway's notice, already checked.
@@ -232,7 +244,7 @@ class PaymentService:
         if event.status is PaymentStatus.pending:
             return True
         attempt = await self.payment_repo.lock_by_reference(event.reference)
-        if attempt is None or attempt.status is not PaymentStatus.pending:
+        if attempt is None or await self.payment_repo.holds_transaction(event.transaction_id):
             return True
         refund_due = False
         if event.status is PaymentStatus.approved:
@@ -262,16 +274,36 @@ class PaymentService:
             "settled_at": now,
             "refund_due": refund_due,
         }
-        # Compared before writing: an UPDATE records only what changed (ADR-0021).
-        changes = changed_fields(attempt, settled)
-        for field in changes:
-            setattr(attempt, field, settled[field])
-        self.audit_service.stage_transaction(
-            entity_name="PaymentAttempt",
-            entity_id=str(attempt.id),
-            action=AuditAction.UPDATE,
-            performed_by=SYSTEM_ACTOR,
-            changes=changes,
-        )
+        if attempt.status is PaymentStatus.pending:
+            # Compared before writing: an UPDATE records only what changed (ADR-0021).
+            changes = changed_fields(attempt, settled)
+            for field in changes:
+                setattr(attempt, field, settled[field])
+            self.audit_service.stage_transaction(
+                entity_name="PaymentAttempt",
+                entity_id=str(attempt.id),
+                action=AuditAction.UPDATE,
+                performed_by=SYSTEM_ACTOR,
+                changes=changes,
+            )
+        else:
+            another = await self.payment_repo.add(
+                PaymentAttempt(
+                    reservation_id=attempt.reservation_id,
+                    reference=attempt.reference,
+                    amount=attempt.amount,
+                    **settled,
+                )
+            )
+            self.audit_service.stage_transaction(
+                entity_name="PaymentAttempt",
+                entity_id=str(another.id),
+                action=AuditAction.CREATE,
+                performed_by=SYSTEM_ACTOR,
+                changes={
+                    column: audit_value(getattr(another, column))
+                    for column in _ANOTHER_TRANSACTION_COLUMNS
+                },
+            )
         await self.unit_of_work.commit()
         return True
diff --git a/tests/test_payment_settlement.py b/tests/test_payment_settlement.py
index 7a69172..29a7445 100644
--- a/tests/test_payment_settlement.py
+++ b/tests/test_payment_settlement.py
@@ -4,7 +4,8 @@ A tourist starts an attempt at noon in Bogotá, 15 Dec 2026, with the window end
 the gateway's notice arrives at NOW or, for B1, at LATER, after the window. The fake gateway
 signs each notice as the real fake does; only the notice that is not about a payment, which the
 fake never sends, comes from a double. Two notices at the same instant are PostgreSQL's to test
-(David's steps); here they arrive one after the other.
+(David's steps); here they arrive one after the other. A notice of another transaction on a
+reference that already has its result is ADR-0036's: its row is a new one, born with its result.
 """
 
 from datetime import UTC, date, datetime, timedelta
@@ -16,7 +17,7 @@ from sqlalchemy import inspect, select, text
 from sqlalchemy.exc import OperationalError
 
 from app.adapters.fake_payment_gateway import FakePaymentGateway
-from app.core.exceptions import InvalidPaymentEventError
+from app.core.exceptions import InvalidPaymentEventError, ReservationNotPayableError
 from app.models.audit import AuditAction, AuditLog
 from app.models.payment import PaymentAttempt, PaymentStatus
 from app.models.reservation import (
@@ -128,6 +129,25 @@ async def _audit(db_session) -> list[tuple[str, AuditAction, str, dict | None]]:
     return [(log.entity_name, log.action, log.performed_by, log.changes) for log in rows.scalars()]
 
 
+async def _rows(db_session) -> list[tuple[str, PaymentStatus, str | None, bool]]:
+    """Every stored row of an attempt, by id: reference, status, transaction and refund_due."""
+    rows = await db_session.execute(
+        select(PaymentAttempt).order_by(PaymentAttempt.id).execution_options(populate_existing=True)
+    )
+    return [
+        (row.reference, row.status, row.gateway_transaction_id, row.refund_due)
+        for row in rows.scalars()
+    ]
+
+
+async def _by_system(db_session) -> list[tuple[str, AuditAction, dict | None]]:
+    """Every audit row by the system, in order: entity, action and changes."""
+    rows = await db_session.execute(
+        select(AuditLog).where(AuditLog.performed_by == "system").order_by(AuditLog.id)
+    )
+    return [(log.entity_name, log.action, log.changes) for log in rows.scalars()]
+
+
 async def _expire_all(db_session) -> None:
     """Marks every pending reservation expired, by SQL, as the sweep would after the window."""
     await db_session.execute(text("UPDATE reservations SET status = 'expired'"))
@@ -532,3 +552,274 @@ async def test_every_reader_sees_a_revived_reservation_as_paid(
     assert counts._asdict() == {"pending": 0, "confirmed": 1, "cancelled": 0, "expired": 0}
     assert open_days == []
     assert unpaid == 0
+
+
+@pytest.mark.parametrize(
+    "first", [PaymentStatus.declined, PaymentStatus.voided, PaymentStatus.error]
+)
+async def test_an_approval_after_a_result_of_the_same_reference_confirms_the_reservation(
+    db_session, payment_service, gateway, booked, first
+):
+    """Happy path (B1, B2 of BE-91): Wompi takes another transaction on a refused reference;
+    it is kept in a row of its own and confirms the reservation, as any approved payment."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt, first, transaction_id="tx-refused")
+
+    await _notify(payment_service, gateway, attempt, transaction_id="tx-approved")
+
+    ref = attempt.reference
+    assert await _rows(db_session) == [
+        (ref, first, "tx-refused", False),
+        (ref, PaymentStatus.approved, "tx-approved", False),
+    ]
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+    [*_, confirmation, created] = await _by_system(db_session)
+    assert confirmation == (
+        "Reservation",
+        AuditAction.UPDATE,
+        {"status": {"old": "pending", "new": "confirmed"}},
+    )
+    assert created[:2] == ("PaymentAttempt", AuditAction.CREATE)
+    assert created[2] is not None
+    assert {key: value for key, value in created[2].items() if key != "settled_at"} == {
+        "reservation_id": reservation.id,
+        "reference": ref,
+        "status": "approved",
+        "amount": "50000.00",
+        "gateway_transaction_id": "tx-approved",
+        "payment_method": "CARD",
+        "refund_due": False,
+    }
+    assert created[2]["settled_at"].startswith("2026-12-15T17:00:00")
+
+
+async def test_an_approval_after_a_refusal_whose_date_was_taken_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked, clock, persist_user, persist_reservation
+):
+    """Unhappy path (B1 of BE-91, David's case): the tourist pays later on the refused page and
+    another reservation holds the date; the payment is kept and waits to be refunded."""
+    package, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")
+    clock.now = LATER
+    await _expire_all(db_session)
+    taker = await persist_reservation(
+        package, await persist_user(), day=DAY, expires_at=LATER + timedelta(minutes=5)
+    )
+
+    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")
+
+    assert [row[1:] for row in await _rows(db_session)] == [
+        (PaymentStatus.declined, "tx-1", False),
+        (PaymentStatus.approved, "tx-2", True),
+    ]
+    assert (await _state(db_session, reservation)).status is EXPIRED
+    assert (await _state(db_session, taker)).status is PENDING
+    [*_, (entity, action, changes)] = await _by_system(db_session)
+    assert (entity, action) == ("PaymentAttempt", AuditAction.CREATE)
+    assert changes is not None
+    assert (changes["status"], changes["refund_due"]) == ("approved", True)
+
+
+async def test_a_second_refusal_of_a_reference_is_kept_in_a_row_of_its_own(
+    db_session, payment_service, gateway, booked
+):
+    """Edge case (B2 of BE-91): two refused transactions, two rows; the reservation waits."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")
+
+    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-2")
+
+    assert [row[1:] for row in await _rows(db_session)] == [
+        (PaymentStatus.declined, "tx-1", False),
+        (PaymentStatus.declined, "tx-2", False),
+    ]
+    assert (await _state(db_session, reservation)).status is PENDING
+    assert [(entity, action) for entity, action, _ in await _by_system(db_session)] == [
+        ("PaymentAttempt", AuditAction.UPDATE),
+        ("PaymentAttempt", AuditAction.CREATE),
+    ]
+
+
+async def test_a_refusal_after_an_approval_is_kept_and_the_reservation_stays_paid(
+    db_session, payment_service, gateway, booked
+):
+    """Edge case (case 4 of the probe; Wompi does not send it): the refusal gets its row and
+    changes nothing else."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt, transaction_id="tx-1")
+
+    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-2")
+
+    assert [row[1:] for row in await _rows(db_session)] == [
+        (PaymentStatus.approved, "tx-1", False),
+        (PaymentStatus.declined, "tx-2", False),
+    ]
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+async def test_an_approval_after_an_approval_of_the_same_reference_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path (A5, point 8; Wompi does not send it): the reservation keeps one approved
+    payment, and the second waits to be refunded."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt, transaction_id="tx-1")
+
+    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")
+
+    assert [row[1:] for row in await _rows(db_session)] == [
+        (PaymentStatus.approved, "tx-1", False),
+        (PaymentStatus.approved, "tx-2", True),
+    ]
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+async def test_an_approval_of_another_amount_after_a_refusal_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path: the new row keeps the attempt's amount, and the one charged decides."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")
+
+    await _notify(
+        payment_service, gateway, attempt, transaction_id="tx-2", amount=Decimal("49999.00")
+    )
+
+    [_, another] = (
+        await db_session.execute(
+            select(PaymentAttempt)
+            .order_by(PaymentAttempt.id)
+            .execution_options(populate_existing=True)
+        )
+    ).scalars()
+    assert (another.amount, another.refund_due) == (Decimal("50000.00"), True)
+    assert (await _state(db_session, reservation)).status is PENDING
+
+
+async def test_the_same_notice_of_another_transaction_twice_counts_once(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path guarded (C2 of BE-91): the transaction is found, so nothing is written."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-1")
+    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")
+    before = (await _rows(db_session), await _by_system(db_session))
+
+    await _notify(payment_service, gateway, attempt, transaction_id="tx-2")
+
+    assert (await _rows(db_session), await _by_system(db_session)) == before
+
+
+async def test_a_transaction_already_stored_under_another_reference_changes_nothing(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path (C2 of BE-91): a transaction counts once, whatever reference the notice
+    names; the attempt it names keeps waiting."""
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
+    before = await _by_system(db_session)
+
+    await _notify(payment_service, gateway, second)
+
+    assert (await _state(db_session, second)).status is PaymentStatus.pending
+    assert await _by_system(db_session) == before
+
+
+async def test_an_approval_on_the_refused_reference_leaves_the_new_attempt_open(
+    db_session, payment_service, gateway, booked
+):
+    """Edge case (C4 of BE-91; reservation 31 of David's round): "Pagar" opened another
+    attempt after the refusal, and the old page is paid; the reservation is confirmed, and the
+    new attempt stays pending, since a paid reservation is not paid again."""
+    _, tourist, reservation = booked
+    refused = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, refused, PaymentStatus.declined, transaction_id="tx-1")
+    opened = await _start(payment_service, reservation, tourist)
+
+    await _notify(payment_service, gateway, refused, transaction_id="tx-2")
+
+    assert await _rows(db_session) == [
+        (refused.reference, PaymentStatus.declined, "tx-1", False),
+        (opened.reference, PaymentStatus.pending, None, False),
+        (refused.reference, PaymentStatus.approved, "tx-2", False),
+    ]
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+    with pytest.raises(ReservationNotPayableError):
+        await payment_service.start_payment(reservation.id, tourist)
+
+
+async def test_paying_the_attempt_left_open_too_waits_to_be_refunded(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path (C4 of BE-91): the tourist also pays the new attempt; that payment waits
+    to be refunded, and the one that confirmed is kept."""
+    _, tourist, reservation = booked
+    refused = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, refused, PaymentStatus.declined, transaction_id="tx-1")
+    opened = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, refused, transaction_id="tx-2")
+
+    await _notify(payment_service, gateway, opened, transaction_id="tx-3")
+
+    assert [row[1:] for row in await _rows(db_session)] == [
+        (PaymentStatus.declined, "tx-1", False),
+        (PaymentStatus.approved, "tx-3", True),
+        (PaymentStatus.approved, "tx-2", False),
+    ]
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+async def test_an_approval_on_the_refused_reference_after_the_new_attempt_paid_is_refunded(
+    db_session, payment_service, gateway, booked
+):
+    """Unhappy path (C4 of BE-91): the new attempt confirmed first; the old page's payment is
+    kept in a row of its own and waits to be refunded."""
+    _, tourist, reservation = booked
+    refused = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, refused, PaymentStatus.declined, transaction_id="tx-1")
+    opened = await _start(payment_service, reservation, tourist)
+    await _notify(payment_service, gateway, opened, transaction_id="tx-2")
+
+    await _notify(payment_service, gateway, refused, transaction_id="tx-3")
+
+    assert await _rows(db_session) == [
+        (refused.reference, PaymentStatus.declined, "tx-1", False),
+        (opened.reference, PaymentStatus.approved, "tx-2", False),
+        (refused.reference, PaymentStatus.approved, "tx-3", True),
+    ]
+    assert (await _state(db_session, reservation)).status is CONFIRMED
+
+
+async def test_a_notice_looks_for_its_transaction_only_after_locking_its_attempt(
+    db_session, payment_service, gateway, booked, sent_to_postgresql
+):
+    """Edge case (C2 of BE-91): on PostgreSQL a second notice waits for the lock, and only a
+    read made after it sees what the first one stored; the reservation is locked after both."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    sent_to_postgresql.clear()
+
+    await _notify(payment_service, gateway, attempt)
+
+    lock, lookup, *rest = sent_to_postgresql
+    assert lock.startswith("SELECT payment_attempts.id")
+    assert lock.endswith("FOR UPDATE")
+    assert lookup.startswith("SELECT EXISTS")
+    assert any(read.startswith("SELECT reservations.id") for read in rest)
diff --git a/tests/test_payment_webhook_route.py b/tests/test_payment_webhook_route.py
index 568b9e6..fabc934 100644
--- a/tests/test_payment_webhook_route.py
+++ b/tests/test_payment_webhook_route.py
@@ -38,9 +38,11 @@ def _notice(
     gateway: FakePaymentGateway,
     reference: str,
     status: PaymentStatus = PaymentStatus.approved,
+    transaction_id: str = "fake-1",
 ) -> tuple[dict[str, str], bytes]:
-    """The gateway's signed notice about an attempt of 50 000 pesos, paid by card."""
-    return gateway.notice(PaymentEvent(reference, "fake-1", status, Decimal("50000.00"), "CARD"))
+    """The gateway's signed notice about a transaction of 50 000 pesos, paid by card."""
+    event = PaymentEvent(reference, transaction_id, status, Decimal("50000.00"), "CARD")
+    return gateway.notice(event)
 
 
 async def _paying(client, persist_package, persist_user, make_auth_headers):
@@ -223,3 +225,85 @@ async def test_a_late_approval_with_the_date_taken_answers_200_and_waits_for_a_r
         ("Reservation", "system"),
         ("PaymentAttempt", "system"),
     ]
+
+
+async def test_a_payment_made_again_on_a_refused_page_confirms_the_reservation_end_to_end(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers
+):
+    """Happy path (BE-91): refused, then paid on the same page; 200 both times, two rows of
+    the same reference, and the tourist sees the reservation paid."""
+    headers, reservation_id, reference = await _paying(
+        client, persist_package, persist_user, make_auth_headers
+    )
+    refused = _notice(gateway, reference, PaymentStatus.declined, "fake-1")
+    approved = _notice(gateway, reference, PaymentStatus.approved, "fake-2")
+
+    first = await client.post("/pagos/eventos", content=refused[1], headers=refused[0])
+    second = await client.post("/pagos/eventos", content=approved[1], headers=approved[0])
+
+    assert (first.status_code, second.status_code) == (200, 200)
+    assert first.json() == second.json()
+    rows = (await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))).scalars()
+    assert [(row.reference, row.status, row.gateway_transaction_id) for row in rows] == [
+        (reference, PaymentStatus.declined, "fake-1"),
+        (reference, PaymentStatus.approved, "fake-2"),
+    ]
+    mine = await client.get("/reservas/mias", headers=headers)
+    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]
+
+
+async def test_paying_the_refused_page_after_opening_another_leaves_nothing_to_pay(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers
+):
+    """Edge case (C4 of BE-91): "Pagar" after the refusal gives another page (201); the old one
+    is paid and confirms the reservation; "Pagar" again answers 409."""
+    headers, reservation_id, reference = await _paying(
+        client, persist_package, persist_user, make_auth_headers
+    )
+    refused = _notice(gateway, reference, PaymentStatus.declined, "fake-1")
+    await client.post("/pagos/eventos", content=refused[1], headers=refused[0])
+    reopened = await client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
+    approved = _notice(gateway, reference, PaymentStatus.approved, "fake-2")
+
+    paid = await client.post("/pagos/eventos", content=approved[1], headers=approved[0])
+
+    assert (reopened.status_code, paid.status_code) == (201, 200)
+    assert reopened.json()["reference"] != reference
+    mine = await client.get("/reservas/mias", headers=headers)
+    assert [(row["id"], row["status"]) for row in mine.json()] == [(reservation_id, "confirmed")]
+    again = await client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
+    assert again.status_code == 409
+    assert set(again.json()) == {"detail"}
+
+
+async def test_a_notice_of_a_transaction_already_stored_answers_200_and_changes_nothing(
+    client, db_session, gateway, persist_package, persist_user, make_auth_headers
+):
+    """Unhappy path guarded (C2 of BE-91): only an altered notice names another attempt with a
+    stored transaction (ADR-0035, point 7); it is a repeated one, and changes nothing."""
+    _, reservation_id, reference = await _paying(
+        client, persist_package, persist_user, make_auth_headers
+    )
+    paid = _notice(gateway, reference)
+    await client.post("/pagos/eventos", content=paid[1], headers=paid[0])
+    db_session.add(
+        PaymentAttempt(
+            reservation_id=reservation_id,
+            reference="e" * 32,
+            status=PaymentStatus.pending,
+            amount=Decimal("50000.00"),
+        )
+    )
+    await db_session.commit()
+    altered = _notice(gateway, "e" * 32)
+
+    response = await client.post("/pagos/eventos", content=altered[1], headers=altered[0])
+
+    assert response.status_code == 200
+    assert set(response.json()) == {"success", "message"}
+    rows = (await db_session.execute(select(PaymentAttempt).order_by(PaymentAttempt.id))).scalars()
+    assert [(row.status, row.gateway_transaction_id) for row in rows] == [
+        (PaymentStatus.approved, "fake-1"),
+        (PaymentStatus.pending, None),
+    ]
+    assert len(await _audit_updates(db_session)) == 2
````

### Anexo E — fase E (los README y el webhook)

````diff
diff --git a/README.md b/README.md
index a95d061..5dc0343 100644
--- a/README.md
+++ b/README.md
@@ -241,7 +241,7 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 * **`POST /usuarios/reenviar-verificacion`**: Asks for a new verification link; always answers 200 with the same body.
 * **`GET /servicios/`**: Public catalog (automatically omits soft-deleted services via ORM filters).
 * **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: The days of the range a package can be booked on, as a list of dates. Days before its lead time or more than 365 days ahead are left out, not refused; an inactive package, or one with no free day, answers `[]`; a package in the recycle bin answers 404; a range that ends before it starts, 422. It only reads (ADR-0031).
-* **`POST /pagos/eventos`**: The webhook: the payment gateway notifies here the result of a payment, never the client. No token: the gateway signs each notice. Every signed notice answers 200, also a repeated one, one of a payment nobody started and one that is not about a payment; one without a valid signature, or that cannot be read, answers 400 and changes nothing (ADR-0034, ADR-0035).
+* **`POST /pagos/eventos`**: The webhook: the payment gateway notifies here the result of a payment, never the client. No token: the gateway signs each notice. One without a valid signature, or that cannot be read, answers 400 and changes nothing; every other answers 200, also a repeated one, one of a payment nobody started and one that is not about a payment. Each transaction of the gateway is kept in a row of its own and counts once, also a payment made again on the page of a refused one (ADR-0034, ADR-0035, ADR-0036).
 
 **Payload Example (`/usuarios/registro`):**
 
diff --git a/README.es.md b/README.es.md
index 6c6b8a6..bdd8e56 100644
--- a/README.es.md
+++ b/README.es.md
@@ -238,7 +238,7 @@ docker-compose exec web alembic upgrade head
 * **`POST /usuarios/reenviar-verificacion`**: Pide un nuevo enlace de verificación; responde siempre 200 con el mismo cuerpo.
 * **`GET /servicios/`**: Catálogo público (omite automáticamente los servicios borrados lógicamente mediante filtros del ORM).
 * **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: Los días del rango en que se puede reservar un paquete, como una lista de fechas. Los días anteriores a su antelación o a más de 365 días se omiten, no se rechazan; un paquete inactivo, o sin ningún día libre, responde `[]`; uno en la papelera, 404; un rango que termina antes de empezar, 422. Solo lee (ADR-0031).
-* **`POST /pagos/eventos`**: El webhook: aquí la pasarela de pagos avisa del resultado de un pago; nunca lo llama el cliente. Sin token: la pasarela firma cada aviso. Todo aviso firmado responde 200, también el repetido, el de un pago que nadie empezó y el que no trata de un pago; uno sin firma válida, o que no se puede leer, responde 400 y no cambia nada (ADR-0034, ADR-0035).
+* **`POST /pagos/eventos`**: El webhook: aquí la pasarela de pagos avisa del resultado de un pago; nunca lo llama el cliente. Sin token: la pasarela firma cada aviso. El aviso sin firma válida, o que no se puede leer, responde 400 y no cambia nada; todos los demás responden 200, también el repetido, el de un pago que nadie empezó y el que no trata de un pago. Cada transacción de la pasarela queda en su propia fila y cuenta una vez, también un pago hecho otra vez en la página de uno rechazado (ADR-0034, ADR-0035, ADR-0036).
 
 **Ejemplo de Payload (`/usuarios/registro`):**
 
diff --git a/app/api/routers/payment.py b/app/api/routers/payment.py
index 0735558..65e5351 100644
--- a/app/api/routers/payment.py
+++ b/app/api/routers/payment.py
@@ -9,7 +9,7 @@ from app.services.payment_service import PaymentService
 router = APIRouter()
 
 EVENT_RECEIVED = "Evento recibido."
-"""What the webhook answers every event the gateway signed: the gateway does not read it."""
+"""What the webhook answers every event it does not refuse: the gateway does not read it."""
 
 
 @router.post("/eventos", response_model=MessageResponse)
@@ -20,11 +20,14 @@ async def receive_payment_event(
     """Public endpoint: the payment gateway notifies the result of an attempt (webhook).
 
     No token: the gateway signs each event, and its adapter checks the signature on the body
-    exactly as it arrived, so the route reads the raw body and not a schema. Every event the
-    gateway signed answers 200, also one it sends again, one of an attempt nobody started, one
-    that has not ended and one that is not about a payment, because the gateway sends again
-    whatever does not get a 200 (ADR-0034, ADR-0035). One it did not sign, or that cannot be
-    read, answers 400 and changes nothing.
+    exactly as it arrived, so the route reads the raw body and not a schema. One without a
+    valid signature, or that cannot be read, answers 400 and changes nothing, even if the
+    gateway signed it: the fake gateway's of another kind, or a Wompi payment's whose signature
+    does not cover exactly its id, its status and its amount (ADR-0035). Every other answers
+    200, also one the gateway sends again, one of an attempt nobody started, one that has not
+    ended and one that is not about a payment, because the gateway sends again whatever does
+    not get a 200 (ADR-0034). Each transaction counts once, also another one on the reference
+    of a refused payment (ADR-0036).
 
     Args:
         request (Request): The gateway's request; its headers and its body.
````

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador: de las 2352 líneas
> de arriba solo cambió la línea de estado de la cabecera (commit `f0e042c`, el plan tal como llegó). E1 rige sobre el
> cuerpo del plan y sobre la adenda de la verificación donde difieran.

### E1 — Aprobación: las decisiones de David sobre P1 a P11 y una frase del punto 8 de ADR-0036 (22 dic 2026, 08:19)

Escrita por la sesión Mentor con lo que David decidió el 22 dic entre las 08:15 y las 08:19. **No vuelve al
planificador:** ningún Anexo de A a E cambia (extraídos de este archivo después de la enmienda, son idénticos a los
que llegaron). Lo que añade es un parche de una frase sobre el texto de ADR-0036; lo midió la sesión en su copia, en
Linux (CPython 3.14.6, con las dependencias de `constraints.txt`): aplicados el Anexo A, este parche y la fecha, los
Anexos B a E siguen aplicándose en orden sin error.

**Texto de David, literal:**

~~~~
(08:15) ok, sobre donde va la fila del segundo pago, me voy con misma tabla + guards en el código.

sobre 2, no entiedo eso de que pasa con el intento 9 ,

sobre 3, ok, decido aceptarlo y declarlo.

ok al adr

(08:18) mira, ese adr es muy largo y no tengot iempo, si tu me confirmas que no contradice nada de lo que yo ya he
decidido, lo acepto. sobre misma tabla + guards lo que me importa es que si se va a dejar 2 veces un regisro de una
misma referencia, pues el codigo debe encargarse de que no se haga mal, eso eso.

(08:19) si
~~~~

La sesión le había llevado tres decisiones con número y con nombre, y no con las letras del plan. El "si" de las 08:19
responde a su pregunta: "¿Aceptas el ADR con esas cuatro cosas, incluido que el intento 9 se quede `pending`, y
apruebas el plan?". La correspondencia:

| Lo que David dijo | Propuesta de este plan | Opción elegida |
|---|---|---|
| "me voy con misma tabla + guards en el código" | P1 | (a), otra fila en `payment_attempts` con la misma referencia |
| "si" (incluido que el intento 9 se quede `pending`) | P4 | (a), se queda `pending` |
| "sobre 3, ok, decido aceptarlo y declarlo" | P7 | la ampliación del límite de ADR-0035, punto 7, se acepta y se declara; cerrarlo sigue siendo la fila BE-89 |
| "ok al adr" | Anexo A | la frase de la nota 3 |
| "si" (las otras tres cosas que el ADR decide) | P2, P6 y el punto 5 del resumen | (i) en P2; (a) en P6; el aviso alterado responde 200, y el commit de la fase D va sin `!` |
| "si" (apruebas el plan) | P3, P5 y P8 a P11 | como las trae el plan |

**Las once propuestas quedan en la opción de los Anexos.**

1. **Aprobación.** David aprueba el plan con esta enmienda a las 08:19. Con ella queda aceptado **ADR-0036**, que
   escribe la fase A. `<fecha>` es **`22 dic 2026`** en los tres archivos de la fase A.

2. **"Guards en el código" no pide código nuevo** (David, 08:18: "si se va a dejar 2 veces un regisro de una misma
   referencia, pues el codigo debe encargarse de que no se haga mal"). [Lectura de la sesión Mentor, que se la dijo
   antes de su "si": es lo que el plan ya trae. Un solo sitio crea la segunda fila, `_settle`, que copia la reserva,
   la referencia y el monto de la primera; antes de crearla bloquea la primera fila y busca la transacción; el índice
   único de la transacción y el de un solo pago aprobado por reserva siguen en la base; y lo fijan los tests de la
   fase D.]

3. **Una frase de ADR-0036, punto 8** (David, 08:15, "ok al adr", a la propuesta de la sesión Mentor). El Anexo A
   decía que el aviso alterado de un pago aprobado queda por devolver "porque su monto no es el del intento". Eso vale
   cuando el monto difiere; cuando al aviso solo se le cambió la referencia, el monto es el real, y si coincide con el
   del otro intento, y su reserva todavía se puede pagar, la confirma. El propio punto ya lo acota ("un pago solo
   confirma si su monto es el del intento"); la frase lo dice ahora sin darlo por excluido. **La fase A aplica el
   Anexo A, después este parche, y después sustituye `<fecha>`:**

~~~~diff
diff --git a/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md b/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
index 7725e3a..b60f91a 100644
--- a/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
+++ b/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
@@ -82,8 +82,10 @@ contar dos veces un aviso repetido.
    `refund_due`. Si confirma la reserva, deja además su `UPDATE`, como cualquier confirmación.
 8. **ADR-0035, punto 7, con esta regla.** Un aviso real y firmado al que se le cambia la referencia, o se le recorta el
    id, podía cerrar solo un intento abierto; desde este ADR puede caer también sobre uno que ya tiene resultado, y deja
-   en él una fila con una transacción que no existe: `approved` y por devolver si el aviso era de un pago aprobado,
-   porque su monto no es el del intento, o con su mismo resultado si no lo era. Lo acota lo mismo que antes: el aviso
+   en él una fila con una transacción que no es de ese intento, o que no existe. Si el aviso era de un pago aprobado,
+   la fila queda `approved`: confirma la reserva de ese intento si su monto es el del intento y la reserva todavía
+   se puede pagar, y queda por devolver en cualquier otro caso; si no lo era, queda con su mismo resultado.
+   Lo acota lo mismo que antes: el aviso
    viaja por HTTPS de Wompi a la aplicación, una transacción se guarda una vez (un aviso que conserva su id, con
    cualquier referencia, no cuenta otra vez), y un pago solo confirma si su monto es el del intento. A cambio, el aviso
    verdadero de ese intento ya no se pierde: es otra transacción, y cuenta. Quien devuelva a mano un pago por devolver,
~~~~

4. **ADR-0036, aceptado sin que David lo leyera entero** (08:18: "ese adr es muy largo y no tengot iempo, si tu me
   confirmas que no contradice nada de lo que yo ya he decidido, lo acepto"). [La sesión Mentor se lo confirmó a las
   08:18: lo leyó entero y lo comparó con sus decisiones B1 y B2, con ADR-0034 y ADR-0035, enteros, y con lo que cita
   de ADR-0025 y de ADR-0033; no lo comparó con los otros 29 ADR. Le dijo además las cuatro cosas que el ADR decide y
   que él no había dicho: P4, P2, P6 y el 200 del aviso alterado.]

5. **Los residuales R1 a R6 no se decidieron uno a uno.** [Van con el destino que les da el plan; la sesión Mentor se
   los lleva a David en el cierre del ítem, y el texto de R1, para `AGENTS.md`, después de la última auditoría.]

6. **Contraste medido de la sesión Mentor, antes de esta aprobación** (22 dic, 07:54 a 08:07;
   `docs/bitacora/2026-12-22.md`). [Los cinco Anexos, aplicados en orden; `pytest` por fase, con las cifras del plan
   (1526, 1531 y 1548, contando doce tests que su copia no puede correr); la compuerta del estado final, paso a paso,
   con la cobertura del plan (`1957 10 300 6 99.29%`); tres mutantes sobre `_settle`, ninguno vivo; y, contra un
   PostgreSQL 16.2 en su contenedor, lo que este plan deja "de memoria": la migración con filas, el caso del ítem, dos
   y ocho avisos iguales a la vez, y la bajada rechazada sin borrar filas. No sustituye la ronda 1 de David, que lo
   mide en su base.]

### E2 — Tras la ronda 2 y la auditoría de la fase E: el "atrás" que no vuelve a la página de pago y el número 15 de la "Verificación final" (22 dic 2026, 11:18)

Escrita por la sesión Mentor con lo que David decidió el 22 dic a las 11:03 y a las 11:18, sobre los dos opcionales
de la auditoría de la fase E (`gaps.md`, "Auditoría Fase E"; veredicto PASS, 0 bloqueantes). **No vuelve al
planificador:** ningún Anexo de A a E cambia, ni el código, ni un test. Añade una lectura de dos pasos de este plan y
un addendum a ADR-0036, que la sesión coloca. Medido por la sesión en su copia, en Linux (CPython 3.14.6):
`scripts/check_docs.py`, exit 0, con el addendum y esta enmienda puestos; los números 4, 5, 12 y 13 de la
"Verificación final" dan lo mismo con el addendum que sin él.

**Texto de David, literal:**

~~~~
(11:03) corrijelo, y si, traeme el texto despues de la auditoria de E

(11:12) ok, estamos en la fase E ya hecha y auditada, regreso con 2 ocionales. ¿como los resolvemos?

(11:18) SI a todo
~~~~

El "SI a todo" de las 11:18 responde a la pregunta de la sesión, que le había traído el addendum entero y la lectura
del paso 3.2: "¿Me autorizas a colocar el addendum en ADR-0036 y la enmienda E2 en el plan?". El "corrijelo" de las
11:03 responde a lo que la sesión le había dicho al cerrar la ronda 2: que ADR-0036 da "volviendo atrás" como el
camino del turista y que el paso 3.2 trae la misma palabra, con dos opciones, corregirlo o dejarlo.

1. **Lo visto en la ronda 2** (`docs/bitacora/2026-12-22.md`, ronda 2, paso 2.5). Desde "Pago rechazado", en el
   navegador de David (Brave), ni "atrás" ni refrescar devuelven el formulario de la tarjeta. El segundo pago sobre
   una referencia rechazada se hizo, el 21 dic (12:00 y 14:17) y el 22 dic (10:36 y 10:46), abriendo otra vez la
   dirección de esa página. El "vuelve atrás" de este plan era el camino supuesto, nunca visto.

2. **Los pasos 2.5, 2.7 y 2.8** (`:857`, `:885` y `:910`), ya corridos. Donde dicen "vuelve atrás", David corrió otra
   vez el bloque que abre `p1.txt`. El 2.8 no se corrió como está escrito: quedó visto con la página de la reserva 33,
   abierta otra vez con su plazo de 10 minutos vencido ("Ha terminado el plazo para realizar este pago"). Las dos
   desviaciones están declaradas en la bitácora, y la auditoría de la fase E las leyó al comprobar su precondición.

3. **El paso 3.2** (`:950`), que David corre en `develop`. Donde dice "la tarjeta que rechaza, atrás, la que
   aprueba", se lee: **la tarjeta que rechaza; después, otra vez el bloque que abre la página
   (`venv\Scripts\python.exe -c "%O%" "%TEMP%\p1.txt"`); y, en la página que se abre, la tarjeta que aprueba.** Lo
   esperado y lo que detiene no cambian. El plazo de esa página es el de la reserva en `develop`.

4. **ADR-0036 recibe un addendum, y su frase no se edita** (ADR-0009: un ADR aceptado no se edita). El addendum
   corrige la frase del Contexto "Un turista llega a ese caso volviendo atrás desde "Pago rechazado"" con lo visto. No
   cambia la decisión ni ninguno de sus puntos. **Lo coloca la sesión Mentor, con este parche:**

~~~~diff
diff --git a/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md b/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
--- a/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
+++ b/docs/adr/0036-cada-transaccion-de-la-pasarela-queda-en-su-fila-y-cuenta-una-vez.md
@@ -144,3 +144,31 @@
 - ADR-0034 y ADR-0035, leídos enteros el 21 dic 2026. Ninguna página de Wompi ni de PostgreSQL se leyó para este ADR:
   lo que dice de PostgreSQL es de memoria, y lo comprueba David.
 - Pasos de David contra PostgreSQL y contra el entorno de pruebas de Wompi, en la bitácora del día en que los corre.
+
+---
+
+## Addendum — 22 dic 2026 (David, sesión Mentor; bitácora `2026-12-22`)
+
+**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 22 dic 2026 (11:03), al
+terminar su ronda 2 de BE-91 contra el entorno de pruebas de Wompi; lo recoge también el segundo opcional de la
+auditoría de la fase E (`docs/deuda/BE-91/gaps.md`; enmienda E2 de su plan). Empieza en la línea horizontal de arriba
+y termina en la línea que dice "Fin del addendum". Nada de lo que hay por encima de esa línea horizontal cambia con
+él.
+
+Corrige una frase del Contexto (ADR-0009, punto 2): "Un turista llega a ese caso volviendo atrás desde "Pago
+rechazado" y pagando con otra tarjeta". No cambia la decisión ni ninguno de sus puntos. Si esa frase y este addendum
+difieren, rige el addendum.
+
+Ese camino era un supuesto: nadie lo había recorrido. Desde este addendum la frase se lee así:
+
+1. **Cómo llega un turista al caso:** abriendo otra vez la dirección de una página de pago cuya transacción se
+   rechazó, y pagando en ella con otra tarjeta. Así se hizo las cuatro veces que el caso se vio con Wompi: el 21 dic
+   (12:00 y 14:17) y el 22 dic (10:36 y 10:46).
+2. **"Atrás" no lleva a él, en lo visto:** el 22 dic (10:11), desde "Pago rechazado", ni la flecha de "atrás" ni
+   refrescar devolvieron el formulario de la tarjeta. Límite de lo visto: un navegador (Brave), un día.
+3. **Solo mientras dure el plazo:** pasado el plazo del intento, esa misma dirección responde "Ha terminado el plazo
+   para realizar este pago" y no deja pagar (22 dic, 10:20).
+
+El otro camino de esa frase, pulsar "Pagar" antes de que llegue el aviso del rechazo, sigue como está.
+
+*Fin del addendum del 22 dic 2026.*
~~~~

5. **El número 15 de la "Verificación final" no sale vacío, y no señala deuda** (primer opcional). Lista
   `docs/CONTEXT.md`, `docs/PLAN.md` y `docs/backlog.md`, que la sesión Mentor pone al día en los commits de registro
   del ítem (`f0e042c`, `30158e8` y `173a374`; el cierre añadirá otros). El comando mide todo el rango desde `ea7cd02`
   y no los descuenta. **Se lee así: el 15 pasa si lista solo esos tres documentos.** Medido por la sesión en el
   repositorio (22 dic, 11:15): `git diff --name-only <fase>~1 <fase>` sobre la lista del 15 da 0 archivos en los
   cinco commits de fase (`abf1e7d`, `a5bb602`, `4f6f558`, `37fcdd9` y `44dc7c8`), y `git log ea7cd02..HEAD` sobre
   esa lista da solo esos tres commits. Nada que corregir en el repositorio.

6. **Lo que no cambia con E2.** [La fila BE-91 (`docs/backlog.md:149`) y la adenda de la verificación (A3) dicen
   también "vuelve atrás": son el registro de lo que se creía el 21 dic. La verificación no se toca; la fila lo dice
   en su nota del 22 dic. Los textos de la fase E (los README y el docstring del webhook) no dicen "atrás".]
