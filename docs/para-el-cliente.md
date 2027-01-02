# Para el cliente: qué hace hoy el backend que el cliente debe usar

> **Versión 1.4 — 2 ene 2027.** Bitácora `2027-01-02` (el bloque 13, en `develop`; los términos, en `borrador-3`, en el bloque 12; y que ASOPRADO cancele una reserva no entra en esta entrega).
> Versión anterior: 1.3 — 31 dic 2026, bitácora `2026-12-31` (el bloque 12, con BE-72 ejecutada entera; lo que el backend todavía no tiene; y una línea del bloque 3 que el bloque 11 ya había cambiado; y, tras el merge de BE-72, los bloques 11 y 12, desplegados en `develop`; y lo acordado para recuperar la contraseña; y el bloque 13, con BE-110 ejecutada entera, y una línea del bloque 1).
> Versiones anteriores: 1.2 — 30 dic 2026, bitácora `2026-12-30` (el bloque 11, con BE-105 ejecutada entera; la versión de la política, en el bloque 1; y la ruta de vuelta de Wompi, respondida; y, tras su merge, el bloque 11, en `develop`); 1.1 — 29 dic 2026, bitácora `2026-12-29` (primera versión: nueve bloques, de BE-70 a BE-75; y, con BE-96 ejecutada entera, el bloque 10, en `develop` desde ese día).
>
> **Qué es.** El archivo de handoff del backend hacia el cliente, decidido por David el 28 dic `(CONTEXT §6)`. Dice, bloque
> por bloque, qué hace ya la API en `develop` que el cliente tiene que usar, y cuál es urgente. Su espejo es
> `docs/para-el-backend.md`, en el repositorio del cliente.
>
> **Quién lo escribe y quién lo lee.** Solo lo escribe la sesión Mentor del backend. La sesión del cliente lo lee, en solo
> lectura, y acusa recibo en su archivo: una línea por bloque (leído / implementado / no aplica). Ninguna de las dos
> escribe en el repositorio de la otra.
>
> **Qué manda si este archivo y el código no coinciden:** el código. El contrato vivo es el OpenAPI de la API de `develop`
> (`/openapi.json`, `/docs`). Cada bloque cita el ítem de donde sale; el detalle está en la sección "Lo que este ítem le
> pide al cliente" de `docs/deuda/<ID>/plan.md`.

## Cómo se comprobó esta versión

Los bloques 1 a 9, sobre el commit `1005c53` de `develop` (el merge del PR #134), en una copia, sin tocar el repositorio ni la base de nadie. El bloque 10 sale de su plan y de la ronda de David contra su PostgreSQL `(docs/deuda/BE-96/)`; sus códigos, sus dos campos y el corte por período se comprobaron además, tras su merge, con peticiones a la aplicación sobre un PostgreSQL de la sesión Mentor. Los bloques 1 a 9 se comprobaron así:

- **Contra el OpenAPI que genera la aplicación:** todas las rutas, los parámetros con sus límites, los cuerpos, los campos
  de cada respuesta y las listas cerradas de valores de este archivo.
- **Con peticiones de verdad a la aplicación, sobre SQLite:** el bloque 1 entero (el registro, con ocho cuerpos distintos),
  y los códigos 401, 403, 404 y 422 que citan los bloques 3, 4, 6, 7 y 9.
- **Tomado de los planes y de sus rondas, sin volver a medirlo hoy:** el comportamiento que no se ve en el OpenAPI (qué
  busca `search`, qué filas ve un admin, qué pagos ve un turista, qué hace Wompi).
- **No comprobado por nadie:** el cliente contra ninguno de estos contratos.

## Dónde está cada cosa

- **En `develop`, desplegado:** los bloques 1 a 13. El 11, desde el 30 dic (PR #137) `(backlog BE-105)`; el 12, desde el 31 dic (PR #138) `(backlog BE-72)`; y el 13, desde ese mismo día (PR #139) `(backlog BE-110)`.
  Las versiones que sirve son `borrador-2` de los términos y `borrador-4` de la política, comprobadas el 2 ene en la API.
- **Por llegar a `develop`:** los términos, en `borrador-3`, y el botón de los correos, que se ve también en un buzón que descarta el `<style>` `(backlog BE-112)`.
- **En `staging` y en `main`:** nada de lo de este archivo. Los dos cambios del registro (bloque 1) rompen el contrato y
  llegarán juntos: no conviene promover a `staging` sin un cliente que ya envíe las dos versiones `(docs/deuda/BE-98/)`.

## Reglas que valen para todas las rutas

- **Un 422** llega como `{"detalle": [{"raw_field": "<campo>", "message": "<texto>"}]}`. `raw_field` es el nombre del
  campo o del parámetro tal como se envía (`accepted_privacy_policy_version`, `role`, `reservation_id`): dice qué pintar.
  Con un rango de fechas invertido, `raw_field` es `query`.
- **Un 400, un 403, un 404 o un 409** llegan como `{"detail": "<texto>"}`, en español: el texto se le puede mostrar a la
  persona. **El 401 sin sesión** llega como `{"detail": "Not authenticated"}`: ese no se muestra.
- **400 y 422** piden corregir lo enviado. **409** dice que lo enviado está bien y el estado no lo permite ahora (ADR-0029).
- **Para no filtrar por algo, el parámetro no se envía.** Vacío (`role=`, `status=`, `entity_name=`, `action=`) responde
  422. Dos excepciones: `search` vacío o en blanco no filtra, y `cedula` vacía responde una lista vacía, no todas.
- **Páginas:** `limit` (20 si no se envía; de 1 a 100) y `offset` (desde 0). La respuesta es una lista, sin total: si
  llegan menos filas que `limit`, no hay más. Paginan `GET /usuarios/`, `GET /usuarios/admin/eliminados`,
  `GET /auditoria/`, `GET /reservas/` y `GET /reservas/mias`. No paginan los listados de paquetes ni
  `GET /reservas/por-paquete`.
- **Horas:** llegan en UTC; el cliente las muestra en hora local. **Días:** se envían como `AAAA-MM-DD` y son días de
  Colombia, con los dos extremos incluidos.
- **Dinero:** llega como texto con dos decimales (`"340000.00"`), no como número.
- **El estado de una reserva** que llega es el real: una `pending` cuyo plazo terminó llega como `expired` (ADR-0031).

---

## Bloque 1. URGENTE: el registro de un turista envía dos versiones

**Origen:** `(backlog BE-74)` y `(backlog BE-98)`; ADR-0037 y ADR-0040. **Por qué es urgente:** un cliente que no envíe
`accepted_privacy_policy_version` recibe 422 en todo registro. Mientras no lo haga, el desplegado en `develop` no crea
cuentas.

- **Dos rutas públicas, sin token, con la misma forma:** `GET /usuarios/terminos` y `GET /usuarios/politica-de-datos`
  responden `200 {"version": "borrador-N", "text": "…"}`, cada una con la suya. `text` es texto plano (ni Markdown ni HTML), con una línea en
  blanco entre párrafos.
- **El cuerpo de `POST /usuarios/registro`:** `cedula`, `email`, `first_name`, `last_name`, `phone` (opcional),
  `password`, `accepted_terms_version` y `accepted_privacy_policy_version`. Cada versión es la `version` del texto que
  la pantalla mostró: se lee de su ruta, no se escribe fija en el cliente y no se le muestra al turista.
- **`data_consent` ya no va.** Si se sigue enviando, se ignora, con cualquier valor.
- **Dos casillas en la pantalla, que no viajan:** sin las dos marcadas no se envía el registro. Enviar una versión es
  aceptar ese texto.
- **201:** la cuenta, con `is_active` en `false` hasta que el turista abra el enlace de su correo, como antes. El correo
  vuelve en minúsculas.
- **422** con `raw_field` `accepted_terms_version` o `accepted_privacy_policy_version`: falta, es `null`, es `false` o
  está vacía. Se marca esa casilla.
- **409:** uno de los dos textos cambió y la cuenta no se creó. El `detail` dice cuál, y se puede mostrar. Se vuelven a
  pedir los dos textos, se desmarca la casilla del que cambió y se registra con las versiones nuevas. Si cambiaron los
  dos, el `detail` nombra solo los términos: por eso se piden siempre los dos.
- **400:** el correo o la cédula ya están registrados. Un 409 con las dos versiones vigentes es ese mismo caso, con dos
  registros a la vez: se trata como el 400.
- **Un compromiso del texto que el cliente tiene que poder cumplir:** el párrafo 8 de la política dice que el turista
  corrige sus datos y borra su cuenta "en la aplicación". La API lo permite (`PATCH /usuarios/{cedula}` y
  `DELETE /usuarios/{cedula}`); nadie ha comprobado que el cliente tenga esas dos pantallas. **Su correo, no:** con el bloque
  13 lo cambia ASOPRADO, y así lo dice `borrador-4`.

## Bloque 2. Un turista ve qué días puede reservar, y reserva

**Origen:** `(backlog BE-70)` y `(backlog BE-17)`; ADR-0028 y ADR-0031.

- **El calendario:** `GET /servicios/{service_id}/disponibilidad?date_from=&date_to=`, sin token. Los dos extremos son
  obligatorios. Responde la lista de los días del rango que se pueden reservar. Se pueden pedir meses enteros: un día
  fuera de lo reservable se omite, no se rechaza. `[]` es "PRÓXIMAMENTE". Un paquete en la papelera responde 404.
- **No dice por qué un día está cerrado:** puede estar reservado, no cumplir la antelación o caer fuera del horizonte.
- **Reservar:** `POST /reservas/`, con sesión de turista y cuerpo `{"service_id", "reservation_date"}`. Responde 201
  con `id`, `service_id`, `cedula`, `reservation_date`, `status`, `total_amount`, `party_size_snapshot` y `expires_at`,
  que es hasta cuándo se puede pagar.
- **Solo reserva una cuenta de turista:** a un admin, 403.
- **409:** la fecha ya está tomada, el paquete no se ofrece ese día o no se puede reservar ahora, el turista ya tiene una
  reserva sin pagar, o está en espera por reservas que dejó vencer. El texto de la espera no dice cuándo podrá reservar
  de nuevo.
- **400:** la fecha no cumple la antelación mínima del paquete o está a más de 365 días.

## Bloque 3. Un turista paga su reserva

**Origen:** `(backlog BE-16)`, `(backlog BE-27)` y `(backlog BE-91)`; ADR-0034, ADR-0035 y ADR-0036.

- **Un botón "Pagar"** en cada reserva `pending` propia: `POST /reservas/{reservation_id}/pagos`, sin cuerpo. Responde
  `reference`, `status`, `amount`, `expires_at` y `checkout_url`. El 201 y el 200 se tratan igual: los dos traen el
  intento que hay que pagar.
- **Se lleva al turista a `checkout_url` tal como viene,** sin leerla ni cambiarla: sus datos van firmados.
- **Volver de la página de pago no es haber pagado.** El estado lo da `GET /reservas/mias`. El aviso de Wompi llegó unos
  siete segundos después de terminar el pago en las rondas de David: mientras no llegue, "Pagar" devuelve la misma
  página, y la pantalla dice "estamos confirmando tu pago" en vez de invitar a pagar otra vez.
- **Después de un rechazo se vuelve a ofrecer "Pagar",** mientras la reserva no venza. Un pago rechazado no cierra la
  página de Wompi: el turista puede pagar otra vez en ella, y ese pago cuenta.
- **409 en "Pagar":** la reserva ya no se puede pagar (pagada, vencida, cancelada o paquete retirado). Si llega después
  de un rechazo, puede ser que el pago hecho en la página vieja ya confirmó la reserva: se lee la reserva antes de
  mostrar un error.
- **404:** la reserva no existe o no es suya. **422** con `raw_field` `reservation_id`: el id no es un entero.
- **La página de Wompi ofrece volver a la reserva,** con un botón: bloque 11. En local no lo ofrece, y termina en su propio resumen.
- **Nada del webhook:** es de la pasarela al servidor.

## Bloque 4. Un turista ve sus reservas y el detalle de una

**Origen:** `(backlog BE-17)` y `(backlog BE-95)`; ADR-0031 y ADR-0042.

- **El historial:** `GET /reservas/mias`, con `group` (`upcoming`, `past`, `cancelled`, `expired` o `all`), `status`
  (`pending`, `confirmed`, `cancelled` o `expired`), `date_from`, `date_to`, `limit` y `offset`.
- **Sin `group` rige `upcoming`.** Para buscar por fecha o por estado en todo el historial hay que enviar `group=all`:
  sin él, unas fechas pasadas responden una lista vacía.
- **Cada fila:** `id`, `service_id`, `service_name`, `reservation_date`, `status`, `total_amount`,
  `party_size_snapshot`, `expires_at` y `created_at`. `service_name` es el nombre actual del paquete.
- **El detalle:** `GET /reservas/mias/{reservation_id}`. La misma fila y además `payments`, una lista de
  `{reference, gateway_transaction_id, settled_at, refund_due}`.
- **`payments` trae solo los pagos aprobados,** y puede venir vacía, también en una reserva `confirmed`. `refund_due`
  en `false` es el pago que confirmó la reserva; en `true` es dinero que llegó y está por devolver, y puede aparecer
  con la reserva en `expired`. Los que no se aprobaron van aparte: bloque 11.
- **Cuidado con el texto de "por devolver":** la plataforma todavía no devuelve pagos; la devolución la hace ASOPRADO
  por fuera.
- **Códigos del detalle:** 404 para una reserva ajena y para una que no existe, sin distinguirlas; 403 a un admin; 422
  si el id no es un entero de 1 a 2147483647.

## Bloque 5. Un admin fija la antelación mínima de un paquete

**Origen:** `(backlog BE-92)`; ADR-0038.

- **`min_lead_days`:** entero de 1 a 365. Opcional en el alta (sin él, 1) y en la edición. Fuera de rango, 422.
- **Sale en todas las respuestas de un paquete:** el alta, la edición, la papelera y los listados.
- **En la edición puede reenviarse siempre:** con el mismo valor no se juzga.
- **409:** esa antelación deja el paquete sin ningún día reservable. El `detail` es para mostrárselo al admin.
- **Dos cosas más del formulario de un paquete,** de ítems anteriores y sin bloque propio: el alta exige
  `availability_mode` `(backlog BE-73)`; y la edición (`PUT /servicios/{service_id}`) responde además
  `reservations_left_outside`, las reservas que el cambio deja fuera, que el admin tiene que poder leer
  `(backlog BE-70)`.

## Bloque 6. Un admin busca cuentas

**Origen:** `(backlog BE-97)`; ADR-0039.

- **`GET /usuarios/` y `GET /usuarios/admin/eliminados`** reciben `search`, `role`, `limit` y `offset`, opcionales y
  combinables.
- **Sin `limit` llegan 20 cuentas.** Antes llegaban todas: una pantalla que no pagine muestra solo las primeras 20.
- **Un admin ya no recibe admins, superadmins ni su propia cuenta.** Con `role=admin` recibe 200 y una lista vacía.
- **`role`** acepta `superadmin`, `admin` o `tourist`. "Todos los roles" es no enviarlo.
- **`search`** busca un fragmento del nombre, del apellido o del correo, sin mirar mayúsculas ni acentos, y trata la "ñ"
  como "n" ("munoz" encuentra a "Muñoz"). Máximo, 150 caracteres; más, 422.
- **La búsqueda se vuelve a pedir mientras la persona escribe,** tras una pausa corta, con `offset` otra vez en 0.

## Bloque 7. Un admin consulta la auditoría

**Origen:** `(backlog BE-94)`; ADR-0041.

- **`GET /auditoria/`** recibe, todos opcionales y combinables:
  - `performed_by`: la cédula exacta de quien hizo el cambio, o `system` (lo que el sistema hace solo, como vencer una
    reserva). No busca por nombre: el nombre se busca antes en `GET /usuarios/?search=…` y aquí se envía su cédula.
  - `entity_name`: `User`, `TouristService`, `Reservation` o `PaymentAttempt`, con esa grafía. `entity_id`: el
    identificador exacto (50 caracteres como máximo).
  - `action`: `CREATE`, `UPDATE`, `SOFT_DELETE`, `RECOVER`, `ACTIVATE` o `DEACTIVATE`.
  - `date_from` y `date_to`; cada uno puede ir solo.
  - `limit` y `offset`.
- **Cada fila:** `id`, `timestamp`, `entity_name`, `entity_id`, `action`, `performed_by` y `changes`. Llegan de la más
  nueva a la más antigua.
- **Un admin recibe menos filas que antes:** no le llegan los cambios a cuentas de admin ni de superadmin, tampoco los
  de la suya, ni los de una cédula sin cuenta. Si filtra por una de ellas recibe 200 y una lista vacía: la pantalla
  dice "sin resultados", no un error.

## Bloque 8. Un admin lista las reservas y abre el detalle de una

**Origen:** `(backlog BE-17)` y `(backlog BE-95)`; ADR-0031 y ADR-0042.

- **El listado:** `GET /reservas/`, con `cedula`, `service_id`, `status` (los cuatro estados y `live`, las que ocupan su
  fecha), el día del servicio (`date_from`, `date_to`), el día de creación (`created_from`, `created_to`), `search`,
  `sort`, `limit` y `offset`.
- **Cada fila** lleva lo de la fila del turista y además `cedula`, `first_name`, `last_name`, `email` y
  `tourist_deleted_at`, que dice si esa cuenta está en la papelera.
- **`search`:** un fragmento del nombre, del apellido o del correo del turista, con la regla del bloque 6. Encuentra
  también reservas de cuentas borradas.
- **`sort`:** `newest` (si no se envía) o `service_day`, del día más cercano al más lejano. "Las reservas de un paquete
  por fecha" es `service_id=<id>&sort=service_day`; "las fechas ya tomadas", lo mismo con `status=live`.
- **El detalle:** `GET /reservas/{reservation_id}`. La fila del listado y además:
  - `payments`: todos los intentos de pago, también los rechazados y el que no tiene resultado. Cada uno lleva lo que ve
    el turista y además `id`, `status` (`pending`, `approved`, `declined`, `voided` o `error`), `amount`,
    `payment_method` y `created_at`. `gateway_transaction_id`, `settled_at` y `payment_method` pueden venir en `null`.
  - `audit_trail`: el historial de la reserva y de cada uno de sus pagos, de lo más antiguo a lo más nuevo, completo y
    sin páginas, con la forma de las filas del bloque 7. En una fila de `PaymentAttempt`, `entity_id` es el `id` de su
    pago en `payments`.
- **Idea de David para la pantalla:** mostrar unas pocas filas del historial y desplegar el resto ahí mismo con un "ver
  todo", sin otra llamada.
- **Códigos del detalle:** 404 si no existe; 403 a un turista; 422 si el id no es un entero de 1 a 2147483647.

## Bloque 9. El panel de paquetes y las métricas

**Origen:** `(backlog BE-75)`; ADR-0043. Todo es nuevo; nada de lo que el cliente ya usa cambia.

- **Una sola ruta, para un admin:** `GET /reservas/por-paquete`, con `created_from` y `created_to` opcionales. Sin
  ellos responde el panel de paquetes (HU-10); con ellos, las métricas de ese período (HU-08). **Un mes se pide con su
  primer y su último día.**
- **La respuesta,** con dos paquetes inventados:

```json
{
  "active_packages": 1,
  "totals": {"pending": 1, "confirmed": 4, "cancelled": 0, "expired": 7,
             "initiated": 12, "confirmed_amount": "340000.00", "conversion_rate": 0.3333},
  "packages": [
    {"id": 1, "name": "Cabalgata Por La Ribera", "base_price": "85000.00", "party_size": 4,
     "is_available": true, "deleted_at": null,
     "reservations": {"pending": 1, "confirmed": 4, "cancelled": 0, "expired": 7,
                      "initiated": 12, "confirmed_amount": "340000.00", "conversion_rate": 0.3333}},
    {"id": 2, "name": "Taller De Metalmecánica", "base_price": "60000.00", "party_size": 6,
     "is_available": false, "deleted_at": "2026-12-20T15:00:00Z",
     "reservations": {"pending": 0, "confirmed": 0, "cancelled": 0, "expired": 0,
                      "initiated": 0, "confirmed_amount": "0.00", "conversion_rate": null}}
  ]
}
```

- **Vienen todos los paquetes,** activos, inactivos y en la papelera, por `id` ascendente y sin páginas. El paquete 2
  del ejemplo está en ceros porque no tiene reservas, no por estar en la papelera: uno borrado conserva sus números.
- **`conversion_rate` llega calculada y no se vuelve a calcular,** ni se promedian las de las filas: la de la plataforma
  es la de `totals`. Va de 0 a 1. Para mostrarla en porcentaje se multiplica por 100 y se formatea, porque 0,0313 por
  100 puede dar 3,1300000000000003.
- **`conversion_rate` en `null` se muestra como "sin reservas",** no como 0 %.
- **La papelera:** `deleted_at` con una fecha dice desde cuándo está ahí; en `null`, no está. Un paquete en la papelera
  trae también `is_available` en `false`: se mira primero `deleted_at`.
- **"Canceladas o liberadas"** es `cancelled` más `expired`, sumadas por el cliente.
- **`confirmed_amount` puede no ser el precio por las confirmadas:** cada reserva guardó el precio de su día. El
  nombre, el precio, el estado y `active_packages` son los de hoy, también con un período.
- **Lo que no dice:** cuánto dinero entró en un mes. Una reserva cuenta en el mes en que se creó, se pague cuando se
  pague.
- **Códigos:** 401 sin sesión; 403 a un turista; 422 si el período está invertido o una fecha no lo es.
- **`GET /reservas/por-estado`** sigue igual: las cuatro cuentas de toda la plataforma, con el mismo período.

## Bloque 10. El cliente avisa de cada vista de un paquete, y el panel la muestra

**Origen:** `(backlog BE-96)`; ADR-0044. Todo es nuevo; nada de lo que el cliente ya usa cambia. **Mientras el cliente no avise, no se cuenta nada.**

- **El aviso:** `POST /servicios/{service_id}/vistas`, sin cuerpo y sin sesión. **Códigos:** 204, contada, sin contenido que leer; 404 si el paquete no existe o está en la papelera; 409 si está inactivo; 422 si el id no es un entero de 1 a 2147483647.
- **Cuándo se envía:** una vez por cada apertura de la pantalla de un paquete, y no cada vez que la pantalla se redibuja. Si la misma persona sale y vuelve a entrar, es otra apertura y otro aviso.
- **Cuándo no se envía:** con la sesión de un admin o de un superadmin. El backend no lo comprueba: si el aviso llega, cuenta.
- **No se espera su respuesta para mostrar el paquete, y un fallo suyo no se le muestra a nadie.** Tampoco se reintenta: un reintento puede contar dos veces la misma apertura.
- **Dónde se lee la cuenta:** en `GET /reservas/por-paquete` (bloque 9), solo para un admin o un superadmin. Cada paquete gana `views`, un entero, 0 si no tiene; y la respuesta, `total_views`, ya sumado, junto a `active_packages`. Van fuera de `reservations` y de `totals`.
- **El período es el que ya se envía:** `created_from` y `created_to` cortan también las vistas, por el día de cada una. Sin ellos, todas. No hay parámetros nuevos.
- **Un paquete inactivo o en la papelera conserva sus vistas** en su fila.
- **Cómo se rotula:** "vistas" o "visualizaciones", nunca "visitantes" ni "personas": cuenta aperturas. Un paquete con reservas y 0 vistas no es un error: las vistas empiezan a contar el día en que esto se despliega.
- **Lo que el número no es:** cualquiera puede inflarlo llamando a la ruta muchas veces. Sirve para comparar paquetes, no como prueba de nada.

---

## Bloque 11. El turista vuelve de Wompi a su reserva, y ve los pagos que no se aprobaron

**Origen:** `(backlog BE-105)`; ADR-0046. Lo pidió la sesión del cliente (A1 y A2 de su archivo). En `develop` desde el 30 dic (PR #137).
Todo es nuevo; nada de lo que el cliente ya usa cambia.

- **La vuelta:** `<cliente>/#/mis-reservas/<id de la reserva>?id=<id de la transacción>&env=test`. El número es la reserva; `id`, la transacción de Wompi. Los
  dos llegan dentro de la ruta, detrás del `#`, y no en la consulta de la página. `env` no se usa: en producción puede ser otro, o no venir.
- **Vuelve también tras un rechazo,** con el id de esa transacción. **No vuelve solo:** Wompi muestra el botón "Volver al comercio", y quien cierra la pestaña no
  vuelve.
- **Qué se pide al volver:** `GET /reservas/mias/{reservation_id}`, y se busca ese `id` en las dos listas: en `payments`, aprobado; en `unapproved_payments`, no se
  aprobó. **Si no está en ninguna,** el aviso no ha llegado: se sigue diciendo "estamos confirmando tu pago" y se vuelve a preguntar.
- **`unapproved_payments`:** una lista de `{gateway_transaction_id, status}`, por orden, con `status` `declined`, `voided` o `error`. Llega siempre, vacía si no hay
  ninguno. Un pago que espera su resultado no sale en ninguna de las dos listas. `payments` no cambia: solo los aprobados.
- **Volver no es haber pagado:** sigue valiendo lo del bloque 3.
- **La ruta se conserva mientras se pide iniciar sesión:** quien paga desde Android vuelve al navegador, quizá sin sesión `(backlog BE-106)`. Un 404 es una
  reserva de otra cuenta, o que no existe.
- **`develop` recibe esto sin esperar a que el cliente tenga la ruta** (David, 30 dic); `staging`, no: su cliente tiene que tenerla antes.
- **En local no hay vuelta:** Wompi no admite volver a `localhost`. El backend la apaga con `PAYMENT_RETURN_ENABLED=false`, y la página de Wompi termina en su
  resumen, como antes.
- **La política de datos pasa a `borrador-2`** (bloque 1): su punto 6 dice que a la pasarela va también el número de la reserva. Si la versión se lee de su ruta, no
  hay nada que hacer.
- **Comprobado** en una ronda de David contra Wompi, con un pago rechazado `(docs/deuda/BE-105/)`. Sin ver todavía: el id de la vuelta dentro de la lista, que
  pide un rechazo de punta a punta en `develop`.

---

## Bloque 12. El turista cancela su reserva, y ASOPRADO marca la devolución

**Origen:** `(backlog BE-72)`; ADR-0047. Lo pidió la sesión del cliente (A3 y A6 de su archivo). En `develop` desde el 31 dic (PR #138).
Todo es nuevo; nada de lo que el cliente ya usa cambia.

**El turista**

- **Dónde lee si puede cancelar y cuánto se le devuelve:** en `GET /reservas/mias/{reservation_id}`, que gana cuatro claves:
  - `can_cancel`: si hoy se puede cancelar. Con ella se pinta el botón "Cancelar". No está en la lista, solo en el detalle.
  - `refund_if_cancelled`: cuánto se le devolvería si cancela ahora (`"40000.00"`, `"0.00"`), o `null` si no se puede cancelar. **Se muestra antes de confirmar, también cuando es cero.**
  - `refund_amount`: cuánto se le debe por haber cancelado; `null` si nada.
  - `refunded_at`: cuándo quedó hecha la devolución, en UTC; `null` mientras no.
- **El cliente no calcula ni el 80 % ni las 36 horas:** muestra lo que llega.
- **Cancelar:** `PATCH /reservas/{reservation_id}/cancelar`, con `{"expected_refund": "40000.00"}`, el mismo valor que mostró. Responde 200 con `id`, `status` y `refund_amount`, que aquí es `"0.00"` si no se
  le debe nada.
- **409:** ya no se puede cancelar, o el valor cambió desde que lo leyó (pasó el límite, o entró un pago). No se canceló nada. El `detail` se puede mostrar. **Ante cualquier 409 se vuelve a pedir el
  detalle** y se muestra el dato nuevo.
- **404:** no existe o no es suya. **403** a un admin. **422** con `raw_field` `expected_refund`: falta, o no es un valor con dos decimales como mucho.
- **Hasta cuándo:** las 23:59 de Colombia del día anterior al de la reserva. Una para hoy ya no se puede cancelar.
- **Si canceló sin pagar,** puede reservar otra enseguida.
- **El dinero lo devuelve ASOPRADO, por fuera de la aplicación.** El texto de la pantalla no dice que vuelve por la pasarela, ni promete un plazo.
- **Una reserva cancelada no se lleva a pagar.** Si una página de Wompi quedó abierta y se paga, ese pago sale en `payments` con `refund_due` en `true`: se le debe entero.

**El admin**

- **Encontrar lo que se debe:** `GET /reservas/?status=refund_pending`. Se combina con los demás filtros, y pagina igual.
- **Cada fila de `GET /reservas/`, y el detalle del admin,** ganan `refund_amount`, `refunded_at` y `refund_receipt`; `null` si no hay devolución.
- **Marcarla como hecha:** `PATCH /reservas/{reservation_id}/devolucion`, con `{"refund_receipt": "Nequi M-48213"}`, de 1 a 100 caracteres. Responde 200 con `id`, `refund_amount`, `refunded_at` y
  `refund_receipt`.
- **No se puede desmarcar ni corregir:** la pantalla pide confirmación antes. Si se equivoca, lo arregla el equipo de desarrollo.
- **409:** no se le debe nada, o ya estaba marcada; se vuelve a leer. **404:** no existe. **422** con `raw_field` `refund_receipt`: falta, está en blanco o es muy largo.
- **El turista no ve el comprobante.** Si pregunta, se lo dice ASOPRADO.

**Borrar la cuenta**

- **No cancela las reservas:** siguen ocupando su fecha, y desde una cuenta borrada ya no se pueden cancelar. El aviso de borrar la cuenta pide cancelarlas primero (David, 30 dic). **El backend no lo exige.**
- **Qué mira ese aviso:** `GET /reservas/mias` sin `group`, que da las activas de hoy en adelante. No se mira el estado: una pagada sigue `confirmed` después de su día, y esa cuenta no se podría borrar nunca.
- **Una para hoy sale en esa lista y ya no se puede cancelar:** el aviso no puede pedir que la cancele. `can_cancel`, en su detalle, lo dice.
- **Quien cancela una pagada y borra su cuenta ya no puede ver cuándo se le devolvió.** Conviene decírselo antes. Un admin la sigue viendo entre las pendientes.

**Los textos legales:** los términos pasan a `borrador-2` y la política de datos a `borrador-3`. Si cada versión se lee de su ruta (bloque 1), no hay nada que hacer. **Desde `(backlog BE-112)`, los términos son `borrador-3`:** la regla 3 dice que, si ASOPRADO no puede prestar un servicio pagado, devuelve el 100 % por fuera de la aplicación. **La pantalla no le pide al turista que cancele en ese caso:** su cancelación anota el 80 % o nada, y no el 100 %.

**Comprobado** en una ronda de David contra PostgreSQL, con dos cancelaciones, una cancelación y un pago, y dos admins a la vez `(docs/deuda/BE-72/)`. No comprobado: el cliente contra esto.

---

## Bloque 13. Recuperar la contraseña, y quién cambia el correo de una cuenta

**Origen:** `(backlog BE-110)` y `(backlog BE-108)`; ADR-0048. Lo pidió la sesión del cliente (A7 y A8 de su archivo). En `develop` desde el 31 dic (PR #139).
**Cambia dos cosas que el cliente ya usa:** el día del despliegue se cierran todas las sesiones, una vez; y un turista o un admin que envíe otro correo para su propia cuenta recibe 403.

**Pedir el enlace**

- `POST /usuarios/recuperar-contrasena`, sin sesión, con `{"email": "…"}`. Responde **siempre** 200 con `{"success": true, "message": "…"}`, el mismo exista o no la cuenta: se muestra `message`, y la pantalla no dice si el correo está registrado.
  422 con `raw_field` `email` si no es un correo.
- **Entre dos enlaces pasan 60 segundos.** Si se pide antes, la respuesta es la misma y no sale otro.
- **Vale para cualquier rol,** y también para una cuenta inactiva, que cambia su contraseña y sigue inactiva.

**Poner la contraseña nueva**

- **El enlace abre `/restablecer-contrasena?token=…`** detrás de `FRONTEND_URL`, que en `develop` termina en `/#`. Dura 15 minutos y sirve una vez. Usar uno apaga los demás que estuvieran pendientes.
- `POST /usuarios/restablecer-contrasena`, sin sesión, con `{"token": "…", "new_password": "…"}`. **200** con `success` y `message`: no devuelve un token, así que se lleva a iniciar sesión.
- **400:** el enlace venció, ya se usó o es falso; no se distinguen. El `detail` se puede mostrar, y se ofrece pedir otro. **Nunca 401,** ni con la cabecera de una sesión vencida: las dos rutas no la leen.
- **422** con `raw_field` `new_password`: no cumple las reglas del registro, o pasa de 72 bytes (una tilde o una eñe ocupan dos). El enlace sigue sirviendo. Con `raw_field` `token`: falta o está vacío.
- **Los espacios cuentan:** la contraseña se guarda tal como llega. El cliente no la recorta, ni aquí ni al iniciar sesión.
- **Se cierran todas las sesiones de esa cuenta,** en todos sus aparatos: la petición siguiente de cada una es 401. A su correo le llega un aviso.
- **Esa página recibe un token en su dirección:** necesita la etiqueta `no-referrer` `(backlog FE-17)`.

**El correo de una cuenta**

- **`PATCH /usuarios/{cedula}`, sobre la cuenta propia:** un turista o un admin que envía otro correo recibe 403, y no se guarda ningún campo de esa petición. El `detail` dice a quién pedírselo. Enviar el que ya tiene no es un error. Un superadmin sí cambia el suyo.
- **Cuando un admin cambia el de un turista,** la respuesta es 200 con `is_active` en `false`: la cuenta no entra hasta que abra el enlace que llega al correo nuevo, y su sesión se cierra. Conviene avisárselo al admin antes de guardar.
- **El enlace es el de verificación de siempre.** Si vence, se pide otro con `POST /usuarios/reenviar-verificacion`, escribiendo el correo **nuevo**. Si el correo no llega, el admin puede activar la cuenta a mano, como hoy.
- **Con `is_active` en la misma petición:** `false` sobre una cuenta activa la desactiva y no sale enlace; `true` no la activa: la activa el enlace.

**La auditoría:** una contraseña cambiada es un `UPDATE` de `User` con `changes` `{"password_changed": {"old": false, "new": true}}`, y la propia cuenta en `performed_by`. No es una columna, y nunca lleva la contraseña.

**La política de datos pasa a `borrador-4`:** ya no dice que el turista corrige su correo en la aplicación. Si la versión se lee de su ruta (bloque 1), no hay nada que hacer.

**La página del cliente está publicada en `develop`,** según su sesión (2 ene). A `staging` van juntos cliente y backend.

**Comprobado** en una ronda de David contra PostgreSQL y con los tres correos en un Gmail; el aviso de contraseña cambiada cayó en spam `(docs/deuda/BE-110/)`. No comprobado: el cliente contra esto.

---

## Lo que el backend todavía no tiene

Para no diseñar pantallas contra ello.

- **Cambiar la contraseña con la sesión abierta** `(backlog BE-52)`. Quien la olvidó puede poner otra: bloque 13.
- **Que ASOPRADO cancele una reserva,** y que se diga por qué se canceló: no entra en esta entrega, por decisión de David del 2 ene `(backlog BE-71)`. La del turista está en el bloque 12.
- **Devolver dinero desde la aplicación:** lo hace ASOPRADO por fuera. La aplicación anota y muestra el 80 % de una cancelada (bloque 12). Un pago que llegó tarde (`refund_due` en
  `true`) solo se muestra: nada permite marcarlo como devuelto `(backlog BE-71)`.
- **Que borrar la cuenta cancele sus reservas:** no se hará `(backlog BE-85)`. Lo pide el aviso del cliente (bloque 12).
- **Un límite de peticiones** `(backlog BE-100)` y **los visitantes distintos de un paquete** `(backlog BE-101)`: el bloque 10 cuenta aperturas, sin freno.
- **Simular el resultado de un pago** donde la pasarela es la falsa: ahí `checkout_url` no abre ninguna página
  `(backlog BE-88)`.
- **Los textos definitivos** de los términos y de la política: los dos son borradores `(backlog BE-93)`. Cuando
  cambien, cambia su `version`, y el cliente no tiene que hacer nada si la lee de la ruta.

## Lo que el backend necesita saber del cliente

Para que la sesión del cliente lo anote en su archivo; el backend no lo puede leer en su código.

1. **A qué ruta del cliente vuelve el turista después de pagar en Wompi:** respondida el 30 dic, `/#/mis-reservas/<id de la reserva>` (bloque 11).
2. **Si el cliente tiene las pantallas para que un turista corrija sus datos y borre su cuenta** (bloque 1).
3. **Qué bloques de este archivo usa ya el cliente y cuáles no:** es el acuse de recibo, una línea por bloque.
4. **Para recuperar la contraseña `(backlog BE-110)`:** siete preguntas, respondidas por la sesión del cliente el 31 dic, leídas en su código (`8f0371d`). El contrato está en el bloque 13; lo que quedó acordado:
   - La página que abre el enlace es `/restablecer-contrasena?token=…`. Publicada en `develop`, según la sesión del cliente (2 ene).
   - Un enlace vencido, usado o falso responderá 400, nunca 401.
   - Cerrar todas las sesiones al cambiar la contraseña no pide nada: ante un 401, el cliente ya borra el token y lleva a la portada.
   - Enviar el mismo correo en `PATCH /usuarios/{cedula}` no será un error; otro será 403 para un turista y para un admin sobre su propia cuenta.
   - Pedir otro enlace de verificación ya existe en dos pantallas. Conviene que digan que se escribe el correo nuevo.
   - Pendiente del cliente: la etiqueta `no-referrer` `(backlog FE-17)`, y avisar al admin, antes de guardar otro correo de un turista, de que la cuenta queda inactiva.

## Lo que este archivo no cubre

- **Lo anterior a las reservas** (el inicio de sesión, el perfil, la verificación del correo y su reenvío, las imágenes
  de un paquete): el cliente ya lo usaba, y nadie lo revisó para este archivo.
- **El modo y las franjas de un paquete** `(backlog BE-73)`: su plan no trae un texto para el cliente; aquí va solo la
  línea del bloque 5.
