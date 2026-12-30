# PLAN — BE-72: Dejar que el turista cancele su reserva, y registrar la devolución que se le debe

> Fuente: `docs/deuda/BE-72/verificacion.md` (confirmada; **rigen su adenda del 30 dic**, secciones A a H, **y la segunda adenda**).
> Base: `a375f57`, rama `item/be-72` (en `app/` y `tests/`, el código de `ce29502`, la línea base). **Estado: aprobado por David el 30 dic 2026 (17:23), en esta versión, rehecha con E1.** Con él acepta ADR-0047: `{fecha}` es 30 dic 2026. Que el turista no vea el comprobante (punto 2 de "Lo que confirmas al aprobar") lo decidió aparte: "solo el admin" (17:22). Donde E1 dice que el plan está sin aprobar, rige esta línea. Qué fases están ejecutadas lo dice `progress.json`.
> **(E1)** Rehecho con la enmienda E1, que está al final, sobre `a9a6532`. Lo que cambió por ella lleva "(E1)", salvo dentro del texto de ADR-0047.
> Calibre medio (adenda, H): el plan sale de leer el código. No se corrió la suite ni nada de lo que propone; las cuatro comprobaciones sueltas que sí
> se hicieron están en "Análisis del redactor".

## Donde la adenda y el código no coinciden

1. **C13 se sostiene, y no se aplica a este diseño.** Insertar una fila con clave foránea bloquea la fila a la que apunta con `FOR KEY SHARE` (esto es de
   conocimiento, sin medir), y la documentación de PostgreSQL confirma que ese bloqueo choca con el `FOR UPDATE` que el aviso pone en el intento. Una
   devolución que apunte al intento, con la reserva ya bloqueada, podría dejar a los dos esperándose. Aquí no ocurre: la devolución vive en la fila de la
   reserva, y **cancelar no toca ni lee `payment_attempts`**.
2. **C6: "la mitad exacta sube" no puede ocurrir.** El 80 % de un valor con dos decimales deja 0, 2, 4, 6 u 8 décimas de centavo, nunca 5. El redondeo se
   escribe igual, como en ADR-0043, pero no hay caso que lo pruebe. El de `50000.33` da `40000.26`.
3. **H pide probar el límite con un reloj en UTC "que caiga en otro día", y no existe:** las 11:59 de Colombia son las 16:59 UTC del mismo día. Ese caso solo
   lo tiene el corte: las 23:59:59 del día anterior son las 04:59:59 UTC del día de la reserva.
4. **C12: cancelar una pagada deja una fila de auditoría, no dos.** Anotar cuánto se debe es parte del mismo `UPDATE` de la reserva, así que la fila lleva
   `status` y `refund_amount`. Marcarla deja la suya. No nace ningún tipo de elemento: `AuditedEntity` no cambia.
5. **C14: BE-71 podrá usar este registro solo en parte.** Sirve para el pago que se aprueba después de cancelar sin pagar, y para lo que cancele ASOPRADO.
   No sirve para una reserva que deba dos devoluciones, ni para el pago tardío de una vencida: C2 pide una sola devolución por reserva cancelada.
6. **B4 deja un caso que la adenda no nombra:** quien reserva a las 23:50 para mañana no puede cancelar a las 00:05, porque el día ya llegó, aunque
   todavía pueda pagar. Su cupo queda libre al vencer, como hoy.
7. **(E1) La consecuencia 5 de E1 dice que, borrada la cuenta, una reserva sin pagar ocupa su fecha "hasta que vence", y no es todo.** `_may_confirm`
   (`app/services/payment_service.py:70`) no mira la cuenta del turista: si la página de pago quedó abierta y ese pago se aprueba después de borrarla, la reserva
   queda `confirmed` y ocupa su fecha sin plazo. Es de lectura, sin ejecutar. ADR-0047 lo dice así; ningún código cambia por ello.

**(E1)** Las demás consecuencias de C y de E1 se sostienen. **Las dos huellas de E1 coinciden,** calculadas sobre los textos del código con solo esos cambios: la de los
términos, con las reglas 2 y 4, y la de la política, con el punto 3. Con la misma cuenta, los textos de hoy dan las de `borrador-1` y `borrador-2`, que son las
suyas. La huella de la sección D, que solo cambiaba la regla 2, ya no vale.

## Resumen para aprobación

Un turista podrá cancelar una reserva suya, pagada o no, hasta las 23:59 del día anterior. Al cancelar, la fecha queda libre. Si estaba pagada y cancela hasta
36 horas antes, la aplicación anota que se le debe el 80 %; si cancela después, cancela igual y no se le debe nada. ASOPRADO devuelve el dinero por fuera, y un
admin encuentra lo pendiente en el listado y lo marca como hecho, con su comprobante. El turista lo ve en su reserva. Los términos y la política de datos lo dicen
antes de que nada se guarde (E1). Ocho fases y 24 archivos fuera de `docs/` (E1), una migración que solo añade columnas vacías, y ningún contrato se rompe. **Una
parada tuya: después de la fase G (E1),** la última de código.
**Riesgo principal:** una cancelación a la vez que un aviso de pago. SQLite no lo ve; lo muestra la ronda.
**No se toca:** la pasarela, el servicio de pagos, `refund_due`, las métricas ni el borrado de la cuenta (E1).

**Ya lo decidiste con el plan delante, y va dentro (E1):**

- **Avisar y no cancelar** (C7): el turista envía el valor que leyó y, si ya cambió, recibe 409 y no se cancela nada.
- **Una devolución marcada no se desmarca** (C9): quien se equivoque pide ayuda al equipo de desarrollo.
- **La política de datos nombra la devolución y su comprobante,** en su punto 3, con el texto que autorizaste. Pasa a `borrador-3`, en una fase propia.
- **La regla 4 de los términos cambia,** con el texto que autorizaste, en el mismo `borrador-2` que la regla 2.
- **Borrar la cuenta no cancela las reservas** `(backlog BE-85)`. Lo resuelve el cliente, y no cubre a quien llame directo a la API ni a un admin que borre la cuenta de
  un turista.

**Lo que confirmas al aprobar:**

1. Las demás consecuencias de C y las ocho que E1 lee de tus decisiones (E1), con lo que corrige la sección anterior; y el texto de ADR-0047 (abajo).
2. **El turista no ve el comprobante,** solo el valor y la fecha: es lo que le promete la regla 2. El admin sí lo ve. La política le dice que se guarda (E1).

## Objetivo y decisiones bloqueadas

Que un turista suelte una reserva suya sin ayuda, y que nadie pierda de vista el dinero que se le debe.

1. A mano, con registro (B1): ningún adaptador cambia y la aplicación no llama a nadie. `refund_due` conserva su significado.
2. Límite: menos de 36 horas antes de la medianoche en que empieza el día de la reserva, en Colombia; el minuto de las 11:59 entra entero. Corte: hoy, en
   Colombia, es anterior a ese día.
3. El monto lo calcula una sola función del backend. La usan el detalle y la cancelación.
4. Se decide con el estado real, nunca con la columna: una `pending` cuyo plazo terminó no se cancela.
5. Los códigos: 404 para la ajena y la que no existe, con el mismo cuerpo; 409 por estado; 422 por forma.
6. Marcar es de un admin o un superadmin, pide comprobante, y no se repite ni se deshace.
7. Sin freno para reservar y cancelar en bucle (B3); la misma regla para todas las cuentas (B5).
8. Aditivo: ningún commit lleva `!`.
9. **Los nombres:** `PATCH /reservas/{reservation_id}/cancelar`, con `expected_refund`; `PATCH /reservas/{reservation_id}/devolucion`, con `refund_receipt`; las
   columnas `refund_amount`, `refunded_at` y `refund_receipt`; en el detalle del turista, `can_cancel` y `refund_if_cancelled`; en el filtro `status` del
   admin, `refund_pending`; y la excepción `CancellationConflictError`.
10. (E1) Si el valor que envía el turista ya no es el de ahora, 409 y no se cancela.
11. (E1) Los dos textos y sus dos huellas van literales, como están en E1. La política cambia antes de que nada guarde una devolución.
12. (E1) Borrar la cuenta sigue sin soltar las reservas: `app/services/user_service.py` no se toca, y ni el código, ni un docstring, ni un commit dicen que llamará a la regla.

## Análisis del redactor

- **Tres columnas en `reservations`, y no una tabla.** C2 pide una devolución por reserva: en la misma fila sale sola, no hay clave foránea que bloquee
  nada, y el detalle y el listado la leen sin otra consulta. El precio es el punto 5 de la sección de arriba.
- **Lo pagado es `total_amount`.** Una reserva solo pasa a `confirmed` por un pago aprobado cuyo monto es el del intento (`app/services/payment_service.py:91`),
  que es ese precio congelado (`:169`), y nada lo cambia después. Es el valor que ya usa ADR-0043. Límite: una `confirmed` puesta a mano por SQL, sin pago, también
  diría que se debe el 80 %.
- **La regla vive en `app/services/reservation_cancellation.py`,** con la forma de `reservation_expiry.py`: calcula, escribe y prepara la auditoría, y
  confirma quien la llama. (E1) C19 pierde su razón y el diseño no cambia: quien podrá usar `stage_cancellation` es `(backlog BE-71)`.
- **El dato va en el detalle, como prefiere el cliente** (segunda adenda, 3). No hay razón en el código para otra ruta.
- **Encontrar es un valor más de `status`,** junto a `live`, que tampoco es un estado. El parámetro ya llega hasta la consulta: solo cambian el enum y
  `_in_status`. El filtro del turista usa otro enum y no lo ve.
- **Orden (E1).** A y B solo cambian textos, y B va antes que C para que ningún commit guarde la devolución y su comprobante sin que la política lo diga. C da las
  columnas que D escribe; E usa D; F y G exponen lo de E; H lo describe. Los docstrings citan ADR-0047, que se escribe en H: va en el mismo PR.
- **Tests que congelan algo:** las huellas de `tests/test_terms.py` y de `tests/test_privacy_policy.py` (E1); las columnas y los `CHECK` de `tests/test_models_schema.py`; los valores de
  `ReservationStatusFilter` y las claves del listado, en `tests/test_reservation_listing.py`; las claves de los dos detalles, en `tests/test_reservation_detail.py`; y
  el inventario de rutas. Cambian a propósito. Ninguna otra aserción se debilita.
- **Riesgos:** los bloqueos, que se ven en la ronda; y que alguien marque una devolución que no hizo: queda su cédula en la auditoría.
- **Comprobado aparte, fuera del repositorio:** las dos huellas de E1 (E1); las décimas del 80 %; que un comprobante de solo espacios se rechaza una vez recortado; y que
  `batch_alter_table` sobre `reservations` conserva en SQLite sus dos índices parciales, pero falla con `PRAGMA foreign_keys=ON` si la reserva tiene un pago.

## Regla de alcance

**Sí:** lo que nombran las ocho fases (E1). **No:** lo que cancela ASOPRADO y devolver los `refund_due` `(backlog BE-71)`; el borrado de la cuenta, que sigue sin soltar
las reservas y cuyo código no se toca (E1; `(backlog BE-85)`, que no se hace); que un turista cambie su correo, que es el punto 8 de la política (E1; `(backlog BE-108)`);
frenar a quien reserva y cancela en bucle `(backlog BE-107)`; el plazo de la devolución `(backlog BE-93)`; avisar por correo; las métricas; las reglas 1 y 3 de los
términos (E1); los otros nueve puntos de la política (E1); y `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md`, `docs/para-el-cliente.md` y `docs/ERS.md`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

(E1) Entra la fase B, y las siguientes corren una letra. Cuando E1 dice que no cambian las fases D, E y F, habla de las que aquí son E, F y G.

### Fase A — Los términos que lee el turista (E1: el título)
- **Parada de David: no**
- **Archivos (5):** `app/core/terms.py`, `tests/test_terms.py`, `README.md`, `README.es.md`, `app/services/reservation_service.py`
- **Cambios exactos:**
  - En la regla 2, "El 80 % se devuelve por la pasarela de pagos." se reemplaza por esto, literal y en una sola línea de texto, separado por un espacio de la
    frase anterior. Las reglas 1 y 3 no cambian (E1):
    ```text
    Puede cancelar hasta las 23:59 del día anterior al de la reserva; todas las horas son las de Colombia. La devolución la hace ASOPRADO por fuera de la aplicación, y usted ve en su reserva cuándo quedó hecha.
    ```
  - (E1) La regla 4 entera se reemplaza por esta, literal y en una sola línea de texto:
    ```text
    4. Borrar su cuenta no cancela sus reservas. Antes de borrarla, cancele las que tenga activas: al cancelarlas se aplican las reglas 1 y 2.
    ```
  - La versión, `borrador-2`. `PUBLISHED_TERMS` gana una línea, con la huella del texto entero (E1), y la de `borrador-1` no se toca:
    ```python
    "borrador-2": "91fc5836aeba9ca2b8db5ab51248184eb53e556fef858a675b13dc9dc11238f9",
    ```
  - Los dos README: `borrador-2` en `accepted_terms_version` del cuerpo de ejemplo.
  - (C16) El 409 de quien ya tiene una reserva sin pagar dice también que puede cancelarla. Solo cambia el texto.
- **Tests (RED primero):** `test_the_current_text_is_the_one_its_version_published` falla con el texto nuevo y la versión vieja, y pasa con la versión y la huella
  nuevas. No se escribe ninguno que afirme sobre el texto (AGENTS §5).
- **Criterio de aceptación:** la huella es la de este plan y no se vuelve a calcular: si el test no pasa con ella, el texto no es el de arriba y la fase se detiene.
- **Fuera de alcance de esta fase:** la regla 3, que también nombra la pasarela; volver a pedir la aceptación; y la política de datos, que es la fase B (E1).
- **Commit** (E1: el cuerpo)**:** `feat(users): tell tourists how a cancelled reservation is refunded`
  ```text
  Rule 2 of the terms promised the 80 % through the payment gateway, which
  cannot do it: Wompi refuses to void part of a payment (BE-72, ADR-0047).
  ASOPRADO refunds by hand, and the text also says until when a tourist
  may cancel.

  Rule 4 promised that deleting the account with a paid reservation counts
  as cancelling it, and nothing does that. It now says that deleting the
  account cancels nothing, and asks to cancel first.

  A new text takes a new version and its fingerprint (ADR-0037): the terms
  are now borrador-2, also in the example body of both READMEs. The refusal
  of a second unpaid reservation now says the first one can be cancelled.
  ```

### Fase B — La política de datos nombra la devolución (E1: nueva)
- **Parada de David: no**
- **Archivos (4):** `app/core/privacy_policy.py`, `tests/test_privacy_policy.py`, `README.md`, `README.es.md`
- **Cambios exactos:**
  - El punto 3 entero se reemplaza por este, literal y en una sola línea de texto. Los otros nueve no cambian:
    ```text
    3. De su actividad se guardan sus reservas y los pagos de esas reservas, con su valor, sus fechas, su estado y el medio de pago. Si usted cancela una reserva pagada y se le debe una devolución, se guarda cuánto se le debe, cuándo quedó hecha y el comprobante que anota ASOPRADO, que puede llevar la cuenta o el celular al que le devolvió el dinero. También se guarda un historial de lo que pasa con su cuenta, sus reservas y sus pagos, que lleva su cédula y, cuando un dato cambia, el valor anterior y el nuevo.
    ```
  - La versión, `borrador-3`. `PUBLISHED_POLICIES` gana una línea, con la huella del texto entero, y las de `borrador-1` y `borrador-2` no se tocan:
    ```python
    "borrador-3": "9298bd1a650c5aad8f2172021fe77da36dfacb9a82480ff73cc9c552ad6f2c2f",
    ```
  - Los dos README: `borrador-3` en `accepted_privacy_policy_version` del cuerpo de ejemplo.
- **Tests (RED primero):** `test_the_current_text_is_the_one_its_version_published`, de `tests/test_privacy_policy.py`, falla con el texto nuevo y la versión vieja, y pasa con
  la versión y la huella nuevas. No se escribe ninguno que afirme sobre el texto (AGENTS §5).
- **Criterio de aceptación:** la huella es la de este plan y no se vuelve a calcular: si el test no pasa con ella, el texto no es el de arriba y la fase se detiene. En este
  commit la base todavía no guarda ninguna devolución.
- **Fuera de alcance de esta fase:** el punto 8, que es de `(backlog BE-108)`, y volver a pedir la aceptación a quien aceptó `borrador-2`.
- **Commit:** `feat(users): tell tourists what is stored about their refund`
  ```text
  The next commits store, with a cancelled reservation, how much is owed,
  when it was paid back and the receipt ASOPRADO writes, which may hold the
  account or the phone number of the tourist (BE-72, ADR-0047). Point 3 of
  the data policy says so before any commit stores it.

  A new text takes a new version and its fingerprint (ADR-0040): the policy
  is now borrador-3, also in the example body of both READMEs. The accounts
  that accepted borrador-2 keep it, and a registration that still sends it
  gets the 409 a version that is not current always got.
  ```

### Fase C (E1: antes B) — La reserva guarda la devolución que se debe
- **Parada de David: no**
- **Archivos (4):** `app/models/reservation.py`, `alembic/versions/b72f1c9e4a60_reservations_refund.py` (nuevo),
  `tests/test_migration_reservation_refunds.py` (nuevo), `tests/test_models_schema.py`
- **Cambios exactos:**
  - Tres columnas que admiten vacío: `refund_amount` (`Numeric(10, 2)`), cuánto se debe; `refunded_at` (`DateTime(timezone=True)`), cuándo se marcó como hecha; y
    `refund_receipt` (`String(100)`), su comprobante. El docstring dice que no son `refund_due`.
  - Cuatro `CHECK`, con la misma condición en el modelo y en la migración:

    | Nombre | Condición |
    |---|---|
    | `ck_reservations_refund_amount_positive` | `refund_amount > 0` |
    | `ck_reservations_refund_only_if_cancelled` | `refund_amount IS NULL OR status = 'cancelled'` |
    | `ck_reservations_refunded_with_receipt` | `(refunded_at IS NULL) = (refund_receipt IS NULL)` |
    | `ck_reservations_refunded_only_if_due` | `refunded_at IS NULL OR refund_amount IS NOT NULL` |

  - La migración va detrás de `b96e4a2d7c15`, con `batch_alter_table`, como `b74c5e1d8a30`. No llena ninguna fila; `downgrade` quita los cuatro `CHECK` y las tres
    columnas. Sin índice nuevo (ADR-0031, punto 11).
- **Tests (RED primero):**
  - Migración, con la forma de `tests/test_migration_terms_acceptance.py`: las columnas llegan vacías y lo demás no cambia; los dos índices parciales siguen con su
    `WHERE` al subir y al bajar; y el SQL para PostgreSQL añade las columnas sin rehacer la tabla. La base del test va sin `PRAGMA foreign_keys`.
  - Por SQL, la base rechaza: cero y un monto negativo; un monto en una `confirmed`; una fecha sin comprobante y un comprobante sin fecha; y una devolución hecha
    sin monto. Admite una cancelada sin devolución, con ella pendiente y con ella hecha.
  - `EXPECTED` y `EXPECTED_CHECKS` ganan lo nuevo.
- **Criterio de aceptación:** una sola cabeza de migraciones; modelo y migración con los mismos nombres y condiciones.
- **Fuera de alcance de esta fase:** quién escribe las columnas.
- **Commit:** `feat(reservations): store the refund a cancelled reservation is owed`
  ```text
  Cancelling a paid reservation in time owes the tourist 80 % of it, and
  ASOPRADO pays it back outside the app (BE-72, ADR-0047). The reservation
  keeps how much, when it was done and its receipt.

  Columns and not a table: a cancelled reservation has one refund, and a
  key to the payment would lock it after the reservation, the opposite of
  what a gateway notice does. The database refuses a refund that is not
  positive, of a reservation not cancelled, or done without its receipt.
  ```

### Fase D (E1: antes C) — La regla: cuándo se puede cancelar y cuánto se devuelve
- **Parada de David: no**
- **Archivos (5):** `app/services/reservation_cancellation.py` (nuevo), `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`,
  `tests/test_reservation_cancellation.py` (nuevo)
- **Cambios exactos:**
  - `refund_if_cancelled(reservation, live, now) -> Decimal | None`, pura. `None` si no se puede cancelar: no está viva, o su día ya llegó en Colombia. Si se puede:
    `0.00` si no está `confirmed` o si pasó el límite; y si no, el 80 % de `total_amount`, con dos decimales y `ROUND_HALF_UP`. El 80 % se escribe `Decimal("0.80")`.
  - `stage_cancellation(audit_service, reservation, refund, performed_by) -> None`: pone `status` en `cancelled` y `refund_amount` en el valor, o vacío si es
    cero; y prepara la fila `UPDATE` con lo que cambió (`changed_fields`). No bloquea ni confirma: lo hace quien la llama.
  - `CancellationConflictError`, 409: la cancelación o su devolución no proceden como está la reserva. En `main.py`, también las etiquetas del 422 de
    `expected_refund` ("valor de la devolución") y `refund_receipt` ("comprobante").
- **Tests (RED primero),** con instantes en UTC y una reserva del 3 de marzo de 2027:
  - Límite: a las 11:59:30 y a las 11:59:59 del 1 de marzo, en Colombia, el 80 %; a las 12:00:00, `0.00`.
  - Corte: a las 23:59:59 del 2 (que en UTC ya es el 3), `0.00`; a las 00:00:00 del 3, `None`. Una de un día pasado, `None`.
  - `50000.33` da `40000.26`, y `50000.00`, `40000.00`. Una `pending` viva da `0.00` también a tiempo. Una que no está viva, `None`, aunque su columna diga
    `pending`.
  - La escritura: con devolución, la fila de auditoría lleva los dos cambios, con el monto como texto; con cero, solo el del estado, y la columna queda vacía.
  - La excepción responde 409 en el manejador.
- **Criterio de aceptación:** fuera del texto de los términos, el 80 % y las 36 horas se escriben una sola vez en `app/`, en este módulo; ningún test usa la hora real.
- **Fuera de alcance de esta fase:** las rutas y quién llama a la regla.
- **Commit** (E1: el cuerpo)**:** `feat(reservations): decide when to cancel and how much to refund`
  ```text
  The terms promised 80 % up to 36 hours before, and no code computed it
  (BE-72, ADR-0047). One function gives the amount, or says the reservation
  cannot be cancelled: the detail will show it and the cancellation will
  apply it, so the two never disagree. The minute of the limit is included,
  and every day and hour is Colombia's.

  stage_cancellation writes the change and its audit row and never commits,
  as stage_expiries does: whoever calls it ends the transaction.
  ```

### Fase E (E1: antes D) — Cancelar, marcar y encontrar, en el servicio
- **Parada de David: no**
- **Archivos (5):** `app/services/reservation_service.py`, `app/models/reservation.py`, `app/repositories/reservation_repository.py`,
  `tests/test_reservation_cancellation.py`, `tests/test_reservation_listing.py`
- **Cambios exactos:**
  - `cancel_own(reservation_id, tourist, expected_refund) -> Reservation`: toma la hora una vez, bloquea la reserva con `lock` y comprueba, en este orden: existe y
    es suya (`NotFoundError`, igual para las dos); se puede cancelar; y el valor es el que leyó (`CancellationConflictError`). Después prepara la
    cancelación y confirma.
  - `mark_refunded(reservation_id, receipt, admin) -> Reservation`: bloquea; `NotFoundError` si no existe; `CancellationConflictError` si no se le debe nada o ya está
    hecha. Escribe `refunded_at` y `refund_receipt`, con una fila `UPDATE` del admin, y confirma.
  - `ReservationStatusFilter.refund_pending`: canceladas con `refund_amount` y sin `refunded_at`. `_in_status` lo resuelve en la consulta.
- **Tests (RED primero):**
  - Sin pagar: queda `cancelled` y sin devolución; el mismo turista reserva otra enseguida, y otro turista toma la misma fecha.
  - Pagada, a tiempo: `40000.00` guardados. Tarde: cancelada y sin devolución. En las dos, una fila `UPDATE` con la cédula del turista.
  - Rechazos, sin escribir nada: ajena e inexistente; ya cancelada; vencida por la hora que la tabla dice `pending`; ya marcada `expired`; de hoy; de ayer.
  - (C7) Leyó `40000.00` y ya es `0.00`; leyó `0.00` y mientras tanto se pagó: conflicto en las dos, y la reserva sigue igual.
  - Marcar: guarda la hora y el comprobante, con la cédula del admin. Dos veces, una reserva sin devolución y una que no existe se rechazan, y el primer comprobante
    no cambia.
  - Si no se puede guardar la fila de auditoría, no queda nada, ni al cancelar ni al marcar.
  - `refund_pending` trae solo la pendiente: ni la hecha, ni la cancelada sin devolución, ni la `confirmed`. El contrato publica el valor.
- **Criterio de aceptación:** cancelar y marcar no emiten ninguna sentencia sobre `payment_attempts`; `reservation_expiry.py` y `payment_service.py` no cambian.
- **Fuera de alcance de esta fase:** las rutas nuevas y los campos de las respuestas.
- **Commit:** `feat(reservations): cancel a reservation and mark its refund as done`
  ```text
  A tourist cancels their own live reservation until the day before, and an
  admin marks the refund as done with its receipt (BE-72, ADR-0047). The
  tourist sends the amount they read: if the limit passed meanwhile, or a
  payment arrived, nothing is cancelled.

  Both lock only the reservation, so they cannot deadlock with a gateway
  notice, which locks the payment first. refund_pending joins live among
  the statuses an admin filters by: what is owed can be found without
  knowing which reservations they are.
  ```

### Fase F (E1: antes E) — El turista lo lee y cancela
- **Parada de David: no**
- **Archivos (5):** `app/services/reservation_detail_service.py`, `app/schemas/reservation_detail.py`, `app/api/routers/reservation.py`,
  `tests/test_route_guards.py`, `tests/test_reservation_detail.py`
- **Cambios exactos:**
  - `GET /reservas/mias/{reservation_id}` gana cuatro claves, siempre presentes: `can_cancel`; `refund_if_cancelled` (el valor de ahora, o `null` si no se puede cancelar);
    `refund_amount` (lo que se le debe por haber cancelado, o `null`); y `refunded_at` (cuándo quedó hecha, o `null`). Sin otra consulta: está viva si su estado
    real no es `cancelled` ni `expired`.
  - `PATCH /reservas/{reservation_id}/cancelar`, con `TouristDep` y el id acotado. Cuerpo: `expected_refund`, obligatorio, de cero en adelante y con dos decimales
    como mucho. Responde 200 con `id`, `status` y `refund_amount`, que aquí es `0.00` si no se devuelve nada (C3). Va antes de la ruta que se declara la última.
  - El inventario gana la ruta: `tourist`, con cuerpo vacío, y 422 pasado el guard.
- **Tests (RED primero),** por HTTP:
  - Lee `40000.00`, cancela con ese valor, recibe 200 y las tres claves exactas; vuelve a leer: `cancelled`, `can_cancel` falso, `refund_if_cancelled` nulo,
    `refund_amount` `40000.00` y `refunded_at` nulo.
  - Una sin pagar: lee y envía `0.00`. Una vencida por la hora: `can_cancel` falso.
  - 404 con el mismo cuerpo para la ajena y la que no existe; 409 al repetir y con otro valor; 422 sin `expected_refund`, con uno negativo, con tres decimales y
    con un id fuera de su columna.
  - **El pago que se aprueba después de cancelar** (C14): se inicia, se cancela y llega el aviso firmado. La reserva sigue `cancelled`; el pago sale en `payments` con
    `refund_due` en verdadero; y `refund_amount` sigue nulo.
  - `OWN_KEYS` gana las cuatro claves.
- **Criterio de aceptación:** `payments` y `unapproved_payments` responden lo de antes; todas las lecturas del detalle siguen en la foto de ADR-0042.
- **Fuera de alcance de esta fase:** el comprobante, el listado `mias` y el detalle del admin.
- **Commit:** `feat(reservations): let a tourist cancel their reservation`
  ```text
  PATCH /reservas/{reservation_id}/cancelar cancels one of the caller's own
  reservations (BE-72, ADR-0047). Their detail says whether it can be
  cancelled and how much is refunded now, and, once cancelled, how much is
  owed and when it was paid back. The client reads the detail again after a
  409, so everything a tourist has to know is there.

  A payment approved after the cancellation still waits to be refunded in
  full (BE-71); a test now holds it. Additive: no key changes.
  ```

### Fase G (E1: antes F) — El admin encuentra las devoluciones y las marca
- **Parada de David: sí** (la ronda, abajo)
- **Archivos (5):** `app/schemas/reservation.py`, `app/api/routers/reservation.py`, `tests/test_route_guards.py`, `tests/test_reservation_listing.py`,
  `tests/test_reservation_detail.py`
- **Cambios exactos:**
  - Cada fila de `GET /reservas/`, y con ella el detalle del admin, gana `refund_amount`, `refunded_at` y `refund_receipt`, nulos si no hay devolución.
  - `PATCH /reservas/{reservation_id}/devolucion`, con `AdminDep` y el id acotado. Cuerpo: `refund_receipt`, sin espacios alrededor, de 1 a 100 caracteres y sin el
    carácter nulo. Responde 200 con `id`, `refund_amount`, `refunded_at` y `refund_receipt`.
  - Los docstrings del filtro `status` nombran `refund_pending`. El inventario gana la ruta: `admin`, con cuerpo vacío.
- **Tests (RED primero),** por HTTP:
  - Un admin, y también un superadmin: `status=refund_pending` trae la reserva con su valor; la marca (200, claves exactas); y deja de salir. Su turista lee
    `refunded_at` con esa hora, y ninguna clave con el comprobante.
  - 409 al marcar dos veces y al marcar una sin devolución; 404 para una que no existe; 422 sin comprobante, vacío, de solo espacios, de 101 caracteres y con el
    carácter nulo. Un turista recibe 403 (inventario).
  - El detalle del admin muestra las dos filas de auditoría, la del turista y la suya. Las claves exactas del listado y del detalle ganan las tres.
- **Criterio de aceptación:** compuerta en 0, sin bajar de 2000 tests ni de 99,55 % de cobertura; y la ronda sale como está escrita.
- **Fuera de alcance de esta fase:** desmarcar, los pagos con `refund_due` y las métricas.
- **Commit:** `feat(reservations): let an admin find and mark the refunds owed`
  ```text
  ASOPRADO pays the refunds outside the app, so an admin has to find them
  and leave proof (BE-72, ADR-0047). GET /reservas/?status=refund_pending
  lists what is owed, each row with its amount, and
  PATCH /reservas/{reservation_id}/devolucion marks it as done.

  The receipt is required, and marking twice is a 409: it cannot be undone,
  because the tourist already reads it as done. Additive: the rows of the
  listing gain three keys and lose none.
  ```

### Fase H (E1: antes G) — ADR-0047 y los README
- **Parada de David: no**
- **Archivos (5):** `docs/adr/0047-el-turista-cancela-su-reserva-y-la-devolucion-se-hace-a-mano-con-registro.md` (nuevo), la línea "Estado" de
  `docs/adr/0031-las-consultas-de-reservas-solo-leen-y-muestran-el-estado-real.md` y de
  `docs/adr/0042-el-detalle-de-una-reserva-lleva-sus-pagos-y-las-consultas-ganan-filtros.md`, `README.md` y `README.es.md`
- **Cambios exactos:**
  - ADR-0047, con el texto literal de abajo y `{fecha}` puesta: el día en que David apruebe este plan.
  - En "Estado" de los otros dos, antes de "El resto sigue vigente.": en ADR-0031, "**Y por ADR-0047** ({fecha}): el filtro `status` del admin admite además
    `refund_pending`, las devoluciones que se deben (punto 5)."; en ADR-0042, "**Y por ADR-0047** ({fecha}): el detalle del turista y la fila del admin llevan
    además la devolución de una reserva cancelada (puntos 1 y 7)."
  - Los README, lo mismo en su idioma: las dos rutas, con su cuerpo y sus códigos; las cuatro claves del detalle del turista; las tres del admin; y
    `refund_pending`.
- **Tests (RED primero):** no aplica: solo documentos.
- **Criterio de aceptación:** el ADR es, letra por letra, el de este plan; fuera de "Estado", ADR-0031 y ADR-0042 no cambian; compuerta en 0.
- **Fuera de alcance de esta fase:** los documentos de la sesión Mentor (Residuales, 8 y 9).
- **Commit:** `docs(adr): add ADR-0047, cancellations and refunds by hand`
  ```text
  It records why the 80 % is paid outside the app, what Wompi answered when
  David tried it, and what stays undone (BE-72). It supersedes in part
  ADR-0031, whose status filter gains a value, and ADR-0042, whose two
  details gain the refund. Both READMEs describe the two new routes.
  ```

## Lo que tiene que mostrar la ronda

Después de la auditoría de G y antes de H (E1), contra el PostgreSQL local de David. El guion lo escribe la sesión Mentor.

1. **La migración:** sube, `alembic check` no encuentra diferencias, los cuatro `CHECK` están en `pg_constraint`, y baja y vuelve a subir. Las reservas que ya
   existían no cambian.
2. **El recorrido:** cancelar una sin pagar y reservar otra enseguida; cancelar una pagada a tiempo, y otra para mañana, que no da derecho a nada; encontrar la
   pendiente, marcarla y verla como la ve el turista; y la auditoría de cada paso.
3. **Dos cancelaciones a la vez de la misma reserva:** una responde 200 y la otra 409, con una sola fila de auditoría.
4. **Una cancelación a la vez que un aviso de pago, en los dos órdenes** (adaptador falso, aviso firmado). Si entra primero el aviso, la reserva queda `confirmed` y
   quien envió `0.00` recibe 409. Si entra primero la cancelación, la reserva queda `cancelled` y el pago, `refund_due`. En ninguno hay un error de interbloqueo
   (`40P01`).
5. **Dos admins marcan la misma a la vez:** una sola marca, un solo comprobante.

Si 3, 4 o 5 no salen así, H no empieza (E1). **No muestra** dinero de verdad, ni nada contra Wompi.

## Lo que este ítem le pide al cliente

1. **Quitar que el dinero vuelve por la pasarela** (A6 de `docs/para-el-backend.md`). Lo devuelve ASOPRADO, por fuera de la aplicación, y no se promete un plazo.
2. Pintar "Cancelar" con `can_cancel`, y antes de confirmar mostrar `refund_if_cancelled`, también cuando es cero. No calcular ni el 80 % ni las 36 horas.
3. Enviar ese mismo valor en `expected_refund`, tal como llegó. **Ante cualquier 409, volver a pedir el detalle** y mostrar el dato nuevo.
4. Después de cancelar, mostrar `refund_amount` y, cuando llegue, `refunded_at`, en hora de Colombia. Si se canceló sin pagar, se puede reservar otra enseguida (A3).
5. No llevar a pagar una reserva cancelada. Si una página de Wompi quedó abierta y se paga, ese pago sale con `refund_due`.
6. Para el admin, lo nuevo: listar con `status=refund_pending` y marcar con el comprobante, pidiendo confirmación, porque no se deshace.
7. Nada por los términos `borrador-2` ni por la política `borrador-3` (E1), si lee cada versión de su ruta: un registro abierto con la anterior recibe el 409 que ya trata.
8. (E1) **El aviso de borrar la cuenta** mira las reservas de `GET /reservas/mias` sin `group`, que da las activas de hoy en adelante, y no el estado: una pagada sigue
   `confirmed` después de su día. Pide cancelar primero las que tengan `can_cancel`, que está en el detalle de cada una y no en la lista. Una para hoy no lo tiene, y el
   aviso no puede pedir que la cancele.

## Texto de ADR-0047

Literal, con un solo hueco: `{fecha}`. **No se escribe en `docs/adr/` hasta la fase H (E1).** Lo que E1 cambió aquí dentro no lleva
marca: el punto 13, nuevo; el 12; tres consecuencias, sobre borrar la cuenta; la alternativa 1, corregida, la 8 y la 9, que ahora dicen que decidió David, y la 10, nueva; y
las menciones a E1, a ADR-0040 y a `tests/test_privacy_policy.py`.

````markdown
# ADR-0047 — El turista cancela su reserva, y la devolución se hace a mano y queda registrada

- **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-72)
- **Propuesta:** Claude, `plan-redactor` (30 dic 2026), sobre las decisiones de David del 30 nov, del 1 dic y del 30 dic (secciones A
  y B de la adenda de la verificación de BE-72, y la enmienda E1 de su plan) y las consecuencias que leyó de ellas la sesión Mentor
- **Ubicación en el repo:**
  `docs/adr/0047-el-turista-cancela-su-reserva-y-la-devolucion-se-hace-a-mano-con-registro.md`
- **Supersede parcialmente:**
  1. ADR-0031, en el punto 5: `status` admite además `refund_pending`, que como `live` no es un estado (punto 9).
  2. ADR-0042: en el punto 1, que el detalle del turista lleva lo de su listado y los pagos; y en el punto 7, lo que lleva cada fila
     del admin. Los dos ganan la devolución (puntos 4 y 9).

  El resto de los dos sigue vigente.
- **Origen:** backlog BE-72; `docs/deuda/BE-72/verificacion.md`, con sus dos adendas, y `docs/deuda/BE-72/plan.md`. Relación: ADR-0002
  (ya preveía que el usuario cancela), ADR-0021 (la auditoría), ADR-0028 (la reserva viva y la espera), ADR-0029 (los códigos),
  ADR-0030 (la transacción), ADR-0034 (`refund_due` y el orden de los bloqueos), ADR-0035 (el adaptador sigue sin llamar a nadie),
  ADR-0037 (los términos), ADR-0040 (la política de datos) y ADR-0043 (el redondeo y las métricas).

## Contexto

Los términos prometían al turista cancelar su reserva y recibir el 80 % si lo hacía hasta 36 horas antes, "por la pasarela de pagos",
y ningún código lo hacía. Quien reservaba sin pagar y se arrepentía no podía reservar otra cosa hasta que su plazo venciera.

David probó la pasarela el 30 dic: Wompi solo anula el valor completo, y su operación de reembolsos no se puede usar hoy en su
cuenta. Quedaba devolver por fuera de la aplicación, y entonces nadie sabría desde ella a quién se le debe, cuánto, ni si ya se hizo.

## Decisión

1. **El turista cancela una reserva suya, pagada o sin pagar:** `PATCH /reservas/{reservation_id}/cancelar`, con el guard de turista. La
   reserva queda `cancelled` y su fecha, libre.
2. **Hasta las 23:59 del día anterior al de la reserva,** en hora de Colombia. El corte es de día y no de hora: sin él se podría
   cancelar un servicio ya recibido.
3. **Se devuelve el 80 % de lo pagado si cancela hasta 36 horas antes,** contadas hacia atrás desde las 23:59 del día anterior al de
   la reserva; después cancela igual y no se le debe nada. Para el día 3, el límite es el 1 a las 11:59, con ese minuto entero
   incluido. Lo pagado es `total_amount`, porque solo confirma una reserva un pago por ese valor. Se redondea a dos decimales con la
   regla de ADR-0043. Lo calcula una sola función, `refund_if_cancelled` (`app/services/reservation_cancellation.py`).
4. **El turista lo lee antes, en el detalle de su reserva:** `can_cancel` y `refund_if_cancelled`. Después de cancelar, `refund_amount` y
   `refunded_at` dicen cuánto se le debe y cuándo quedó hecho.
5. **Al confirmar envía el valor que leyó, en `expected_refund`.** Si ya no es ese, porque pasó el límite o entró un pago, recibe 409 y
   no se cancela nada: nadie cancela creyendo que recibe otra cantidad.
6. **Los códigos** (ADR-0029): 404, con el mismo cuerpo, para una reserva ajena y para una que no existe; 409 si ya está cancelada, si
   venció, por la hora y no por la columna, o si su día ya llegó.
7. **La devolución se hace a mano, con registro** (David). La aplicación anota cuánto se debe, congelado al cancelar; ASOPRADO lo
   devuelve por fuera. Vive en la reserva: `refund_amount`, `refunded_at` y `refund_receipt`. La base garantiza que el monto es mayor que
   cero, que solo lo tiene una cancelada, y que la fecha y el comprobante van juntos y solo donde hay monto. Una fila, una
   devolución. `refund_due` no cambia de significado: habla de un pago que no confirmó su reserva, y se debe entero.
8. **La marca un admin o un superadmin, con comprobante obligatorio** (David): `PATCH /reservas/{reservation_id}/devolucion`. Marcar dos
   veces, o una reserva a la que no se le debe nada, es 409. **No se puede desmarcar:** quien se equivoque pide ayuda al equipo de
   desarrollo.
9. **Un admin encuentra lo que se debe con `GET /reservas/?status=refund_pending`.** Cada fila lleva el monto, la fecha y el comprobante.
   Al turista no se le muestra el comprobante.
10. **Cada paso queda en la auditoría** (ADR-0021): la cancelación es un `UPDATE` de la reserva con la cédula del turista, que lleva el
    estado y lo que se debe; marcarla, otro, con la cédula del admin. Así se distingue de una cancelación de ASOPRADO.
11. **Cancelar y marcar bloquean solo la reserva.** El aviso de la pasarela bloquea el intento y después la reserva (ADR-0034, punto 9):
    como la cancelación no toca `payment_attempts`, ninguno puede quedarse esperando al otro.
12. **Los términos pasan a `borrador-2`:** su regla 2 dice hasta cuándo se cancela y que la devolución la hace ASOPRADO por fuera de la
    aplicación; y su regla 4, que borrar la cuenta no cancela las reservas, y que se cancelen antes. El texto lo autorizó David.
13. **La política de datos pasa a `borrador-3`** (ADR-0040, punto 2): su punto 3 dice que se guarda cuánto se debe, cuándo quedó hecha la
    devolución y el comprobante, que puede llevar la cuenta o el celular del turista. El texto lo autorizó David. Cambia antes de que
    ningún commit guarde esos datos.

## Consecuencias

- **Un turista puede tener tomada una fecha sin pagar nunca,** si reserva y cancela en bucle: una cancelada no cuenta para la espera de
  ADR-0028 (punto 6). David lo dejó "sin freno, declarado", por falta de tiempo `(backlog BE-107)`.
- **La misma regla vale para todas las cuentas,** también para las que no consta que aceptaron los términos. Es la respuesta a lo que
  ADR-0037 (punto 2) dejaba a este ítem.
- **Una reserva para mañana nunca da derecho al 80 %:** su límite pasó antes de reservarla. Una para pasado mañana, solo si se cancela
  antes de las 12:00 del día en que se hizo.
- **Quien reserva cerca de la medianoche para el día siguiente** puede llegar a las 00:00 sin haber pagado: todavía puede pagar, y ya no
  puede cancelar. Su cupo queda libre al vencer.
- **Quien dejó de ser turista no cancela,** como ya le ocurre al pagar.
- **Borrar la cuenta no cancela las reservas** (David). El cliente pide cancelarlas antes. No cubre a quien llame directo a la API ni a un
  admin que borre la cuenta de un turista. La reserva sigue ocupando su fecha: sin pagar, hasta que vence, salvo que un pago que quedó
  abierto se apruebe y la confirme; pagada, sin plazo. Y desde una cuenta borrada no se puede cancelar, porque no se puede entrar
  `(backlog BE-85)`.
- **Una reserva para hoy sigue activa y ya no se puede cancelar:** esa cuenta se borra con la reserva puesta, o al día siguiente.
- **Quien cancela una pagada y después borra su cuenta ya no puede leer cuándo quedó hecha su devolución.** A un admin le sigue saliendo
  entre las pendientes, con el nombre, el correo y la fecha en que se borró la cuenta.
- **Un pago que se aprueba después de cancelar** queda `approved` y `refund_due`, por el 100 %. Nadie lo devuelve hasta
  `(backlog BE-71)`.
- **Una anulación hecha en el panel de Wompi no cambia nada en la aplicación.** Para ella, la devolución es la que marca un admin.
- **Nada comprueba que el dinero se devolvió:** la prueba es el comprobante, y quién lo escribió está en la auditoría.
- **No se promete un plazo para devolver.** Lo decide ASOPRADO `(backlog BE-93)`.
- **Las métricas cambian solas:** una pagada que se cancela deja de sumar en `confirmed_amount` y baja la tasa. El 20 % que conserva
  ASOPRADO, o el 100 % de quien canceló tarde, no se cuenta en ningún sitio.
- **Las cuentas que aceptaron `borrador-1` de los términos o `borrador-2` de la política los conservan;** volver a pedir la aceptación
  sigue sin decidir (ADR-0037, ADR-0040).
- **Límite del registro:** cabe una devolución por reserva, y solo en una cancelada. Si `(backlog BE-71)` tiene que devolver dos pagos de
  una reserva, o el de una vencida, necesita otra cosa.
- **Aditivo** (ADR-0025): dos rutas, un valor de un filtro y claves nuevas en tres respuestas. La migración no llena ninguna fila;
  bajarla borra las devoluciones registradas.

## Alternativas consideradas

1. **Devolver por la API, con respaldo a mano.** Devolver por la pasarela era la decisión de David del 30 nov; la cambió al ver las
   pruebas. Si algún día Wompi habilita su API, se añade encima de este registro.
2. **Esperar a Wompi.** No elegida por David: el turista seguiría sin poder cancelar.
3. **Que solo un superadmin marque la devolución.** No elegida por David: nadie decide nada ahí. El turista ya canceló y la aplicación ya
   calculó el monto.
4. **Que una cancelada cuente igual que una vencida para la espera,** que era la primera recomendación de la sesión Mentor, **o un límite
   aparte.** No elegidas por David. Una espera de 5 minutos cada 6 intentos, que él propuso, dejaba la fecha tomada 174 de cada 179
   minutos.
5. **Cancelar hasta el mismo día de la reserva.** No elegida por David.
6. **Una regla distinta para las cuentas que no aceptaron los términos.** No elegida: David respondió que la API no cambia por ellas.
7. **Una tabla de devoluciones.** No elegida: con una por reserva repite la clave de la reserva y no añade nada; y si apuntara al intento
   de pago, insertarla lo bloquearía después de la reserva, al revés que el aviso.
8. **Cancelar con el monto que haya en ese momento, sin preguntar.** No elegida por David: quien leyó 40.000 podría recibir cero sin
   saberlo.
9. **Poder desmarcar una devolución.** No elegida por David: el turista ya la leyó como hecha.
10. **Que borrar la cuenta cancele sus reservas.** Era la decisión de David del 13 y del 14 dic. No elegida el 30: lo resuelve el cliente,
    que pide cancelarlas antes.

## Evidencia

- **Medido por David el 30 dic 2026 en el ambiente de pruebas de Wompi,** con tres pagos aprobados de $50.000:

  | Qué se pidió | Qué respondió |
  |---|---|
  | Anular $40.000 de un pago con tarjeta | HTTP 201, `unprocessable`: "Sólo las transacciones con el mismo monto original pueden ser potencialmente anuladas." Siguió `APPROVED` |
  | Anular el total del mismo pago | HTTP 201. La respuesta todavía decía `APPROVED`; segundos después, `VOIDED` |
  | Devolver $40.000 (`POST /refunds`), con tarjeta y con Nequi | 422: la versión 1 no funciona en pruebas, y para la 2 hay que escribir a soporte |

  **Un 201 de Wompi no significa que lo haya hecho:** quien algún día escriba esa llamada tiene que leer el cuerpo y volver a consultar.
  Límites: solo el ambiente de pruebas, el mismo día del pago y una cuenta. Nada se sabe de producción.
- **Fuentes,** leídas por la sesión Mentor el 30 dic; quien redactó este ADR no las abrió, salvo la de PostgreSQL.
  - Wompi, "Transacciones" (https://docs.wompi.co/docs/colombia/transacciones/): la anulación es solo para tarjeta y "para ciertos
    estados".
  - Wompi, centro de ayuda (https://soporte.wompi.co/hc/es-419/articles/360046916653): el comercio anula el mismo día; después se le pide
    a soporte, que responde en diez días hábiles como máximo.
  - Wompi, reglamento de comercios, cláusula 6.11, por una herramienta que lo resume: no garantiza que un reembolso proceda, y puede
    cobrarlo.
  - En extractos de un buscador: WooCommerce (https://woocommerce.com/document/woocommerce-refunds/) distingue la devolución automática de
    la manual, que solo la registra; Shopify (https://help.shopify.com/manual/orders/refund-cancel-order) la deja en manos de quien tenga
    ese permiso; y OWASP cataloga como OAT-021 apartar existencias sin comprarlas.
  - PostgreSQL 16, "Explicit Locking" (https://www.postgresql.org/docs/16/explicit-locking.html), en extracto (13.3.2), leída por quien
    redactó este ADR: `FOR KEY SHARE` choca con `FOR UPDATE`.
- **La suite:** `tests/test_reservation_cancellation.py`, `tests/test_reservation_detail.py`, `tests/test_reservation_listing.py`,
  `tests/test_migration_reservation_refunds.py`, `tests/test_terms.py` y `tests/test_privacy_policy.py`. Lo que SQLite no ve, los
  bloqueos, lo prueba David contra su PostgreSQL, en la bitácora del día en que lo corre.
````

## Verificación final

Desde la raíz, en Git Bash. "Hoy" es `a9a6532` (E1), con el mismo código que `ce29502`.

```bash
# 1. Las dos rutas → 1 y 1 (hoy 0 y 0); y el inventario, en verde
grep -cF '"/{reservation_id}/cancelar"' app/api/routers/reservation.py
grep -cF '"/{reservation_id}/devolucion"' app/api/routers/reservation.py
./venv/Scripts/python.exe -m pytest tests/test_route_guards.py tests/test_migration_chain.py tests/test_terms.py tests/test_privacy_policy.py -q
# 2. Una sola fórmula → 1 línea, en app/services/reservation_cancellation.py (hoy ninguna)
grep -rnF 'Decimal("0.80")' app --include=*.py
# 3. Lectores que deciden por la columna → las mismas 2 líneas de hoy: payment_service.py y reservation_service.py
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v "app/repositories/reservation_repository.py"
# 4. Nadie llama a la pasarela → sin salida
grep -rnE "import (httpx|aiohttp|requests)|private_key|PRIVATE_KEY" app --include=*.py
# 5. Lo que no se toca → sin salida (E1: sale la política y entra user_service.py)
git diff --name-only ce29502 -- app/adapters app/services/payment_gateway.py app/services/payment_service.py app/repositories/payment_repository.py app/models/payment.py app/models/audit.py app/core/config.py app/services/user_service.py app/api/dependencies.py .env.example conftest.py pyproject.toml constraints.txt
# 6. (E1) Los términos → 1 línea, la de la regla 3 (hoy 2); y en cada README, 1 línea por versión: términos borrador-2 y política borrador-3 (hoy 0 y 0)
grep -cF "pasarela" app/core/terms.py
grep -cF '"accepted_terms_version": "borrador-2"' README.md README.es.md
grep -cF '"accepted_privacy_policy_version": "borrador-3"' README.md README.es.md
# 7. (E1) Ninguna huella cambia ni se quita, en los términos ni en la política → sin salida
git diff ce29502 -- tests/test_terms.py tests/test_privacy_policy.py | grep -E "^-[^-]"
# 8. (E1) Los archivos del ítem fuera de docs/ → 24; 25 si AGENTS.md ya lleva su texto (Residuales, 8)
git diff --name-only ce29502 -- . ':!docs' | wc -l
# 9. Ningún commit rompe el contrato → sin salida
git log --format=%s ce29502..HEAD | grep -E "^[a-z]+(\([a-z0-9-]+\))?!:"
# 10. Los ADR → 3 archivos (0031, 0042 y 0047); y, con la fecha puesta, sin salida
grep -l "ADR-0047" docs/adr/*.md
grep -n "{fecha}" docs/adr/0031-*.md docs/adr/0042-*.md docs/adr/0047-*.md
# 11. La compuerta → salida 0, 2000 tests o más y 99,55 % o más
./venv/Scripts/python.exe scripts/check.py
# 12. (E1) Ni el código ni los commits de las fases nombran BE-85 → las dos, sin salida (hoy, igual)
grep -rnF "BE-85" app tests alembic --include=*.py
git log --format=%B a9a6532..HEAD -- app tests alembic docs/adr README.md | grep -F "BE-85"
```

## Residuales

1. **Cerrado (E1).** La política de datos no nombraba la devolución ni su comprobante: lo hace la fase B.
2. **El pago que se aprueba después de cancelar** (C14): nadie devuelve ese 100 %. Destino: `(backlog BE-71)`, con el límite del punto 5 de "Donde la adenda y el
   código no coinciden".
3. **La anulación hecha en el panel de Wompi** no cambia nada aquí (C15; `app/services/payment_service.py:247`). Destino: nota en `(backlog BE-71)`.
4. **En cuántos días devuelve ASOPRADO** (E2) y si se vuelve a pedir la aceptación a quien aceptó `borrador-1` de los términos o
   `borrador-2` de la política (E1). Destino: `(backlog BE-93)`.
5. **Reservar y cancelar en bucle.** Ya tiene fila: `(backlog BE-107)`.
6. **La API de reembolsos de Wompi.** Fila sugerida, `Sale → B-FUTURO`: "Devolver por la API de Wompi encima del registro de BE-72. `/v1/refunds` existe y responde
   422 en pruebas; la versión 2 se pide a soporte. Un 201 no significa que lo haya hecho (ADR-0047)".
7. **La regla 3 de los términos sigue prometiendo "por la pasarela de pagos",** y las pruebas dicen que un reembolso no se puede dar por hecho. Destino:
   `(backlog BE-71)`.
8. **El texto para `AGENTS.md` §3,** que David lee y coloca la sesión Mentor:
   > - **Cancelación del turista (ADR-0047):** `PATCH /reservas/{reservation_id}/cancelar` cancela una reserva viva de quien llama mientras hoy, en Colombia, sea
   >   anterior a su día. Cuánto se devuelve lo dice solo `refund_if_cancelled` (`app/services/reservation_cancellation.py`): el 80 % de `total_amount` si está
   >   pagada y no pasó el límite de las 36 horas, y si no, cero. El turista lo lee en su detalle (`can_cancel`, `refund_if_cancelled`) y lo envía en `expected_refund`: si ya no es
   >   ese, 409 y no se cancela. `stage_cancellation` escribe y audita sin confirmar; confirma quien la llama. Cancelar y marcar bloquean solo la reserva y no
   >   tocan `payment_attempts`. La devolución la hace ASOPRADO por fuera: `reservations.refund_amount` la escribe solo la cancelación, y `refunded_at` y
   >   `refund_receipt`, juntas, `PATCH /reservas/{reservation_id}/devolucion`, para un admin; marcada, no se desmarca. No es `refund_due`, que habla de un pago
   >   que no confirmó su reserva. Un admin encuentra lo pendiente con `status=refund_pending`, y al turista no se le muestra el comprobante. Una `cancelled` no
   >   cuenta para la espera de ADR-0028 (`(backlog BE-107)`).
9. **Los documentos de la sesión Mentor,** al cerrar: `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md` y `docs/para-el-cliente.md`.
   (E1) Este último tiene que decir: la ruta para cancelar; dónde lee el turista cuánto se le devuelve y si ya se hizo; cómo un admin encuentra las devoluciones que se deben y
   las marca; y las versiones `borrador-2` y `borrador-3`. Hoy dice que cancelar no existe (`:301-302`).
10. **(E1) Un pago puede confirmar la reserva de una cuenta ya borrada** (`app/services/payment_service.py:70`): punto 7 de "Donde la adenda y el código no coinciden". Destino: nota
    en `(backlog BE-85)`.

## Referencias

Context7 no respondió en la sesión que escribió el plan ni en la que aplicó E1 (tiempo agotado); E1 no añade ninguna API (E1). Lo que sigue sale del código instalado en `venv/`; no se abrió la documentación en línea de esas librerías, así
que no se enlaza.

- Alembic 1.18.4, `batch_alter_table` con `create_check_constraint`: probado en una base SQLite en memoria; ya lo usa `b74c5e1d8a30`.
- SQLAlchemy 2.0.48, `with_for_update()`: emite `FOR UPDATE` (`sqlalchemy/dialects/postgresql/base.py:2146`); ya lo usa `ReservationRepository.lock`.
- Pydantic 2.12.5, `StringConstraints(strip_whitespace=True)` y `Decimal` acotado: probados; recorta antes de medir el largo, y rechaza `NaN`.
- PostgreSQL 16, bloqueos de fila: https://www.postgresql.org/docs/16/explicit-locking.html, leída en extracto (13.3.2).

---

## Enmiendas aprobadas

### E1 — Los dos textos que lee el turista cambian más de lo que el plan decía, y BE-85 no se hace (David, 30 dic 2026, de 16:43 a 17:02; escrita por la sesión Mentor a las 17:07)

**Estado del plan: sigue sin aprobar.** Vuelve al planificador, que rehace lo que E1 cambia. Hasta entonces, donde el plan y E1 difieran, rige E1.

**Decidido por David:**
1. **C7 se queda: "avisar y no cancelar"** (16:52), con la recomendación. Literal: "ahhh pues claro, avisar y no cancelar la reserva". Las fases D y E no cambian.
2. **C9 se queda: "no se desmarca"** (16:53), con la recomendación. La fase F no cambia. El cliente pide confirmación antes de marcar.
3. **La política de datos nombra la devolución "ahora"** (16:54), y no "con BE-108", que era la recomendación de la sesión. Es la pregunta 3 de "Lo que confirmas
   además".
4. **El texto nuevo del punto 3 de la política, autorizado** (16:56: "si"), que leyó en el mensaje. Queda así, literal y en una sola línea de texto:
   ```text
   3. De su actividad se guardan sus reservas y los pagos de esas reservas, con su valor, sus fechas, su estado y el medio de pago. Si usted cancela una reserva pagada y se le debe una devolución, se guarda cuánto se le debe, cuándo quedó hecha y el comprobante que anota ASOPRADO, que puede llevar la cuenta o el celular al que le devolvió el dinero. También se guarda un historial de lo que pasa con su cuenta, sus reservas y sus pagos, que lleva su cédula y, cuando un dato cambia, el valor anterior y el nuevo.
   ```
   Los otros nueve puntos no cambian.
5. **BE-85 no se hace:** borrar la cuenta seguirá sin soltar las reservas. Lo decidió en la sesión del cliente y lo trajo a esta (16:59). Lo resuelve el cliente: con una
   reserva activa, el aviso de borrar la cuenta pide cancelarla primero, y ahí se aplica este ítem. **Queda declarado que no cubre** a quien llame directo a la API ni a un
   admin que borre la cuenta de un turista.
6. **El texto nuevo de la regla 4 de los términos, autorizado** (17:02: "la que recomiendas"), entre dos que leyó. Sin BE-85, la de hoy promete algo que nadie hace. Queda
   así, literal y en una sola línea de texto:
   ```text
   4. Borrar su cuenta no cancela sus reservas. Antes de borrarla, cancele las que tenga activas: al cancelarlas se aplican las reglas 1 y 2.
   ```
   La que no eligió, propuesta por la sesión del cliente: "4. Antes de borrar su cuenta, cancele las reservas que tenga activas. Al cancelarlas se aplican las reglas 1 y 2."
   No decía qué pasa si no lo hace.

**Consecuencias que la sesión Mentor lee de eso (David las confirma al aprobar el plan):**
1. **La fase A cambia también la regla 4,** en el mismo `borrador-2`, que no se ha publicado. Las reglas 1 y 3 no cambian. **La huella es otra:**
   `91fc5836aeba9ca2b8db5ab51248184eb53e556fef858a675b13dc9dc11238f9`, medida por la sesión sobre el texto entero, con la regla 2 de la fase A y la regla 4 de arriba. La que
   dictan la fase A y la sección D de la adenda, que empieza por `a7d98262`, ya no vale. El mensaje de commit de la fase dice también lo de la regla 4.
2. **`CURRENT_PRIVACY_POLICY` pasa a `borrador-3`** (ADR-0040, punto 2), y `tests/test_privacy_policy.py` gana su huella; las líneas de `borrador-1` y
   `borrador-2` no se tocan. Huella del texto entero, medida por la sesión: `9298bd1a650c5aad8f2172021fe77da36dfacb9a82480ff73cc9c552ad6f2c2f`. Los dos README llevan
   `borrador-3` en `accepted_privacy_policy_version` del cuerpo de ejemplo. Un registro que envíe `borrador-2` de la política responde 409, como ya decide ADR-0040, y
   las cuentas que la aceptaron la conservan.
3. **Orden:** la política cambia en una fase anterior a las que guardan la devolución y su comprobante, para que ningún commit los guarde sin decirlo. Las letras de las
   fases siguientes corren; ninguna está ejecutada.
4. **C19 pierde su razón, y el diseño no cambia.** La regla sigue en `app/services/reservation_cancellation.py`, y quien la llama confirma, como en `reservation_expiry.py`.
   Quien podrá usar `stage_cancellation` es `(backlog BE-71)`. Ni el código, ni un docstring, ni un mensaje de commit, ni la regla de alcance dicen que la llamará el borrado de la
   cuenta.
5. **ADR-0047, tres añadidos:** (a) un punto con la política de datos, y ADR-0040 como relación, no como superado; (b) en el punto de los términos, que su regla 4 dice que
   borrar la cuenta no cancela las reservas; y (c) en "Consecuencias", con lo que sigue:
   - Borrar la cuenta no cancela las reservas (David). El cliente pide cancelarlas antes. No cubre a quien llame directo a la API ni a un admin que borre la cuenta de un
     turista. La reserva sigue ocupando su fecha: sin pagar, hasta que vence; pagada, sin plazo. Y desde una cuenta borrada no se puede cancelar, porque no se puede entrar
     `(backlog BE-85)`.
   - Una reserva para hoy sigue activa y ya no se puede cancelar: esa cuenta se borra con la reserva puesta, o al día siguiente.
   - Quien cancela una pagada y después borra su cuenta ya no puede leer cuándo quedó hecha su devolución. A un admin le sigue saliendo entre las pendientes, con el nombre,
     el correo y la fecha en que se borró la cuenta (`AdminReservationResponse`, `app/schemas/reservation.py:208-228`).
6. **ADR-0047, alternativa 1, se corrige.** Hoy dice: "Era la decisión de David del 30 nov; la cambió al ver las pruebas." Tiene que decir: "Devolver por la pasarela era
   la decisión de David del 30 nov; la cambió al ver las pruebas." El respaldo a mano no era parte de esa decisión. **Y gana una alternativa:** que borrar la cuenta cancele sus
   reservas, que era su decisión del 13 y del 14 dic; no elegida el 30, porque lo resuelve el cliente.
7. **"Lo que este ítem le pide al cliente" gana un punto:** el aviso de borrar la cuenta mira las reservas de `GET /reservas/mias` sin `group`, que da las activas de hoy en
   adelante, y no el estado: una pagada sigue `confirmed` después de su día. Pide cancelar las que tengan `can_cancel` en su detalle. Una para hoy no lo tiene, y el aviso no
   puede pedir que la cancele.
8. **El punto 8 de la política** dice que el turista puede corregir su correo. Sigue siendo cierto hasta `(backlog BE-108)`, que traerá otra versión. No se toca aquí.

**Lo que no cambia:** las rutas, los campos, las columnas, los `CHECK`, la regla de las 36 horas y la del día, la regla 2 autorizada, la parada, la ronda y sus cinco puntos, y sin
`!`. `app/services/user_service.py` no se toca.

**Medido por la sesión** en una copia de `ce29502` (CPython 3.14.6, Linux), con los dos textos enteros, el de los términos y el de la política, y sus versiones y huellas en los
tests: `2000 passed`, y ruff en verde.

**Contraste de la sesión con el código,** de lectura: el plan se sostiene en `ReservationRepository.lock` y `_in_status`, en `PaymentService._settle` y `_may_confirm`, en
`ReservationDetailService` y en los modelos. No corrió nada de sus fases. Comprobó la cuenta de 22 archivos. Y que `delete_user_account` (`app/services/user_service.py:325`) no
nombra ninguna reserva.

**Lo que el planificador rehace:** el resumen (C7, C9 y la pregunta 3 dejan de ser preguntas) y su línea "No se toca"; el análisis y la regla de alcance, que hoy deja fuera la
política y nombra a BE-85; las fases (se esperan ocho, con la de la política después de la de los términos) y sus letras, también en "Orden", en la ronda y en los residuales; el
texto de ADR-0047; la "Verificación final" (el comando 5 deja de vigilar `app/core/privacy_policy.py` y gana `app/services/user_service.py`; el 6 y el 7 cuentan también la política;
y el 8 pasa de 22 a 24); "Lo que este ítem le pide al cliente"; el residual 1, que se cierra; el 9, con lo que `docs/para-el-cliente.md` tiene que decir al cerrar (la ruta para
cancelar; dónde lee el turista cuánto se le devuelve y si ya se hizo; y cómo un admin encuentra las devoluciones que se deben y las marca); y `progress.json`.
