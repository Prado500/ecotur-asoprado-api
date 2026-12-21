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
