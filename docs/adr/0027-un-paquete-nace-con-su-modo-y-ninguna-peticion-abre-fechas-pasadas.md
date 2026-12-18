# ADR-0027 — Un paquete nace con el modo y las franjas que elige quien lo crea, y ninguna petición abre una fecha pasada

- **Estado:** aceptado (David, 7 dic 2026, al aprobar el plan de BE-73). **Superado parcialmente por ADR-0033**
  (17 dic 2026): la frase del punto 1 que deja el valor por defecto de la columna, y lo que dice de ese valor su
  línea "Supersede parcialmente". El resto sigue vigente.
- **Propuesta:** Claude, `plan-redactor` (5 dic 2026, enmendada dos veces el 7 dic), sobre la adenda de David a la
  verificación de BE-73 (4 dic, 17:03, 17:31 y 18:01), su Adenda 2 (5 dic, 17:20 a 19:04; 7 dic, 11:07 a 11:37) y su
  Adenda 3 (7 dic, 12:34 a 13:42)
- **Ubicación en el repo:** `docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md`
- **Supersede parcialmente:** ADR-0026, en su punto 1 ("un paquete nuevo nace en `date_ranges` y sin franjas"). Siguen
  vigentes sus puntos 2, 3 y 4 y el valor por defecto de la columna, `date_ranges`.
- **Origen:** backlog BE-73; `docs/deuda/BE-73/verificacion.md` (veredicto; adenda, decisiones 1 a 11; Adenda 2,
  decisiones sobre P1 a P10; Adenda 3, P11 y P12); `docs/deuda/BE-73/plan.md`. Relación: ADR-0002 y su addendum (el
  punto 4 describe la base, que sigue admitiendo franjas solapadas), ADR-0009 (punto 3: cambiar una decisión es un ADR
  nuevo), ADR-0003 (una regla rota es una excepción de dominio que traduce el handler), ADR-0020 (`null` explícito),
  ADR-0021 (la auditoría registra lo que cambió), ADR-0025 (cambio de contrato).

## Contexto

ADR-0026 decidió que un paquete nuevo nace en `date_ranges` y sin franjas, sin poder reservarse hasta que alguien
registre sus fechas, y BE-19 dejó la columna y la tabla sin ninguna ruta que las escriba. BE-73 es esa ruta: el alta y
la edición de un paquete (`POST` y `PUT /servicios`) reciben el modo y las franjas. Al decidirlo con casos delante,
David cambió el punto de partida: "dejar que un paquete se cree 'por defecto' es asumir algo que tal vez el admin o
gerente no pidió. Una API es un contrato" (decisión 2). Un paquete se reserva como mucho una vez por día (ADR-0002),
así que dos franjas sobre las mismas fechas no tienen sentido (decisión 3), y nadie puede reservar una fecha pasada
(decisión 5). La edición trae un caso que el alta no tiene: una franja guardada que ya empezó. Rechazarla por empezar
en el pasado impediría reenviarla o recortarla; aceptarla sin más permitiría abrir fechas pasadas (decisión 11).

## Decisión

1. **Quien crea un paquete elige su modo, y en `date_ranges` registra al menos una franja en la misma petición.**
   `availability_mode` es obligatorio en `POST /servicios/`. Un paquete en `always` no lleva franjas y uno en
   `date_ranges` lleva al menos una. El valor por defecto de la columna, `date_ranges`, se queda: solo lo recibe una
   fila insertada por SQL sin modo.
2. **`always` y las franjas no conviven.** Una petición que nombra `always` borra las franjas del paquete, y una que
   trae franjas con `always` se rechaza. Ninguna edición deja un paquete en `date_ranges` sin franjas ni en `always`
   con franjas.
3. **Dos franjas de un paquete no comparten ningún día:** se rechazan, no se funden. Dos franjas seguidas (una
   termina el 20 y la otra empieza el 21) no comparten día. La base sigue admitiendo franjas solapadas (addendum de
   ADR-0002, punto 4): esta regla vive en la aplicación.
4. **Ninguna petición abre un día anterior a hoy ni posterior a hoy más 365 días.** Hoy es la fecha de Colombia
   (UTC−5 fijo; el país no tiene horario de verano). Solo se juzgan los días que la petición añade a los que el
   paquete ya ofrece: una franja guardada que ya empezó se puede reenviar igual, recortar o estirar hacia el futuro, y
   no se puede estirar hacia el pasado. En un alta no hay nada guardado, así que todos sus días son nuevos. Hoy se
   puede abrir: la antelación mínima (`min_lead_days`) impide reservarlo, no ofrecerlo.
5. **La lista de franjas se edita de una sola forma:** el `PUT /servicios/{id}` trae la lista completa como debe
   quedar y reemplaza la guardada; no hay rutas para añadir o quitar una franja. Sin la clave, las franjas no cambian;
   `null` es 422 (ADR-0020); `[]` deja el paquete sin franjas, lo que solo vale en `always`. Un paquete lleva como
   mucho 366 franjas: una fecha suelta por cada día que una petición puede abrir.
6. **Las reglas se comprueban antes de cualquier cambio o llamada al CDN.** Las de forma (una franja que termina
   antes de empezar, dos que comparten un día, más de 366, el modo ausente o desconocido) las rechaza el DTO con 422.
   Las que dependen de hoy o de lo guardado (el modo y las franjas que no van juntos, un día fuera del rango) las
   rechaza el servicio con `BusinessRuleViolationError`, que responde 400 (ADR-0003); no hay excepción nueva. Toda
   edición se comprueba, nombre o no el modo y las franjas: ninguna deja un paquete que no cumple estas reglas, y uno
   que no las cumple no se edita en nada mientras la petición no lo deje válido. Uno en `always` con franjas no se
   repara solo: lo deja válido una petición que envía `[]`, nombra `always` o lo pasa a `date_ranges` sin abrir días
   fuera del rango del punto 4.
7. **Auditoría (ADR-0021).** La fila `CREATE` registra el modo y las franjas guardadas. Una edición que cambia las
   franjas registra la lista anterior y la nueva, por primer día; las mismas franjas en otro orden no son un cambio.
8. **Recortar una franja no toca ninguna reserva** y responde solo con el paquete. Decir qué reservas quedaron en
   fechas que ya no se ofrecen es de `(backlog BE-70)`; hasta entonces, esto es provisional.
9. **El modo y las franjas se ven en todas las respuestas de un paquete:** el alta, la edición, la papelera y los dos
   listados (el catálogo público y "por activar"), las franjas por primer día. Como el `PUT` reemplaza la lista, quien
   edita la lee donde la edita.
10. **Un paquete que no cumple estas reglas no se activa.** `PATCH /servicios/{id}/activar` responde 400
    (`BusinessRuleViolationError`) a un paquete en `date_ranges` sin franjas o en `always` con franjas, también si ya
    está activo, y no cambia nada ni deja fila de auditoría. Activar no abre ningún día, así que el punto 4 no lo
    juzga. `desactivar`, la papelera y `recuperar` no comprueban nada.

## Consecuencias

- **Cambio de contrato:** un `POST /servicios/` sin `availability_mode` recibe 422, un `PUT /servicios/{id}` que no
  deja el paquete válido recibe 400 aunque no nombre el modo ni las franjas, y un `PATCH /servicios/{id}/activar`
  sobre un paquete que no cumple las reglas recibe 400. Los dos commits llevan `!` (ADR-0025).
  El cliente ya no crea paquetes contra `develop` desde el PR #111 `(backlog FE-21)`; ahora tiene que enviar también
  el modo y, en `date_ranges`, las franjas. Las respuestas del alta, de la edición, de la papelera y de los dos
  listados llevan `availability_mode` y `availability_windows`; cada listado hace una consulta más, la de las franjas.
- Un paquete mal formado, en `date_ranges` sin franjas o en `always` con franjas (después de BE-73 solo lo deja una
  fila escrita por SQL), no se edita en nada mientras la petición no lo deje válido, y no se activa. El 7 dic la base
  local de David y la de `develop` no tenían ninguno en `date_ranges` sin franjas; si apareciera, David lo borra
  (bitácora `2026-12-07`).
- **Límites (Adenda 3).** Comprueban el modo y las franjas `POST /servicios/`, `PUT /servicios/{id}` y
  `PATCH /servicios/{id}/activar`; `desactivar`, la papelera (`DELETE /servicios/{id}`) y `recuperar` no comprueban
  nada: retirar un paquete mal formado se permite, y recuperarlo lo deja inactivo, en "por activar". Leer nunca
  falla: el DTO de salida no vuelve a aplicar reglas (backlog A9), así que un paquete mal formado no tumba el catálogo,
  y uno insertado por SQL ya activo sigue en él. Que no se pueda reservar es de `(backlog BE-70)`; que la base
  rechace un `INSERT` sin modo es `(backlog BE-81)`; las dos reglas que cruzan tablas pedirían un disparador de
  PostgreSQL que la suite sobre SQLite no vería.
- Con el tope de 365 días, quien quiera ofrecer un paquete más allá de un año vuelve a editarlo cuando se acerque la
  fecha.
- "Hoy" es UTC−5 fijo, como en `scripts/check_docs.py`: no hace falta una base de zonas horarias, que Windows no trae
  sin el paquete `tzdata`, y `tzdata` no es dependencia del proyecto. Si Colombia volviera a tener horario de verano,
  este punto se revisa.
- Una franja solapada insertada por SQL se muestra tal cual; reenviarla en un `PUT` da 422.
- Para cambiar la lista, el cliente envía también las franjas que se quedan: el `PUT` reemplaza, no añade.

## Alternativas consideradas

1. **Modo y franjas opcionales en el alta, con `date_ranges` por defecto** (recomendación de la sesión Mentor).
   Rechazada por David (decisión 2).
2. **Fundir dos franjas que se pisan.** Rechazada por David (decisión 3).
3. **Una ruta `POST` propia para añadir franjas.** Rechazada por David (decisión 11): no resuelve recortar una
   franja a medias y añade rutas.
4. **Aceptar franjas que empiezan en el pasado.** Rechazada por David (decisión 11): reabre la decisión 5.
5. **Declarar la regla para que la bloquee el cliente.** Rechazada por David (decisión 11): el contrato es la API.
6. **Juzgar cada franja entera: aceptar una que empezó en el pasado solo si llega idéntica a una guardada**, como la
   regla conservadora de KEP-4008, que ignora un error en un campo que no cambió. No elegida: rechaza un recorte, que
   la decisión 11 acepta, porque una franja recortada ya no es idéntica.
7. **Sin tope hacia el futuro.** No elegida: un año mal escrito (2062 por 2026) dejaría un paquete a la venta
   durante décadas. Booking.com también pone un tope.
8. **`ZoneInfo("America/Bogota")`.** No elegida: en Windows pide `tzdata`, que no es dependencia del proyecto.
9. **Una excepción de dominio nueva para las franjas, o 409.** No elegida: `BusinessRuleViolationError` ya significa
   "una regla de negocio rechaza la petición" y responde 400 en todo el proyecto (ADR-0003). RFC 9110 sugiere 409 o 415
   cuando la representación de un `PUT` no es coherente con el recurso; el proyecto no usa 409 para reglas de negocio.
10. **Una restricción `EXCLUDE USING gist` en la base contra los solapes.** No elegida, como en BE-19 (su P4): pide la
    extensión `btree_gist` y la suite, que corre en SQLite, no la vería.
11. **Comprobar solo la edición que nombra el modo o las franjas**, para que los paquetes en `date_ranges` sin franjas
    se pudieran seguir editando (P6 a del plan). Rechazada por David (5 dic): no quiere una excepción a su propia regla
    por paquetes de prueba; que esos paquetes los borra él lo dijo el 7 dic.
12. **El modo y las franjas solo en las respuestas del alta, la edición y la papelera** (P9 a del plan). Rechazada por
    David (5 dic): los listados son donde el cliente pinta el catálogo y las columnas de administración, y un admin
    tiene que ver las franjas "en el mismo sitio donde se editan las fechas".
13. **`activar` sin comprobar nada** (P11 a del plan): solo el `PUT` comprobaba, y un paquete en `date_ranges` sin
    franjas e inactivo se publicaba con 200, sin ningún día reservable. Rechazada por David (7 dic): ante datos escritos
    a mano en la base contra las reglas, un fallo ruidoso "en el sitio que hace sentido".
14. **Que cualquier edición repare un paquete en `always` con franjas borrándolas** (P12 a del plan): un
    `PUT {"party_size": 6}` respondía 200 y borraba las franjas, con su fila. Rechazada por David (7 dic): es la
    extensión de su P6 (b); un paquete mal formado no devuelve 200 a una edición que no lo corrige, y con (a) los dos
    estados mal formados se trataban distinto.

## Evidencia

- `docs/deuda/BE-73/plan.md`, medido por `plan-redactor` en copias del repositorio (5 dic 2026, y de nuevo el 7 dic
  con sus dos enmiendas): la compuerta pasa de 912 a 992 tests y la cobertura de 98,78 % a 98,89 %. Los cinco
  casos de la tabla de la decisión 11 son tests unitarios de las reglas y tests de `POST` y `PUT /servicios`, con hoy
  fijado en el 15 dic 2026. Los mutantes de las fases B a E están en el plan.
- Fuentes leídas por `plan-redactor` el 5 dic 2026, en la página entera:
  - Kubernetes, KEP-4008 "CRD Validation Ratcheting" (https://www.kubernetes.dev/resources/keps/4008/): "allows
    updates to custom resources that fail validation to succeed if the validation errors were on unchanged
    keypaths"; y, para las listas que cambian como una unidad, "the ratcheting rules do not apply to values nested
    inside atomic lists and maps". La comparación por días de la decisión 4 es lo que el KEP no hace dentro de una
    lista así.
  - RFC 9110, sección 9.3.4 (https://www.rfc-editor.org/rfc/rfc9110#section-9.3.4): "The PUT method requests that
    the state of the target resource be created or replaced with the state defined by the representation enclosed
    in the request message content", y "An origin server SHOULD verify that the PUT representation is consistent
    with its configured constraints for the target resource".
  - Booking.com, API de disponibilidad (https://developers.booking.com/connectivity/docs/b_xml-availability.md):
    admite fechas "from 1 day in the past (follows Central European Time (CET) timezone) and up to 5 years in
    future", recomienda "Provide availability for at least 12 months ahead" y "Send only changes, not full
    refreshes": trabaja por fechas, no reemplazando una lista. Sus errores de fechas que se pisan
    (`PRICE_DATES_OVERLAP`, `ADDITIONAL_GUEST_PRICE_DATES_OVERLAP`, en
    https://developers.booking.com/connectivity/docs/b_xml-availability-troubleshooting.md) son de precios, no de
    disponibilidad.
