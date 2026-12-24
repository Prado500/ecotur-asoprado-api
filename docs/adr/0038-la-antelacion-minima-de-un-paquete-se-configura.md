# ADR-0038 — La antelación mínima de un paquete la fija un admin, y la petición que la fija le deja algún día reservable

- **Estado:** aceptado (David, 24 dic 2026, al aprobar el plan de BE-92)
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
