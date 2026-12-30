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
