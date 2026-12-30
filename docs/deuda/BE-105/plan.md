# PLAN — BE-105: Traer al turista de vuelta de Wompi y mostrarle los pagos que no se aprobaron

> Fuente: `docs/deuda/BE-105/verificacion.md` (confirmada; **rige su adenda del 30 dic**, secciones A a G).
> Base: `86ba71e`, rama `item/be-105` (en `app/` y `tests/`, el código de `4a19778`, la línea base).
> **Estado: propuesto; sin aprobar. Enmendado con E1** (David, 30 dic, 11:01; al final): vuelve al planificador; donde el plan y E1 difieran, rige E1. `{fecha}` es el día en que David lo apruebe.
> Calibre chico (adenda, F): el plan sale de leer el código; no se corrió la suite ni nada de lo que propone.

## Donde la adenda y el código no coinciden

Tres puntos. Las demás consecuencias de C se sostienen al leer el código.

1. **C11 se queda corta: el ADR supera más frases que las tres que nombra.** De ADR-0042, también el punto 1 ("los pagos en `payments`") y el punto 5
   ("De cada pago se dan las dos referencias […] y su fecha"): los de la lista nueva llevan solo el id de la pasarela y el estado (C8). De ADR-0035,
   también la consecuencia "Usar Wompi en un entorno es poner cuatro variables": ahora pide además una `FRONTEND_URL` bien puesta. Y de la segunda
   frase del punto 3 de ADR-0042 sigue en pie que el intento sin resultado no se ve (C7). ADR-0046 lo dice así. Sigue siendo uno solo.
2. **F espera una fase con "el interruptor y quién construye el adaptador": serían seis archivos,** y el límite es cinco. Un campo de `Settings`
   arrastra `.env.example`, `conftest.py` y `tests/test_config.py` en el mismo commit, porque dos tests lo exigen. Quien construye el adaptador
   pasa a la fase del adaptador. Siguen siendo cuatro fases.
3. **C10 da por hecho que el id de la vuelta es el que se guarda, y D no lo midió:** esa prueba no tuvo reserva ni base de datos. Se guarda el
   `transaction.id` del aviso, y el de la vuelta coincidió con la transacción según Wompi: es una deducción firme, sin ver. Se ve en `develop`, después
   del merge ("Verificación final").

## Resumen para aprobación

Al terminar en Wompi, el turista podrá volver a sus reservas: la dirección de pago lleva `redirect-url`, que es `FRONTEND_URL` más `/mis-reservas`.
Un interruptor, `PAYMENT_RETURN_ENABLED`, encendido por defecto, la quita en local, porque Wompi responde 403 a una vuelta a `localhost`. Y
`GET /reservas/mias/{reservation_id}` gana una lista, `unapproved_payments`, con el id y el estado de cada pago que no se aprobó; `payments` no cambia.
Cuatro fases, 18 archivos, sin migración, y ningún contrato se rompe. **Una parada tuya: después de la fase C,** la última de código.
**Riesgo principal:** una `FRONTEND_URL` mal puesta en un entorno. Con otro valor, el turista vuelve a una página que no existe, y nada avisa.
**No se toca:** la firma, el webhook, qué pago cuenta, el puerto de pagos, el adaptador falso, el detalle del admin ni la foto de lectura.

**Lo que decides o confirmas al aprobar:**

1. **C4, propuesta de la sesión: con Wompi, el interruptor encendido y `FRONTEND_URL` en `localhost` o `127.0.0.1`, la aplicación no arranca, y el error
   nombra las dos variables.** Si la quitas, arranca, y a quien olvide apagarlo Wompi le responde un 403 que no dice por qué; en una Web App sin
   `FRONTEND_URL` no se abriría ninguna página de pago. Saldrían del plan el validador y sus casos (fase A), el punto 8 del ADR y su frase en los README.
2. **`develop` cobra con Wompi desde el 21 dic: con C4, si su `FRONTEND_URL` falta o es `localhost`, deja de arrancar al recibir este código.** Se mira
   antes del merge, junto con si termina en `/#` (sigue sin respuesta).
3. **Los nombres:** `PAYMENT_RETURN_ENABLED` y `unapproved_payments`.
4. **El texto de ADR-0046** (abajo), con las frases de más del punto 1 de arriba, y las consecuencias C1 a C12.

## Objetivo y decisiones bloqueadas

Que el turista vuelva de Wompi al cliente, y que el cliente pueda saber que la transacción con la que volvió no se aprobó.

1. La vuelta es `FRONTEND_URL` sin su `/` final más `/mis-reservas`; el `/#` lo trae la variable y el código no lo añade (C1).
2. Sale de la configuración, nunca de la petición: el puerto no cambia, y la misma petición da la misma dirección (A5, C5).
3. Interruptor encendido por defecto; apagado, la dirección es exactamente la de hoy, con sus seis parámetros (B1, C6).
4. Lista aparte: `payments` no cambia (B2). "No se aprobó" son `declined`, `voided` y `error`; el intento `pending` no sale en ninguna (C7).
5. Dos campos por elemento, por `id`; la lista llega siempre y no tiene valor por defecto en el DTO (C8).
6. La misma vuelta para todos, también para Android (B3). Volver no es haber pagado (A4).
7. Aditivo: ningún commit lleva `!` (C9).

## Análisis del redactor

- **Orden.** A da el dato y nadie lo usa todavía; B lo envía y necesita A; C no depende de ninguna; D describe lo que queda. La parada va tras C porque
  la ronda mira las dos mitades. Los docstrings pueden citar ADR-0046, que se escribe en D: va en el mismo PR.
- **Dónde se arma la vuelta:** en una propiedad de `Settings`, `payment_return_url`, como `mail_sender`. El adaptador la recibe al construirse, opcional.
- **`conftest.py` lleva el interruptor apagado,** porque su `FRONTEND_URL` es `localhost`. Encendido, C4 haría caer los dos casos de
  `test_wompi_starts_with_the_three_keys_of_one_environment`. El valor por defecto lo fija `OPTIONAL_DEFAULTS`.
- **`gateway_transaction_id` admite nulo en el DTO nuevo,** como en `payments`: la columna lo admite, y una fila así no debe dar 500 (A9). En la
  práctica no llega nulo: solo el aviso escribe un resultado, y siempre trae el id.
- **Tests que congelan algo.** `test_the_page_carries_the_attempt_signed` fija los seis parámetros y no cambia: es la prueba de C6. En el detalle cambian
  las claves exactas (`OWN_KEYS`, de la que hoy sale `ADMIN_KEYS`: hay que separarlas) y dos tests ganan la lista nueva. Ninguna aserción se debilita.
- **C4 no es un cambio de contrato** (ADR-0025, punto 1: rutas, códigos, cuerpos y comandos), pero sí de arranque: el commit de A lo dice.
- **La política de datos no cambia de versión:** su párrafo 6 dice que a la pasarela no va ningún dato personal, y la vuelta no lleva ninguno.

## Regla de alcance

**Sí:** lo que nombran las cuatro fases. **No:** Android, el aprobado que después se anula, validar la forma de `FRONTEND_URL` más allá de C4, su valor
por defecto en `Settings`, el enlace del correo, y `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md`, `docs/para-el-cliente.md` y
`docs/ERS.md`.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

### Fase A — El interruptor y la dirección de vuelta (la más pequeña)
- **Parada de David: no**
- **Archivos (4):** `app/core/config.py`, `.env.example`, `conftest.py`, `tests/test_config.py`
- **Cambios exactos:**
  - `Settings.payment_return_enabled: bool = True`, y la propiedad `payment_return_url -> str | None`: `None` con el interruptor apagado; si no,
    `frontend_url` sin su `/` final más `/mis-reservas`. El valor por defecto de `frontend_url` no cambia.
  - (C4) Un validador `after`, detrás del de las llaves: con `wompi`, el interruptor encendido y `localhost` o `127.0.0.1` como host de `frontend_url`,
    `ValueError` que nombra `PAYMENT_RETURN_ENABLED` y `FRONTEND_URL`, y ningún valor.
  - `.env.example`: `FRONTEND_URL=http://localhost:3000/#`, con un comentario que diga para qué se usa (los enlaces del correo y la vuelta de Wompi) y
    cuándo lleva `/#`; y `PAYMENT_RETURN_ENABLED=false` en la sección de pagos, con su porqué.
  - `conftest.py`: `"PAYMENT_RETURN_ENABLED": "false"`.
- **Tests (RED primero):**
  - La vuelta con `FRONTEND_URL` terminada en `/#` y en `/#/` (la misma, con un solo `/#`) y sin `#`; y `None` con el interruptor apagado.
  - El valor por defecto, en `OPTIONAL_DEFAULTS`; un valor que no es booleano no arranca, y el error nombra el campo.
  - (C4) No arranca con cada uno de los dos hosts, también con `/#`: un solo error, con las dos variables y sin el valor. Sí arranca con `localhost` y
    `fake`, con `localhost` y el interruptor apagado, y con `wompi` y un host público.
- **Criterio de aceptación:** los casos nuevos fallaron antes y pasan después; ningún test que ya existía cambia, salvo `OPTIONAL_DEFAULTS`.
- **Fuera de alcance de esta fase:** quién usa la dirección (B).
- **Commit:** `feat(payments): set where the tourist returns to after paying`
  ```text
  Wompi leaves the tourist on its own page after a payment, because the
  app never tells it where to return (BE-105, ADR-0046). The address is
  FRONTEND_URL plus the client's reservations page.

  - config: PAYMENT_RETURN_ENABLED, on by default. Wompi answers 403 to a
    return to localhost, so a local client turns it off.
  - config: with Wompi, the return on and FRONTEND_URL on localhost the
    app does not start, instead of leaving every payment page closed.
  - .env.example: FRONTEND_URL ends in /#, as the client's routes need.

  Nothing sends the address yet.
  ```

### Fase B — La dirección de pago lleva la vuelta
- **Parada de David: no**
- **Archivos (4):** `app/adapters/wompi_payment_gateway.py`, `app/api/dependencies.py`, `tests/test_wompi_payment_gateway.py`,
  `tests/test_wompi_routes.py`
- **Cambios exactos:**
  - `WompiPaymentGateway` recibe `return_url: str | None = None`. Con ella, `start_payment` añade `redirect-url` al final de los datos, sin firmarla; sin
    ella, nada cambia. `urlencode` codifica la `#`.
  - `get_payment_gateway` le da `settings.payment_return_url`.
  - Los docstrings: qué es la vuelta, y que volver no es haber pagado.
- **Tests (RED primero):**
  - Con vuelta: el parámetro decodificado es `https://front.example/#/mis-reservas`, con su `#`; los otros seis, y la firma, son los de sin vuelta;
    la misma petición da la misma dirección; y la dirección no lleva ningún secreto.
  - `get_payment_gateway`: con el interruptor encendido, el adaptador tiene la vuelta de los settings; apagado, `None`.
  - Por la ruta: `POST /reservas/{reservation_id}/pagos` da la dirección con la vuelta (201), y otra vez la misma (200).
- **Criterio de aceptación:** `test_the_page_carries_the_attempt_signed` pasa sin cambios; el puerto y el adaptador falso no cambian.
- **Fuera de alcance de esta fase:** que la dirección dependa de quién paga (Android).
- **Commit:** `feat(payments): bring the tourist back from Wompi's page`
  ```text
  The payment page carries redirect-url, the address the settings give
  (BE-105, ADR-0046). It comes from the configuration and not from the
  request, so an open attempt still gives the same page, and nobody can
  send a tourist somewhere else.

  It is not signed: Wompi's signature does not cover it. With the return
  off, the page is exactly the one of before. Coming back is not having
  paid: the signed notice still decides.
  ```

### Fase C — El turista ve los pagos que no se aprobaron
- **Parada de David: sí** (la ronda, abajo)
- **Archivos (5):** `app/services/reservation_detail_service.py`, `app/schemas/reservation_detail.py`, `app/api/routers/reservation.py`,
  `tests/test_reservation_detail_service.py`, `tests/test_reservation_detail.py`
- **Cambios exactos:**
  - `OwnReservationDetail` gana `unapproved_payments`: de las filas que ya se leen, las `declined`, `voided` y `error`, por `id`. Sin otra consulta.
  - DTO nuevo de salida, `UnapprovedPaymentResponse` (sobre `BaseModel`): `gateway_transaction_id` (`str | None`) y `status`.
    `OwnReservationDetailResponse` gana la lista, sin valor por defecto; el router la arma.
  - Los docstrings de los tres, que hoy dicen que el turista solo ve los aprobados.
- **Tests (RED primero):**
  - Un rechazo y una aprobación de la misma referencia: cada uno en su lista. `declined`, `voided` y `error` salen; `pending`, en ninguna.
  - Dos rechazos salen por `id`. Sin pagos, las dos listas llegan vacías.
  - Por la ruta: las claves exactas de la respuesta y de cada elemento, con el id y el estado que trajo el aviso; el contrato exige la lista.
  - Una reserva ajena sigue en 404, con el mismo cuerpo. El detalle del admin no lleva la clave nueva y tiene las mismas de antes.
- **Criterio de aceptación:** `payments` responde lo de antes en todos los casos; compuerta en 0; y la ronda de David sale como está escrita.
- **Fuera de alcance de esta fase:** el motivo del rechazo, el medio de pago, `GET /reservas/mias` y el detalle del admin.
- **Commit:** `feat(reservations): show a tourist the payments not approved`
  ```text
  The tourist's detail gave only the approved payments, so a client could
  not tell a refused payment from one still being confirmed (BE-105,
  ADR-0046).

  unapproved_payments lists the gateway's transaction id and the status of
  each declined, voided or failed one. It is a list apart: in payments,
  refund_due false means "this one confirmed the reservation", and a
  refusal has it false too. Additive: payments and the admin's detail do
  not change.
  ```

### Fase D — ADR-0046 y los README
- **Parada de David: no**
- **Archivos (5):** `docs/adr/0046-el-turista-vuelve-de-wompi-a-sus-reservas-y-ve-los-pagos-que-no-se-aprobaron.md` (nuevo), la línea "Estado" de
  `docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md` y de
  `docs/adr/0042-el-detalle-de-una-reserva-lleva-sus-pagos-y-las-consultas-ganan-filtros.md`, `README.md` y `README.es.md`
- **Cambios exactos:**
  - ADR-0046, con el texto literal de abajo y `{fecha}` puesta.
  - ADR-0035, en "Estado", antes de "El resto sigue vigente." (que pasa al final): "**Y por ADR-0046** ({fecha}): la dirección de pago puede llevar
    `redirect-url`, y el turista puede volver al cliente."
  - ADR-0042, al final de "Estado": ". **Superado parcialmente por ADR-0046** ({fecha}): el turista ve además, en una lista aparte, el id y el estado de
    los pagos que no se aprobaron. El resto sigue vigente."
  - Los dos README, lo mismo en su idioma. En la sección de usar Wompi en un entorno: `FRONTEND_URL` es la base del cliente tal como la abre el
    navegador, con `/#` si sus rutas lo llevan, porque la vuelta es ella más `/mis-reservas`; qué hace `PAYMENT_RETURN_ENABLED`, que en un entorno
    desplegado no se configura; y (C4) cuándo no arranca. Junto a `checkout_url`: Wompi ofrece volver con el `id` de la transacción, y volver no es
    haber pagado. En la línea de `mias/{reservation_id}`: `unapproved_payments` y sus dos campos.
- **Tests (RED primero):** no aplica: solo documentos.
- **Criterio de aceptación:** el ADR es, letra por letra, el de este plan; fuera de "Estado", ADR-0035 y ADR-0042 no cambian; compuerta en 0.
- **Fuera de alcance de esta fase:** los documentos de la sesión Mentor (Residuales, 3).
- **Commit:** `docs(adr): add ADR-0046, the way back from Wompi and refused payments`
  ```text
  It supersedes in part ADR-0035, which left redirect-url out, and
  ADR-0042, which hid from the tourist every payment not approved
  (BE-105). Both READMEs say what FRONTEND_URL has to be in an environment
  that charges with Wompi, and what the tourist's detail answers now.
  ```

## Lo que tiene que mostrar la ronda

Después de la auditoría de C y antes de D. El guion lo escribe la sesión Mentor.

1. **Contra el PostgreSQL local de David, en solo lectura:** el detalle de cada reserva suya con pagos, comparado con `payment_attempts`. Cada fila `approved`
   está en `payments`; cada `declined`, `voided` o `error`, en `unapproved_payments`, con su id y por `id`; ninguna `pending` sale; y nada se escribe.
2. **Contra el ambiente de pruebas de Wompi,** con la dirección que arma el código de la rama y `FRONTEND_URL` en su túnel, terminada en `/#`: la página abre,
   sin 403; se rechaza un pago; y la vuelta cae en `<túnel>/#/mis-reservas?id=<transacción>&env=test`, con el id de esa transacción.

**No muestra** el id de la vuelta dentro de la lista: Wompi avisa solo a `develop`, así que el rechazo no llega a la base local. Tampoco un pago que queda
`PENDING`, otro medio que no sea tarjeta, ni el cliente de verdad.

## Lo que este ítem le pide al cliente

1. Leer el `id` en la ruta, detrás de `mis-reservas` (`/#/mis-reservas?id=…&env=test`), y no en la consulta de la página; y tolerar `env`.
2. Buscarlo en el detalle de la reserva: en `payments` (aprobado) y en `unapproved_payments` (no se aprobó).
3. Si no está en ninguna, seguir en "Estamos confirmando tu pago" y volver a preguntar: el aviso puede llegar después que el turista.
4. No dar nada por pagado por haber vuelto, ni esperar que todos vuelvan: quien cierra la pestaña de Wompi no vuelve.
5. Una pregunta para su sesión: la vuelta trae el id de la transacción y no el de la reserva. El cliente tiene que recordar qué reserva se estaba pagando,
   o mirar el detalle de las suyas.

## Texto de ADR-0046

Literal, con un solo hueco: `{fecha}`. Si David quita C4, salen el punto 8, la consecuencia y la alternativa que lo citan.

```markdown
# ADR-0046 — El turista vuelve de Wompi a sus reservas, y ve los pagos que no se aprobaron en una lista aparte

- **Estado:** aceptado (David, {fecha}, al aprobar el plan de BE-105)
- **Propuesta:** Claude, `plan-redactor` (30 dic 2026), sobre las decisiones de David del 30 dic (B1 a B3 de la adenda de la
  verificación de BE-105) y las consecuencias que leyó de ellas la sesión Mentor (C1 a C12)
- **Ubicación en el repo:**
  `docs/adr/0046-el-turista-vuelve-de-wompi-a-sus-reservas-y-ve-los-pagos-que-no-se-aprobaron.md`
- **Supersede parcialmente:**
  1. ADR-0035: en el punto 2, la lista de lo que lleva la dirección de pago y "No lleva `redirect-url`", con su razón
     (puntos 1 a 4); y dos consecuencias, "Usar Wompi en un entorno es poner cuatro variables" (pide además una
     `FRONTEND_URL` bien puesta) y la última, que el turista se queda en la página de Wompi.
  2. ADR-0042: en el punto 1, que los pagos van en `payments`; en el punto 3, que el turista no ve los rechazados, los
     anulados ni los fallidos; y en el punto 5, que de cada pago se dan las dos referencias y su fecha (puntos 5 a 7).

  Lo demás de los dos sigue vigente: volver no es haber pagado, y el turista no ve el intento que espera resultado.
- **Origen:** backlog BE-105; `docs/deuda/BE-105/verificacion.md`, con su adenda, y `docs/deuda/BE-105/plan.md`. Relación:
  ADR-0009 (un punto que se invierte pide un ADR nuevo), ADR-0013 (la configuración), ADR-0025 (qué rompe un contrato) y
  ADR-0034 (un intento abierto se devuelve con la misma página).

## Contexto

La dirección de pago no decía adónde volver, así que el turista terminaba en el resumen de Wompi. Y el detalle de su
reserva daba solo los pagos aprobados: aunque volviera, el cliente no podía distinguir un pago rechazado de uno cuyo
aviso todavía no ha llegado. El rechazo ya estaba guardado, con el id de su transacción.

## Decisión

1. **La dirección de pago lleva `redirect-url`:** `FRONTEND_URL` sin su `/` final, más `/mis-reservas`. Es la regla del enlace
   del correo. Si las rutas del cliente llevan `/#`, lo trae la variable: el código no lo añade. No va firmada, porque la
   firma de Wompi no la cubre.
2. **Sale de la configuración y nunca de la petición.** El puerto de pagos no cambia; el adaptador de Wompi la recibe al
   construirse y puede no recibir ninguna. Así la misma petición sigue dando la misma dirección, y nadie puede usar la
   página de pago para mandar a un turista a otro sitio.
3. **Un interruptor, `PAYMENT_RETURN_ENABLED`, encendido por defecto** (David: "interruptor local"). Apagado, la dirección es
   exactamente la de antes. Se apaga donde el cliente está en `localhost`, porque Wompi no admite esa vuelta. En un
   entorno desplegado no se configura.
4. **La misma vuelta para todos** (David): también quien paga desde Android vuelve al cliente web.
5. **El turista ve los pagos que no se aprobaron en `unapproved_payments`** (David: "lista aparte"), dentro de
   `GET /reservas/mias/{reservation_id}`. `payments` no cambia: solo los aprobados. En ella, `refund_due` en falso significa
   que ese pago confirmó la reserva, y un rechazo también lo lleva en falso.
6. **"No se aprobó" son `declined`, `voided` y `error`.** El intento `pending` no sale en ninguna lista: no tiene id de
   transacción.
7. **Cada elemento lleva `gateway_transaction_id` y `status`,** y nada más. La lista va por `id` y llega siempre, vacía si no hay
   ninguno.
8. **Con `PAYMENT_GATEWAY=wompi`, el interruptor encendido y `FRONTEND_URL` en `localhost` o `127.0.0.1`, la aplicación no
   arranca,** y el error nombra las dos variables, sin sus valores. Con `fake` no se mira.

## Consecuencias

- **Volver no es haber pagado.** El estado lo da el aviso firmado, que puede llegar después que el turista: mientras el id de
  la vuelta no esté en ninguna de las dos listas, el cliente sigue confirmando y vuelve a preguntar.
- **No todos vuelven.** En la prueba, Wompi mostró un botón y no volvió solo: quien cierra la pestaña no vuelve.
- **Quien paga desde la aplicación de Android vuelve a la web,** no a la aplicación.
- **En local no hay vuelta** con el interruptor apagado. Para verla hace falta una dirección pública, como la de un túnel.
- **`FRONTEND_URL` importa más que antes.** Mal puesta, el turista vuelve a una página que no existe, y nada avisa: el punto 8 solo
  detecta los dos hosts locales, y ninguno si la dirección no lleva `http://` o `https://`.
- **Un entorno con Wompi y sin `FRONTEND_URL` deja de arrancar** (punto 8), porque su valor por defecto es `localhost`.
- **Ningún contrato se rompe** (ADR-0025): la respuesta gana una clave. Sin migración y sin otra consulta. El detalle del admin,
  que ya llevaba todas las filas, no cambia.
- **Un pago aprobado que la pasarela anula después sigue en `payments`:** cada transacción cuenta una vez (ADR-0036).

## Alternativas consideradas

1. **Enviar la vuelta siempre.** No elegida: con el cliente en `localhost`, la página de pago responde 403 y no se puede pagar.
2. **No enviarla en local, deducido de `FRONTEND_URL`.** Era la recomendación de la sesión Mentor. No elegida por David, que
   prefirió un interruptor propio.
3. **Una variable con la dirección completa en cada entorno.** No elegida: David la cambió por el interruptor, que no pide
   configurar nada en Azure.
4. **Que el cliente diga desde dónde paga.** No elegida por ahora: David la reconsidera si hay tiempo el 6 de enero. Pide
   recibirla en la petición y aceptar solo direcciones conocidas.
5. **Todos los pagos en `payments`, con su estado,** como hace Stripe con sus cobros y como hace el detalle del admin. No elegida
   por David: un cliente que no mirara el estado daría por pagada una reserva rechazada.
6. **Arrancar igual y dejar que Wompi rechace la página** (punto 8). No elegida: el 403 no dice la causa, y lo vería el turista.
7. **Dos ADR, uno por punto.** No elegida: el cliente necesita los dos a la vez, y el id de la vuelta solo sirve con la lista.

## Evidencia

- **Medido el 30 dic 2026 por la sesión Mentor,** con un `GET` a la página de pago por caso y llaves inventadas: 200 sin vuelta, con
  la del cliente de `develop`, con `#` y sin él, y con un dominio de túnel; 403 de CloudFront con `localhost` y con `127.0.0.1`.
- **Dos pagos de David ese día, en el ambiente de pruebas,** sobre una misma referencia: uno rechazado
  (`12178768-1798643405-96278`) y uno aprobado (`12178768-1798643506-63575`). Los dos volvieron a
  `…/#/mis-reservas?id=<transacción>&env=test`, cada uno con su id: Wompi respeta el `#` y añade sus datos al final, dentro del
  fragmento. `env` no está en su documentación.
- **Límites de esa prueba:** un pago de cada clase, solo con tarjeta, con una página de prueba en lugar del cliente, sin reserva y sin
  base de datos. Que el id de la vuelta sea el que se guarda se deduce: los dos son el de la transacción de Wompi. No se vio
  un pago que queda `PENDING`.
- **Fuentes,** leídas el 30 dic por la sesión Mentor: la primera, por una herramienta que la resume; las demás, en extractos de un
  buscador. Quien redactó este ADR no las abrió.
  - Wompi, "Widget & Checkout Web" (https://docs.wompi.co/docs/colombia/widget-checkout-web/): `redirect-url` es opcional, y la
    redirección no sirve para validar un pago. No habla de `localhost`, del `#`, de `env` ni de los rechazos.
  - Mercado Pago, notas de versión (https://www.mercadopago.com/developers/en/changelog/): tampoco admite `localhost`.
  - Stripe, "The Charge object" (https://docs.stripe.com/api/charges/object): los cobros fallidos salen en la misma lista.
- **La suite:** `tests/test_config.py`, `tests/test_wompi_payment_gateway.py`, `tests/test_wompi_routes.py`,
  `tests/test_reservation_detail_service.py` y `tests/test_reservation_detail.py`.
```

## Verificación final

```bash
# 1. El parámetro → 1 archivo, app/adapters/wompi_payment_gateway.py (hoy ninguno)
grep -rlF '"redirect-url"' app --include=*.py
# 2. Quién construye el adaptador, y con qué vuelta → 1 línea cada uno, en app/api/dependencies.py (hoy 1 y 0)
grep -rnF "WompiPaymentGateway(" app --include=*.py
grep -rnF "settings.payment_return_url" app --include=*.py
# 3. El ejemplo → FRONTEND_URL=http://localhost:3000/# y PAYMENT_RETURN_ENABLED=false (hoy, solo la primera, sin /#)
grep -nE "^(FRONTEND_URL|PAYMENT_RETURN_ENABLED)=" .env.example
# 4. La lista aparte → 3 archivos: el servicio, el schema y el router (hoy ninguno)
grep -rl "unapproved_payments" app --include=*.py
# 5. Lo que no se toca → sin salida
git diff --name-only 86ba71e -- app/models app/repositories alembic app/services/payment_gateway.py app/services/payment_service.py app/adapters/fake_payment_gateway.py app/api/routers/user.py app/core/email.py app/core/privacy_policy.py pyproject.toml constraints.txt
# 6. Los archivos del ítem fuera de docs/ → 15 (los de A, B y C, y los dos README)
git diff --name-only 86ba71e -- . ':!docs' | wc -l
# 7. Ningún commit rompe el contrato → sin salida
git log --format=%s 86ba71e..HEAD | grep -E "^[a-z]+(\([a-z0-9-]+\))?!:"
# 8. Los ADR → 3 archivos (0035, 0042 y 0046); y, con la fecha puesta, sin salida
grep -l "ADR-0046" docs/adr/*.md
grep -n "{fecha}" docs/adr/0035-*.md docs/adr/0042-*.md docs/adr/0046-*.md
# 9. Los README → los dos, las dos veces
grep -l "PAYMENT_RETURN_ENABLED" README.md README.es.md
grep -l "unapproved_payments" README.md README.es.md
# 10. Compuerta → código 0; más de 1977 tests; cobertura de 99,55 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

**Condición antes del merge (David, en Azure; no cambia el plan):** la `FRONTEND_URL` de la Web App de `develop` es la dirección pública de su cliente y
termina en `/#`. Sin el `/#`, el turista vuelve a una página que no existe. Si falta o es `localhost`, con C4 la aplicación no arranca; sin C4, no
abre ninguna página de pago.

**Después del merge, en `develop`:** un pago rechazado de punta a punta; el id de la vuelta aparece en `unapproved_payments` de esa reserva.

**En la máquina de David,** antes de usar Wompi con el cliente en `localhost`: `PAYMENT_RETURN_ENABLED=false` en su `.env`.

## Residuales

1. **Quien paga desde Android vuelve a la web** (B3). Condición de David: si el 6 de enero hay tiempo, "el cliente dice desde dónde paga". Otra vía, que no
   toca el backend: los App Links de Android, donde un enlace https de un sitio verificado puede abrir la aplicación
   (https://developer.android.com/training/app-links/about; leído por la sesión Mentor, sin probar). Destino: una fila de `docs/backlog.md`.
2. **Un pago aprobado que Wompi anula después sigue `approved`:** el segundo aviso trae el mismo id y se descarta
   (`app/services/payment_service.py:247`). Es de antes de este ítem; leído, no ejecutado. Destino: una fila, junto a `(backlog BE-71)`.
3. **Documentos de la sesión Mentor, al cerrar:** `docs/para-el-cliente.md:110-111`, `:118-119`, `:132-136` y `:285-286`; y `docs/CONTEXT.md:246`, `:253` y
   `:549`, que da para el `.env` local una `FRONTEND_URL` sin `/#`.
4. **`AGENTS.md` §3, por PR de David.** Texto propuesto, para que lo coloque la sesión Mentor:
   - En "Consultas de reservas", en lugar de "El turista ve sus pagos `approved` (`refund_due` dice cuáles se deben); el admin, todos,": "El turista ve sus
     pagos `approved` en `payments` (`refund_due` dice cuáles se deben) y, en `unapproved_payments`, el `gateway_transaction_id` y el `status` de cada
     transacción `declined`, `voided` o `error` (ADR-0046); el intento `pending`, en ninguna. Nunca se mezclan: un rechazo lleva `refund_due` en
     falso, que en `payments` significa que confirmó la reserva. El admin los ve todos,".
   - En "Pagos", al final: "La vuelta de Wompi (ADR-0046) es `Settings.payment_return_url`: `FRONTEND_URL` sin su `/` final más `/mis-reservas`; el `/#` lo
     trae la variable. Sale de la configuración y nunca de la petición; `PAYMENT_RETURN_ENABLED`, encendido por defecto, la quita en local, y con
     `wompi`, encendido y `FRONTEND_URL` en `localhost` o `127.0.0.1`, la aplicación no arranca. Volver no es haber pagado."

## Referencias

Ninguna API nueva: el validador, la propiedad de `Settings` y `urlencode` ya se usan en los mismos archivos. Context7 no conectó en esta sesión; no se
cita nada de memoria. Comprobado con las versiones instaladas, sin tocar el repositorio: python-dotenv 1.2.2 lee `http://localhost:3000/#` entero
(la `#` no abre un comentario), y pydantic 2.12.5 no corre un segundo validador `after` si el primero falla. Las páginas de Wompi, Mercado Pago, Stripe
y Android son las de la adenda (G); este plan no las abrió.

---

## Enmiendas aprobadas

### E1 — La vuelta lleva el número de la reserva, y la aplicación no arranca con una vuelta a `localhost` (David, 30 dic 2026, 10:58 y 11:01; escrita por la sesión Mentor a las 11:02)

**Estado del plan: sigue sin aprobar.** Vuelve al planificador, que rehace lo que E1 cambia. Hasta entonces, donde el plan y E1 difieran, rige E1.

**Decidido por David:**
1. **C4 se queda: "no arrancar"** (10:58). Literal: "ok, voy con no arrancar". La fase A no cambia.
2. **"La reserva en la ruta"** (11:01). Literal: "listo, vamos con tu recomendacion, de acuerdo con la frase de la politica". Responde a la pregunta 5 de "Lo que este
   ítem le pide al cliente". La sesión del cliente contestó, por medio de David (10:58): "no recuerda qué reserva se estaba pagando. Al volver, la
   página se carga de nuevo y solo conserva la sesión. Necesita que la dirección de vuelta lo diga, en la ruta: `<cliente>/#/mis-reservas/<id de la
   reserva>`". La opción que no eligió: "que la recuerde el cliente", que se rompe con quien paga desde Android y vuelve a un navegador que no guardó nada.
3. **La frase de la política de datos** (11:01), que leyó en el mensaje. El punto 6 queda, literal: "6. Los pagos se hacen en la página de la pasarela de
   pagos. La aplicación envía a la pasarela la referencia, el valor y el plazo del pago y el número de su reserva, y ningún dato personal suyo. Lo que usted
   escriba en esa página lo recibe la pasarela." Los otros nueve puntos no cambian.

**Consecuencias que la sesión Mentor lee de eso (David las confirma al aprobar el plan):**
1. **La vuelta es `FRONTEND_URL` sin su `/` final, más `/mis-reservas/`, más el id de la reserva.** Corrige C1 de la adenda y la decisión bloqueada 1.
2. **El puerto cambia** (corrige C5, la decisión bloqueada 2 y "No se toca"): `PaymentRequest` lleva además el id de la reserva, obligatorio, para que nadie
   pueda olvidarlo. Se construye en `app/services/payment_service.py:194` y en cuatro sitios de la suite (`tests/test_fake_payment_gateway.py:62`,
   `tests/test_payment_service.py:107` y `:144`, `tests/test_wompi_payment_gateway.py:27`). El adaptador falso lo recibe y no lo usa. Quién une la base con el
   id, el adaptador o el servicio, es tuyo; la base sigue saliendo de la configuración y nunca de la petición del turista.
3. **La misma petición sigue dando la misma dirección** (A5): un intento es siempre de la misma reserva. Un test lo fija también al devolver un intento abierto.
4. **El id en la dirección no abre nada:** `GET /reservas/mias/{reservation_id}` responde 404 a una reserva ajena. Se declara que Wompi recibe ese número.
5. **De la frase: `CURRENT_PRIVACY_POLICY` pasa a `borrador-2`** (ADR-0040, punto 2), y `tests/test_privacy_policy.py` gana su huella; la línea de `borrador-1`
   no se toca. Huella del texto nuevo, medida por la sesión: `a5a6ebab0dcb600b2219086e68ec66c52c279d8e880da266b24ca4c7925ad4cb` (con la misma cuenta, la de
   hoy da la que está en el archivo). Los dos README llevan `borrador-2` en el cuerpo de ejemplo de `accepted_privacy_policy_version`; el de los términos sigue en
   `borrador-1`. Las cuentas que aceptaron `borrador-1` la conservan, y no se les vuelve a pedir. Un registro que envíe `borrador-1` responde 409, como ya
   decide ADR-0040.
6. **Orden:** la política cambia en una fase anterior a la que envía el número, para que ningún commit lo envíe sin decirlo.
7. **ADR-0046** cambia en sus puntos 1 y 2, gana lo de esta enmienda y su alternativa, y supersede en parte también a ADR-0034 (punto 1, "La petición lleva la
   referencia, el monto y la hora en que termina el plazo"). Nombra a ADR-0040 como relación, no como superado. Si con su línea de "Estado" la fase de
   documentos pasa de cinco archivos, reparte.

**Lo que no cambia:** el interruptor y sus valores, la lista aparte, "la misma para todos", la firma, el webhook, el detalle del admin, sin migración y sin `!`.

**Medido por la sesión** (30 dic, 11:00): un `GET` a la página de pago, con llaves inventadas y la vuelta a `https://<cliente de develop>/#/mis-reservas/31`, responde
200. **Sin medir:** que Wompi añada `?id=…&env=test` detrás del número, como lo añadió detrás de `mis-reservas`. Lo muestra la ronda, en su punto 2.

**Lo que el planificador rehace:** el resumen, las decisiones bloqueadas 1 y 2, el análisis (sobre todo su última viñeta, la de la política de datos), la regla de
alcance, las fases (se esperan seis: el interruptor; el puerto; la política; el adaptador; el detalle, con la parada; y los documentos), la ronda, "Lo que este
ítem le pide al cliente", el texto de ADR-0046, la "Verificación final" con sus números, el texto para `AGENTS.md` y `progress.json`.
