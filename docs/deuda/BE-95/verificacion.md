# Verificación — BE-95: faltan el detalle de una reserva con su pago, y datos y filtros de las consultas

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md:153` (§A, fila BE-95) y `:135` (BE-77, que le cede su mitad de consulta); `docs/ERS.md:216-266` (HU-09 y HU-10)
**Fecha:** 27 dic 2026

## Qué describe el ítem
Cuatro faltas en las consultas de reservas: (1) el detalle de una reserva para su turista y (2) para un admin, los dos con la
fecha y la referencia del pago; (3) el nombre y el correo del turista en la fila del admin, y la búsqueda por ellos; (4) el
rango de fechas del servicio en `GET /reservas/mias`. Las cuatro siguen faltando. La fila deja sin decir cosas que cambian el
plan: están en "Rincones" y en "Preguntas abiertas".

## Evidencia en el código
**(1) y (2) No hay detalle, para nadie.**
- `app/api/routers/reservation.py:45`, `:67`, `:106`, `:133`, `:171` — las cinco rutas. La única con `{reservation_id}` es la de iniciar un pago (`:68`).
- `app/repositories/reservation_repository.py:211` — `lock` es la única lectura de una reserva por su id, y bloquea la fila (`:232`). No sirve para una consulta.
- `app/repositories/payment_repository.py:46` y `:69` — los dos únicos `select(PaymentAttempt)`: el intento sin resultado y la primera fila de una referencia, con bloqueo. Nada lee el pago aprobado de una reserva.
- `app/models/reservation.py:129-130` — la reserva se relaciona con su turista y su paquete, no con sus pagos.
- `app/models/payment.py:92-99` — los datos ya se guardan: `reference`, `gateway_transaction_id`, `payment_method`, `refund_due`, `created_at` y `settled_at`. No hace falta migración para mostrarlos.

**(3) La fila del admin.**
- `app/schemas/reservation.py:196-197` — añade solo `cedula` y `tourist_deleted_at`. `:167` — busca por cédula exacta.
- `app/repositories/reservation_repository.py:464-465` — la cédula es el único filtro sobre la cuenta. `:476` — la consulta ya carga al turista: nombre y correo no piden otra lectura.
- `app/repositories/user_repository.py:133-135` — la búsqueda por nombre o correo existe (`users.search_text`, ADR-0039), solo en los listados de cuentas.

**(4) El rango del turista.**
- `app/schemas/reservation.py:106-113` — `OwnReservationsQuery` lleva grupo y página. `app/repositories/reservation_repository.py:420` — filtra por turista y grupo.

**Medido** (copia `git archive` del `HEAD`, SQLite, adaptador de pago falso):

| Petición | Respuesta |
|---|---|
| `GET /reservas/{id}` de una reserva que existe, como su turista y como admin | 404 `{"detail":"Not Found"}`: la ruta no existe |
| `GET /reservas/mias?date_from=2027-01-15`, `?date_from=x`, `?status=confirmed` | 200 y las mismas filas que sin parámetro: se ignora sin aviso |
| `GET /reservas/?search=ana`, `?email=…` | 200 y todas las filas: se ignora sin aviso |
| `GET /reservas/?service_id=1`, con días 20, 6 y 10 de enero reservados en ese orden | 10, 6 y 20: por id, no por día del servicio |
| `GET /reservas/mias` tras pagar | `status: confirmed`, sin ningún dato del pago |

## Afirmaciones de la fila, contrastadas
| Afirmación | Resultado |
|---|---|
| Cinco rutas y ninguna es el detalle (`:45`, `:67`, `:106`, `:133`, `:171`) | Cierta |
| Ninguna respuesta de un turista lleva datos del pago (`app/schemas/reservation.py:140-148`) | Cierta para las consultas. Imprecisa en general: `POST /reservas/{id}/pagos` le da `reference`, `status` y `amount` del intento sin resultado (`app/schemas/payment.py:26-30`); una vez pagada responde 409 |
| La fila del admin lleva la cédula y no el nombre ni el correo (`:196-197`); busca por cédula (`:167`) | Ciertas |
| `GET /reservas/mias` filtra por grupo y no por fechas (`:113`) | Cierta |
| "Responde sin revelar si existe" | Es media frase del criterio: `docs/ERS.md:230-231` pide "un error de autorización, sin revelar si la reserva existe" (P2) |
| El ERS pide exponer solo los datos personales necesarios (RNF-01) | Cierta, pero lo dice la HU-10 (`docs/ERS.md:261-262`), que cita RNF-01; el texto de RNF-01 (`:336-338`) habla del apartado de términos y privacidad |
| Recibe de BE-77 "lo que de una reserva se puede consultar hoy" | Ambigua: eso es más que "la fecha y la referencia" (rincón 2, P1) |

## Ficheros afectados (mapa completo)
**`app/`**
- `app/api/routers/reservation.py` — las rutas del detalle, el rango en `mias` y la búsqueda del admin.
- `app/schemas/reservation.py` — `OwnReservationsQuery`, `ReservationFilters`, `AdminReservationResponse` y los DTO del detalle.
- `app/services/reservation_service.py` — `own_reservations` (`:259`), `matching_reservations` (`:287`) y la lectura del detalle.
- `app/repositories/reservation_repository.py` — `list_of_tourist` (`:391`), `list_matching` (`:427`) y una lectura por id sin bloqueo, con el estado real.
- `app/repositories/payment_repository.py` — la lectura de los pagos de una reserva.
- `app/api/dependencies.py:114` — si el servicio de reservas recibe el repositorio de pagos. `ReservationService(` se construye en 3 sitios: ese, `tests/conftest.py:439` y `tests/test_reservation_service.py:62`.
- `app/main.py:47-79` — `search`, `date_from` y `date_to` ya tienen etiqueta; `reservation_id`, no.
- `app/schemas/payment.py` — solo si el pago del detalle tiene su propio DTO ahí.
- `alembic/` — ninguna migración.

**`tests/`**
- `tests/test_reservation_listing.py`, `tests/test_own_reservations.py` y `tests/test_route_guards.py` — caen con el cambio (tabla de sondas).
- `tests/test_payment_repository.py`, `tests/test_reservation_repository.py` y `tests/test_query_parameter_limits.py` — donde van los casos nuevos de lectura y de límites.

**Documentos** — `README.md:332-334` y `README.es.md:329-331`; un ADR nuevo si cambian los puntos 4 o 5 de ADR-0031 (siguiente libre: 0042); `AGENTS.md` §3, que cambia un humano por PR.

## Rincones no mencionados por la fuente
1. **Una reserva puede tener varios pagos, y ni el último ni el primero es siempre el bueno.** Medido: rechazo, segundo intento
   y dos aprobaciones dejan tres filas, por id: `declined`; `approved` con `refund_due`; `approved`, el que confirmó. La
   rechazada y la que confirmó comparten `reference` (ADR-0036). El que confirmó es `approved` y sin `refund_due`; un índice
   único garantiza que hay uno como máximo (`app/models/payment.py:23` y `:74-80`).
2. **BE-77 pedía para el admin más que la fecha y la referencia.** Todos los intentos, también los rechazados (David, 3 dic, 11:22),
   el medio de pago, el momento dentro de los 30 minutos, las filas de auditoría en orden, los `refund_due` y el intento
   abandonado como "sin resultado" (`docs/backlog.md:135`). Todo eso existe hoy, salvo quién canceló y por qué.
3. **Se puede haber pagado sin que la reserva esté confirmada.** Medido: un pago que llega tarde, con la fecha ya tomada, deja la
   reserva `expired` y el pago `approved` con `refund_due`. El turista ve "vencida" y nada le dice que su dinero llegó.
4. **"Referencia" y "fecha del pago" tienen dos candidatos cada una.** `reference` la inventa la aplicación; `gateway_transaction_id` la da la
   pasarela. `settled_at` es cuando la aplicación procesó el aviso; la hora de Wompi (`sent_at`) no se guarda.
5. **Dos criterios de la HU-09 que la fila no nombra.** Filtrar por estado (`docs/ERS.md:229`): los grupos no separan `pending` de
   `confirmed`, juntas en `upcoming`. Y el orden "de la más reciente a la más antigua" (`:227`): `upcoming` va de la más
   cercana a la más lejana, por decisión de David (ADR-0031, punto 4).
6. **El rango se cruza con el grupo.** Sin `group` rige `upcoming`: pedir fechas pasadas sin enviarlo dará `[]`. Tampoco hay forma de
   pedir "todas las de enero" en una sola llamada.
7. **Un criterio de la HU-10 sin dueño.** Las reservas de un paquete "ordenadas por fecha del servicio" (`docs/ERS.md:254`): el
   listado ordena siempre por id (`app/repositories/reservation_repository.py:478`), y ni BE-95 ni BE-75 lo recogen.
8. **El orden de declaración importa.** Una ruta `GET /{reservation_id}` declarada antes de `/mias` y `/por-estado` se las queda: medido, 36 tests caen. Declarada al final, solo cae el inventario.
9. **Turista y admin no caben en una sola ruta con un guard de solo rol** (ADR-0012, punto 1): son dos rutas, o una con `UserDep` y la regla en la política.
10. **Nombre y correo pueden ser de una cuenta que un admin ya no ve.** Medido: un superadmin asciende a un turista con reservas;
    un admin sigue viendo su reserva, aunque la cuenta ya no le sale en `GET /usuarios/` (ADR-0039). Con (3) vería además su correo. Y el ascendido recibe 403 en `mias`.
11. **La papelera.** Los listados de cuentas la separan; la búsqueda por cédula de reservas la incluye (ADR-0031, punto 5).
12. **Un admin ya puede leer pagos por otra vía:** `GET /auditoria/?entity_name=PaymentAttempt` da la referencia y el resultado, por intento y no por reserva.
13. **Un id enorme en la dirección.** `POST /reservas/{id}/pagos` con 2**63 lanza `OverflowError` sin capturar en SQLite; con 2**31, 404. En
    PostgreSQL la columna es `INTEGER` y no se ha medido. El detalle heredaría el defecto (BE-99 es el barrido).
14. **Documentos por poner al día:** `docs/PLAN.md:97`, `docs/backlog.md:152` y `docs/CONTEXT.md:510` y `:512` dicen que el PR de BE-94 está por abrir; el `HEAD` es su merge (#132).

## Patrones de detección (copiables)
Con Git Bash, desde la raíz. Entre paréntesis, lo que dan hoy.
```bash
# 1. Rutas con el id de una reserva (1: la de iniciar un pago; tras el arreglo, también el detalle)
grep -rnE '"[^"]*\{reservation_id\}' app/api --include=*.py
# 2. Lecturas de pagos (2, las dos en payment_repository.py; tras el arreglo, al menos una más)
grep -rnE "select\(PaymentAttempt\)" app --include=*.py
# 3. Datos del pago en alguna respuesta (0; tras el arreglo debe haber)
grep -rnE "settled_at|gateway_transaction_id|payment_method" app/schemas app/api --include=*.py
# 4. Nombre y correo del turista en los DTO de reservas (0; tras el arreglo debe haber)
grep -nE '"(first_name|last_name|email)"' app/schemas/reservation.py
# 5. Búsqueda por nombre o correo en reservas (0; tras el arreglo debe haber)
grep -n "search_text" app/repositories/reservation_repository.py
# 6. Rango de fechas en la consulta del turista (0; tras el arreglo, 2)
sed -n '/^class OwnReservationsQuery/,/^class OwnReservationResponse/p' app/schemas/reservation.py | grep -cE "^    date_(from|to):"
# 7. Bloqueos de fila (2: payment_repository.py:73 y reservation_repository.py:232; no debe aparecer otro)
grep -rn "with_for_update" app --include=*.py
# 8. Sitios que construyen el servicio (3: uno en app/ y dos en tests/)
grep -rn "ReservationService(" app tests --include=*.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `20cb784` (refrescada con `git fetch origin`; `git merge-base HEAD origin/develop` coincide, y es también el `HEAD`).
- Comando: `./venv/Scripts/python.exe scripts/check.py` → código de salida 0. La compuerta pasa antes de tocar nada.

```text
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
- pytest: `1780 passed, 115 warnings in 86.96s (0:01:26)`; 0 failed.
- Cobertura total: 99.50% (`TOTAL 2085 8 328 4 99.50%`).
- ruff: `133 files already formatted`; `All checks passed!`.
- mypy: `Success: no issues found in 128 source files`.
- import-linter: `Contracts: 4 kept, 0 broken.` (las cuatro, KEPT).

## Lo que rompe cada cambio, medido
Copias desechables del `HEAD`, con los tests sin tocar y la suite completa en SQLite. No son una propuesta de diseño.

| Sonda | Fallan | Dónde |
|---|---|---|
| S1. Nombre, apellido y correo en la fila del admin, y un parámetro `search` | 3 | `tests/test_reservation_listing.py`: los dos casos que fijan las claves exactas y el del contrato OpenAPI |
| S2. `date_from` y `date_to` en `mias` | 1 | `tests/test_own_reservations.py::test_the_contract_publishes_an_optional_group_and_page` |
| S3. `GET /reservas/{reservation_id}` declarada antes de `/mias` | 36 | Los tests que llaman a `mias` o a `por-estado`, y el inventario |
| S4. La misma ruta, declarada al final | 1 | `tests/test_route_guards.py`: el inventario |

## Preguntas abiertas para David
Ninguna está decidida.
- **P1. ¿Qué ve del pago cada quien?** El turista, ¿solo el pago que confirmó, o también uno por devolver (rincón 3)? El admin, ¿la fecha y la
  referencia (HU-10), o todos los intentos y la auditoría (BE-77)? Es la que más cambia el tamaño del ítem.
- **P2. ¿Qué responde una reserva ajena?** El precedente es 404, con el mismo cuerpo que un id que no existe
  (`app/services/payment_service.py:145-146`; ADR-0034, punto 6). El ERS dice "error de autorización" (`:231`), que al pie de la
  letra sería 403, también para un id que no existe.
- **P3. ¿Qué "referencia" y qué "fecha" se muestran?** (rincón 4).
- **P4. La cédula en la fila del admin, ¿se queda junto al nombre y el correo?** La HU-10 no la pide y David la decidió (ADR-0031, punto 5). Quitarla rompe el contrato.
- **P5. ¿La búsqueda incluye las cuentas en la papelera, como la cédula, y las que ya no son de turista?** (rincones 10 y 11).
- **P6. ¿Entran aquí el filtro por estado del turista, un grupo "todas", y el orden por fecha del servicio del admin?** (rincones 5 a 7). Si no, necesitan dueño.

## Conclusión para el planificador
- **Resolver:** las cuatro faltas de la fila, con P1 a P6 decididas antes. P1 fija el alcance.
- **El pago que confirmó** se elige por `approved` y sin `refund_due`, nunca por el último id ni por la referencia. Una reserva `confirmed` sin
  ninguna fila de pago tiene que responder igual: así son las que siembra la suite.
- **El detalle solo lee:** sin `lock`, sin vencer nada, y con el estado real que ya decide el repositorio (ADR-0031, puntos 1 y 2).
- **Reutilizar:** `normalize_search_text` y `search_text` para la búsqueda, `_check_order` para el rango, y los límites de entrada de BE-97 (carácter nulo y largo máximo).
- **No tocar:** `ReservationResponse` ni `POST /reservas/` (ADR-0031, punto 10), las rutas de pago, los conteos por paquete (BE-75), quién canceló y por qué (BE-77) ni el barrido de entradas (BE-99).
- **Riesgos:** el orden de declaración de las rutas (36 tests); exponer datos personales de más; y lo que SQLite no ve, un id fuera de `INTEGER` y la búsqueda, que pide una ronda contra PostgreSQL.

## Adenda — decisiones de David y calibre del plan (27 dic 2026; escrita por la sesión Mentor a las 13:14)

Rige sobre "Preguntas abiertas para David" y sobre la "Conclusión para el planificador" donde digan cosas distintas:
**P1 a P6 quedan decididas aquí.** Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la
sección A transcribe lo ya decidido. El texto literal de cada mensaje de David está en `docs/bitacora/2026-12-27.md`.

Contraste de la sesión Mentor contra el código de `20cb784` (de lectura; no repitió la compuerta, los ocho patrones, la
tabla de peticiones ni las sondas S1 a S4): coinciden `app/api/routers/reservation.py:45`, `:67`, `:106`, `:133` y `:171`;
`app/repositories/reservation_repository.py:211`, `:232`, `:391`, `:420`, `:427`, `:464-465`, `:476` y `:478`;
`app/repositories/payment_repository.py:46`; `app/models/reservation.py:129-130`; `app/models/payment.py:23`, `:74-80` y
`:92-99`; `app/schemas/reservation.py:106-113`, `:167` y `:196-197`; `app/schemas/payment.py:26-30`;
`app/repositories/user_repository.py:133-135`; `app/api/dependencies.py:114`; `app/services/payment_service.py:147-148`; y
`docs/ERS.md:216-266`. **Una precisión:** en `app/main.py` ya tienen etiqueta, además de `search`, `date_from` y `date_to`,
también `group` y `status` (`:68-71` y `:74`); `reservation_id`, no.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **El ítem:** el detalle de una reserva para su turista y para un admin, con su pago; el nombre y el correo del turista
   en la fila del admin, y la búsqueda por ellos; y el rango de fechas del servicio en `GET /reservas/mias` (fila BE-95;
   HU-09 y HU-10, `docs/ERS.md:216-266`). **El ERS es la vara** (David, 24 dic, 08:51).
2. **Ninguna consulta de reservas escribe, y todas muestran, filtran y cuentan el estado real,** que decide el
   repositorio (ADR-0031, puntos 1 y 2). El detalle lee sin `lock`, no vence nada y no deja fila de auditoría.
3. **Donde una respuesta muestra de quién es una reserva, lleva la cédula de su turista y nunca el id de su cuenta**
   (ADR-0031, punto 5).
4. **`ReservationResponse` y `POST /reservas/` no cambian,** y cada consulta tiene su DTO de salida (ADR-0031, punto 10).
5. **La forma de una consulta es de su DTO de parámetros: 422** (ADR-0031, punto 9). Un texto de consulta no admite el
   carácter nulo, `search` admite 150 caracteres y `offset` no pasa de 2**63 - 1 (ADR-0039).
6. **El rol lo decide el guard del router; una regla que depende del dato va en la política** (ADR-0012). Un guard de
   solo rol no sirve a la vez a un turista y a un admin (rincón 9).
7. **Toda ruta nueva entra en el inventario** de `tests/test_route_guards.py` (ADR-0012, punto 4).
8. **Quien abre una reserva ve también los intentos de pago que no se aprobaron** (David, 3 dic, 11:22; su caso: un
   rechazo a las 10:05, una aprobación a las 10:20 y una reclamación posterior por un doble débito). Era de la fila BE-77, y
   su mitad de consulta, "en lo que hoy existe", pasó a este ítem (David, 24 dic, 08:51).
9. **Se quedan fuera:** quién canceló una reserva y por qué, y la prueba de punta a punta (BE-77); los conteos por paquete
   (BE-75); y el barrido de las entradas que un DTO admite y fallan más adentro (BE-99).
10. **El cliente lo lleva otra sesión,** en su repositorio; este ítem dice qué le pide.

### B. Decidido por David el 27 dic (13:05)
Literal: "de acuerdo con todas tus recomendaciones por desicion, pero la desicion 3 no la entiendo, y de acuerdo con el
calibre". Seis de las siete, como se las llevó la sesión Mentor, con el caso y las opciones delante; la tercera, B3,
la decidió a las 13:13, después de pedir un ejemplo:
1. **Una reserva ajena responde 404, con el mismo código y el mismo cuerpo que un id que no existe (P2).** Es lo que ya
   hace `POST /reservas/{id}/pagos` (`app/services/payment_service.py:147-148`; ADR-0034, punto 6; ADR-0029, puntos 3 y 4).
   El criterio de la HU-09 pide "un error de autorización, sin revelar si la reserva existe" (`docs/ERS.md:230-231`): se
   cumple su segunda mitad, que es lo que protege, y la primera queda declarada en el ADR como frase a refinar en la
   historia. Un admin que pide un id que no existe recibe también 404.
2. **El turista ve, de sus pagos, el que confirmó la reserva y los aprobados que quedaron por devolver, marcados como
   tales (P1).** No ve los rechazados, los anulados, los fallidos ni el intento sin resultado. Caso (rincón 3): una reserva
   `expired` con un pago `approved` y `refund_due` muestra su estado real y ese pago.
3. **El detalle del admin trae también las filas de auditoría de la reserva (P1),** contra la recomendación de la
   sesión Mentor, que era leerlas en `GET /auditoria/`. Literal (13:13): "D3, ok,  que vaya en el detalle, noentiendo
   bien que estoy desidiendo pero si se ve mal, lo corrijo...". Es lo que pedía la fila BE-77 ("sus filas de auditoría
   en orden"). **David lo vuelve a mirar al aprobar el plan:** ponlo en una línea del "Resumen para aprobación", con
   un ejemplo de la respuesta y con lo que cuesta.
4. **"Referencia" son las dos (P3):** `reference`, la que inventa la aplicación, y `gateway_transaction_id`, la de la
   pasarela, en los dos detalles.
5. **El nombre y el correo se muestran también cuando la cuenta ya no es de turista (P5, rincón 10).** Son los datos de
   quien reservó; un admin ya ve hoy la cédula de esa reserva. Se declara.
6. **`GET /reservas/mias` gana, además del rango, un filtro por estado y un quinto grupo, `all` (P6, rincones 5 y 6).**
   Sin `group` sigue rigiendo `upcoming`: nada de lo que hoy responde cambia.
7. **`GET /reservas/` gana un parámetro de orden opcional (P6, rincón 7):** sin él, el de hoy, por `id` descendente; con
   él, por día del servicio.
8. **El calibre** (sección D).

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De A3 (P4): **la cédula y `tourist_deleted_at` se quedan** en la fila del admin, junto al nombre y el correo.
2. De A8: **el detalle del admin trae todas las filas de pago de la reserva,** por `id` ascendente, cada una con su `id`,
   `status`, `amount`, `reference`, `gateway_transaction_id`, `payment_method`, `refund_due`, `created_at` y `settled_at`.
   Una referencia puede tener varias filas (ADR-0036, punto 2): di cómo distingue quien lee el intento de sus
   transacciones posteriores. El `id` es además lo que une una fila de auditoría de un pago con su fila de pago (C20).
3. De B2: el pago que confirmó se elige por `approved` y sin `refund_due`, nunca por el último `id` ni por la referencia
   (`uq_payment_attempt_one_kept_approval`, `app/models/payment.py:74-80`). **Una reserva `confirmed` sin ninguna fila de
   pago responde igual, sin pagos:** así son las que siembra la suite.
4. De B2 y B4: cada pago que ve el turista lleva `settled_at`, `reference`, `gateway_transaction_id` y `refund_due`. Si
   propones otro campo, dilo en el resumen.
5. **"La fecha del pago" es `settled_at`,** la hora en que la aplicación registró el resultado: la hora de la pasarela no
   se guarda (rincón 4). Sale en UTC, como `created_at` y `expires_at`.
6. Los demás datos del detalle son los que ya llevan las listas (`service_id`, `service_name`, `reservation_date`,
   `status`, `total_amount`, `party_size_snapshot`, `expires_at` y `created_at`); el del admin añade lo de C1 y C7.
7. De la HU-10 (`docs/ERS.md:256` y `:261-262`): **de datos personales, solo el nombre, el apellido y el correo.** El
   teléfono no sale.
8. De A5: **la búsqueda del admin es un parámetro `search` de `GET /reservas/`,** que lee `users.search_text` con
   `normalize_search_text`, por fragmento (ADR-0039); 150 caracteres como máximo y sin carácter nulo, 422; vacío o solo
   espacios no filtra, como en `app/repositories/user_repository.py:133-135`. Se combina con los demás filtros, `cedula`
   incluida.
9. De B5 y de ADR-0031, punto 5: **la búsqueda mira todas las cuentas,** en la papelera o no y del rol que hoy tengan
   (rincones 10 y 11).
10. De B6: **el filtro por estado del turista usa los cuatro estados reales;** di si reutiliza `ReservationStatusFilter` o
    por qué no. Estado, rango y grupo se combinan, y una combinación que no puede dar nada responde `[]`. **`all` ordena
    como `past`:** por día del servicio descendente y, a igualdad, `id` descendente (`_group_order`,
    `app/repositories/reservation_repository.py:172-185`). El rango, con los dos extremos opcionales e incluidos; el
    invertido, 422 (`_check_order`).
11. De B7: **el orden por día del servicio es ascendente y, a igualdad, por `id`.** El nombre del parámetro y de sus
    valores es tuyo.
12. De A5 y del rincón 13: **el id de la ruta nueva nace acotado** (mayor que 0 y hasta 2**31 - 1): fuera de eso, 422 y
    no 500. `POST /reservas/{id}/pagos` no se toca (BE-99).
13. Del rincón 8: **el detalle se declara después de `/mias` y de `/por-estado`** (declarado antes caen 36 tests, sonda
    S3). Di si es una ruta o dos (A6), con qué guard, y dónde vive la regla de que un turista lee solo las suyas.
14. Del rincón 10: una cuenta que dejó de ser de turista recibe 403 del guard también en el detalle. Se declara.
15. De las sondas S1, S2 y S4: caen cinco tests. Di arriba del resumen cuáles cambian; ninguno se borra y ninguna
    aserción se debilita.
16. `ReservationService(` se construye en tres sitios (`app/api/dependencies.py:114`, `tests/conftest.py:439` y
    `tests/test_reservation_service.py:62`): si tu diseño le añade un argumento, dilo en el resumen, con los sitios.
17. **Sin migración y sin índices nuevos** (ADR-0031, punto 11).
18. Todo es aditivo salvo una cosa: un parámetro que hoy se ignora (`date_from=x` o `status=...` en `mias`) pasará a
    validarse, 422. **Di si algún commit lleva `!`** (ADR-0025) y por qué.
19. Falta la etiqueta de `reservation_id` en `app/main.py`, y la de cada parámetro nuevo que no la tenga.
20. De B3: **las filas son las de `Reservation` de esa reserva y las de `PaymentAttempt` de cada una de sus filas de
    pago,** que se guardan con el id del intento y no con el de la reserva (`app/services/payment_service.py:173-176`,
    `:282-286` y `:298-302`). Juntas y en orden cronológico: `timestamp` ascendente y, a igualdad, `id` ascendente.
    Cada una, con los campos de `AuditLogResponse`. Sin página. **Solo en el detalle del admin:** el del turista no
    las lleva.
21. De B3: `entity_id` sirve a cuatro tipos, y el id de una reserva puede coincidir con el de un paquete, con el de
    un pago de otra reserva o con una cédula. **Cada fila se busca por su tipo y su id juntos,** y un test lo fija.
22. De B3 y de ADR-0041: un admin y un superadmin ven todas las filas de esos dos tipos, así que el detalle no oculta
    ninguna. Pero qué ve cada rol de la auditoría lo dice `UserAccessPolicy.roles_visible_in_audit`, en un solo
    sitio: di cómo lee el detalle esas filas sin decidirlo otra vez, y por dónde (`ReservationService` ya recibe
    `AuditService`, para escribir).

### D. Calibre: el método del chico, con más fases y una ronda al final (reglas de David del 17 y del 24 dic; aceptado por David a las 13:05)
Nueve o diez archivos de `app/` (con B3, el servicio o el repositorio de auditoría), seis de `tests/`, los dos README
y un ADR. Sin migración, sin escribir dinero y sin
concurrencia: todo es lectura. Para el planificador:
- **Las fases justas,** de 5 archivos como mucho; se esperan cinco o seis: el detalle del turista; el detalle del admin,
  con sus pagos y su auditoría (en dos fases, si no cabe en una); la fila y la búsqueda del admin; los filtros de `mias`
  y el orden del admin; y los documentos. Sin parches dictados ni Anexos,
  sin mediciones en copia, sin mutantes y sin lista de propuestas: lo que David deba decidir va en una línea del
  "Resumen para aprobación".
- **Los nombres son tuyos** (las rutas, los parámetros, los DTO, los métodos).
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. La ronda es de solo lectura (`GET`),
  contra su PostgreSQL local; el guion lo escribe la sesión Mentor, y David lo corre con un comando. El plan dice qué
  tiene que mostrar: un id de 2**31 y uno de 2**63 en la ruta del detalle, 422 y no 500; el carácter nulo en `search`,
  422; la búsqueda sin mayúsculas ni acentos, por fragmento, sobre las cuentas que ya hay; los extremos del rango de
  `mias`; `all` y el orden por día del servicio, página a página, sin repetir ni saltar; y, de las reservas que ya
  tienen varias filas de pago, que el turista ve las que le tocan y el admin todas; y que las filas de auditoría del
  detalle de cada reserva son las mismas que da `GET /auditoria/` por su tipo y su id, en orden. Su constancia
  (`ronda-postgres.md`) se escribe en esa parada, antes de la fase de documentos.
- **Tests RED primero,** por caso. Del detalle: la reserva propia; la ajena y la que no existe, con el mismo código y el
  mismo cuerpo; un turista en la ruta del admin y un admin en la del turista, 403; sin token, 401; el id 0, el negativo,
  2**31 y 2**63, 422; el estado real de una `pending` vencida; una reserva sin pagos; una `confirmed` sembrada sin fila de
  pago; un rechazo y después una aprobación sobre la misma referencia; un pago por devolver sobre una reserva `expired`;
  y que el detalle no escribe (ni fila de auditoría ni cambio de estado). De la auditoría del detalle del admin: una
  reserva creada, rechazada y pagada trae sus filas y las de sus pagos, en orden, con su autor (la cédula o `system`);
  no trae las de otra reserva, las de los pagos de otra, ni las de un paquete o una cuenta con el mismo id; y el
  detalle del turista no trae ninguna. De la fila del admin: las claves exactas, con
  el nombre, el apellido, el correo, la cédula y `tourist_deleted_at`; la búsqueda por fragmento de nombre, de apellido y
  de correo, sin mayúsculas ni acentos; una cuenta en la papelera y una que ya no es de turista; `search` vacío, de 150 y
  de 151 caracteres, y con el carácter nulo; y combinada con `cedula`, `status` y un rango. De `mias`: cada extremo del
  rango solo y los dos, el invertido, el estado solo y con grupo, `all` con su orden y su página, y que sin parámetros
  responde lo de hoy. Del orden del admin: por defecto, lo de hoy; por día del servicio, con empates. Las rutas nuevas, en
  el inventario con su guard.
- **La cobertura no baja** de 99,50 % **y los tests no bajan** de 1780.
- **Documentos:** **ADR-0042,** con su texto **literal** en el plan: qué decide (B1 a B7 y C2, C5, C9 y C12), qué puntos
  de ADR-0031 cambia (el 4 y el 5) y cuáles deja, lo que queda declarado (la frase "error de autorización" del ERS; el
  orden de `upcoming` frente a "de la más reciente a la más antigua", `docs/ERS.md:227`; B5; C14; y que la aplicación
  muestra un pago por devolver que no puede devolver hasta BE-71) y sus alternativas (403 para la reserva ajena; solo el
  pago que confirmó; solo una de las dos referencias; ocultar a un admin el nombre y el correo de una cuenta que ya no es
  de turista; las filas de auditoría fuera del detalle, en `GET /auditoria/`, que era la recomendación de la sesión
  Mentor; el orden por día del servicio en BE-75). Las líneas de `README.md:332-334` y `README.es.md:329-331`. Y,
  como residual, el texto para la viñeta "Consultas de reservas" de `AGENTS.md` §3, que David lee y coloca la sesión
  Mentor.
- **Una sección corta "Lo que este ítem le pide al cliente":** las rutas del detalle, con sus campos y sus códigos (404
  para la ajena y para la que no existe), y las filas de auditoría que trae el del admin; los campos nuevos de la fila
  del admin y `search`; `date_from`, `date_to`,
  `status` y `all` en `mias`, y que sin `group` sigue rigiendo `upcoming`; el parámetro de orden; y que un parámetro mal
  formado que antes se ignoraba ahora responde 422.
- **Residuales:** el id fuera de rango en `POST /reservas/{id}/pagos` `(backlog BE-99)`; la hora de la pasarela y el monto
  que cobró, que no se guardan `(backlog BE-77)`; el listado de los pagos por devolver `(backlog BE-77)`; las filas de
  auditoría del detalle, que van sin página, y `timestamp`, que admite `NULL` `(backlog BE-30)`; y lo que SQLite no
  ve, que cubre la ronda.

### Fuera de este ítem
Quién canceló una reserva y por qué; la prueba de punta a punta; los conteos por paquete y el total de paquetes activos;
las visualizaciones; devolver un pago; guardar la hora o el monto de la pasarela; `ReservationResponse`, `POST /reservas/`
y las rutas de pago; índices nuevos; el cliente.
