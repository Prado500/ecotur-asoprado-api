# PLAN — BE-92: Configurar la antelación mínima de un paquete en su alta y su edición

> Fuente: `docs/deuda/BE-92/verificacion.md` (confirmada; **rigen sus dos adendas del 24 dic**, y la
> segunda sobre la primera).
> Base: `2353859`, rama `item/be92`. **Estado: aprobado por David el 24 dic 2026 (15:58), con la enmienda E1** (al final). Se ejecuta encadenado.
> Calibre chico (adenda, D): sin mediciones propias; lo medido que se cita es de la verificación.

## Qué cambió respecto al plan anterior (`50fa5d9`)

1. **La edición juzga la regla nueva solo si la antelación cambia** (F1). Test nuevo: reenviar la misma, sobre un paquete ya sin
   días reservables, da 200. Fuera del bloque para el cliente el "solo si el admin lo cambió".
2. **El rechazo nuevo es 409, con una excepción propia,** `NoBookableDayLeftError` (F2). Cambian los README, el bloque para
   el cliente y el commit de la regla; sus tests por HTTP van en funciones propias, porque las que iban a ampliarse afirman 400.
3. **Una fase más, la B,** para la excepción y su registro: con la regla serían siete archivos. La regla pasa a ser la C y
   los documentos, la D.
4. **Un test ata los dos 365** (F3), en la fase A, que en lo demás no cambia.
5. **ADR-0038 ya no supera a ADR-0029:** cambian su punto 4, sus "Límites declarados", la consecuencia de los dos códigos y la
   alternativa 3; su línea Propuesta cita las dos adendas. De ADR-0029 solo cambia el addendum, sin su paréntesis (F2, F4).
6. **Verificación final:** el comando 7 comprueba que ADR-0029 no pierde ninguna línea; el 8 deja cambiar
   `app/core/exceptions.py`; el 10, nuevo, que la excepción está registrada con 409.
7. **Residual de `(backlog BE-83)`:** ya no suma el rechazo nuevo, que nace en 409.

## Resumen para aprobación

El alta y la edición de un paquete reciben `min_lead_days` (de 1 a 365), lo auditan, y todas las respuestas de un paquete
lo muestran. Un alta que lo envía, o una edición que lo cambia, se rechaza con 409 si dejaría el paquete sin ningún día
reservable. Cuatro fases: campo, excepción, regla, documentos. Sin migración, rutas nuevas ni cambio que rompa el contrato.
**Riesgo principal:** `POST` y `PUT` de `/servicios/` dan 400 en sus reglas anteriores y 409 en esta, hasta `(backlog BE-83)`.
**No se toca:** la regla que juzga una reserva, el pago, las reservas vivas, el horizonte ni la cuenta por días.

**Lo que confirmas al aprobar** (solo lo nuevo; lo demás ya lo decidiste en las dos adendas):

1. **El nombre `NoBookableDayLeftError`:** dice cómo quedaría el paquete, sin ningún día reservable, y no se confunde con
   `PackageNotBookableError`, que habla de reservar una fecha.
2. **Dos frases de ADR-0038 que redacté yo** a partir de F2: la última de sus consecuencias y la razón de su alternativa 3.
3. **Una frase de los README, por decidir.** E1 la conserva salvo el código, y con F1 queda imprecisa: dice que se rechaza la
   petición que lo "envía", pero reenviar el mismo valor en una edición da 200. El plan la lleva como pide E1. *Propongo*
   "sets it" por "sends it" y "lo fija" por "lo envía"; si lo quieres, dilo al aprobar.

## Objetivo y decisiones bloqueadas

Que un admin fije la antelación mínima de un paquete por la API, la vea y quede auditada (HU-07, criterio 4).

1. Entero de 1 a 365; fuera de rango, 422. En el alta, sin él se guarda 1; `null` es 422 en el alta y en la edición.
2. En la edición va con `NoExplicitNull` (ADR-0020); en las dos clases de salida, sin validadores (A9).
3. `check_reservation_day` conserva su excepción y su código. Las reservas vivas no se tocan.
4. La regla nueva solo juzga el alta que envía el campo y la edición que lo cambia, y responde 409 con
   `NoBookableDayLeftError`.
5. El 422 nombra el campo "antelación mínima". Ningún commit lleva `!`. Ninguna fase tiene parada de David.

## Análisis del redactor

- **El campo basta para guardar y auditar.** `create_tourist_package` y `update_package_details` copian el DTO con
  `model_dump` y `changed_fields` (`app/services/tourist_services_service.py:83-111` y `:333-338`); la verificación lo midió.
- **La regla reutiliza la definición que ya existe:** no hay día reservable si `open_days` sobre `bookable_span`, sin
  reservas, sale vacío. Así el rechazo y el calendario público no pueden discrepar. Si la fecha está ocupada no
  cuenta: la regla mira lo que el paquete ofrece.
- **Cómo se sabe si el alta envió el campo:** con el valor por defecto, `min_lead_days` siempre vale algo; lo dice
  `model_fields_set`. En la edición, `is not None` (`null` ya es 422) y distinto del guardado, leído antes de cambiar nada.
- **Orden:** C depende de A (lee el campo del DTO) y de B (lanza su excepción); D describe lo que dejan. Los docstrings de B y
  de C citan ADR-0038, que se escribe en D: las cuatro fases van en el mismo PR.
- **Tests que congelan algo:** 10 casos en 5 funciones afirman conjuntos exactos de claves y se ajustan en A.
  `test_create_a_single_date_today` fija que hoy se puede abrir sin enviar el campo, y **no cambia**.
- **ADR-0028 (`:42`, "hoy, 1 en todos") no necesita addendum:** da el valor de su fecha y su regla no cambia.

## Regla de alcance

**Sí:** el campo en los DTO, su etiqueta, la regla nueva con su excepción, los README, ADR-0038 y el addendum de ADR-0029.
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
  - `MAX_LEAD_DAYS` y `OFFER_HORIZON_DAYS` (`app/services/availability_rules.py:18`) valen lo mismo: los schemas no pueden importar
    de los servicios (`pyproject.toml:133-138`), y nada más los mantiene iguales.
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

### Fase B — La excepción del rechazo nuevo
- **Archivos (3):** `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`
- **Cambios exactos:**
  - `NoBookableDayLeftError(DomainError)`, con la forma de sus vecinas. Su docstring dice: la lanza el alta o la edición que fija
    una antelación con la que el paquete no ofrece ningún día reservable; depende de hoy y de las fechas del paquete, así
    que es 409 (ADR-0029, ADR-0038); y no es `PackageNotBookableError`, que rechaza reservar una fecha.
  - `_DOMAIN_ERROR_STATUS`: `NoBookableDayLeftError: status.HTTP_409_CONFLICT`, en el grupo de ADR-0029.
- **Tests (RED primero):** el caso `(NoBookableDayLeftError("no day left"), 409)` en
  `test_known_domain_errors_map_to_documented_status`.
- **Criterio de aceptación:** el caso falló antes y pasa después; compuerta en verde.
- **Fuera de alcance de esta fase:** lanzarla; cambiar el código de cualquier otra excepción.
- **Commit:** `feat(services): add the domain error of a lead time with no bookable day`
  ```text
  A lead time can leave a package with no day to book. That refusal
  depends on today and on the dates of the package, so it is a 409
  (ADR-0029, point 2), and no existing error says it:
  BusinessRuleViolationError is a 400, and PackageNotBookableError is
  about booking one date.

  - exceptions: NoBookableDayLeftError; the next commit raises it.
  - main: registered as 409, so it never falls back to 500.
  ```

### Fase C — Una antelación que deja el paquete sin días reservables se rechaza
- **Archivos (4):** `app/services/availability_rules.py`, `app/services/tourist_services_service.py`,
  `tests/test_availability_rules.py`, `tests/test_package_availability.py`
- **Cambios exactos:**
  - `check_lead_time(mode: AvailabilityMode, windows: Sequence[Span], today: date, min_lead_days: int) -> None`: lanza
    `NoBookableDayLeftError` si `open_days` da una lista vacía sobre todo `bookable_span(today, min_lead_days)`, sin
    días ocupados. Mensaje: `"Con esa antelación mínima el paquete se queda sin fechas para reservar. Amplíe sus fechas o
    baje la antelación."`
  - Alta: tras `check_availability` y antes de tocar imágenes, si `"min_lead_days" in package_data.model_fields_set`.
  - Edición: tras `check_availability` y antes de cualquier cambio, si `update_data.min_lead_days` no es `None` y es distinto de
    `service.min_lead_days`, con el modo y las franjas con que el paquete quedaría. Las dos comprobaciones usan el mismo `today`.
  - Docstrings: `Raises` del alta y de la edición; y en `check_reservation_day`, la frase "no route writes it, so it is 1 in
    every package (ADR-0029)" pasa a decir que la fija un admin y vale 1 si nadie lo hace (ADR-0038).
- **Tests (RED primero),** con hoy en 15 dic 2026:
  - Unitarios, acepta: `always` con 365; una franja que termina justo en hoy más la antelación; una que empieza en el
    horizonte, con 365.
  - Unitarios, rechaza: 1 al 5 de enero con 30; una franja que termina un día antes de hoy más la antelación; una entera
    después del horizonte; solo hoy, con 1.
  - Alta, en un test propio (el parametrizado de las reglas de ADR-0027 afirma 400 y no cambia): 1 al 5 de enero con 30, y
    solo hoy con 1 explícito; 409.
  - Edición, en otro test propio, por la misma razón: `{"min_lead_days": 30}` sobre 5 al 10 de enero; y la misma antelación
    sobre `always`, pasando a `date_ranges` con esa franja; 409, y `min_lead_days` sigue en 1.
  - Edición, acepta: antelación 30 y franja ampliada hasta el 20 de enero en la misma petición, 200; `{"party_size": 6}` sobre un
    paquete con 30 y franja del 5 al 10 de enero, 200 (sin el campo no se juzga); y `{"min_lead_days": 30, "party_size": 6}` sobre
    ese mismo paquete, 200, con `party_size` como único cambio en la fila (sin cambiar la antelación tampoco se juzga).
- **Criterio de aceptación:** cada rechazo es 409, no guarda nada, no deja fila ni llama al CDN; ningún test existente de
  `check_reservation_day` cambia; compuerta en verde.
- **Fuera de alcance de esta fase:** `activar`, `recuperar`, y toda petición que no envía el campo o que, en la
  edición, reenvía el valor guardado.
- **Commit:** `feat(services): refuse a lead time that leaves no bookable day`
  ```text
  With the lead time open to admins, a package could keep windows that all
  end before its first bookable day: on sale, and impossible to book.

  - availability_rules: check_lead_time asks the public calendar's own
    functions, so the refusal and the calendar cannot disagree.
  - tourist_services_service: create runs it when the request sends the
    field, and update when the value changes, before any change or CDN call.
    It answers 409 (ADR-0029, ADR-0038); the earlier rules of these routes
    stay on 400 (ADR-0027).
  ```

### Fase D — Los documentos dicen lo que la API hace
- **Archivos (4):** `docs/adr/0038-la-antelacion-minima-de-un-paquete-se-configura.md`,
  `docs/adr/0029-409-si-el-rechazo-depende-del-estado-400-si-de-lo-enviado.md`, `README.md`, `README.es.md`
- **Cambios exactos:**
  - ADR-0038: Texto 1, con `<fecha>` por la de aprobación. ADR-0029: el addendum del Texto 2, y nada más.
  - Los dos README, cuerpo de ejemplo de `/servicios/`: `"min_lead_days": 3,` después de `party_size`.
  - Al final del párrafo que empieza por `availability_mode`:
    - EN: "`min_lead_days` is optional: how many days ahead a tourist must book, from 1 to 365; without it, a new package
      gets 1. A request that sets it and leaves the package with no day to book answers 409 (ADR-0038)."
    - ES: "`min_lead_days` es opcional: con cuántos días de antelación hay que reservar, de 1 a 365; sin él, un paquete nuevo
      queda en 1. Una petición que lo fija y deja el paquete sin ningún día reservable responde 409 (ADR-0038)."
  - En el párrafo de `POST /reservas/`: "lead time (1 day)" pasa a "lead time (`min_lead_days`)", y "antelación del paquete
    (1 día)" a "antelación del paquete (`min_lead_days`)".
- **Tests:** ninguno; es solo documentación. La comprueban los comandos 3, 5 y 7 de la verificación final.
- **Criterio de aceptación:** los textos son los de este plan; por encima del addendum, ADR-0029 no cambia; compuerta
  en verde.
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
- **Propuesta:** Claude, `plan-redactor` (24 dic 2026), sobre las decisiones de David en las dos adendas de la verificación
  de BE-92 (24 dic)
- **Ubicación en el repo:** `docs/adr/0038-la-antelacion-minima-de-un-paquete-se-configura.md`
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
4. **La petición que fija la antelación se rechaza si deja el paquete sin ningún día reservable:** ninguno de los que ofrece,
   con el modo y las franjas con que quedaría, entre hoy más la antelación y hoy más 365. En el alta se juzga si la
   petición envía `min_lead_days`; en la edición, si lo envía con un valor distinto del guardado. Responde 409
   (`NoBookableDayLeftError`), antes de cualquier cambio o llamada al CDN. No cuenta si un día ya está reservado. La
   petición que no la fija no se juzga: hoy se puede seguir abriendo (ADR-0027, punto 4).

## Consecuencias

- El cambio de contrato es aditivo: quien no envía el campo no nota nada, salvo una clave más en las respuestas.
- Un paquete en `always` nunca cae en el punto 4, porque el tope es 365.
- **Límites declarados.** Reenviar el mismo valor no se juzga: un formulario que reenvía el paquete entero no tropieza con esta
  regla. Recortar las franjas sin cambiar la antelación, o el paso de los días, pueden dejar un paquete sin días
  reservables, como antes. Por SQL se puede superar el tope.
- `POST /servicios/` y `PUT /servicios/{id}` responden 400 a sus reglas anteriores (ADR-0027, punto 6) y 409 a esta (ADR-0029,
  punto 2), hasta `(backlog BE-83)`.

## Alternativas consideradas

1. **Obligatorio en el alta, como el modo.** No elegida por David: el ERS habla de un valor por defecto.
2. **El tope también en la base.** No elegida por David: pide una migración, y el DTO cubre la única vía de la aplicación.
3. **400, como las demás reglas de esas rutas.** No elegida por David: ADR-0029, punto 2, pide 409 para todo rechazo nuevo de
   una ruta existente.
4. **Aceptar el paquete sin días reservables, o solo avisar.** No elegida: quedaría a la venta sin poder reservarse.

## Evidencia

- `docs/deuda/BE-92/verificacion.md`: el fallo con un valor enorme (rincón 1), el último valor útil (rincón 2) y las reservas
  vivas que no cambian (rincón 3), medidos en una copia del repositorio.
```

## Texto 2 — ADR-0029
Al final del archivo:
```markdown

---

## Addendum — <fecha> (David, al aprobar el plan de BE-92; bitácora `2026-12-24`)

**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 24 dic 2026, en la adenda de la
verificación de BE-92, y lo confirmó al aprobar su plan. Empieza en la línea horizontal de arriba y termina en la línea
que dice "Fin del addendum". Nada de lo que hay por encima de esa línea horizontal cambia con él.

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
- En la edición puede reenviarse siempre: con el mismo valor no se juzga.
- Fijar una antelación que deja el paquete sin días reservables: 409, con un `detail` para mostrarle al admin.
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
# 7. ADR nuevo y addendum → el archivo; 1; sin salida (ninguna <fecha> sin poner); y 0 en la segunda columna (nada quitado)
ls docs/adr/0038-*.md
grep -c "^## Addendum" docs/adr/0029-*.md
grep -n "<fecha>" docs/adr/0029-*.md docs/adr/0038-*.md
git diff --numstat 2353859 HEAD -- docs/adr/0029-*.md
# 8. Lo que no se toca (de app/core solo cambia exceptions.py) → sin salida
git diff --name-only 2353859 HEAD -- alembic app/models app/core ':!app/core/exceptions.py' app/services/reservation_service.py app/services/payment_service.py
# 9. Compuerta → código 0 y cobertura de 99,39 % o más
./venv/Scripts/python.exe scripts/check.py
# 10. La excepción nueva, registrada con 409 → 1
grep -c "NoBookableDayLeftError: status.HTTP_409_CONFLICT" app/main.py
```

## Residuales
- **`(backlog BE-83)`** (nota de la sesión Mentor al cerrar): suma a su lista el 400 de `check_reservation_day` por antelación.
  El rechazo nuevo no entra: nace en 409.
- **El tope vive solo en el DTO:** por SQL se supera, y un valor enorme hace fallar el calendario y la reserva (rincón 1).
  Es así desde antes. Sin fila propuesta.
- **`AGENTS.md` §3** no tiene línea para ADR-0038. Ningún agente la escribe; David decide si la añade en el PR.

## Referencias
- Pydantic · 2.12.5 · `model_fields_set`, los campos que la petición trajo (vía Context7):
  https://github.com/pydantic/pydantic/blob/v2.12.5/docs/concepts/models.md

## Enmiendas aprobadas

### E1 — Aprobación de David (24 dic 2026, 15:58; escrita por la sesión Mentor a las 15:59)

- **Frase literal de David (15:58):** "apruebo". Responde a la pregunta de la sesión Mentor: "¿Apruebas el plan con el
  nombre `NoBookableDayLeftError`, las dos frases y "lo fija" en los README?"
- **Qué aprueba:** el plan rehecho a las 15:15 (`md5` del archivo que entregó el planificador:
  `e45f9ac23d7d152b3581dd1ef05476bd`), con sus cuatro fases; y con él, **ADR-0038, aceptado el 24 dic 2026,** y el
  addendum de ADR-0029. Donde los Textos 1 y 2 dicen `<fecha>`, se escribe `24 dic 2026`.
- **Confirmado por David, de "Lo que confirmas al aprobar":** el nombre `NoBookableDayLeftError`; las dos frases de
  ADR-0038 que redactó el planificador (su última consecuencia y la razón de su alternativa 3); y la propuesta 3.
- **Único cambio al texto que entregó el planificador, hecho en sitio en la fase D** (la propuesta 3): en la frase
  nueva de los README, "sends it" pasa a "sets it" y "lo envía" a "lo fija", porque reenviar el mismo valor en una
  edición no se juzga (Adenda 2, F1). Además, la línea de estado de la cabecera.
- **No vuelve al planificador:** no mueve fases, archivos, tests ni comandos de la "Verificación final".
- **Cómo se ejecuta:** encadenado, con `/implementar-item BE-92`. Los hallazgos opcionales no se resuelven durante la
  corrida: los resuelven David y la sesión Mentor al final, uno por uno, antes del PR.
- **Para el auditor de cada fase (calibre chico, adenda de la verificación, D):** tu protocolo tal cual, que es la
  compuerta, el plan contra el diff y, en la última fase, la "Verificación final". Sin mutantes ni mediciones en una
  copia: este ítem no los pide.
- **Contraste de la sesión Mentor, de lectura:** el plan entero y su diferencia contra el de las 14:41 (`50fa5d9`):
  cambia solo lo que nombra la Adenda 2. Comprobado contra el repositorio que el test donde entra la excepción existe
  (`tests/test_domain_error_handler.py:60`). No ejecutó nada.

### E2 — El opcional de la fase C (24 dic 2026, 16:52; escrita por la sesión Mentor a las 16:53)

- **El hallazgo** (`gaps.md`, auditoría de la fase C): el docstring de `tests/test_availability_rules.py:175` decía "with
  the lead time of 1 day every package has", y desde la fase A un admin puede cambiar la antelación. El test no cambia
  lo que comprueba. El ejecutor lo declaró y no lo tocó, porque el plan pedía no tocar los tests de
  `check_reservation_day`.
- **Frase literal de David (16:52):** "ok, corregirlo". La otra opción que se le nombró: "Dejarlo".
- **El cambio, una línea:** ese docstring pasa a decir "with a lead time of 1 day, the default, tomorrow is open." (89
  columnas). Lo colocó la sesión Mentor con esa autorización, y va en un commit propio de David.
- **Es posterior a la última auditoría:** nadie repitió la compuerta después de él; la corre el CI del PR. Ningún
  comando de la "Verificación final" lo mira.
- Fue el único opcional de las cuatro auditorías. La corrida encadenada no resolvió ninguno, como pide su comando.
