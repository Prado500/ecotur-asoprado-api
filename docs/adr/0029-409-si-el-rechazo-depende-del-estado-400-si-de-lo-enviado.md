# ADR-0029 — Un rechazo que depende del estado del sistema responde 409; uno que depende de lo enviado, 400

- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70)
- **Propuesta:** Claude, `plan-redactor` (11 dic 2026), sobre la decisión B5 de David en la adenda de la verificación
  de BE-70 (11 dic, 10:02 y 10:53) y las propuestas P3 y P9 del plan
- **Ubicación en el repo:** `docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md`
- **Complementa:** ADR-0003 (un rechazo es una excepción de dominio y su código vive solo en `_DOMAIN_ERROR_STATUS`).
  No supersede ningún ADR.
- **Origen:** backlog BE-70; `docs/deuda/BE-70/verificacion.md` (adenda: B5, C3 y C10); `docs/deuda/BE-70/plan.md`
  (P3 y P9). Relación: ADR-0027 (su punto 6 clasifica de otro modo los rechazos de las rutas de paquetes; ver
  Consecuencias), ADR-0012 (401 y 403 los decide el guard), ADR-0028 (las reglas de una reserva).

## Contexto

ADR-0003 dice cómo viaja un rechazo, no qué código le toca. Hasta BE-70 casi toda regla rota salía 400
(`BusinessRuleViolationError`), dependiera de lo enviado o de lo guardado, y ADR-0027, punto 6, lo escribió así para
las franjas de un paquete. Crear una reserva trae rechazos de dos clases. Unos no los pasaría nunca la misma
petición: reservar para hoy, o a más de 365 días. Otros los pasaría la misma petición con otro estado del sistema: la
fecha la tiene otra reserva y queda libre si vence; el paquete inactivo se puede activar; la espera termina sola. El
cliente (FE-13) tiene que distinguirlos: en el primer caso corrige lo que envía; en el segundo, la misma petición
puede valer más tarde.

RFC 9110 define 409 como "the request could not be completed due to a conflict with the current state of the target
resource", usado "in situations where the user might be able to resolve the conflict and resubmit the request"
(§15.5.10), y 400 como "something that is perceived to be a client error" (§15.5.1).

## Decisión

1. **409 cuando el rechazo depende del estado del sistema y no de lo que se envía; 400 cuando lo que se envía viola
   una regla, esté como esté el sistema.** Lo fija quien crea la excepción, al registrarla en
   `_DOMAIN_ERROR_STATUS` (ADR-0003).
2. **Rige para las rutas que nacen desde BE-70 y para todo rechazo nuevo de una ruta existente.** No es retroactivo:
   ver el punto 5.
3. **En `POST /reservas/`:**
   - **409:** la fecha la tiene otra reserva viva (`DateAlreadyReservedError`); el paquete está inactivo, no
     ofrece la fecha o está mal formado (`PackageNotBookableError`); el turista tiene una reserva sin
     pagar (`PendingReservationExistsError`); el turista dejó vencer sin pagar las reservas que fija `Settings` en las
     horas que fija `Settings` (`UnpaidReservationsCooldownError`).
   - **400:** la fecha es hoy, pasada o posterior a hoy más 365 días (`BusinessRuleViolationError`). Un solo 400
     para la fecha que no cumple la antelación (punto 6).
   - **404:** el id no es de ningún paquete, o es de uno que está en la papelera: los dos reciben la misma
     respuesta, código y cuerpo (`NotFoundError`), porque el repositorio deja fuera la papelera por defecto, y la
     respuesta no deja ver qué ids existieron; un test lo comprueba. **401** sin token y **403** si quien llama
     no es turista (el guard, ADR-0012). **422** si el cuerpo está mal formado (el DTO).
4. **Ningún rechazo nombra a otra persona ni muestra datos de otra reserva.** El cuerpo es `{"detail": texto}`, y el
   texto dice qué regla rompe la petición, no quién tiene la fecha. Un test por rechazo lo comprueba.
5. **Lo que ya existe no cambia.** Respuestas anteriores a BE-70 que este criterio clasificaría distinto, medidas con
   `grep -rn "raise BusinessRuleViolationError" app/` (7 líneas antes de BE-70, todas 400) y el registro de
   `app/main.py`:
   - dependen solo de lo enviado, y coinciden: las tres de más de 10 imágenes (`tourist_services_service.py`);
   - dependen de lo guardado o de hoy, y serían 409: las tres de `check_availability` (el modo y las franjas que no
     van juntos; un día fuera del rango), que responden en `POST /servicios/`, `PUT /servicios/{id}` y
     `PATCH /servicios/{id}/activar` (ADR-0027, puntos 6 y 10), y `PATCH /servicios/{id}/recuperar` sobre un
     paquete que no está en la papelera, que tampoco envía nada;
   - los duplicados de correo y de cédula (`AlreadyExistsError` → 400): `(backlog BE-23)`.
   Cambiar cualquiera es un cambio de contrato con su propio ítem.
6. **Límite declarado: la antelación.** La regla lee `min_lead_days`, que es estado del paquete; con un paquete al
   que alguien pusiera 3 por SQL, una fecha a dos días se rechazaría por lo guardado y no por lo enviado. Ninguna ruta
   escribe esa columna y vale 1 en todos los paquetes (addendum de ADR-0002, punto 3), así que la fecha que no
   cumple la antelación responde 400. Si una ruta llega a escribirla, este punto se revisa.

## Consecuencias

- **ADR-0027, punto 6, y este ADR clasifican distinto** lo que depende de hoy o de lo guardado en las rutas de
  paquetes: allí 400, aquí sería 409. Este ADR no lo supersede: ADR-0027 sigue rigiendo esas rutas, y las dos
  clasificaciones conviven hasta un ítem que las alinee (sugerido en el plan de BE-70, Residuales). Quien lea los
  dos sabe cuál rige dónde: las rutas de paquetes, ADR-0027; las nacidas desde BE-70, este.
- Cuatro excepciones de dominio nuevas, las cuatro → 409, registradas en el mismo commit que las crea.
- El cliente distingue "corrige lo que envías" (400, 422) de "el estado no lo permite ahora" (409); el texto del
  `detail` no hace falta para decidir.
- Un test HTTP no puede distinguir dos 409 sin leer el texto (AGENTS §5): qué regla respondió lo comprueban los tests
  del servicio, por el tipo de la excepción.

## Alternativas consideradas

1. **400 para todo, como ADR-0027, punto 6.** No elegida (David, B5): el cliente no podría saber si reintentar.
2. **429 Too Many Requests para la espera.** RFC 6585, §4: "the user has sent too many requests in a given amount of
   time ('rate limiting')", y la respuesta "MAY include a Retry-After header". La espera no cuenta peticiones sino
   reservas que vencieron sin pagar: quien pide una sola vez y la recibe no envió demasiadas peticiones. No elegida:
   depende del estado (sus reservas vencidas) y termina sola, que es 409.
3. **Una lista cerrada de excepciones a la regla.** No elegida por David el 11 dic, al elegir P9 (a) del plan, la
   propuesta de la otra sesión Mentor: el ADR rige desde BE-70 y trae la lista medida como dato, no como promesa.
4. **Retroactivo: reclasificar ya las respuestas del punto 5.** No elegida: cambia el contrato de cuatro rutas de
   paquetes que BE-70 no pide.
5. **409 para un paquete en la papelera, como el inactivo** (`PackageNotBookableError`): la papelera se puede
   deshacer (`recuperar`), así que sería estado. No elegida por David el 11 dic (P3 del plan), por tres razones:
   `PUT`, `activar`, `desactivar` y `DELETE` ya responden 404 a un id en la papelera, y con 409 la ruta del turista
   diría más de ese paquete que las del admin; el 409 pide código de más (`include_deleted=True`) solo para
   distinguirlo, cuando el alcance por defecto del repositorio ya dice que un paquete en la papelera no se
   encuentra; y 409 para la papelera con 404 para el que nunca existió deja ver qué ids existieron.
6. **422 para una fecha fuera de rango.** No elegida: 422 queda para lo que el DTO rechaza por su forma (ADR-0027,
   punto 6); una fecha bien escrita que no se puede reservar la juzga el servicio, que conoce hoy.

## Evidencia

- Medido en copias del repositorio (plan de BE-70, "Qué medí y qué no"): los códigos de cada rechazo, uno por test, y
  que ningún cuerpo trae la cédula, el correo ni el nombre de otro turista; el `grep` del punto 5 antes y después de
  BE-70 (7 y 9 líneas: las dos nuevas son la antelación y el horizonte, 400).
- RFC 9110, §15.5.1, §15.5.5 y §15.5.10 (https://www.rfc-editor.org/rfc/rfc9110), y RFC 6585, §4
  (https://www.rfc-editor.org/rfc/rfc6585), leídos enteros el 11 dic 2026.

---

## Addendum — 24 dic 2026 (David, al aprobar el plan de BE-92; bitácora `2026-12-24`)

**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 24 dic 2026, en la adenda de la
verificación de BE-92, y lo confirmó al aprobar su plan. Empieza en la línea horizontal de arriba y termina en la línea
que dice "Fin del addendum". Nada de lo que hay por encima de esa línea horizontal cambia con él.

Hace la revisión que pide el punto 6 ("Si una ruta llega a escribirla, este punto se revisa"). No cambia la decisión: los
puntos 3 y 6 siguen respondiendo 400.

1. **Ya hay rutas que escriben `min_lead_days`:** el alta y la edición de un paquete (ADR-0038). La razón del punto 6,
   "ninguna ruta escribe esa columna y vale 1 en todos los paquetes", deja de ser cierta.
2. **La fecha que no cumple la antelación sigue respondiendo 400,** a sabiendas de que puede depender del paquete y no solo
   de lo enviado. Es la excepción que el punto 6 ya declaraba. Si pasa a 409 lo decide `(backlog BE-83)`, con su ADR.

*Fin del addendum del 24 dic 2026.*
