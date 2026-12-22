# Verificación — BE-91: un pago aprobado sobre un intento que ya tenía un rechazo se ignora

**Veredicto:** confirmada
**Fuente del ítem:** docs/backlog.md (fila BE-91, `:149`). No remite a un tag del informe de auditoría: no aplica.
**Fecha:** 2026-12-21

## Qué describe el ítem
Wompi acepta una segunda transacción sobre una referencia cuya primera transacción se rechazó (ronda 1, paso 1.4;
ronda 2, paso 2.5b, medido por David con avisos reales). La aplicación cuenta solo el primer resultado de cada intento
(ADR-0034, punto 7): el aviso del pago aprobado responde 200, no escribe nada, y la reserva sigue `pending` y vence. El
turista pagó y el pago no queda ni confirmado ni marcado `refund_due`. Va dentro del ítem, además, la frase de los README
y del docstring del webhook que dice que todo aviso firmado responde 200 (opcional de la fase F de BE-27).

## Evidencia en el código
- `app/services/payment_service.py:234-236` — la causa. Tras bloquear el intento por su referencia, sale sin escribir
  nada si ya tiene resultado, traiga el aviso lo que traiga:
  `if attempt is None or attempt.status is not PaymentStatus.pending:` / `return True`.
  Esa misma condición es hoy **la única deduplicación** del aviso repetido: no se compara `event.transaction_id` con
  `attempt.gateway_transaction_id` en ningún sitio.
- `app/services/payment_service.py:232-233` — un aviso `pending` sale antes, sin leer el intento (no afectado).
- `app/services/payment_service.py:258-268` — lo que escribiría el aviso si pasara: `status`, `gateway_transaction_id`,
  `payment_method`, `settled_at`, `refund_due`, sobre la misma fila, con `changed_fields`.
- `app/services/payment_service.py:189-197` — docstring de `handle_event`: "a notice that arrives twice counts once" y
  "of an attempt that already has its result, changes nothing" (la regla escrita en el código).
- `app/services/payment_service.py:151-163` — `start_payment`: con un intento `pending`, lo devuelve con su misma
  referencia (`:151-154`; el camino "pulsa Pagar antes de que llegue el rechazo"); sin él, crea otro con
  `reference=uuid4().hex` (`:156-163`; el camino de la ronda 2: el intento 9 de la reserva 31).
- `app/services/payment_service.py:140-141` — una reserva `confirmed` responde 409 antes de leer el intento abierto
  (`:151`): un intento `pending` de otra referencia no se devuelve nunca más una vez confirmada la reserva.
- `app/models/payment.py:89` — `reference: ... String(64), unique=True, index=True`: una referencia, un intento.
- `app/models/payment.py:92` — `gateway_transaction_id: ... String(64), unique=True, index=True`: un intento guarda
  **una sola** transacción; la segunda transacción de la misma referencia no tiene dónde guardarse sin pisar la primera.
- `app/models/payment.py:71-77` — `uq_payment_attempt_one_kept_approval` (`status = 'approved' AND NOT refund_due`,
  `:23`): una reserva conserva un solo pago aprobado.
- `app/models/payment.py:78-84` — `uq_payment_attempt_one_pending` (`status = 'pending'`, `:26`).
- `app/models/payment.py:66-70` — `ck_payment_attempts_refund_only_if_approved`.
- `app/models/payment.py:57-60` — docstring del modelo: `refund_due` marca un aprobado que no confirmó "because the
  reservation could no longer be paid or another payment had already confirmed it" (no contempla este caso).
- `app/repositories/payment_repository.py:52-72` — `lock_by_reference`: bloquea por referencia, no por transacción;
  docstring `:55-57`: "a notice that arrives twice, even at once, is applied once (ADR-0034)" (la deduplicación
  concurrente descansa en releer el estado ya no `pending`).
- `app/repositories/payment_repository.py:46-49` — `pending_attempt`: único lector del estado de un intento fuera del
  servicio y del modelo.
- `alembic/versions/b16d2a7c4e91_payment_attempts.py:23,47,52-55,61-79` — la migración que creó la tabla, sus índices
  únicos (`ix_payment_attempts_reference`, `ix_payment_attempts_gateway_transaction_id`) y los parciales.
- `app/api/routers/payment.py:11-12` — `EVENT_RECEIVED`: "What the webhook answers every event the gateway signed".
- `app/api/routers/payment.py:22-27` — docstring del webhook: "Every event the gateway signed answers 200, also one it
  sends again, one of an attempt nobody started, one that has not ended and one that is not about a payment".
  Inexacto (opcional de la fase F de BE-27): dos avisos firmados responden 400:
  - `app/adapters/fake_payment_gateway.py:143-146` — el falso valida `event: Literal["transaction.updated"]` (`:51`);
    un aviso firmado de otro tipo es `ValidationError` → `InvalidPaymentEventError` → 400.
  - `app/adapters/wompi_payment_gateway.py:198-199` — `if sorted(event.signature.properties) != _DECIDES_THE_PAYMENT:`
    / `raise ValueError(...)` → 400 (ADR-0035, punto 5). El de Wompi que no es de un pago devuelve `None`
    (`:196-197`) → 200.
- `README.md:244` y `README.es.md:241` — "Every signed notice answers 200 … one that is not about a payment" / "Todo
  aviso firmado responde 200 … y el que no trata de un pago". Misma inexactitud.

### Medido con el adaptador falso (sonda fuera del repo, sin tocar código ni tests)
Sonda de seis casos en el scratchpad, que importa los fixtures y ayudantes de `tests/test_payment_settlement.py` y
`tests/test_payment_webhook_route.py` sobre la base SQLite de la suite. Resultado literal (`6 passed in 0.29s`):

```
CASE1 attempts: [(1, 'declined', 'tx-declined', False)]
CASE1 reservation: pending
CASE1 audit rows added by approval: 0
CASE2 new attempt has other reference: True
CASE2 attempts: [(1, 'declined', 'tx-declined', False), (2, 'pending', None, False)]
CASE2 reservation: pending
CASE2 reservation after window: expired
CASE3 voided->approved attempts: [(1, 'voided', 'tx-1', False)]
CASE3 voided->approved reservation: pending
CASE3 error->approved attempts: [(1, 'error', 'tx-1', False)]
CASE3 error->approved reservation: pending
CASE4 attempts: [(1, 'approved', 'tx-1', False)]
CASE4 reservation: confirmed
CASE5 webhook codes: 200 200 {'success': True, 'message': 'Evento recibido.'}
CASE5 reservation via API: [(1, 'pending')]
CASE5 attempts: [(1, 'declined', 'tx-declined', False)]
```
(tupla: id, status, gateway_transaction_id, refund_due)

- **Caso 1** (lo que David midió, sin segundo intento): rechazo `tx-declined` y después aprobado `tx-approved` con la
  misma referencia → el intento sigue `declined` con `tx-declined`, la reserva `pending`, **cero** filas de auditoría.
  `tx-approved` no queda en ninguna tabla.
- **Caso 2** (la ronda 2 de David: reserva 31, intentos 8 y 9): tras el rechazo, "Pagar" crea el intento 2 con **otra**
  referencia; el aprobado llega sobre la vieja → intento 1 `declined`, intento 2 `pending`, reserva `pending`; pasada la
  ventana (marcada `expired` por SQL, como `_expire_all` de la suite, no por la tarea real) la reserva queda `expired`.
- **Caso 3** (aprobado después de `voided` o de `error`): mismo efecto que el caso 1. La condición `:235` no distingue.
- **Caso 4** (rechazo después de un aprobado, con otro id): se ignora; la reserva sigue `confirmed`. Con Wompi este orden
  no se da por su lado: no acepta otra transacción sobre una referencia aprobada (paso 1.3 de la ronda 1).
- **Caso 5** (por la ruta, `POST /pagos/eventos`): los dos avisos responden 200 con el mismo cuerpo; `/reservas/mias`
  muestra la reserva `pending`.

Sonda: `C:\Users\dalde\AppData\Local\Temp\claude\s\922730292670\scratchpad\be91_repro\` (no es durable). Caso 1, para
reescribirlo como test RED:

```python
attempt = await _start(payment_service, reservation, tourist)
await _notify(payment_service, gateway, attempt, PaymentStatus.declined, transaction_id="tx-declined")
await _notify(payment_service, gateway, attempt, PaymentStatus.approved, transaction_id="tx-approved")
# hoy: attempt declined/tx-declined, reservation pending, ninguna fila de auditoría nueva
```

## Ficheros afectados (mapa completo)
Código:
- `app/services/payment_service.py` — la causa (`:234-236`); el docstring de `handle_event` (`:189-197`) y el de
  `_settle` (`:214-231`) describen la regla; `start_payment` (`:140-163`) decide qué intento queda abierto.
- `app/repositories/payment_repository.py` — `lock_by_reference` (`:52-72`) y su docstring de idempotencia (`:55-57`);
  un cambio de la deduplicación (por transacción en vez de por estado) pasa por aquí o por una consulta nueva.
- `app/models/payment.py` — una fila guarda una sola transacción (`:92`, único) con una sola referencia (`:89`, único);
  docstring de `refund_due` (`:57-60`). Si el plan guarda las dos transacciones de una referencia, cambia el modelo.
- `alembic/versions/` — **migración: depende de la decisión.** Guardar la segunda transacción en la misma fila
  (pisando `status`/`gateway_transaction_id`, con la anterior solo en la auditoría) no pide migración. Conservar las dos
  en la base (otra fila con la misma referencia, otra columna u otra tabla) sí la pide, porque `reference` y
  `gateway_transaction_id` son únicos (`b16d2a7c4e91`, `:61-66`).
- `app/api/routers/payment.py` — docstring `:22-27` y docstring de `EVENT_RECEIVED` `:12` (el 200 de "todo aviso
  firmado"). Solo texto; la conducta no cambia.
- `app/adapters/fake_payment_gateway.py`, `app/adapters/wompi_payment_gateway.py` — **no cambian**; citados como
  evidencia del 400 a dos avisos firmados (`:143-146` y `:198-199`).

Tests que fijan hoy "cuenta el primer resultado" o dependen de él:
- `tests/test_payment_settlement.py:173-183` — `test_the_same_notice_twice_counts_once`: mismo aviso, mismo
  `transaction_id` (`fake-1`) dos veces → sin segunda fila de auditoría. Sigue siendo válido si la deduplicación pasa a
  ser por transacción; se rompe si un cambio deja de deduplicar.
- `tests/test_payment_webhook_route.py:91-103` — `test_the_same_notice_twice_answers_200_and_counts_once`: lo mismo por
  la ruta (`len(_audit_updates) == 2`).
- `tests/test_payment_settlement.py:186-203` — `test_a_refused_attempt_keeps_the_reservation_and_the_next_one_pays_it`:
  rechazo en un intento, aprobado en **otro** (otra referencia, `fake-2`). No pasa por la condición `:235`; no cambia.
- `tests/test_payment_settlement.py:370-392` — `test_a_second_approval_of_a_paid_reservation_waits_to_be_refunded`:
  la red de `refund_due` para un segundo aprobado de otra referencia; es la conducta de referencia para "aprobado sobre
  la referencia vieja cuando el intento nuevo ya pagó".
- `tests/test_payment_service.py:158` — `test_an_attempt_with_its_result_lets_the_next_call_start_a_new_one`: fija que
  tras un resultado "Pagar" crea otra referencia (el camino del caso 2); no cambia salvo que el plan lo decida.
- `tests/test_payment_repository.py:109-171` — `lock_by_reference` (lectura, `FOR UPDATE`, `populate_existing`); cambia
  solo si cambia ese método.
- `tests/test_migration_payment_attempts.py:108-269` — índices y CHECKs de `b16d2a7c4e91`; cambia solo si hay migración.
- Ningún test cubre hoy un aviso con resultado y **otro** `transaction_id` sobre un intento que ya tiene resultado
  (grep de `transaction_id="` en `tests/`: solo `fake-1`, `fake-2` en intentos distintos y el id de Wompi del adaptador).

Documentos que escriben la regla (fuera del código; los toca el plan o un humano):
- `docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md:92-93` (punto 7, idempotencia),
  `:107-109` (punto 9: "un segundo aviso del mismo intento espera y después lo encuentra con resultado"),
  `:122-132` (punto 11: "Si la pasarela avisara de otra transacción con una referencia que ya tiene resultado,
  tampoco: Wompi no deja usar dos veces una referencia" `:125-126`, falso medido; y "el turista no puede volver a pagar
  hasta que el aviso llegue" `:131-132`, falso: recibe el mismo intento y Wompi acepta otra transacción). Un ADR
  aceptado no se edita: se supersede (AGENTS §7).
- `docs/adr/0035-…-darlo-por-bueno.md:16-17` ("Lo demás de ADR-0034 sigue vigente … la idempotencia") y `:76-82`
  (punto 7: el análisis del id recortado se apoya en "el aviso verdadero de ese intento ya no cuenta (ADR-0034,
  punto 7)").
- `AGENTS.md:119` — "y cuenta el primer resultado de cada intento". Solo por PR humano.
- `docs/CONTEXT.md:244` — viñeta de pagos de §4: "y cuenta el primer resultado de cada intento".
- `README.md:244`, `README.es.md:241` — el 200 de "todo aviso firmado".

## Rincones no mencionados por la fuente
- **La deduplicación del aviso repetido es la misma línea que causa el defecto** (`payment_service.py:235`): no hay
  otra comparación por `transaction_id`. Quitar o relajar la condición sin poner otra deduplicación rompe
  `test_the_same_notice_twice_counts_once` y su gemelo de la ruta, y en PostgreSQL deja de serializar dos avisos
  simultáneos del mismo pago (`payment_repository.py:55-57`; ADR-0034, punto 9).
- **ADR-0035, punto 7 (`:76-82`) depende de la regla:** Wompi no firma la referencia; un aviso real con la referencia
  cambiada hoy solo puede cerrar un intento `pending`. Si un intento con resultado pasa a aceptar otra transacción, ese
  análisis se amplía a intentos ya cerrados (el índice único de `gateway_transaction_id` sigue frenando un id ya
  contado, no uno recortado). El ADR nuevo tiene que decir si el punto 7 de ADR-0035 sigue valiendo.
- **El intento abierto de otra referencia** (caso 2): si el aprobado de la referencia vieja llegara a confirmar la
  reserva, el intento nuevo queda `pending` para siempre — `start_payment` responde 409 a una reserva `confirmed` antes
  de leerlo (`:140-141`) — y, si el turista lo paga también, queda `approved` + `refund_due` (la red del test `:370`).
  ADR-0034, punto 11, ya declara "queda `pending` para siempre" para reservas que no se pueden pagar, no para este caso.
  Y si el intento nuevo ya pagó y confirmó, el aprobado de la referencia vieja tiene que acabar `refund_due`: hoy no deja
  rastro en la base (caso 1: ninguna fila, ninguna auditoría); su único registro es el panel de Wompi.
- **El servicio no registra nada** (ni `logging`) cuando descarta un aviso de un intento con resultado: el webhook
  responde 200 y nada en la aplicación deja ver que se descartó un cobro.
- `docs/adr/0034-…:131-132` (el turista "no puede volver a pagar hasta que el aviso llegue"), además de las frases que
  cita la fila.

## Patrones de detección (copiables)
```bash
# La causa: el corte por estado del intento ya liquidado
grep -n "attempt.status is not PaymentStatus.pending" app/services/payment_service.py
# ¿Hay una deduplicación por transacción? (hoy: solo el modelo :55,:92 y la escritura de payment_service.py:260; ninguna comparación)
grep -rn "gateway_transaction_id" app --include=*.py
# Dónde se escribe la regla "cuenta el primer resultado"
grep -rn "cuenta el primer resultado\|already has its result\|arrives twice\|counts once\|is applied once" app AGENTS.md docs/CONTEXT.md docs/adr --include=*.py --include=*.md
# Frases de ADR-0034 punto 11 desmentidas por la medición
grep -n "Wompi no$\|deja usar dos veces una referencia\|el turista no puede" docs/adr/0034-*.md
# El 200 de "todo aviso firmado" (opcional de la fase F de BE-27)
grep -n "Every signed notice answers 200\|Todo aviso firmado responde 200" README.md README.es.md
grep -n "Every event the gateway signed\|every event the gateway signed" app/api/routers/payment.py
# Los dos avisos firmados que responden 400
grep -n "Literal\[\"transaction.updated\"\]\|_Event.model_validate_json" app/adapters/fake_payment_gateway.py
grep -n "!= _DECIDES_THE_PAYMENT" app/adapters/wompi_payment_gateway.py
# Lectores de refund_due y del estado del intento
grep -rn "refund_due\|PaymentStatus.pending" app alembic --include=*.py
# Tests que no cubren el caso: ninguno manda otro transaction_id al mismo intento
grep -rn "transaction_id=\"" tests --include=*.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `d00dc57` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` =
  `git rev-parse origin/develop` = `d00dc57e911fe8b6da4845189bdd182838b63f55`: precondición cumplida).
- Comando: `./venv/Scripts/python.exe scripts/check.py` (desde `C:\projects\ecotur-asoprado`, Python 3.14.3).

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
- pytest: `1517 passed, 61 warnings in 70.78s (0:01:10)` · 0 failed.
- Cobertura total: `99.29%` (`TOTAL 1950 10 298 6 99.29%`; mínimo exigido 92.0%). Los módulos de pagos están en los
  "52 files skipped due to complete coverage" (100%).
- ruff format: `120 files already formatted` · ruff check: `All checks passed!` (0 errores).
- mypy: `Success: no issues found in 115 source files` (0 errores).
- import-linter: `Contracts: 4 kept, 0 broken.` — los cuatro KEPT: "Capas: api | cli -> adapters -> services ->
  repositories -> models", "Los servicios y los adaptadores no conocen el transporte HTTP", "Los repositorios solo
  conocen SQLAlchemy y los modelos", "Los modelos y los schemas no dependen de capas superiores".
- docs: "Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5
  deadline)."
- La compuerta pasa antes de tocar nada.

## Conclusión para el planificador
- Resolver: un aviso con resultado final y **otro** `transaction_id` sobre un intento que ya tiene resultado no puede
  perderse sin rastro; como mínimo, un aprobado tiene que confirmar la reserva (si `_may_confirm` lo permite) o quedar
  `refund_due`. Los órdenes a decidir, medidos aquí: aprobado tras `declined`/`voided`/`error`, y aprobado sobre la
  referencia vieja con un intento nuevo `pending` (caso 2) o ya aprobado. Rechazo tras aprobado: Wompi no lo produce.
- La deduplicación del aviso repetido vive hoy en la misma condición (`payment_service.py:235`); el plan tiene que poner
  la nueva (por `transaction_id`) en el mismo cambio, con `test_the_same_notice_twice_counts_once` y su gemelo de la ruta
  en verde, y mantener el orden de bloqueo intento → reserva (ADR-0034, punto 9).
- Decisión que pide ADR propio (supersede ADR-0034, puntos 7 y 11; revisa ADR-0035, punto 7) y de ella sale la
  migración: pisar la fila no la pide; conservar las dos transacciones de una referencia sí (`reference` y
  `gateway_transaction_id` únicos). Qué pasa con el intento nuevo `pending` cuando la reserva se confirma por la
  referencia vieja.
- Va dentro: corregir la frase del 200 en `README.md:244`, `README.es.md:241` y `app/api/routers/payment.py:12,22-27`;
  `CONTEXT.md:244`. `AGENTS.md:119` solo por PR humano. No tocar los adaptadores (su 400 es la conducta decidida, ADR-0035)
  ni `start_payment` salvo que el ADR lo decida.
- Riesgos: romper la idempotencia ante reintentos de Wompi (hasta 24 h); ensanchar la superficie de ADR-0035 punto 7
  (referencia sin firmar) a intentos ya cerrados; violar `uq_payment_attempt_one_kept_approval` si dos aprobados de una
  reserva acaban sin `refund_due`; lo concurrente solo se prueba en PostgreSQL (SQLite ignora `FOR UPDATE`).

## Adenda — decisiones de David antes de planear (21 dic 2026, de las 17:01 a las 17:47; escrita el 21 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera una propuesta
razonada, con alternativas medidas y tu recomendación, y la elección la aprueba David en el plan; lo demás (fases,
tests, commits) es suyo. Regla del verificador: no reescribir, añadir. **Veredicto aceptado: confirmada. Línea base
aceptada:** `d00dc57`, con la compuerta completa en verde (1517 passed · 99,29 % · ruff 0 en 120 · mypy 0 en 115 · 4
kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había
decidido en la fila BE-91 y en las filas y los ADR que la citan (`docs/backlog.md:85`, `:149` y `:208`; ADR-0034,
ADR-0035 y ADR-0009). La sección B son sus decisiones del 21 dic sobre este ítem. El texto literal de cada mensaje
suyo está en `docs/bitacora/2026-12-21.md`.

Contraste de la sesión Mentor contra el código de `1800378` (solo lectura; no repitió la sonda de seis casos ni la
compuerta): coinciden `app/services/payment_service.py:140-141`, `:151-163`, `:189-197`, `:232-236` y `:258-268`;
`app/models/payment.py:57-60`, `:66-84`, `:89` y `:92`; `app/repositories/payment_repository.py:46-49` y `:52-72`;
`app/adapters/fake_payment_gateway.py:51` y `:143-146`; `app/adapters/wompi_payment_gateway.py:196-199`;
`app/api/routers/payment.py:11-12` y `:22-27`; `alembic/versions/b16d2a7c4e91_payment_attempts.py:61-66`;
`tests/test_payment_service.py:158`; `docs/CONTEXT.md:244`; y dos `grep` (`gateway_transaction_id` en `app/`: tres
líneas y ninguna comparación; `transaction_id="` en `tests/`).

**Calibre de este ítem, según el mapa de archivos de la verificación y la decisión B2: mediano,** por una migración
con su archivo de tests y un ADR, nuevos, y unos diez archivos que se tocan (`app/services/payment_service.py`,
`app/repositories/payment_repository.py`, `app/models/payment.py`, `app/api/routers/payment.py`, los dos README y los
tests del servicio, de la ruta, del repositorio y de la migración de pagos), con dinero, un cambio de esquema sobre
una tabla que ya tiene filas y la única comprobación que hoy impide contar dos veces un aviso. **Medición decidida por
David: completa** (B3).

### A. Decidido antes de esta adenda (transcrito de las filas del backlog y de los ADR)

- **A1. Qué es el ítem** (fila BE-91; David, 21 dic, 12:06 y 12:36): un pago aprobado sobre un intento que ya tenía un
  rechazo se ignora, y el turista paga sin que su reserva se confirme. Es un ítem propio, con su verificación, su plan
  y su ADR; de severidad Alta. La fila dice además "hecho antes de usar llaves de producción de Wompi": lo escribió la
  sesión Mentor de BE-27, y David no lo ha confirmado de forma expresa.
- **A2. Lo que David midió contra el entorno de pruebas de Wompi el 21 dic,** con avisos reales por un túnel (fila
  BE-91):
  - Sobre una referencia ya **aprobada,** la página de Wompi no deja pagar: "La referencia ya ha sido usada" (paso 1.3
    de su ronda 1).
  - Sobre una referencia **rechazada** sí deja: la referencia `0c0b215eb52a45ddaa072bd28316892c` tiene la transacción
    `12178768-1797872351-40585`, declinada (11:59), y la `12178768-1797872422-88872`, aprobada (12:00) (paso 1.4).
  - Paso 2.5b: la reserva 31 tiene el intento 8, de referencia `ed8db0dd0bbf4bcfbdc9b262319a7f7b`. Wompi rechazó su
    primer pago (`12178768-1797880434-78870`, 14:13) y aprobó el segundo sobre la misma referencia
    (`12178768-1797880644-88806`, 14:17). Entre los dos, "Pagar" creó el intento 9, con la referencia
    `fe6d8412f48a4eed8638caa13350232b`. La aplicación respondió `200 OK` a los dos avisos; después del segundo, el
    intento 8 sigue `declined`, el 9 `pending` y la reserva `pending`.
  - Pasado el plazo de la reserva (`expiration-time`), la página de Wompi no deja pagar: "Ha terminado el plazo para
    realizar este pago" (paso 1.1; visto con una página abierta por primera vez).
  - Del aviso real: `signature.properties` trae el id, el estado y el monto, en ese orden; el id de la transacción
    tiene 8, 10 y 5 cifras; el aviso sale unos siete segundos después de terminar la transacción.
  - **Sin ver:** qué hace Wompi con una referencia cuya primera transacción sigue `PENDING`; un pago enviado justo
    antes del plazo y aprobado después; y volver a una página rechazada con el plazo ya vencido.
- **A3. Cómo llega un turista al caso** (fila BE-91): vuelve atrás en el navegador desde "Pago rechazado" y paga con
  otra tarjeta en la misma página; o pulsa "Pagar" antes de que llegue el aviso del rechazo y recibe el mismo intento,
  con la misma referencia (ADR-0034, punto 6).
- **A4. Va dentro de este ítem el opcional de la auditoría de la fase F de BE-27** (David, 21 dic, 15:09):
  `README.md:244`, `README.es.md:241` y el docstring del webhook (`app/api/routers/payment.py:22-27`; la verificación
  añade `:12`) dicen que todo aviso firmado responde 200, y dos avisos firmados responden 400
  (`app/adapters/fake_payment_gateway.py:143-146` y `app/adapters/wompi_payment_gateway.py:198-199`). **La conducta es
  la decidida y no cambia; se corrige la frase.** `AGENTS.md` ya lo dice exacto.
- **A5. De ADR-0034 sigue vigente, y el plan lo respeta,** todo lo que B1 y B2 no cambian:
  - Punto 4: cada intento queda guardado, también el rechazado, con su hora y su resultado (el caso de David: la
    turista rechazada a las 10:05 y aprobada a las 10:20, que reclama dos débitos, se responde con esas filas). La
    base garantiza que una transacción de la pasarela se guarda una sola vez, que una reserva conserva un solo pago
    aprobado (`uq_payment_attempt_one_kept_approval`), que tiene a lo sumo un intento sin resultado
    (`uq_payment_attempt_one_pending`), que solo un pago aprobado puede quedar por devolver, que el monto es positivo
    y que borrar una reserva no borra sus intentos (`ON DELETE RESTRICT`).
  - Punto 6: un solo intento abierto por reserva; mientras espera su resultado, "Pagar" lo devuelve, y después de un
    resultado crea otro, con otra referencia.
  - Punto 7, en sus códigos: el aviso sin firma válida, o que no se puede leer, responde 400 y no escribe nada; los
    demás responden 200, también el repetido, el de un intento que nadie empezó y el de una transacción que no
    terminó. **Un aviso que llega dos veces cuenta una.**
  - Punto 8: qué hace un pago aprobado. Confirma la reserva si el monto cobrado es el del intento, la reserva está
    `pending` o `expired`, y su paquete sigue ofreciendo su fecha; una vencida, solo con la fecha libre (lo decide
    `uq_reservation_active_service_date`) y su día por delante. En cualquier otro caso queda `approved` y
    `refund_due`, y la reserva no cambia.
  - Punto 9: quien bloquea las dos filas lo hace en orden, intento y después reserva; cuando el índice de fechas
    rechaza la confirmación, se deshace todo y el aviso se aplica otra vez sin confirmar; sin `SAVEPOINT`.
  - Punto 10 y ADR-0021: cada cambio deja su fila de auditoría, de autor `system`, con lo que cambió; un alta se
    audita después de guardar, con lo guardado.
  - Punto 11: nadie devuelve de forma automática un pago `refund_due` hasta la fila BE-71.
- **A6. De ADR-0035 no cambia nada del adaptador:** ni el 400 del aviso de un pago cuya lista firmada no es
  exactamente el id, el estado y el monto (punto 5), ni el `None` del aviso firmado que no es de un pago (punto 6). Su
  punto 7 es un límite aceptado por David (21 dic, 08:47): la firma no cubre la referencia; contrastar cada aviso con
  Wompi es la fila BE-89, en `B-FUTURO`.
- **A7. Cambiar una decisión de un ADR aceptado es un ADR nuevo, no un addendum** (ADR-0009, punto 3; AGENTS §7). Hoy
  el siguiente número libre es el 0036. Es una consecuencia que la sesión Mentor le llevó a David (16:49 y 17:26); no
  la ha confirmado de forma expresa.
- **A8. El código nuevo no confirma en el repositorio:** añade y vuelca, y el servicio cierra su transacción con la
  `UnitOfWork`; su auditoría va con `stage_transaction` (ADR-0030).
- **A9. El esquema** (AGENTS §2 y §3): todo cambio va por Alembic; modelos en estilo 2.0; un índice único parcial
  lleva la misma condición en `postgresql_where` y en `sqlite_where`; una clave primaria no lleva `index=True`; un
  modelo nuevo se exporta en `app/models/__init__.py`. La cadena de migraciones tiene una sola cabeza, hoy
  `b16d2a7c4e91` (`tests/test_migration_chain.py`).
- **A10. Registrar por qué se rechaza o se descarta un aviso es la fila BE-90,** en `B-FUTURO` (David, 21 dic, 09:43):
  este ítem no estrena `logging`.

### B. Decidido por David el 21 dic

- **B1. Un pago aprobado que llega, con otra transacción, sobre un intento cuyo resultado era un rechazo, cuenta**
  (17:39): confirma la reserva. Su frase: "por logica yo dgo si, que ese segundo pago apruebe la reserva". Lectura de
  la sesión Mentor, que David oyó antes de decidir (17:26) y no corrigió: ese pago se trata como cualquier pago
  aprobado (A5, punto 8), es decir, confirma si la reserva todavía se puede pagar, y si no, queda `approved` y
  `refund_due`; y lo mismo vale después de `voided` o de `error`. **Su caso** (17:39): un turista cuyo pago se rechazó
  vuelve más tarde, paga sobre la misma página, y otra persona ya tiene la fecha. La sesión le respondió con la regla
  de A5, punto 8: a la otra reserva no se le quita la fecha, y ese pago queda guardado y por devolver.
- **B2. Una fila por transacción** (17:39): el pago rechazado y el aprobado de una misma referencia quedan los dos
  guardados en la base, cada uno en su fila; no basta con que el anterior quede solo en la auditoría. Su frase: "como
  es dinero, no hay de otra sino que vaya en una fila por transacción". Es la segunda de las dos opciones que la
  sesión Mentor le llevó, "En la misma fila" y "Una fila por transacción", contra la recomendación de la sesión, que
  era la primera. **Consecuencia:** el ítem cambia el esquema y lleva migración. Con qué forma, es C1.
- **B3. El plan va con medición completa** (17:47), avisada antes por la sesión Mentor con su razón (cambia el esquema
  y la única línea que hoy impide contar dos veces un pago) y con el dato de lo que cuesta: es la de la sección D.

### C. Propón (alternativas medidas; la elección la aprueba David en el plan)

Nada de esta sección es decisión de David: donde la sesión Mentor lee o sugiere algo, es suyo.

- **C1. La forma de "una fila por transacción"** (B2). Mide al menos estas dos: (a) otra fila en `payment_attempts`
  con la misma referencia, de modo que la referencia deja de ser única; y (b) una tabla nueva de transacciones, hija
  del intento. De cada una: la migración, su vuelta atrás y qué hace con las filas que ya existen (la base de
  `develop` y la local de David las tienen, y no se pueden perder); qué garantiza la base y qué decide el código (A5,
  punto 4); cómo se busca y se bloquea por referencia cuando una referencia tiene más de una fila
  (`app/repositories/payment_repository.py:52-72`); qué tests de `tests/test_migration_payment_attempts.py` y de
  `tests/test_payment_repository.py` cambian; y cuántos archivos toca. Si ves una tercera forma mejor, mídela también.
- **C2. Cómo se deja de contar dos veces un aviso.** Hoy lo hace la misma condición que causa el defecto
  (`app/services/payment_service.py:235`). Propón la nueva, por el id de la transacción, que ya tiene índice único
  (`app/models/payment.py:92`): el mismo aviso dos veces cuenta una, también si llegan a la vez en PostgreSQL (A5,
  puntos 7 y 9). `test_the_same_notice_twice_counts_once` (`tests/test_payment_settlement.py:173`) y su gemelo de la
  ruta (`tests/test_payment_webhook_route.py:91`) siguen en verde sin tocarlos. Di qué pasa cuando dos avisos iguales
  llegan a la vez y el índice único rechaza al segundo, y qué orden de bloqueos queda.
- **C3. La tabla de casos:** qué hace un aviso con resultado final y otro id de transacción sobre una referencia que
  ya tiene un resultado. Como mínimo: aprobado después de `declined`, de `voided` y de `error` (B1); un segundo
  rechazo después de un rechazo (lectura de la sesión Mentor: por B2 se guarda en su fila, y la reserva no cambia); un
  rechazo después de un aprobado (Wompi no lo produce; hoy se ignora y la reserva sigue `confirmed`: caso 4 de la
  sonda); y un aprobado después de un aprobado (Wompi no lo produce; lectura de la sesión Mentor: por A5, punto 8,
  queda `refund_due`). Cada caso, con su test, por el servicio y, donde cambie algo que ve el cliente, por la ruta.
- **C4. El intento abierto de otra referencia** (caso 2 de la sonda; la reserva 31, con el intento 9). Cuando la
  reserva se confirma por la referencia vieja, el intento nuevo queda `pending`, y `start_payment` ya no lo devuelve
  (`app/services/payment_service.py:140-141`). Propón si se queda así o si se cierra, y con qué resultado; y fija con
  un test que, si el turista lo paga también, ese pago queda `approved` y `refund_due`. Lectura de la sesión Mentor,
  dicha a David (17:26) y sin su confirmación expresa: se queda `pending`.
- **C5. `start_payment`:** di si algo cambia en "Pagar" (`app/services/payment_service.py:140-163`) con la forma que
  recomiendes. La verificación pide no tocarlo salvo que el ADR lo decida.
- **C6. La auditoría de la transacción nueva** (A5, punto 10): qué fila deja el pago que llega sobre una referencia
  con resultado, y con qué `changes`; y la de la reserva, si se confirma.
- **C7. El ADR nuevo** (A7), que escribe una fase del plan y queda aceptado al aprobarlo David. Di, frase por frase,
  qué supersede de ADR-0034: el punto 7 ("cuenta el primer resultado final de cada intento; un intento que ya tiene
  resultado no cambia"), el punto 9 ("un segundo aviso del mismo intento espera y después lo encuentra con
  resultado"), las dos frases del punto 11 que la medición desmintió (`:125-126` y `:131-132`) y, del punto 4, lo que
  deje de ser único. Y di qué pasa con ADR-0035, punto 7 (`:76-82`), que se apoya en la regla que cambia: desde este
  ítem, un aviso aprobado real con la referencia cambiada puede caer también sobre un intento que ya tiene resultado,
  y no solo sobre uno abierto; di qué lo acota y que cerrarlo es la fila BE-89. Lectura de la sesión Mentor, dicha a
  David (17:26) y sin su confirmación expresa: lo acepta dentro del límite de A6. Su evidencia son las mediciones de
  A2 y las tuyas.
- **C8. Los textos:** la frase exacta de `README.md:244`, de `README.es.md:241` y de `app/api/routers/payment.py:12` y
  `:22-27` (A4); y los docstrings que describen la regla vieja (`app/services/payment_service.py:189-197` y
  `:214-231`, `app/repositories/payment_repository.py:55-57` y `app/models/payment.py:51-62`).
- **C9. Lo que este ítem le pide al cliente** (fila FE-13) **y lo que deja a la consulta completa de una reserva**
  (fila BE-77), que leerá estas filas.
- **C10. Los pasos de David,** después de la última fase de código y antes del PR, y uno después del merge:
  1. Contra su PostgreSQL local: la migración de ida y de vuelta sobre su base, que tiene filas (entre ellas el
     intento 8, `declined`, de la reserva 31); y dos avisos iguales a la vez.
  2. Contra el entorno de pruebas de Wompi, con ngrok: repetir el paso 2.5b y ver la reserva `confirmed`, con las dos
     transacciones guardadas; el caso con un intento nuevo abierto (rechazo, "Pagar" otra vez, y pagar en la página
     vieja); y volver con "atrás" a una página rechazada con el plazo ya vencido (A2, sin ver).
  3. Después del merge y del CD, en `develop`, donde la migración corre sola (`alembic upgrade head`): un pago
     rechazado y después aprobado sobre la misma página confirma la reserva.
- **C11. El texto de AGENTS §3** (`AGENTS.md:119`, "y cuenta el primer resultado de cada intento"): proponlo como
  residual; David lo lee entero y autoriza a la sesión Mentor a colocarlo después de la última auditoría.

### D. Avisos para planear y ejecutar

- **Medición completa (B3),** como en BE-16, BE-17, BE-70 y BE-82: en copias `git archive` del `HEAD`, nunca sobre el
  árbol, con `./venv/Scripts/python.exe` por ruta; RED y GREEN de cada fase; la compuerta completa del estado final;
  los mutantes de cada fase en su copia, y entre ellos los de la regla que decide si un pago cuenta y los de la que
  impide contarlo dos veces; cada alternativa de C, medida; los comandos de la Verificación final; y los Anexos,
  extraídos de `plan.md`, aplicados en orden con `git apply` sobre una copia limpia. Una corrida a la vez. Declara qué
  mediste y qué no.
- **La cobertura no baja** (AGENTS §6; línea base, 99,29 %) **y los tests no bajan** (1517). Si borras o reescribes
  algún test, dilo arriba del resumen, con la tabla del estado final frente a la línea base.
- **Lo que no puedes medir:** nada contra la base de David. **No leas `.env`.** El ítem toca `app/models/` y
  `alembic/`: la migración se mide en SQLite, y su SQL para PostgreSQL, generado sin base, como hacen los tests de las
  migraciones que ya existen. Lo que escribas de PostgreSQL o de Wompi sin haberlo medido, márcalo "de memoria": en
  los pasos de David, solo lo que vaya en negrita detiene.
- **Los pasos de David** van para `cmd`: un comando por bloque y cada `set` en el suyo, líneas cortas, lo esperado
  aparte, la ventana de cada bloque dicha en él, y de un bloque que no imprime nada se dice qué hace. Ninguna clave ni
  token en lo que se pega (el token se comprueba con `echo [%TOKEN:~0,3%]`, que da `[eyJ]`, y dura 30 minutos); las
  capturas, después de `cls`. El primero comprueba, con una lectura desde la aplicación y otra desde el contenedor,
  que las dos ven la misma base antes de cambiar nada. Un paso que cambia el `.env` lo comprueba con `findstr` antes
  de seguir, y uvicorn se reinicia tras cada cambio. En su Windows un PostgreSQL instalado escucha en el puerto 5433 y
  `docker-compose.yml` reserva el 8000: el 21 dic uvicorn corrió en el 8001, comprobado antes con `netstat`. Su
  contenedor es `ecotur_postgres`, en el 5432, y su base está en la revisión `b16d2a7c4e91`.
- **De Wompi y de ngrok, para sus pasos:** ninguna llave de Wompi, tampoco de prueba, va en el repositorio ni en el
  plan: están en el `.env` de David, que hoy tiene `PAYMENT_GATEWAY=fake`. Todo lo del panel se hace con la franja
  "Estás en Sandbox" a la vista. **La URL de eventos de Sandbox apunta hoy a la Web App de `develop`,** que cobra en
  el entorno de pruebas desde el 21 dic: la ronda con ngrok la cambia a la dirección del túnel y, al terminar, la
  devuelve a `develop`. ngrok está instalado en su máquina; su inspector está en `http://localhost:4040`. Del cuerpo
  de un aviso real se piden los datos que hacen falta, no el cuerpo: lleva datos personales. Sin red: no necesitas
  abrir ninguna página de Wompi; lo medido está en A2.
- **Las fuentes del ADR:** ninguna se cita de memoria; cada una, leída entera o marcada como extracto, con su fecha de
  lectura. Bajo "decidido por David" va solo lo suyo: lo que diga la sesión Mentor o lo que propongas tú se atribuye a
  quien lo dice.
- **Los commits:** un commit lleva `!` solo si cambia una ruta, un código o un cuerpo que ya existe (ADR-0025).
- **`docs/CONTEXT.md:244`,** que la conclusión lista entre lo que va dentro, no es del plan: `docs/CONTEXT.md`,
  `docs/PLAN.md` y `docs/backlog.md` los pone al día la sesión Mentor en el cierre del ítem.

### Fuera de este ítem

Contrastar cada aviso con la transacción que tiene Wompi (fila BE-89); registrar por qué se rechaza o se descarta un
aviso (fila BE-90); devolver dinero (fila BE-71); la consulta completa de una reserva (fila BE-77); el cliente (fila
FE-13); exigir el orden de la lista firmada (ADR-0035, punto 7); y los dos adaptadores, que no cambian (A6).
