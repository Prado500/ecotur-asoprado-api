# Gaps — BE-72

## Auditoría Fase A — 2026-12-30
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `f0269f0` con el árbol limpio:

- **Compuerta:** código 0; 2000 passed (línea base, 2000: la fase no añade tests, como dice el plan); cobertura 99,55 % (igual); 4 contratos KEPT; ruff y
  mypy, 0 errores, también por separado en los tres `.py` de la fase.
- **Commit `e820812`:** asunto y cuerpo iguales a los del plan; toca solo los cinco archivos de la fase.
- **Textos:** la frase nueva de la regla 2 y la regla 4 son, carácter a carácter, las del plan; las reglas 1 y 3 no cambian. La huella del texto servido,
  calculada aparte, es `91fc5836…1238f9`, la de E1. La línea de `borrador-1` en `PUBLISHED_TERMS` no se toca.
- **C16:** en `app/services/reservation_service.py` solo cambia el texto del 409.
- **RED repetido** en una copia fuera del repositorio, con el texto nuevo y la versión vieja: 1 failed, 3 passed, y falla
  `test_the_current_text_is_the_one_its_version_published`. Con la versión nueva: 4 passed.
- **"Verificación final" del plan:** no toca todavía (la última fase es la H). De sus puntos, los que ya se pueden mirar dan lo esperado: 3, las dos líneas
  de hoy; 5, 7, 9 y 12, sin salida; y del 6, la parte de los términos.
- **`progress.json`:** hash real, `current_target` en `Fase_B`, `last_handoff` al día y `edit_rules` intacto.
- **Límite ya declarado, no es un hallazgo:** hasta la fase F, los términos y el 409 hablan de una cancelación que no tiene ruta. Es el orden que aprobó el
  plan, y las ocho fases van en el mismo PR. La regla 3 sigue nombrando la pasarela: es el residual 7.

## Auditoría Fase B — 2026-12-30
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `2588a93` con el árbol limpio:

- **Compuerta:** código 0; 2000 passed (línea base, 2000: la fase no añade tests, como dice el plan); cobertura 99,55 % (igual); 4 contratos KEPT; ruff y
  mypy, 0 errores, también por separado en los dos `.py` de la fase.
- **Commit `5b19538`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase.
- **Texto:** el punto 3 es, carácter a carácter, el del plan y el de E1; los otros nueve no cambian. La huella del texto servido, calculada aparte, es
  `9298bd1a…6f2c2f`, la del plan. Las líneas de `borrador-1` y `borrador-2` en `PUBLISHED_POLICIES` no se tocan.
- **README:** los dos llevan `borrador-3` en `accepted_privacy_policy_version`, y nada más cambia en ellos.
- **RED repetido** en una copia fuera del repositorio, con el texto nuevo y la versión vieja: 1 failed, 3 passed, y falla
  `test_the_current_text_is_the_one_its_version_published`. Con la versión nueva: 4 passed.
- **Criterio de aceptación:** la base todavía no guarda ninguna devolución (`refund_amount`, `refunded_at` y `refund_receipt`, sin salida en `app` y `alembic`).
- **"Verificación final" del plan:** no toca todavía (la última fase es la H). De sus puntos, los que ya se pueden mirar dan lo esperado: 3, las dos líneas
  de hoy; 4, 5, 7, 9 y 12, sin salida; y el 6, entero.
- **`progress.json`:** hash real, `current_target` en `Fase_C`, `last_handoff` al día y `edit_rules` intacto.

## Auditoría Fase C — 2026-12-30
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `278ce19` con el árbol limpio:

- **Compuerta:** código 0; 2014 passed (línea base, 2000: los 14 nuevos son los de la migración); cobertura 99,55 % (igual); 4 contratos KEPT; ruff y
  mypy, 0 errores, también por separado en los cuatro `.py` de la fase.
- **Commit `1c9661b`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase.
- **Columnas y `CHECK`:** las tres columnas, con el tipo del plan y sin `nullable=` en el modelo; los cuatro `CHECK`, con el nombre y la condición de la tabla
  del plan, iguales en el modelo y en la migración. El docstring dice que no son `refund_due`. Ningún índice nuevo.
- **Migración:** detrás de `b96e4a2d7c15`, con `batch_alter_table`; no llena ninguna fila; `downgrade` quita los cuatro `CHECK` y las tres columnas.
  `alembic heads`: `b72f1c9e4a60`, una sola cabeza.
- **Tests:** están todos los que pide el plan: columnas vacías y filas iguales, los dos índices parciales con su `WHERE` al subir y al bajar, el SQL para
  PostgreSQL sin rehacer la tabla, los seis rechazos (cada uno por el nombre de su `CHECK`) y los tres casos admitidos. En `tests/test_models_schema.py` solo
  se añaden líneas.
- **RED repetido** en una copia fuera del repositorio, con el modelo de `069cc91` y sin la migración: 4 failed, 23 passed, 12 errors. Con la fase, y
  `tests/test_migration_chain.py` añadido: 40 passed.
- **Fuera de alcance:** nadie escribe ni lee las columnas en `app/`, fuera del modelo.
- **"Verificación final" del plan:** no toca todavía (la última fase es la H). De sus puntos, los que se miraron dan lo esperado: 3, las dos líneas de hoy;
  4, 5, 7, 9 y 12, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_D`, `last_handoff` al día y `edit_rules` intacto.
- **Límite ya declarado, no es un hallazgo:** la migración no se ha corrido contra PostgreSQL, tampoco en esta auditoría; solo se comprobó el SQL que Alembic
  escribe para él. Es el punto 1 de la ronda, después de la fase G.

## Auditoría Fase D — 2026-12-30
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `c197dfe` con el árbol limpio:

- **Compuerta:** código 0; 2030 passed (línea base, 2000; en la fase C, 2014: los 16 nuevos son de esta fase); cobertura 99,56 % (línea base, 99,55 %);
  4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los cinco `.py` de la fase.
- **Commit `5992edc`:** asunto y cuerpo iguales a los del plan; toca solo los cinco archivos de la fase.
- **La regla:** `refund_if_cancelled` es pura y da lo que dicta el plan, y coincide con la regla 2 de los términos. `stage_cancellation` guarda el cero como
  vacío, audita con `changed_fields` antes de escribir, y no bloquea ni confirma.
- **La excepción:** `CancellationConflictError` está en `_DOMAIN_ERROR_STATUS`, con 409, y las dos etiquetas del 422 llevan el texto del plan.
- **Tests:** están todos los que pide el plan, con los instantes en UTC. Uno más comprueba que la escritura no confirma.
- **RED repetido** en una copia fuera del repositorio, sin el módulo y con `exceptions.py` y `main.py` de `5af4165`: los dos archivos de tests fallan al
  importar. Con la fase: 38 passed. Y seis cambios a mano en la regla (el límite, el corte, la zona horaria, `live`, el cero y el estado pagado) hacen
  fallar, cada uno, al menos un test.
- **Criterio de aceptación:** en `app/`, fuera de los términos, el 80 % y las 36 horas salen una vez cada uno, en este módulo; ningún test usa la hora real.
- **Fuera de alcance:** nadie llama a la regla en `app/`, y no hay rutas nuevas.
- **"Verificación final" del plan:** no toca todavía (la última fase es la H). De sus puntos, los que se miraron dan lo esperado: 2, una línea; 3, las dos
  líneas de hoy; 4, 5, 7, 9 y 12, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_E`, `last_handoff` al día y `edit_rules` intacto.
- **Límite ya declarado, no es un hallazgo:** las dos etiquetas del 422 no tienen test, porque ninguna ruta recibe esos campos hasta las fases F y G. El plan
  no pide uno.

## Auditoría Fase E — 2026-12-30
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `7104bfd` con el árbol limpio:

- **Compuerta:** código 0; 2050 passed (línea base, 2000; en la fase D, 2030: los 20 nuevos son de esta fase); cobertura 99,57 % (línea base, 99,55 %);
  4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los cinco `.py` de la fase.
- **Commit `d9bfa45`:** asunto y cuerpo iguales a los del plan; toca solo los cinco archivos de la fase.
- **`cancel_own`:** toma la hora una vez, bloquea con `lock` y comprueba en el orden del plan: existe y es suya, se puede cancelar, y el valor es el que leyó.
  Usa `refund_if_cancelled` y `stage_cancellation` de la fase D, y confirma con `UnitOfWork`.
- **`mark_refunded`:** bloquea, rechaza lo que pide el plan, escribe la hora y el comprobante con una fila `UPDATE` del admin, y confirma.
- **`refund_pending`:** se resuelve en la consulta, dentro de `_in_status`: cancelada, con `refund_amount` y sin `refunded_at`.
- **Tests:** están todos los que pide el plan. En los ya existentes, solo cambia la lista de valores del contrato, que gana `refund_pending`.
- **RED repetido** en una copia fuera del repositorio, con `app/` de `ae22543`: 21 failed, 65 passed. Con la fase: 86 passed. Y diez cambios a mano (la
  propiedad, el estado real, el valor esperado, el `commit()` al cancelar, las dos condiciones de marcar, el autor, las dos del filtro y el `FOR UPDATE`)
  hacen fallar, cada uno, al menos un test.
- **Criterio de aceptación:** un test registra todas las sentencias de cancelar y de marcar, y ninguna nombra `payment_attempts`; `reservation_expiry.py` y
  `payment_service.py` no cambian desde `ce29502`.
- **Fuera de alcance:** no hay rutas ni campos de respuesta nuevos; nadie llama todavía a los dos métodos en `app/`.
- **"Verificación final" del plan:** no toca todavía (la última fase es la H). De sus puntos, los que se miraron dan lo esperado: 2, una línea; 3, las dos
  líneas de hoy; 4, 5, 7, 9 y 12, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_F`, `last_handoff` al día y `edit_rules` intacto.
- **Límite ya declarado, no es un hallazgo:** los bloqueos no se han visto actuar, porque SQLite ignora `FOR UPDATE`; solo se comprobó el SQL compilado para
  PostgreSQL. Son los puntos 3 a 5 de la ronda, después de la fase G.

## Auditoría Fase F — 2026-12-30
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `31e96e8` con el árbol limpio:

- **Compuerta:** código 0; 2067 passed (línea base, 2000; en la fase E, 2050: los 17 nuevos son de esta fase); cobertura 99,57 % (línea base, 99,55 %);
  4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los cinco `.py` de la fase.
- **Commit `2eb4231`:** asunto y cuerpo iguales a los del plan, comparados con `diff`; toca solo los cinco archivos de la fase.
- **El detalle del turista:** gana las cuatro claves, sin valor por defecto. El valor sale de `refund_if_cancelled`, con la misma hora con que se decide el
  estado real, y está viva si ese estado no es `cancelled` ni `expired`. Ninguna consulta nueva.
- **`PATCH /reservas/{reservation_id}/cancelar`:** `TouristDep`, id acotado, `expected_refund` obligatorio, de cero en adelante y con dos decimales como mucho;
  responde las tres claves, con `0.00` si no se devuelve nada. Va antes de la ruta que se declara la última, y el router solo delega en `cancel_own`.
- **Inventario:** la ruta está como `tourist`, con cuerpo vacío y 422 pasado el guard.
- **Tests:** están todos los que pide el plan, también el del pago aprobado después de cancelar (C14). En los ya existentes no se quita ninguna aserción.
- **RED repetido** en una copia fuera del repositorio, con `app/` de `d360502`: 21 failed, 109 passed. Con la fase: 130 passed. Y trece cambios a mano (las
  cuatro claves, el estado real, el cero de la respuesta, los límites del cuerpo y del id, el valor que se pasa al servicio y el guard) hacen fallar, cada uno,
  al menos un test.
- **Criterio de aceptación:** el código que arma `payments` y `unapproved_payments` no cambia, y sus aserciones siguen iguales; todas las lecturas del detalle
  van después de `ReadSnapshot.begin()`, y el test que lo comprueba no se tocó.
- **Fuera de alcance:** el comprobante no sale en el detalle del turista; el listado `mias` y el detalle del admin conservan sus claves.
- **"Verificación final" del plan:** no toca todavía (la última fase es la H). De sus puntos, los que se miraron dan lo esperado: 1, `cancelar` 1 y
  `devolucion` 0, que es de la fase G; 2, una línea; 3, las dos líneas de hoy; 4, 5, 7, 9 y 12, sin salida; 8, 23 archivos, y falta el que añade la fase G.
- **`progress.json`:** hash real, `current_target` en `Fase_G`, `last_handoff` al día y `edit_rules` intacto.
- **Límite ya declarado, no es un hallazgo:** los bloqueos no se han visto actuar, porque SQLite ignora `FOR UPDATE`. Son los puntos 3 a 5 de la ronda, después
  de la fase G.

## Auditoría Fase G — 2026-12-30
**Veredicto Fase G: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `f25df28` con el árbol limpio:

- **Compuerta:** código 0; 2083 passed (línea base, 2000; en la fase F, 2067: los 16 nuevos son de esta fase); cobertura 99,57 % (línea base, 99,55 %);
  4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los cinco `.py` de la fase.
- **Commit `a09e473`:** asunto y cuerpo iguales a los del plan, comparados con `diff`; toca solo los cinco archivos de la fase.
- **Las respuestas del admin:** cada fila de `GET /reservas/` gana `refund_amount`, `refunded_at` y `refund_receipt`, sin valor por defecto, y el detalle las hereda.
- **`PATCH /reservas/{reservation_id}/devolucion`:** `AdminDep`, id acotado y `refund_receipt` obligatorio, recortado, de 1 a 100 caracteres y sin el carácter nulo;
  responde las cuatro claves. Va antes de la ruta que se declara la última, y el router solo delega en `mark_refunded`, de la fase E.
- **Docstrings e inventario:** el del filtro `status` y el del listado nombran `refund_pending`; la ruta está como `admin`, con cuerpo vacío.
- **Tests:** están todos los que pide el plan, con un admin y con un superadmin. En los ya existentes no se quita ninguna aserción.
- **RED repetido** en una copia fuera del repositorio, con `app/` de `2612fc4`: 22 failed, 176 passed. Con la fase: 198 passed. Y doce cambios a mano (el
  guard, el límite del id, el comprobante que se pasa al servicio, las reglas del cuerpo, las tres claves de la fila y el valor de la respuesta) hacen fallar,
  cada uno, al menos un test.
- **Fuera de alcance:** el comprobante no sale en el detalle del turista; nada desmarca una devolución; ni los pagos ni las métricas cambian.
- **"Verificación final" del plan:** no toca todavía (la última fase es la H). De sus puntos, los que se miraron dan lo esperado: 1, 1 y 1; 2, una línea; 3, las
  dos líneas de hoy; 6, entero; 8, 24 archivos; 4, 5, 7, 9 y 12, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_H`, `last_handoff` al día y `edit_rules` intacto.
- **Pendiente, y no es un hallazgo:** el criterio de aceptación pide también la ronda contra PostgreSQL, que no se ha corrido y esta auditoría no da por
  cumplida. Es la parada de David: va ahora, antes de la fase H, y si sus puntos 3, 4 o 5 no salen como están escritos, H no empieza.

## Auditoría Fase H — 2026-12-31
**Veredicto Fase H: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `fc7dea6` con el árbol limpio:

- **Compuerta:** código 0; 2083 passed (línea base, 2000; en la fase G, 2083: esta fase solo toca documentos); cobertura 99,57 % (línea base, 99,55 %);
  4 contratos KEPT; ruff y mypy, 0 errores.
- **Commit `4e277b0`:** asunto y cuerpo iguales a los del plan, comparados con `diff`; toca solo los cinco archivos de la fase.
- **ADR-0047:** comparado con el bloque del plan, una sola línea distinta, la de `{fecha}`, puesta en 30 dic 2026, el día en que David aprobó el plan.
- **ADR-0031 y ADR-0042:** solo cambia la línea "Estado", con el texto del plan antes de "El resto sigue vigente.".
- **Los dos README:** llevan las dos rutas con su cuerpo y sus códigos, las cuatro claves del detalle del turista, las tres del admin y `refund_pending`, lo mismo en
  cada idioma. Contrastado, leyendo, con el router, los DTO, `refund_if_cancelled`, `cancel_own`, `mark_refunded` y `_in_status`: dicen lo que hace el código.
- **La ronda, condición para empezar H:** `ronda.md` (`1b91567`, anterior a la fase) registra 90 comprobaciones y 0 fallos, con los puntos 3, 4 y 5 en PASA. Esta
  auditoría la leyó y no la repitió.
- **`progress.json`:** hash real, `current_target` en `null`, las ocho fases en `completed`, `last_handoff` al día y `edit_rules` intacto.

**"Verificación final" del plan,** ejecutada entera en esta auditoría:

| # | Resultado |
|---|---|
| 1 | 1 y 1; `118 passed` |
| 2 | 1 línea, `app/services/reservation_cancellation.py:16` |
| 3 | 2 líneas, `app/services/payment_service.py:92` y `app/services/reservation_service.py:237` |
| 4, 5, 7, 9 y 12 | sin salida |
| 6 | `pasarela`, 1; `borrador-2` y `borrador-3`, 1 en cada README |
| 8 | 25: los 24 del ítem y `AGENTS.md`, que ya lleva su texto (`9162d6f`) |
| 10 | ADR-0031, ADR-0042 y ADR-0047; `{fecha}`, sin salida |
| 11 | código 0, 2083 tests y 99,57 % |

- **Pendiente, y no es un hallazgo:** los documentos de la sesión Mentor (Residuales, 9). `docs/para-el-cliente.md:301-302` todavía dice que cancelar no existe; el plan lo
  deja para el cierre, fuera de esta fase.
