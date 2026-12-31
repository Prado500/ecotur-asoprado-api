# Verificación — BE-72: el turista cancela su reserva, pagada o sin pagar

**Veredicto:** confirmada, en sus dos cancelaciones
**Fuente del ítem:** `docs/backlog.md:130` (§A, fila BE-72; no remite a ningún tag del informe). Contexto: `docs/bitacora/2026-12-30.md:276-288`
**Fecha:** 30 dic 2026

## Qué describe el ítem
Un turista no puede cancelar una reserva suya. Faltan las dos cancelaciones de su lado: la de una reserva sin pagar, sin dinero ni
penalización; y la de una pagada, que devuelve por la pasarela el 80 % si cancela hasta 36 horas antes (contadas hacia atrás desde
las 23:59 del día anterior al de la reserva) y nada después. Cada una queda registrada (quién y cuándo). No contiene lo que cancela
ASOPRADO `(backlog BE-71)` ni borrar la cuenta `(backlog BE-85)`.

## Evidencia en el código

**(1) Nadie escribe `cancelled`. El estado existe y todos los lectores lo entienden.**
- `app/models/reservation.py:35` — el valor está en el enum, y en PostgreSQL desde `alembic/versions/b19c3f5a7b32_reservations.py:21`.
- Las únicas escrituras de `status` son tres: `app/services/reservation_service.py:232` (`pending`),
  `app/repositories/reservation_repository.py:361` (`confirmed`) y `:380` (`expired`).
- Lo leen ya: el grupo `cancelled` (`reservation_repository.py:171-172`), los conteos (`:657`, `:718`) y los filtros (`:196`).
- `app/models/reservation.py:15` y `:18` — los dos índices parciales sueltan la fecha y el cupo de "una sin pagar" al pasar a `cancelled`.

**(2) No hay ruta.**
- `app/api/routers/reservation.py:79-320` y `app/api/routers/payment.py:15` — nueve rutas, ninguna cancela. Ejecutado: seis formas
  probables (`DELETE`, `PATCH`, `/cancelar`, `/cancelacion`) responden 405 o 404, y ningún camino del `openapi()` contiene "cancel".

**(3) No hay nada para devolver dinero.**
- `app/services/payment_gateway.py:64-91` — el puerto tiene `start_payment` e `interpret_event`, y ninguna operación de devolver. Es síncrono.
- `app/adapters/wompi_payment_gateway.py:3` — "It calls nothing". `app/core/config.py:82-84` — sin llave privada; `.env.example:76` dice que no se escriba.
- Ningún módulo de `app/` importa un cliente HTTP. `httpx` está solo en el extra `test` (`pyproject.toml:34`); `aiohttp` sí es de ejecución (`:26`).
- `app/models/payment.py:91-99` — un pago guarda `amount` y el booleano `refund_due`. No hay columna para cuánto se devuelve, ni para si se devolvió, cuándo o con qué id.

**(4) La regla del 80 % y de las 36 horas solo existe como texto.**
- `app/core/terms.py:34-38` — la promete, "por la pasarela de pagos". Ningún código calcula ese límite ni ese porcentaje.

**(5) No hay dónde leer quién canceló, fuera de la auditoría.**
- `app/models/reservation.py:130-143` — sin columna de cuándo ni de quién. `app/services/audit_service.py:137` (`stage_transaction`) sirve tal
  cual: un `UPDATE` de `status` con la cédula del turista cumple ADR-0021 sin migración.

## Contraste de lo que la fila da por leído
| Afirmación de la fila | Resultado |
|---|---|
| `ReservationStatus.pending` da dos líneas, `reservation_service.py:232` y `payment_service.py:92` | Cierto. La primera es el alta; la segunda, `_may_confirm`, que además recibe `live` |
| Hoy un turista no suelta su `pending` | Cierto. Ejecutado: otra reserva suya responde 409, y 201 en cuanto la fila pasa a `cancelled` |
| Para el 3, el límite es el 1 a las 11:59 | Cierto. Calculado con `COLOMBIA_TZ`: `2027-03-01T11:59-05:00` para el 3 mar 2027 |
| `users.terms_accepted_at` puede estar vacía | Cierto (`app/models/user.py:97`; solo la escribe `app/services/user_service.py:157`) |
| Wompi solo anula, solo tarjeta, con llave privada, "con un ejemplo sin monto" | **Incompleto:** ver la sección siguiente |

## Lo que dice Wompi sobre devolver (leído el 30 dic; nada probado)
- **La anulación admite un monto opcional.** La referencia de la API (https://app.swaggerhub.com/apis-docs/waybox/wompi/1.2.0, leída en su JSON)
  declara en `POST /transactions/{transaction_id}/void` un cuerpo no obligatorio, "Valor de la anulación", con `amount_in_cents`. La guía
  (https://docs.wompi.co/docs/colombia/transacciones/) solo da el ejemplo sin cuerpo, y de ahí venía la nota de la fila.
  **Una anulación del 80 % puede existir para tarjeta. No está probado que funcione,** ni hasta cuándo se puede pedir, ni qué aviso manda.
- **Solo para tarjeta** (`CARD`), sobre una transacción aprobada y con la llave privada. La guía añade "solo disponible para ciertos estados".
- **Para lo demás (Nequi, PSE, Bancolombia) no aparece ninguna operación.** "refund" y "reembolso" no salen en la referencia.
- "Pagos a terceros" (https://docs.wompi.co/docs/colombia/que-es-pagos-a-terceros/) nombra "Reembolsos" entre sus usos. Es otro producto, con otras
  llaves y desde una cuenta con saldo, y paga a una cuenta bancaria o llave Bre-B del turista, que la aplicación no pide ni guarda.

## Ficheros afectados (mapa completo)
**Cancelar (las dos)**
- `app/api/routers/reservation.py` — la ruta, con `TouristDep` y el id acotado (`_DetailId`, `:46`).
- `app/services/reservation_service.py` o un servicio nuevo — la regla; `:244-245`, el texto "páguela o espere a que venza", que deja de ser completo.
- `app/repositories/reservation_repository.py` — la escritura de `cancelled`, junto a `confirm` (`:342`); `lock` (`:312`) ya sirve.
- `app/services/availability_rules.py` — el sitio del límite de 36 horas (tiene `COLOMBIA_TZ` y el reloj).
- `app/core/exceptions.py` y `app/main.py:154-177` — si nace un 409 propio.
- `app/api/dependencies.py:130-153` y `:205-227` — según qué servicio cancele y si necesita la pasarela.
- `app/schemas/reservation.py` o `app/schemas/payment.py` — la respuesta, con cuánto se devuelve.

**Devolver (la pagada)**
- `app/services/payment_gateway.py`, `app/adapters/wompi_payment_gateway.py` y `app/adapters/fake_payment_gateway.py` — la operación nueva.
- `app/core/config.py`, `.env.example`, `conftest.py` y `tests/test_config.py` — la llave privada, si se llama a la API.
- `app/models/payment.py`, una migración en `alembic/versions/` y `tests/test_models_schema.py:148` y `:190` — qué se devolvió y cuánto.
- `app/repositories/payment_repository.py` — hoy no hay lectura del pago que confirmó.
- `app/services/payment_service.py:247` — descarta el aviso de la anulación (rincón 1).
- `app/services/reservation_detail_service.py`, `app/schemas/reservation_detail.py` — qué ve el turista de su devolución.
- `pyproject.toml` y `constraints.txt` — solo si entra un cliente HTTP que no sea `aiohttp`.

**Tests**
- `tests/test_route_guards.py:40-66` y `:95-100` (inventario), más los de servicio, repositorio, ruta, adaptadores y migración.

**Documentos**
- Un ADR nuevo y la línea "Estado" de los que supere: ADR-0034 (puntos 11 y 12) y ADR-0035 (punto 1), si se llama a Wompi.
- `AGENTS.md` §3 (lo cambia David por PR), `README.md:320`, `README.es.md:317`, `docs/CONTEXT.md:258` y `docs/para-el-cliente.md:135-139` y `:300-301`.
- `app/core/terms.py` y `tests/test_terms.py` — solo si cambia el texto: pide versión y huella nuevas (ADR-0037).

## Rincones no mencionados por la fuente
1. **El aviso de una anulación hoy se pierde.** `app/services/payment_service.py:247` ignora toda transacción ya guardada, y la anulada es la misma.
   Ejecutado: un `VOIDED` con el id de un pago aprobado deja el pago `approved`, la reserva `confirmed` y ninguna fila de auditoría. Es el límite de
   ADR-0034 (punto 11); con este ítem deja de ser teórico, también si ASOPRADO anula desde el panel.
2. **`refund_due` no puede llevar el 80 %.** En falso significa "el pago que confirmó" (`app/schemas/reservation_detail.py:27`) y en verdadero, "se debe
   entero". Ejecutado: una reserva pagada y pasada a `cancelled` a mano sigue mostrando su pago con `refund_due: false`, sin nada que diga que se debe algo.
3. **Cancelar antes de vencer esquiva la espera de ADR-0028 (punto 6).** `count_expired_unpaid` no cuenta las `cancelled`
   (`app/repositories/reservation_repository.py:424` y `:439`). Ejecutado: seis veces seguidas reservar y cancelar el mismo paquete y día, seis 201. Un
   turista podría retener una fecha sin pagar nunca; hoy, a la tercera vencida se le frena.
4. **Un pago puede aprobarse después de cancelar.** La página de Wompi sigue abierta hasta `expires_at`. Ejecutado: el pago queda `approved` y
   `refund_due`, y la reserva sigue `cancelled`. Es correcto, pero nadie devuelve ese dinero hasta `(backlog BE-71)`, y ningún test cubre ese caso.
5. **Una reserva para mañana nunca da derecho al 80 %.** Con `min_lead_days` 1, su límite ya pasó al pagarla; la de pasado mañana, solo antes de
   las 11:59 del día en que la reserva.
6. **Riesgo de interbloqueo.** El webhook bloquea el intento y después la reserva (ADR-0034, punto 9). Una cancelación que bloquee la reserva y
   después escriba en el pago invierte ese orden. SQLite no lo ve.
7. **El 80 % puede dar fracciones de centavo:** `50000.33` da `40000.2640`. Hay que fijar el redondeo.
8. **Las métricas cambian solas:** una pagada que se cancela sale de `confirmed_amount` y baja la tasa (ejecutado). ADR-0043 lo previó; el 20 % que
   ASOPRADO conserva, o el 100 % fuera de plazo, no se cuenta en ningún sitio.
9. **Un turista que pasó a tener otro rol no podría cancelar** sus reservas, si la ruta usa `TouristDep`. Ya le ocurre al pagar.

## Patrones de detección (copiables)
```bash
# Quién escribe el estado de una reserva: hoy, sin "cancelled"
grep -rnE "values\(status=|status=ReservationStatus\." app --include=*.py
# Rutas de cancelar: hoy, nada
grep -rnEi "@router\..*cancel" app/api/routers
# Operación de devolver en el puerto y los adaptadores: hoy, nada
grep -rnE "def .*(refund|void|cancel)" app --include=*.py
# Cliente HTTP o llave privada: hoy, nada
grep -rnE "import (httpx|aiohttp|requests)|private_key|PRIVATE_KEY" app --include=*.py
# Lectores que deciden por la columna (BE-70, R4): hoy, dos líneas, justificadas arriba
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v "app/repositories/reservation_repository.py"
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `ce29502` (`git fetch origin` correcto; `git merge-base HEAD origin/develop` es igual a `origin/develop`)
- Comando: `./venv/Scripts/python.exe scripts/check.py` (salida 0)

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
- pytest: `2000 passed, 129 warnings in 101.53s (0:01:41)`; 0 fallidos
- Cobertura total: 99.55 % (mínimo exigido, 92.0 %)
- ruff: `144 files already formatted`, `All checks passed!` · mypy: `Success: no issues found in 139 source files`
- Contratos: `4 kept, 0 broken` (Capas, Transporte HTTP, Repositorios y Modelos y schemas, los cuatro KEPT)

## Qué ejecuté y qué no
- **Ejecutado:** la compuerta y siete sondas propias sobre el SQLite de la suite, fuera del repositorio (rutas, segunda reserva, reservar y cancelar en
  bucle, pago tras cancelar, anulación de un aprobado, detalle y métricas, y cálculo del límite y del 80 %). La cancelación se simuló escribiendo la columna.
- **Sin ejecutar:** nada contra PostgreSQL ni contra la API de Wompi. Los bloqueos del rincón 6 salen de leer el código y ADR-0034.
- **Sin leer:** el repositorio del cliente, ni su `docs/para-el-backend.md` (A3 y A6), que la bitácora nombra como insumo.

## Conclusión para el planificador
**No planear la parte pagada hasta que David pruebe la anulación en el Sandbox de Wompi y decida la adenda:** de eso depende si hay llave privada,
cliente HTTP, puerto asíncrono y migración. La cancelación sin pagar no depende de Wompi y solo reutiliza piezas que existen (`lock`, `UnitOfWork`, `stage_transaction`).
El plan debe resolver: la ruta y sus códigos (404 para la ajena, 409 por estado), el límite de 36 horas en hora de Colombia, el redondeo del 80 %, dónde se
guarda lo devuelto sin cambiar el significado de `refund_due`, y el aviso `VOIDED` de una transacción ya guardada.
Riesgos: el orden de los bloqueos (intento, después reserva); no llamar a la pasarela con una conexión ni una fila tomadas; y que la devolución se pida y no
quede escrita, o al revés. Decidir si está viva con `_holds_its_date`, nunca con la columna.
No debe tocar: lo que cancela ASOPRADO ni la devolución de los `refund_due` (BE-71), el borrado de cuenta (BE-85), las métricas de ADR-0043, ni el texto de
los términos salvo decisión de David.

## Adenda — decisiones de David, las dos pruebas contra Wompi y calibre del plan (30 dic 2026; escrita por la sesión Mentor a las 16:26)

Rige sobre la "Conclusión para el planificador", sobre "Lo que dice Wompi sobre devolver" y sobre "Rincones" donde digan otra cosa. Lo anterior no se
toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la sección A transcribe lo ya decidido. El texto literal de cada mensaje de David está en
`docs/bitacora/2026-12-30.md`.

Contraste de la sesión Mentor contra el código de `ce29502` (de lectura): coinciden las líneas que esta verificación cita de
`app/services/payment_service.py`, `app/services/payment_gateway.py`, `app/adapters/wompi_payment_gateway.py`, `app/services/reservation_service.py`,
`app/repositories/reservation_repository.py:424-444` y `app/core/terms.py`. **Sin repetir:** la compuerta y las siete sondas.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **Las dos cancelaciones del turista van enteras en este ítem, sin partir** (David, 30 nov, 17:36, y 30 dic, 09:44).
2. **Sin pagar:** sin dinero y sin penalización. **Pagada:** se devuelve el 80 % si cancela hasta 36 horas antes, contadas hacia atrás desde las 23:59 del
   día anterior al de la reserva, y nada si cancela después (David, 30 nov). Para el 3 de un mes, el límite es el 1 a las 11:59.
3. **Cada cancelación queda registrada, quién y cuándo,** con la regla de ADR-0021, de modo que se distinga de una de ASOPRADO (David, 1 dic).
4. **El turista tiene que ver cuánto se le devuelve** (David, 30 nov y 14 dic).
5. **No contiene** lo que cancela ASOPRADO (BE-71), borrar la cuenta (BE-85) ni el aviso por correo (BE-71).
6. Una reserva viva es `confirmed`, o `pending` con `expires_at` posterior a ahora, y eso lo decide `_holds_its_date` (ADR-0028, punto 7). El código nuevo
   no confirma en los repositorios (ADR-0030). Quien bloquee un intento y su reserva lo hace en ese orden (ADR-0034, punto 9).
7. Un texto nuevo de los términos lleva versión nueva, su huella y el ejemplo de los dos README (ADR-0037, punto 3).

### B. Decidido por David el 30 dic (de 15:56 a 16:22)
Una decisión a la vez, cada una con su caso y sus opciones con nombre.
1. **Cómo vuelve el 80 %: "a mano, con registro"** (15:56), con la recomendación. La aplicación anota cuánto se debe; ASOPRADO lo devuelve por fuera y lo
   marca como hecho. **Cambia su decisión del 30 nov (19:29),** que era devolverlo por la pasarela. Las que no eligió: "por API, con respaldo a mano" y
   "esperar a Wompi". Si algún día Wompi habilita su API, se añade encima del registro.
2. **Quién la marca: "un admin basta, con comprobante obligatorio"** (15:57), con la recomendación: un admin o un superadmin. La que no eligió: "solo un
   superadmin". A diferencia de BE-71, aquí nadie decide una cancelación: el turista ya canceló y la aplicación ya calculó el monto.
3. **Cancelar sin pagar y la espera de ADR-0028 (punto 6): "sin freno, declarado"** (16:05). Una cancelada no cuenta para la espera, como hoy. Antes había
   propuesto (16:01) esperar 5 minutos después de 6 intentos; la sesión le mostró que con eso la fecha seguiría tomada 174 de cada 179 minutos. **Su
   razón, literal:** "sin freno y declarado; pero solo porque estoy algo corto de tiempo, con mas tiempo, hallaria l a manera de trabar a pedro". Va a
   `B-FUTURO` con fila propia, BE-107. Las que no eligió: "cuenta igual", que era la recomendación primera de la sesión, y "límite aparte".
4. **Hasta cuándo se puede cancelar: "hasta el día anterior"** (16:18), con la recomendación: hasta las 23:59 del día anterior al de la reserva, en hora de
   Colombia. La que no eligió: "hasta el mismo día".
5. **Las cuentas que nunca aceptaron los términos** (16:20). Literal: "no, el frontend ya no permite crear cuentas de usuario ni a los admins ni a los super
   admins, si se necesitan, las crea el equipo de desarrollo. y ono se cambia nada de la api, el cliente ya impide hgacerlo". **Lectura de la sesión, que le
   dijo y él no corrigió:** la misma regla para todas, sin código aparte y declarado. Responde lo que ADR-0037 (punto 2) dejaba a este ítem.
6. **El texto nuevo de la regla 2, autorizado** (16:22): sección D.

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De B1: **ningún adaptador cambia, y no hay llave privada, cliente HTTP ni variable nueva.** ADR-0035 (punto 1) sigue entero: el adaptador no llama a nadie.
2. De B1: **hay migración.** De cada devolución se guarda cuánto se debe, congelado al cancelar; si ya se hizo, cuándo; y el comprobante. Dónde (una tabla o
   columnas) lo propones tú. Dos límites: **`refund_due` no cambia de significado** (rincón 2), y la base garantiza lo suyo: una sola devolución por reserva
   cancelada, monto mayor que cero, y la fecha y el comprobante juntos o ninguno.
3. De A2: quien cancela fuera de plazo cancela igual, suelta la fecha y no deja ninguna devolución. La respuesta dice que se devuelve cero.
4. De B4: **el corte es de día y no de hora:** se puede cancelar mientras hoy, en Colombia, sea anterior al día de la reserva. Sin él, un turista podría
   cancelar un servicio que ya recibió.
5. De A2: **los dos límites incluyen su minuto entero:** a las 11:59:30 todavía se devuelve el 80 %, y a las 12:00:00 ya no.
6. **El 80 % se calcula sobre lo pagado y se redondea a dos decimales; la mitad exacta sube,** como en ADR-0043 (rincón 7).
7. De A4 y del criterio de ADR-0043 (una fórmula, en un solo sitio): **el monto lo calcula solo el backend,** y el turista puede leerlo antes de confirmar.
   Cómo (un campo en su detalle o una ruta) lo propones tú, con lo que diga E1. **Y si entre lo que leyó y lo que confirma pasó el límite,** no se cancela
   en silencio con otro monto. Es propuesta de la sesión: llévala en una línea del "Resumen para aprobación".
8. Códigos (ADR-0029): 404 con el mismo cuerpo para una reserva ajena que para una que no existe; 409 si ya está cancelada, si venció (por la hora y no por
   la columna) o si su día ya llegó. Con el guard de turista: quien pasó a otro rol no cancela, como ya le ocurre al pagar (rincón 9); se declara.
9. De B2: la ruta de marcar es de admin (`AdminDep`), exige el comprobante no vacío, y marcar dos veces es 409. **No se puede desmarcar:** quien se
   equivoque pide ayuda al equipo de desarrollo. Es propuesta de la sesión: llévala también en una línea del resumen.
10. De B1: un admin tiene que poder **encontrar** las devoluciones que se deben, sin saber de antemano qué reservas son. Un filtro del listado que ya existe
    basta, si te sirve.
11. El turista ve en el detalle de su reserva cuánto se le devuelve, si ya se hizo y cuándo: el texto de la regla 2 se lo promete.
12. **Auditoría** (ADR-0021): la cancelación es un `UPDATE` de la reserva con la cédula del turista; anotar la devolución y marcarla dejan también su fila. Si
    nace un tipo de elemento, entra en `AuditedEntity` (ADR-0041), y un admin lo ve.
13. **Bloqueos.** Cancelar y un aviso de Wompi pueden llegar a la vez. Además del orden de A6, una trampa, de memoria y sin medir: en PostgreSQL, insertar una
    fila con clave foránea hacia un intento toma un bloqueo sobre ese intento, y hacerlo con la reserva ya bloqueada invierte el orden. SQLite no lo ve.
14. **Un pago que se aprueba después de cancelar** queda `approved` y `refund_due`, por el 100 %, como hoy (rincón 4). Falta un test que lo fije. Devolverlo
    sigue siendo de BE-71, que podrá usar este registro.
15. **La anulación hecha desde el panel de Wompi sigue sin cambiar nada en la aplicación** (rincón 1): se declara. Para la aplicación, la devolución es la que
    marca un admin.
16. El texto "páguela o espere a que venza" (`app/services/reservation_service.py:244-245`) deja de ser completo: ahora también puede cancelarla.
17. Las métricas cambian solas (rincón 8): se declara que el 20 % que conserva ASOPRADO no se cuenta en ningún sitio.
18. **Aditivo:** ningún commit lleva `!` (ADR-0025).
19. **La regla de cancelar vive en un solo sitio que BE-85 pueda llamar.** No escribas nada de BE-85.
20. **El ítem trae ADR, el 0047.** Di qué puntos supera, si supera alguno. ADR-0002 ya prevé `cancelled` por su usuario.

### D. El texto de los términos, literal y autorizado por David
En `app/core/terms.py`, la última frase de la regla 2 ("El 80 % se devuelve por la pasarela de pagos.") se reemplaza por esta:

> Puede cancelar hasta las 23:59 del día anterior al de la reserva; todas las horas son las de Colombia. La devolución la hace ASOPRADO por fuera de la
> aplicación, y usted ve en su reserva cuándo quedó hecha.

- Es una sola línea de texto; el corte de aquí es de este archivo. Va separada de la frase anterior por un espacio. Las reglas 1, 3 y 4 no cambian.
- La versión pasa a `borrador-2`, y su huella (SHA-256 del texto entero) es
  `a7d982620ea1fef952c6ddad7d7de44875b09844c1d3113c6e308ac1416c9954`. La línea de `borrador-1` en `tests/test_terms.py` no se toca. Cambia la versión del
  ejemplo en `README.md:262` y `README.es.md:259`.
- **Medido por la sesión** en una copia de `ce29502` (CPython 3.14.6, Linux): con ese cambio, `2000 passed`, y ruff en verde en los dos archivos.
- La regla 3 promete también "por la pasarela de pagos": es de BE-71, y no se toca aquí.

### E. Lo que falta por saber
1. **Los puntos A3 y A6 de `docs/para-el-backend.md`,** del repositorio del cliente, que dicen qué espera al cancelar. Pedidos a David varias veces ese día, sin
   respuesta. Si llegan antes del plan, van en otra adenda; si llegan después, en una enmienda.
2. **En cuántos días devuelve ASOPRADO.** El texto no lo dice, a propósito: es una promesa suya. Queda en BE-93. No propongas un plazo.
3. Lo que responda el asesor humano de Wompi, pedido a las 15:39. No cambia el plan (B1).

### F. Las dos pruebas contra el ambiente de pruebas de Wompi: medido el 30 dic, antes de escribir B y C
Las corrió David con dos guiones de la sesión (15:29 a 15:35, y 15:41) y tres pagos aprobados de $50.000. Los guiones y sus salidas están en `build/be72/`,
fuera de git.

| Qué se pidió | Sobre qué | Qué respondió Wompi |
|---|---|---|
| Anular $40.000 (`POST /transactions/{id}/void` con `amount_in_cents`) | Tarjeta, `12178768-1798662905-54572` | **HTTP 201** con `"type": "unprocessable"` y "Sólo las transacciones con el mismo monto original pueden ser potencialmente anuladas." La transacción siguió `APPROVED` |
| Anular el total, sin cuerpo | La misma | HTTP 201. La respuesta todavía decía `APPROVED`; consultada segundos después, `VOIDED` |
| Devolver $40.000 (`POST /refunds`), en cuatro formas | Tarjeta, `12178768-1798662846-60027` | 422: "V1 refund API is not supported in sandbox environment. Please use V2 API for sandbox testing. Contact support for V2 migration guidance." |
| Lo mismo, en una forma | Nequi, `12178768-1798662946-67366` | El mismo 422 |

- **La anulación no sirve para el 80 %.** Corrige lo que la verificación daba por posible.
- **Un 201 de Wompi no significa que lo haya hecho.** Va al ADR, para quien algún día escriba esa llamada.
- **`/v1/refunds` existe y hoy no se puede usar en la cuenta de David.** Sin llave, responde 401 en pruebas y 403 en producción; una ruta inventada, 404. La
  verificación no la vio, porque no está en la referencia de la API.
- **Límites:** solo el ambiente de pruebas; el mismo día del pago; una cuenta. Nada se sabe de producción.

### G. Lo que dicen las fuentes (leídas por la sesión Mentor el 30 dic; para el ADR)
- **Wompi, "Transacciones"** (`https://docs.wompi.co/docs/colombia/transacciones/`), leída entera en el navegador: la anulación es solo para tarjeta y "para
  ciertos estados", con la llave privada; su ejemplo no lleva cuerpo.
- **Wompi, centro de ayuda, la reversión con tarjeta** (`https://soporte.wompi.co/hc/es-419/articles/360046916653`, actualizado el 19/06/2024), leída entera: el
  comercio anula desde el detalle de la transacción si es el mismo día y la red lo permite; después se le pide a soporte, que responde en diez días hábiles
  como máximo.
- **Wompi, "Refunds V2 (Sandbox)"** (`https://docs.wompi.co/en/docs/colombia/reembolsos-sandbox/`): total o parcial. La página ya no existe (responde "Página
  No Encontrada"); se leyó una copia guardada, por una herramienta que la resume.
- **Wompi, reglamento de comercios, cláusula 6.11,** por una herramienta que lo resume: el comercio puede pedir un reembolso; Wompi no garantiza que proceda y
  puede cobrar un costo adicional.
- **El chat de Wompi** (15:26, captura de David): que `/v1/refunds` está en producción, cubre los cuatro medios, hasta 30 días después del pago y con un costo
  del 2 %; y que la anulación admite un monto menor. Respondió en el mismo minuto y sin citar una fuente, y lo último resultó falso en la prueba: **no se usa
  como evidencia.**
- **En extractos de un buscador:** WooCommerce (`https://woocommerce.com/document/woocommerce-refunds/`) distingue la devolución automática de la manual, que
  solo la registra; Stripe (`https://docs.stripe.com/refunds`) pide otra vía cuando una devolución falla; Shopify
  (`https://help.shopify.com/manual/orders/refund-cancel-order`) la deja en manos del dueño o de quien tenga ese permiso; Viator
  (`https://partnerresources.viator.com/travel-commerce/merchant/cancellation-policies/`) da por cancelable una reserva hasta que empieza la actividad, aunque
  no dé derecho a devolución; y OWASP cataloga como OAT-021, "Denial of Inventory", apartar existencias sin comprarlas.

### H. Calibre: medio, con una ronda al final (reglas de David del 17 y del 24 dic; propuesto por la sesión Mentor, y David lo confirma al lanzar el planificador)
Trae migración, dinero y dos escrituras que pueden chocar; no trae pasarela. Para el planificador:
- **Un plan corto, con las fases justas,** de 5 archivos como mucho. Se esperan siete: el esquema; las reglas puras del límite, del corte y del 80 %; cancelar,
  en el servicio y el repositorio; la ruta del turista y su detalle; el admin, que las encuentra y las marca; los términos; y los documentos. Sin parches
  dictados, sin Anexos, sin mutantes y sin mediciones en copia.
- **Los nombres son tuyos:** la ruta, los campos, la tabla y las excepciones.
- **Tests RED primero, por caso.** El límite, a las 11:59:59 y a las 12:00:00 de Colombia, con un reloj en UTC que caiga en otro día; el corte, a las 23:59:59
  y a las 00:00:00; el redondeo con `50000.33`; una sin pagar; una pagada a tiempo y otra tarde; una ajena; una ya cancelada; una vencida por la hora que la
  tabla dice `pending`; una de hoy y una pasada; que la fecha y el cupo de "una sin pagar" queden libres; el pago que se aprueba después de cancelar; marcar
  sin comprobante, dos veces y una reserva a la que no se le debe nada; un turista que intenta marcar; y que si falla la auditoría no quede nada.
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. El guion lo escribe la sesión Mentor. El plan dice qué tiene que mostrar contra
  su PostgreSQL local, también lo que SQLite no ve: dos cancelaciones a la vez de la misma reserva, y una cancelación a la vez que un aviso de pago.
- **La cobertura no baja** de 99,55 % **y los tests no bajan** de 2000.
- **ADR-0047,** con su texto **literal** en el plan: qué decide (B y C), lo medido en F, lo que declara (B3, B5, C8, C9, C14, C15, C17 y E2) y sus alternativas, las
  de B. Y, como residual, el texto para `AGENTS.md` §3, que David lee y coloca la sesión Mentor. `docs/para-el-cliente.md` lo escribe la sesión Mentor al cerrar.
- **Lo que este ítem le pide al cliente,** en una sección corta.
- **Residuales:** los de C14, C15 y E2, la fila BE-107 y la API de reembolsos de Wompi.

## Segunda adenda — lo que pide el cliente (30 dic 2026; escrita por la sesión Mentor a las 16:31)

Responde el punto E1 de la adenda anterior. David trajo a las 16:30 `docs/para-el-backend.md`, del repositorio del cliente. **Nada de las secciones B, C, D y H cambia.**

1. **A3 (cancelar sin pagar) y A6 (cancelar pagada) no piden ninguna forma:** ni ruta, ni campos, ni códigos. Los nombres siguen siendo tuyos.
2. **Lo que A3 quiere resolver:** hoy, quien reserva y se arrepiente no puede reservar otra cosa hasta que pasan 30 minutos. Es el caso de la sección H, que el cupo de
   "una sin pagar" quede libre al cancelar.
3. **El cliente no distingue las causas de un 409:** en `POST /reservas/`, ante un 409, vuelve a pedir las reservas del turista. De ahí sale una preferencia para C7: que lo que el
   turista tiene que saber (si puede cancelar y cuánto se le devuelve) esté en el detalle de su reserva, que el cliente ya pinta. Así, ante cualquier 409 al
   cancelar, vuelve a pedir el detalle y muestra el dato nuevo. Si al leer el código ves una razón para otra cosa, dila.
4. **A6 dice todavía que el dinero vuelve por la pasarela.** Ya no (B1): va lo primero en "Lo que este ítem le pide al cliente".
5. El archivo confirma que ningún documento de requisitos pide estas cancelaciones, y que el administrador no necesita pantallas nuevas para ver una reserva `cancelled`. Lo que sí
   es nuevo para él es encontrar las devoluciones que se deben y marcarlas (C9 y C10).
