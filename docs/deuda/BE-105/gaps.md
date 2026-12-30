# Gaps — BE-105

## Auditoría Fase A — 2026-12-30
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `1caa88c` con el árbol limpio:

- **Compuerta:** código en verde; 1990 passed (línea base, 1977); cobertura 99,55 % (igual); 4 contratos KEPT; ruff y mypy, 0 errores, también por archivo.
- **Commit `b5178da`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase; ninguna línea quitada en los tests.
- **RED repetido** en una copia fuera del repositorio, con el `app/core/config.py` de `05a06d0`: 14 failed, 62 passed (los 13 casos nuevos y
  `OPTIONAL_DEFAULTS`). Con el de `b5178da`: 76 passed.
- **C4, ejecutado aparte:** tampoco arranca con `LOCALHOST`, con `https://localhost` ni sin `FRONTEND_URL`.
- **Límite ya declarado, no es un hallazgo:** con Wompi y el interruptor encendido sí arranca con `localhost:3000` (sin esquema), con
  `FRONTEND_URL` vacía y con `http://[::1]:3000` o `http://0.0.0.0:3000`. El plan deja fuera validar más que los dos hosts de C4, y el texto
  de ADR-0046 dice que el punto 8 solo detecta esos dos, y ninguno si falta el esquema.

## Auditoría Fase B — 2026-12-30
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `ba2ec2c` con el árbol limpio:

- **Compuerta:** código 0; 1990 passed (línea base, 1977; los mismos que tras la fase A: esta fase no añade tests); cobertura 99,55 % (igual);
  4 contratos KEPT; ruff y mypy, 0 errores, también en los cinco archivos de la fase.
- **Commit `81738c3`:** asunto y cuerpo iguales a los del plan; toca solo los cinco archivos de la fase; `app/adapters/` no cambia desde `86ba71e`.
- **RED repetido** en una copia fuera del repositorio, con el puerto y el servicio de `e415a0f`: 3 failed, 45 passed, y
  `tests/test_wompi_payment_gateway.py` no se importa (`TypeError`). Con los de `81738c3`: 132 passed.
- **`attempt.id` en lugar de `attempt.reservation_id`, en la copia:** 1 failed, 131 passed. Lo detecta el test del primer pago, gracias a la reserva
  anterior que el ejecutor añadió. El del intento abierto no lo detecta, porque ahí los dos ids valen 1; los dos caminos pasan por el mismo `_checkout`.
- **Criterio de aceptación:** las aserciones de los dos archivos de los adaptadores no cambian, y ninguna dirección de pago cambia.

## Auditoría Fase C — 2026-12-30
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `92d5364` con el árbol limpio:

- **Compuerta:** superada; 1990 passed (línea base, 1977; los mismos que tras la fase B: el plan no pide tests nuevos); cobertura 99,55 % (igual);
  4 contratos KEPT; ruff y mypy, 0 errores, también en los dos `.py` de la fase.
- **Commit `6951dfc`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase; en `tests/test_privacy_policy.py` no se quita ninguna línea.
- **Texto, comparado por programa con el del plan:** el punto 6 es igual letra por letra, y es el único de los diez que cambia. Huella calculada
  aparte: `a5a6ebab…` para `borrador-2` y `a0a2200f…` para el texto anterior.
- **RED repetido** en una copia fuera del repositorio, con el texto nuevo, la versión vieja y la tabla sin `borrador-2`: 1 failed, 3 passed, en
  `test_the_current_text_is_the_one_its_version_published`. Con la fase entera: 4 passed.
- **Registro, en la misma copia,** con el cuerpo de ejemplo de cada README: 201; con `borrador-1` en la política: 409.
- **Orden:** `"redirect-url"` no aparece en `app/`: nada envía el número todavía.
- **`borrador-1` como versión vigente de la política** queda en `docs/para-el-cliente.md:63` y `docs/CONTEXT.md:251`: son los residuales 3 y 5 del plan, no un hallazgo.

## Auditoría Fase D — 2026-12-30
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `39b5565` con el árbol limpio:

- **Compuerta:** superada; 1997 passed (línea base, 1977; tras la fase C, 1990: los siete casos nuevos); cobertura 99,55 % (igual); 4 contratos KEPT;
  ruff y mypy, 0 errores, también en los cuatro archivos de la fase.
- **Commit `b55526f`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase. El puerto, el servicio de pagos y el
  adaptador falso no cambian.
- **RED repetido** en una copia fuera del repositorio, con el adaptador y `app/api/dependencies.py` de `162e3b8`: 3 failed, 4 errors, 92 passed (los
  siete casos nuevos y solo ellos). Con los de `b55526f`: 99 passed.
- **Dos cambios de prueba en la copia:** sin `return_url` en `get_payment_gateway`, 2 failed; con la referencia en lugar del id de la reserva, 3 failed.
- **La dirección, ejecutada aparte:** con vuelta es la de sin vuelta, entera, más
  `&redirect-url=https%3A%2F%2Ffront.example%2F%23%2Fmis-reservas%2F31` al final. La firma no cambia.
- **Tests que ya existían:** `test_the_page_carries_the_attempt_signed` no cambia. En `tests/test_wompi_routes.py`, el fixture `paying` se parte en
  `booking` y `paying`, y ninguna aserción cambia.
- **Orden:** el commit de la política (`6951dfc`) va antes que este, el primero que envía el número.
- **Sin medir, como ya dice el plan:** que Wompi añada `?id=…&env=test` detrás del número. Lo mira la ronda de David, tras la fase E.

## Auditoría Fase E — 2026-12-30
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `c1be102` con el árbol limpio:

- **Compuerta:** código 0; 2000 passed (línea base, 1977; tras la fase D, 1997); cobertura 99,55 % (igual); 4 contratos KEPT; ruff y mypy, 0 errores,
  también en los cinco archivos de la fase.
- **Commit `984a65d`:** asunto y cuerpo iguales a los del plan; toca solo los cinco archivos de la fase.
- **RED repetido** en una copia fuera del repositorio, con el servicio, el schema y el router de `46b874d`: 12 failed, 23 passed. Con los de `984a65d`: 35 passed.
- **Cuatro cambios de prueba en la copia,** todos detectados: `pending` dentro de la lista, 2 failed; sin `error`, 1 failed; los rechazos también en
  `payments`, 7 failed; la lista en orden inverso, 1 failed.
- **`payments` y el detalle del admin:** el filtro de `payments` es el de antes; `platform_detail`, sus DTO y el repositorio no cambian; las claves del
  admin en el test son las mismas de antes.
- **Tests con otro nombre:** los tres renombrados conservan sus aserciones sobre `payments`, y los cuatro estados sin aprobar siguen cubiertos.
- **"Verificación final" del plan, los puntos que ya aplican:** 4, tres archivos; 5, sin salida; 6, 21; 7, sin salida.
- **Falta del criterio de aceptación, y no es un hallazgo:** la ronda de David, que el plan pone después de esta auditoría y antes de F. El detalle contra
  PostgreSQL y la vuelta desde Wompi siguen sin medir.

## Auditoría Fase F — 2026-12-30
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `2157abd` con el árbol limpio:

- **Compuerta:** superada; 2000 passed (línea base, 1977; los mismos que tras la fase E: esta fase es solo de documentos); cobertura 99,55 % (igual);
  4 contratos KEPT; ruff y mypy, en verde.
- **Commit `e5f13d4`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro ADR de la fase.
- **ADR-0046, comparado por programa con el texto del plan** (con el cambio de E3) y `30 dic 2026` en su hueco: igual, letra por letra.
- **ADR-0034, ADR-0035 y ADR-0042:** cada "Estado" gana la frase del plan y ninguna otra, y "El resto sigue vigente." queda al final, una sola vez. Fuera
  de "Estado" no cambia nada.
- **El ADR contra el código y la ronda, de lectura:** la vuelta, el interruptor, el arranque con `localhost`, las dos listas, `borrador-2` y la dirección que
  midió David coinciden; las frases que dice superar de ADR-0034 y ADR-0035 están en ellos.
- **"Verificación final" del plan, los puntos que ya aplican:** 1, un archivo; 2, una línea cada uno; 5, sin salida; 6, 22; 7, sin salida; 8, cuatro
  archivos y ningún `{fecha}`. El 9 (los README) es de la fase G.

## Auditoría Fase G — 2026-12-30
**Veredicto Fase G: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `bdaef29` con el árbol limpio:

- **Compuerta:** código 0; 2000 passed (línea base, 1977; los mismos que tras la fase F: esta fase es solo de documentos); cobertura 99,55 % (igual);
  4 contratos KEPT; ruff y mypy, 0 errores.
- **Commit `b2e0200`:** asunto y cuerpo iguales a los del plan, comparados por programa; toca solo los dos README.
- **Los tres puntos de "Cambios exactos"** están en los dos README, que dicen lo mismo. El cuerpo de ejemplo del registro queda como lo dejó C.
- **Lo que dicen los README, ejecutado con el código de la rama** (sin leer el `.env`): con Wompi no arranca sin `FRONTEND_URL` ni con `127.0.0.1`, y el error
  nombra las dos variables sin sus valores; con un host público y sin configurar el interruptor, la vuelta es `https://client.example/#/mis-reservas/31`; con
  el interruptor apagado y `localhost`, arranca y no hay vuelta.
- **"Verificación final" del plan, los 15 puntos:** todos dan lo esperado. 1, un archivo; 2, una línea cada uno; 3, las dos líneas; 4, tres archivos;
  5, sin salida; 6, 22; 7, sin salida; 8, cuatro ADR y ningún `{fecha}`; 9, los dos README las dos veces; 10, dos archivos; 11, `borrador-2`; 12, las dos
  huellas y ninguna línea quitada; 13, dos líneas por README; 14, la política antes que la dirección; 15, la compuerta.
- **La deuda en el resto del repositorio:** `docs/para-el-cliente.md:63`, `:119` y `:286`, y `docs/CONTEXT.md:251` siguen con lo de antes. Es el residual 3 del
  plan, de la sesión Mentor al cerrar, y no un hallazgo.
- **Fuera de esta auditoría, como dice el plan:** la `FRONTEND_URL` de `develop`, que David mira en Azure antes del merge, y el pago rechazado de punta a
  punta en `develop`, después.
