# ADR-0009 — Addenda a ADR aceptados: qué son, qué pueden cambiar y cuándo son un ADR nuevo

- **Estado:** aceptado
- **Propuesta:** David (condición puesta el 30 oct al aceptar el primer addendum) · **Aprobada:** David (1 nov 2026)
- **Fecha de la decisión:** 2026-11-01 · **Fecha de registro:** 2026-11-01
- **Ubicación en el repo:** `docs/adr/0009-addenda-a-adr-aceptados.md`
- **Relación:** `docs/CONTEXT.md` §0 (regla operativa; este ADR posee la decisión) · ADR-0008 (los dos addenda que
  motivan la regla, 30 oct y 1 nov) · bitácoras `2026-10-30` (condición) y `2026-11-01` (segundo uso).

## Contexto

El 30 oct se decidió, como frase en CONTEXT §0 y no como ADR, que un ADR aceptado no se edita: se supersede o recibe
un addendum fechado. La condición de esa decisión fue explícita: "si el addendum se usa una segunda vez, ese día se
escribe el ADR que la formalice". El segundo uso es hoy (ADR-0008, addendum del 1 nov: cómo se cumple su punto 6 tras
AF-01). Una regla usada dos veces sin ADR es una convención que vive en la memoria de quien la aplicó.

## Decisión

1. **Un addendum es una sección fechada y firmada al final del ADR** (`## Addendum — D mmm AAAA (quién)`), que cita la
   bitácora del día. El texto anterior del ADR no se toca; si un punto y el addendum difieren, rige el addendum.
2. **Puede:** aclarar un punto ambiguo; corregir una omisión; afinar un criterio; decir **cómo** se cumple un punto
   (mecanismo, herramienta, momento) sin alterar **qué** se decidió.
3. **No puede:** cambiar la decisión; borrar o invertir un punto; ampliar el alcance a casos que el ADR no cubría;
   contradecir otro ADR. Cualquiera de esas cosas es un ADR nuevo que supersede al anterior (estado "superseded por
   ADR-NNNN" en el viejo).
4. **Señal de alarma:** un ADR con tres addenda es un ADR cuya decisión probablemente cambió; el tercero obliga a
   revisar si procede superseder antes de escribirlo.
5. La bitácora del día menciona el addendum; el ADR lo posee. CONTEXT §0 conserva la frase operativa citando este ADR.

## Alternativas consideradas

- **Editar el ADR en sitio.** Rechazada: rompe la inmutabilidad que hace citable a un ADR (una cita a "ADR-0008 punto 6"
  tiene que significar siempre lo mismo).
- **Un ADR nuevo por cada afinamiento.** Rechazada: multiplica documentos cortos que superseden sin cambiar nada de
  fondo; el lector pierde el hilo de la decisión.

## Consecuencias

- Las sesiones pueden afinar un ADR el mismo día de aplicarlo sin reabrir la decisión (es lo que pasó dos veces con
  ADR-0008), con un formato fijo que `scripts/check_docs.py` podría verificar más adelante (encabezado y cita a la bitácora).
- Coste: distinguir "cómo" de "qué" exige juicio; en caso de duda, es ADR nuevo.

---

## Addendum — 1 dic 2026 (David, sesión Mentor; bitácora `2026-12-01`)

**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 1 dic 2026, al revisar
el addendum que el plan de BE-19 dictaba para ADR-0002. Empieza en la línea horizontal de arriba y termina en la
línea que dice "Fin del addendum". Nada de lo que hay por encima de esa línea horizontal cambia con él.

Dice cómo se cumple el punto 1 de la decisión ("un addendum es una sección fechada y firmada al final del ADR"). No
cambia lo que un addendum puede y no puede hacer (puntos 2 y 3). Si el punto 1 y este addendum difieren, rige el
addendum.

Desde hoy, todo addendum se delimita así, para que quien lea un ADR distinga sin dudar el texto que se aceptó de lo
que se le añadió después:

1. **Una línea horizontal (`---`) antes del título,** con una línea en blanco delante.
2. **El título de siempre:** `## Addendum — D mmm AAAA (quién; bitácora AAAA-MM-DD)`.
3. **Un primer párrafo que lo declara:** que es un addendum y no texto original del ADR; quién lo decidió, cuándo y
   en qué ocasión (el plan, la revisión o la conversación de la que sale); dónde empieza y dónde termina; y que nada
   de lo que hay por encima cambia con él.
4. **Qué hace:** qué punto aclara, corrige o dice cómo se cumple, y que no cambia la decisión (punto 2).
5. **Una última línea:** `*Fin del addendum del D mmm AAAA.*`
6. **Lo que el ADR no trataba no va en un addendum** (punto 3): si al escribirlo aparece una regla nueva, sale a un
   ADR propio y el addendum lo nombra. Primer caso: el addendum de ADR-0002 y ADR-0026, del mismo día.

Los addenda anteriores a hoy (dos en ADR-0008 y uno en ADR-0012, ADR-0013 y ADR-0018) no se reescriben: llevan el
título fechado y firmado del punto 1 y se leen con él. Razón de David: sin una delimitación explícita, un addendum
es una simple adición al ADR, y un ADR aceptado no se modifica: recibe un addendum o se supersede.

*Fin del addendum del 1 dic 2026.*
