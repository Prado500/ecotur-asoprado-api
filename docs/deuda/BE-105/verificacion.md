# Verificación — BE-105: la vuelta de Wompi y los pagos que no se aprobaron

**Veredicto:** confirmada, en sus dos puntos
**Fuente del ítem:** `docs/backlog.md:160` (§A, fila BE-105; no remite a ningún tag del informe). Contexto: `docs/bitacora/2026-12-30.md:104-133`
**Fecha:** 30 dic 2026

## Qué describe el ítem
1. La dirección de pago de Wompi no lleva `redirect-url`: al terminar, el turista se queda en la página de Wompi.
2. `GET /reservas/mias/{reservation_id}` solo da los pagos `approved`: el cliente no puede saber que la transacción con la que
   volvió el turista se rechazó, y dice "Estamos confirmando tu pago".

## Evidencia en el código
**(1) No hay dirección de vuelta en ninguna capa.**
- `app/adapters/wompi_payment_gateway.py:152-163` — seis parámetros: `public-key`, `currency`, `amount-in-cents`, `reference`,
  `expiration-time` y `signature:integrity`. Ejecutado: salen esos seis y ninguno más.
- `app/adapters/wompi_payment_gateway.py:159-161` — la firma cubre referencia, monto, moneda, hora límite y secreto. Un parámetro más no la cambia.
- `app/adapters/wompi_payment_gateway.py:133-136` y `app/api/dependencies.py:195-199` — el adaptador recibe solo las tres llaves.
- `app/services/payment_gateway.py:17-30` — `PaymentRequest` (el puerto) lleva `reference`, `amount` y `expires_at`: tampoco hay dirección ahí.
- `app/core/config.py:92` — `frontend_url` es el único dato de `Settings` sobre dónde vive el cliente para un enlace. No hay ninguno de la aplicación de Android.
- `app/adapters/fake_payment_gateway.py:87` — el adaptador falso da una página que no existe: con `fake` no hay de dónde volver.

**(2) El dato está guardado; el detalle del turista lo descarta.**
- `app/services/reservation_detail_service.py:82-85` — lee todas las filas de pago y deja `if payment.status is PaymentStatus.approved`.
- `app/schemas/reservation_detail.py:17-36` — `OwnPaymentResponse` no tiene `status`: aunque llegara un rechazo, no se distinguiría.
- `app/api/routers/reservation.py:193-197` — la ruta arma `payments` con esa lista ya filtrada.
- `app/services/payment_service.py:270-281` y `:289-297` — cada transacción terminada guarda `status` y `gateway_transaction_id`, también la rechazada. No hace falta migración.
- `app/schemas/reservation_detail.py:39-56` — el admin ya recibe todas las filas, con su `status`.
- Tests que fijan lo de hoy: `tests/test_reservation_detail_service.py:191-201` y `:238-248`; `tests/test_reservation_detail.py:53` y `:160-166`.

## Contraste de lo que la fila da por leído
| Afirmación de la fila | Resultado |
|---|---|
| Seis parámetros, ninguno `redirect-url` (`:152-163`) | Cierto; leído y ejecutado |
| La firma no cubre un parámetro añadido | Cierto en nuestro código. Que Wompi acepte la dirección: no comprobado |
| El detalle deja solo `approved` (`:84`) | Cierto |
| `refund_due` en falso significa "el que confirmó" | Cierto (`app/schemas/reservation_detail.py:27-28`; `AGENTS.md:149-151`) |
| El correo se arma con `FRONTEND_URL` + `/usuarios/verificar-email` (`app/core/email.py:41`) | Cierto. Antes, el router le quita la `/` final (`app/api/routers/user.py:128` y `:198`) |
| En `staging`, `FRONTEND_URL` termina en `/#` | Coincide con el enlace que recibió David (`docs/bitacora/2026-11-28.md:430-432`). El valor de la variable no se vio |
| `.env.example:46` y el valor por defecto no llevan `/#` | Cierto (`app/core/config.py:92`) |
| "Sin saber" cómo termina en la máquina de David | Hay dos datos viejos que no coinciden: el 2 nov terminaba en `/#` (`docs/deuda/SEC1/verificacion.md:28-29`); el 10 nov el enlace salió como `http://127.0.0.1:3000/…` (`docs/bitacora/2026-11-10.md:177-178`). El de hoy, sin saber. De `develop` no hay ningún dato |
| Invierte ADR-0035 (punto 2) y ADR-0042 (punto 3) | Cierto: `docs/adr/0035-…:41-42` y `docs/adr/0042-…:31-33`. También caduca una consecuencia de ADR-0035 (`:104`). ADR-0009 (punto 3) no deja hacerlo con un addendum |

## Ficheros afectados (mapa completo)
**Código, punto 1**
- `app/adapters/wompi_payment_gateway.py` — el parámetro y el dato que falta en el constructor.
- `app/api/dependencies.py` — le da ese dato al adaptador.
- `app/services/payment_gateway.py`, `app/services/payment_service.py` y `app/adapters/fake_payment_gateway.py` — solo si la dirección viaja en `PaymentRequest`.
- `app/core/config.py`, `.env.example`, `conftest.py` y `tests/test_config.py` — solo si nace una variable. Si se reutiliza `FRONTEND_URL`, caduca el comentario de `.env.example:44` ("base URL of the links sent by email").

**Código, punto 2**
- `app/services/reservation_detail_service.py`, `app/schemas/reservation_detail.py` y `app/api/routers/reservation.py` (también sus docstrings, que dicen "approved").

**Tests**
- `tests/test_wompi_payment_gateway.py`, `tests/test_wompi_routes.py`, `tests/test_reservation_detail.py` y `tests/test_reservation_detail_service.py`.

**Documentos**
- Un ADR nuevo, y la línea "Estado" de ADR-0035 y de ADR-0042.
- `AGENTS.md:149` (lo cambia David por PR).
- `README.md:331` y `:334`; `README.es.md:328` y `:331`; y la sección "Payments: use Wompi in an environment" (`:153` en los dos) si el entorno necesita una variable bien puesta.
- `docs/para-el-cliente.md:110-111`, `:118-119`, `:132-136` y `:285-286`. La última, "Lo que el backend necesita saber del cliente", no la nombra la fila.
- `docs/CONTEXT.md:253` (el detalle da "los pagos aprobados") y, al cierre, `:246` (el cobro con Wompi).

**Sin cambios:** `app/models/payment.py`, `app/repositories/payment_repository.py` y `alembic/`. `list_of_reservation` ya trae todo.

## Rincones no mencionados por la fuente
1. **La `#` tiene que ir codificada (`%23`), también en la prueba a mano de David.** La bitácora de hoy (`:121-122`) dice que el
   parámetro "se añade a mano al final" de un `checkout_url`. Medido con `urllib`: con `&redirect-url=https://front.example/#/mis-reservas`,
   lo que va tras la `#` queda como fragmento de la dirección de Wompi, y `redirect-url` vale solo `https://front.example/`. Un navegador
   no envía el fragmento al servidor. La prueba saldría mal sin decir nada de Wompi. Valor correcto: `https%3A%2F%2Ffront.example%2F%23%2Fmis-reservas`.
   En el código no hay riesgo: `urlencode` (`:152`) lo codifica solo.
2. **Mezclar los rechazos en `payments` rompe el contrato en silencio.** Un rechazo lleva siempre `refund_due` en falso
   (`app/models/payment.py:70-73`), que hoy significa "este pago confirmó la reserva". Un cliente que no mire el `status` nuevo daría
   por pagada una reserva rechazada. Una lista aparte es aditiva.
3. **El intento sin resultado no sirve para esto.** Una fila `pending` no tiene `gateway_transaction_id`, y un aviso `PENDING` de
   Wompi no se guarda (`app/services/payment_service.py:244`). "No se aprobó" son `declined`, `voided` y `error`.
4. **El id puede no estar todavía.** El aviso llegó unos siete segundos después del pago (`docs/bitacora/2026-12-21.md`, ronda 2). Si el
   turista vuelve antes, su id no estará en ninguna lista: el cliente sigue en "confirmando" y vuelve a preguntar.
5. **Un aprobado que después se anula sigue `approved`.** El segundo aviso trae el mismo id y se descarta
   (`app/services/payment_service.py:247`). Leído, no ejecutado. Es de antes de este ítem.
6. **El backend no sabe si paga la web o Android.** `POST /reservas/{reservation_id}/pagos` no recibe cuerpo
   (`app/api/routers/reservation.py:106-111`), y un intento abierto se devuelve con la misma dirección (ADR-0034, punto 6). Si la
   dirección la enviara el cliente, habría que validarla: sin eso es una redirección abierta.
7. **`frontend_url` no se valida** (`app/core/config.py:92`). Con una base mal puesta, la aplicación arranca y el turista vuelve a una página que no existe.
   Medido con `rstrip("/")` y `/mis-reservas`: `https://x.net/#` y `https://x.net/#/` dan `https://x.net/#/mis-reservas`; `http://localhost:3000` da `http://localhost:3000/mis-reservas`, sin `#`.

## Qué tests se rompen (medido)
Copia `git archive` del `HEAD` fuera del repositorio, suite entera, tres cambios de prueba por separado:

| Cambio de prueba | Resultado | Tests que fallan |
|---|---|---|
| `redirect-url` en la dirección | 1 failed, 1976 passed | `test_the_page_carries_the_attempt_signed` |
| Rechazos dentro de `payments`, con `status` | 4 failed, 1973 passed | `test_a_refusal_and_an_approval_read_by_the_tourist_and_by_an_admin`, `test_a_tourist_sees_the_approval_and_not_the_refusal_of_the_same_reference`, `test_a_tourist_sees_no_payment_that_was_not_approved` (`voided` y `error`) |
| Rechazos en una lista aparte | 1 failed, 1976 passed | `test_a_refusal_and_an_approval_read_by_the_tourist_and_by_an_admin` (las claves exactas) |

## No comprobado
- **`docs/para-el-backend.md`** está en el repositorio del cliente: ni los puntos A1 y A2, ni la ruta `mis-reservas`, ni la frase de las 15:39 del 29 dic se contrastaron.
- **Todo el comportamiento de Wompi:** si acepta `redirect-url` con `#` o con `localhost`, dónde pone el `?id=`, si vuelve tras un rechazo y si lo hace solo. Sus páginas no se abrieron; lo que hay es la transcripción de `docs/deuda/BE-27/verificacion.md:384-386`: vuelve con `?id=<id de la transacción>` y pide validar con el evento.
- **El valor de `FRONTEND_URL`** en la máquina de David, en `develop` y en `staging`: `.env` no se leyó y Azure no se ve.
- **Que la pantalla diga "Estamos confirmando tu pago" tras un rechazo:** es del cliente.

## Patrones de detección (copiables)
```bash
# (1) Hoy solo da tests/conftest.py:512 y tests/test_wompi_payment_gateway.py:359, un campo de los avisos. Resuelto: aparece en app/adapters/
grep -rniE "redirect[-_]url" app tests --include=*.py
# Quién construye el adaptador y la petición
grep -rnE "WompiPaymentGateway\(|PaymentRequest\(" app tests --include=*.py
# (2) El filtro. Hoy: app/services/reservation_detail_service.py:84
grep -rn "status is PaymentStatus.approved" app/services/reservation_detail_service.py
grep -rnE "OwnPaymentResponse|OwnReservationDetail|own_detail" app tests --include=*.py
# Textos que caducan (leer cada resultado: algunos seguirán siendo ciertos)
grep -rnE "redirect-url|solo los pagos aprobados|sus pagos .approved.|approved payments?" AGENTS.md README.md README.es.md docs/para-el-cliente.md docs/adr app --include=*.md --include=*.py
grep -n "mias/{reservation_id}" README.md README.es.md docs/para-el-cliente.md docs/CONTEXT.md
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `4a19778` (`git fetch origin` hecho; `git merge-base HEAD origin/develop` es igual a `origin/develop`)
- Comando: `./venv/Scripts/python.exe scripts/check.py` — código de salida 0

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

- pytest: `1977 passed, 129 warnings in 96.07s (0:01:36)`; 0 failed
- Cobertura total: 99,55 % (2306 sentencias, 8 sin cubrir)
- ruff: `144 files already formatted`; `All checks passed!` (0 errores)
- mypy: `Success: no issues found in 139 source files`
- import-linter: `Contracts: 4 kept, 0 broken.` (los cuatro, KEPT)

## Conclusión para el planificador
- **Resolver:** que el adaptador de Wompi envíe `redirect-url`, y que el detalle del turista dé cada transacción `declined`, `voided` o
  `error` con su `gateway_transaction_id` y su `status`. El dato ya está guardado: sin migración ni consulta nueva.
- **Antes del plan, decide David:** la forma exacta de la dirección (con su prueba, y la `#` como `%23`), si sale de `FRONTEND_URL` o de una
  variable propia, a dónde vuelve quien paga desde Android, y dónde van los rechazos. La lista aparte es aditiva y rompe un test; dentro de
  `payments` cambia lo que significa `refund_due` en falso y rompe cuatro.
- **ADR nuevo,** que supersede en parte a ADR-0035 (punto 2 y su última consecuencia) y a ADR-0042 (punto 3).
- **No tocar:** la firma ni el orden de sus valores, el webhook, `payment_attempts`, el detalle del admin ni la foto de lectura
  (`ReadSnapshot`). La misma petición tiene que seguir dando la misma dirección (ADR-0034, punto 6).
- **Riesgos:** volver no es haber pagado, y el aviso puede llegar después que el turista. Una base mal puesta en un entorno no da error al
  arrancar: solo se ve al volver de Wompi.

---

## Adenda — decisiones de David, la prueba de la vuelta y calibre del plan (30 dic 2026; escrita por la sesión Mentor a las 10:24)

Rige sobre la "Conclusión para el planificador" y sobre "No comprobado" donde digan otra cosa: **lo que allí queda como decisión de David
está decidido aquí, salvo un dato (E).** Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la sección A
transcribe lo ya decidido. El texto literal de cada mensaje de David está en `docs/bitacora/2026-12-30.md`.

Contraste de la sesión Mentor contra el código de `4a19778` (de lectura): coinciden las líneas que esta verificación cita de
`app/adapters/wompi_payment_gateway.py`, `app/adapters/fake_payment_gateway.py`, `app/api/dependencies.py`, `app/core/config.py`,
`app/services/payment_gateway.py`, `app/services/payment_service.py`, `app/services/reservation_detail_service.py`,
`app/schemas/reservation_detail.py` y `app/models/payment.py`. **Sin repetir:** la compuerta, los patrones y los tres cambios de prueba.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **Los dos puntos van en un solo ítem** (David, 30 dic, 09:44): el cliente los necesita a la vez.
2. **El turista vuelve a sus reservas, `mis-reservas`, en la misma pestaña** (David, 29 dic, 15:39, según `docs/para-el-backend.md` del cliente).
3. **Lo que se pide del detalle:** cada transacción que no se aprobó, con su `gateway_transaction_id` y su `status`. Ni el motivo ni el medio de
   pago (el mismo archivo).
4. **Volver no es haber pagado:** el estado lo da el aviso firmado, y Wompi pide no validar un pago con la redirección (ADR-0035, punto 2).
5. **La misma petición da siempre la misma dirección de pago** (ADR-0034, punto 6; ADR-0035, punto 2).
6. **Toda variable de entorno es un campo de `Settings`,** con su línea en `.env.example` y su valor de prueba en el `conftest.py` de la raíz (ADR-0013).
7. **Un punto de un ADR que se invierte pide un ADR nuevo,** no un addendum (ADR-0009, punto 3).

### B. Decidido por David el 30 dic (de 10:12 a 10:21)
Una decisión a la vez, cada una con su caso y sus opciones con nombre.
1. **El cliente en `localhost`: "interruptor local"** (10:17), contra la recomendación de la sesión. Un campo de `Settings`, encendido por defecto,
   que David apaga en su `.env`: con él apagado, la dirección de pago sale como hoy, sin vuelta. En Azure no se configura nada. La idea es suya
   (10:16: "y si trabajo con una variable propia que solo uso en lcal?"). La que no eligió: "no enviarla en local", que el código lo dedujera de
   `FRONTEND_URL`. La primera versión de "variable propia", con la dirección completa en cada Web App, la cambió él por esta.
2. **Los pagos que no se aprobaron: "lista aparte"** (10:19). `payments` no cambia: sigue trayendo solo los aprobados. La que no eligió: "todo en
   `payments`", con su `status`, que es lo que hace Stripe y lo que hace ya el detalle del admin: ahí `refund_due` en falso significa hoy "este
   pago confirmó la reserva", y un rechazo también lo lleva en falso (rincón 2).
3. **Android: "la misma para todos"** (10:21). Se envía siempre la dirección del cliente web. Literal: "la misma para todos; si al 6 de enero hay
   tiempo, cambiamos por el cliente dice desde donde paga". Es un residual con fecha, no trabajo de este ítem.

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De la prueba (D): **la dirección es `FRONTEND_URL` sin su `/` final, más `/mis-reservas`,** y el código no añade `/#`: es la regla del enlace del
   correo (`app/api/routers/user.py:128`; `app/core/email.py:41`). El `/#` lo trae la variable. `docs/para-el-backend.md` escribe
   `<frontend_url>/#/mis-reservas`: sería `/#/#/`.
2. De C1: **el `/#` tiene que estar escrito donde se copia la variable.** `.env.example:46` no lo lleva, y con él tampoco funciona el enlace del
   correo en un cliente que use `#`. Corrige esa línea y su comentario, que hoy solo habla del correo. **No cambies el valor por defecto de
   `Settings`:** `tests/test_config.py` lo fija, y no hace falta.
3. De B1: **en `.env.example` el interruptor va apagado,** porque ahí `FRONTEND_URL` es `localhost`. Quien lo copie no se encuentra con el 403.
4. De B1, **propuesta de la sesión, que David no ha oído todavía:** con `PAYMENT_GATEWAY=wompi`, el interruptor encendido y un `FRONTEND_URL` en
   `localhost` o `127.0.0.1`, **la aplicación no arranca, y el error nombra las dos variables.** Es lo que ya hace con las llaves de Wompi
   (`_wompi_has_the_keys_of_one_environment`). Sin eso, a quien olvide apagarlo le sale un 403 de CloudFront que no dice por qué; y en una Web App
   sin `FRONTEND_URL`, que vale `http://localhost:3000` por defecto, no abriría **ninguna** página de pago. Llévala en una línea del "Resumen para
   aprobación", para que la confirme o la quite.
5. De A5 y de B1: la dirección de vuelta sale de la configuración y no de la petición. El puerto (`PaymentRequest`) no cambia, ni el adaptador
   falso. El adaptador de Wompi la recibe al construirse y puede no recibir ninguna.
6. De A5: con el interruptor apagado, la dirección es **exactamente** la de hoy, con sus seis parámetros. Un test lo fija.
7. De B2: **"no se aprobó" son `declined`, `voided` y `error`** (rincón 3). El intento `pending` no sale en ninguna lista: no tiene id de transacción.
8. De B2: cada elemento lleva dos campos y nada más; la lista va por `id`, como `payments`; llega siempre, vacía si no hay ninguno, y sin valor por
   defecto en el DTO, por la razón que da el docstring de `OwnReservationDetailResponse`. El nombre `unapproved_payments` es propuesta de la sesión.
9. De B2: **aditivo.** Ningún commit lleva `!` (ADR-0025). El detalle del admin, la foto de lectura (`ReadSnapshot`) y las consultas no cambian.
10. De la prueba (D): el id de la vuelta es el de la transacción guardada, así que el cliente puede buscarlo en las dos listas. **Puede no estar
    todavía** (rincón 4): entonces sigue "confirmando" y vuelve a preguntar.
11. **El ítem trae ADR, el 0046.** Supersede en parte a ADR-0035 (la frase del punto 2 y su última consecuencia) y a ADR-0042 (la segunda frase del
    punto 3). Si prefieres dos, di por qué.
12. **Fuera del ítem:** Android (B3), el aprobado que después se anula (rincón 5) y validar la forma de `FRONTEND_URL` más allá de C4.

### D. La prueba de la vuelta: medido el 30 dic, antes de escribir B y C
**1. Qué direcciones de vuelta admite Wompi** (la sesión, a las 10:00; un `GET` a la página de pago por caso, con llaves inventadas):

| `redirect-url` | Respuesta |
|---|---|
| ninguna | 200 |
| `http://localhost:3010`, con `/#/mis-reservas` y con `/mis-reservas` | **403** de CloudFront, que está delante de Wompi |
| `http://127.0.0.1:3010/mis-reservas` | **403** |
| la del cliente de `develop`, con `#` y sin `#` | 200 |
| un dominio de ngrok inventado, con `#` | 200 |

David vio el mismo 403 en su navegador a las 09:58, con sus llaves de prueba y la vuelta a `localhost`.

**2. Dos pagos de David** (10:09 a 10:12; Brave; ambiente de pruebas; dirección armada con `WompiPaymentGateway` y sus llaves, más `redirect-url` hacia
`https://<su túnel>/#/mis-reservas`; una sola referencia inventada, sin reserva y sin base de datos):

| | Rechazado | Aprobado |
|---|---|---|
| Transacción según Wompi | `12178768-1798643405-96278`, `DECLINED` | `12178768-1798643506-63575`, `APPROVED` |
| Dirección en la que cayó | `…/#/mis-reservas?id=12178768-1798643405-96278&env=test` | `…/#/mis-reservas?id=12178768-1798643506-63575&env=test` |
| De la transacción a la vuelta | 46 s | 35 s |

- **Respeta el `#`** y añade `?id=…&env=test` **al final de todo,** después de la ruta: el id queda dentro del fragmento, y no en la consulta de la
  dirección. `env=test` no está en su documentación.
- **Ofrece volver también tras un rechazo,** con el id de esa transacción, aunque la referencia sea la misma.
- **No volvió solo en ese tiempo:** su resumen se quedó en pantalla, con el botón "Volver al comercio". Quien cierre la pestaña no vuelve. Que David
  pulsó ese botón lo leyó la sesión en sus capturas; se lo dijo, y él no la corrigió.
- **Límites:** un pago de cada clase, solo con tarjeta; ambiente de pruebas; una página de la sesión en el lugar del cliente de Flutter; y sin ver qué
  hace la vuelta con un pago que queda `PENDING`.

El programa, la salida y las variantes están en `build/be105/`, fuera de git.

### E. Lo que falta por saber
**Si la `FRONTEND_URL` de `develop` termina en `/#`.** La de David termina así (lo dijo el programa, que no imprime la variable), y la de `staging` se
deduce del enlace del correo. Preguntado a David, sin respuesta todavía. **No cambia el plan:** es una condición antes del merge, porque es
configuración de una Web App. Escríbelo así en "Verificación final".

### F. Calibre: chico, con una ronda corta al final (reglas de David del 17 y del 24 dic; propuesto por la sesión Mentor, y David lo confirma al lanzar el planificador)
Un parámetro que no va firmado, un campo de `Settings` y una lista más en una lectura: sin migración, sin concurrencia y sin tocar qué pago cuenta.
Para el planificador:
- **Plan de una página y las fases justas,** de 5 archivos como mucho; se esperan cuatro: el detalle del turista; el adaptador; el interruptor y quién
  construye el adaptador; y los documentos. Sin parches dictados, sin Anexos, sin mutantes y sin mediciones en copia. Lo que David deba decidir va en
  una línea del "Resumen para aprobación".
- **Los nombres son tuyos,** también el del interruptor.
- **Tests RED primero,** por caso. En el detalle: un rechazo y una aprobación de la misma referencia salen cada uno en su lista; `voided` y `error`
  salen; `pending`, no; las claves exactas de cada elemento; sin pagos, las dos listas vacías; una reserva ajena sigue en 404; y el detalle del admin
  no cambia. En la dirección: con vuelta, el parámetro decodificado es el esperado, con su `#`, y la firma es la misma que sin ella; sin vuelta, los
  seis parámetros de hoy; y la misma petición da la misma dirección. En la configuración: `FRONTEND_URL` terminada en `/#`, en `/#/` y sin `#`; el
  interruptor apagado; el valor por defecto; y, si David la confirma, C4 con sus dos hosts y con `fake`, que no la mira.
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. El guion lo escribe la sesión Mentor. El plan dice qué tiene que
  mostrar: (1) contra su PostgreSQL local, en solo lectura, el detalle de cada reserva suya con pagos, comparado con la tabla; y (2) contra el ambiente
  de pruebas de Wompi, un pago rechazado con la dirección que arma el código de la rama, por su túnel, y la vuelta con su id.
- **La cobertura no baja** de 99,55 % **y los tests no bajan** de 1977.
- **Documentos:** **ADR-0046,** con su texto **literal** en el plan: qué decide (B1 a B3 y C1 a C11), lo medido en D, lo que declara (nadie vuelve si
  cierra la pestaña; quien paga desde Android vuelve a la web; en local no hay vuelta con el interruptor apagado; el aviso puede llegar después) y sus
  alternativas, las de B y "enviarla siempre". La línea de "Estado" de ADR-0035 y de ADR-0042. Las líneas de los dos README, con la sección de usar Wompi
  en un entorno: qué tiene que valer `FRONTEND_URL` y qué hace el interruptor. Y, como residual, el texto para `AGENTS.md` §3, que David lee y coloca la
  sesión Mentor. `docs/para-el-cliente.md` lo escribe la sesión Mentor al cerrar.
- **Lo que este ítem le pide al cliente,** en una sección corta: leer el `id` que llega en la ruta, detrás de `mis-reservas`, y no en la consulta de la
  página; tolerar `env`; buscar ese id en las dos listas; y, si no está, seguir preguntando.
- **Residuales:** (1) quien paga desde Android, con la condición de David: si el 6 de enero hay tiempo, "el cliente dice desde dónde paga"; anota la
  otra vía, que no toca el backend: los App Links de Android (G). (2) El aprobado que después se anula (rincón 5).

### G. Lo que dicen las fuentes (leídas por la sesión Mentor el 30 dic: la primera, por una herramienta que la resume; las demás, en extractos de un buscador; para el ADR)
- **Wompi, Widget & Checkout Web** (`https://docs.wompi.co/docs/colombia/widget-checkout-web/`): `redirect-url` es opcional; el turista vuelve con el id
  de la transacción; y la redirección no sirve para validar un pago. No habla de `localhost`, del `#`, de `env` ni de los rechazos.
- **Mercado Pago, notas de versión** (`https://www.mercadopago.com/developers/en/changelog/`): tampoco admite `localhost` ni `127.0.0.1` como vuelta.
- **Stripe, The Charge object** (`https://docs.stripe.com/api/charges/object`): cada cobro lleva su estado, y los fallidos salen en la misma lista.
- **Android, About App Links** (`https://developer.android.com/training/app-links/about`): un enlace https de un sitio verificado puede abrir la
  aplicación. Sin probar con Wompi ni con el cliente.
