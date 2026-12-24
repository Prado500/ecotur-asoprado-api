# PLAN — BE-92: Configurar la antelación mínima de un paquete en su alta y su edición

> Fuente: `docs/deuda/BE-92/verificacion.md` (confirmada; **rige su adenda del 24 dic** donde difiera del resto).
> Base: `2353859`, rama `item/be92`. **Estado: propuesto, sin aprobar.** Nada se ejecuta hasta que David apruebe.
> Calibre chico (adenda, D): sin mediciones propias; lo medido que se cita es de la verificación.

## Resumen para aprobación

El alta y la edición de un paquete reciben `min_lead_days` (de 1 a 365), lo auditan, y todas las respuestas de un paquete
lo muestran. Una petición que lo envía y dejaría el paquete sin ningún día reservable se rechaza. Tres fases: campo,
regla, documentos. Sin migración, rutas nuevas ni cambio que rompa el contrato. **Riesgo principal:** el punto 5.
**No se toca:** la regla que juzga una reserva, el pago, las reservas vivas, el horizonte ni la cuenta por días.

**Lo que confirmas al aprobar** (1 a 4 constan como decididas por ti en la adenda, B1 a B4; el encargo de este plan las
daba por no respondidas, y en la 1 proponía lo contrario):

1. **Reservar sin cumplir la antelación sigue en 400** (B1), con un addendum a ADR-0029. *Alternativa, la del encargo:*
   409 para un día posterior a hoy y anterior a la antelación, y 400 para hoy y el pasado. Es lo que pide la regla general
   de ADR-0029, pero invierte sus puntos 3 y 6: no cabe en un addendum (ADR-0009, punto 3). ADR-0038 los superaría en
   parte, y habría una fase más: `check_reservation_day`, su test (`tests/test_availability_rules.py:192-196`), uno por
   HTTP, los README y un commit con `!`.
2. **Tope de 365, solo en el DTO** (B2). *Alternativa:* también en la base; añade migración, `CHECK`,
   `tests/test_models_schema.py` y una parada tuya contra PostgreSQL.
3. **Subir la antelación respeta las reservas vivas** (B3); ya ocurre, y un test lo fija. *Alternativa:* listarlas en la
   respuesta de la edición; añade una fase en `reservation_service.py` y cambia qué significa `reservations_left_outside`.
4. **Opcional en el alta, 1 por defecto** (B4). *Alternativa:* obligatorio; commit con `!` y cambian todos los cuerpos de
   alta de los tests y los README.
5. **La regla nueva** (B5; el cómo lo eligió la sesión Mentor y espera tu visto bueno): 400 a la petición que **envía** el
   campo y deja el paquete sin días reservables. Tiene un filo: si el formulario del cliente reenvía el paquete entero,
   corregir la descripción de un paquete con sus fechas ya pasadas dará 400 aunque nadie toque la antelación. *Alternativa:*
   juzgar en la edición solo si el valor cambia; es una condición y un test en la fase B. La recomiendo si el cliente
   reenvía todo, y eso no lo sé: no leí el cliente.
6. **Ese 400 contradice la letra de ADR-0029, punto 2** (todo rechazo nuevo que depende del estado es 409). Propongo
   mantenerlo, igual que los demás rechazos de esas rutas (ADR-0027, punto 6), y que ADR-0038 supere ese punto solo para
   este caso. *Alternativa:* 409 aquí, con dos códigos en la misma ruta para la misma clase de error.

## Objetivo y decisiones bloqueadas

Que un admin fije la antelación mínima de un paquete por la API, la vea y quede auditada (HU-07, criterio 4).

1. Entero de 1 a 365; fuera de rango, 422. En el alta, sin él se guarda 1; `null` es 422 en el alta y en la edición.
2. En la edición va con `NoExplicitNull` (ADR-0020); en las dos clases de salida, sin validadores (A9).
3. `check_reservation_day` conserva su excepción y su código. Las reservas vivas no se tocan.
4. La regla nueva solo juzga la petición que envía el campo, y responde 400 con `BusinessRuleViolationError`.
5. El 422 nombra el campo "antelación mínima". Ningún commit lleva `!`. Ninguna fase tiene parada de David.

## Análisis del redactor

- **El campo basta para guardar y auditar.** `create_tourist_package` y `update_package_details` copian el DTO con
  `model_dump` y `changed_fields` (`app/services/tourist_services_service.py:83-111` y `:333-338`); la verificación lo midió.
- **La regla reutiliza la definición que ya existe:** no hay día reservable si `open_days` sobre `bookable_span`, sin
  reservas, sale vacío. Así el rechazo y el calendario público no pueden discrepar. Si la fecha está ocupada no
  cuenta: la regla mira lo que el paquete ofrece.
- **Cómo se sabe si el alta envió el campo:** con el valor por defecto, `min_lead_days` siempre vale algo; lo dice
  `model_fields_set`. En la edición basta `is not None`, porque `null` ya es 422.
- **Orden:** B depende de A (lee el campo del DTO); C describe lo que A y B dejan. Los docstrings de B citan ADR-0038, que
  se escribe en C: las tres fases van en el mismo PR.
- **Tests que congelan algo:** 10 casos en 5 funciones afirman conjuntos exactos de claves y se ajustan en A.
  `test_create_a_single_date_today` fija que hoy se puede abrir sin enviar el campo, y **no cambia**.
- **ADR-0028 (`:42`, "hoy, 1 en todos") no necesita addendum:** da el valor de su fecha y su regla no cambia.

## Regla de alcance

**Sí:** el campo en los DTO, su etiqueta, la regla del punto 5, los README, ADR-0038 y el addendum de ADR-0029.
**No:** migraciones, `app/models/`, `offers_day`, `reservations_left_outside`, el pago, `activar`, contar en horas, mostrar la
primera fecha reservable, `AGENTS.md`, `docs/CONTEXT.md` y `docs/backlog.md` (los actualiza la sesión Mentor al cerrar).

## Fases

### Fase A — El campo entra, sale y se audita
- **Archivos (4):** `app/schemas/service.py`, `app/main.py`, `tests/test_package_availability.py`, `tests/test_services.py`
- **Cambios exactos:**
  - Constante de módulo `MAX_LEAD_DAYS = 365`, con un comentario: es el horizonte de ADR-0027 y el último valor que deja un
    día reservable.
  - `ServiceCreate`: `min_lead_days: int = Field(default=1, ge=1, le=MAX_LEAD_DAYS, description=…)`.
  - `ServiceUpdate`: `min_lead_days: Annotated[int | None, NoExplicitNull] = Field(None, ge=1, le=MAX_LEAD_DAYS)`.
  - `ServiceListResponse` y `ServiceDetailResponse`: `min_lead_days: int`, después de `availability_windows`.
  - `field_dict`: `"min_lead_days": "antelación mínima"`.
- **Tests (RED primero),** en `tests/test_package_availability.py`; `_stored_package` gana `min_lead_days: int = 1`:
  - Alta con 5: 201; 5 en la respuesta, en la base y en la fila `CREATE`. Sin el campo: 1 en los tres sitios.
  - Alta en `always` con 365: 201 (borde).
  - Alta con `0`, `366`, `null` y `"x"`: 422, `raw_field` es `min_lead_days`, y no se guarda nada.
  - Edición de 1 a 7: 200, 7 en la respuesta y una fila `{"min_lead_days": {"old": 1, "new": 7}}`; repetir 7 no deja otra.
    Después, `GET /servicios/{id}/disponibilidad` empieza en hoy más 7.
  - Edición con `0`, `366` y `null`: 422, el valor guardado no cambia y no hay fila.
  - Edición sin el campo, sobre un paquete con 7: sigue en 7.
  - Un paquete con 400 escrito por SQL se lee en `GET /servicios/` con 200 (A9).
  - Con una reserva `pending` a 5 días, subir a 10: 200, `reservations_left_outside` vacía y la reserva igual. (Con el campo
    ausente solo falla por la respuesta: fija lo que ya pasa.)
  - Ajustes: la clave en `DETAIL_KEYS` y en `LIST_RESPONSE_KEYS`, y `"min_lead_days": 1` en la fila `CREATE` exacta de
    `test_create_package_promotes_temporal_url`. Ninguna aserción se debilita.
- **Criterio de aceptación:** los tests nuevos fallaron antes del cambio y pasan después; compuerta en verde.
- **Fuera de alcance de esta fase:** la regla del paquete sin días reservables; docstrings de `availability_rules.py`.
- **Commit:** `feat(services): let admins set the minimum lead time of a package`
  ```text
  tourist_services.min_lead_days was read by the reservation rules, but no
  route wrote or showed it: only SQL could change it (BE-92, HU-07).

  - schemas: optional on create, 1 by default; explicit null refused on
    update (ADR-0020); 1 to 365, the last value that leaves a bookable day;
    shown in every package answer, without input rules (A9).
  - main: the 422 names the field in Spanish.
  - tests: the exact key sets and the CREATE row gain the field.
  ```

### Fase B — Una antelación que deja el paquete sin días reservables se rechaza
- **Archivos (4):** `app/services/availability_rules.py`, `app/services/tourist_services_service.py`,
  `tests/test_availability_rules.py`, `tests/test_package_availability.py`
- **Cambios exactos:**
  - `check_lead_time(mode: AvailabilityMode, windows: Sequence[Span], today: date, min_lead_days: int) -> None`: lanza
    `BusinessRuleViolationError` si `open_days` da una lista vacía sobre todo `bookable_span(today, min_lead_days)`, sin
    días ocupados. Mensaje: `"Con esa antelación mínima el paquete se queda sin fechas para reservar. Amplíe sus fechas o
    baje la antelación."`
  - Alta: tras `check_availability` y antes de tocar imágenes, si `"min_lead_days" in package_data.model_fields_set`.
  - Edición: tras `check_availability` y antes de cualquier cambio, si `update_data.min_lead_days is not None`, con el modo
    y las franjas con que el paquete quedaría. Las dos comprobaciones usan el mismo `today`.
  - Docstrings: `Raises` del alta y de la edición; y en `check_reservation_day`, la frase "no route writes it, so it is 1 in
    every package (ADR-0029)" pasa a decir que la fija un admin y vale 1 si nadie lo hace (ADR-0038).
- **Tests (RED primero),** con hoy en 15 dic 2026:
  - Unitarios, acepta: `always` con 365; una franja que termina justo en hoy más la antelación; una que empieza en el
    horizonte, con 365.
  - Unitarios, rechaza: 1 al 5 de enero con 30; una franja que termina un día antes de hoy más la antelación; una entera
    después del horizonte; solo hoy, con 1.
  - Alta, en la parametrización de `test_create_that_breaks_an_availability_rule_is_400_before_any_image_moves`: 1 al 5 de
    enero con 30, y solo hoy con 1 explícito.
  - Edición, en la de `test_update_that_breaks_an_availability_rule_is_400_and_changes_nothing`: `{"min_lead_days": 30}` sobre
    5 al 10 de enero; y la misma antelación sobre `always`, pasando a `date_ranges` con esa franja. El test gana la
    aserción de que `min_lead_days` sigue en 1.
  - Edición, acepta: antelación 30 y franja ampliada hasta el 20 de enero en la misma petición, 200; `{"party_size": 6}` sobre un
    paquete con 30 y franja del 5 al 10 de enero, 200 (sin el campo no se juzga).
- **Criterio de aceptación:** cada rechazo es 400, no guarda nada, no deja fila ni llama al CDN; ningún test existente de
  `check_reservation_day` cambia; compuerta en verde.
- **Fuera de alcance de esta fase:** `activar`, `recuperar`, y toda petición que no envía el campo.
- **Commit:** `feat(services): refuse a lead time that leaves no bookable day`
  ```text
  With the lead time open to admins, a package could keep windows that all
  end before its first bookable day: on sale, and impossible to book.

  - availability_rules: check_lead_time asks the public calendar's own
    functions, so the refusal and the calendar cannot disagree.
  - tourist_services_service: create and update run it before any change or
    CDN call, only when the request sends the field. It answers 400, as the
    other rules of these routes (ADR-0027, ADR-0038).
  ```

### Fase C — Los documentos dicen lo que la API hace
- **Archivos (4):** `docs/adr/0038-la-antelacion-minima-de-un-paquete-se-configura.md`,
  `docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md`, `README.md`, `README.es.md`
- **Cambios exactos:**
  - ADR-0038: Texto 1, con `<fecha>` por la de aprobación. ADR-0029: la línea **Estado** y el addendum del Texto 2.
  - Los dos README, cuerpo de ejemplo de `/servicios/`: `"min_lead_days": 3,` después de `party_size`.
  - Al final del párrafo que empieza por `availability_mode`:
    - EN: "`min_lead_days` is optional: how many days ahead a tourist must book, from 1 to 365; without it, a new package
      gets 1. A request that sends it and leaves the package with no day to book answers 400 (ADR-0038)."
    - ES: "`min_lead_days` es opcional: con cuántos días de antelación hay que reservar, de 1 a 365; sin él, un paquete nuevo
      queda en 1. Una petición que lo envía y deja el paquete sin ningún día reservable responde 400 (ADR-0038)."
  - En el párrafo de `POST /reservas/`: "lead time (1 day)" pasa a "lead time (`min_lead_days`)", y "antelación del paquete
    (1 día)" a "antelación del paquete (`min_lead_days`)".
- **Tests:** ninguno; es solo documentación. La comprueban los comandos 3, 5 y 7 de la verificación final.
- **Criterio de aceptación:** los textos son los de este plan; por encima del addendum, ADR-0029 solo cambia en su línea
  Estado; compuerta en verde.
- **Fuera de alcance de esta fase:** ADR-0002, ADR-0027 y ADR-0028; `docs/ERS.md`.
- **Commit:** `docs(services): record the configurable lead time in ADR-0038`
  ```text
  ADR-0038 owns the new rules: the range, the default, the null, the live
  reservations that are kept and the refusal of a lead time with no
  bookable day. ADR-0029 asked for a review if a route came to write the
  column: its addendum keeps the 400, now on purpose.
  ```

## Texto 1 — ADR-0038
```markdown
# ADR-0038 — La antelación mínima de un paquete la fija un admin, y la petición que la fija le deja algún día reservable

- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-92)
- **Propuesta:** Claude, `plan-redactor` (24 dic 2026), sobre las decisiones de David en la adenda de la verificación de
  BE-92 (24 dic)
- **Ubicación en el repo:** `docs/adr/0038-la-antelacion-minima-de-un-paquete-se-configura.md`
- **Supersede parcialmente:** ADR-0029, punto 2, solo para el rechazo del punto 4 de este ADR: responde 400 y no 409.
- **Origen:** backlog BE-92; HU-07, criterio 4 (`docs/ERS.md`). Relación: ADR-0002 (la columna y su mínimo), ADR-0020
  (`null`), ADR-0021 (auditoría), ADR-0027 (las reglas de las franjas), ADR-0028 (qué fecha se reserva), ADR-0029 y su
  addendum (el código de una reserva que no cumple la antelación).

## Contexto

`tourist_services.min_lead_days` existe desde BE-19, vale 1 si nadie dice otra cosa, y la leen la creación de una reserva y
el calendario público. Ninguna ruta la escribía ni la mostraba: solo cambiaba por SQL. El ERS pide que se configure.
Abrirla trae dos problemas: un valor enorme hace fallar el cálculo de fechas, y uno mayor que lo que falta para la última
franja deja a la venta un paquete que nadie puede reservar.

## Decisión

1. **`min_lead_days` se recibe en `POST /servicios/` y `PUT /servicios/{id}`,** y sale en todas las respuestas de un paquete. Es
   un entero de 1 a 365; fuera de rango, 422. 365 es el último valor que deja un día reservable, porque una reserva se
   hace como mucho a 365 días. El tope vive en el DTO; el mínimo, también en la base.
2. **En el alta es opcional y vale 1 si no llega.** En la edición, ausente significa "no cambia". Un `null` explícito es 422 en
   las dos (ADR-0020). Se audita como cualquier otro campo (ADR-0021).
3. **Subirla no toca las reservas vivas.** Quien reservó con la antelación anterior conserva su reserva y la puede pagar; la
   edición no las lista en `reservations_left_outside`, porque el paquete sigue ofreciendo su fecha.
4. **La petición que envía `min_lead_days` se rechaza si deja el paquete sin ningún día reservable:** ninguno de los que ofrece,
   con el modo y las franjas con que quedaría, entre hoy más la antelación y hoy más 365. Responde 400
   (`BusinessRuleViolationError`), antes de cualquier cambio o llamada al CDN. No cuenta si un día ya está reservado.
   La petición que no envía el campo no se juzga: hoy se puede seguir abriendo (ADR-0027, punto 4).

## Consecuencias

- El cambio de contrato es aditivo: quien no envía el campo no nota nada, salvo una clave más en las respuestas.
- Un paquete en `always` nunca cae en el punto 4, porque el tope es 365.
- **Límites declarados.** Reenviar el mismo valor también se juzga: el cliente lo envía solo cuando el admin lo cambia. Recortar
  las franjas sin enviar el campo, o el paso de los días, pueden dejar un paquete sin días reservables, como antes. Por
  SQL se puede superar el tope.
- El rechazo del punto 4 depende de hoy y de lo guardado, y responde 400 como los demás de esas rutas (ADR-0027, punto 6).
  Se alinea con ellos en `(backlog BE-83)`.

## Alternativas consideradas

1. **Obligatorio en el alta, como el modo.** No elegida por David: el ERS habla de un valor por defecto.
2. **El tope también en la base.** No elegida por David: pide una migración, y el DTO cubre la única vía de la aplicación.
3. **409 para el rechazo del punto 4.** No elegida: la misma ruta daría dos códigos a la misma clase de error.
4. **Aceptar el paquete sin días reservables, o solo avisar.** No elegida: quedaría a la venta sin poder reservarse.

## Evidencia

- `docs/deuda/BE-92/verificacion.md`: el fallo con un valor enorme (rincón 1), el último valor útil (rincón 2) y las reservas
  vivas que no cambian (rincón 3), medidos en una copia del repositorio.
```

## Texto 2 — ADR-0029
La línea Estado queda así:
```markdown
- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70). **Superado parcialmente por ADR-0038**
  (<fecha>): el punto 2, solo para el rechazo de una antelación que deja un paquete sin días reservables. El resto sigue
  vigente.
```
Al final del archivo:
```markdown

---

## Addendum — <fecha> (David, al aprobar el plan de BE-92; bitácora `2026-12-24`)

**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 24 dic 2026, en la adenda de la
verificación de BE-92, y lo confirmó al aprobar su plan. Empieza en la línea horizontal de arriba y termina en la línea
que dice "Fin del addendum". Nada de lo que hay por encima de esa línea horizontal cambia con él (la nota de la línea
Estado es de ADR-0038).

Hace la revisión que pide el punto 6 ("Si una ruta llega a escribirla, este punto se revisa"). No cambia la decisión: los
puntos 3 y 6 siguen respondiendo 400.

1. **Ya hay rutas que escriben `min_lead_days`:** el alta y la edición de un paquete (ADR-0038). La razón del punto 6,
   "ninguna ruta escribe esa columna y vale 1 en todos los paquetes", deja de ser cierta.
2. **La fecha que no cumple la antelación sigue respondiendo 400,** a sabiendas de que puede depender del paquete y no solo
   de lo enviado. Es la excepción que el punto 6 ya declaraba. Si pasa a 409 lo decide `(backlog BE-83)`, con su ADR.

*Fin del addendum del <fecha>.*
```

## Lo que este ítem le pide al cliente
- `min_lead_days`, entero de 1 a 365, opcional en el alta (sin él, 1) y en la edición. Fuera de rango o `null`, 422.
- Sale en todas las respuestas de un paquete: alta, edición, papelera y los dos listados.
- En la edición, enviarlo **solo si el admin lo cambió** (punto 5 del resumen).
- Fijar una antelación que deja el paquete sin días reservables: 400, con un `detail` para mostrarle al admin.
- Reservar una fecha que no cumple la antelación sigue respondiendo 400.

## Verificación final
```bash
# 1. El campo en las dos clases de entrada y las dos de salida → 4
grep -c "min_lead_days:" app/schemas/service.py
# 2. La frase falsa ya no está → sin salida
grep -rn "no route writes it" app --include=*.py
# 3. Los README ya no dicen que es 1 día → sin salida
grep -nE "lead time \(1 day\)|antelación del paquete \(1 día\)" README.md README.es.md
# 4. Etiqueta del 422 → 1
grep -c '"min_lead_days": "antelación mínima"' app/main.py
# 5. Cuerpo de ejemplo → 1 en cada README
grep -c '"min_lead_days": 3,' README.md README.es.md
# 6. La regla: su definición y sus dos llamadas → 3 líneas
grep -rn "check_lead_time(" app --include=*.py
# 7. ADR nuevo y addendum → el archivo; 1; y sin salida (ninguna <fecha> sin poner)
ls docs/adr/0038-*.md
grep -c "^## Addendum" docs/adr/0029-*.md
grep -n "<fecha>" docs/adr/0029-*.md docs/adr/0038-*.md
# 8. Lo que no se toca → sin salida
git diff --name-only 2353859 HEAD -- alembic app/models app/core app/services/reservation_service.py app/services/payment_service.py
# 9. Compuerta → código 0 y cobertura de 99,39 % o más
./venv/Scripts/python.exe scripts/check.py
```

## Residuales
- **`(backlog BE-83)`** (nota de la sesión Mentor al cerrar): suma a su lista el 400 de `check_reservation_day` por antelación y
  el de `check_lead_time`.
- **El tope vive solo en el DTO:** por SQL se supera, y un valor enorme hace fallar el calendario y la reserva (rincón 1).
  Es así desde antes. Sin fila propuesta.
- **`AGENTS.md` §3** no tiene línea para ADR-0038. Ningún agente la escribe; David decide si la añade en el PR.

## Referencias
- Pydantic · 2.12.5 · `model_fields_set`, los campos que la petición trajo (vía Context7):
  https://github.com/pydantic/pydantic/blob/v2.12.5/docs/concepts/models.md
